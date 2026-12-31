import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.benchmark import DEFAULT_SUITE, load_suite, run_suite
from context_sandbox.benchmark_bridge import evidence_recall


def test_default_suite_passes_gate() -> None:
    result = run_suite(load_suite(DEFAULT_SUITE))
    assert result["passed"], result.get("failures")
    assert result["aggregate"]["sandbox-meta"]["evidence_recall"] == 0.0
    assert result["aggregate"]["sandbox-fts"]["evidence_recall"] == 1.0
    for case in result["cases"]:
        strategies = case["strategies"]
        assert set(strategies) == {
            "full-inline",
            "truncate-512",
            "sandbox-meta",
            "sandbox-fts",
            "summarize-lines",
        }
        assert strategies["sandbox-meta"]["output_bytes"] < strategies["sandbox-fts"]["output_bytes"]
        assert strategies["sandbox-fts"]["evidence_recall"] == 1.0


def test_reported_baselines_expose_evidence_lost_by_truncation() -> None:
    body = "noise\n" * 200 + "required record: ITEM-4821\n"
    result = run_suite({
        "schema_version": 2,
        "id": "late-evidence",
        "cases": [{
            "id": "tail-record",
            "tool_output": body,
            "retrieval_queries": ["ITEM-4821"],
            "required_evidence": ["required record: ITEM-4821"],
        }],
    })
    strategies = result["cases"][0]["strategies"]

    assert strategies["truncate-512"]["evidence_recall"] == 0.0
    assert strategies["sandbox-fts"]["evidence_recall"] == 1.0
    assert strategies["summarize-lines"]["evidence_recall"] == 0.0


def test_suite_schema_version() -> None:
    suite = load_suite()
    assert suite["schema_version"] == 2
    assert len(suite["cases"]) >= 2
    assert all(case["retrieval_queries"] for case in suite["cases"])


def test_benchmark_queries_are_separate_from_scored_evidence() -> None:
    suite = load_suite()
    case = suite["cases"][0]
    assert case["retrieval_queries"] != case["required_evidence"]
    result = run_suite({**suite, "cases": [case]})
    assert result["cases"][0]["strategies"]["sandbox-fts"]["evidence_recall"] == 1.0


def test_suite_rejects_missing_retrieval_queries() -> None:
    import pytest

    suite = load_suite()
    case = {key: value for key, value in suite["cases"][0].items() if key != "retrieval_queries"}
    with pytest.raises(ValueError, match="retrieval_queries required"):
        run_suite({**suite, "cases": [case]})


def test_evidence_recall_removes_only_fts_highlight_markers() -> None:
    calls = ["root cause: >>connection pool< exhaustion; threshold < 3"]
    assert evidence_recall(calls, ["root cause: connection pool exhaustion"]) == 1.0
    assert evidence_recall(calls, ["threshold < 3"]) == 1.0


def test_benchmark_reports_the_large_case_gate_metric() -> None:
    result = run_suite(load_suite(DEFAULT_SUITE))
    large_rows = [
        case["strategies"]["sandbox-fts"]["byte_reduction_vs_inline"]
        for case in result["cases"]
        if case["strategies"]["full-inline"]["output_bytes"] >= 2000
    ]
    assert result["gate"] == {
        "status": "pass",
        "min_evidence_recall": 1.0,
        "min_large_case_byte_reduction": 0.85,
        "large_case_count": len(large_rows),
        "large_case_average_byte_reduction": sum(large_rows) / len(large_rows),
    }


def test_benchmark_fails_when_no_large_case_exercises_reduction_gate() -> None:
    result = run_suite({
        "schema_version": 2,
        "id": "small-only",
        "gates": {"min_evidence_recall": 1.0},
        "cases": [{
            "id": "small",
            "tool_output": "required fact",
            "retrieval_queries": ["required"],
            "required_evidence": ["required fact"],
        }],
    })
    assert not result["passed"]
    assert result["gate"]["large_case_count"] == 0
    assert any("no case has at least 2000 inline bytes" in failure for failure in result["failures"])


def test_reduction_gate_rejects_one_large_case_even_when_the_average_passes() -> None:
    evidence = [f"important fact {i:02d}: value {i}" for i in range(8)]
    noise = "noise filler records parser cache line\n" * 180
    small_body = "\n".join(evidence) + "\n" + noise
    large_body = "\n".join(evidence) + "\n" + noise * 1000
    cases = [
        {
            "id": "below-threshold",
            "tool_output": small_body,
            "retrieval_queries": [f"{i:02d}" for i in range(8)],
            "required_evidence": evidence,
        },
        {
            "id": "well-above-threshold",
            "tool_output": large_body,
            "retrieval_queries": [f"{i:02d}" for i in range(8)],
            "required_evidence": evidence,
        },
    ]

    result = run_suite({"schema_version": 2, "id": "per-case-reduction", "cases": cases})

    assert result["gate"]["large_case_average_byte_reduction"] >= 0.85
    assert not result["passed"]
    assert any("below-threshold: sandbox-fts byte_reduction" in failure for failure in result["failures"])
