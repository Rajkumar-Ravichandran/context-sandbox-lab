import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.strategies import Strategy, strategy_calls


def test_all_strategies_return_calls() -> None:
    body = "evidence: ITEM-42\n" + ("pad " * 100)
    evidence = ["ITEM-42"]
    for strat in Strategy:
        calls = strategy_calls(strat, body, evidence)
        assert calls
        joined = "\n".join(calls)
        assert "ITEM-42" in joined or strat in (Strategy.TRUNCATE_512, Strategy.SANDBOX_META)