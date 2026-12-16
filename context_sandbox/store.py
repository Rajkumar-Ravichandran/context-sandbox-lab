"""SQLite FTS5 backing store for sandboxed tool output."""

from __future__ import annotations

import sqlite3
from pathlib import Path


class SqliteFtsStore:
    def __init__(self, db_path: str | Path | None = None) -> None:
        self._conn = sqlite3.connect(str(db_path or ":memory:"))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute(
            "CREATE VIRTUAL TABLE IF NOT EXISTS tool_fts USING fts5("
            "handle UNINDEXED, body, tokenize='porter unicode61')"
        )

    def put(self, handle: str, body: str) -> None:
        self._conn.execute("DELETE FROM tool_fts WHERE handle = ?", (handle,))
        self._conn.execute("INSERT INTO tool_fts(handle, body) VALUES (?, ?)", (handle, body))
        self._conn.commit()

    def search(self, handle: str, query: str, *, limit: int = 5) -> list[str]:
        safe_q = _fts_query(query)
        if not safe_q:
            return []
        rows = self._conn.execute(
            "SELECT snippet(tool_fts, 1, '>>', '<', '…', 32) AS snip "
            "FROM tool_fts WHERE handle = ? AND body MATCH ? LIMIT ?",
            (handle, safe_q, limit),
        ).fetchall()
        return [row["snip"] for row in rows]

    def get_body(self, handle: str) -> str | None:
        row = self._conn.execute(
            "SELECT body FROM tool_fts WHERE handle = ? LIMIT 1", (handle,)
        ).fetchone()
        return row["body"] if row else None

    def close(self) -> None:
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