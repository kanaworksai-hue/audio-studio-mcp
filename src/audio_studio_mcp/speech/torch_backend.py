"""Windows CUDA backend for the local Irodori v5 Small RF model."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch

from .irodori.checkpoint import build_model, build_tokenizer, load_checkpoint
from .irodori.codec import DACVAECodec, FRAMES_PER_SECOND
from .irodori.devices import move_module, resolve_runtime_device
from .irodori.inference_runtime import InferenceRuntime, RuntimeKey
from .irodori.reference import max_reference_frames
from .irodori.request import RequestPlan, SamplingRequest, shared_tag_scale
from .text import CONTINUATION_STRETCH


@dataclass
class _Request(SamplingRequest):
    """Let the vendored planner resolve speaker guidance for an in-memory reference."""

    has_reference: bool = False

    @property
    def speaker_kind(self) -> str:
        return "reference" if self.has_reference else "none"


def _quiet(_: str) -> None:
    pass


def _latent(value: np.ndarray, name: str) -> torch.Tensor:
    data = np.ascontiguousarray(value, dtype=np.float32)
    if data.ndim != 2 or data.shape[1] != 32 or not len(data):
        raise ValueError(f"{name} must have shape (frames, 32) with at least one frame")
    if not np.isfinite(data).all():
        raise ValueError(f"{name} contains non-finite values")
    return torch.from_numpy(data)


def _stage_for_forward(module, device):
    """Keep encoder parameters in host RAM between their short conditioning passes."""
    def load(layer, args):
        layer.to(device)

    def release(layer, args, result):
        layer.cpu()

    module.register_forward_pre_hook(load)
    module.register_forward_hook(release, always_call=True)


class Backend:
    def __init__(self, model_path: Path, codec_path: Path, tokenizer_dir: Path,
                 precision: str, chunk_seconds: int = 10):
        if precision not in ("16bit", "fp32"):
            raise ValueError("precision must be 16bit or fp32")
        if not isinstance(chunk_seconds, int) or chunk_seconds < 1:
            raise ValueError("chunk_seconds must be a positive integer")
        self._chunk_frames = chunk_seconds * FRAMES_PER_SECOND
        # Preserve the snapshot filename even if it is a symlink to a suffixless blob.
        model_path = Path(model_path).expanduser().absolute()
        codec_path = Path(codec_path).expanduser().absolute()
        tokenizer_dir = Path(tokenizer_dir).expanduser().absolute()
        for required in (model_path, codec_path, tokenizer_dir / "tokenizer.json",
                         tokenizer_dir / "tokenizer_config.json"):
            if not required.is_file():
                raise FileNotFoundError(required)

        device = resolve_runtime_device("cuda")
        dtype = torch.float16 if precision == "16bit" else torch.float32
        checkpoint = load_checkpoint(model_path)
        if not checkpoint.text_encoder_config:
            raise ValueError("The local checkpoint must contain its text encoder configuration")
        model = build_model(checkpoint).eval()
        staged = {"pretrained_text_backbone", "pretrained_caption_backbone",
                  "prefix_encoder", "speaker_encoder", "duration_predictor"}
        for name, child in model.named_children():
            if name in staged:
                move_module(child, device=torch.device("cpu"), dtype=dtype)
                _stage_for_forward(child, device)
            else:
                move_module(child, device=device, dtype=dtype)
        train_config = checkpoint.train_config
        del checkpoint
        tokenizer = build_tokenizer(model.cfg, tokenizer_dir=tokenizer_dir, local_files_only=True)
        codec = DACVAECodec.load(repo_id=str(codec_path), device="cpu", dtype=torch.float32)
        codec.device = device
        codec.model.quantizer.to(device)
        _stage_for_forward(codec.model.encoder, device)
        if (codec.sample_rate != 48000 or codec.model.hop_length != 1920
                or codec.latent_dim != 32 or model.cfg.latent_dim != 32):
            raise ValueError("Expected a compatible 48 kHz, 25 fps, 32-channel codec and model")
        self._rt = InferenceRuntime(
            key=RuntimeKey(checkpoint=str(model_path), model_device=str(device),
                           model_precision=precision, codec_repo=str(codec_path),
                           codec_device=str(device), codec_precision="fp32"),
            model_cfg=model.cfg, train_cfg=train_config, model=model, tokenizer=tokenizer,
            codec=codec,
        )

    @torch.inference_mode()
    def encode(self, wave: np.ndarray) -> np.ndarray:
        data = np.ascontiguousarray(wave, dtype=np.float32)
        if data.ndim != 1 or not data.size or not np.isfinite(data).all():
            raise ValueError("wave must be a nonempty, finite mono waveform")
        with self._rt._infer_lock:
            codec = self._rt.codec
            hop = codec.model.hop_length
            if len(data) % hop:
                data = np.pad(data, (0, -len(data) % hop), mode="reflect")
            frames = len(data) // hop
            reference = np.empty((frames, 32), dtype=np.float32)
            for start in range(0, frames, self._chunk_frames):
                end = min(frames, start + self._chunk_frames)
                lo, hi = max(0, start - FRAMES_PER_SECOND), min(frames, end + FRAMES_PER_SECOND)
                crop = torch.from_numpy(data[lo * hop:hi * hop])[None]
                z = codec.encode_waveform(crop, 48000, normalize_db=None, ensure_max=False)
                reference[start:end] = z[0, start-lo:end-lo].cpu().numpy()
            return reference

    def _prepare(self, text: str, voice_caption: str, style_caption: str,
                 reference: np.ndarray | None, prefix: np.ndarray | None,
                 seed: int, original_text: str = "") -> tuple[RequestPlan, float | None, float]:
        rt = self._rt
        req = _Request(text=text, voice_caption=voice_caption, style_caption=style_caption,
                       seed=seed, num_steps=40, has_reference=reference is not None)
        plan = rt._plan_request(req, log_fn=_quiet)
        req.original_text = original_text
        tag_scale = shared_tag_scale([req])
        if reference is None:
            speaker = rt._load_speaker(plan, log_fn=_quiet)
        else:
            ref = _latent(reference, "reference")
            cap = max_reference_frames(rt.defaults.max_ref_seconds, rt.codec)
            ref = ref[:cap].to(device=rt.model_device, dtype=rt._model_dtype)[None]
            speaker = dict(speaker_state=None, speaker_mask=None, ref_latent=ref,
                           ref_mask=torch.ones(ref.shape[:2], dtype=torch.bool, device=ref.device))

        history = torch.empty(0, 32) if prefix is None else _latent(prefix, "prefix")
        plan.history_latent = history[-rt.defaults.max_prefix_frames:]
        if len(history):
            room = rt.defaults.max_clip_frames - rt.defaults.min_frames
            plan.max_seconds = min(plan.max_seconds, rt._frames_to_seconds(room))
        plan.condition_batch = rt._build_condition_batch(
            plan, speaker, elapsed_frames=len(history), include_untagged_text=tag_scale is not None,
        )
        duration_batch = plan.condition_batch
        if original_text:
            ids, mask = rt._tokenize_new_text(plan, log_fn=_quiet)
            duration_batch = {**duration_batch, "text_ids": ids, "text_mask": mask}
        log_frames = rt.model.duration_from_batch(duration_batch)
        frames = torch.expm1(log_frames).float().mean().item()
        if not math.isfinite(frames):
            raise ValueError("Duration predictor produced a non-finite length")
        return plan, tag_scale, frames

    @torch.inference_mode()
    def predict(self, text: str, voice_caption: str, style_caption: str,
                reference: np.ndarray | None = None) -> float:
        with self._rt._infer_lock:
            _, _, frames = self._prepare(text, voice_caption, style_caption, reference, None, 0)
            return frames / FRAMES_PER_SECOND

    def _decode(self, latent: torch.Tensor, history: torch.Tensor, kept: int) -> np.ndarray:
        """Decode kept frames with their real neighbors, including the untrimmed tail."""
        halo = FRAMES_PER_SECOND
        context = history[-halo:].to(latent)
        source = torch.cat((context, latent), dim=0)
        hop = self._rt._hop_length
        wave = np.empty(kept * hop, dtype=np.float32)
        for start in range(0, kept, self._chunk_frames):
            end = min(kept, start + self._chunk_frames)
            left = max(0, len(context) + start - halo)
            right = min(len(source), len(context) + start + self._chunk_frames + halo)
            audio = self._rt.codec.decode_latent(source[None, left:right])[0, 0]
            offset = (len(context) + start - left) * hop
            wave[start * hop:end * hop] = audio[offset:offset + (end - start) * hop].cpu().numpy()
        return wave

    @torch.inference_mode()
    def generate(self, text: str, voice_caption: str, style_caption: str,
                 reference: np.ndarray | None, prefix: np.ndarray | None,
                 seed: int, original_text: str = "") -> tuple[np.ndarray, np.ndarray]:
        rt = self._rt
        with rt._infer_lock:
            plan, tag_scale, frames = self._prepare(
                text, voice_caption, style_caption, reference, prefix, seed, original_text,
            )
            if prefix is not None:
                frames *= CONTINUATION_STRETCH
            seconds = frames / FRAMES_PER_SECOND
            if seconds > plan.max_seconds:
                raise ValueError(f"Predicted {seconds:.3f}s exceeds the {plan.max_seconds:g}s limit")
            plan.target_frames = max(math.ceil(plan.min_seconds * FRAMES_PER_SECOND), round(frames))
            plan.target_samples = plan.target_frames * rt._hop_length
            latent = rt._generate([plan], tag_scale=tag_scale, step_callback=None, log_fn=_quiet)[0]
            kept = rt._kept_samples(plan, latent) // rt._hop_length
            try:
                rt.codec.model.decoder.to(rt.codec_device)
                wave = self._decode(latent, plan.history_latent, kept)
            finally:
                rt.codec.model.decoder.cpu()
            return wave, latent[:kept].float().cpu().contiguous().numpy()
