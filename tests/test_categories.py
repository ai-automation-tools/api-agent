import json

import pytest
from pydantic import ValidationError

from api_agent.catalog import Catalog, CategoryTaxonomy
from api_agent.models import APIEntry, CategoryEntry
from api_agent.planner import Planner


def make_entry(category: str) -> APIEntry:
    return APIEntry(
        id="example",
        name="Example",
        category=category,
        description="Example entry.",
        docs_url="https://example.com/docs",
        auth="none",
        base_url="https://example.com",
        status="candidate",
    )


def test_every_catalog_category_is_in_the_taxonomy() -> None:
    taxonomy = CategoryTaxonomy.load()
    assert taxonomy.unknown_categories(Catalog.load()) == []


def test_unknown_category_is_reported_with_its_api() -> None:
    taxonomy = CategoryTaxonomy.load()
    catalog = Catalog([make_entry("Economics / finance")])
    assert taxonomy.unknown_categories(catalog) == [
        {"api": "example", "category": "Economics / finance"}
    ]


def test_duplicate_category_ids_are_rejected(tmp_path) -> None:
    duplicated = [
        {"id": "geo-places", "name": "One", "description": "First."},
        {"id": "geo-places", "name": "Two", "description": "Second."},
    ]
    path = tmp_path / "api_categories.json"
    path.write_text(json.dumps(duplicated), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate category ids"):
        CategoryTaxonomy.load(path)


def test_query_hints_must_be_single_lowercase_tokens() -> None:
    with pytest.raises(ValidationError, match="single lowercase tokens"):
        CategoryEntry(
            id="finance-markets",
            name="Finance / markets",
            description="Rates and filings.",
            query_hints=["exchange rate", "Ticker"],
        )


def test_shipped_hints_can_actually_match_query_terms() -> None:
    # Scoring splits the query on whitespace, so a multi-word or capitalized
    # hint would sit in the file looking useful and never match anything.
    for category in CategoryTaxonomy.load().categories:
        for hint in category.query_hints:
            assert hint == hint.lower().strip()
            assert " " not in hint


def test_hints_for_unknown_category_are_empty() -> None:
    assert CategoryTaxonomy.load().hints_for("no-such-category") == []


def test_category_hint_alone_can_select_a_source() -> None:
    # "income" appears in no World Bank entry text, only in the category's
    # query_hints, so this fails the moment the taxonomy link breaks.
    catalog = Catalog.load()
    assert "income" not in catalog.get("worldbank").searchable_text
    assert "worldbank" in Planner(catalog).plan("income", require_no_auth=True).selected_apis
