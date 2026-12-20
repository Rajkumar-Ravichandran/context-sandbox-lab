"""Persistent sandbox sessions (multi-tool, stats)."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Self

from context_sandbox.sandbox import (
    DEFAULT_SEARCH_MAX_BYTES,
    ContextPacket,
    ToolSandbox,
)
from context_sandbox.store import SqliteFtsStore

DEFAULT_DB = Path.home() / ".context-sandbox" / "sandbox.db"


@dataclass(slots=True)
class SessionStats:
    session_id: str
    handle_count: int
    stored_bytes: int
    context_bytes: int

    @property
    def reduction_ratio(self) -> float:
        if self.stored_bytes <= 0:
            return 0.0
        return max(0.0, (self.stored_bytes - self.context_bytes) / self.stored_bytes)


@dataclass
class SandboxSession:
    """File-backed session; survives across CLI/MCP invocations."""

    session_id: str
    db_path: Path = field(default_factory=lambda: DEFAULT_DB)
    preview_chars: int = 0

    def __post_init__(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._store = SqliteFtsStore(self.db_path)
        self._store.ensure_session(self.session_id)
        self._sandbox = ToolSandbox(preview_chars=self.preview_chars, store=self._store)

    @classmethod
    def open(
        cls, session_id: str | None = None, *, db_path: Path | None = None
    ) -> SandboxSession:
        sid = session_id or f"sess-{uuid.uuid4().hex[:10]}"
        kwargs: dict = {"session_id": sid}
        if db_path is not None:
            kwargs["db_path"] = db_path
        return cls(**kwargs)

    def ingest(self, tool_name: str, body: str) -> ContextPacket:
        packet = self._sandbox.ingest(tool_name, body)
        self._store.attach_handle(
            self.session_id,
            packet.handle,
            tool_name,
            stored_bytes=packet.stored_bytes,
            context_bytes=packet.context_bytes,
            created_at=time.time(),
        )
        return packet

    def search(
        self,
        handle: str,
        query: str,
        *,
        limit: int = 5,
        max_bytes: int = DEFAULT_SEARCH_MAX_BYTES,
    ) -> list[str]:
        return self._sandbox.search(handle, query, limit=limit, max_bytes=max_bytes)

    def list_handles(self) -> list[str]:
        return self._store.list_handles(self.session_id)

    def stats(self) -> SessionStats:
        rows = self._store.session_rows(self.session_id)
        stored = sum(r["stored_bytes"] for r in rows)
        context = sum(r["context_bytes"] for r in rows)
        return SessionStats(self.session_id, len(rows), stored, context)

    def close(self) -> None:
        self._store.close()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *_) -> None:
        self.close()
