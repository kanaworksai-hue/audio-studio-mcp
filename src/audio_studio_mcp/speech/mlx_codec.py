"""MLX inference for Aratako/Semantic-DACVAE-Japanese-32dim at 48 kHz."""

from __future__ import annotations

from collections import OrderedDict
from contextlib import contextmanager
from dataclasses import dataclass
import hashlib
import io
import math
from pathlib import Path
import pickle
from zipfile import ZIP_STORED, ZipFile

import mlx.core as mx
import numpy as np


_RATES = (2, 8, 10, 12)
_HOP = math.prod(_RATES)
_FPS = 48000 // _HOP
# Pin the protocol-2 tensor directory (not the audio weights) of revision
# 47376ee24834d7a05a48ebabfe3cde29b3c5e214 before interpreting any opcodes.
_DIRECTORY_SHA256 = "faa1c1b3d304805b669f3a32ef635b794b86948c0e564a4f6e1b1c962cfece46"
_FLOAT_STORAGE = object()


@dataclass(frozen=True)
class _Tensor:
    key: str
    shape: tuple[int, ...]
    offset: int
    storage_size: int


def _tensor(storage, offset, shape, strides, requires_grad, hooks):
    key, count = storage
    size = 1
    for dim, stride in zip(reversed(shape), reversed(strides)):
        if dim <= 0 or stride != size:
            raise ValueError("Expected contiguous codec weights")
        size *= dim
    if len(shape) != len(strides) or offset < 0 or offset + size > count:
        raise ValueError("Unsupported tensor storage view")
    return _Tensor(key, shape, offset, count)


class _DirectoryReader(pickle.Unpickler):
    def find_class(self, module, name):
        allowed = {
            ("torch", "FloatStorage"): _FLOAT_STORAGE,
            ("torch._utils", "_rebuild_tensor_v2"): _tensor,
            ("collections", "OrderedDict"): OrderedDict,
        }
        try:
            return allowed[module, name]
        except KeyError:
            raise pickle.UnpicklingError("Unsupported codec checkpoint global") from None

    def persistent_load(self, pid):
        kind, dtype, key, location, count = pid
        if kind != "storage" or dtype is not _FLOAT_STORAGE or not key.isdecimal():
            raise ValueError("Unsupported codec storage")
        return key, count


def _read(archive, name, size):
    info = archive.getinfo("weights/" + name)
    if info.compress_type != ZIP_STORED or info.file_size != size:
        raise ValueError(f"Invalid size or compression for {name}")
    return archive.read(info)


class _Network:
    """Materialize only tensors visited by the active inference path."""

    def __init__(self, archive):
        self.archive = archive
        if _read(archive, "version", 2) != b"3\n" or _read(archive, "byteorder", 6) != b"little":
            raise ValueError("Unsupported codec archive format")
        directory = _read(archive, "data.pkl", 58461)
        if hashlib.sha256(directory).hexdigest() != _DIRECTORY_SHA256:
            raise ValueError("Expected the official 48 kHz 32-dimensional codec tensor directory")
        self.tensors = _DirectoryReader(io.BytesIO(directory)).load()["state_dict"]
        self.weights = {}
        self.alphas = {}

    def array(self, name):
        tensor = self.tensors[name]
        raw = _read(self.archive, "data/" + tensor.key, 4 * tensor.storage_size)
        return np.frombuffer(
            raw, dtype="<f4", count=math.prod(tensor.shape), offset=4 * tensor.offset
        ).reshape(tensor.shape)

    def snake(self, x, name):
        if name not in self.alphas:
            self.alphas[name] = mx.array(self.array(name + ".alpha").reshape(-1))
        alpha = self.alphas[name]
        return x + mx.square(mx.sin(x * alpha)) / (alpha + 1e-9)

    def conv(self, x, name, stride=1, dilation=1, transpose=False):
        if name not in self.weights:
            v = self.array(name + ".weight_v")
            g = self.array(name + ".weight_g")
            norm = np.linalg.norm(v.reshape(v.shape[0], -1), axis=1)
            weight = v * (g / norm[:, None, None])
            # ConvTranspose1d stores IOk, regular convolution stores OIk.
            axes = (1, 2, 0) if transpose else (0, 2, 1)
            kernel = mx.array(np.ascontiguousarray(weight.transpose(axes)))
            self.weights[name] = kernel, mx.array(self.array(name + ".bias"))
        kernel, bias = self.weights[name]
        if transpose:  # All official upsampling strides are even.
            return mx.conv_transpose1d(x, kernel, stride=stride, padding=stride // 2) + bias
        pad = (kernel.shape[1] - stride) * dilation // 2
        return mx.conv1d(x, kernel, stride=stride, padding=pad, dilation=dilation) + bias

    def residual(self, x, name, dilation):
        y = self.snake(x, name + ".block.0")
        y = self.conv(y, name + ".block.1", dilation=dilation)
        y = self.snake(y, name + ".block.2")
        return x + self.conv(y, name + ".block.3")

    def encode(self, x):
        for i, stride in enumerate(_RATES, 1):
            block = f"encoder.block.{i}.block"
            channels = self.tensors[block + ".4.bias"].shape[0]
            length = x.shape[1] // stride
            step = max(1, (1 << 19) // (stride * channels))
            halo = 1 + math.ceil((3 * (1 + 3 + 9) + (3 if i == 1 else 0)) / stride)
            out = np.empty((1, length, channels), np.float32)
            for start in range(0, length, step):
                end = min(length, start + step)
                lo, hi = max(0, start - halo), min(length, end + halo)
                tile = mx.array(x[:, lo * stride:hi * stride])
                if i == 1:
                    tile = self.conv(tile, "encoder.block.0")
                for j, dilation in enumerate((1, 3, 9)):
                    tile = self.residual(tile, f"{block}.{j}", dilation)
                tile = self.conv(self.snake(tile, block + ".3"), block + ".4", stride=stride)
                out[:, start:end] = np.asarray(tile[:, start - lo:end - lo])
            x = out
        x = self.snake(mx.array(x), "encoder.block.5")
        x = self.conv(x, "encoder.block.6")
        return self.conv(x, "quantizer.in_proj")[0, :, :32]

    def decode(self, x):
        x = self.conv(self.conv(x, "quantizer.out_proj"), "decoder.model.0")
        for i, stride in enumerate(reversed(_RATES), 1):
            block = f"decoder.model.{i}.block"
            last = i == len(_RATES)
            channels = self.tensors[block + ".1.bias"].shape[0]
            # The high-rate dilated convolutions otherwise materialize a very large
            # Metal scratch buffer. Tile each block and keep only its central samples.
            step = max(1, (1 << 19) // (stride * channels))
            # Each of the three 7-tap residual convolutions adds 3*dilation
            # samples on either side. Include the upsampler and final 7-tap head.
            halo = 1 + math.ceil((3 * (1 + 3 + 9) + (3 if last else 0)) / stride)
            length = x.shape[1]
            out = np.empty((1, length * stride, 1 if last else channels), np.float32)
            for start in range(0, length, step):
                end = min(start + step, length)
                lo, hi = max(0, start - halo), min(length, end + halo)
                tile = self.snake(mx.array(x[:, lo:hi]), block + ".0")
                tile = self.conv(tile, block + ".1", stride=stride, transpose=True)
                for j, dilation in ((4, 1), (5, 3), (8, 9)):
                    tile = self.residual(tile, f"{block}.{j}", dilation)
                if last:
                    head = "decoder.wm_model.encoder_block.pre"
                    tile = mx.tanh(self.conv(self.snake(tile, head + ".0"), head + ".1"))
                out[:, start * stride:end * stride] = np.asarray(
                    tile[:, (start - lo) * stride:(end - lo) * stride])
            x = out
        return x[0, :, 0]


class Codec:
    def __init__(self, codec_path: Path, chunk_seconds: int):
        path = Path(codec_path)
        self.path = path / "weights.pth" if path.is_dir() else path
        if not isinstance(chunk_seconds, int) or chunk_seconds < 1:
            raise ValueError("chunk_seconds must be a positive integer")
        self.chunk_frames = chunk_seconds * _FPS

    @contextmanager
    def _network(self):
        with ZipFile(self.path) as archive:
            network = _Network(archive)
            previous_limit = mx.set_cache_limit(64 << 20)
            try:
                mx.clear_cache()
                yield network
            finally:
                network.weights.clear()
                network.alphas.clear()
                mx.clear_cache()
                mx.set_cache_limit(previous_limit)

    def _windows(self, frames):
        for start in range(0, frames, self.chunk_frames):
            end = min(start + self.chunk_frames, frames)
            yield start, end, max(0, start - _FPS), min(frames, end + _FPS)

    def encode(self, wave: np.ndarray) -> np.ndarray:
        """Return the deterministic posterior mean for normalized mono 48 kHz audio."""
        wave = np.asarray(wave, dtype=np.float32)
        if wave.ndim != 1:
            raise ValueError("Expected a mono waveform of shape (samples,)")
        if wave.size % _HOP:
            wave = np.pad(wave, (0, -wave.size % _HOP), mode="reflect")
        frames = wave.size // _HOP
        result = np.empty((frames, 32), dtype=np.float32)
        if frames:
            with self._network() as net:
                for start, end, lo, hi in self._windows(frames):
                    x = mx.array(wave[None, lo * _HOP:hi * _HOP, None])
                    result[start:end] = np.asarray(net.encode(x)[start - lo:end - lo])
        return result

    def decode(self, latents: np.ndarray) -> np.ndarray:
        """Decode in float32 with one second of context on each interior edge."""
        latents = np.asarray(latents, dtype=np.float32)
        if latents.ndim != 2 or latents.shape[1] != 32:
            raise ValueError("Expected latents of shape (frames, 32)")
        frames = len(latents)
        result = np.empty(frames * _HOP, dtype=np.float32)
        if frames:
            with self._network() as net:
                for start, end, lo, hi in self._windows(frames):
                    x = mx.array(latents[None, lo:hi])
                    y = net.decode(x)[(start - lo) * _HOP:(end - lo) * _HOP]
                    result[start * _HOP:end * _HOP] = np.asarray(y)
                    del y
        return result
