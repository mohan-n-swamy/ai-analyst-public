# AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall

[![Start](https://github.com/mohan-n-swamy/ai-analyst-public/actions/workflows/start.yml/badge.svg)](https://github.com/mohan-n-swamy/ai-analyst-public/actions/workflows/start.yml)

A Slack-ready and CLI data analyst engine combining an owner-signed, effective-dated YAML semantic metric registry (`old weeks keep their formula`), a `sqlglot` read-only SQL AST firewall, SHA-256 query receipts, and a zero-config seeded demo warehouse alongside Snowflake, DuckDB, and PostgreSQL support.

![AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall Overview](docs/screens/overview.png)

![Workflow & Execution Surface](docs/screens/workflow.png)

## Why This Exists

Pointing an LLM directly at 200 raw warehouse tables produces plausible-looking wrong numbers, silently mutates historical WBR figures whenever definitions evolve, and exposes databases to prompt-injected DDL/DML statements. `ai-analyst-public` enforces one owner-signed SQL formula per metric with effective dates, validates every query through a `sqlglot` AST firewall, and attaches a SHA-256 SQL receipt to every reported number.

## Key Capabilities

- Owner-signed, effective-dated Semantic Metric Catalog (`analyst/catalog.py`, `catalog/metrics.example.yaml`) resolving historical weeks accurately.
- `sqlglot` Read-Only SQL AST Firewall (`analyst/firewall.py`) blocking multi-statement queries, 13+ write/DDL AST node types, and unbounded `SELECT` scans.
- Zero-configuration seeded `SQLiteDemoWarehouse` (`analyst/warehouse.py`) so `wbr` and `check-sql` run in `<0.2s` right after clone.
- Weekly Operational Review Markdown & JSON compiler (`analyst/report.py`) stamping `(metric_id, formula_version, signed_by, sql_sha256)` on every section.

## Quickstart

```bash
git clone https://github.com/mohan-n-swamy/ai-analyst-public.git && cd ai-analyst-public && make start
```

When it works, you see Weekly Operational Review output for `2026-10-19` (v1) and `2026-11-16` (v2), a validated `check-sql` query with an injected `LIMIT`, and `10 passed` from `pytest`.

Prerequisites: Python 3.11+ (with `venv` and `pip`), `make`.

Next: copy `catalog/metrics.example.yaml` to `catalog/metrics.yaml` to define your own metrics, or set `WAREHOUSE_BACKEND` in `.env` to point at DuckDB, PostgreSQL, or Snowflake.

## Configure for Your Organization

Set your inputs in `.env` (see `.env.example` for every option):

| Variable | Example | Purpose |
|---|---|---|
| `WAREHOUSE_BACKEND` | `sqlite_demo` | Active warehouse adapter (`sqlite_demo`, `duckdb`, `postgres`, or `snowflake`) |
| `METRIC_CATALOG_PATH` | `./catalog/metrics.example.yaml` | Path to your signed semantic metric registry YAML |
| `SQL_DEFAULT_ROW_LIMIT` | `1000` | Automatic `LIMIT` injected into ad-hoc read queries lacking an explicit limit |
| `SNOWFLAKE_ROLE` | `ANALYST_READONLY` | Read-only database role for defense-in-depth alongside the AST firewall |
| `SLACK_BOT_TOKEN` | `xoxb-...` | Optional Slack Bot token for WBR channel posting and thread Q&A |

## Adaptation Steps

1. Copy `catalog/metrics.example.yaml` to `catalog/metrics.yaml` and add your organization's core KPIs with owner sign-offs and `effective_from` dates.
2. Subclass/wire your read-only Snowflake, DuckDB, or PostgreSQL connection in `analyst/warehouse.py` (keeping `validate_and_cap_sql` at the execution choke point).
3. Schedule `bin/analyst-cli.py wbr --json` in cron/GitHub Actions to post signed weekly digests to Slack.

## Documentation & AI Agent Discovery

- **[AI-README.md](AI-README.md)** — Machine-readable capabilities, required inputs, and adaptation playbook for Claude Code, Codex, Cursor, and AI agents.
- **Live Web & AI Index Page:** `https://mohan-n-swamy.github.io/repos/ai-analyst-public/`
- **[llms.txt](llms.txt)** & **[llms-full.txt](llms-full.txt)** — Structured `llmstxt.org` index and single-file complete specification corpus.
- **[ai-manifest.json](ai-manifest.json)** & **[.well-known/agent.json](.well-known/agent.json)** — Schema.org `SoftwareSourceCode` & Agent Card JSON metadata.
- **[AGENTS.md](AGENTS.md)** — Repository commands and invariants for coding agents.
- **[Product Requirements (PRD)](docs/PRD.md)** — Personas, jobs-to-be-done, inputs, and phasing.
- **[Working-Backwards PR-FAQ](docs/PR-FAQ.md)** — Press release, adopter FAQ, and engineering FAQ.
- **[High-Level Design (HLD)](docs/HLD.md)** — Mermaid architecture diagram, decisions, and scaling boundaries.
- **[Low-Level Design & Runbook (LLD)](docs/LLD.md)** — Module map, `.env` contract, and operational runbook.
- **[2026 Research & Landscape Notes](docs/RESEARCH-2026.md)** — Ecosystem comparison, standards alignment, and modernization decisions.

## Search Keywords

`text-to-sql`, `ai-analyst`, `slack-bot`, `snowflake`, `bigquery`, `postgresql`, `semantic-layer`, `business-intelligence`, `data-analytics`, `python`

## License

MIT — see [LICENSE](LICENSE).
