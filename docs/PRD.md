# Product Requirements Document — AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall

A Slack-ready and CLI data analyst engine combining an owner-signed, effective-dated YAML semantic metric registry (`old weeks keep their formula`), a `sqlglot` read-only SQL AST firewall, SHA-256 query receipts, and a zero-config seeded demo warehouse alongside Snowflake, DuckDB, and PostgreSQL support.

## 1. Problem

Pointing an LLM directly at 200 raw warehouse tables produces plausible-looking wrong numbers, silently mutates historical WBR figures whenever definitions evolve, and exposes databases to prompt-injected DDL/DML statements. `ai-analyst-public` enforces one owner-signed SQL formula per metric with effective dates, validates every query through a `sqlglot` AST firewall, and attaches a SHA-256 SQL receipt to every reported number.

## 2. Users and Jobs-to-be-Done

| Persona | Job-to-be-Done |
|---|---|
| COO / VP Operations / Analytics Lead | Publish Weekly Operational Reviews (WBR/WOR) where every metric has one signed definition and historical weeks never shift retroactively. |
| Data / Analytics Engineer | Version metric SQL in git (`catalog/metrics.example.yaml`) with mandatory owner sign-off and automated pytest checks. |
| Security Engineer | Enforce AST-level read-only `SELECT` verification (`sqlglot`) and automatic row limits before any query touches Snowflake or Postgres. |

## 3. Core Capabilities

- Owner-signed, effective-dated Semantic Metric Catalog (`analyst/catalog.py`, `catalog/metrics.example.yaml`) resolving historical weeks accurately.
- `sqlglot` Read-Only SQL AST Firewall (`analyst/firewall.py`) blocking multi-statement queries, 13+ write/DDL AST node types, and unbounded `SELECT` scans.
- Zero-configuration seeded `SQLiteDemoWarehouse` (`analyst/warehouse.py`) so `wbr` and `check-sql` run in `<0.2s` right after clone.
- Weekly Operational Review Markdown & JSON compiler (`analyst/report.py`) stamping `(metric_id, formula_version, signed_by, sql_sha256)` on every section.

## 4. Configurable Inputs

Adopters configure the system for their own organization without editing core application logic:

| Variable | Default / Example | Purpose |
|---|---|---|
| `WAREHOUSE_BACKEND` | `sqlite_demo` | Active warehouse adapter (`sqlite_demo`, `duckdb`, `postgres`, or `snowflake`) |
| `METRIC_CATALOG_PATH` | `./catalog/metrics.example.yaml` | Path to your signed semantic metric registry YAML |
| `SQL_DEFAULT_ROW_LIMIT` | `1000` | Automatic `LIMIT` injected into ad-hoc read queries lacking an explicit limit |
| `SNOWFLAKE_ROLE` | `ANALYST_READONLY` | Read-only database role for defense-in-depth alongside the AST firewall |
| `SLACK_BOT_TOKEN` | `xoxb-...` | Optional Slack Bot token for WBR channel posting and thread Q&A |

## 5. Phasing and Stability Exit Criteria

1. **Phase 1 (Local Synthetic Run):** Clone the repository, copy `.env.example` to `.env`, and run the quickstart commands against synthetic seed data. Exit criterion: smoke checks pass with zero external credentials.
2. **Phase 2 (Read-Only Shadow Wiring):** Connect read-only credentials or webhook listeners in shadow/dry-run mode. Exit criterion: 100 consecutive events or queries reconcile cleanly against source records.
3. **Phase 3 (Production Cutover):** Enable live writes, alerts, or routing behind bounded retry and idempotency guards.

## 6. Non-Goals

- Shipping organization-specific business rules hardcoded in application source.
- Storing credentials, personal customer records, or tenant URLs inside version control.
- Replacing deterministic validation or arithmetic with unconstrained model prompts.
