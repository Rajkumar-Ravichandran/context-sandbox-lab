"""Keep tool output out of the agent context window; search on demand."""

from __future__ import annotations

import uuid
from dataclasses import dataclass

from context_sandbox.adversarial import redact_for_context_preview
from context_sandbox.store import SqliteFtsStore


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

    def search(self, handle: str, query: str, *, limit: int = 5) -> list[str]:
        hits = self._store.search(handle, query, limit=limit)
        return [redact_for_context_preview(hit, limit=len(hit)) for hit in hits]

    def pull_evidence(self, handle: str, evidence_phrases: list[str]) -> list[str]:
        """Simulate agent pulling required evidence via search calls."""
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
        return lines

    def close(self) -> None:
        if self._owns_store:
            self._store.close()
