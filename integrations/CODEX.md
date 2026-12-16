# Codex CLI integration

Codex and other terminal agents benefit from the same MCP server:

```bash
context-sandbox mcp
```

Register in your agent’s MCP config (stdio). Use `sandbox_ingest` immediately after shell tools that emit pages of logs; keep the user-visible transcript to handles + summaries only.

Benchmark locally:

```bash
context-sandbox bench
context-sandbox report -o output/benchmark.html
```