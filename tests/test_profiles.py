import pytest

from api_agent.catalog import Catalog, ProfileRegistry
from api_agent.models import APIEntry, ResearchProfile
from api_agent.planner import Planner


def _entry(api_id: str, category: str, **overrides) -> APIEntry:
    base = {
        "id": api_id,
        "name": api_id,
        "category": category,
        "description": "cve vulnerability stock ticker lookup",
        "docs_url": "https://example.org/docs",
        "auth": "none",
        "base_url": "https://example.org",
        "status": "validated",
    }
    return APIEntry.model_validate(base | overrides)


def test_seed_profiles_load_and_default_matches_previous_behavior() -> None:
    registry = ProfileRegistry.load()
    default = registry.get(None)
    assert default.max_sources == 3
    assert default.require_no_auth is True
    assert default.status_bonus("validated") == 3
    assert default.status_bonus("limited") == 1
    assert default.status_bonus("requires_key") == -3
    assert default.status_bonus("candidate") == 0


def test_unknown_profile_names_the_known_ones() -> None:
    with pytest.raises(KeyError, match="catalog_expansion"):
        ProfileRegistry.load().get("nope")


def test_profile_category_weight_reorders_equally_relevant_apis() -> None:
    catalog = Catalog([_entry("threatapi", "cybersecurity-threat"), _entry("marketapi", "finance-markets")])
    planner = Planner(catalog)

    security = planner.plan("cve stock lookup", profile="security")
    market = planner.plan("cve stock lookup", profile="market")

    assert security.selected_apis[0] == "threatapi"
    assert market.selected_apis[0] == "marketapi"


def test_category_weight_does_not_resurrect_irrelevant_apis() -> None:
    catalog = Catalog([_entry("threatapi", "cybersecurity-threat", description="unrelated")])
    assert Planner(catalog).plan("sourdough baking", profile="security").selected_apis == []


def test_profile_supplies_max_sources_and_explicit_argument_wins() -> None:
    catalog = Catalog.load()
    planner = Planner(catalog, profiles=ProfileRegistry({"wide": ResearchProfile(max_sources=5)}))
    assert len(planner.plan("country population weather", profile="wide").selected_apis) > 1
    assert len(planner.plan("country population weather", profile="wide", max_sources=1).selected_apis) == 1


def test_profile_category_weights_reference_real_taxonomy_slugs() -> None:
    from api_agent.catalog import CategoryTaxonomy

    assert ProfileRegistry.load().unknown_categories(CategoryTaxonomy.load()) == []
