from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.request import urlopen

FEED_URL = "https://public-api-lists.github.io/public-api-lists/api/all.json"
DEFAULT_OUTPUT = Path("data/catalog_cache/candidate_review_queue.json")
DEFAULT_CATEGORIES_PATH = Path("config/api_categories.json")

# Free-text category labels the public-api-lists feed uses, mapped onto this
# repo's taxonomy slugs (config/api_categories.json). A label with no entry
# here is left unmapped so a reviewer assigns it instead of a guess landing
# silently in the registry.
FEED_CATEGORY_MAP: dict[str, str] = {
    "books": "books-media",
    "geocoding": "geo-places",
    "geolocation": "geo-places",
    "maps": "geo-places",
    "weather": "weather-environment",
    "environment": "weather-environment",
    "development": "economics-development",
    "open data": "economics-development",
    "government": "economics-development",
    "finance": "finance-markets",
    "currency exchange": "finance-markets",
    "cryptocurrency": "finance-markets",
    "business": "business-patents",
    "patent": "business-patents",
    "security": "cybersecurity-threat",
    "vulnerability": "cybersecurity-threat",
}


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "api"


def load_taxonomy_ids(categories_path: Path) -> set[str]:
    raw_categories = json.loads(categories_path.read_text(encoding="utf-8"))
    return {item["id"] for item in raw_categories}


def map_category(feed_category: str, taxonomy_ids: set[str]) -> str | None:
    slug = FEED_CATEGORY_MAP.get(feed_category.strip().lower())
    if slug is None or slug not in taxonomy_ids:
        return None
    return slug


def normalize_entry(raw: dict, taxonomy_ids: set[str]) -> dict:
    auth = str(raw.get("auth") or "none").strip() or "none"
    feed_category = raw.get("category") or "Uncategorized"
    category_slug = map_category(feed_category, taxonomy_ids)
    return {
        "id": slugify(str(raw["name"])),
        "name": raw["name"],
        "feed_category": feed_category,
        "category_slug": category_slug,
        "needs_category_review": category_slug is None,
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
    parser = argparse.ArgumentParser(
        description=(
            "Refresh candidate APIs from public-api-lists into a reviewable local "
            "queue, mapping each feed category onto a taxonomy slug where possible."
        )
    )
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--categories", default=str(DEFAULT_CATEGORIES_PATH))
    parser.add_argument("--https-only", action="store_true", default=True)
    args = parser.parse_args()

    taxonomy_ids = load_taxonomy_ids(Path(args.categories))

    with urlopen(FEED_URL, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    raw_entries = payload.get("entries", payload if isinstance(payload, list) else [])
    entries = [
        normalize_entry(item, taxonomy_ids)
        for item in raw_entries
        if not args.https_only or item.get("https") is True
    ]
    entries.sort(key=lambda item: (item["feed_category"], item["name"]))

    needs_review = sum(1 for item in entries if item["needs_category_review"])

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")
    print(
        f"Wrote {len(entries)} candidates to {output} "
        f"({needs_review} with a feed category that needs manual mapping)"
    )


if __name__ == "__main__":
    main()
