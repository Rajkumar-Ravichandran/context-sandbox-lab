# Context sandbox lab — master plan

## 0. Trend signal (7d star velocity, Dec 2026)

Sources: [Momentum 7d cohort](https://momentum.bitsky.ai/f/top-7d.html) (snapshot 2026-12-15), [awesome-ai-dev-tools trending](https://github.com/tiennm99/awesome-coding-agents), [Agent Harnesses digest 2026-12-13](https://github.com/RyanAlberts/best-of-Agent-Harnesses/releases/tag/digest-2026-12-13).

| Rank | Repository | ~7d stars | Why it matters |
|------|------------|-----------|----------------|
| 1 | [stablyai/orca](https://github.com/stablyai/orca) | +20k | Parallel coding-agent fleet / ADE |
| 2 | [ccch1mneyyy/dsh-Go](https://github.com/ccch1mneyyy/dsh-Go) | +16k | Mobile DeepSeek harness |
| 3 | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | +15k | Agent-native 3D + MCP |
| — | **[mksglu/context-mode](https://github.com/mksglu/context-mode)** | **+5.3k / +12.7%** | **Tool-output sandbox + FTS search; fastest-growing harness category** |
| — | [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill) | +4.7k | Agent security audit skill |
| — | [pingdotgg/t3code](https://github.com/pingdotgg/t3code) | +8.3k | Remote control for local agents |

**Pick:** `context-mode` — replicable core (sandbox bulky tool output, retrieve via search) without cloning the full multi-agent plugin surface. We add an **eval-first PLAN**: measurable byte reduction, evidence recall, TraceBench benchmark bridge.

**Reuse (do not rebuild):** [TraceBench](../TraceBench) `context_benchmark.py` for strategy comparison; [agent-evals-lab](../agent-evals-lab) adversarial tool-output stage for fuzz patterns.

---

## 1. Deliverable

Python package `context_sandbox` in repo `context-sandbox-lab`:

- `ToolSandbox` — ingest tool output → short **context packet** (handle + preview).
- `SqliteFtsStore` — FTS5 search over stored bodies.
- `metrics` — byte reduction ratio, estimated tokens.
- `benchmark_bridge` — build `sandbox+search` call lists compatible with TraceBench context benchmarks.

---

## 2. Acceptance matrix

| ID | Criterion | Test |
|----|-----------|------|
| 1.1 | Full tool body never appears verbatim in context packet | `test_packet_excludes_full_body` |
| 1.2 | ≥90% byte reduction vs inline on 50KB fixture | `test_reduction_large_output` |
| 1.3 | FTS retrieves evidence substring after ingest | `test_fts_finds_evidence` |
| 1.4 | Multi-handle isolation (wrong handle → no leak) | `test_handle_isolation` |
| 2.1 | TraceBench benchmark: sandbox strategy beats baseline bytes with 100% evidence recall | `test_tracebench_bridge` (skip if sibling missing) |
| 2.2 | Integration doc links TraceBench + context-mode inspiration | `test_integration_docs` |

---

## 3. Phases

| Phase | Exit |
|-------|------|
| 0 | PLAN approved (this file) |
| 1 | `context_sandbox` module + unit tests |
| 2 | TraceBench bridge + fixture benchmark |
| 3 | CI + README + PORTFIOLO cross-links |

---

## 4. Master checklist

- [x] Trend table + pick documented
- [x] All acceptance IDs green
- [x] `scripts/verify.sh` green
- [x] GitHub push + LAUNCH.md for trending distribution