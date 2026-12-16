#!/usr/bin/env bash
# Claude Code PostToolUse: pipe hook JSON stdin → context-sandbox hook-filter → stdout.
set -euo pipefail
if ! command -v context-sandbox >/dev/null; then
  cat
  exit 0
fi
context-sandbox hook-filter