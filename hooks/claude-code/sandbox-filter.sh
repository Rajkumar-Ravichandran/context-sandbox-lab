#!/usr/bin/env bash
# Example: replace stdout in hook payload with sandbox packet (requires jq + context-sandbox on PATH).
set -euo pipefail
if ! command -v context-sandbox >/dev/null; then
  exit 0
fi
# Placeholder — wire to your hook JSON stdin format; see Claude Code hooks docs.
context-sandbox session-demo >/dev/null 2>&1 || true
exit 0