"""SQLite FTS5 backing store for sandboxed tool output."""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path

MAX_SEARCH_RESULTS = 20


class SqliteFtsStore:
    def __init__(self, db_path: str | Path | None = None) -> None:
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(db_path or ":memory:"), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS tool_fts USING fts5("
            "handle UNINDEXED, body, tokenize='porter unicode61')"
        )
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS sessions ("
            "session_id TEXT PRIMARY KEY, created_at REAL NOT NULL)"
        )
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS handles ("
            "handle TEXT PRIMARY KEY, session_id TEXT NOT NULL, tool_name TEXT, "
            "stored_bytes INTEGER NOT NULL, context_bytes INTEGER NOT NULL, "
            "created_at REAL NOT NULL)"
        )
        self._conn.commit()

    def ensure_session(self, session_id: str) -> None:
        import time

        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO sessions(session_id, created_at) VALUES (?, ?)",
                (session_id, time.time()),
            )
            self._conn.commit()

    def attach_handle(
        self,
        session_id: str,
        handle: str,
        tool_name: str,
        *,
        stored_bytes: int,
        context_bytes: int,
        created_at: float,
    ) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO handles"
                "(handle, session_id, tool_name, stored_bytes, context_bytes, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                (handle, session_id, tool_name, stored_bytes, context_bytes, created_at),
            )
            self._conn.commit()

    def list_handles(self, session_id: str) -> list[str]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT handle FROM handles WHERE session_id = ? ORDER BY created_at",
                (session_id,),
            ).fetchall()
        return [r["handle"] for r in rows]

    def session_rows(self, session_id: str) -> list[sqlite3.Row]:
        with self._lock:
            return self._conn.execute(
                "SELECT * FROM handles WHERE session_id = ? ORDER BY created_at",
                (session_id,),
            ).fetchall()

    def put(self, handle: str, body: str) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM tool_fts WHERE handle = ?", (handle,))
            self._conn.execute("INSERT INTO tool_fts(handle, body) VALUES (?, ?)", (handle, body))
            self._conn.commit()

    def search(self, handle: str, query: str, *, limit: int = 5) -> list[str]:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an integer")
        if not 1 <= limit <= MAX_SEARCH_RESULTS:
            raise ValueError(f"limit must be between 1 and {MAX_SEARCH_RESULTS}")
        safe_q = _fts_query(query)
        if not safe_q:
            return []
        with self._lock:
            rows = self._conn.execute(
                "SELECT snippet(tool_fts, 1, '>>', '<', '…', 32) AS snip "
                "FROM tool_fts WHERE handle = ? AND body MATCH ? LIMIT ?",
                (handle, safe_q, limit),
            ).fetchall()
        return [row["snip"] for row in rows]

    def get_body(self, handle: str) -> str | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT body FROM tool_fts WHERE handle = ? LIMIT 1", (handle,)
            ).fetchone()
        return row["body"] if row else None

    def close(self) -> None:
        with self._lock:
            self._conn.close()


def _fts_query(raw: str) -> str:
    """Build a safe FTS5 MATCH string (colons/hyphens break naive queries)."""
    text = raw.replace(":", " ").replace("=", " ").strip()
    if not text:
        return ""
    # Phrase match for multi-token evidence strings (punctuation stripped above).
    if " " in text or "-" in text:
        escaped = text.replace('"', '""')
        return f'"{escaped}"'
    return text
