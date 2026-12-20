.PHONY: check install

PYTHON ?= python3.15

install:
	$(PYTHON) -m venv .venv && . .venv/bin/activate && python -m pip install -e ".[dev]"

check:
	./scripts/verify.sh
