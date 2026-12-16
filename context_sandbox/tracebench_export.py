"""Export TraceBench context benchmark with sandbox-fts strategy."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from context_sandbox.benchmark_bridge import sandbox_strategy_calls

REPO = Path(__file__).resolve().parents[1]
DEFAULT_IN = REPO.parent / "TraceBench" / "examples" / "context-benchmark.json"
DEFAULT_OUT = REPO / "data" / "benchmarks" / "tracebench-with-sandbox.json"


def augment_benchmark(data: dict[str, Any]) -> dict[str, Any]:
    out = json.loads(json.dumps(data))
    for case in out["cases"]:
        full = case["strategies"]["full-output"]["calls"][0]
        evidence = case["required_evidence"]
        case["strategies"]["sandbox-fts"] = {
            "calls": sandbox_strategy_calls(
                full,
                evidence,
                preview_chars=0,
                stable_handle=(
                    f"tool://tool/{hashlib.sha256(case['id'].encode('utf-8')).hexdigest()[:12]}"
                ),
            )
        }
    return out


def export(path_in: Path | None = None, path_out: Path | None = None) -> Path:
    src = path_in or DEFAULT_IN
    dst = path_out or DEFAULT_OUT
    data = json.loads(src.read_text())
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(json.dumps(augment_benchmark(data), indent=2) + "\n")
    return dst
