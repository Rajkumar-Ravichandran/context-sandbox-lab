# Launch playbook — aim for GitHub trending

Trending is **velocity** (stars/day), not quality alone. This repo is positioned as **“context-mode pattern + proof”** — measurable sandbox + FTS + TraceBench bridge.

## Before you post (checklist)

- [ ] `./scripts/verify.sh` green
- [ ] `python -m context_sandbox.cli demo` prints ≥90% byte reduction
- [ ] README hero: problem → one command → number
- [ ] GitHub topics: `claude-code`, `codex`, `mcp`, `context-window`, `ai-agents`, `sqlite`, `evals`

## Week 0 — ship

1. Push the verified branch and run `make check` locally before merge. This repository does not use GitHub Actions.
2. Open 3 issues labeled `good first issue` (docs, CLI hook, TraceBench report HTML).
3. Pin **one screenshot** of `context-sandbox demo` output in README.

## Week 1 — distribution (organic)

| Channel | Message angle |
|---------|----------------|
| **X / Twitter** | “context-mode proved sandboxing works; we open-sourced the **eval harness** — 90%+ bytes out of context with FTS recall tests.” Link demo output, not a wall of text. |
| **Hacker News** | Title: *Show HN: Open eval harness for sandboxing agent tool output (FTS + byte gates)* — emphasize measurement vs plugin. |
| **Reddit** | r/LocalLLaMA, r/ClaudeAI — “how we test context sandboxing without shipping another IDE plugin” |
| **Lists** | Done: [awesome-ai-dev-tools PR #15](https://github.com/tiennm99/awesome-ai-dev-tools/pull/15) (context-mode); [issue #16](https://github.com/tiennm99/awesome-ai-dev-tools/issues/16) for this repo at 1k★. |
| **Sibling repos** | Link from agent-evals-lab + TraceBench README “Related”. |

## What *not* to do

- Buy stars or use ring networks (GitHub deletes, reputational risk).
- Claim parity with production plugins; lead with **eval + reference implementation**.
- Launch without a **single number** (byte reduction) in the first tweet.

## Feedback loop

- Watch **star velocity** days 1–3; if flat, tighten README hook or add **60s screen recording** (demo CLI only).
- Respond to every Issue/Discussion in 24h for first week (signals health to trending algorithms).

## Success criteria (realistic)

| Tier | Signal |
|------|--------|
| Good | 200+ stars week 1, forked by 10+ |
| Trending window | 500+ stars in 7d + GitHub Trending mention |
| Portfolio win | Cited in an awesome-list PR merge + TraceBench cross-doc |
