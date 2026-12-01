# Low-Level Design (LLD) & Operations Runbook — AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall

This document defines the module responsibilities, environment contract, and operational procedures for `ai-analyst-public`.

## 1. Module and File Inventory

| Path | Responsibility |
|---|---|
| `catalog/metrics.example.yaml` | Canonical metric definitions with `id`, `owner`, `versions[]`, `effective_from`, and `signed_by` |
| `analyst/catalog.py` | `MetricCatalog` loader failing closed on unsigned metrics and resolving formulas by week |
| `analyst/firewall.py` | `validate_and_cap_sql()` AST validator and automatic `LIMIT` injector |
| `analyst/warehouse.py` | Seeded `SQLiteDemoWarehouse` and `QueryReceipt` SHA-256 provenance generator |
| `analyst/report.py` | Weekly Operational Review (`WBR`) Markdown and JSON compiler |
| `bin/analyst-cli.py` | Command-line runner for `wbr` generation and `check-sql` firewall verification |
| `tests/test_ai_analyst.py` | Pytest suite covering v1->v2 date cutovers, unsigned YAML rejection, and DDL/DML/injection blocking |

## 2. Environment Variable Contract

| Variable | Default / Example | Required | Description |
|---|---|---|---|
| `WAREHOUSE_BACKEND` | `sqlite_demo` | Yes | Active warehouse adapter (`sqlite_demo`, `duckdb`, `postgres`, or `snowflake`) |
| `METRIC_CATALOG_PATH` | `./catalog/metrics.example.yaml` | Yes | Path to your signed semantic metric registry YAML |
| `SQL_DEFAULT_ROW_LIMIT` | `1000` | Yes | Automatic `LIMIT` injected into ad-hoc read queries lacking an explicit limit |
| `SNOWFLAKE_ROLE` | `ANALYST_READONLY` | Yes | Read-only database role for defense-in-depth alongside the AST firewall |
| `SLACK_BOT_TOKEN` | `xoxb-...` | Yes | Optional Slack Bot token for WBR channel posting and thread Q&A |

## 3. Extension Recipe

1. Copy `catalog/metrics.example.yaml` to `catalog/metrics.yaml` and add your organization's core KPIs with owner sign-offs and `effective_from` dates.
2. Subclass/wire your read-only Snowflake, DuckDB, or PostgreSQL connection in `analyst/warehouse.py` (keeping `validate_and_cap_sql` at the execution choke point).
3. Schedule `bin/analyst-cli.py wbr --json` in cron/GitHub Actions to post signed weekly digests to Slack.

## 4. Operations Runbook

### 1. Generate Markdown WBR for a target week

```bash
python3 bin/analyst-cli.py wbr --week 2026-11-16
```

### 2. Emit machine-readable JSON WBR with SHA-256 receipts

```bash
python3 bin/analyst-cli.py wbr --week 2026-11-16 --json
```

### 3. Run full AST firewall & metric cutover test suite

```bash
pytest -q tests/
```
