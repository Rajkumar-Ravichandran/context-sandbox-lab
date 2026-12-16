# OpenCode integration

OpenCode supports MCP tool servers. Add:

```json
{
  "context-sandbox": {
    "type": "stdio",
    "command": ["context-sandbox", "mcp"]
  }
}
```

Pair with [TraceBench](../TraceBench) context benchmarks to prove recall while bytes drop — see [TRACE_BENCH.md](./TRACE_BENCH.md).