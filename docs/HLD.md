# High-Level Design (HLD) — AI Analyst — Governed Warehouse Data Analyst & SQL AST Firewall

A Slack-ready and CLI data analyst engine combining an owner-signed, effective-dated YAML semantic metric registry (`old weeks keep their formula`), a `sqlglot` read-only SQL AST firewall, SHA-256 query receipts, and a zero-config seeded demo warehouse alongside Snowflake, DuckDB, and PostgreSQL support.

## 1. System Topology

```mermaid
flowchart LR
    YAML["Signed metrics.yaml (v1, v2...)"] --> Catalog["effective_from Resolver"]
    Catalog --> AST["sqlglot Read-Only AST Firewall"]
    AdHoc["Slack Thread Q&A SQL"] --> AST
    AST -->|"SELECT + LIMIT"| WH["Snowflake / DuckDB / Seeded Demo"]
    WH --> Receipt["WBR Report + SHA-256 SQL Receipt"]
```

## 2. Architectural Decisions and Rejected Alternatives

| Decision | Why It Holds | Rejected Alternative |
|---|---|---|
| Effective-dated metric versions (`effective_from`) | Preserves exact historical WBR accountability when business definitions tighten (e.g., excluding test orders from Nov 1 onward). | Overwriting a single SQL view in place |
| `sqlglot` AST parsing instead of regex keyword bans | Accurately inspects CTEs, unions, and dialect syntax while injecting `LIMIT` cleanly. | Brittle `if 'DROP' in sql` string checks |
| Built-in seeded `SQLiteDemoWarehouse` | Lets evaluators test version cutovers, receipts, and AST blocking in 200ms with zero cloud credentials. | Requiring a live Snowflake account just to run `hello world` |

## 3. Data Flow and Failure Boundaries

1. **Configuration Boundary:** Startup validates `.env` variables and declarative config schemas before accepting traffic or running scheduled jobs.
2. **Adapter Boundary:** External services (databases, chat channels, HRMS, warehouses, or LLM providers) sit behind explicit adapter modules so failures stay isolated and testable with local mocks.
3. **Observability and Audit:** State transitions and job executions emit structured logs and deterministic status records rather than mutating state silently.

## 4. Scaling Notes

- **1x to 10x load:** Single-node Docker Compose or process supervisor handles standard team workloads with indexed database queries and bounded worker concurrency.
- **First bottleneck at 10x+:** High-frequency webhook or batch ingestion queues; mitigate by separating the stateless HTTP receiver from background worker processes sharing Redis or PostgreSQL locks.
