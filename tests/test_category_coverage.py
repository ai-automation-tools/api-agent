import importlib.util
import json
from pathlib import Path

import pytest

from api_agent.catalog import Catalog, CategoryTaxonomy
from api_agent.models import CategoryEntry

spec = importlib.util.spec_from_file_location(
    "validate_apis", Path(__file__).parent.parent / "scripts" / "validate_apis.py"
)
validate_apis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate_apis)


def test_current_catalog_covers_every_category():
    report = validate_apis.category_coverage(Catalog.load(), CategoryTaxonomy.load())
    assert report["uncovered_categories"] == []
    assert report["by_category"]["books-media"]["validated_no_auth_adapters"] == [
        "openlibrary"
    ]
    # Nominatim and Zippopotam stay "limited"; Open-Meteo geocoding is the geo anchor.
    assert report["by_category"]["geo-places"]["validated_no_auth_adapters"] == [
        "openmeteogeo"
    ]


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "candidate"},
        {"status": "limited"},
        {"status": "requires_key"},
        {"status": "disabled"},
        {"auth": "apiKey"},
        {"id": "unregistered"},
        {"supported_operations": []},
        {"supported_operations": ["not_implemented"]},
    ],
)
def test_non_executable_or_non_anchor_entries_leave_a_gap(changes):
    entry = Catalog.load().get("openlibrary").model_copy(update=changes)
    report = validate_apis.category_coverage(Catalog([entry]), CategoryTaxonomy.load())
    assert "books-media" in report["uncovered_categories"]
    assert report["by_category"]["books-media"]["catalog_apis"] == [entry.id]


def test_tags_do_not_hide_empty_primary_categories():
    entry = Catalog.load().get("openlibrary").model_copy(update={"tags": ["new-domain"]})
    taxonomy = CategoryTaxonomy([
        CategoryEntry(id="new-domain", name="New", description="Empty category"),
        CategoryTaxonomy.load().get("books-media"),
    ])
    report = validate_apis.category_coverage(Catalog([entry]), taxonomy)
    assert report["uncovered_categories"] == ["new-domain"]
    assert report["by_category"]["new-domain"]["catalog_apis"] == []
    assert list(report["by_category"]) == ["books-media", "new-domain"]


def test_validation_prints_coverage_and_gaps_are_advisory(monkeypatch, capsys):
    taxonomy = CategoryTaxonomy.load()
    taxonomy.by_id["empty-domain"] = CategoryEntry(
        id="empty-domain", name="Empty", description="No APIs yet"
    )
    monkeypatch.setattr(validate_apis.CategoryTaxonomy, "load", lambda: taxonomy)
    validate_apis.main()
    payload = json.loads(capsys.readouterr().out)
    assert payload["category_coverage"]["uncovered_categories"] == ["empty-domain"]
    assert payload["missing_adapters"] == []
