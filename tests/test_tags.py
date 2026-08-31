import pytest
from pydantic import ValidationError

from api_agent.catalog import Catalog, CategoryTaxonomy
from api_agent.models import APIEntry
from api_agent.planner import Planner


def make_entry(category: str, tags: list[str], api_id: str = "example") -> APIEntry:
    return APIEntry(
        id=api_id,
        name="Example",
        category=category,
        description="Example entry.",
        docs_url="https://example.com/docs",
        auth="none",
        base_url="https://example.com",
        status="candidate",
        tags=tags,
    )


def test_tag_filter_selects_only_tagged_entries() -> None:
    catalog = Catalog.load()
    results = catalog.search("", tag="geo-places", limit=10)
    assert [entry.id for entry in results] == ["restcountries"]


def test_tag_filter_does_not_match_the_primary_category() -> None:
    # Nominatim *is* geo-places, but the tag filter reads tags only.
    catalog = Catalog.load()
    assert "nominatim" not in {entry.id for entry in catalog.search("", tag="geo-places")}


def test_tag_filter_is_case_insensitive() -> None:
    catalog = Catalog.load()
    assert catalog.search("", tag="GEO-PLACES", limit=10)


def test_tags_may_not_repeat_the_primary_category() -> None:
    with pytest.raises(ValidationError, match="must not repeat the primary category"):
        make_entry("geo-places", ["geo-places"])


def test_duplicate_tags_are_rejected() -> None:
    with pytest.raises(ValidationError, match="duplicate tags"):
        make_entry("geo-places", ["books-media", "books-media"])


def test_every_shipped_tag_is_in_the_taxonomy() -> None:
    assert CategoryTaxonomy.load().unknown_tags(Catalog.load()) == []


def test_unknown_tag_is_reported_with_its_api() -> None:
    catalog = Catalog([make_entry("geo-places", ["no-such-slug"])])
    assert CategoryTaxonomy.load().unknown_tags(catalog) == [
        {"api": "example", "tag": "no-such-slug"}
    ]


def test_tags_do_not_feed_planner_category_scoring() -> None:
    # Tags are a filter dimension, not a ranking signal: scoring a tag's
    # query_hints pulled Frankfurter into "population by country".
    plan = Planner(Catalog.load()).plan("population by country", require_no_auth=True)
    assert plan.selected_apis == ["worldbank"]
