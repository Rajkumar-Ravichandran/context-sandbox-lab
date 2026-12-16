# Trend source — why `context-mode`

**Window:** ~7 days ending 2026-12-15/16 (UTC).

| Repo | ~7d stars | Relevance |
|------|-----------|-----------|
| [stablyai/orca](https://github.com/stablyai/orca) | +20k | Parallel agent ADE |
| [mksglu/context-mode](https://github.com/mksglu/context-mode) | +5.3k (+12.7% harness week) | **Sandbox tool output + FTS search** |
| [pingdotgg/t3code](https://github.com/pingdotgg/t3code) | +8k | Agent remote control |

**Replication choice:** `context-mode` core pattern (store bulky tool output, keep context small, search on demand). This repo adds **measurement**: byte reduction, evidence recall, [TraceBench](../TraceBench) context benchmark bridge — not a full IDE plugin.

**Attribution:** Inspired by the public [context-mode](https://github.com/mksglu/context-mode) project; implementation and tests are original.