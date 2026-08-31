"""Mocked-HTTP tests for the phase-1 adapters.

These cover record normalization, envelope shape, and outgoing request details
without touching the live APIs. Live behavior stays in
`scripts/smoke_test_adapters.py`.
"""

from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from conftest import MockHTTP, load_fixture

from api_agent.adapters import ADAPTERS
from api_agent.adapters.frankfurter import FrankfurterAdapter
from api_agent.adapters.nominatim import NominatimAdapter
from api_agent.adapters.openlibrary import OpenLibraryAdapter
from api_agent.adapters.openmeteo import OpenMeteoAdapter
from api_agent.adapters.restcountries import RestCountriesAdapter
from api_agent.adapters.secedgar import SecEdgarAdapter
from api_agent.adapters.worldbank import WorldBankAdapter
from api_agent.catalog import Catalog
from api_agent.executor import run_sync

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(autouse=True)
def isolate_raw_cache(tmp_path, monkeypatch) -> None:
    """Keep make_envelope raw-payload writes inside the test's tmp directory."""
    monkeypatch.chdir(tmp_path)


def query_params(request: httpx.Request) -> dict[str, list[str]]:
    return parse_qs(urlparse(str(request.url)).query)


# --- Open Library ----------------------------------------------------------


def test_openlibrary_normalizes_docs(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openlibrary_search.json"))

    envelope = run_sync(
        OpenLibraryAdapter().run("search_books", {"q": "foundation isaac asimov", "limit": 5})
    )

    assert envelope.source_api == "openlibrary"
    assert envelope.source_url.startswith("https://openlibrary.org/search.json?")
    assert envelope.query == {"q": "foundation isaac asimov", "limit": 5}
    assert envelope.warnings == []
    assert envelope.records[0] == {
        "title": "Foundation",
        "author_name": ["Isaac Asimov"],
        "first_publish_year": 1951,
        "edition_count": 120,
        "key": "/works/OL46125W",
    }
    # Missing fields fall back to empty defaults instead of raising.
    assert envelope.records[2] == {
        "title": "Second Foundation",
        "author_name": [],
        "first_publish_year": None,
        "edition_count": None,
        "key": "/works/OL46211W",
    }
    assert query_params(mock_http.request) == {"q": ["foundation isaac asimov"], "limit": ["5"]}


def test_openlibrary_truncates_to_limit(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openlibrary_search.json"))

    envelope = run_sync(OpenLibraryAdapter().run("search_books", {"q": "foundation", "limit": 2}))

    assert len(envelope.records) == 2


def test_openlibrary_caches_raw_payload(mock_http: MockHTTP) -> None:
    payload = load_fixture("openlibrary_search.json")
    mock_http.serve(payload)

    envelope = run_sync(OpenLibraryAdapter().run("search_books", {"q": "foundation"}))

    assert envelope.raw_ref is not None
    cached = Path(envelope.raw_ref)
    assert cached.is_file()
    assert json.loads(cached.read_text(encoding="utf-8")) == payload


def test_openlibrary_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Open Library operation"):
        run_sync(OpenLibraryAdapter().run("list_books", {"q": "foundation"}))


# --- Nominatim -------------------------------------------------------------


def test_nominatim_normalizes_places(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nominatim_search.json"))

    envelope = run_sync(
        NominatimAdapter().run("search_places", {"q": "Seattle, Washington", "limit": 5})
    )

    assert envelope.source_api == "nominatim"
    assert envelope.query == {"q": "Seattle, Washington", "limit": 5}
    assert envelope.records[0] == {
        "display_name": "Seattle, King County, Washington, United States",
        "lat": "47.6038321",
        "lon": "-122.3300624",
        "category": "place",
        "type": "city",
        "importance": 0.7362,
    }
    assert envelope.records[2]["category"] is None
    assert envelope.records[2]["importance"] is None
    assert query_params(mock_http.request) == {
        "q": ["Seattle, Washington"],
        "format": ["jsonv2"],
        "limit": ["5"],
    }


def test_nominatim_sends_descriptive_user_agent(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nominatim_search.json"))

    run_sync(NominatimAdapter().run("search_places", {"q": "Seattle"}))

    assert mock_http.request.headers["user-agent"].startswith("api-agent/")


def test_nominatim_truncates_to_limit(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nominatim_search.json"))

    envelope = run_sync(NominatimAdapter().run("search_places", {"q": "Seattle", "limit": 1}))

    assert len(envelope.records) == 1


def test_nominatim_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Nominatim operation"):
        run_sync(NominatimAdapter().run("reverse_geocode", {"q": "Seattle"}))


# --- Open-Meteo ------------------------------------------------------------


def test_openmeteo_normalizes_forecast(mock_http: MockHTTP) -> None:
    payload = load_fixture("openmeteo_forecast.json")
    mock_http.serve(payload)

    envelope = run_sync(
        OpenMeteoAdapter().run(
            "forecast", {"latitude": "47.6062", "longitude": "-122.3321", "days": 2}
        )
    )

    assert envelope.source_api == "openmeteo"
    assert len(envelope.records) == 1
    record = envelope.records[0]
    assert record["current"] == payload["current"]
    assert record["current_units"] == payload["current_units"]
    assert record["daily"] == payload["daily"]
    assert record["daily_units"] == payload["daily_units"]
    # String coordinates are coerced to floats before the request goes out.
    assert envelope.query["latitude"] == 47.6062
    assert envelope.query["longitude"] == -122.3321
    assert envelope.query["forecast_days"] == 2
    assert envelope.query["timezone"] == "UTC"


def test_openmeteo_requests_expected_series(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openmeteo_forecast.json"))

    run_sync(OpenMeteoAdapter().run("forecast", {"latitude": 47.6, "longitude": -122.3}))

    params = query_params(mock_http.request)
    assert params["current"] == ["temperature_2m,wind_speed_10m"]
    assert params["daily"] == ["temperature_2m_max,temperature_2m_min,precipitation_sum"]
    assert params["forecast_days"] == ["3"]


def test_openmeteo_handles_missing_sections(mock_http: MockHTTP) -> None:
    mock_http.serve({"latitude": 47.6, "longitude": -122.3})

    envelope = run_sync(OpenMeteoAdapter().run("forecast", {"latitude": 47.6, "longitude": -122.3}))

    assert envelope.records == [
        {"current": {}, "current_units": {}, "daily": {}, "daily_units": {}}
    ]


def test_openmeteo_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Open-Meteo operation"):
        run_sync(OpenMeteoAdapter().run("historical", {"latitude": 47.6, "longitude": -122.3}))


# --- World Bank ------------------------------------------------------------


def test_worldbank_filters_indicators_by_query(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("worldbank_indicators.json"))

    envelope = run_sync(WorldBankAdapter().run("search_indicators", {"q": "Population", "limit": 5}))

    assert envelope.source_api == "worldbank"
    assert [record["id"] for record in envelope.records] == ["SP.POP.TOTL", "SP.POP.GROW"]
    assert envelope.records[0] == {
        "id": "SP.POP.TOTL",
        "name": "Population, total",
        "source": "World Development Indicators",
        "source_note": "Total population is based on the de facto definition of population.",
        "topics": [{"id": "8", "value": "Health"}],
    }
    assert envelope.warnings == []
    # The query is lowercased before matching, and that is what the envelope records.
    assert envelope.query == {"q": "population", "limit": 5}


def test_worldbank_respects_limit(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("worldbank_indicators.json"))

    envelope = run_sync(WorldBankAdapter().run("search_indicators", {"q": "population", "limit": 1}))

    assert [record["id"] for record in envelope.records] == ["SP.POP.TOTL"]


def test_worldbank_warns_when_nothing_matches(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("worldbank_indicators.json"))

    envelope = run_sync(WorldBankAdapter().run("search_indicators", {"q": "quantum"}))

    assert envelope.records == []
    assert envelope.warnings == ["No matching indicators found on the first result page."]


def test_worldbank_fetches_indicator_values(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("worldbank_indicator_values.json"))

    envelope = run_sync(
        WorldBankAdapter().run(
            "get_indicator_values",
            {"country": "USA", "indicator": "sp.pop.totl", "date": "2022:2023", "limit": 2},
        )
    )

    assert envelope.source_api == "worldbank"
    assert envelope.query == {
        "country": "usa",
        "indicator": "SP.POP.TOTL",
        "limit": 2,
        "date": "2022:2023",
    }
    assert envelope.records == [
        {
            "country": "United States",
            "country_id": "US",
            "countryiso3code": "USA",
            "indicator_id": "SP.POP.TOTL",
            "indicator_name": "Population, total",
            "date": "2023",
            "value": 334914895,
            "unit": "",
            "obs_status": "",
            "decimal": 0,
        },
        {
            "country": "United States",
            "country_id": "US",
            "countryiso3code": "USA",
            "indicator_id": "SP.POP.TOTL",
            "indicator_name": "Population, total",
            "date": "2022",
            "value": 333287557,
            "unit": "",
            "obs_status": "",
            "decimal": 0,
        },
    ]
    assert envelope.warnings == []
    assert "/v2/country/usa/indicator/SP.POP.TOTL" in str(mock_http.request.url)
    assert query_params(mock_http.request) == {
        "format": ["json"],
        "per_page": ["2"],
        "date": ["2022:2023"],
    }


def test_worldbank_fetches_most_recent_values(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("worldbank_indicator_values.json"))

    envelope = run_sync(
        WorldBankAdapter().run(
            "get_indicator_values", {"country": "all", "indicator": "SP.POP.TOTL", "mrv": 1}
        )
    )

    assert envelope.query == {
        "country": "all",
        "indicator": "SP.POP.TOTL",
        "limit": 10,
        "mrv": 1,
    }
    assert query_params(mock_http.request) == {
        "format": ["json"],
        "mrv": ["1"],
    }


def test_worldbank_warns_when_indicator_values_are_empty(mock_http: MockHTTP) -> None:
    mock_http.serve([{"page": 1, "pages": 0, "per_page": 10, "total": 0}, []])

    envelope = run_sync(
        WorldBankAdapter().run(
            "get_indicator_values", {"country": "usa", "indicator": "SP.POP.TOTL"}
        )
    )

    assert envelope.records == []
    assert envelope.warnings == ["No indicator values found for the requested country."]


def test_worldbank_keeps_indicator_search_as_default_operation() -> None:
    assert WorldBankAdapter().default_operation() == "search_indicators"

def test_worldbank_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported World Bank operation"):
        run_sync(WorldBankAdapter().run("list_sources", {"q": "population"}))


# --- REST Countries --------------------------------------------------------


def test_restcountries_normalizes_country(mock_http: MockHTTP, monkeypatch) -> None:
    monkeypatch.setenv("RESTCOUNTRIES_API_KEY", "test-key")
    mock_http.serve(load_fixture("restcountries_country.json"))

    envelope = run_sync(RestCountriesAdapter().run("search_country", {"name": "Canada"}))

    assert envelope.source_api == "restcountries"
    assert envelope.records == [
        {
            "common_name": "Canada",
            "official_name": "Canada",
            "cca2": "CA",
            "cca3": "CAN",
            "capital": ["Ottawa"],
            "region": "Americas",
            "subregion": "North America",
            "population": 38005238,
            "area": 9984670.0,
            "languages": {"eng": "English", "fra": "French"},
            "currencies": {"CAD": {"name": "Canadian dollar", "symbol": "$"}},
        }
    ]
    assert envelope.query["name"] == "Canada"
    assert mock_http.request.headers["authorization"] == "Bearer test-key"
    assert "/countries/v5/names.common/Canada" in str(mock_http.request.url)


def test_restcountries_requires_api_key(monkeypatch) -> None:
    monkeypatch.delenv("RESTCOUNTRIES_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="RESTCOUNTRIES_API_KEY"):
        run_sync(RestCountriesAdapter().run("search_country", {"name": "Canada"}))


def test_restcountries_handles_empty_response(mock_http: MockHTTP, monkeypatch) -> None:
    monkeypatch.setenv("RESTCOUNTRIES_API_KEY", "test-key")
    mock_http.serve({"data": {"objects": []}})

    envelope = run_sync(RestCountriesAdapter().run("search_country", {"name": "Atlantis"}))

    assert envelope.records == []


def test_restcountries_rejects_unknown_operation(monkeypatch) -> None:
    monkeypatch.setenv("RESTCOUNTRIES_API_KEY", "test-key")
    with pytest.raises(ValueError, match="Unsupported REST Countries operation"):
        run_sync(RestCountriesAdapter().run("list_regions", {"name": "Canada"}))


# --- Frankfurter -----------------------------------------------------------


def test_frankfurter_normalizes_one_record_per_quote_currency(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("frankfurter_latest.json"))

    envelope = run_sync(
        FrankfurterAdapter().run("get_rates", {"base": "usd", "symbols": "eur,gbp,jpy"})
    )

    assert envelope.source_api == "frankfurter"
    assert envelope.source_url.startswith("https://api.frankfurter.dev/v1/latest?")
    assert envelope.query == {"base": "USD", "date": "latest", "symbols": ["EUR", "GBP", "JPY"]}
    assert envelope.warnings == []
    assert envelope.records == [
        {"base": "USD", "quote": "EUR", "rate": 0.85697, "date": "2026-08-26", "amount": 1.0},
        {"base": "USD", "quote": "GBP", "rate": 0.73368, "date": "2026-08-26", "amount": 1.0},
        {"base": "USD", "quote": "JPY", "rate": 159.07, "date": "2026-08-26", "amount": 1.0},
    ]
    assert envelope.raw_ref is not None


def test_frankfurter_sends_uppercased_base_and_joined_symbols(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("frankfurter_latest.json"))

    run_sync(FrankfurterAdapter().run("get_rates", {"base": "usd", "symbols": [" eur ", "gbp"]}))

    assert query_params(mock_http.request) == {"base": ["USD"], "symbols": ["EUR,GBP"]}


def test_frankfurter_puts_a_date_in_the_path_not_the_query(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("frankfurter_latest.json"))

    envelope = run_sync(FrankfurterAdapter().run("get_rates", {"base": "EUR", "date": "2026-08-20"}))

    assert urlparse(mock_http.request.url.__str__()).path == "/v1/2026-08-20"
    assert "date" not in query_params(mock_http.request)
    assert envelope.query["date"] == "2026-08-20"


def test_frankfurter_omits_symbols_when_none_requested(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("frankfurter_latest.json"))

    envelope = run_sync(FrankfurterAdapter().run("get_rates", {"base": "USD"}))

    assert query_params(mock_http.request) == {"base": ["USD"]}
    assert "symbols" not in envelope.query


def test_frankfurter_warns_about_symbols_the_api_did_not_return(mock_http: MockHTTP) -> None:
    mock_http.serve({"amount": 1.0, "base": "USD", "date": "2026-08-26", "rates": {"EUR": 0.857}})

    envelope = run_sync(FrankfurterAdapter().run("get_rates", {"base": "USD", "symbols": "EUR,XYZ"}))

    assert [record["quote"] for record in envelope.records] == ["EUR"]
    assert envelope.warnings == ["No rate returned for requested symbols: XYZ"]


def test_frankfurter_warns_on_an_empty_rate_set(mock_http: MockHTTP) -> None:
    mock_http.serve({"amount": 1.0, "base": "USD", "date": "2026-08-26", "rates": {}})

    envelope = run_sync(FrankfurterAdapter().run("get_rates", {"base": "USD"}))

    assert envelope.records == []
    assert envelope.warnings == ["No exchange rates returned for the requested base currency."]


def test_frankfurter_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Frankfurter operation"):
        run_sync(FrankfurterAdapter().run("convert", {"base": "USD"}))


# --- SEC EDGAR --------------------------------------------------------------


def test_secedgar_ranks_an_exact_ticker_above_a_title_match(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("secedgar_company_tickers.json"))

    envelope = run_sync(SecEdgarAdapter().run("search_companies", {"q": "aapl"}))

    assert envelope.source_api == "secedgar"
    assert envelope.source_url == "https://www.sec.gov/files/company_tickers.json"
    assert envelope.query == {"q": "aapl", "limit": 10}
    assert envelope.warnings == []
    assert envelope.records == [
        {
            "cik": 320193,
            "cik_padded": "0000320193",
            "ticker": "AAPL",
            "title": "Apple Inc.",
            "submissions_url": "https://data.sec.gov/submissions/CIK0000320193.json",
        }
    ]
    assert envelope.raw_ref is not None


def test_secedgar_prefers_a_title_prefix_over_a_substring(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("secedgar_company_tickers.json"))

    envelope = run_sync(SecEdgarAdapter().run("search_companies", {"q": "Apple"}))

    # Both start with "Apple", so the tie breaks on title; "Alphabet" never matches.
    assert [record["title"] for record in envelope.records] == [
        "Apple Hospitality REIT, Inc.",
        "Apple Inc.",
    ]


def test_secedgar_sends_the_contact_user_agent_sec_requires(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("secedgar_company_tickers.json"))

    run_sync(SecEdgarAdapter().run("search_companies", {"q": "NVDA"}))

    assert "contact" in mock_http.request.headers["user-agent"]


def test_secedgar_honors_the_limit(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("secedgar_company_tickers.json"))

    envelope = run_sync(SecEdgarAdapter().run("search_companies", {"q": "in", "limit": 2}))

    assert len(envelope.records) == 2
    assert envelope.query["limit"] == 2


def test_secedgar_warns_when_nothing_matches(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("secedgar_company_tickers.json"))

    envelope = run_sync(SecEdgarAdapter().run("search_companies", {"q": "no-such-issuer"}))

    assert envelope.records == []
    assert envelope.warnings == ["No SEC-registered company matched 'no-such-issuer'."]


def test_secedgar_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported SEC EDGAR operation"):
        run_sync(SecEdgarAdapter().run("get_filings", {"cik": "0000320193"}))


# --- Registry and adapter agreement ----------------------------------------


def test_adapter_operations_match_catalog_entries() -> None:
    # Catalog.load() resolves its paths against the working directory, which the
    # autouse fixture moves to tmp_path, so point it at the repository config.
    catalog = Catalog.load(
        REPO_ROOT / "config/api_registry.seed.json",
        REPO_ROOT / "config/api_registry.local.json",
    )
    for api_id, adapter_cls in ADAPTERS.items():
        entry = catalog.get(api_id)
        assert sorted(entry.supported_operations) == adapter_cls().operation_names(), api_id


def test_http_errors_surface_to_the_caller(mock_http: MockHTTP) -> None:
    mock_http.serve({"error": "rate limited"}, status_code=429)

    with pytest.raises(httpx.HTTPStatusError):
        run_sync(OpenLibraryAdapter().run("search_books", {"q": "foundation"}))
