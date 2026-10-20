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

def test_a_word_inside_another_word_does_not_score() -> None:
    """The bug this scoring replaced: `text.count("is")` hit 11 of 13 entries.

    "is" lives inside "cisakev" and friends, so any question containing it scored the
    whole catalog and the query's real terms decided nothing.
    """
    catalog = Catalog.load()
    substring_hits = sum("is" in entry.searchable_text for entry in catalog.entries)
    assert substring_hits >= 10, "precondition: 'is' is still a substring of most entries"

    plan = Planner(catalog).plan("is it going to rain", require_no_auth=True)

    assert plan.selected_apis == ["openmeteo"]


def test_a_question_ranks_on_its_content_words() -> None:
    plan = Planner(Catalog.load()).plan(
        "what is the population of canada", require_no_auth=True
    )
    assert plan.selected_apis == ["worldbank"]


def test_a_query_of_only_filler_returns_an_empty_plan() -> None:
    """An honest empty plan beats ranking the catalog by an accident of spelling."""
    plan = Planner(Catalog.load()).plan("what is it", require_no_auth=True)
    assert plan.selected_apis == []
    assert "No catalog entries matched" in plan.reason


def test_generic_words_do_not_pull_in_unrelated_sources() -> None:
    plan = Planner(Catalog.load()).plan("microsoft company filings and market data", profile="market")
    assert "secedgar" in plan.selected_apis
    assert "openmeteo" not in plan.selected_apis


def test_compound_catalog_terms_stay_reachable() -> None:
    """Tokenizing on every non-alphanumeric run is what keeps whole-word scoring honest.

    `geo-places` and `search_places` must still answer to "places", or the fix would
    trade one recall bug for another.
    """
    plan = Planner(Catalog.load()).plan("places search", require_no_auth=True)
    assert "openmeteogeo" in plan.selected_apis or "nominatim" in plan.selected_apis


def test_an_identifier_is_split_into_searchable_tokens() -> None:
    # "CVE-2024-3094" was one unsplittable term before, so it matched nothing at all.
    plan = Planner(Catalog.load()).plan("CVE-2024-3094", require_no_auth=True)
    assert plan.selected_apis[0] == "nvd"


def test_a_common_verb_does_not_pull_in_unrelated_sources() -> None:
    """Catalog prose avoids "lookup": it sat in nine of thirteen entries, so it ranked
    a vulnerability catalog and an exchange-rate API behind every "... lookup" question.

    Only operation names still carry it (`lookup_postal_code`, `lookup_host`), and
    those are pinned to the adapters.
    """
    plan = Planner(Catalog.load()).plan("company cik lookup", require_no_auth=True)
    assert plan.selected_apis[0] == "secedgar"
    assert "cisakev" not in plan.selected_apis
    assert "frankfurter" not in plan.selected_apis
