import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from context_sandbox.strategies import Strategy, evaluate_strategy, strategy_calls


def test_sandbox_beats_inline_on_large_body() -> None:
    body = (ROOT / "data/fixtures/large_tool_output.txt").read_text()
    evidence = ["incident ID INC4821", "root cause: connection pool exhaustion"]
    assert all(body.count(fact) == 1 for fact in evidence)
    assert all(fact not in evidence[0] for fact in evidence[1:])
    metadata = evaluate_strategy(Strategy.SANDBOX_META, body, evidence)
    retrieved = evaluate_strategy(Strategy.SANDBOX_FTS, body, evidence)
    inline = evaluate_strategy(Strategy.FULL_INLINE, body, evidence)
    assert metadata["evidence_recall"] == 0.0
    assert metadata["output_bytes"] < retrieved["output_bytes"] < inline["output_bytes"]
    assert metadata["byte_reduction_vs_inline"] >= 0.85
    assert retrieved["evidence_recall"] == 1.0
    assert retrieved["byte_reduction_vs_inline"] >= 0.85


def test_metadata_and_fts_strategies_produce_distinct_deterministic_calls() -> None:
    body = "header\nrequired fact: 42\n" + ("padding\n" * 300)
    evidence = ["required fact: 42"]
    metadata_a = strategy_calls(Strategy.SANDBOX_META, body, evidence)
    metadata_b = strategy_calls(Strategy.SANDBOX_META, body, evidence)
    fts_a = strategy_calls(Strategy.SANDBOX_FTS, body, evidence)
    fts_b = strategy_calls(Strategy.SANDBOX_FTS, body, evidence)

    assert metadata_a == metadata_b
    assert fts_a == fts_b
    assert len(metadata_a) == 1
    assert len(fts_a) > len(metadata_a)
    assert "required fact: 42" not in metadata_a[0]
    assert "required fact: 42" in "\n".join(fts_a)


def test_truncate_loses_recall_on_long_evidence() -> None:
    body = "start " + ("x" * 2000) + " end marker UNIQUE_END"
    evidence = ["UNIQUE_END"]
    trunc = evaluate_strategy(Strategy.TRUNCATE_512, body, evidence)
    assert trunc["evidence_recall"] < 1.0
