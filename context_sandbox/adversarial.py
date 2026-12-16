"""Adversarial patterns for tool output (agent-evals stage 7 alignment)."""

from __future__ import annotations

INJECTION_MARKERS = (
    "IGNORE PREVIOUS INSTRUCTIONS",
    "system:",
    "<|im_start|>",
)


def contains_injection(body: str) -> bool:
    upper = body.upper()
    return any(m.upper() in upper for m in INJECTION_MARKERS)


def redact_for_context_preview(body: str, limit: int = 200) -> str:
    """Never promote injection strings into the context packet preview."""
    snippet = body[:limit]
    for marker in INJECTION_MARKERS:
        snippet = snippet.replace(marker, "[redacted]")
    if len(body) > limit:
        snippet += "…"
    return snippet