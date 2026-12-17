import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_cli_demo_runs() -> None:
    out = subprocess.check_output(
        [sys.executable, "-m", "context_sandbox.cli", "demo"],
        cwd=ROOT,
        text=True,
    )
    assert "byte reduction" in out


def test_cli_bench_passes() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "context_sandbox.cli", "bench"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert "PASS" in proc.stdout
