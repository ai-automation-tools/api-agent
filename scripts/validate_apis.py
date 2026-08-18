from __future__ import annotations

import json

from api_agent.adapters import ADAPTERS
from api_agent.catalog import Catalog, CategoryTaxonomy


def main() -> None:
    catalog = Catalog.load()
    taxonomy = CategoryTaxonomy.load()
    missing_adapters = [
        entry.id
        for entry in catalog.entries
        if entry.supported_operations and entry.id not in ADAPTERS and entry.status != "disabled"
    ]
    unknown_categories = taxonomy.unknown_categories(catalog)
    payload = {
        "total": len(catalog.entries),
        "statuses": catalog.statuses(),
        "categories": sorted(taxonomy.by_id),
        "registered_adapters": sorted(ADAPTERS),
        "missing_adapters": missing_adapters,
        "unknown_categories": unknown_categories,
    }
    print(json.dumps(payload, indent=2))
    if missing_adapters or unknown_categories:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

