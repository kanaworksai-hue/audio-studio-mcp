"""K-weighting biquads used by reference speech normalization (see NOTICE.md)."""
import numpy as np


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


def k_weighting(rate: int):
    """The K-weighting stages of pyloudnorm's Meter, in order: high shelf, high pass."""
    return [
        _biquad(4.0, 1 / np.sqrt(2), 1500.0, rate, "high_shelf"),
        _biquad(0.0, 0.5, 38.0, rate, "high_pass"),
    ]
