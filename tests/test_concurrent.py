import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.sandbox import ToolSandbox
from context_sandbox.session import SandboxSession


def test_concurrent_ingest() -> None:
    sb = ToolSandbox(preview_chars=0)
    errors: list[Exception] = []
    lock = threading.Lock()

    def work(i: int) -> None:
        try:
            sb.ingest(f"t{i}", f"payload-{i}\n" * 100)
        except Exception as exc:  # noqa: BLE001
            with lock:
                errors.append(exc)

    threads = [threading.Thread(target=work, args=(i,)) for i in range(12)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    sb.close()
    assert not errors


def test_session_serializes_concurrent_store_reads_and_writes(tmp_path: Path) -> None:
    session = SandboxSession.open("concurrent-session", db_path=tmp_path / "sandbox.db")
    errors: list[Exception] = []
    error_lock = threading.Lock()
    start = threading.Barrier(13)

    def record_error(exc: Exception) -> None:
        with error_lock:
            errors.append(exc)

    def ingest(i: int) -> None:
        try:
            start.wait()
            session.ingest(f"tool-{i}", f"payload-{i} marker\n" * 20)
        except Exception as exc:  # noqa: BLE001
            record_error(exc)

    def read_session() -> None:
        try:
            start.wait()
            for _ in range(40):
                handles = session.list_handles()
                session.stats()
                if handles:
                    session.search(handles[0], "marker")
        except Exception as exc:  # noqa: BLE001
            record_error(exc)

    threads = [threading.Thread(target=ingest, args=(i,)) for i in range(12)]
    threads.append(threading.Thread(target=read_session))
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    stats = session.stats()
    handles = session.list_handles()
    session.close()

    assert not errors
    assert stats.handle_count == 12
    assert len(handles) == 12
