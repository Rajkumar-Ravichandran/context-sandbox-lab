# TraceBench integration

Sibling: [TraceBench](https://github.com/Rajkumar-Ravichandran/TraceBench)

| Layer | File |
|-------|------|
| OTLP trace suites | `examples/suite.json` |
| Context byte strategies | `examples/context-benchmark.json` |
| This repo’s suite | `data/benchmarks/context-suite.json` |

1. Run **in-repo gate**: `context-sandbox bench`
2. Optional sibling bridge: `pytest tests/test_context_sandbox.py::test_tracebench_bridge`
3. TraceBench CLI:

```bash
cd ../TraceBench
python -m tracebench context-benchmark examples/context-benchmark.json
```

Publish HTML from both: `context-sandbox report` and TraceBench’s context report command.