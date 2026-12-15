from __future__ import annotations

import argparse
import json
import os

from api_agent.executor import Executor, run_sync

SMOKE_CASES = [
    ("fred", "search_series", {"q": "federal funds rate", "limit": 1}, "FRED_API_KEY"),
    ("shodan", "lookup_host", {"ip": "8.8.8.8"}, "SHODAN_API_KEY"),
    ("frankfurter", "get_rates", {"base": "USD", "symbols": "EUR,GBP"}),
    ("openlibrary", "search_books", {"q": "foundation isaac asimov", "limit": 1}),
    ("restcountries", "search_country", {"name": "Canada"}, "RESTCOUNTRIES_API_KEY"),
    ("openmeteo", "forecast", {"latitude": 47.6062, "longitude": -122.3321, "days": 1}),
    ("worldbank", "search_indicators", {"q": "population", "limit": 1}),
    (
        "worldbank",
        "get_indicator_values",
        {"country": "usa", "indicator": "SP.POP.TOTL", "mrv": 1, "limit": 1},
    ),
    ("nominatim", "search_places", {"q": "Seattle, Washington", "limit": 1}),
    ("openmeteogeo", "search_places", {"q": "Seattle", "limit": 1}),
    ("secedgar", "search_companies", {"q": "Apple", "limit": 1}),
    ("nvd", "search_cves", {"q": "CVE-2024-3094"}),
    ("cisakev", "search_known_exploited", {"q": "CVE-2021-44228"}),
    ("epss", "get_epss_scores", {"q": "CVE-2024-3094"}),
    ("osv", "get_vulnerability", {"q": "GHSA-q2x7-8rv6-6q7h"}),
    ("usgs_earthquakes", "search_earthquakes", {"min_magnitude": 6, "days": 30, "limit": 3}),
    ("zippopotam", "lookup_postal_code", {"country": "us", "postal_code": "90210"}),
]


def main() -> None:
    parser = argparse.ArgumentParser(description="Smoke test phase-1 adapters.")
    parser.add_argument("--dry-run", action="store_true", help="List smoke cases without network calls.")
    args = parser.parse_args()

    if args.dry_run:
        print(
            json.dumps(
                [
                    {"api_id": case[0], "operation": case[1], "params": case[2]}
                    for case in SMOKE_CASES
                ],
                indent=2,
            )
        )
        return

    executor = Executor()
    summaries = []
    for case in SMOKE_CASES:
        api_id, operation, params = case[:3]
        required_env = case[3] if len(case) > 3 else None
        if required_env and not os.getenv(required_env):
            summaries.append(
                {
                    "source_api": api_id,
                    "record_count": 0,
                    "source_url": None,
                    "warnings": [f"Skipped because {required_env} is not set."],
                }
            )
            continue
        envelope = run_sync(executor.run_api_operation(api_id, operation, params))
        summaries.append(
            {
                "source_api": envelope.source_api,
                "record_count": len(envelope.records),
                "source_url": envelope.source_url,
                "warnings": envelope.warnings,
            }
        )
    print(json.dumps(summaries, indent=2))


if __name__ == "__main__":
    main()
