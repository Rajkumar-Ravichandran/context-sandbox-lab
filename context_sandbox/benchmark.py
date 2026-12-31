"""In-repo benchmark suite + CI gates."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from context_sandbox.strategies import Strategy, evaluate_strategy

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUITE = ROOT / "data" / "benchmarks" / "context-suite.json"


def load_suite(path: Path | None = None) -> dict[str, Any]:
    suite = json.loads((path or DEFAULT_SUITE).read_text())
    if suite.get("schema_version") != 1:
        raise ValueError("schema_version must be 1")
    if not suite.get("cases"):
        raise ValueError("cases required")
    return suite


def run_suite(suite: dict[str, Any]) -> dict[str, Any]:
    gates = suite.get("gates", {})
    min_recall = float(gates.get("min_evidence_recall", 1.0))
    min_reduction = float(gates.get("min_byte_reduction_sandbox_meta", 0.85))
    # Keep simple baselines beside the sandbox strategies. The suite can then
    # show whether retrieval improves on truncation or deterministic filtering.
    strategies = list(Strategy)
    case_rows = []
    for case in suite["cases"]:
        if "tool_output_file" in case:
            body = (ROOT / case["tool_output_file"]).read_text()
        else:
            body = case["tool_output"]
        evidence = case["required_evidence"]
        row: dict[str, Any] = {"id": case["id"], "strategies": {}}
        for strat in strategies:
            row["strategies"][strat.value] = evaluate_strategy(strat, body, evidence)
        case_rows.append(row)
    sandbox_meta = _aggregate(case_rows, Strategy.SANDBOX_META.value)
    sandbox_fts = _aggregate(case_rows, Strategy.SANDBOX_FTS.value)
    failures: list[str] = []
    if sandbox_fts["evidence_recall"] < min_recall:
        failures.append(
            f"sandbox-fts evidence_recall {sandbox_fts['evidence_recall']:.3f} < {min_recall}"
        )
    large_reductions: list[float] = []
    for case, src in zip(case_rows, suite["cases"], strict=True):
        retrieval = case["strategies"][Strategy.SANDBOX_FTS.value]
        if retrieval["evidence_recall"] < min_recall:
            failures.append(
                f"{case['id']}: sandbox-fts recall {retrieval['evidence_recall']:.3f} "
                f"< {min_recall}"
            )
        if "tool_output_file" in src:
            inline_bytes = len((ROOT / src["tool_output_file"]).read_bytes())
        else:
            inline_bytes = len(src["tool_output"].encode("utf-8"))
        if inline_bytes >= 2000:
            reduction = retrieval["byte_reduction_vs_inline"]
            large_reductions.append(reduction)
            if reduction < min_reduction:
                failures.append(
                    f"{case['id']}: sandbox-fts byte_reduction {reduction:.3f} < {min_reduction}"
                )
    if large_reductions:
        avg_large = sum(large_reductions) / len(large_reductions)
        if avg_large < min_reduction:
            failures.append(
                f"large-case average sandbox-fts byte_reduction {avg_large:.3f} "
                f"< {min_reduction}"
            )
    else:
        avg_large = None
        failures.append("no case has at least 2000 inline bytes for the reduction gate")
    gate = {
        "status": "pass" if not failures else "fail",
        "min_evidence_recall": min_recall,
        "min_large_case_byte_reduction": min_reduction,
        "large_case_count": len(large_reductions),
        "large_case_average_byte_reduction": avg_large,
    }
    return {
        "suite_id": suite["id"],
        "passed": not failures,
        "failures": failures,
        "gate": gate,
        "aggregate": {
            Strategy.SANDBOX_META.value: sandbox_meta,
            Strategy.SANDBOX_FTS.value: sandbox_fts,
        },
        "cases": case_rows,
    }


def _aggregate(cases: list[dict], strategy_name: str) -> dict[str, float]:
    n = len(cases)
    return {
        "cases": n,
        "evidence_recall": sum(c["strategies"][strategy_name]["evidence_recall"] for c in cases) / n,
        "byte_reduction_vs_inline": sum(
            c["strategies"][strategy_name]["byte_reduction_vs_inline"] for c in cases
        )
        / n,
    }
