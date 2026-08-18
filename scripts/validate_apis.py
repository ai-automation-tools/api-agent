from __future__ import annotations

import json

from api_agent.adapters import ADAPTERS
from api_agent.catalog import Catalog


def main() -> None:
    catalog = Catalog.load()
    missing_adapters = [
        entry.id
        for entry in catalog.entries
        if entry.supported_operations and entry.id not in ADAPTERS and entry.status != "disabled"
    ]
    payload = {
        "total": len(catalog.entries),
        "statuses": catalog.statuses(),
        "registered_adapters": sorted(ADAPTERS),
        "missing_adapters": missing_adapters,
    }
    print(json.dumps(payload, indent=2))
    if missing_adapters:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

