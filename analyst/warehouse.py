"""Pluggable Warehouse Adapter (SQLite Demo, DuckDB, PostgreSQL, Snowflake) with SHA-256 Query Receipts."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import re
import sqlite3
import time

from .firewall import validate_and_cap_sql


@dataclass(frozen=True)
class QueryReceipt:
    sql_executed: str
    sql_sha256: str
    dialect: str
    row_count: int
    elapsed_ms: float
    rows: list[dict]


class SQLiteDemoWarehouse:
    """Zero-config in-memory warehouse seeded with multi-region weekly fulfillment data (including test accounts to prove v1->v2 cutover)."""

    dialect = "sqlite"

    def __init__(self) -> None:
        self.conn = sqlite3.connect(":memory:")
        self.conn.row_factory = sqlite3.Row
        self._seed()

    def _seed(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE fact_orders (
                order_id TEXT PRIMARY KEY,
                week_start TEXT NOT NULL,
                region TEXT NOT NULL,
                status_code INTEGER NOT NULL,
                promised_minutes INTEGER NOT NULL,
                actual_minutes INTEGER NOT NULL,
                amount_minor INTEGER NOT NULL,
                is_test_account INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        rows = [
            # Historical week 2026-10-19 (before v2 cutover on 2026-11-01)
            ("O-101", "2026-10-19", "NORTH", 4000, 60, 48, 85000, 0),
            ("O-102", "2026-10-19", "NORTH", 4000, 60, 55, 92000, 0),
            ("O-103", "2026-10-19", "NORTH", 4000, 60, 40, 0, 1),      # internal test order
            ("O-104", "2026-10-19", "SOUTH", 4000, 60, 75, 110000, 0), # SLA miss (75 > 60)
            # Post-cutover week 2026-11-16 (after v2 cutover on 2026-11-01)
            ("O-201", "2026-11-16", "NORTH", 4000, 60, 42, 95000, 0),
            ("O-202", "2026-11-16", "NORTH", 4000, 60, 51, 88000, 0),
            ("O-203", "2026-11-16", "NORTH", 4000, 60, 35, 0, 1),      # internal test order (excluded in v2!)
            ("O-204", "2026-11-16", "SOUTH", 4000, 60, 58, 125000, 0),
            ("O-205", "2026-11-16", "SOUTH", 4000, 60, 82, 99000, 0),  # SLA miss
        ]
        self.conn.executemany("INSERT INTO fact_orders VALUES (?,?,?,?,?,?,?,?)", rows)
        self.conn.commit()

    def execute_read(self, sql: str, params: dict | None = None) -> QueryReceipt:
        bound_sql = sql
        if params:
            for k, v in params.items():
                if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*$", k):
                    raise ValueError(f"Invalid parameter key: {k!r}")
                lit = f"'{str(v).replace(chr(39), chr(39)*2)}'" if isinstance(v, str) else str(int(v))
                bound_sql = re.sub(rf":{k}\b", lit, bound_sql)

        verdict = validate_and_cap_sql(bound_sql, dialect=self.dialect)
        if not verdict.allowed:
            raise PermissionError(f"SQL blocked by AST firewall: {verdict.reason}")

        t0 = time.perf_counter()
        cur = self.conn.execute(verdict.safe_sql)
        out_rows = [dict(r) for r in cur.fetchall()]
        elapsed = round((time.perf_counter() - t0) * 1000.0, 3)
        digest = hashlib.sha256(verdict.safe_sql.encode("utf-8")).hexdigest()[:16]
        return QueryReceipt(
            sql_executed=verdict.safe_sql,
            sql_sha256=digest,
            dialect=self.dialect,
            row_count=len(out_rows),
            elapsed_ms=elapsed,
            rows=out_rows,
        )
