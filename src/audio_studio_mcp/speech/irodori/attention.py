"""Masked self-attention for the reference and preceding-audio encoders.

Boolean key-padding masks make ``F.scaled_dot_product_attention`` ineligible for
the FlashAttention backend; on CUDA the masked call runs with a cuDNN-first
backend priority, which is markedly faster than the default dispatch for
bool-masked inputs. The diffusion blocks do not use it: condition dropout leaves
holes in their key masks.

All helpers take tensors in (B, S, H, D) layout.

Invariant: key-padding masks passed here are prefix-contiguous (right padding).

Set ``IRODORI_SDPA_CUDNN=0`` to drop cuDNN from the SDPA priority.

Audio Studio MCP: the upstream FlashAttention-3 varlen path (fp16/bf16 on Hopper+)
is left out, since this package runs the model in FP32 only.
"""

from __future__ import annotations

import os

import torch
import torch.nn.functional as F
from torch.nn.attention import SDPBackend, sdpa_kernel

# cuDNN handles bool-masked SDPA well on Ampere+; keep the standard fallbacks
# behind it for shapes/dtypes it rejects.
_SDPA_PRIORITY = [
    SDPBackend.CUDNN_ATTENTION,
    SDPBackend.EFFICIENT_ATTENTION,
    SDPBackend.MATH,
]


def _sdpa_priority() -> list[SDPBackend]:
    # cuDNN builds an execution plan per new shape, which dominates variable-length inference.
    if os.environ.get("IRODORI_SDPA_CUDNN", "").strip() == "0":
        return _SDPA_PRIORITY[1:]
    return _SDPA_PRIORITY


def _sdpa(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    attn_mask: torch.Tensor | None,
) -> torch.Tensor:
    y = F.scaled_dot_product_attention(
        q.transpose(1, 2),
        k.transpose(1, 2),
        v.transpose(1, 2),
        attn_mask=attn_mask,
        is_causal=False,
    )
    return y.transpose(1, 2)


def masked_sdpa(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    attn_mask: torch.Tensor | None,
) -> torch.Tensor:
    """SDPA in (B, S, H, D) layout with the masked-attention backend priority."""
    if attn_mask is None or not q.is_cuda:
        return _sdpa(q, k, v, attn_mask)
    with sdpa_kernel(_sdpa_priority(), set_priority=True):
        return _sdpa(q, k, v, attn_mask)


def prefix_key_mask_attention(
    q: torch.Tensor,
    k: torch.Tensor,
    v: torch.Tensor,
    key_mask: torch.Tensor | None,
) -> torch.Tensor:
    """
    Self-attention with a shared prefix-contiguous key/query padding mask.

    q, k, v: (B, S, H, D); key_mask: (B, S) bool or None.

    Output matches SDPA-with-bool-mask semantics on valid rows; rows whose mask is
    entirely False yield zeros, provided their inputs are zero, which the callers
    guarantee.
    """
    if key_mask is None:
        # No mask: the default dispatch already picks FlashAttention.
        return _sdpa(q, k, v, None)
    # Guarantee >=1 valid key per row (sync-free). The efficient backend returns
    # zeros for fully masked rows but cuDNN does not promise that; redirecting
    # empty rows to position 0 keeps them finite, and callers only ever produce
    # such rows with zeroed inputs, so the result stays zero.
    safe_mask = key_mask.clone()
    safe_mask[:, 0] |= ~key_mask.any(dim=1)
    return masked_sdpa(q, k, v, safe_mask[:, None, None, :])
