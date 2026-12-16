import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.store import SqliteFtsStore, _fts_query


def test_fts_query_strips_colons_equals() -> None:
    assert ":" not in _fts_query("refund window: 30 days")
    assert "=" not in _fts_query("queue=orders")


def test_store_search_empty_query() -> None:
    store = SqliteFtsStore()
    try:
        store.put("tool://x/1", "hello world")
        assert store.search("tool://x/1", "   ") == []
    finally:
        store.close()


def test_store_hyphenated_token() -> None:
    store = SqliteFtsStore()
    try:
        store.put("tool://x/2", "secret-b-token only here")
        assert store.search("tool://x/2", "secret-b-token")
    finally:
        store.close()