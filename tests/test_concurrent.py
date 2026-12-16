import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.sandbox import ToolSandbox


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