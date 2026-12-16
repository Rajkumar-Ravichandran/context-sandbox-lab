.PHONY: check install

install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -e ".[dev]"

check:
	./scripts/verify.sh