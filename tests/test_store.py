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


@pytest.mark.parametrize("limit", [0, -1, 21])
def test_store_search_rejects_unbounded_or_empty_result_limits(limit: int) -> None:
    store = SqliteFtsStore()
    try:
        with pytest.raises(ValueError, match="between 1 and 20"):
            store.search("tool://missing", "anything", limit=limit)
    finally:
        store.close()


@pytest.mark.parametrize("limit", [True, 1.5, "2"])
def test_store_search_requires_integer_result_limit(limit: object) -> None:
    store = SqliteFtsStore()
    try:
        with pytest.raises(TypeError, match="must be an integer"):
            store.search("tool://missing", "anything", limit=limit)  # type: ignore[arg-type]
    finally:
        store.close()


def test_store_hyphenated_token() -> None:
    store = SqliteFtsStore()
    try:
        store.put("tool://x/2", "secret-b-token only here")
        assert store.search("tool://x/2", "secret-b-token")
    finally:
        store.close()
