"""CLI: demo, bench, report, mcp."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from context_sandbox.benchmark import load_suite, run_suite
from context_sandbox.benchmark_bridge import calls_byte_total, sandbox_strategy_calls
from context_sandbox.hooks import hook_filter_stdin
from context_sandbox.mcp_server import serve_stdio
from context_sandbox.metrics import byte_reduction_ratio
from context_sandbox.report import render_benchmark_html
from context_sandbox.sandbox import ToolSandbox
from context_sandbox.session import SandboxSession
from context_sandbox.tracebench_export import DEFAULT_IN
from context_sandbox.tracebench_export import export as export_tracebench

_FIXTURE = (
    Path(__file__).resolve().parents[1] / "data" / "fixtures" / "large_tool_output.txt"
)
_OUT = Path(__file__).resolve().parents[1] / "output"


def run_demo() -> int:
    body = _FIXTURE.read_text() if _FIXTURE.is_file() else "log line\n" * 5000
    evidence = ["incident ID INC4821", "root cause: connection pool exhaustion"]
    inline = len(body.encode("utf-8"))
    calls = sandbox_strategy_calls(body, evidence, preview_chars=0)
    sandbox_bytes = calls_byte_total(calls)
    ratio = byte_reduction_ratio(inline, sandbox_bytes)

    sb = ToolSandbox(preview_chars=0)
    try:
        packet = sb.ingest("demo_tool", body)
        hits = sb.search(packet.handle, "root cause connection pool exhaustion", limit=1)
    finally:
        sb.close()

    print("context-sandbox-lab demo")
    print(f"  inline tool output     : {inline:,} bytes")
    print(f"  sandbox context        : {sandbox_bytes:,} bytes")
    print(f"  byte reduction         : {ratio:.1%}")
    print(f"  fts hit sample         : {(hits[0][:80] + '…') if hits else 'n/a'}")
    print("  proof                  : make check && context-sandbox bench")
    return 0


def run_bench(path: Path | None) -> int:
    result = run_suite(load_suite(path))
    print(json_summary(result))
    return 0 if result["passed"] else 1


def json_summary(result: dict) -> str:
    agg = result["aggregate"]["sandbox-fts"]
    gate = result["gate"]
    status = "PASS" if result["passed"] else "FAIL"
    large_avg = gate["large_case_average_byte_reduction"]
    large_text = "n/a" if large_avg is None else f"{large_avg:.1%}"
    return (
        f"bench {result['suite_id']}: {status} sandbox-fts "
        f"recall={agg['evidence_recall']:.1%} all-case-reduction={agg['byte_reduction_vs_inline']:.1%} "
        f"large-case-reduction={large_text} ({gate['large_case_count']} cases)"
    )


def run_report(path: Path | None, out: Path) -> int:
    result = run_suite(load_suite(path))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render_benchmark_html(result), encoding="utf-8")
    print(f"wrote {out}")
    return 0 if result["passed"] else 1


def run_session_demo() -> int:
    sess = SandboxSession.open(db_path=_OUT / "demo-session.db")
    try:
        p = sess.ingest("bash", "line\n" * 2000)
        print(sess.stats())
        print(p.context_text[:120])
    finally:
        sess.close()
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Context sandbox — tool output outside context"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("demo", help="Print byte reduction demo")
    bench_p = sub.add_parser("bench", help="Run benchmark gate")
    bench_p.add_argument("--suite", type=Path, default=None)
    report_p = sub.add_parser("report", help="HTML benchmark report")
    report_p.add_argument("--suite", type=Path, default=None)
    report_p.add_argument("-o", "--output", type=Path, default=_OUT / "benchmark.html")
    sub.add_parser("mcp", help="MCP-style stdio server")
    sub.add_parser("session-demo", help="Persistent session smoke")
    sub.add_parser(
        "hook-filter", help="Read hook JSON stdin; sandbox large tool_output"
    )
    export_p = sub.add_parser(
        "export-tracebench", help="Write tracebench-with-sandbox.json"
    )
    export_p.add_argument("--in", dest="path_in", type=Path, default=None)
    export_p.add_argument("-o", "--output", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.cmd == "demo":
        return run_demo()
    if args.cmd == "bench":
        return run_bench(args.suite)
    if args.cmd == "report":
        return run_report(args.suite, args.output)
    if args.cmd == "mcp":
        serve_stdio()
        return 0
    if args.cmd == "session-demo":
        return run_session_demo()
    if args.cmd == "hook-filter":
        return hook_filter_stdin()
    if args.cmd == "export-tracebench":
        if args.path_in is None and not DEFAULT_IN.is_file():
            print(f"TraceBench fixture missing: {DEFAULT_IN}", file=sys.stderr)
            return 1
        path = export_tracebench(args.path_in, args.output)
        print(path)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
