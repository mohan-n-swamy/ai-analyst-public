.PHONY: start

VENV := .venv

start: .env $(VENV)/.deps
	$(VENV)/bin/python bin/analyst-cli.py wbr --week 2026-10-19
	$(VENV)/bin/python bin/analyst-cli.py wbr --week 2026-11-16
	$(VENV)/bin/python bin/analyst-cli.py check-sql "SELECT region, COUNT(*) FROM fact_orders GROUP BY 1"
	$(VENV)/bin/pytest -q tests/

.env:
	cp .env.example .env

$(VENV)/.deps: pyproject.toml
	[ -x $(VENV)/bin/python ] || python3 -m venv $(VENV)
	$(VENV)/bin/pip install --no-cache-dir -q -e '.[dev]'
	touch $@
