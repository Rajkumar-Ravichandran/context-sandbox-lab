"""Minimal MCP-style stdio server (JSON lines) for sandbox ingest/search."""

from __future__ import annotations

import json
import sys
from typing import Any

from context_sandbox.sandbox import DEFAULT_SEARCH_MAX_BYTES, MAX_SEARCH_MAX_BYTES
from context_sandbox.session import SandboxSession
from context_sandbox.store import MAX_SEARCH_RESULTS

_SESSION: SandboxSession | None = None
MAX_STDIO_RESPONSE_BYTES = 65_536


def _encode_stdio_response(response: dict[str, Any]) -> str:
    """Encode one JSON-RPC response within the transport byte limit."""
    encoded = json.dumps(response, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) <= MAX_STDIO_RESPONSE_BYTES:
        return encoded

    request_id = response.get("id")
    truncated = {
        "jsonrpc": "2.0",
        "id": request_id,
        "result": {
            "content": [
                {
                    "type": "text",
                    "text": json.dumps(
                        {
                            "truncated": True,
                            "reason": "serialized response exceeded byte limit",
                        },
                        separators=(",", ":"),
                    ),
                }
            ]
        },
    }
    encoded = json.dumps(truncated, ensure_ascii=False, separators=(",", ":"))
    if len(encoded.encode("utf-8")) <= MAX_STDIO_RESPONSE_BYTES:
        return encoded

    minimal_error = {
        "jsonrpc": "2.0",
        "id": None,
        "error": {"code": -32603, "message": "serialized response exceeded byte limit"},
    }
    encoded = json.dumps(minimal_error, separators=(",", ":"))
    if len(encoded.encode("utf-8")) > MAX_STDIO_RESPONSE_BYTES:
        raise RuntimeError("stdio response byte limit is too small for a JSON-RPC error")
    return encoded


def _session() -> SandboxSession:
    global _SESSION
    if _SESSION is None:
        _SESSION = SandboxSession.open()
    return _SESSION


def handle_message(msg: dict[str, Any]) -> dict[str, Any]:
    method = msg.get("method")
    mid = msg.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": mid, "result": {"capabilities": {"tools": {}}}}
    if method == "tools/list":
        tools = [
            {
                "name": "sandbox_ingest",
                "description": "Store tool output outside context; returns handle + small packet",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "tool_name": {"type": "string"},
                        "body": {"type": "string"},
                    },
                    "required": ["tool_name", "body"],
                },
            },
            {
                "name": "sandbox_search",
                "description": (
                    "FTS search within a sandboxed handle. max_bytes caps the combined UTF-8 "
                    "bytes in returned hit text."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "handle": {"type": "string"},
                        "query": {"type": "string"},
                        "limit": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": MAX_SEARCH_RESULTS,
                            "default": 5,
                        },
                        "max_bytes": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": MAX_SEARCH_MAX_BYTES,
                            "default": DEFAULT_SEARCH_MAX_BYTES,
                        },
                    },
                    "required": ["handle", "query"],
                },
            },
            {
                "name": "sandbox_session_stats",
                "description": "Aggregate byte reduction for current session",
                "inputSchema": {"type": "object", "properties": {}},
            },
        ]
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": tools}}
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        arguments = params.get("arguments") or {}
        sess = _session()
        if name == "sandbox_ingest":
            packet = sess.ingest(arguments["tool_name"], arguments["body"])
            text = json.dumps(
                {
                    "handle": packet.handle,
                    "context_text": packet.context_text,
                    "reduction_ratio": packet.reduction_ratio,
                }
            )
        elif name == "sandbox_search":
            try:
                hits = sess.search(
                    arguments["handle"],
                    arguments["query"],
                    limit=arguments.get("limit", 5),
                    max_bytes=arguments.get("max_bytes", DEFAULT_SEARCH_MAX_BYTES),
                )
            except (TypeError, ValueError) as exc:
                return {
                    "jsonrpc": "2.0",
                    "id": mid,
                    "error": {"code": -32602, "message": str(exc)},
                }
            text = json.dumps({"hits": hits})
        elif name == "sandbox_session_stats":
            st = sess.stats()
            text = json.dumps(
                {
                    "session_id": st.session_id,
                    "handles": st.handle_count,
                    "stored_bytes": st.stored_bytes,
                    "context_bytes": st.context_bytes,
                    "reduction_ratio": st.reduction_ratio,
                }
            )
        else:
            return {
                "jsonrpc": "2.0",
                "id": mid,
                "error": {"code": -32601, "message": f"unknown tool {name}"},
            }
        return {
            "jsonrpc": "2.0",
            "id": mid,
            "result": {"content": [{"type": "text", "text": text}]},
        }
    if method == "notifications/initialized":
        return {}
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"unknown {method}"}}


def serve_stdio() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        msg = json.loads(line)
        if msg.get("method") == "notifications/initialized":
            continue
        out = handle_message(msg)
        if out:
            sys.stdout.write(_encode_stdio_response(out) + "\n")
            sys.stdout.flush()
