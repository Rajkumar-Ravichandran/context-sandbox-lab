# Context sandbox lab

**Keep tool output out of your agent’s context window** — store offline, search with SQLite FTS5, **prove** byte reduction and evidence recall (the pattern behind the fastest-growing agent-harness repos in Dec 2026).

Inspired by the sandbox + search idea in [context-mode](https://github.com/mksglu/context-mode); this repo is the **open eval harness** + Python reference, wired to [TraceBench](https://github.com/Rajkumar-Ravichandran/TraceBench) benchmarks.

```bash
git clone https://github.com/Rajkumar-Ravichandran/context-sandbox-lab.git
cd context-sandbox-lab
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m context_sandbox.cli demo
make check
```

Example demo line:

```text
byte reduction         : 94.2%
```

## Why this exists (trend → engineering)

| Fast riser (7d, Dec 2026) | Pattern |
|---------------------------|---------|
| [context-mode](https://github.com/mksglu/context-mode) | Sandbox tool output + FTS |
| [stablyai/orca](https://github.com/stablyai/orca) | Agent fleet / ADE |
| [pingdotgg/t3code](https://github.com/pingdotgg/t3code) | Control local agents remotely |

We **replicate the sandbox pattern** and add **acceptance tests** so you can gate CI on context cost — not vibes.

## API sketch

```python
from context_sandbox import ToolSandbox

sb = ToolSandbox(preview_chars=0)  # metadata-only packet (smallest context)
packet = sb.ingest("read_file", huge_stdout)
# agent sees packet.context_text only — not `huge_stdout`
snippets = sb.search(packet.handle, "error code 418")
```

## Siblings

- [agent-evals-lab](https://github.com/Rajkumar-Ravichandran/agent-evals-lab) — agent evaluation curriculum  
- [TraceBench](https://github.com/Rajkumar-Ravichandran/TraceBench) — context efficiency benchmarks  
- [backend-engineering-lab](https://github.com/Rajkumar-Ravichandran/backend-engineering-lab) — systems portfolio  

**Launch checklist:** [LAUNCH.md](./LAUNCH.md) · **Plan:** [PLAN.md](./PLAN.md)

MIT — [LICENSE](./LICENSE).