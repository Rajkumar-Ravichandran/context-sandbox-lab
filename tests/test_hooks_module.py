import json
import sys
from io import StringIO
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.hooks import hook_filter_stdin, process_hook_payload


def test_hook_sandboxes_large_output(tmp_path: Path) -> None:
    big = "x" * 5000
    out = process_hook_payload(
        {"tool_name": "Bash", "tool_output": big},
        min_bytes=1000,
        session_id="hook-test",
        db_path=str(tmp_path / "h.db"),
    )
    assert out["sandboxed"] is True
    assert len(out["tool_output"]) < len(big)
    assert "sandbox handle=" in out["tool_output"]


def test_hook_passthrough_small() -> None:
    out = process_hook_payload({"tool_output": "tiny"}, min_bytes=10_000)
    assert out["sandboxed"] is False


def test_hook_filter_cli(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CONTEXT_SANDBOX_SESSION", "cli-hook")
    monkeypatch.setenv("CONTEXT_SANDBOX_DB", str(tmp_path / "c.db"))
    monkeypatch.setattr(
        sys,
        "stdin",
        StringIO(json.dumps({"tool_output": "a" * 3000, "min_bytes": 100})),
    )
    buf = StringIO()
    monkeypatch.setattr(sys, "stdout", buf)
    hook_filter_stdin()
    data = json.loads(buf.getvalue())
    assert data["sandboxed"] is True