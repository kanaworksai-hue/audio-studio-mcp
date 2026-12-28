"""Run speech on its own Metal thread and allocator.

MLX reads its TF32 setting once per process. SA3 can have initialized Metal
before the user asks for fp32 speech. A spawned worker lets both generators
keep their own settings and releases all Metal allocations when unloaded.
"""
from __future__ import annotations

import multiprocessing
import os
from concurrent.futures import ProcessPoolExecutor

_backend = None


def _start(paths, precision, chunk_seconds):
    global _backend
    os.environ["MLX_ENABLE_TF32"] = "0"
    from .mlx_backend import Backend
    _backend = Backend(*paths, precision, chunk_seconds)


def _encode(wave):
    return _backend.encode(wave)


def _predict(*args):
    return _backend.predict(*args)


def _generate(*args, original_text):
    return _backend.generate(*args, original_text=original_text)


class Worker:
    def __init__(self, paths, precision, chunk_seconds):
        self.pool = ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"))
        try:
            self.pool.submit(_start, paths, precision, chunk_seconds).result()
        except BaseException:
            self.close()
            raise

    def encode(self, wave):
        return self.pool.submit(_encode, wave).result()

    def predict(self, *args):
        return self.pool.submit(_predict, *args).result()

    def generate(self, *args, original_text):
        return self.pool.submit(_generate, *args, original_text=original_text).result()

    def close(self):
        self.pool.shutdown()
