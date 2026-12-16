"""Post-tool-use hook: swap large tool output for sandbox packets."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

from context_sandbox.session import SandboxSession

DEFAULT_MIN_BYTES = 2048


def process_hook_payload(
    payload: dict[str, Any],
    *,
    min_bytes: int = DEFAULT_MIN_BYTES,
    session_id: str | None = None,
    db_path: str | None = None,
) -> dict[str, Any]:
    """If `tool_output` exceeds min_bytes, ingest and replace with context packet."""
    tool_name = str(payload.get("tool_name") or payload.get("tool") or "tool")
    output = payload.get("tool_output") or payload.get("stdout") or payload.get("content")
    if not isinstance(output, str):
        return payload
    raw_bytes = len(output.encode("utf-8"))
    if raw_bytes < min_bytes:
        return {**payload, "sandboxed": False, "tool_output_bytes": raw_bytes}
    sid = session_id or os.environ.get("CONTEXT_SANDBOX_SESSION") or "hook-default"
    kwargs: dict = {"session_id": sid}
    if db_path:
        kwargs["db_path"] = Path(db_path)
    sess = SandboxSession.open(**kwargs)
    try:
        packet = sess.ingest(tool_name, output)
        replacement = (
            packet.context_text
            + "\n\n[sandbox] Original tool output removed from context. "
            f"Search with handle={packet.handle!r} and your query."
        )
        out = dict(payload)
        if "tool_output" in out:
            out["tool_output"] = replacement
        if "stdout" in out:
            out["stdout"] = replacement
        if "content" in out:
            out["content"] = replacement
        out.update(
            {
                "sandboxed": True,
                "sandbox_handle": packet.handle,
                "tool_output_bytes": raw_bytes,
                "context_bytes": len(replacement.encode("utf-8")),
                "reduction_ratio": packet.reduction_ratio,
            }
        )
        return out
    finally:
        sess.close()


def hook_filter_stdin() -> int:
    raw = json.loads(sys.stdin.read() or "{}")
    min_b = int(raw.get("min_bytes") or DEFAULT_MIN_BYTES)
    db = os.environ.get("CONTEXT_SANDBOX_DB")
    result = process_hook_payload(raw, min_bytes=min_b, db_path=db)
    sys.stdout.write(json.dumps(result))
    return 0