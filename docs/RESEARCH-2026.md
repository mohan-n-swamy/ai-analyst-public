# 2026 Conversational Data Analyst & Semantic Layer Research

In 2026, raw schema-dump Text-to-SQL tools routinely fail executive adoption for two non-ML reasons:
1. **Metric Drift Across Teams:** Auditing real enterprise warehouses commonly uncovers 30-40 conflicting SQL definitions for core KPIs (`completed_orders`, `net_revenue`, `on_time_sla`) across BI sheets, Slack bots, and Python notebooks.
2. **Retroactive History Mutation:** Updating a SQL view overwrites prior weeks' numbers, breaking week-over-week accountability unless formulas are **effective-dated**.
3. **Regex SQL Filters Are Trivial to Bypass:** Keyword blocklists fail on CTEs or vendor-specific commands; parsing into a typed AST (`sqlglot`) combined with `READ ONLY` warehouse credentials provides true defense-in-depth.

`ai-analyst-public` packages all three into a clean, dependency-light Python foundation with an instant built-in demo warehouse.
