import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.tracebench_export import augment_benchmark

SAMPLE = {
    "schema_version": 1,
    "id": "x",
    "cases": [
        {
            "id": "c1",
            "baseline": "full-output",
            "required_evidence": ["needle"],
            "strategies": {
                "full-output": {"calls": ["padding\n" * 100 + "needle here"]},
            },
        }
    ],
}


def test_augment_adds_sandbox_strategy() -> None:
    out = augment_benchmark(SAMPLE)
    calls = out["cases"][0]["strategies"]["sandbox-fts"]["calls"]
    joined = "\n".join(calls)
    assert "needle" in joined
    assert len(joined) < len(SAMPLE["cases"][0]["strategies"]["full-output"]["calls"][0])


def test_augment_is_deterministic() -> None:
    assert augment_benchmark(SAMPLE) == augment_benchmark(SAMPLE)


def test_exported_file_when_tracebench_present(tmp_path: Path) -> None:
    src = Path(__file__).resolve().parents[1].parent / "TraceBench" / "examples" / "context-benchmark.json"
    if not src.is_file():
        return
    from context_sandbox.tracebench_export import export

    out = export(src, tmp_path / "tracebench-with-sandbox.json")
    data = json.loads(out.read_text())
    assert "sandbox-fts" in data["cases"][0]["strategies"]
