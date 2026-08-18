from api_agent.catalog import Catalog


def test_catalog_loads_seed_entries() -> None:
    catalog = Catalog.load()
    assert "openlibrary" in catalog.by_id
    assert "worldbank" in catalog.by_id
    assert catalog.get("openlibrary").status == "validated"


def test_catalog_search_filters_auth() -> None:
    catalog = Catalog.load()
    results = catalog.search("country population", auth="none", limit=5)
    assert results
    assert all(entry.auth == "none" for entry in results)

