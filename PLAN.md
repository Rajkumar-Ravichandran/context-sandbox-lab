# Context sandbox lab — comprehensive plan

## 0. Trend identification (done)

Dec 2026 fastest **agent-harness** velocity: [mksglu/context-mode](https://github.com/mksglu/context-mode) (+5k/week, +12.7%). Thesis: **tool output must live outside the context window** with **search-on-demand**.

This repo becomes the **open, measurable, integratable** context tool — not a closed plugin.

---

## 1. Vision — “most helpful context tool”

| Pillar | Deliverable |
|--------|-------------|
| **Store** | Durable SQLite FTS5 per session; handles never inline full bodies |
| **Retrieve** | Safe FTS queries + fallback substring for evidence recall |
| **Strategies** | Compare inline / truncate / sandbox-meta / sandbox+FTS pulls |
| **Measure** | In-repo benchmark suite + local gate + HTML report |
| **Integrate** | MCP server, Claude Code hooks, Cursor/TraceBench/agent-evals runbooks |
| **Harden** | Adversarial tool-output tests (injection, hyphens, colons, concurrency) |

---

## 2. Integration matrix (target)

| Platform | Artifact | Status |
|----------|----------|--------|
| **Any MCP client** | `context-sandbox mcp` stdio server | Build |
| **Claude Code** | `hooks/claude-code/post-tool-use.example.json` + `hook-filter` | Done |
| **Cursor** | `integrations/CURSOR.md` + MCP config snippet | Build |
| **Codex / OpenCode** | `integrations/CODEX.md`, `OPENCODE.md` | Build |
| **TraceBench** | Bridge + example strategy in `data/benchmarks/` | Build |
| **agent-evals-lab** | Stage 7 fuzz fixtures + `integrations/AGENT_EVALS.md` | Build |
| **Local validation** | `scripts/bench_gate.sh` + `scripts/verify.sh` | Done |

---

## 3. Acceptance matrix (comprehensive)

| ID | Criterion | Test / gate |
|----|-----------|-------------|
| 1.1–1.4 | Core sandbox + FTS | `tests/test_context_sandbox.py` |
| 2.1 | Persistent session + stats | `tests/test_session.py` |
| 2.2 | Strategy comparison API | `tests/test_strategies.py` |
| 2.3 | Benchmark gate passes default suite | `tests/test_benchmark_gate.py` |
| 2.4 | HTML report renders | `tests/test_report.py` |
| 3.1 | Adversarial queries safe | `tests/test_adversarial.py` |
| 3.2 | Concurrent ingest | `tests/test_concurrent.py` |
| 4.1 | MCP tools list/call smoke | `tests/test_mcp.py` |
| 4.2 | Integration docs exist (6 files) | `tests/test_integrations.py` |
| 4.3 | Post-tool hook replaces large `tool_output` | `tests/test_hooks_module.py` |
| 4.4 | Summarize-lines strategy (deterministic) | `tests/test_summarize.py` |
| 4.5 | TraceBench export artifact | `tests/test_tracebench_export.py` |
| 5.1 | `bench_gate.sh` exits 0 | `make check` |

---

## 4. Phased execution

| Phase | Scope | Exit |
|-------|--------|------|
| **1** | Session store, strategies, benchmark suite + gate | 20+ tests |
| **2** | MCP + CLI (`bench`, `report`, `mcp`) | integratable locally |
| **3** | Hooks + platform runbooks + sibling links | matrix ✅ |
| **4** | TraceBench + agent-evals deep links / shared fixtures | portfolio hub |

---

## 5. Non-goals (honesty)

- Replacing context-mode’s 17-agent installer matrix in v1.
- Hosted SaaS or telemetry.
- LLM summarization inside the hot path (strategy hook reserved for later).

---

## 6. Master checklist

- [x] Trend pick documented
- [x] Phase 1 complete
- [x] Phase 2 complete
- [x] Phase 3 complete
- [x] 30+ tests green (`make check`)
- [x] Linked from agent-evals-lab PORTFOLIO
- [x] Phase 4 — in-repo TraceBench export + `export-tracebench` CLI
- [x] Phase 4b — awesome PR #15, issue #16, TraceBench PR #33 (`docs/UPSTREAM_PR.md`)
