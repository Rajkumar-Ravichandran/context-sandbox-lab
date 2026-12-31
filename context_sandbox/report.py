"""HTML benchmark report."""

from __future__ import annotations

import html
from typing import Any


def render_benchmark_html(result: dict[str, Any]) -> str:
    rows = []
    for case in result["cases"]:
        for name, metrics in case["strategies"].items():
            rows.append(
                "<tr>"
                f"<td>{html.escape(case['id'])}</td>"
                f"<td>{html.escape(name)}</td>"
                f"<td>{metrics['output_bytes']}</td>"
                f"<td>{metrics['estimated_tokens']}</td>"
                f"<td>{metrics['evidence_recall']:.0%}</td>"
                f"<td>{metrics['byte_reduction_vs_inline']:.1%}</td>"
                "</tr>"
            )
    status = "PASS" if result["passed"] else "FAIL"
    gate = result["gate"]
    large_avg = gate["large_case_average_byte_reduction"]
    large_text = "Not measured" if large_avg is None else f"{large_avg:.1%}"
    failures = ", ".join(html.escape(f) for f in result.get("failures", []))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Context benchmark {html.escape(result["suite_id"])}</title>
<style>body{{font:15px system-ui;max-width:960px;margin:2rem auto}}table{{border-collapse:collapse;width:100%}}
th,td{{border:1px solid #ccc;padding:.5rem;text-align:left}}</style></head>
<body><h1>Context sandbox benchmark — {status}</h1>
<p>Suite <code>{html.escape(result["suite_id"])}</code></p>
<p>Metadata-only packets omit evidence by design. Evidence recall and the byte-reduction gate apply to sandbox-fts.</p>
<p>Token estimates use UTF-8 bytes divided by four; they are not model-tokenizer counts.</p>
<p>Gate requires FTS evidence recall of {gate["min_evidence_recall"]:.1%} and at least
{gate["min_large_case_byte_reduction"]:.1%} average byte reduction across large cases.
Measured large-case average: {large_text} across {gate["large_case_count"]} cases.</p>
{f"<p><strong>Failures:</strong> {failures}</p>" if failures else ""}
<table><thead><tr><th>Case</th><th>Strategy</th><th>Bytes</th><th>Estimated tokens</th><th>Recall</th><th>Reduction vs inline</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table></body></html>
"""
