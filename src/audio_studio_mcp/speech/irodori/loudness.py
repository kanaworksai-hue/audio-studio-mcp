"""Loudness normalization of reference audio before encoding (ITU-R BS.1770-4).

Upstream Irodori-TTS normalizes reference and continuation audio with
``audiotools.AudioSignal.normalize(db)`` followed by ``ensure_max_of_audio()``
(descript-audiotools, MIT). That package pulls in a large dependency tree, so this
module reproduces the CPU path of those two calls with torch, torchaudio and numpy only:
the K-weighting filters of pyloudnorm (MIT), applied as IIR filters with
``torchaudio.functional.lfilter``, the 400 ms / 75 % overlap gating of ``audiotools.core.
loudness.Meter`` and the same float32/float64 arithmetic, so that the result is the same
to the last bit.
"""

from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn.functional as F
import torchaudio

# audiotools.core.effects.EffectMixin.GAIN_FACTOR
_GAIN_FACTOR = np.log(10) / 20
# audiotools.core.loudness.LoudnessMixin.MIN_LOUDNESS
_MIN_LOUDNESS = -70.0
_BLOCK_SIZE = 0.400


def _biquad(G: float, Q: float, fc: float, rate: int, filter_type: str):
    """pyloudnorm.iirfilter.IIRfilter.generate_coefficients for the two K-weighting
    stages: ``(b, a)`` normalized by ``a0``, float64."""
    A = 10 ** (G / 40.0)
    w0 = 2.0 * np.pi * (fc / rate)
    alpha = np.sin(w0) / (2.0 * Q)
    if filter_type == "high_shelf":
        b0 = A * ((A + 1) + (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha)
        b1 = -2 * A * ((A - 1) + (A + 1) * np.cos(w0))
        b2 = A * ((A + 1) + (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha)
        a0 = (A + 1) - (A - 1) * np.cos(w0) + 2 * np.sqrt(A) * alpha
        a1 = 2 * ((A - 1) - (A + 1) * np.cos(w0))
        a2 = (A + 1) - (A - 1) * np.cos(w0) - 2 * np.sqrt(A) * alpha
    elif filter_type == "high_pass":
        b0 = (1 + np.cos(w0)) / 2
        b1 = -(1 + np.cos(w0))
        b2 = (1 + np.cos(w0)) / 2
        a0 = 1 + alpha
        a1 = -2 * np.cos(w0)
        a2 = 1 - alpha
    else:  # pragma: no cover - only the two K-weighting stages are used
        raise ValueError(filter_type)
    return np.array([b0, b1, b2]) / a0, np.array([a0, a1, a2]) / a0


def _k_weighting(rate: int):
    """The K-weighting stages of pyloudnorm's Meter, in order: high shelf, high pass."""
    return [
        _biquad(4.0, 1 / np.sqrt(2), 1500.0, rate, "high_shelf"),
        _biquad(0.0, 0.5, 38.0, rate, "high_pass"),
    ]


def _unfold(input: torch.Tensor, kernel_size: int, stride: int) -> torch.Tensor:
    """julius.core.unfold: frames ``[*, F, kernel_size]``, zero-padding the end so that
    every sample is covered."""
    shape = list(input.shape)
    length = shape.pop(-1)
    n_frames = math.ceil((max(length, kernel_size) - kernel_size) / stride) + 1
    tgt_length = (n_frames - 1) * stride + kernel_size
    padded = F.pad(input, (0, tgt_length - length)).contiguous()
    strides = [padded.stride(dim) for dim in range(padded.dim())]
    assert strides.pop(-1) == 1, "data should be contiguous"
    strides = strides + [stride, 1]
    return padded.as_strided(shape + [n_frames, kernel_size], strides)


def integrated_loudness(data: torch.Tensor, rate: int) -> torch.Tensor:
    """audiotools.core.loudness.Meter.integrated_loudness on the CPU (IIR) path.

    ``data`` is (nb, nt, nch); returns the gated loudness in LUFS, (nb,) float32.
    """
    input_data = data.float()
    nb, nt, nch = input_data.shape
    for b, a in _k_weighting(rate):
        a_coeffs = torch.from_numpy(a).float().to(input_data.device)
        b_coeffs = torch.from_numpy(b).float().to(input_data.device)
        filtered = torchaudio.functional.lfilter(
            input_data.permute(0, 2, 1), a_coeffs, b_coeffs, clamp=False
        )
        input_data = 1.0 * filtered.permute(0, 2, 1)

    G = torch.from_numpy(np.array([1.0, 1.0, 1.0, 1.41, 1.41])).to(input_data.device)
    T_g = _BLOCK_SIZE
    Gamma_a = -70.0

    kernel_size = int(T_g * rate)
    stride = int(T_g * rate * (1.0 - 0.75))
    unfolded = _unfold(input_data.permute(0, 2, 1), kernel_size, stride).transpose(-1, -2)

    z = (1.0 / (T_g * rate)) * unfolded.square().sum(2)
    l = -0.691 + 10.0 * torch.log10((G[None, :nch, None] * z).sum(1, keepdim=True))  # noqa: E741
    l = l.expand_as(z)  # noqa: E741

    z_avg_gated = z
    z_avg_gated[l <= Gamma_a] = 0
    masked = l > Gamma_a
    z_avg_gated = z_avg_gated.sum(2) / masked.sum(2)

    Gamma_r = -0.691 + 10.0 * torch.log10((z_avg_gated * G[None, :nch]).sum(-1)) - 10.0
    Gamma_r = Gamma_r[:, None, None]
    Gamma_r = Gamma_r.expand(nb, nch, l.shape[-1])

    z_avg_gated = z
    z_avg_gated[l <= Gamma_a] = 0
    z_avg_gated[l <= Gamma_r] = 0
    masked = (l > Gamma_a) * (l > Gamma_r)
    z_avg_gated = z_avg_gated.sum(2) / masked.sum(2)

    z_avg_gated = torch.where(z_avg_gated.isnan(), torch.zeros_like(z_avg_gated), z_avg_gated)
    z_avg_gated[z_avg_gated == float("inf")] = float(np.finfo(np.float32).max)
    z_avg_gated[z_avg_gated == -float("inf")] = float(np.finfo(np.float32).min)

    LUFS = -0.691 + 10.0 * torch.log10((G[None, :nch] * z_avg_gated).sum(1))
    return LUFS.float()


def normalize_loudness(audio: torch.Tensor, rate: int, target_db: float) -> torch.Tensor:
    """``AudioSignal(audio, rate).normalize(target_db).ensure_max_of_audio().audio_data``.

    ``audio`` is (nb, nch, nt) float32 on the CPU.
    """
    original_length = audio.shape[-1]
    measured = audio
    if original_length / rate < 0.5:
        # audiotools pads signals shorter than 0.5 s with zeros to measure them.
        measured = F.pad(audio, (0, int((0.5 - original_length / rate) * rate)))
    loudness = integrated_loudness(measured.permute(0, 2, 1), rate)
    loudness = torch.maximum(loudness, torch.ones_like(loudness) * _MIN_LOUDNESS)

    gain = torch.as_tensor(target_db) - loudness
    gain = torch.exp(gain * _GAIN_FACTOR)
    audio = audio * gain[:, None, None]

    peak = audio.abs().max(dim=-1, keepdim=True)[0]
    peak_gain = torch.ones_like(peak)
    peak_gain[peak > 1.0] = 1.0 / peak[peak > 1.0]
    return audio * peak_gain
