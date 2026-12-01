#!/usr/bin/env python3
"""analyst-cli.py — Run Weekly Operational Reviews & AST-firewalled SQL queries out of the box."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from analyst.catalog import MetricCatalog  # noqa: E402
from analyst.firewall import validate_and_cap_sql  # noqa: E402
from analyst.report import generate_weekly_review, render_markdown_wbr  # noqa: E402
from analyst.warehouse import SQLiteDemoWarehouse  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description="AI Analyst CLI — Governed Semantic Metrics & SQL AST Firewall")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_wbr = sub.add_parser("wbr", help="Generate Weekly Operational Review with query receipts")
    p_wbr.add_argument("--week", default="2026-11-16")
    p_wbr.add_argument("--catalog", default=str(REPO / "catalog" / "metrics.example.yaml"))
    p_wbr.add_argument("--json", action="store_true")

    p_sql = sub.add_parser("check-sql", help="Validate an ad-hoc SQL query through the read-only AST firewall")
    p_sql.add_argument("sql")

    args = ap.parse_args()
    if args.cmd == "wbr":
        cat = MetricCatalog.from_yaml(Path(args.catalog))
        wh = SQLiteDemoWarehouse()
        wbr = generate_weekly_review(cat, wh, args.week)
        print(json.dumps(wbr, indent=2) if args.json else render_markdown_wbr(wbr))
        return 0
    if args.cmd == "check-sql":
        v = validate_and_cap_sql(args.sql)
        print(json.dumps({"allowed": v.allowed, "safe_sql": v.safe_sql, "reason": v.reason}, indent=2))
        return 0 if v.allowed else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
