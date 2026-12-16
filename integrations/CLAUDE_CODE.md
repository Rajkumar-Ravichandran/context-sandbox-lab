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

The hook runs `context-sandbox hook-filter` on JSON stdin (see `hooks/claude-code/sandbox-filter.sh`).

```bash
echo '{"tool_output":"'$(python3 -c 'print("z"*4000)')'","min_bytes":500}' | context-sandbox hook-filter | jq .sandboxed
```

Set `CONTEXT_SANDBOX_SESSION` and optional `CONTEXT_SANDBOX_DB` for persistent handles.