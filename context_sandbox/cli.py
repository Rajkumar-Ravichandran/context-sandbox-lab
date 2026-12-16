"""One-command demo for README / launch posts."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from context_sandbox.benchmark_bridge import calls_byte_total, sandbox_strategy_calls
from context_sandbox.metrics import byte_reduction_ratio
from context_sandbox.sandbox import ToolSandbox

_FIXTURE = Path(__file__).resolve().parents[1] / "data" / "fixtures" / "large_tool_output.txt"


def run_demo() -> int:
    body = _FIXTURE.read_text() if _FIXTURE.is_file() else "log line\n" * 5000
    evidence = ["DIAGNOSTIC", "queue orders"]
    inline = len(body.encode("utf-8"))
    calls = sandbox_strategy_calls(body, evidence, preview_chars=0)
    sandbox_bytes = calls_byte_total(calls)
    ratio = byte_reduction_ratio(inline, sandbox_bytes)

    sb = ToolSandbox(preview_chars=0)
    try:
        packet = sb.ingest("demo_tool", body)
        hits = sb.search(packet.handle, "DIAGNOSTIC", limit=1)
    finally:
        sb.close()

    print("context-sandbox-lab demo")
    print(f"  inline tool output     : {inline:,} bytes")
    print(f"  sandbox context        : {sandbox_bytes:,} bytes")
    print(f"  byte reduction         : {ratio:.1%}")
    print(f"  fts hit sample         : {(hits[0][:80] + '…') if hits else 'n/a'}")
    print("  proof                  : pytest tests/ -q  &&  make check")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Context sandbox lab")
    parser.add_argument("command", nargs="?", default="demo", choices=["demo"])
    args = parser.parse_args(argv)
    if args.command == "demo":
        return run_demo()
    return 1


if __name__ == "__main__":
    sys.exit(main())