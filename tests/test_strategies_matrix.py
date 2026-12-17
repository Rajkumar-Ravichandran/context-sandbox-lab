import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.benchmark_bridge import (
    sandbox_metadata_calls,
    sandbox_strategy_calls,
)
from context_sandbox.strategies import Strategy, strategy_calls


def test_all_strategies_return_calls() -> None:
    body = "evidence: ITEM-42\n" + ("pad " * 100)
    evidence = ["ITEM-42"]
    for strat in Strategy:
        calls = strategy_calls(strat, body, evidence)
        assert calls
        joined = "\n".join(calls)
        assert "ITEM-42" in joined or strat in (
            Strategy.TRUNCATE_512,
            Strategy.SANDBOX_META,
        )


def test_metadata_packet_and_fts_retrieval_are_distinct() -> None:
    body = "header\nITEM-42\n" + ("padding\n" * 100)
    evidence = ["ITEM-42"]

    stable_handle = "tool://tool/fixed0000000"
    metadata = sandbox_metadata_calls(body, stable_handle=stable_handle)
    retrieval = sandbox_strategy_calls(
        body, evidence, preview_chars=0, stable_handle=stable_handle
    )

    assert len(metadata) == 1
    assert "ITEM-42" not in metadata[0]
    assert len(retrieval) == 2
    assert "ITEM-42" in "\n".join(retrieval)
