# Cursor integration

1. Install: `pip install -e /path/to/context-sandbox-lab`
2. MCP (stdio) — add to Cursor MCP settings:

```json
{
  "mcpServers": {
    "context-sandbox": {
      "command": "context-sandbox",
      "args": ["mcp"]
    }
  }
}
```

3. Tools exposed: `sandbox_ingest`, `sandbox_search`, `sandbox_session_stats`
4. Workflow: after any large terminal read, call `sandbox_ingest` and pass only `context_text` to the model thread; use `sandbox_search` before answering detail questions.

See also [LAUNCH.md](../LAUNCH.md).