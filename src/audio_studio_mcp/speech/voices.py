"""Local, named speaker references stored as deterministic DACVAE latents."""
from __future__ import annotations

import hashlib
import tempfile
import unicodedata
from pathlib import Path

import numpy as np
import soundfile as sf

from .. import gpu, post, runtime, speech_setup
from .irodori.k_weighting import k_weighting

SAMPLE_RATE = 48000
MAX_REFERENCE_SECONDS = 120


def _folder():
    return runtime.data_home() / "speech" / "voices"


def _name(value):
    name = unicodedata.normalize("NFC", value or "").strip()
    if not name or len(name) > 120 or any(unicodedata.category(c) == "Cc" for c in name):
        raise ValueError("Provide a voice name of 1–120 printable characters.")
    return name


def _path(name):
    return _folder() / (hashlib.sha256(_name(name).encode()).hexdigest() + ".npz")


def _normalize(wave: np.ndarray) -> np.ndarray:
    """BS.1770 integrated loudness for mono 48 kHz references, with peak protection."""
    # Apply the two biquads in the frequency domain. Discard 1/3 second
    # of history per FFT, by which time the 38 Hz high-pass has settled.
    nfft, history = 65536, 16384
    response = 1
    for b, a in k_weighting(SAMPLE_RATE):
        response = response * np.fft.rfft(b, nfft) / np.fft.rfft(a, nfft)
    measured = np.zeros(max(len(wave), SAMPLE_RATE // 2), dtype=np.float64)
    block = nfft - history
    for start in range(0, len(wave), block):
        end = min(start + block, len(wave))
        lo = max(0, start - history)
        # Leading zeros before the recording provide the initial filter state.
        data = np.pad(wave[lo:end], (history - (start - lo), 0))
        filtered = np.fft.irfft(np.fft.rfft(data, nfft) * response, nfft)
        measured[start:end] = filtered[history:history + end - start]
    # 400 ms blocks with 75% overlap; absolute and relative loudness gates.
    step = SAMPLE_RATE // 10
    padded = np.pad(measured, (0, -len(measured) % step))
    energy = np.mean(padded.reshape(-1, step) ** 2, axis=1)
    energy = np.convolve(energy, np.full(4, 0.25), mode="valid")
    gated = energy[energy > 10 ** ((-70 + 0.691) / 10)]
    if not len(gated):
        raise ValueError("Reference is below the loudness gate.")
    power = gated[gated > gated.mean() * 0.1].mean()
    gain = 10 ** ((-16 + 0.691) / 20) / np.sqrt(power)
    return (wave * min(gain, 1 / np.max(np.abs(wave)))).astype(np.float32)


def reference_wave(paths: list[Path]) -> np.ndarray:
    if not paths:
        raise ValueError("Provide reference_audio, such as a previously generated WAV.")
    total = 0.0
    for path in paths:
        with sf.SoundFile(path) as source:
            total += source.frames / source.samplerate
            if not source.frames or total > MAX_REFERENCE_SECONDS:
                raise ValueError("Use nonempty references totaling at most 120 seconds.")
    clips = []
    for path in paths:
        audio, rate = post.read(path)
        mono = audio.mean(axis=0)
        if not np.isfinite(mono).all() or not np.any(mono):
            raise ValueError(f"Reference is silent or contains invalid samples: {path.name}")
        if rate != SAMPLE_RATE:
            import soxr
            mono = soxr.resample(mono, rate, SAMPLE_RATE)
        clips.append(_normalize(mono))
    return np.concatenate(clips)


def identity(latent):
    return hashlib.sha256(np.ascontiguousarray(latent, dtype="<f4")).hexdigest()


def load(name):
    path = _path(name)
    try:
        with np.load(path, allow_pickle=False) as data:
            if str(data["codec_revision"]) != speech_setup.CODEC[1]:
                raise ValueError("Saved voice uses a different codec. Save the voice again.")
            return data["latent"]
    except FileNotFoundError:
        raise ValueError(f"Unknown saved voice: {name}") from None


def save(name, latent):
    name = _name(name)
    path = _path(name)
    folder = path.parent
    folder.mkdir(parents=True, exist_ok=True)
    with gpu.file_lease(folder / ".lock"):
        if path.exists():
            raise ValueError(f"Voice already exists: {name}")
        with tempfile.TemporaryDirectory(dir=folder) as stage:
            tmp = Path(stage) / "voice.npz"
            np.savez(tmp, name=name, latent=np.asarray(latent, dtype="<f4"),
                     codec_revision=speech_setup.CODEC[1])
            tmp.replace(path)
    return {"name": name}


def list_names():
    names = []
    for path in _folder().glob("*.npz"):
        try:
            with np.load(path, allow_pickle=False) as data:
                names.append(str(data["name"]))
        except Exception:  # deleted meanwhile, truncated or foreign: list the others
            continue
    return sorted(names)


def delete(name):
    path = _path(name)
    with gpu.file_lease(path.parent / ".lock"):
        try:
            path.unlink()
        except FileNotFoundError:
            raise ValueError(f"Unknown saved voice: {name}") from None
    return {"deleted": _name(name)}
