#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
if ! python -c 'import pytest' >/dev/null 2>&1; then
  echo "pytest is missing; installing project development dependencies."
  python -m pip install -q -e ".[dev]"
fi
python -m pytest tests -q
python -m context_sandbox.cli bench
echo "context-sandbox-lab: all tests + benchmark gate passed"
