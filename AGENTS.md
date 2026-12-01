# AGENTS.md — AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall

Read this file first before modifying `ai-analyst-public`.

## Purpose

A Slack-ready and CLI data analyst engine combining an owner-signed, effective-dated YAML semantic metric registry (`old weeks keep their formula`), a `sqlglot` read-only SQL AST firewall, SHA-256 query receipts, and a zero-config seeded demo warehouse alongside Snowflake, DuckDB, and PostgreSQL support.

## Commands

```bash
python3 bin/analyst-cli.py wbr --week 2026-10-19   # evaluates using historical v1 formula
python3 bin/analyst-cli.py wbr --week 2026-11-16   # evaluates using post-cutover v2 formula
python3 bin/analyst-cli.py check-sql "SELECT region, COUNT(*) FROM fact_orders GROUP BY 1"
pytest -q tests/                                   # run all 10 cutover & SQL AST firewall tests
```

## Module Map

  - `catalog/metrics.example.yaml`: Canonical metric definitions with `id`, `owner`, `versions[]`, `effective_from`, and `signed_by`
  - `analyst/catalog.py`: `MetricCatalog` loader failing closed on unsigned metrics and resolving formulas by week
  - `analyst/firewall.py`: `validate_and_cap_sql()` AST validator and automatic `LIMIT` injector
  - `analyst/warehouse.py`: Seeded `SQLiteDemoWarehouse` and `QueryReceipt` SHA-256 provenance generator
  - `analyst/report.py`: Weekly Operational Review (`WBR`) Markdown and JSON compiler
  - `bin/analyst-cli.py`: Command-line runner for `wbr` generation and `check-sql` firewall verification
  - `tests/test_ai_analyst.py`: Pytest suite covering v1->v2 date cutovers, unsigned YAML rejection, and DDL/DML/injection blocking

## Invariants

1. Keep all organization names, credentials, domains, and thresholds in `.env` or external config files. Never hardcode company names, host IPs, or secrets in source files.
2. Deterministic business logic belongs in code and lookup tables, not inside LLM prompts.
3. Update `docs/HLD.md`, `docs/LLD.md`, and `.env.example` in the same commit whenever an interface or environment variable changes.
4. Run the repository smoke check and secret scan before opening a pull request.
