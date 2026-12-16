from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

INTEGRATION_FILES = (
    "integrations/TREND_SOURCE.md",
    "integrations/TRACE_BENCH.md",
    "integrations/AGENT_EVALS.md",
    "integrations/CURSOR.md",
    "integrations/CLAUDE_CODE.md",
    "integrations/CODEX.md",
)


def test_integration_docs_exist() -> None:
    for rel in INTEGRATION_FILES:
        assert (ROOT / rel).is_file(), rel