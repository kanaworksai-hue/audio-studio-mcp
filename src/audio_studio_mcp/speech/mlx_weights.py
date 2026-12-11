"""Lazy Irodori safetensor access and bounded-memory Mac tier conversion."""
from __future__ import annotations

import json
import math
import re
import struct
from pathlib import Path

import numpy as np

_DTYPES = {f"{prefix}{bits}": np.dtype(f"<{kind}{bits // 8}")
           for prefix, kind, widths in (("I", "i", (8, 16, 32, 64)),
                                        ("U", "u", (8, 16, 32, 64)),
                                        ("F", "f", (16, 32, 64)))
           for bits in widths}
_DTYPES["BOOL"] = np.dtype(bool)
_LINEAR = re.compile(
    r"(?:blocks\.\d+\.(?:attention\.(?:gate|w[qo]|w[kv](?:_latent|_speaker|_style|_text|_voice)?)"
    r"|mlp\.w[123]|(?:attention|mlp)_adaln\.(?:gate|scale|shift)_(?:down|up))"
    r"|pretrained_(?:text|caption)_backbone\.backbone\.layers\.\d+\."
    r"(?:attn\.(?:Wo|Wqkv)|mlp\.(?:Wi|Wo)))\.weight"
)


class _File:
    def __init__(self, path: Path):
        self.path = Path(path)
        with self.path.open("rb") as f:
            length, = struct.unpack("<Q", f.read(8))
            if length > 100_000_000:
                raise ValueError("Invalid safetensors header size")
            self.header = json.loads(f.read(length))
        self.start = 8 + length
        self.metadata = self.header.pop("__metadata__", {})
        size = self.path.stat().st_size - self.start
        for entry in self.header.values():
            first, last = entry["data_offsets"]
            shape = entry["shape"]
            expected = math.prod(shape) * _DTYPES[entry["dtype"]].itemsize
            if min(shape, default=0) < 0 or not 0 <= first <= last <= size or last-first != expected:
                raise ValueError(f"Invalid tensor range in {self.path}")

    def array(self, name):
        entry = self.header[name]
        shape = tuple(entry["shape"])
        dtype = _DTYPES[entry["dtype"]]
        if not math.prod(shape):
            return np.empty(shape, dtype)
        return np.memmap(self.path, dtype, "r", self.start + entry["data_offsets"][0], shape)


class Weights:
    """Each caller owns the MLX tensors it requests. No model-wide tensor cache."""
    def __init__(self, model_path: Path, precision: str):
        if precision not in ("fp32", "16bit", "8bit"):
            raise ValueError(f"Unknown precision {precision!r}")
        self._file = _File(model_path)
        self.metadata = self._file.metadata

    def has(self, name):
        return name in self._file.header

    def get(self, name):
        import mlx.core as mx
        return mx.array(self._file.array(name))

    def rows(self, name, ids):
        """Gather token rows on the host before copying them to Metal."""
        import mlx.core as mx
        return mx.array(self._file.array(name)[ids])

    def linear(self, name, x):
        import mlx.core as mx
        weight = self.get(name + ".weight")
        if self.has(name + ".scales"):
            scales = self.get(name + ".scales")
            y = mx.quantized_matmul(x.astype(scales.dtype), weight, scales,
                                    self.get(name + ".biases"), transpose=True,
                                    group_size=64, bits=8, mode="affine")
        else:
            y = x.astype(weight.dtype) @ weight.T
        return y + self.get(name + ".bias") if self.has(name + ".bias") else y


def convert(source: Path, destination: Path, precision: str) -> None:
    """Write an unpublished staging file. Only a few MiB of activations are live."""
    if precision not in ("16bit", "8bit"):
        raise ValueError("Conversion requires 16bit or 8bit")
    src = _File(source)
    header = {}
    packed = set()
    for name, entry in src.header.items():
        shape = entry["shape"]
        dtype = entry["dtype"]
        if (precision == "8bit" and dtype.startswith("F") and _LINEAR.fullmatch(name)
                and len(shape) == 2 and shape[1] % 64 == 0):
            rows, cols = shape
            packed.add(name)
            header[name] = dict(dtype="U32", shape=[rows, cols // 4])
            for suffix in (".scales", ".biases"):
                header[name.removesuffix(".weight") + suffix] = dict(dtype="F16", shape=[rows, cols // 64])
        else:
            header[name] = dict(dtype="F16" if dtype.startswith("F") else dtype, shape=shape)

    end = 0
    for entry in sorted(header.values(), key=lambda e: -_DTYPES[e["dtype"]].itemsize):
        size = math.prod(entry["shape"]) * _DTYPES[entry["dtype"]].itemsize
        entry["data_offsets"] = [end, end + size]
        end += size
    raw = json.dumps({"__metadata__": src.metadata, **header}, separators=(",", ":")).encode()
    raw += b" " * (-len(raw) % 8)
    start = 8 + len(raw)
    with destination.open("xb") as out:
        out.write(struct.pack("<Q", len(raw)) + raw)
        out.truncate(start + end)

    def mapped(key):
        entry = header[key]
        return np.memmap(destination, _DTYPES[entry["dtype"]], "r+",
                         start + entry["data_offsets"][0], tuple(entry["shape"]))

    for name in src.header:
        data = src.array(name)
        if not data.size:
            continue
        out = mapped(name)
        if name not in packed:
            step = 1 << 20
            for pos in range(0, data.size, step):
                out.reshape(-1)[pos:pos+step] = data.reshape(-1)[pos:pos+step]
            continue
        import mlx.core as mx
        prefix = name.removesuffix(".weight")
        scales = mapped(prefix + ".scales")
        biases = mapped(prefix + ".biases")
        for pos in range(0, data.shape[0], 128):
            rows = slice(pos, pos + 128)
            q, s, b = mx.quantize(mx.array(data[rows].astype(np.float16)),
                                  group_size=64, bits=8, mode="affine", stream=mx.cpu)
            out[rows], scales[rows], biases[rows] = np.asarray(q), np.asarray(s), np.asarray(b)
