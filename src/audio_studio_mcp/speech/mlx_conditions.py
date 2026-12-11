"""Single-utterance MLX conditioning for Irodori-TTS v5 Small.

CFG drops text, speaker, voice or style by clearing its mask. Prefix positions
and target_start stay fixed across branches. The checkpoint's learned null
speaker is private to duration prediction; DiT has no null speaker embedding.
"""
from __future__ import annotations

import json
from pathlib import Path

import mlx.core as mx
import mlx.nn as nn
import numpy as np
from tokenizers import AddedToken, Tokenizer

from .irodori.text_normalization import normalize_text, tag_dropout_text
from .mlx_weights import Weights


def _layout(ids, codes, pairs):
    """Single-row counterpart of the training duration layout, on host token IDs."""
    size = len(ids)
    index = np.arange(size)
    has_bracket = codes != 0
    opens = (codes & 1) != 0
    close_first = (codes & 2) != 0
    inside_after = (codes & 4) != 0
    last = np.maximum.accumulate(np.where(has_bracket, index, -1))
    inside = (last >= 0) & inside_after[last]
    following = np.minimum.accumulate(np.where(has_bracket, index, size)[::-1])[::-1]
    following = np.r_[following[1:], size]
    next_closes = (following < size) & close_first[following.clip(max=size - 1)]
    closed = opens & np.where(inside_after, next_closes, (codes & 8) != 0)
    last_open = np.maximum.accumulate(np.where(opens, index, -1))
    member = (np.r_[False, inside[:-1]] | opens) & (last_open >= 0) & closed[last_open]
    units = np.where(member, np.cumsum(member & opens) - 1, -1)
    silent = member.copy()
    sources = np.full((size, len(pairs)), -1, dtype=np.int32)
    for column, (opening, closing) in enumerate(pairs):
        stack = []
        for i, token in enumerate(ids):
            if token == opening:
                stack.append(i)
                silent[i] = True
            elif token == closing:
                if stack:
                    stack.pop()
                silent[i] = True
            elif stack:
                sources[i, column] = stack[-1]
    return silent, units, sources


def _attention(q, k, v, *, traditional, base, mask=None):
    """Rotate Q/K and attend. Inputs B,H,T,D; output B,T,H*D."""
    def rotate(x):
        return mx.fast.rope(x, x.shape[-1], traditional=traditional, base=base,
                            scale=1.0, offset=0)

    out = mx.fast.scaled_dot_product_attention(
        rotate(q), rotate(k), v, scale=q.shape[-1] ** -0.5, mask=mask
    )
    return out.transpose(0, 2, 1, 3).reshape(out.shape[0], out.shape[2], -1)


class Conditions:
    def __init__(self, model_path: Path, tokenizer_dir: Path, precision: str):
        self.weights = Weights(model_path, precision)
        metadata = self.weights.metadata
        self.cfg = json.loads(metadata["config_json"])
        self.bert = json.loads(metadata["text_encoder_config_json"])
        self.tokenizer = Tokenizer.from_file(str(Path(tokenizer_dir) / "tokenizer.json"))
        self.tokenizer.no_padding()
        self.tokenizer.no_truncation()
        tokens = self.cfg["text_special_tokens"]
        self.tokenizer.add_special_tokens([
            AddedToken(t, normalized=False, special=True) for t in tokens
        ])
        token_ids = {t: self.tokenizer.token_to_id(t) for t in tokens}
        base = self.cfg["text_vocab_size"]
        if list(token_ids.values()) != list(range(base, base + len(tokens))):
            raise ValueError("Control token IDs do not match checkpoint")
        self.pairs = [(i, token_ids["</" + t[1:]]) for t, i in token_ids.items()
                      if "</" + t[1:] in token_ids]

    def _ids(self, text, name):
        ids = self.tokenizer.encode(text, add_special_tokens=False).ids
        if self.cfg["text_add_bos"]:
            ids.insert(0, self.bert["bos_token_id"])
        limit = self.cfg[f"max_{name}_len"]
        if not 1 <= len(ids) <= limit:
            raise ValueError(f"{name} has {len(ids)} tokens, expected 1 to {limit}")
        return ids

    def _rms(self, name, x):
        weight = self.weights.get(name + ".weight")
        # Per-head scales have shape (heads, head_dim); normalize only head_dim.
        if weight.ndim == 1:
            return mx.fast.rms_norm(x, weight, self.cfg["norm_eps"])
        y = mx.fast.rms_norm(x.astype(mx.float32), None, self.cfg["norm_eps"])
        return (y * weight).astype(x.dtype)

    def _swiglu(self, name, x):
        linear = self.weights.linear
        return linear(name + ".w2", nn.silu(linear(name + ".w1", x)) * linear(name + ".w3", x))

    def _text(self, ids, name):
        branch = "caption" if name == "voice" else name
        backbone = "text" if name == "text" else "caption"
        root = f"pretrained_{backbone}_backbone.backbone"
        linear = self.weights.linear
        heads = self.bert["num_attention_heads"]

        def norm(name, x):
            return mx.fast.layer_norm(x, self.weights.get(name + ".weight"), None,
                                      self.bert["norm_eps"])

        x = self.weights.rows(root + ".embeddings.tok_embeddings.weight", ids)[None]
        x = norm(root + ".embeddings.norm", x)
        pos = mx.arange(len(ids))
        local = mx.abs(pos[:, None] - pos) <= self.bert["local_attention"] // 2
        for i, kind in enumerate(self.bert["layer_types"]):
            layer = f"{root}.layers.{i}"
            h = norm(layer + ".attn_norm", x) if i else x
            qkv = linear(layer + ".attn.Wqkv", h)
            q, k, v = (part.reshape(1, len(ids), heads, -1).transpose(0, 2, 1, 3)
                       for part in mx.split(qkv, 3, axis=-1))
            h = _attention(q, k, v, traditional=False,
                           base=self.bert["rope_parameters"][kind]["rope_theta"],
                           mask=local if kind == "sliding_attention" else None)
            x = x + linear(layer + ".attn.Wo", h)
            h = norm(layer + ".mlp_norm", x)
            value, gate = mx.split(linear(layer + ".mlp.Wi", h), 2, axis=-1)
            x = x + linear(layer + ".mlp.Wo", nn.gelu(value) * gate)
            # Release this layer's mapped weights before opening the next one.
            mx.eval(x)

        x = norm(root + ".final_norm", x)
        proj = branch + "_encoder"
        residual = nn.silu(linear(proj + ".residual_up", self._rms(proj + ".residual_norm", x)))
        x = linear(proj + ".projector", x) + linear(proj + ".residual_down", residual)
        return self._rms(branch + "_norm", x)

    def _latent(self, name, latent, dtype):
        dim = self.cfg[name + "_dim"]
        patch = self.cfg[name + "_patch_size"]
        heads = self.cfg[name + "_heads"]
        if latent is not None and (latent.ndim != 2 or latent.shape[1] != self.cfg["latent_dim"]):
            raise ValueError(f"{name} latent must be (frames, {self.cfg['latent_dim']})")
        if latent is None or len(latent) == 0:
            width = 2 if name == "speaker" else 1
            return mx.zeros((1, width, dim), dtype), mx.zeros((1, width), mx.bool_)
        x = mx.array(latent).astype(dtype)
        x = mx.pad(x, ((0, -len(latent) % patch), (0, 0))).reshape(1, -1, patch * x.shape[-1])
        encoder = name + "_encoder"
        linear = self.weights.linear
        x = linear(encoder + ".in_proj", x) / 6
        for i in range(self.cfg[name + "_layers"]):
            block = f"{encoder}.blocks.{i}"
            attn = block + ".attention"
            h = self._rms(block + ".attention_norm", x)
            q, k, v = (linear(attn + ".w" + key, h).reshape(1, x.shape[1], heads, -1)
                       for key in "qkv")
            q = self._rms(attn + ".q_norm", q)
            k = self._rms(attn + ".k_norm", k)
            y = _attention(*(a.transpose(0, 2, 1, 3) for a in (q, k, v)),
                           traditional=True, base=10000.0)
            x = x + linear(attn + ".wo", y * mx.sigmoid(linear(attn + ".gate", h)))
            x = x + self._swiglu(block + ".mlp", self._rms(block + ".mlp_norm", x))
            mx.eval(x)
        x = self._rms(name + "_norm", x)
        if name == "speaker":
            x = mx.concatenate([x.mean(axis=1, keepdims=True), x], axis=1)
        return x, mx.ones(x.shape[:2], mx.bool_)

    def _duration(self, cond, ids, has_speaker):
        root = "duration_predictor."
        linear = self.weights.linear
        speaker = (cond["speaker"][:, :1] if has_speaker else
                   self.weights.get(root + "null_speaker").reshape(1, 1, -1))
        # Missing captions are represented by all-zero states.
        voice = nn.silu(cond["voice"].mean(axis=1, keepdims=True))
        style = nn.silu(cond["style"].mean(axis=1, keepdims=True))
        speaker = nn.silu(speaker)
        x = linear(root + "token_input_proj", cond["text"])
        for i in range(self.cfg["duration_layers"]):
            block = root + f"token_blocks.{i}"
            mod = (linear(block + ".modulation", speaker)
                   + linear(block + ".voice_modulation", voice)
                   + linear(block + ".style_modulation", style))
            shift, scale, gate = mx.split(mod, 3, axis=-1)
            h = self._rms(block + ".norm", x) * (1 + scale) + shift
            x = x + mx.tanh(gate) * self._swiglu(block + ".mlp", h)
        x = x[0]

        def logits(name, states):
            h = self._rms(root + name + "_norm", states)
            return linear(root + name + "_proj", h)[..., 0].astype(mx.float32)

        frames = nn.softplus(logits("token_out", x))
        codes = self.weights.get(root + "bracket_codes")[mx.array(ids)]
        silent, units, sources = _layout(ids, np.asarray(codes.astype(mx.int32)), self.pairs)
        if (sources >= 0).any():
            rate = linear(root + "scope_rate_out_proj", self._rms(root + "scope_rate_norm", x))
            gathered = rate[:, 0].astype(mx.float32)[mx.array(sources.clip(min=0))]
            log_rate = mx.where(mx.array(sources >= 0), gathered, 0).sum(axis=1)
            frames = frames * mx.exp(mx.clip(log_rate, -3, 3))
        total = mx.where(mx.array(silent), 0, frames).sum()
        if units.max() >= 0:
            means = [x[mx.array(np.flatnonzero(units == unit).astype(np.int32))]
                     .astype(mx.float32).mean(axis=0) for unit in range(int(units.max()) + 1)]
            pooled = mx.stack(means).astype(x.dtype)
            total = total + nn.softplus(logits("unit_out", pooled)).sum()
        return float(total.item())

    def prepare(self, text: str, voice_caption: str, style_caption: str,
                reference: np.ndarray | None, prefix: np.ndarray | None, original_text: str = ""):
        text = normalize_text(text, preserve_tags=True).strip()
        if not text:
            raise ValueError("Transcript is empty after normalization")
        ids = self._ids(text, "text")
        state = self._text(ids, "text")
        cond = {"text": state, "text_mask": mx.ones(state.shape[:2], mx.bool_)}
        for name, caption in (("voice", voice_caption), ("style", style_caption)):
            tokens = self._ids(name.title() + ": " + caption, name)
            present = bool(caption.strip())
            cond[name] = (self._text(tokens, name) if present else
                          mx.zeros((1, len(tokens), self.cfg["caption_dim"]), state.dtype))
            cond[name + "_mask"] = mx.full((1, len(tokens)), present, mx.bool_)
        for name, latent in (("speaker", reference), ("prefix", prefix)):
            cond[name], cond[name + "_mask"] = self._latent(name, latent, state.dtype)
        cond["prefix_positions"] = mx.arange(cond["prefix"].shape[1])[None] * self.cfg["prefix_patch_size"]
        cond["target_start"] = mx.array([0 if prefix is None else len(prefix)])
        frames = self._duration(cond, ids, reference is not None and len(reference) > 0)

        if original_text:
            text = normalize_text(original_text, preserve_tags=True) + text
            state = self._text(self._ids(text, "text"), "text")
            cond.update(text=state, text_mask=mx.ones(state.shape[:2], mx.bool_))
        plain = tag_dropout_text(text)
        no_tag = None
        if plain is not None:
            other = self._text(self._ids(plain, "text"), "text")
            no_tag = dict(cond, text=other, text_mask=mx.ones(other.shape[:2], mx.bool_))
            width = max(state.shape[1], other.shape[1])
            for branch in (cond, no_tag):
                pad = width - branch["text"].shape[1]
                if pad:
                    branch["text"] = mx.pad(branch["text"], ((0, 0), (0, pad), (0, 0)))
                    branch["text_mask"] = mx.pad(branch["text_mask"], ((0, 0), (0, pad)))
        mx.eval(list(cond.values()))
        if no_tag is not None:
            mx.eval(no_tag["text"], no_tag["text_mask"])
        return cond, no_tag, frames
