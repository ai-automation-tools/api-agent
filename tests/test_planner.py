from api_agent.catalog import Catalog
from api_agent.planner import Planner


def test_planner_selects_relevant_api() -> None:
    plan = Planner(Catalog.load()).plan("book author publication history", max_sources=2)
    assert "openlibrary" in plan.selected_apis


def test_planner_respects_no_auth_constraint() -> None:
    plan = Planner(Catalog.load()).plan("weather forecast", require_no_auth=True)
    assert plan.selected_apis


def test_planner_does_not_select_irrelevant_validated_apis() -> None:
    plan = Planner(Catalog.load()).plan("weather forecast", require_no_auth=True)
    assert "openmeteo" in plan.selected_apis
    assert "openlibrary" not in plan.selected_apis
    assert "worldbank" not in plan.selected_apis



def test_planner_ignores_stopwords_when_ranking_sources() -> None:
    plan = Planner(Catalog.load()).plan("population by country", require_no_auth=True)
    assert plan.selected_apis == ["worldbank"]