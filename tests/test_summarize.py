import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.strategies import Strategy, evaluate_strategy
from context_sandbox.summarize import summarize_lines


def test_summarize_keeps_errors() -> None:
    body = "ok\n" * 50 + "ERROR: disk full\n" + "ok\n" * 50
    text = summarize_lines(body)
    assert "ERROR" in text
    assert len(text) < len(body)


def test_summarize_strategy_recall_on_errors() -> None:
    body = "noise\n" * 100 + "fatal: shard 7 down\n"
    metrics = evaluate_strategy(Strategy.SUMMARIZE_LINES, body, ["fatal: shard 7"])
    assert metrics["evidence_recall"] == 1.0
