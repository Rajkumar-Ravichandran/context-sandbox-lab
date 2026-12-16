# TraceBench integration

Sibling: [TraceBench](../TraceBench)

1. Load `examples/context-benchmark.json`.
2. For each case, build `sandbox-fts` strategy calls via `context_sandbox.benchmark_bridge.sandbox_strategy_calls`.
3. Evaluate with `tracebench.context_benchmark.evaluate_benchmark`.

Local test: `pytest tests/test_context_sandbox.py::test_tracebench_bridge` (skipped if TraceBench not checked out beside this repo).

```bash
cd ../TraceBench
python -m tracebench context-benchmark examples/context-benchmark.json
```