import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.benchmark import DEFAULT_SUITE, load_suite, run_suite


def test_default_suite_passes_gate() -> None:
    result = run_suite(load_suite(DEFAULT_SUITE))
    assert result["passed"], result.get("failures")


def test_suite_schema_version() -> None:
    suite = load_suite()
    assert suite["schema_version"] == 1
    assert len(suite["cases"]) >= 2