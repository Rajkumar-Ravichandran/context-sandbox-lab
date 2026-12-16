import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.metrics import byte_reduction_ratio, estimate_tokens


def test_estimate_tokens_empty() -> None:
    assert estimate_tokens("") == 0


def test_byte_reduction_ratio() -> None:
    assert byte_reduction_ratio(100, 10) == 0.9
    assert byte_reduction_ratio(0, 10) == 0.0