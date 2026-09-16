from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from conftest import MockHTTP, load_fixture

from api_agent.catalog import Catalog, CategoryTaxonomy, ProfileRegistry
from api_agent.executor import Executor, run_sync
from api_agent.planner import Planner
from api_agent.query_log import QueryLog
from api_agent.result_store import ResultStore

REPO_ROOT = Path(__file__).resolve().parents[1]


def make_temp_executor(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Executor:
    catalog = Catalog.load(
        REPO_ROOT / "config/api_registry.seed.json",
        REPO_ROOT / "config/api_registry.local.json",
    )
    taxonomy = CategoryTaxonomy.load(REPO_ROOT / "config/api_categories.json")
    profiles = ProfileRegistry.load(REPO_ROOT / "config/research_profiles.json")
    monkeypatch.setattr("api_agent.planner.CategoryTaxonomy.load", lambda: taxonomy)
    monkeypatch.setattr("api_agent.planner.ProfileRegistry.load", lambda: profiles)
    monkeypatch.chdir(tmp_path)
    return Executor(
        catalog=catalog,
        result_store=ResultStore(tmp_path / "history/index.json"),
        query_log=QueryLog(tmp_path / "query_log/index.json"),
    )


def query_params(request: httpx.Request) -> dict[str, list[str]]:
    return parse_qs(urlparse(str(request.url)).query)


def test_executor_rejects_unallowlisted_operation() -> None:
    with pytest.raises(ValueError, match="not allowlisted"):
        run_sync(Executor().run_api_operation("openlibrary", "raw_http_get", {"url": "https://example.com"}))


def test_run_research_plan_chains_place_lookup_into_weather(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    geocoding_payload = load_fixture("openmeteogeo_search_places.json")
    openmeteo_payload = load_fixture("openmeteo_forecast.json")

    def handler(request: httpx.Request) -> httpx.Response:
        path = urlparse(str(request.url)).path
        if path == "/v1/search":
            return httpx.Response(200, json=geocoding_payload)
        if path == "/v1/forecast":
            return httpx.Response(200, json=openmeteo_payload)
        return httpx.Response(404, json={"error": f"unexpected path: {path}"})

    mock_http.serve_with(handler)

    executor = make_temp_executor(tmp_path, monkeypatch)
    envelopes = run_sync(
        executor.run_research_plan("weather forecast in Seattle tomorrow", max_sources=1)
    )

    assert [envelope.source_api for envelope in envelopes] == ["openmeteogeo", "openmeteo"]
    # The place name is extracted from the question; the raw query is not a place.
    assert query_params(mock_http.requests[0]) == {
        "name": ["Seattle"],
        "count": ["1"],
        "language": ["en"],
        "format": ["json"],
    }
    assert envelopes[0].records[0]["name"] == "Seattle"
    assert envelopes[1].query["latitude"] == 47.60621
    assert envelopes[1].query["longitude"] == -122.33207
    assert query_params(mock_http.requests[1])["forecast_days"] == ["3"]
    assert executor.result_store.list_recent()["total"] == 2

    logged = executor.query_log.list_recent()["queries"]
    assert len(logged) == 1
    assert logged[0]["query"] == "weather forecast in Seattle tomorrow"
    assert logged[0]["selected_apis"] == ["openmeteogeo", "openmeteo"]
    assert len(logged[0]["result_ids"]) == 2


def test_place_weather_chain_does_not_re_geocode_through_a_sibling_source(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A plan wide enough to select a second geocoder must not call it with the raw query.

    "weather in Seattle" ranks Open-Meteo, the geocoding anchor, and Nominatim. Without
    suppression the loop hands the sibling the whole question as a place name, spending a
    call to return nothing. The original chain test used max_sources=1, which hid this.
    """
    geocoding_payload = load_fixture("openmeteogeo_search_places.json")
    openmeteo_payload = load_fixture("openmeteo_forecast.json")

    def handler(request: httpx.Request) -> httpx.Response:
        path = urlparse(str(request.url)).path
        if path == "/v1/search":
            return httpx.Response(200, json=geocoding_payload)
        if path == "/v1/forecast":
            return httpx.Response(200, json=openmeteo_payload)
        # Nominatim's /search, or anything else, is a failure rather than a fallback.
        return httpx.Response(404, json={"error": f"unexpected path: {path}"})

    mock_http.serve_with(handler)

    executor = make_temp_executor(tmp_path, monkeypatch)
    plan = Planner(executor.catalog).plan("weather in Seattle", require_no_auth=True)
    assert "nominatim" in plan.selected_apis, "precondition: the plan selects a sibling geocoder"

    envelopes = run_sync(executor.run_research_plan("weather in Seattle"))

    assert [envelope.source_api for envelope in envelopes] == ["openmeteogeo", "openmeteo"]
    assert [urlparse(str(request.url)).path for request in mock_http.requests] == [
        "/v1/search",
        "/v1/forecast",
    ]

def test_place_lookup_sources_get_the_place_name_not_the_whole_question(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every place-lookup source is stripped, not just the one the chain uses.

    These adapters match an exact place name, so the raw question finds nothing. Before
    this, only the weather chain stripped, so a direct geocoding question returned empty.
    """
    geocoding_payload = load_fixture("openmeteogeo_search_places.json")
    nominatim_payload = load_fixture("nominatim_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        path = urlparse(str(request.url)).path
        if path == "/v1/search":
            return httpx.Response(200, json=geocoding_payload)
        if path == "/search":
            return httpx.Response(200, json=nominatim_payload)
        return httpx.Response(404, json={"error": f"unexpected path: {path}"})

    mock_http.serve_with(handler)
    executor = make_temp_executor(tmp_path, monkeypatch)
    run_sync(executor.run_research_plan("geocode Seattle"))

    assert len(mock_http.requests) >= 2, "precondition: the plan selects both geocoders"
    for request in mock_http.requests:
        params = query_params(request)
        assert params.get("name", params.get("q")) == ["Seattle"]


def test_non_place_sources_still_receive_the_full_query(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stripping is scoped to place lookup; a search API wants the whole question."""
    mock_http.serve_with(
        lambda request: httpx.Response(200, json=load_fixture("openlibrary_search.json"))
    )

    executor = make_temp_executor(tmp_path, monkeypatch)
    run_sync(executor.run_research_plan("books by isaac asimov"))

    assert query_params(mock_http.requests[0])["q"] == ["books by isaac asimov"]


def test_a_place_query_that_is_entirely_filler_falls_back_to_the_raw_query(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Stripping must never hand an adapter an empty search term."""
    executor = make_temp_executor(tmp_path, monkeypatch)

    assert executor._as_place_query({"q": "weather forecast"}, "weather forecast") == {
        "q": "weather forecast"
    }


def test_spoken_question_filler_is_stripped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Questions people actually ask carry auxiliaries and pronouns, not just prepositions."""
    executor = make_temp_executor(tmp_path, monkeypatch)

    assert executor._as_place_query({"q": "x"}, "is it going to rain in Seattle") == {"q": "Seattle"}
    assert executor._as_place_query({"q": "x"}, "how much rain will there be in Tokyo") == {
        "q": "Tokyo"
    }


def test_stripping_leaves_multi_word_place_names_intact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Conjunctions that sit inside real place names are deliberately not stopwords."""
    executor = make_temp_executor(tmp_path, monkeypatch)

    assert executor._as_place_query({"q": "x"}, "where is Isle of Man") == {"q": "Isle of Man"}
    assert executor._as_place_query({"q": "x"}, "coordinates for Sao Tome and Principe") == {
        "q": "Sao Tome and Principe"
    }


def test_non_weather_queries_still_reach_place_lookup_sources(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Suppression is scoped to the chain: a plain geocoding question still runs normally."""
    geocoding_payload = load_fixture("openmeteogeo_search_places.json")
    nominatim_payload = load_fixture("nominatim_search.json")

    def handler(request: httpx.Request) -> httpx.Response:
        path = urlparse(str(request.url)).path
        if path == "/v1/search":
            return httpx.Response(200, json=geocoding_payload)
        if path == "/search":
            return httpx.Response(200, json=nominatim_payload)
        return httpx.Response(404, json={"error": f"unexpected path: {path}"})

    mock_http.serve_with(handler)

    executor = make_temp_executor(tmp_path, monkeypatch)
    envelopes = run_sync(executor.run_research_plan("coordinates for Seattle"))

    source_apis = [envelope.source_api for envelope in envelopes]
    assert "openmeteogeo" in source_apis
    # No chain ran, so the sibling geocoder is not suppressed either.
    assert "nominatim" in source_apis
    geocoding_request = next(
        request for request in mock_http.requests if urlparse(str(request.url)).path == "/v1/search"
    )
    assert query_params(geocoding_request)["name"] == ["Seattle"]
