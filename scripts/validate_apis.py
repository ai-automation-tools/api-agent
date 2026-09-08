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
        "category_coverage": category_coverage(catalog, taxonomy),
    }
    print(json.dumps(payload, indent=2))
    if missing_adapters or unknown_categories or unknown_tags or unknown_profile_categories:
        raise SystemExit(1)


def category_coverage(catalog: Catalog, taxonomy: CategoryTaxonomy) -> dict:
    """Advisory primary-category coverage, based on executable no-auth anchors.

    Tags do not establish coverage: planner category hints use the primary category.
    This is catalog coverage, not a guarantee of live availability or query relevance.
    """
    coverage = {}
    for category_id in sorted(taxonomy.by_id):
        entries = [entry for entry in catalog.entries if entry.category == category_id]
        anchors = []
        for entry in entries:
            adapter = ADAPTERS.get(entry.id)
            if (
                entry.status == "validated"
                and entry.auth == "none"
                and adapter is not None
                and set(entry.supported_operations).intersection(adapter.operations)
            ):
                anchors.append(entry.id)
        coverage[category_id] = {
            "catalog_apis": sorted(entry.id for entry in entries),
            "validated_no_auth_adapters": sorted(anchors),
        }
    return {
        "by_category": coverage,
        "uncovered_categories": [
            category_id
            for category_id, details in coverage.items()
            if not details["validated_no_auth_adapters"]
        ],
    }


if __name__ == "__main__":
    main()

