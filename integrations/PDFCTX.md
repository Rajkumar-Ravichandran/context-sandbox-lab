# pdfctx document retrieval (trend integration)

**Trend:** [StanislavV01/pdfctx](https://github.com/StanislavV01/pdfctx) (~+678★ / 7d MCP topic, Dec 2026) — fast local document retrieval for agents (PDF/Office/HTML) via MCP.

**Our layer:** sandbox + FTS for **bulky doc text** already ingested as tool output. Benchmark case `finance-bench-snippet` in `data/benchmarks/context-suite.json` measures evidence recall on finance-style prose without an LLM at index time.

## Run

```bash
context-sandbox bench
```

Expect recall gate ≥100% on the pdfctx-style case when using sandbox search before answer generation.