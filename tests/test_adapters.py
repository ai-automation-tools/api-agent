"""Mocked-HTTP tests for the phase-1 adapters.

These cover record normalization, envelope shape, and outgoing request details
without touching the live APIs. Live behavior stays in
`scripts/smoke_test_adapters.py`.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import httpx
import pytest
from conftest import MockHTTP, load_fixture

from api_agent.adapters import ADAPTERS
from api_agent.adapters.base import MissingAPIKeyError
from api_agent.adapters.cisakev import CisaKevAdapter
from api_agent.adapters.epss import EpssAdapter
from api_agent.adapters.frankfurter import FrankfurterAdapter
from api_agent.adapters.nominatim import NominatimAdapter
from api_agent.adapters.nvd import NvdAdapter
from api_agent.adapters.openlibrary import OpenLibraryAdapter
from api_agent.adapters.openmeteo import OpenMeteoAdapter
from api_agent.adapters.openmeteogeo import OpenMeteoGeocodingAdapter
from api_agent.adapters.osv import OsvAdapter
from api_agent.adapters.restcountries import RestCountriesAdapter
from api_agent.adapters.secedgar import SecEdgarAdapter
from api_agent.adapters.usgs import UsgsEarthquakeAdapter
from api_agent.adapters.worldbank import WorldBankAdapter
from api_agent.adapters.zippopotam import ZippopotamAdapter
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

    with pytest.raises(MissingAPIKeyError, match="restcountries requires RESTCOUNTRIES_API_KEY"):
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


# --- NVD --------------------------------------------------------------------


def test_nvd_normalizes_a_cve_record(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    envelope = run_sync(NvdAdapter().run("search_cves", {"q": "xz", "limit": 2}))

    assert envelope.source_api == "nvd"
    assert envelope.query == {"q": "xz", "limit": 2}
    assert envelope.records[0] == {
        "cve_id": "CVE-2024-3094",
        "published": "2024-03-29T17:15:21.150",
        "last_modified": "2026-06-10T11:15:47.100",
        "status": "Modified",
        "description": "Malicious code was discovered in the upstream tarballs of xz.",
        "cvss_version": "3.1",
        "base_score": 10.0,
        "severity": "CRITICAL",
        "vector_string": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:C/C:H/I:H/A:H",
        "weaknesses": ["CWE-506"],
        "reference_urls": [
            "https://access.redhat.com/security/cve/CVE-2024-3094",
            "https://bugzilla.redhat.com/show_bug.cgi?id=2272210",
        ],
        "nvd_url": "https://nvd.nist.gov/vuln/detail/CVE-2024-3094",
    }
    assert envelope.raw_ref is not None


def test_nvd_reads_severity_from_a_cvss_v2_record(mock_http: MockHTTP) -> None:
    # v2 keeps severity beside cvssData, not inside it, so a naive read loses it.
    mock_http.serve(load_fixture("nvd_cves.json"))

    envelope = run_sync(NvdAdapter().run("search_cves", {"q": "openssl", "limit": 2}))

    assert envelope.records[1]["severity"] == "MEDIUM"
    assert envelope.records[1]["cvss_version"] == "2.0"
    assert envelope.records[1]["base_score"] == 5.0


def test_nvd_sends_a_cve_id_as_an_id_lookup_not_a_keyword(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    run_sync(NvdAdapter().run("search_cves", {"q": "cve-2024-3094"}))

    params = query_params(mock_http.request)
    assert params["cveId"] == ["CVE-2024-3094"]
    assert "keywordSearch" not in params


def test_nvd_sends_a_plain_query_as_a_keyword_search(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    run_sync(NvdAdapter().run("search_cves", {"q": "openssl", "limit": 5}))

    params = query_params(mock_http.request)
    assert params["keywordSearch"] == ["openssl"]
    assert params["resultsPerPage"] == ["5"]
    assert "pubStartDate" not in params


def test_nvd_sends_both_ends_of_a_published_window(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    today = datetime.now(UTC).date()
    envelope = run_sync(
        NvdAdapter().run(
            "search_cves", {"q": "openssl", "published_since": (today - timedelta(days=30)).isoformat()}
        )
    )

    params = query_params(mock_http.request)
    # NVD rejects a start date with no end date.
    assert params["pubStartDate"][0].startswith((today - timedelta(days=30)).isoformat())
    assert params["pubEndDate"][0].startswith(today.isoformat())
    assert envelope.query["published_since"] == (today - timedelta(days=30)).isoformat()


def test_nvd_clamps_a_window_wider_than_the_api_allows(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    envelope = run_sync(
        NvdAdapter().run("search_cves", {"q": "openssl", "published_since": "2020-01-01"})
    )

    start = query_params(mock_http.request)["pubStartDate"][0][:10]
    assert start == (datetime.now(UTC) - timedelta(days=120)).date().isoformat()
    assert any("caps a published-date window at 120 days" in warning for warning in envelope.warnings)


def test_nvd_warns_that_a_truncated_page_is_id_ordered(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))

    envelope = run_sync(NvdAdapter().run("search_cves", {"q": "openssl", "limit": 2}))

    assert envelope.warnings == [
        (
            "Showing 2 of 7 matches. NVD returns CVEs in ID order, not by date."
            " Narrow with published_since for recent disclosures."
        )
    ]


def test_nvd_does_not_suggest_a_window_the_caller_already_set(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("nvd_cves.json"))
    # Relative, so the window stays inside NVD's 120-day cap and no clamp warning joins the list.
    since = (datetime.now(UTC) - timedelta(days=30)).date().isoformat()

    envelope = run_sync(
        NvdAdapter().run("search_cves", {"q": "openssl", "limit": 2, "published_since": since})
    )

    assert envelope.warnings == ["Showing 2 of 7 matches. NVD returns CVEs in ID order, not by date."]


def test_nvd_warns_when_nothing_matches(mock_http: MockHTTP) -> None:
    mock_http.serve({"totalResults": 0, "vulnerabilities": []})

    envelope = run_sync(NvdAdapter().run("search_cves", {"q": "no-such-product"}))

    assert envelope.records == []
    assert envelope.warnings == ["No published CVE records matched 'no-such-product'."]


def test_nvd_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported NVD operation"):
        run_sync(NvdAdapter().run("scan_host", {"q": "example.com"}))


# --- CISA KEV ----------------------------------------------------------------


def test_cisakev_normalizes_a_matching_record(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("cisakev_catalog.json"))

    envelope = run_sync(CisaKevAdapter().run("search_known_exploited", {"q": "log4j"}))

    assert envelope.source_api == "cisakev"
    assert envelope.records == [
        {
            "cve_id": "CVE-2021-44228",
            "vendor_project": "Apache",
            "product": "Log4j2",
            "vulnerability_name": "Apache Log4j2 Remote Code Execution Vulnerability",
            "date_added": "2021-12-10",
            "due_date": "2021-12-24",
            "required_action": "Apply mitigations in accordance with vendor instructions.",
            "known_ransomware_campaign_use": "Known",
            "notes": "https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
            "nvd_url": "https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
        }
    ]
    assert envelope.warnings == []


def test_cisakev_matches_a_cve_id_case_insensitively(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("cisakev_catalog.json"))

    envelope = run_sync(CisaKevAdapter().run("search_known_exploited", {"q": "cve-2024-3094"}))

    assert [record["cve_id"] for record in envelope.records] == ["CVE-2024-3094"]


def test_cisakev_truncates_to_limit_and_warns(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("cisakev_catalog.json"))

    # Every fixture record's product or vendor contains "e", so this needle matches all three.
    envelope = run_sync(CisaKevAdapter().run("search_known_exploited", {"q": "e", "limit": 1}))

    assert len(envelope.records) == 1
    assert envelope.warnings == ["Showing 1 of 3 matches."]


def test_cisakev_warns_when_nothing_matches(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("cisakev_catalog.json"))

    envelope = run_sync(CisaKevAdapter().run("search_known_exploited", {"q": "no-such-product"}))

    assert envelope.records == []
    assert envelope.warnings == ["No known-exploited-vulnerability record matched 'no-such-product'."]


def test_cisakev_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported CISA KEV operation"):
        run_sync(CisaKevAdapter().run("scan_host", {"q": "example.com"}))


# --- OSV.dev ---------------------------------------------------------------------


def test_osv_normalizes_advisory(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("osv_vulnerability.json"))

    envelope = run_sync(OsvAdapter().run("get_vulnerability", {"q": " GHSA-q2x7-8rv6-6q7h "}))

    assert envelope.source_api == "osv"
    assert envelope.source_url == "https://api.osv.dev/v1/vulns/GHSA-q2x7-8rv6-6q7h"
    record = envelope.records[0]
    assert record["id"] == "GHSA-q2x7-8rv6-6q7h"
    assert "CVE-2024-56326" in record["aliases"]
    assert record["severity_label"] == "MODERATE"
    assert record["cvss"][0]["type"] == "CVSS_V3"
    assert record["affected"] == [
        {"ecosystem": "PyPI", "package": "jinja2", "fixed_versions": ["3.1.5"]}
    ]
    assert record["references"][0].startswith("https://")
    assert envelope.warnings == []


def test_osv_unknown_id_is_a_warning_not_an_error(mock_http: MockHTTP) -> None:
    mock_http.serve({"code": 5, "message": "Bug not found."}, status_code=404)

    envelope = run_sync(OsvAdapter().run("get_vulnerability", {"q": "GHSA-0000-0000-0000"}))

    assert envelope.records == []
    assert envelope.warnings == ["No OSV record for GHSA-0000-0000-0000."]


def test_osv_server_error_still_raises(mock_http: MockHTTP) -> None:
    mock_http.serve({}, status_code=500)

    with pytest.raises(httpx.HTTPStatusError):
        run_sync(OsvAdapter().run("get_vulnerability", {"q": "GHSA-q2x7-8rv6-6q7h"}))


@pytest.mark.parametrize("q", ["", "jinja2", "../etc/passwd", "GHSA-1/../x"])
def test_osv_rejects_input_that_is_not_an_advisory_id(q: str) -> None:
    with pytest.raises(ValueError, match="advisory ID"):
        run_sync(OsvAdapter().run("get_vulnerability", {"q": q}))


def test_osv_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported OSV operation"):
        run_sync(OsvAdapter().run("query_package", {"q": "GHSA-q2x7-8rv6-6q7h"}))


# --- EPSS ------------------------------------------------------------------------


def test_epss_normalizes_scores_to_numbers(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("epss_scores.json"))

    envelope = run_sync(EpssAdapter().run("get_epss_scores", {"q": "cve-2024-3094, CVE-2021-44228"}))

    assert envelope.source_api == "epss"
    assert envelope.records[0] == {
        "cve_id": "CVE-2024-3094",
        "epss": 0.909,
        "percentile": 0.9981,
        "score_date": "2026-11-16",
    }
    assert envelope.warnings == []
    assert query_params(mock_http.request) == {"cve": ["CVE-2024-3094,CVE-2021-44228"]}


def test_epss_warns_for_a_cve_without_a_score(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("epss_scores.json"))

    envelope = run_sync(
        EpssAdapter().run("get_epss_scores", {"q": "CVE-2024-3094,CVE-2021-44228,CVE-2099-0001"})
    )

    assert len(envelope.records) == 2
    assert envelope.warnings == ["No EPSS score published for CVE-2099-0001."]


@pytest.mark.parametrize("q", ["log4j", "", "CVE-2024-3094,nonsense"])
def test_epss_rejects_input_that_is_not_a_cve_id(q: str) -> None:
    with pytest.raises(ValueError, match="CVE IDs"):
        run_sync(EpssAdapter().run("get_epss_scores", {"q": q}))


def test_epss_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported EPSS operation"):
        run_sync(EpssAdapter().run("scan_host", {"q": "CVE-2024-3094"}))


# --- USGS earthquakes ----------------------------------------------------------


def test_usgs_normalizes_events_and_sends_filters(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("usgs_earthquakes.json"))

    envelope = run_sync(
        UsgsEarthquakeAdapter().run(
            "search_earthquakes", {"min_magnitude": 6, "days": 30, "limit": 2}
        )
    )

    assert envelope.source_api == "usgs_earthquakes"
    assert envelope.records[0] == {
        "event_id": "us6000uei4",
        "magnitude": 6.8,
        "place": "4 km ESE of Nueva Palestina, Mexico",
        "time": "2026-11-30T13:36:01+00:00",
        "latitude": 16.475,
        "longitude": -93.598,
        "depth_km": 138.61,
        "tsunami_flag": True,
        "alert": "green",
        "url": "https://earthquake.usgs.gov/earthquakes/eventpage/us6000uei4",
    }
    assert envelope.records[1]["tsunami_flag"] is False
    assert envelope.warnings == []
    sent = query_params(mock_http.request)
    assert sent["minmagnitude"] == ["6.0"]
    assert sent["limit"] == ["2"]
    assert sent["orderby"] == ["magnitude"]


def test_usgs_defaults_and_limit_cap(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("usgs_earthquakes.json"))

    envelope = run_sync(UsgsEarthquakeAdapter().run("search_earthquakes", {"limit": 5000}))

    assert envelope.query == {"min_magnitude": 4.5, "days": 7, "limit": 100}
    assert query_params(mock_http.request)["limit"] == ["100"]


def test_usgs_warns_when_no_events(mock_http: MockHTTP) -> None:
    mock_http.serve({"type": "FeatureCollection", "features": []})

    envelope = run_sync(UsgsEarthquakeAdapter().run("search_earthquakes", {"min_magnitude": 9}))

    assert envelope.records == []
    assert envelope.warnings == ["No earthquakes at M9 or above in the last 7 days."]


@pytest.mark.parametrize(
    "params", [{"days": "abc"}, {"limit": None}, {"min_magnitude": "nan"}, {"min_magnitude": "x"}]
)
def test_usgs_rejects_non_numeric_input(params: dict) -> None:
    with pytest.raises(ValueError, match="USGS"):
        run_sync(UsgsEarthquakeAdapter().run("search_earthquakes", params))


@pytest.mark.parametrize("days", [0, 366])
def test_usgs_rejects_days_out_of_range(days: int) -> None:
    with pytest.raises(ValueError, match="days"):
        run_sync(UsgsEarthquakeAdapter().run("search_earthquakes", {"days": days}))


def test_usgs_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported USGS operation"):
        run_sync(UsgsEarthquakeAdapter().run("scan_host", {}))


# --- Zippopotam ----------------------------------------------------------------


def test_zippopotam_normalizes_a_postal_code_record(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("zippopotam_postal_code.json"))

    envelope = run_sync(
        ZippopotamAdapter().run("lookup_postal_code", {"country": "us", "postal_code": "90210"})
    )

    assert envelope.source_api == "zippopotam"
    assert envelope.records == [
        {
            "place_name": "Beverly Hills",
            "state": "California",
            "state_abbreviation": "CA",
            "latitude": "34.0901",
            "longitude": "-118.4065",
            "country": "United States",
            "country_abbreviation": "US",
            "post_code": "90210",
        }
    ]
    assert envelope.warnings == []


def test_zippopotam_sends_country_and_postal_code_as_path_segments(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("zippopotam_postal_code.json"))

    run_sync(ZippopotamAdapter().run("lookup_postal_code", {"country": "US", "postal_code": "90210"}))

    assert mock_http.request.url.path == "/US/90210"


def test_zippopotam_treats_a_404_as_no_match(mock_http: MockHTTP) -> None:
    mock_http.serve({}, status_code=404)

    envelope = run_sync(
        ZippopotamAdapter().run("lookup_postal_code", {"country": "us", "postal_code": "00000"})
    )

    assert envelope.records == []
    assert envelope.warnings == ["No place found for 'us' postal code '00000'."]


def test_zippopotam_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Zippopotam operation"):
        run_sync(ZippopotamAdapter().run("reverse_geocode", {"country": "us", "postal_code": "90210"}))


# --- Open-Meteo Geocoding -------------------------------------------------------


def test_openmeteogeo_normalizes_a_place_record(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openmeteogeo_search_places.json"))

    envelope = run_sync(OpenMeteoGeocodingAdapter().run("search_places", {"q": "Seattle", "limit": 2}))

    assert envelope.source_api == "openmeteogeo"
    assert envelope.warnings == []
    assert envelope.records[0] == {
        "name": "Seattle",
        "latitude": 47.60621,
        "longitude": -122.33207,
        "country": "United States",
        "country_code": "US",
        "admin1": "Washington",
        "admin2": "King",
        "timezone": "America/Los_Angeles",
        "population": 780995,
        "elevation": 56.0,
        "feature_code": "PPLA2",
    }


def test_openmeteogeo_drops_the_postcodes_list_from_records(mock_http: MockHTTP) -> None:
    # One city can carry 50+ postcodes; they belong in the raw payload, not the summary.
    mock_http.serve(load_fixture("openmeteogeo_search_places.json"))

    envelope = run_sync(OpenMeteoGeocodingAdapter().run("search_places", {"q": "Seattle"}))

    assert all("postcodes" not in record for record in envelope.records)


def test_openmeteogeo_sends_name_count_and_language(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openmeteogeo_search_places.json"))

    run_sync(OpenMeteoGeocodingAdapter().run("search_places", {"q": "Seattle", "limit": 2}))

    query = parse_qs(urlparse(str(mock_http.request.url)).query)
    assert query["name"] == ["Seattle"]
    assert query["count"] == ["2"]
    assert query["language"] == ["en"]
    assert "countryCode" not in query


def test_openmeteogeo_sends_an_uppercase_country_code_when_given(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openmeteogeo_search_places.json"))

    run_sync(
        OpenMeteoGeocodingAdapter().run("search_places", {"q": "Seattle", "country_code": "mx"})
    )

    query = parse_qs(urlparse(str(mock_http.request.url)).query)
    assert query["countryCode"] == ["MX"]


def test_openmeteogeo_honors_the_limit(mock_http: MockHTTP) -> None:
    mock_http.serve(load_fixture("openmeteogeo_search_places.json"))

    envelope = run_sync(OpenMeteoGeocodingAdapter().run("search_places", {"q": "Seattle", "limit": 1}))

    assert len(envelope.records) == 1


def test_openmeteogeo_treats_a_missing_results_key_as_no_match(mock_http: MockHTTP) -> None:
    # A name with no match is a 200 with "results" absent entirely, not an error.
    mock_http.serve({"generationtime_ms": 0.55})

    envelope = run_sync(OpenMeteoGeocodingAdapter().run("search_places", {"q": "zzzzqqqnotaplace"}))

    assert envelope.records == []
    assert envelope.warnings == ["No place found for 'zzzzqqqnotaplace'."]


def test_openmeteogeo_rejects_unknown_operation() -> None:
    with pytest.raises(ValueError, match="Unsupported Open-Meteo geocoding operation"):
        run_sync(OpenMeteoGeocodingAdapter().run("reverse_geocode", {"q": "Seattle"}))


# --- Shared missing-key handling (base.require_env) -------------------------


def test_require_env_returns_the_value_when_set(monkeypatch) -> None:
    monkeypatch.setenv("RESTCOUNTRIES_API_KEY", "test-key")

    value = RestCountriesAdapter().require_env("RESTCOUNTRIES_API_KEY", setup_hint="Get one at example.com.")

    assert value == "test-key"


def test_require_env_names_the_adapter_variable_and_hint(monkeypatch) -> None:
    monkeypatch.delenv("SOME_OTHER_KEY", raising=False)

    with pytest.raises(MissingAPIKeyError) as exc_info:
        RestCountriesAdapter().require_env("SOME_OTHER_KEY", setup_hint="Get one at example.com.")

    message = str(exc_info.value)
    assert "restcountries requires SOME_OTHER_KEY" in message
    assert "Get one at example.com." in message
    assert ".env.example" in message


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
