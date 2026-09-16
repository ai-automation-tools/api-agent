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


def test_non_weather_queries_still_reach_place_lookup_sources(
    mock_http: MockHTTP, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Suppression is scoped to the chain: a plain geocoding question still runs normally.

    This pins the suppression boundary, not good geocoding. Only the weather path strips
    filler words, so a direct question reaches the gazetteer as the raw string and finds
    nothing. That gap predates the chain rework and is tracked on the roadmap.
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
    envelopes = run_sync(executor.run_research_plan("coordinates for Seattle"))

    source_apis = [envelope.source_api for envelope in envelopes]
    assert "openmeteogeo" in source_apis
    # No chain ran, so the sibling geocoder is not suppressed either.
    assert "nominatim" in source_apis
    geocoding_request = next(
        request for request in mock_http.requests if urlparse(str(request.url)).path == "/v1/search"
    )
    # Current behavior, and a known wart: live, this raw string matches no place.
    assert query_params(geocoding_request)["name"] == ["coordinates for Seattle"]
