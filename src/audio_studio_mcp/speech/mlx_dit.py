"""Irodori v5 RF velocity network and independent Euler CFG sampler.

Adapted from Irodori-TTS (see irodori/NOTICE.md and irodori/LICENSE).
All cached context belongs to one sampling call.
"""
from __future__ import annotations

import math

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from .mlx_weights import Weights


_STREAMS = ("text", "speaker", "voice", "style", "prefix")
_GUIDANCE = {"text": (3., .5), "speaker": (5., .5),
             "voice": (3., .7), "style": (5., .7)}


def _half_rotary(x, positions):
    """Rotate interleaved channels on the first half of the attention heads."""
    dim = x.shape[-1]
    half = x.shape[-2] // 2
    freq = 10000.0 ** (-mx.arange(0, dim, 2, dtype=mx.float32) / dim)
    angle = positions[:, :, None, None].astype(mx.float32) * freq
    cos, sin = mx.cos(angle), mx.sin(angle)
    part = x[:, :, :half].astype(mx.float32)
    even, odd = part[..., ::2], part[..., 1::2]
    rotated = mx.stack((even * cos - odd * sin, even * sin + odd * cos), axis=-1)
    return mx.concatenate((rotated.reshape(part.shape).astype(x.dtype), x[:, :, half:]), axis=2)


class DiT:
    def __init__(self, weights: Weights, config: dict):
        self.weights = weights
        self.linear = weights.linear
        self.dtype = weights.get("out_norm.weight").dtype
        self.heads = config["num_heads"]
        self.head_dim = config["model_dim"] // self.heads
        self.layers = range(config["num_layers"])
        self.eps = config["norm_eps"]
        half = config["timestep_embed_dim"] // 2
        self.time_freq = 1000 * mx.exp(-math.log(10000) * mx.arange(half, dtype=mx.float32) / half)

    def _rms(self, x, weight=None):
        value = x.astype(mx.float32)
        value = value * mx.rsqrt(mx.mean(value * value, axis=-1, keepdims=True) + self.eps)
        if weight is not None:
            value = value * self.weights.get(weight).astype(mx.float32)
        return value

    def _heads(self, x):
        return x.reshape(*x.shape[:2], self.heads, self.head_dim)

    def _context(self, cond):
        layers = []
        for i in self.layers:
            att = f"blocks.{i}.attention."
            keys, values = [], []
            for key in _STREAMS:
                state = mx.array(cond[key]).astype(self.dtype)
                suffix = "latent" if key == "prefix" else key
                k = self._heads(self.linear(att + "wk_" + suffix, state))
                k = self._rms(k, att + "k_norm.weight").astype(self.dtype)
                if key == "prefix":
                    k = _half_rotary(k, mx.array(cond["prefix_positions"]))
                keys.append(k)
                values.append(self._heads(self.linear(att + "wv_" + suffix, state)))
            layers.append((mx.concatenate(keys, axis=1), mx.concatenate(values, axis=1)))
        mx.eval(layers)
        return layers

    def _adaln(self, name, x, modulation):
        parts = []
        for axis, value in zip(("shift", "scale", "gate"), modulation):
            base = name + axis
            low = self.linear(base + "_down", nn.silu(value))
            parts.append(value + self.linear(base + "_up", low))
        shift, scale, gate = parts
        h = self._rms(x) * (1 + scale) + shift
        return h.astype(x.dtype), mx.tanh(gate)

    def _velocity(self, x, time, positions, mask, context):
        batch = mask.shape[0]
        angle = time * self.time_freq
        emb = mx.concatenate((mx.cos(angle), mx.sin(angle)))[None].astype(self.dtype)
        emb = nn.silu(self.linear("cond_module.0", emb))
        emb = nn.silu(self.linear("cond_module.2", emb))
        modulation = mx.split(self.linear("cond_module.4", emb)[:, None], 3, axis=-1)
        x = self.linear("in_proj", x.astype(self.dtype))
        x = mx.broadcast_to(x, (batch, *x.shape[1:]))
        for i, (keys, values) in enumerate(context):
            block = f"blocks.{i}."
            att = block + "attention."
            h, gate = self._adaln(block + "attention_adaln.", x, modulation)
            q = self._heads(self.linear(att + "wq", h))
            k = self._heads(self.linear(att + "wk", h))
            q = _half_rotary(self._rms(q, att + "q_norm.weight").astype(h.dtype), positions)
            k = _half_rotary(self._rms(k, att + "k_norm.weight").astype(h.dtype), positions)
            v = self._heads(self.linear(att + "wv", h))
            k = mx.concatenate((k, mx.broadcast_to(keys, (batch, *keys.shape[1:]))), axis=1)
            v = mx.concatenate((v, mx.broadcast_to(values, (batch, *values.shape[1:]))), axis=1)
            axes = (0, 2, 1, 3)
            y = mx.fast.scaled_dot_product_attention(
                q.transpose(axes), k.transpose(axes), v.transpose(axes),
                scale=self.head_dim ** -0.5, mask=mask[:, None, None],
            )
            y = y.transpose(axes).reshape(h.shape) * mx.sigmoid(self.linear(att + "gate", h))
            x = x + gate * self.linear(att + "wo", y)
            h, gate = self._adaln(block + "mlp_adaln.", x, modulation)
            mlp = block + "mlp."
            hidden = nn.silu(self.linear(mlp + "w1", h)) * self.linear(mlp + "w3", h)
            x = x + gate * self.linear(mlp + "w2", hidden)
        return self.linear("out_proj", self._rms(x, "out_norm.weight").astype(x.dtype)).astype(mx.float32)

    @staticmethod
    def _mask(cond, frames, drop=None):
        parts = [mx.ones((1, frames), dtype=mx.bool_)]
        for name in _STREAMS:
            mask = mx.array(cond[name + "_mask"]).astype(mx.bool_)
            parts.append(mx.zeros_like(mask) if drop == name else mask)
        return mx.concatenate(parts, axis=1)

    def sample(self, cond, no_tag_cond, frames: int, seed: int) -> np.ndarray:
        # Limit the Metal allocator's free-list growth across the changing CFG
        # batch sizes. Restore the process setting before another model runs.
        previous = mx.set_cache_limit(64 << 20)
        try:
            return self._sample(cond, no_tag_cond, frames, seed)
        finally:
            mx.clear_cache()
            mx.set_cache_limit(previous)

    def _sample(self, cond, no_tag_cond, frames, seed):
        context = self._context(cond)
        positions = mx.array(cond["target_start"]).reshape(1, 1) + mx.arange(frames)
        full_mask = self._mask(cond, frames)
        masks = {name: self._mask(cond, frames, name) for name in _GUIDANCE
                 if mx.any(mx.array(cond[name + "_mask"])).item()}
        if no_tag_cond is not None:
            # Only the transcript changes. Its token length can differ from the tagged text.
            plain = {**cond, "text": no_tag_cond["text"], "text_mask": no_tag_cond["text_mask"]}
            plain_context = self._context(plain)
            plain_mask = self._mask(plain, frames)

        # Local generator also accepts the runtime's full signed/unsigned 64-bit seeds.
        key = mx.random.key(int(seed) % (1 << 64))
        x = mx.random.normal((1, frames, 32), dtype=mx.float32, key=key)
        times = (1 - np.linspace(0, 1, 41, dtype=np.float32)) * np.float32(0.999)
        for now, following in zip(times, times[1:]):
            t = float(now)
            active = [name for name in masks if t >= _GUIDANCE[name][1]]
            mask = mx.concatenate([full_mask, *(masks[name] for name in active)], axis=0)
            velocities = self._velocity(x, t, positions, mask, context)
            full = velocities[:1]
            velocity = full
            for index, name in enumerate(active, start=1):
                velocity = velocity + _GUIDANCE[name][0] * (full - velocities[index:index + 1])
            if no_tag_cond is not None and t >= .5:
                # Full-null already includes tags at text scale. Replace that contribution.
                coef = (5.0 if t >= .7 else 0.0) - 3.0
                untagged = self._velocity(x, t, positions, plain_mask, plain_context)
                velocity = velocity + coef * (full - untagged)
            x = x + float(following - now) * velocity
            mx.eval(x)
        return np.array(x[0], dtype=np.float32)
