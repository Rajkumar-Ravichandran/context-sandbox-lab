# Context sandbox lab

[![M8ven Score](https://m8ven.ai/badge/mcp/rajkumar-ravichandran/context-sandbox-lab)](https://m8ven.ai/mcp/rajkumar-ravichandran/context-sandbox-lab?s=readme)

Open **context tool** for coding agents: store bulky tool output **outside** the context window, **search** with SQLite FTS5, **prove** byte reduction and evidence recall, and **integrate** via MCP + platform runbooks.

Inspired by the Dec 2026 surge in [context-mode](https://github.com/mksglu/context-mode); this repo is the **measurable, integratable** stack — benchmark gates, persistent sessions, hooks, and sibling links to [TraceBench](https://github.com/Rajkumar-Ravichandran/TraceBench) and [agent-evals-lab](https://github.com/Rajkumar-Ravichandran/agent-evals-lab).

```bash
git clone https://github.com/Rajkumar-Ravichandran/context-sandbox-lab.git
cd context-sandbox-lab
make check                    # 30+ tests + benchmark gate
context-sandbox demo          # ~99% reduction on a 177 KB fixture with unique evidence records
context-sandbox report -o output/benchmark.html
context-sandbox mcp           # stdio MCP tools for Cursor / Claude Code / Codex
```

Requires Python 3.13, 3.14, or 3.15. The install target uses Python 3.15 by default. Set
`PYTHON=python3.13` or `PYTHON=python3.14` to select another supported interpreter.

`make check` uses the local Python environment. It does not reinstall the package when `pytest` is already available, so repeat checks work offline. On a new environment, it installs the development dependencies once.

Token estimates use UTF-8 bytes divided by four. They are a rough comparison metric, not counts from a model tokenizer.

The benchmark reports metadata-only output separately from metadata plus FTS evidence pulls. Metadata-only has no evidence recall by design. Each case uses retrieval queries that differ from its scored evidence, so the evaluator does not supply the answer text as the query. The benchmark gate applies evidence recall to the FTS strategy. Every case with at least 2,000 inline bytes must meet the large-output reduction threshold. A suite with no large case fails this gate. This avoids counting retrieval evidence as part of the initial metadata packet and prevents one strong case from hiding a weak case.

## What makes this helpful

| Capability | You get |
|------------|---------|
| **Sandbox** | Metadata-only packets keep the full tool output outside context |
| **Search** | FTS5 retrieval returns matching evidence on demand; safe query sanitization; 8 KiB UTF-8 response budget by default, configurable up to 32 KiB |
| **Sessions** | File-backed `~/.context-sandbox/sandbox.db` + stats |
| **Strategies** | Compare full output, 512-character truncation, deterministic line filtering, metadata-only, and metadata plus FTS retrieval; report bytes, rough token estimates, and evidence recall |
| **Benchmarks** | `data/benchmarks/context-suite.json` — local benchmark gate |
| **MCP** | `sandbox_ingest`, `sandbox_search`, `sandbox_session_stats` |
| **Integrations** | [Cursor](./integrations/CURSOR.md), [Claude Code](./integrations/CLAUDE_CODE.md), [Codex](./integrations/CODEX.md), [OpenCode](./integrations/OPENCODE.md), [agent-evals](./integrations/AGENT_EVALS.md), [TraceBench](./integrations/TRACE_BENCH.md) |

### Tool-output preview safety

The default preview and retrieved search snippets withhold their text when they contain a listed instruction-like marker. Detection includes Unicode compatibility forms, case changes, invisible format characters, and extra whitespace. The full output remains in the local store. This narrow lexical check does not detect paraphrases or general prompt injection, and other snippets can still contain untrusted instructions. Treat all retrieved tool output as untrusted input and enforce instruction boundaries in the agent that consumes it.

## Plan & status

- **[PLAN.md](./PLAN.md)** — comprehensive roadmap and acceptance matrix  
- **[GOAL_STATUS.md](./GOAL_STATUS.md)** — phase tracking  
- **[LAUNCH.md](./LAUNCH.md)** — distribution toward GitHub trending  

## Quick API

```python
from context_sandbox.session import SandboxSession

with SandboxSession.open() as sess:  # noqa: SIM117 — close() explicit
    packet = sess.ingest("bash", huge_log)
    print(packet.context_text)  # small
    print(sess.search(packet.handle, "ERROR", max_bytes=4096))
```

Search limits the combined UTF-8 bytes in returned hit text. Evidence pulls also limit the full
formatted response, including result labels. Both use an 8 KiB default budget; a caller can
request up to 32 KiB. If one result exceeds the remaining budget, it ends with
`…[truncated]` when the budget can hold that marker. The limit excludes the MCP JSON wrapper.

The stdio MCP server also caps each serialized JSON-RPC response at 64 KiB. This cap counts UTF-8 bytes after JSON escaping. If a tool result is too large, the server returns a small structured truncation result. If the request ID alone prevents that response from fitting, the server returns a bounded JSON-RPC error with a null ID.

MIT — [LICENSE](./LICENSE).
