"""Generates Weekly Operational Reviews (WBR/WOR) with formula-version & SHA-256 query provenance."""
from __future__ import annotations

from .catalog import MetricCatalog
from .warehouse import SQLiteDemoWarehouse


def generate_weekly_review(catalog: MetricCatalog, warehouse: SQLiteDemoWarehouse, week_start: str) -> dict:
    sections = []
    for slug in catalog.slugs():
        mv = catalog.resolve_for_week(slug, week_start)
        receipt = warehouse.execute_read(mv.sql, {"week_start": week_start})
        sections.append(
            {
                "metric_id": mv.metric_id,
                "slug": mv.slug,
                "title": mv.title,
                "formula_version": mv.version,
                "effective_from": mv.effective_from,
                "signed_by": mv.signed_by,
                "sql_sha256": receipt.sql_sha256,
                "rows": receipt.rows,
            }
        )
    return {"week_start": week_start, "metrics": sections}


def render_markdown_wbr(wbr: dict) -> str:
    lines = [f"# Weekly Operational Review — Week of `{wbr['week_start']}`", ""]
    for m in wbr["metrics"]:
        lines.append(f"## {m['metric_id']}: {m['title']} (`v{m['formula_version']}`, signed `{m['signed_by']}`, sha `{m['sql_sha256']}`)")
        for r in m["rows"]:
            lines.append(f"- **{r['region']}**: `{r['value']}`")
        lines.append("")
    return "\n".join(lines)
