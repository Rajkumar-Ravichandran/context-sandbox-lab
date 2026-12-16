import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.mcp_server import handle_message


def test_mcp_tools_list() -> None:
    out = handle_message({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    names = {t["name"] for t in out["result"]["tools"]}
    assert {"sandbox_ingest", "sandbox_search", "sandbox_session_stats"} <= names


def test_mcp_ingest_and_search(tmp_path: Path) -> None:
    import context_sandbox.mcp_server as m
    from context_sandbox.session import SandboxSession

    m._SESSION = SandboxSession.open(db_path=tmp_path / "mcp.db")
    out = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {
                "name": "sandbox_ingest",
                "arguments": {"tool_name": "grep", "body": "needle=value\n"},
            },
        }
    )
    payload = json.loads(out["result"]["content"][0]["text"])
    handle = payload["handle"]
    out2 = handle_message(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "sandbox_search", "arguments": {"handle": handle, "query": "needle"}},
        }
    )
    hits = json.loads(out2["result"]["content"][0]["text"])["hits"]
    assert hits