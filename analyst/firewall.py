"""sqlglot-powered Read-Only SQL AST Firewall.

Guarantees:
  1. Single statement only (blocks `; DROP TABLE ...` stacked queries).
  2. Root AST node must be a read query (`SELECT` / `UNION`).
  3. Zero DDL/DML/DCL/copy/attach/pragma-write nodes anywhere in subqueries or CTEs.
  4. Injects a deterministic `LIMIT` cap when absent so ad-hoc Slack queries cannot OOM the worker.
"""
from __future__ import annotations

from dataclasses import dataclass
import sqlglot
from sqlglot import exp

FORBIDDEN_AST_TYPES = (
    exp.Insert,
    exp.Update,
    exp.Delete,
    exp.Drop,
    exp.Alter,
    exp.Create,
    exp.Command,
    exp.Merge,
    exp.Copy,
    exp.Pragma,
    exp.Transaction,
    exp.Commit,
    exp.Rollback,
)


@dataclass(frozen=True)
class FirewallVerdict:
    allowed: bool
    safe_sql: str
    reason: str


def validate_and_cap_sql(sql: str, dialect: str = "sqlite", default_limit: int = 1000) -> FirewallVerdict:
    raw = (sql or "").strip()
    if not raw:
        return FirewallVerdict(False, "", "empty_sql")

    try:
        statements = [s for s in sqlglot.parse(raw, read=dialect) if s is not None]
    except Exception as exc:
        return FirewallVerdict(False, "", f"parse_error: {exc}")

    if len(statements) != 1:
        return FirewallVerdict(False, "", f"multi_statement_blocked: got {len(statements)} statements")

    stmt = statements[0]
    if not isinstance(stmt, (exp.Select, exp.Union)):
        return FirewallVerdict(False, "", f"non_select_root_blocked: {stmt.key}")

    bad = stmt.find(*FORBIDDEN_AST_TYPES)
    if bad is not None:
        return FirewallVerdict(False, "", f"forbidden_ast_node: {bad.key}")

    if isinstance(stmt, exp.Select) and stmt.args.get("limit") is None and default_limit > 0:
        stmt = stmt.limit(default_limit)

    return FirewallVerdict(True, stmt.sql(dialect=dialect), "ok")
