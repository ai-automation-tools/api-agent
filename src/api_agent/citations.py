from __future__ import annotations

from typing import Any

from api_agent.catalog import Catalog
from api_agent.models import ResultEnvelope


def citation_lines(envelopes: list[ResultEnvelope]) -> list[str]:
    lines: list[str] = []
    for envelope in envelopes:
        timestamp = envelope.retrieved_at.isoformat()
        lines.append(f"{envelope.source_api}: {envelope.source_url} (retrieved {timestamp})")
    return lines


def build_citation_records(
    envelopes: list[ResultEnvelope], catalog: Catalog | None = None
) -> list[dict[str, Any]]:
    """One citation record per envelope, enriched with the catalog's attribution and terms."""
    catalog = catalog or Catalog.load()
    records = []
    for envelope in envelopes:
        try:
            entry = catalog.get(envelope.source_api)
        except KeyError:
            entry = None
        records.append(
            {
                "source_api": envelope.source_api,
                "name": entry.name if entry else envelope.source_api,
                "source_url": envelope.source_url,
                "retrieved_at": envelope.retrieved_at.isoformat(),
                "attribution": entry.attribution if entry else None,
                "commercial_use": entry.commercial_use if entry else "unknown",
                "record_count": len(envelope.records),
                "warnings": envelope.warnings,
            }
        )
    return records


def build_citation_pack(
    envelopes: list[ResultEnvelope],
    missing_result_ids: list[str] | None = None,
    catalog: Catalog | None = None,
) -> dict[str, Any]:
    """A citation bundle ready to export as JSON or render as Markdown for a research report."""
    return {
        "sources": build_citation_records(envelopes, catalog),
        "missing_result_ids": missing_result_ids or [],
    }


def render_citation_pack_markdown(pack: dict[str, Any]) -> str:
    sources = pack.get("sources", [])
    missing = pack.get("missing_result_ids", [])

    lines = ["# Sources", ""]
    if not sources:
        lines.append("_No sources cited._")
    for record in sources:
        lines.append(
            f"- **{record['name']}** - {record['source_url']} "
            f"(retrieved {record['retrieved_at']}, {record['record_count']} records)"
        )
        if record.get("attribution"):
            lines.append(f"  - Attribution: {record['attribution']}")
        if record.get("commercial_use") not in ("allowed", None):
            lines.append(f"  - Commercial use: {record['commercial_use']}")
        for warning in record.get("warnings", []):
            lines.append(f"  - Warning: {warning}")

    if missing:
        lines.append("")
        lines.append(f"_Result IDs not found: {', '.join(missing)}._")

    lines.append("")
    return "\n".join(lines)
