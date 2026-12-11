"""One speech runtime per server, serialized on its own device thread."""
from __future__ import annotations

import gc
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures.process import BrokenProcessPool

from .. import gpu
from . import voices
from .text import normalize_reading, segments

_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="speech")
_model = None
_precision = None
_idle = None
_epoch = 0


def _release(epoch=None):
    global _model, _precision, _idle
    if epoch is not None and epoch != _epoch:
        return False
    if _idle is not None:
        _idle.cancel()
        _idle = None
    if _model is None:
        return False
    if hasattr(_model, "close"):
        _model.close()
    _model = _precision = None
    gc.collect()
    if "torch" in sys.modules and sys.platform == "win32":
        sys.modules["torch"].cuda.empty_cache()
    return True


def loaded() -> bool:
    return _model is not None


def release():
    """May be called by another model's owner while it holds the GPU lease."""
    return _pool.submit(_release).result() if _model is not None else False


def _open(precision):
    from .. import speech_setup
    paths = speech_setup.paths_for(precision)
    if sys.platform == "darwin":
        from .mlx_worker import Worker
        return Worker(paths, precision, 5 if precision == "8bit" else 10)
    from .torch_backend import Backend
    return Backend(*paths, precision, 10)


def _use(precision, idle_minutes, operation):
    global _model, _precision, _epoch, _idle
    _epoch += 1
    if _idle is not None:
        _idle.cancel()
        _idle = None
    if _precision != precision:
        _release()
        _model = _open(precision)
        _precision = precision
    try:
        return operation(_model)
    except BrokenProcessPool:
        _release()
        raise RuntimeError("The speech worker stopped unexpectedly. Retry with a lower precision.") from None
    finally:
        if _model is not None and idle_minutes > 0:
            _idle = threading.Timer(idle_minutes * 60, _pool.submit, args=(_release, _epoch))
            _idle.daemon = True
            _idle.start()


def run(sa3, precision, idle_minutes, operation):
    """Called on SA3's worker (when present), so both runtimes keep thread affinity."""
    with gpu.lease():
        if sa3 is not None and sa3.loaded():
            sa3.unload_for_song()
        return _pool.submit(_use, precision, idle_minutes, operation).result()


def speaker(model, voice, reference_paths):
    if voice:
        return voices.load(voice)
    if reference_paths:
        return model.encode(voices.reference_wave(reference_paths))
    return None


def synthesize(model, request, seeds, reference_paths, save):
    import numpy as np

    voice, caption, style = request["voice"], request["voice_caption"], request["style_caption"]
    ref = speaker(model, voice, reference_paths)
    ref_hash = voices.identity(ref) if ref is not None else None
    if "reference_sha256" in request and request["reference_sha256"] != ref_hash:
        raise ValueError("The speaker reference has changed since this recording.")
    reading = normalize_reading(request["text"])
    parts = list(segments(reading, lambda part: model.predict(part, caption, style, ref)))
    if not parts:
        raise ValueError("Speech text contains no utterance.")
    results = []
    for i, seed in enumerate(seeds):
        audio, prefix, previous = [], None, ""
        for j, part in enumerate(parts):
            wave, prefix = model.generate(part, caption, style, ref, prefix,
                                          (seed + j) % (2**32), original_text=previous)
            if wave.ndim != 1 or not len(wave) or not np.isfinite(wave).all():
                raise RuntimeError("Speech model returned empty or non-finite audio.")
            audio.append(wave)
            previous = part
        results.append(save(i, seed, np.concatenate(audio), parts, ref_hash))
    return results
