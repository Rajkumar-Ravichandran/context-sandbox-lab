import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from context_sandbox.benchmark import load_suite, run_suite
from context_sandbox.report import render_benchmark_html


def test_report_html_contains_suite_id() -> None:
    result = run_suite(load_suite())
    html = render_benchmark_html(result)
    assert result["suite_id"] in html
    assert "<table>" in html