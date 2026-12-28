"""Build TraceBench-compatible strategy call lists from a sandbox run."""

from __future__ import annotations

import re

from context_sandbox.sandbox import ToolSandbox


def sandbox_metadata_calls(
    full_output: str,
    *,
    preview_chars: int = 0,
    stable_handle: str | None = None,
) -> list[str]:
    """Return only the small ingest packet, without retrieving evidence snippets."""
    sandbox = ToolSandbox(preview_chars=preview_chars)
    try:
        packet = sandbox.ingest("tool", full_output)
        context = packet.context_text
        if stable_handle is not None:
            context = context.replace(packet.handle, stable_handle)
        return [context]
    finally:
        sandbox.close()


def sandbox_strategy_calls(
    full_output: str,
    retrieval_queries: list[str],
    *,
    preview_chars: int = 400,
    stable_handle: str | None = None,
) -> list[str]:
    """Return context "calls" after ingest + evidence pulls (offline simulation).

    Set ``stable_handle`` when the calls become a checked-in benchmark artifact.
    Runtime sandbox handles remain random by default.
    """
    sandbox = ToolSandbox(preview_chars=preview_chars)
    try:
        packet = sandbox.ingest("tool", full_output)
        calls = [packet.context_text]
        for query in retrieval_queries:
            hits = sandbox.search(packet.handle, query, limit=2)
            calls.extend(f"search({query!r}): {hit}" for hit in hits)
        if stable_handle is not None:
            calls = [call.replace(packet.handle, stable_handle) for call in calls]
        return calls
    finally:
        sandbox.close()


def calls_byte_total(calls: list[str]) -> int:
    return sum(len(c.encode("utf-8")) for c in calls)


def evidence_recall(calls: list[str], required_evidence: list[str]) -> float:
    joined = re.sub(r">>([^<]*)<", r"\1", "\n".join(calls))
    if not required_evidence:
        return 1.0
    kept = sum(1 for item in required_evidence if item in joined)
    return kept / len(required_evidence)
