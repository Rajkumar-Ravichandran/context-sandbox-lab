"""Context cost proxies (bytes and token estimates)."""

from __future__ import annotations

import math


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return math.ceil(len(text.encode("utf-8")) / 4)


def byte_reduction_ratio(inline_bytes: int, sandbox_bytes: int) -> float:
    if inline_bytes <= 0:
        return 0.0
    return max(0.0, (inline_bytes - sandbox_bytes) / inline_bytes)