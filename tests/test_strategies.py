import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from context_sandbox.strategies import Strategy, evaluate_strategy


def test_sandbox_beats_inline_on_large_body() -> None:
    body = (ROOT / "data/fixtures/large_tool_output.txt").read_text()
    evidence = ["DIAGNOSTIC", "queue orders"]
    sand = evaluate_strategy(Strategy.SANDBOX_META, body, evidence)
    inline = evaluate_strategy(Strategy.FULL_INLINE, body, evidence)
    assert sand["evidence_recall"] == 1.0
    assert sand["output_bytes"] < inline["output_bytes"]
    assert sand["byte_reduction_vs_inline"] >= 0.85


def test_truncate_loses_recall_on_long_evidence() -> None:
    body = "start " + ("x" * 2000) + " end marker UNIQUE_END"
    evidence = ["UNIQUE_END"]
    trunc = evaluate_strategy(Strategy.TRUNCATE_512, body, evidence)
    assert trunc["evidence_recall"] < 1.0