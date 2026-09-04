from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

SCRIPT_PATH = Path(__file__).parent.parent / "scripts" / "refresh_catalog.py"


def load_refresh_catalog():
    spec = importlib.util.spec_from_file_location("refresh_catalog", SCRIPT_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["refresh_catalog"] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


refresh_catalog = load_refresh_catalog()

TAXONOMY_IDS = {
    "books-media",
    "geo-places",
    "weather-environment",
    "economics-development",
    "finance-markets",
    "business-patents",
    "cybersecurity-threat",
}


def test_known_feed_category_maps_to_its_taxonomy_slug() -> None:
    entry = refresh_catalog.normalize_entry(
        {"name": "Open Library", "category": "Books", "url": "https://openlibrary.org"},
        TAXONOMY_IDS,
    )
    assert entry["feed_category"] == "Books"
    assert entry["category_slug"] == "books-media"
    assert entry["needs_category_review"] is False


def test_unmapped_feed_category_is_flagged_for_review() -> None:
    entry = refresh_catalog.normalize_entry(
        {"name": "Mystery API", "category": "Space Oddities", "url": "https://example.com"},
        TAXONOMY_IDS,
    )
    assert entry["category_slug"] is None
    assert entry["needs_category_review"] is True


def test_mapped_slug_not_in_taxonomy_is_treated_as_unmapped() -> None:
    # A stale FEED_CATEGORY_MAP entry pointing at a retired taxonomy slug
    # must not silently pass a category the taxonomy no longer defines.
    entry = refresh_catalog.normalize_entry(
        {"name": "Book Finder", "category": "Books", "url": "https://example.com"},
        taxonomy_ids=TAXONOMY_IDS - {"books-media"},
    )
    assert entry["category_slug"] is None
    assert entry["needs_category_review"] is True


def test_missing_feed_category_defaults_to_uncategorized_and_needs_review() -> None:
    entry = refresh_catalog.normalize_entry(
        {"name": "No Category API", "url": "https://example.com"}, TAXONOMY_IDS
    )
    assert entry["feed_category"] == "Uncategorized"
    assert entry["needs_category_review"] is True
