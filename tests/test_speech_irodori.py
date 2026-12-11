"""Japanese speech (vendored Irodori-TTS inference).

The loudness test needs only torch. The golden tests run the real model and skip unless
torch, the Irodori-TTS-v5-Small weights, the DACVAE codec and the text-encoder config are
already in the Hugging Face cache (nothing is downloaded), and a GPU (MPS or CUDA) is
available.

The golden values come from the upstream reference implementation (Aratako/Irodori-TTS at
the commit in ``irodori.UPSTREAM_COMMIT``) on Apple Silicon MPS, FP32, torch 2.10.0, with
its watermark turned off. On that setup the port reproduces it bit for bit. Other PyTorch
versions on MPS differ only by rounding, so the spectral fingerprint must match within
0.5 dB. Other devices draw different noise for the same seed, so only coarse properties
are checked there.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pytest

torch = pytest.importorskip("torch")

MODEL_REPO = "Aratako/Irodori-TTS-v5-Small"
MODEL_REVISION = "4d96f8a7c51ae62c70b89ee34b735e521eb074c6"
CODEC_REPO = "Aratako/Semantic-DACVAE-Japanese-32dim"
TEXT_ENCODER_REPO = "sbintuitions/modernbert-ja-310m"
TEXT_ENCODER_REVISION = "77675fc96a7e445e982e2ba90246b816efc74ec6"
SR = 48000


def test_package_imports():
    from audio_studio_mcp.speech import irodori
    from audio_studio_mcp.speech.irodori import inference_runtime

    assert len(irodori.UPSTREAM_COMMIT) == 40
    assert hasattr(inference_runtime, "InferenceRuntime")


# Gains applied by audiotools' AudioSignal.normalize(-16).ensure_max_of_audio(), the
# reference loudness path upstream uses for reference/prefix audio.
def _signal(kind: str) -> torch.Tensor:
    if kind == "quiet_tones":
        t = torch.arange(3 * SR, dtype=torch.float64) / SR
        return (0.05 * torch.sin(2 * math.pi * 440 * t) + 0.02 * torch.sin(2 * math.pi * 3000 * t)).float()
    if kind == "sparse_clicks":  # loudness gain would clip; ensure_max scales the peak to 1
        x = torch.zeros(2 * SR)
        x[:: SR // 4] = 0.3
        return x
    t = torch.arange(int(0.3 * SR), dtype=torch.float64) / SR  # shorter than one 0.4 s block
    return (0.1 * torch.sin(2 * math.pi * 220 * t)).float()


@pytest.mark.parametrize("kind, gain", [
    ("quiet_tones", 4.142745018005371),
    ("sparse_clicks", 3.3333332538604736),
    ("short_tone", 3.1610379219055176),
])
def test_loudness_matches_audiotools(kind, gain):
    from audio_studio_mcp.speech.irodori.loudness import normalize_loudness

    wav = _signal(kind)
    out = normalize_loudness(wav.view(1, 1, -1), SR, -16.0).view(-1)
    assert out.shape == wav.shape
    assert out.abs().max() <= 1.0
    assert torch.allclose(out, wav * gain, rtol=1e-5, atol=1e-7)


class Golden(NamedTuple):
    samples: int
    sha256: str  # of the float32 waveform on the reference setup
    bands: tuple  # mean power (dB) in 24 log-spaced bands, 60 Hz to 20 kHz
    rms: float


GOLDEN = {
    "voice_caption": Golden(195840, "2098a5d8e4c6c625025617f83498be7f80c1d451c55e9163be624d9ebfae9964",
        (24.52, 40.49, 54.09, 58.70, 54.02, 57.33, 52.93, 44.80, 47.36, 40.41, 44.24, 42.54,
         41.00, 34.58, 31.72, 28.59, 24.42, 22.66, 24.68, 26.83, 25.36, 19.63, 12.76, -0.40), 0.1563),
    "clone_ref": Golden(249600, "1f1c124fa6b6bbd5927eb84f92d7993b674beb3b7ae006313c68602a5c5d0444",
        (6.72, 7.08, 8.94, 16.64, 35.06, 48.12, 57.38, 46.19, 44.64, 54.50, 45.33, 40.04,
         39.14, 44.04, 38.51, 29.05, 30.77, 29.17, 23.18, 25.19, 23.82, 23.52, 22.96, 10.31), 0.1411),
    "style_caption": Golden(247680, "656ab5683ac0a905e12e581f77e0b7d7c7a5609d067e727035e085c9f2cda461",
        (28.42, 27.73, 25.28, 29.67, 50.34, 54.42, 59.82, 54.17, 46.42, 48.13, 45.66, 47.16,
         41.82, 40.57, 34.11, 28.54, 26.79, 24.42, 21.85, 23.37, 16.82, -18.60, -48.64, -47.43), 0.1621),
    "tags": Golden(395520, "74764714b78cbfc05ea17ddd70e2c23a46ed6b807b1d71a52fd5086d7f78bef7",
        (27.38, 32.46, 40.45, 52.74, 55.38, 53.29, 51.66, 55.30, 49.57, 50.07, 52.28, 51.02,
         41.78, 39.77, 42.76, 39.42, 38.05, 28.13, 27.61, 30.88, 28.66, 26.51, 13.36, -4.25), 0.1430),
    "continuation": Golden(341760, "92cc3da152d04bf47c1a6e3156eccfd7b7c5b6893a34e3bd332cf88107469c41",
        (26.00, 46.64, 49.77, 52.25, 56.17, 57.34, 49.87, 53.48, 50.93, 41.33, 42.80, 46.45,
         46.93, 40.24, 38.33, 38.81, 31.92, 24.67, 24.65, 30.49, 27.98, 20.55, 6.14, -20.35), 0.1334),
    "combined": Golden(167040, "498d9153496b14d886168dbdf75175623f47760701637aa22734d7f7e787584a",
        (16.09, 17.17, 15.55, 23.59, 49.74, 53.45, 48.92, 41.08, 46.71, 32.02, 44.48, 38.45,
         28.37, 29.91, 37.47, 23.59, 22.85, 15.65, 22.73, 26.51, 21.16, 25.89, 26.14, 10.03), 0.1032),
}

# Requests shared with scripts/speech_parity.py; the model card's own samples serve as
# reference and prefix audio.
CASES = json.loads((Path(__file__).parent / "speech_golden_cases.json").read_text(encoding="utf-8"))


def _band_profile(audio: np.ndarray) -> np.ndarray:
    spec = np.abs(np.fft.rfft(audio.astype(np.float64))) ** 2
    freqs = np.fft.rfftfreq(len(audio), 1 / SR)
    edges = np.geomspace(60, 20000, 25)
    return np.array([10 * np.log10(spec[(freqs >= lo) & (freqs < hi)].mean() + 1e-20)
                     for lo, hi in zip(edges[:-1], edges[1:])])


def _cached(repo: str, filename: str, revision: str | None = None) -> str | None:
    from huggingface_hub import try_to_load_from_cache

    path = try_to_load_from_cache(repo, filename, revision=revision)
    return path if isinstance(path, str) else None


def _device() -> str | None:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return None  # 40 RF steps on CPU take minutes per case


@pytest.fixture(scope="module")
def outputs():
    device = _device()
    if device is None:
        pytest.skip("needs MPS or CUDA")
    checkpoint = _cached(MODEL_REPO, "model.safetensors", MODEL_REVISION)
    needed = [checkpoint, _cached(MODEL_REPO, "tokenizer/tokenizer.json", MODEL_REVISION),
              _cached(CODEC_REPO, "weights.pth"),
              _cached(TEXT_ENCODER_REPO, "config.json", TEXT_ENCODER_REVISION)]
    samples = {name: _cached(MODEL_REPO, name, MODEL_REVISION)
               for name in ("samples/clone_ref1.wav", "samples/continuation_prefix.wav")}
    if None in needed or None in samples.values():
        pytest.skip(f"Irodori-TTS weights not in the Hugging Face cache ({MODEL_REPO})")

    from audio_studio_mcp.speech.irodori import inference_runtime as rt

    runtime = rt.InferenceRuntime.from_key(
        rt.RuntimeKey(checkpoint=checkpoint, model_device=device, codec_device=device))
    results = {}
    for name, case in CASES.items():
        kwargs = {k: samples.get(v, v) if k in ("ref_wav", "continuation_wav") else v
                  for k, v in case.items()}
        res = runtime.synthesize(rt.SamplingRequest(**kwargs))
        assert res.sample_rate == SR
        results[name] = res.audio.detach().cpu().float().numpy()[0]
    return device, results


@pytest.mark.parametrize("name", list(CASES))
def test_golden_sample(outputs, name):
    device, results = outputs
    audio, golden = results[name], GOLDEN[name]
    assert np.isfinite(audio).all()
    if device == "mps":
        assert len(audio) == golden.samples
        bands = _band_profile(audio)
        loud = np.array(golden.bands) > max(golden.bands) - 60  # ignore near-empty bands
        assert np.abs(bands - np.array(golden.bands))[loud].max() < 0.5
    else:
        assert abs(len(audio) - golden.samples) <= 0.15 * golden.samples
        rms = float(np.sqrt(np.mean(audio ** 2)))
        assert golden.rms / 3 < rms < golden.rms * 3


def test_bit_exact_on_reference_setup(outputs):
    device, results = outputs
    if device != "mps" or not torch.__version__.startswith("2.10.0"):
        pytest.skip("golden hashes were recorded on MPS with torch 2.10.0")
    for name, audio in results.items():
        digest = hashlib.sha256(np.ascontiguousarray(audio, dtype=np.float32).tobytes()).hexdigest()
        assert digest == GOLDEN[name].sha256, name
