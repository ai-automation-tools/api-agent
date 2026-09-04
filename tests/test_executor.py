from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from conftest import MockHTTP, load_fixture

from api_agent.catalog import Catalog, CategoryTaxonomy, ProfileRegistry
from api_agent.executor import Executor, run_sync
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
    nominatim_payload = load_fixture("nominatim_search.json")
    openmeteo_payload = load_fixture("openmeteo_forecast.json")

    def handler(request: httpx.Request) -> httpx.Response:
        path = urlparse(str(request.url)).path
        if path == "/search":
            return httpx.Response(200, json=nominatim_payload)
        if path == "/v1/forecast":
            return httpx.Response(200, json=openmeteo_payload)
        return httpx.Response(404, json={"error": f"unexpected path: {path}"})

    mock_http.serve_with(handler)

    executor = make_temp_executor(tmp_path, monkeypatch)
    envelopes = run_sync(
        executor.run_research_plan("weather forecast in Seattle tomorrow", max_sources=1)
    )

    assert [envelope.source_api for envelope in envelopes] == ["nominatim", "openmeteo"]
    assert query_params(mock_http.requests[0]) == {
        "q": ["Seattle"],
        "format": ["jsonv2"],
        "limit": ["1"],
    }
    assert envelopes[0].records[0]["display_name"].startswith("Seattle")
    assert envelopes[1].query["latitude"] == 47.6038321
    assert envelopes[1].query["longitude"] == -122.3300624
    assert query_params(mock_http.requests[1])["forecast_days"] == ["3"]
    assert executor.result_store.list_recent()["total"] == 2

    logged = executor.query_log.list_recent()["queries"]
    assert len(logged) == 1
    assert logged[0]["query"] == "weather forecast in Seattle tomorrow"
    assert logged[0]["selected_apis"] == ["nominatim", "openmeteo"]
    assert len(logged[0]["result_ids"]) == 2
