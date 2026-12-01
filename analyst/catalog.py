"""Semantic Metric Registry resolving owner-signed formulas by historical `effective_from` week."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import yaml


@dataclass(frozen=True)
class MetricVersion:
    metric_id: str
    slug: str
    title: str
    version: int
    effective_from: str
    signed_by: str
    signed_at: str
    description: str
    sql: str


class MetricCatalog:
    def __init__(self, metrics_by_slug: dict[str, list[MetricVersion]]):
        self._by_slug = metrics_by_slug

    @classmethod
    def from_yaml(cls, path: Path) -> "MetricCatalog":
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        by_slug: dict[str, list[MetricVersion]] = {}
        for m in raw.get("metrics", []):
            versions = []
            for v in m.get("versions", []):
                if not v.get("signed_by") or not v.get("signed_at"):
                    raise ValueError(f"Metric {m['slug']} v{v.get('version')} is unsigned (owner signature required)")
                versions.append(
                    MetricVersion(
                        metric_id=m["id"],
                        slug=m["slug"],
                        title=m["title"],
                        version=int(v["version"]),
                        effective_from=str(v["effective_from"]),
                        signed_by=str(v["signed_by"]),
                        signed_at=str(v["signed_at"]),
                        description=str(v.get("description", "")),
                        sql=str(v["sql"]).strip(),
                    )
                )
            versions.sort(key=lambda x: x.effective_from)
            by_slug[m["slug"]] = versions
        return cls(by_slug)

    def slugs(self) -> list[str]:
        return list(self._by_slug.keys())

    def resolve_for_week(self, slug: str, week_start: str) -> MetricVersion:
        """Selects the latest signed formula version whose `effective_from <= week_start`.
        Guarantees historical weeks keep their original formula when definitions evolve.
        """
        versions = self._by_slug.get(slug)
        if not versions:
            raise KeyError(f"Unknown metric slug: {slug!r}")
        eligible = [v for v in versions if v.effective_from <= week_start]
        if not eligible:
            raise ValueError(f"No active formula for {slug!r} on week {week_start}")
        return eligible[-1]
