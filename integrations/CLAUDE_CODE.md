# Claude Code integration

## MCP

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

## Post-tool-use hook (example)

Copy `hooks/claude-code/post-tool-use.example.json` into your Claude Code hooks config directory and point `sandbox-cli` at your venv `context-sandbox` binary.

The hook pipes large stdout to `context-sandbox` session ingest (see `hooks/claude-code/sandbox-filter.sh`).