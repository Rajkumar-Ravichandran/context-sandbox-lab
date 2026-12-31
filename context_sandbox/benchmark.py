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
    validate_suite(suite)
    return suite


def validate_suite(suite: dict[str, Any]) -> None:
    if suite.get("schema_version") != 2:
        raise ValueError("schema_version must be 2")
    if not suite.get("cases"):
        raise ValueError("cases required")
    seen_ids: set[str] = set()
    for case in suite["cases"]:
        if not isinstance(case, dict):
            raise ValueError("each case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("each case requires a non-empty id")
        if case_id in seen_ids:
            raise ValueError(f"duplicate case id: {case_id}")
        seen_ids.add(case_id)
        if not isinstance(case.get("retrieval_queries"), list) or not case["retrieval_queries"]:
            raise ValueError(f"{case_id}: retrieval_queries required")
        evidence = case.get("required_evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"{case_id}: required_evidence required")
        if any(not isinstance(value, str) or not value.strip() for value in case["retrieval_queries"]):
            raise ValueError(f"{case_id}: retrieval_queries must contain non-empty strings")
        if any(not isinstance(value, str) or not value.strip() for value in evidence):
            raise ValueError(f"{case_id}: required_evidence must contain non-empty strings")
        has_inline_output = isinstance(case.get("tool_output"), str)
        has_output_file = isinstance(case.get("tool_output_file"), str)
        if has_inline_output == has_output_file:
            raise ValueError(f"{case_id}: set exactly one of tool_output or tool_output_file")


def run_suite(suite: dict[str, Any]) -> dict[str, Any]:
    validate_suite(suite)
    gates = suite.get("gates", {})
    min_recall = float(gates.get("min_evidence_recall", 1.0))
    min_reduction = float(gates.get("min_byte_reduction_sandbox_fts", 0.85))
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
        queries = case["retrieval_queries"]
        row: dict[str, Any] = {
            "id": case["id"],
            "retrieval_queries": queries,
            "strategies": {},
        }
        for strat in strategies:
            row["strategies"][strat.value] = evaluate_strategy(strat, body, evidence, queries)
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
