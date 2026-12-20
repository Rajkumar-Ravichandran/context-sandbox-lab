import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from context_sandbox.benchmark_bridge import (
    calls_byte_total,
    evidence_recall,
    sandbox_strategy_calls,
)
from context_sandbox.metrics import byte_reduction_ratio
from context_sandbox.sandbox import ToolSandbox

FIXTURE = ROOT / "data" / "fixtures" / "large_tool_output.txt"
TRACEBENCH_BENCH = ROOT.parent / "TraceBench" / "examples" / "context-benchmark.json"


def test_packet_excludes_full_body() -> None:
    body = ("x" * 8000) + "UNIQUE_NEEDLE_TAIL"
    sb = ToolSandbox(preview_chars=0)
    try:
        packet = sb.ingest("read_file", body)
        assert "UNIQUE_NEEDLE_" not in packet.context_text
        assert packet.stored_bytes == len(body.encode("utf-8"))
        assert packet.context_bytes < packet.stored_bytes
    finally:
        sb.close()


def test_reduction_large_output() -> None:
    body = FIXTURE.read_text()
    sb = ToolSandbox()
    try:
        packet = sb.ingest("shell", body)
        ratio = byte_reduction_ratio(packet.stored_bytes, packet.context_bytes)
        assert ratio >= 0.90
    finally:
        sb.close()


def test_fts_finds_evidence() -> None:
    body = "alpha\nrefund window: 30 days\nproof of purchase is required\n" + (
        "log " * 500
    )
    sb = ToolSandbox()
    try:
        packet = sb.ingest("ticket", body)
        hits = sb.search(packet.handle, "refund window")
        assert hits and "refund" in hits[0].lower()
    finally:
        sb.close()


def test_search_respects_utf8_byte_budget_without_splitting_text() -> None:
    sb = ToolSandbox()
    try:
        packet = sb.ingest("read_file", "needle " + "界" * 200)
        hits = sb.search(packet.handle, "needle", max_bytes=64)
        assert hits
        assert sum(len(hit.encode("utf-8")) for hit in hits) <= 64
        assert hits[0].endswith("…[truncated]")
        assert hits[0].encode("utf-8").decode("utf-8") == hits[0]
    finally:
        sb.close()


@pytest.mark.parametrize("max_bytes", [True, 1.5, "64"])
def test_search_byte_budget_requires_an_integer(max_bytes: object) -> None:
    sb = ToolSandbox()
    try:
        packet = sb.ingest("read_file", "needle")
        with pytest.raises(TypeError, match="max_bytes must be an integer"):
            sb.search(packet.handle, "needle", max_bytes=max_bytes)  # type: ignore[arg-type]
    finally:
        sb.close()


@pytest.mark.parametrize("max_bytes", [0, -1, 32_769])
def test_search_byte_budget_rejects_out_of_range_values(max_bytes: int) -> None:
    sb = ToolSandbox()
    try:
        packet = sb.ingest("read_file", "needle")
        with pytest.raises(ValueError, match="max_bytes must be between 1 and 32768"):
            sb.search(packet.handle, "needle", max_bytes=max_bytes)
    finally:
        sb.close()


def test_handle_isolation() -> None:
    sb = ToolSandbox()
    try:
        a = sb.ingest("a", "secret-a-token only in a")
        b = sb.ingest("b", "secret-b-token only in b")
        assert not sb.search(a.handle, "secret-b-token")
        assert not sb.search(b.handle, "secret-a-token")
    finally:
        sb.close()


def test_pull_evidence_recall() -> None:
    full = "Ticket 1842\nrefund window: 30 days\nproof of purchase is required\n" + (
        "noise " * 400
    )
    calls = sandbox_strategy_calls(
        full, ["refund window: 30 days", "proof of purchase is required"]
    )
    assert (
        evidence_recall(
            calls, ["refund window: 30 days", "proof of purchase is required"]
        )
        == 1.0
    )
    inline_bytes = len(full.encode("utf-8"))
    sandbox_bytes = calls_byte_total(calls)
    assert byte_reduction_ratio(inline_bytes, sandbox_bytes) >= 0.5


def test_pull_evidence_respects_total_utf8_byte_budget() -> None:
    body = "alpha " + "界" * 500 + "\nbeta " + "界" * 500
    sb = ToolSandbox()
    try:
        packet = sb.ingest("read_file", body)
        lines = sb.pull_evidence(packet.handle, ["alpha", "beta"], max_bytes=80)
        assert lines
        assert sum(len(line.encode("utf-8")) for line in lines) <= 80
        assert lines[-1].endswith("…[truncated]")
    finally:
        sb.close()


@pytest.mark.skipif(not TRACEBENCH_BENCH.is_file(), reason="TraceBench sibling missing")
def test_tracebench_bridge() -> None:
    sys.path.insert(0, str(ROOT.parent / "TraceBench" / "src"))
    from tracebench.context_benchmark import evaluate_benchmark, load_benchmark

    load_benchmark(TRACEBENCH_BENCH)
    augmented = json.loads(TRACEBENCH_BENCH.read_text())
    for case in augmented["cases"]:
        full = case["strategies"]["full-output"]["calls"][0]
        sandbox_calls = sandbox_strategy_calls(full, case["required_evidence"])
        case["strategies"]["sandbox-fts"] = {"calls": sandbox_calls}
        case["baseline"] = "full-output"
    report = evaluate_benchmark(augmented)
    sandbox = report["strategies"]["sandbox-fts"]
    assert sandbox["evidence_recall"] >= 0.99
    assert sandbox["cases"] == len(augmented["cases"])


def test_integration_docs() -> None:
    assert (ROOT / "integrations" / "TRACE_BENCH.md").is_file()
    assert (ROOT / "integrations" / "TREND_SOURCE.md").is_file()
    text = (ROOT / "integrations" / "TREND_SOURCE.md").read_text()
    assert "context-mode" in text
