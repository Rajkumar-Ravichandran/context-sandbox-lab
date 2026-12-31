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
    assert "sandbox-meta" in html
    assert "sandbox-fts" in html
    assert "truncate-512" in html
    assert "summarize-lines" in html
    assert "Estimated tokens" in html
    assert "Metadata-only packets omit evidence by design" in html
    assert (
        f"{result['gate']['large_case_average_byte_reduction']:.1%}" in html
    )
    assert "large cases" in html
