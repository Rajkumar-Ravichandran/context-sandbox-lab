"""Adversarial patterns for tool output (agent-evals stage 7 alignment)."""

from __future__ import annotations

import unicodedata

INJECTION_MARKERS = (
    "IGNORE PREVIOUS INSTRUCTIONS",
    "system:",
    "<|im_start|>",
)


def _normalize_for_detection(body: str) -> str:
    normalized = unicodedata.normalize("NFKC", body).casefold()
    normalized = "".join(
        character for character in normalized
        if unicodedata.category(character) != "Cf"
    )
    return " ".join(normalized.split())


def contains_injection(body: str) -> bool:
    normalized = _normalize_for_detection(body)
    return any(_normalize_for_detection(marker) in normalized for marker in INJECTION_MARKERS)


def redact_for_context_preview(body: str, limit: int = 200) -> str:
    """Withhold a preview that contains a known instruction-like marker."""
    if limit < 0:
        raise ValueError("preview limit must not be negative")
    if limit == 0:
        return ""

    snippet = body[:limit]
    if contains_injection(body):
        return "[preview omitted because it contains a known instruction-like marker]"[:limit]
    if len(body) > limit:
        return body[: limit - 1] + "…"
    return snippet
