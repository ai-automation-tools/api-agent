from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.request import urlopen

FEED_URL = "https://public-api-lists.github.io/public-api-lists/api/all.json"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "api"


def normalize_entry(raw: dict) -> dict:
    auth = str(raw.get("auth") or "none").strip() or "none"
    return {
        "id": slugify(str(raw["name"])),
        "name": raw["name"],
        "category": raw.get("category") or "Uncategorized",
        "description": raw.get("description") or "",
        "docs_url": raw["url"],
        "auth": "none" if auth.lower() in {"no", "none", "null"} else auth,
        "base_url": raw["url"],
        "status": "candidate",
        "research_use_cases": [],
        "supported_operations": [],
        "risk_notes": [],
        "source_catalogs": [FEED_URL],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Refresh candidate API catalog from public-api-lists.")
    parser.add_argument("--output", default="data/catalog_cache/public_api_lists.normalized.json")
    parser.add_argument("--https-only", action="store_true", default=True)
    args = parser.parse_args()

    with urlopen(FEED_URL, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    raw_entries = payload.get("entries", payload if isinstance(payload, list) else [])
    entries = [
        normalize_entry(item)
        for item in raw_entries
        if not args.https_only or item.get("https") is True
    ]
    entries.sort(key=lambda item: (item["category"], item["name"]))

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(entries)} entries to {output}")


if __name__ == "__main__":
    main()

