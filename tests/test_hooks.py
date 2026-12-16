from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_claude_hook_files_exist() -> None:
    assert (ROOT / "hooks/claude-code/sandbox-filter.sh").is_file()
    assert (ROOT / "hooks/claude-code/post-tool-use.example.json").is_file()


def test_bench_gate_script_exists() -> None:
    script = ROOT / "scripts/bench_gate.sh"
    assert script.is_file()
    assert script.stat().st_mode & 0o111