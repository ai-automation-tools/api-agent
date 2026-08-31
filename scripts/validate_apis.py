from __future__ import annotations

import json

from api_agent.adapters import ADAPTERS
from api_agent.catalog import Catalog, CategoryTaxonomy, ProfileRegistry
from api_agent.models import APIEntry


def _quality_gaps(entry: APIEntry) -> list[str]:
    """Advisory catalog-quality fields an entry has not filled in yet."""
    gaps = []
    if not entry.attribution:
        gaps.append("attribution")
    if not entry.rate_limit_notes:
        gaps.append("rate_limit_notes")
    if not entry.freshness:
        gaps.append("freshness")
    if entry.commercial_use == "unknown":
        gaps.append("commercial_use")
    missing_examples = sorted(set(entry.supported_operations) - set(entry.example_params))
    if missing_examples:
        gaps.append(f"example_params for {', '.join(missing_examples)}")
    return gaps


def main() -> None:
    catalog = Catalog.load()
    taxonomy = CategoryTaxonomy.load()
    profiles = ProfileRegistry.load()
    missing_adapters = [
        entry.id
        for entry in catalog.entries
        if entry.supported_operations and entry.id not in ADAPTERS and entry.status != "disabled"
    ]
    unknown_categories = taxonomy.unknown_categories(catalog)
    unknown_tags = taxonomy.unknown_tags(catalog)
    unknown_profile_categories = profiles.unknown_categories(taxonomy)
    # Quality fields are advisory: report the gaps, do not fail on them.
    missing_quality_fields = {
        entry.id: gaps
        for entry in catalog.entries
        if (gaps := _quality_gaps(entry))
    }
    payload = {
        "total": len(catalog.entries),
        "statuses": catalog.statuses(),
        "categories": sorted(taxonomy.by_id),
        "registered_adapters": sorted(ADAPTERS),
        "missing_adapters": missing_adapters,
        "unknown_categories": unknown_categories,
        "unknown_tags": unknown_tags,
        "profiles": sorted(profiles.profiles),
        "unknown_profile_categories": unknown_profile_categories,
        "missing_quality_fields": missing_quality_fields,
    }
    print(json.dumps(payload, indent=2))
    if missing_adapters or unknown_categories or unknown_tags or unknown_profile_categories:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

