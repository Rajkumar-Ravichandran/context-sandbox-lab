"""Context reduction strategies (compare inline vs sandbox)."""

from __future__ import annotations

from enum import Enum

from context_sandbox.benchmark_bridge import (
    calls_byte_total,
    evidence_recall,
    sandbox_metadata_calls,
    sandbox_strategy_calls,
)
from context_sandbox.metrics import byte_reduction_ratio, estimate_tokens
from context_sandbox.summarize import summarize_lines


class Strategy(str, Enum):
    FULL_INLINE = "full-inline"
    TRUNCATE_512 = "truncate-512"
    SANDBOX_META = "sandbox-meta"
    SANDBOX_FTS = "sandbox-fts"
    SUMMARIZE_LINES = "summarize-lines"


def strategy_calls(
    strategy: Strategy,
    body: str,
    required_evidence: list[str],
    retrieval_queries: list[str] | None = None,
) -> list[str]:
    if strategy == Strategy.FULL_INLINE:
        return [body]
    if strategy == Strategy.TRUNCATE_512:
        return [body[:512] + ("…" if len(body) > 512 else "")]
    if strategy == Strategy.SANDBOX_META:
        return sandbox_metadata_calls(
            body,
            preview_chars=0,
            stable_handle="tool://tool/bench0000000",
        )
    if strategy == Strategy.SANDBOX_FTS:
        return sandbox_strategy_calls(
            body,
            retrieval_queries or required_evidence,
            preview_chars=0,
            stable_handle="tool://tool/bench0000000",
        )
    if strategy == Strategy.SUMMARIZE_LINES:
        return [summarize_lines(body)]
    raise ValueError(strategy)


def evaluate_strategy(
    strategy: Strategy,
    body: str,
    required_evidence: list[str],
    retrieval_queries: list[str] | None = None,
) -> dict[str, float | int]:
    calls = strategy_calls(strategy, body, required_evidence, retrieval_queries)
    inline_bytes = len(body.encode("utf-8"))
    out_bytes = calls_byte_total(calls)
    return {
        "call_count": len(calls),
        "output_bytes": out_bytes,
        "estimated_tokens": estimate_tokens("\n".join(calls)),
        "byte_reduction_vs_inline": byte_reduction_ratio(inline_bytes, out_bytes),
        "evidence_recall": evidence_recall(calls, required_evidence),
    }
