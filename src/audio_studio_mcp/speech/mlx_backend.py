"""Single-utterance inference with the official Irodori v5-small RF checkpoint."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np

from .mlx_codec import Codec
from .mlx_conditions import Conditions
from .mlx_dit import DiT
from .mlx_weights import Weights
from .text import CONTINUATION_STRETCH


_FPS = 25
_HOP = 48000 // _FPS


class _DiTWeights(Weights):
    """Keep the repeatedly used DiT tensors resident across Euler steps."""

    def __init__(self, path: Path, precision: str):
        super().__init__(path, precision)
        self._tensors = {}

    def get(self, name):
        if name not in self._tensors:
            self._tensors[name] = super().get(name)
        return self._tensors[name]


def _latent(value: np.ndarray | None, name: str) -> np.ndarray | None:
    if value is None:
        return None
    value = np.asarray(value, dtype=np.float32)
    if value.ndim != 2 or value.shape[1] != 32:
        raise ValueError(f"{name} must have shape (frames, 32)")
    if not len(value) or not np.isfinite(value).all():
        raise ValueError(f"{name} must contain finite, nonempty latents")
    return value


def _kept_frames(latent: np.ndarray) -> int:
    # Upstream tests the first flat 20-frame window, counting zero padding at EOS.
    padded = np.pad(latent, ((0, 20), (0, 0)))
    for i in range(len(latent)):
        window = padded[i:i + 20]
        if abs(window.mean()) < 0.1 and window.std() < 0.05:
            return i or len(latent)
    return len(latent)


class Backend:
    def __init__(self, model_path: Path, codec_path: Path, tokenizer_dir: Path,
                 precision: str, chunk_seconds: int):
        self.conditions = Conditions(model_path, tokenizer_dir, precision)
        config = self.conditions.cfg
        if config["flow_parameterization"] != "rf_velocity" or config["latent_dim"] != 32:
            raise ValueError("Expected an Irodori v5 Small RF checkpoint.")
        sampling = config["sampling"]
        self.max_frames = int(sampling["max_clip_frames"])
        self.max_prefix = int(sampling["max_prefix_frames"])
        self.history_reserve = int(sampling["min_frames"])
        self.ref_limit = math.ceil(config["ref_max_seconds"] * _FPS)
        self.codec = Codec(codec_path, chunk_seconds)
        self.dit = DiT(_DiTWeights(model_path, precision), config)

    def encode(self, wave: np.ndarray) -> np.ndarray:
        wave = np.asarray(wave, dtype=np.float32)
        if wave.ndim != 1 or not wave.size:
            raise ValueError("Expected nonempty mono audio")
        return np.asarray(self.codec.encode(wave), dtype=np.float32)

    def _prepare(self, text, voice_caption, style_caption, reference, prefix, original_text=""):
        if reference is not None:
            if voice_caption.strip():
                raise ValueError("Choose either a voice caption or a speaker reference")
            reference = _latent(reference, "reference")[:self.ref_limit]
        cond, no_tag, frames = self.conditions.prepare(
            text, voice_caption, style_caption, reference, prefix, original_text
        )
        if not math.isfinite(frames):
            raise ValueError("Duration predictor produced a non-finite length")
        return cond, no_tag, float(frames)

    def predict(self, text: str, voice_caption: str, style_caption: str,
                reference: np.ndarray | None = None) -> float:
        _, _, frames = self._prepare(
            text, voice_caption, style_caption, reference, None
        )
        return float(frames) / _FPS

    def generate(self, text: str, voice_caption: str, style_caption: str,
                 reference: np.ndarray | None, prefix: np.ndarray | None,
                 seed: int, original_text: str = "") -> tuple[np.ndarray, np.ndarray]:
        history = _latent(prefix, "prefix")
        limit = self.max_frames
        if history is not None:
            history = history[-self.max_prefix:]
            limit -= self.history_reserve
        cond, no_tag, predicted = self._prepare(
            text, voice_caption, style_caption, reference, history, original_text
        )
        if history is not None:
            predicted *= CONTINUATION_STRETCH
        if predicted > limit:
            raise ValueError(f"Predicted {predicted / _FPS:.3f}s exceeds the {limit / _FPS:g}s limit")
        frames = max(math.ceil(0.5 * _FPS), round(predicted))
        if history is not None and len(history) + frames > self.max_frames:
            # Crop before the bidirectional prefix encoder and reset frame positions.
            cropped = history[-(self.max_frames - frames):]
            cond, no_tag, _ = self._prepare(
                text, voice_caption, style_caption, reference, cropped, original_text
            )

        latent = self.dit.sample(cond, no_tag, frames, seed)
        left = 0 if history is None else min(len(history), _FPS)
        decoder_input = latent if not left else np.concatenate((history[-left:], latent))
        decoded = np.asarray(self.codec.decode(decoder_input), dtype=np.float32).reshape(-1)
        kept = _kept_frames(latent)
        return decoded[left * _HOP:(left + kept) * _HOP].copy(), latent[:kept].copy()
