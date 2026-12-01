import subprocess
import sys
from pathlib import Path
import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
from analyst.catalog import MetricCatalog
from analyst.firewall import validate_and_cap_sql
from analyst.report import generate_weekly_review
from analyst.warehouse import SQLiteDemoWarehouse


def test_historical_weeks_keep_their_signed_formula_version():
    cat = MetricCatalog.from_yaml(REPO / "catalog" / "metrics.example.yaml")
    wh = SQLiteDemoWarehouse()

    # 2026-10-19 uses v1 (includes test account -> NORTH has 3 orders)
    oct_wbr = generate_weekly_review(cat, wh, "2026-10-19")
    m1_oct = next(m for m in oct_wbr["metrics"] if m["slug"] == "completed_orders")
    assert m1_oct["formula_version"] == 1
    assert dict((r["region"], r["value"]) for r in m1_oct["rows"])["NORTH"] == 3

    # 2026-11-16 uses v2 (excludes is_test_account=1 -> NORTH has 2 orders, not 3!)
    nov_wbr = generate_weekly_review(cat, wh, "2026-11-16")
    m1_nov = next(m for m in nov_wbr["metrics"] if m["slug"] == "completed_orders")
    assert m1_nov["formula_version"] == 2
    assert dict((r["region"], r["value"]) for r in m1_nov["rows"])["NORTH"] == 2


def test_unsigned_metric_is_rejected_at_load(tmp_path: Path):
    bad = tmp_path / "unsigned.yaml"
    bad.write_text(
        "metrics:\n  - id: M-9\n    slug: x\n    title: X\n    versions:\n      - version: 1\n        effective_from: '2026-01-01'\n        sql: SELECT 1\n"
    )
    with pytest.raises(ValueError, match="unsigned"):
        MetricCatalog.from_yaml(bad)


@pytest.mark.parametrize(
    "malicious_sql",
    [
        "DROP TABLE fact_orders",
        "DELETE FROM fact_orders WHERE 1=1",
        "UPDATE fact_orders SET amount_minor = 0",
        "INSERT INTO fact_orders VALUES ('x','2026-11-16','N',4000,60,50,100,0)",
        "SELECT * FROM fact_orders; DROP TABLE fact_orders;",
        "WITH d AS (SELECT 1) CREATE TABLE pwn AS SELECT * FROM d",
    ],
)
def test_ast_firewall_blocks_all_ddl_dml_and_stacked_queries(malicious_sql: str):
    v = validate_and_cap_sql(malicious_sql)
    assert v.allowed is False
    wh = SQLiteDemoWarehouse()
    with pytest.raises(PermissionError):
        wh.execute_read(malicious_sql)


def test_ast_firewall_injects_default_limit_on_unbounded_select():
    v = validate_and_cap_sql("SELECT region, amount_minor FROM fact_orders", default_limit=250)
    assert v.allowed is True
    assert "LIMIT 250" in v.safe_sql


def test_cli_wbr_and_check_sql_commands():
    ok = subprocess.run([sys.executable, str(REPO / "bin" / "analyst-cli.py"), "wbr", "--week", "2026-11-16"], capture_output=True, text=True, check=True)
    assert "M-001: Completed Fulfillment Orders (`v2`" in ok.stdout
    blocked = subprocess.run([sys.executable, str(REPO / "bin" / "analyst-cli.py"), "check-sql", "DROP TABLE users"], capture_output=True, text=True)
    assert blocked.returncode == 1
