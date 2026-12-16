from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_plan_and_launch_present() -> None:
    assert (ROOT / "PLAN.md").read_text().find("Integration matrix") >= 0
    assert (ROOT / "LAUNCH.md").is_file()


def test_benchmark_fixture_cases() -> None:
    import json

    data = json.loads((ROOT / "data/benchmarks/context-suite.json").read_text())
    assert len(data["cases"]) >= 2