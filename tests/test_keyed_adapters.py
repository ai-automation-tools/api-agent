import json
import traceback
from pathlib import Path

import httpx
import pytest
from conftest import load_fixture

from api_agent.adapters.base import KeyedAPIError, MissingAPIKeyError
from api_agent.adapters.fred import FredAdapter
from api_agent.adapters.shodan import ShodanAdapter
from api_agent.catalog import Catalog
from api_agent.executor import Executor, run_sync
from api_agent.planner import Planner
from api_agent.result_store import ResultStore

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    (FredAdapter, "search_series", {"q": "interest rate", "limit": 1}, "FRED_API_KEY", "api_key"),
    (ShodanAdapter, "lookup_host", {"ip": "8.8.8.8"}, "SHODAN_API_KEY", "key"),
]


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for _, _, _, variable, _ in CASES:
        monkeypatch.setenv(variable, "test-secret")


def test_fred_normalization_and_persistence(mock_http):
    mock_http.serve(load_fixture("fred_search.json"))
    catalog = Catalog.load(ROOT / "config/api_registry.seed.json", ROOT / "absent.json")
    executor = Executor(catalog=catalog, result_store=ResultStore())
    result = run_sync(executor.run_api_operation("fred", "search_series", {"q": "rate", "limit": 1}))
    assert mock_http.request.url.path == "/fred/series/search"
    assert dict(mock_http.request.url.params) == {
        "search_text": "rate", "file_type": "json", "limit": "1", "api_key": "test-secret"
    }
    assert result.records[0]["id"] == "FEDFUNDS"
    assert result.records[0]["units"] == "Percent"
    assert len(result.records) == 1
    assert "2 matching" in result.warnings[0]
    assert "api_key" not in result.source_url
    for path in Path("data").rglob("*.json"):
        assert "test-secret" not in path.read_text()
    assert json.loads(Path(result.raw_ref).read_text())["count"] == 2


def test_fred_missing_fields(mock_http):
    mock_http.serve({"seriess": [{"id": "TEST"}]})
    result = run_sync(FredAdapter().run("search_series", {"q": "test"}))
    assert result.records[0]["title"] is None


def test_fred_empty(mock_http):
    mock_http.serve({"count": 0, "seriess": []})
    result = run_sync(FredAdapter().run("search_series", {"q": "none"}))
    assert result.records == []
    assert result.warnings


def test_shodan_passive_minified_lookup(mock_http):
    mock_http.serve(load_fixture("shodan_host.json"))
    result = run_sync(ShodanAdapter().run("lookup_host", {"ip": "8.8.8.8"}))
    assert mock_http.request.method == "GET"
    assert mock_http.request.url.path == "/shodan/host/8.8.8.8"
    assert dict(mock_http.request.url.params) == {"minify": "true", "key": "test-secret"}
    assert result.records[0]["ports"] == [53]
    assert result.records[0]["org"] == "Google"
    assert "key=" not in result.source_url
    assert "test-secret" not in result.model_dump_json()
    assert "test-secret" not in Path(result.raw_ref).read_text()


def test_shodan_not_found(mock_http):
    mock_http.serve({"error": "No information available"}, status_code=404)
    result = run_sync(ShodanAdapter().run("lookup_host", {"ip": "8.8.8.8"}))
    assert result.records == []
    assert result.warnings
    assert result.raw_ref is None


@pytest.mark.parametrize("adapter,operation,params,variable,key_param", CASES)
def test_missing_key_fails_before_network(adapter, operation, params, variable, key_param, monkeypatch):
    monkeypatch.delenv(variable)
    with pytest.raises(MissingAPIKeyError, match=variable):
        run_sync(adapter().run(operation, params))


@pytest.mark.parametrize("status", [301, 401, 403, 429, 500])
@pytest.mark.parametrize("adapter,operation,params,variable,key_param", CASES)
def test_http_errors_do_not_expose_credentials(
    adapter, operation, params, variable, key_param, status, mock_http
):
    mock_http.serve({"error": "test-secret"}, status_code=status)
    with pytest.raises(KeyedAPIError) as error:
        run_sync(adapter().run(operation, params))
    assert error.value.status_code == status
    assert "test-secret" not in "".join(traceback.format_exception(error.value))
    assert len(mock_http.requests) == 1


@pytest.mark.parametrize("failure", ["timeout", "invalid-json"])
def test_transport_and_parse_errors_are_safe(failure, mock_http):
    def handler(request):
        if failure == "timeout":
            raise httpx.ReadTimeout(f"failed at {request.url}", request=request)
        return httpx.Response(200, text="test-secret")
    mock_http.serve_with(handler)
    with pytest.raises(KeyedAPIError) as error:
        run_sync(FredAdapter().run("search_series", {"q": "rate"}))
    assert "test-secret" not in "".join(traceback.format_exception(error.value))


@pytest.mark.parametrize("params", [{"q": ""}, {"q": "x", "limit": 0}, {"q": "x", "limit": 1001}])
def test_fred_rejects_invalid_input(params):
    with pytest.raises(ValueError):
        run_sync(FredAdapter().run("search_series", params))


def test_shodan_rejects_non_ip_and_does_not_guess_targets():
    adapter = ShodanAdapter()
    with pytest.raises(ValueError):
        run_sync(adapter.run("lookup_host", {"ip": "example.com/scan"}))
    assert adapter.default_params_for_query("check this host please") == {}
    assert adapter.default_params_for_query("8.8.8.8") == {"ip": "8.8.8.8"}


@pytest.mark.parametrize("adapter,operation,params,variable,key_param", CASES)
def test_unsupported_operation(adapter, operation, params, variable, key_param):
    with pytest.raises(ValueError, match="Unsupported"):
        run_sync(adapter().run("scan", params))


def test_keyed_sources_require_planner_opt_in(monkeypatch):
    monkeypatch.chdir(ROOT)
    planner = Planner(Catalog.load())
    for api, profile in [("fred", "market"), ("shodan", "security")]:
        assert api not in planner.plan(api, profile=profile).selected_apis
        assert api in planner.plan(api, profile=profile, require_no_auth=False).selected_apis
