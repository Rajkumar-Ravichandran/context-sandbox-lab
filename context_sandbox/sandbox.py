"""Keep tool output out of the agent context window; search on demand."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from context_sandbox.adversarial import redact_for_context_preview
from context_sandbox.store import SqliteFtsStore

DEFAULT_SEARCH_MAX_BYTES = 8_192
MAX_SEARCH_MAX_BYTES = 32_768


def _validate_search_max_bytes(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("max_bytes must be an integer")
    if not 1 <= value <= MAX_SEARCH_MAX_BYTES:
        raise ValueError(f"max_bytes must be between 1 and {MAX_SEARCH_MAX_BYTES}")
    return value


def _fit_hits_to_byte_budget(hits: list[str], max_bytes: int) -> list[str]:
    result: list[str] = []
    remaining = max_bytes
    marker = "…[truncated]"
    marker_bytes = marker.encode("utf-8")
    for hit in hits:
        encoded = hit.encode("utf-8")
        if len(encoded) <= remaining:
            result.append(hit)
            remaining -= len(encoded)
            continue
        if remaining >= len(marker_bytes):
            prefix = encoded[: remaining - len(marker_bytes)].decode("utf-8", errors="ignore")
            result.append(prefix + marker)
        elif remaining:
            result.append(encoded[:remaining].decode("utf-8", errors="ignore"))
        break
    return [hit for hit in result if hit]


@dataclass(frozen=True, slots=True)
class ContextPacket:
    handle: str
    context_text: str
    stored_bytes: int
    context_bytes: int

    @property
    def reduction_ratio(self) -> float:
        if self.stored_bytes <= 0:
            return 0.0
        return max(0.0, (self.stored_bytes - self.context_bytes) / self.stored_bytes)


class ToolSandbox:
    def __init__(
        self, *, preview_chars: int = 400, store: SqliteFtsStore | None = None
    ) -> None:
        self._preview_chars = preview_chars
        self._store = store or SqliteFtsStore()
        self._owns_store = store is None

    def ingest(self, tool_name: str, body: str) -> ContextPacket:
        handle = f"tool://{tool_name}/{uuid.uuid4().hex[:12]}"
        self._store.put(handle, body)
        stored_bytes = len(body.encode("utf-8"))
        if self._preview_chars <= 0:
            context_text = (
                f"[sandbox handle={handle} stored_bytes={stored_bytes}]\n"
                "Tool output stored outside the context window.\n"
                "Retrieve with sandbox_search(handle, query)."
            )
        else:
            preview = redact_for_context_preview(body, self._preview_chars)
            context_text = (
                f"[sandbox handle={handle} stored_bytes={stored_bytes}]\n"
                f"Preview:\n{preview}\n"
                "Retrieve details with sandbox_search(handle, query)."
            )
        context_bytes = len(context_text.encode("utf-8"))
        return ContextPacket(
            handle=handle,
            context_text=context_text,
            stored_bytes=stored_bytes,
            context_bytes=context_bytes,
        )

    def search(
        self,
        handle: str,
        query: str,
        *,
        limit: int = 5,
        max_bytes: int = DEFAULT_SEARCH_MAX_BYTES,
    ) -> list[str]:
        max_bytes = _validate_search_max_bytes(max_bytes)
        hits = self._store.search(handle, query, limit=limit)
        safe_hits = [redact_for_context_preview(hit, limit=len(hit)) for hit in hits]
        return _fit_hits_to_byte_budget(safe_hits, max_bytes)

    def pull_evidence(
        self,
        handle: str,
        evidence_phrases: list[str],
        *,
        max_bytes: int = DEFAULT_SEARCH_MAX_BYTES,
    ) -> list[str]:
        """Simulate evidence pulls with a total UTF-8 response byte budget."""
        max_bytes = _validate_search_max_bytes(max_bytes)
        lines: list[str] = []
        for phrase in evidence_phrases:
            hits = self.search(handle, phrase, limit=2)
            if hits:
                lines.append(f"search result: {hits[0]}")
            else:
                # Fallback: substring in stored body for deterministic offline demos
                body = self._store.get_body(handle) or ""
                if phrase in body:
                    start = body.index(phrase)
                    snippet = body[max(0, start - 20) : start + len(phrase) + 20]
                    safe_snippet = redact_for_context_preview(snippet, limit=len(snippet))
                    lines.append(f"search result: {safe_snippet}")
        return _fit_hits_to_byte_budget(lines, max_bytes)

    def close(self) -> None:
        if self._owns_store:
            self._store.close()
