# agent-evals-lab integration

Sibling: [agent-evals-lab](https://github.com/Rajkumar-Ravichandran/agent-evals-lab)

| agent-evals stage | context-sandbox-lab |
|-------------------|---------------------|
| s07 adversarial fuzzing | `context_sandbox.adversarial` injection detection + preview redaction |
| s09 FinOps | Byte/token proxies in `metrics.py` — gate context cost like dollar cost |
| Portfolio hub | [PORTFOLIO.md](https://github.com/Rajkumar-Ravichandran/agent-evals-lab/blob/main/PORTFOLIO.md) links here |

Run both gates in CI:

```bash
cd ../agent-evals-lab && make check
cd ../context-sandbox-lab && make check
```