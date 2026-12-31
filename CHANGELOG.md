# Changelog

## 2026-12-31

- Require retrieval queries to differ from scored evidence, so the benchmark does not use expected answers to retrieve themselves.
- Cap serialized stdio MCP responses at 64 KiB and return a bounded structured result when a tool response is larger.
- Compare full output, 512-character truncation, deterministic line filtering, metadata-only, and FTS retrieval. Report rough token estimates, recall, and byte reduction, with a regression case that exposes evidence lost by simple baselines.
