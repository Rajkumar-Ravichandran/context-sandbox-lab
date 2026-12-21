import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.session import SandboxSession


def test_session_persist_handles(tmp_path: Path) -> None:
    db = tmp_path / "s.db"
    s1 = SandboxSession.open("sess-a", db_path=db)
    try:
        body = (Path(__file__).resolve().parents[1] / "data/fixtures/large_tool_output.txt").read_text()
        p = s1.ingest("tool", body)
        handle = p.handle
    finally:
        s1.close()
    s2 = SandboxSession.open("sess-a", db_path=db)
    try:
        assert handle in s2.list_handles()
        hits = s2.search(handle, "root cause connection pool exhaustion")
        assert hits
        st = s2.stats()
        assert st.handle_count == 1
        assert st.stored_bytes > st.context_bytes
    finally:
        s2.close()