# Context sandbox lab

Open **context tool** for coding agents: store bulky tool output **outside** the context window, **search** with SQLite FTS5, **prove** byte reduction and evidence recall, and **integrate** via MCP + platform runbooks.

Inspired by the Dec 2026 surge in [context-mode](https://github.com/mksglu/context-mode); this repo is the **measurable, integratable** stack — benchmark gates, persistent sessions, hooks, and sibling links to [TraceBench](https://github.com/Rajkumar-Ravichandran/TraceBench) and [agent-evals-lab](https://github.com/Rajkumar-Ravichandran/agent-evals-lab).

```bash
git clone https://github.com/Rajkumar-Ravichandran/context-sandbox-lab.git
cd context-sandbox-lab
make check                    # 30+ tests + benchmark gate
context-sandbox demo          # ~99% reduction on 51KB fixture
context-sandbox report -o output/benchmark.html
context-sandbox mcp           # stdio MCP tools for Cursor / Claude Code / Codex
```

`make check` uses the local Python environment. It does not reinstall the package when `pytest` is already available, so repeat checks work offline. On a new environment, it installs the development dependencies once.

## What makes this helpful

| Capability | You get |
|------------|---------|
| **Sandbox** | Handles + metadata-only packets (no full stdout in context) |
| **Search** | FTS5 retrieval per handle; safe query sanitization; at most 20 snippets per call |
| **Sessions** | File-backed `~/.context-sandbox/sandbox.db` + stats |
| **Strategies** | Inline vs truncate vs sandbox — compare in code |
| **Benchmarks** | `data/benchmarks/context-suite.json` — local benchmark gate |
| **MCP** | `sandbox_ingest`, `sandbox_search`, `sandbox_session_stats` |
| **Integrations** | [Cursor](./integrations/CURSOR.md), [Claude Code](./integrations/CLAUDE_CODE.md), [Codex](./integrations/CODEX.md), [OpenCode](./integrations/OPENCODE.md), [agent-evals](./integrations/AGENT_EVALS.md), [TraceBench](./integrations/TRACE_BENCH.md) |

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
    print(sess.search(packet.handle, "ERROR"))
```

MIT — [LICENSE](./LICENSE).
