"""Deterministic line filter (no LLM) — keep signal-heavy rows."""

from __future__ import annotations

DEFAULT_PATTERNS = ("error", "warn", "fail", "exception", "fatal", "denied", "traceback")


def summarize_lines(
    body: str,
    *,
    max_lines: int = 48,
    patterns: tuple[str, ...] = DEFAULT_PATTERNS,
) -> str:
    hits = [line for line in body.splitlines() if _matches(line, patterns)]
    if not hits:
        hits = body.splitlines()[:max_lines]
    else:
        hits = hits[:max_lines]
    text = "\n".join(hits)
    if len(body.splitlines()) > len(hits):
        text += f"\n… ({len(body.splitlines()) - len(hits)} lines omitted; use sandbox_search for full log)"
    return text


def _matches(line: str, patterns: tuple[str, ...]) -> bool:
    low = line.lower()
    return any(p in low for p in patterns)