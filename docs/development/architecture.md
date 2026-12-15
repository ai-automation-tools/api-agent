# API Agent Architecture Note

Date: 2026-08-17

Recorded when the project was scoped, from a survey of the public-API index
repositories ([public-apis](https://github.com/public-apis/public-apis) and
[public-api-lists](https://github.com/public-api-lists/public-api-lists)). The decision
below is the one the codebase still follows.

## Summary

The API agent is feasible, but it should not be built as an agent with 50+ unrelated raw API tools loaded directly into the model context.

The better design is a registry-driven research agent:

1. Keep a local catalog of available APIs with category, auth type, endpoint docs, rate-limit notes, reliability status, and example queries.
2. Let the agent search that catalog first.
3. Let the agent choose a small number of candidate APIs for the user's research question.
4. Execute calls through a controlled HTTP layer with allowlisted request templates.
5. Normalize results into citations, source links, timestamps, and structured records.

This keeps the agent useful without overwhelming it with a huge tool surface.

## Source Catalogs

The current resource file points to:

- `https://github.com/public-apis/public-apis`
- `https://github.com/public-api-lists/public-api-lists`

As of 2026-08-17, `public-api-lists/public-api-lists` is the stronger bootstrap source because it exposes a structured JSON feed:

```text
https://public-api-lists.github.io/public-api-lists/api/all.json
```

That feed advertises hundreds of APIs across dozens of categories and includes fields like:

- `name`
- `url`
- `description`
- `auth`
- `https`
- `cors`
- `category`

Use `public-apis/public-apis` as a supplemental source, especially for APIs missing from the JSON feed or for cross-checking entries.

## Recommended Shape

```text
API_Agent/
├── AGENTS.md
├── README.md
├── .env.example
├── pyproject.toml
├── config/
│   ├── api_registry.seed.json
│   ├── api_registry.local.json
│   ├── api_categories.json
│   └── research_profiles.json
├── data/
│   ├── catalog_cache/
│   ├── query_log/
│   └── result_cache/
├── src/
│   └── api_agent/
│       ├── __init__.py
│       ├── catalog.py
│       ├── planner.py
│       ├── executor.py
│       ├── normalizer.py
│       ├── citations.py
│       ├── server.py
│       └── adapters/
│           ├── base.py
│           ├── openlibrary.py
│           ├── nasa.py
│           ├── worldbank.py
│           └── ...
├── scripts/
│   ├── refresh_catalog.py
│   ├── validate_apis.py
│   └── smoke_test_adapters.py
├── tests/
│   ├── conftest.py
│   ├── fixtures/
│   └── test_adapters.py
└── artifacts/
```

## Core Components

### Catalog

The catalog is the heart of the system. It should be a local JSON file derived from the public API lists, then curated by hand.

Minimum fields:

```json
{
  "id": "openlibrary",
  "name": "Open Library",
  "category": "books-media",
  "description": "Books, covers, authors, works, subjects, and editions.",
  "docs_url": "https://openlibrary.org/developers/api",
  "auth": "none",
  "base_url": "https://openlibrary.org",
  "status": "candidate",
  "tags": [],
  "research_use_cases": ["book metadata", "author research", "publication history"],
  "supported_operations": ["search_books", "get_work", "get_author"],
  "risk_notes": ["Community data quality varies by record."],
  "attribution": "Data from Open Library (Internet Archive).",
  "rate_limit_notes": ["No documented hard limit; keep request volume modest and cache results."],
  "freshness": "Continuously edited by contributors.",
  "commercial_use": "allowed",
  "example_params": {"search_books": {"q": "foundation isaac asimov", "limit": 3}}
}
```

The last five fields are the catalog quality block. They are optional on the model so an
entry can land before its terms are read, but `scripts/validate_apis.py` reports every gap
under `missing_quality_fields` so the debt is visible instead of silent:

- `attribution`: the credit line the API's terms require on published results.
- `rate_limit_notes`: documented or observed request limits.
- `freshness`: how often the upstream data actually changes.
- `commercial_use`: `allowed`, `restricted`, or `unknown`. Anything a report might be sold
  against needs this answered, not assumed.
- `example_params`: one runnable parameter set per operation. `APIEntry` rejects an example
  naming an operation the entry does not allowlist, so the examples cannot drift away from
  `supported_operations`.

`category` is not free text. It must be the `id` of an entry in
[`config/api_categories.json`](../../config/api_categories.json), which carries the display
name, description, `query_hints`, and `scope_notes` for each research domain.

`tags` carries the same slugs for the cross-cutting case: an entry belongs to exactly one
primary `category`, but may list the other domains it can answer questions in. Frankfurter is
`finance-markets` tagged `economics-development`; REST Countries is `economics-development`
tagged `geo-places`. Tags are a filter dimension only. They are searchable and they narrow
`catalog.search`, the CLI, and the MCP tool, but they deliberately do not feed planner
category scoring: scoring a tag's `query_hints` pulled Frankfurter into "population by
country", because `country` is an `economics-development` hint.

Two rules keep the taxonomy honest:

- `scripts/validate_apis.py` fails if any catalog entry names a category the taxonomy does not
  define, and now also fails on a `tags` entry no slug backs. A misspelled category used to
  cost an entry its planner boost silently.
- `query_hints` must be single lowercase tokens. Planner scoring tests each hint against the
  query's word tokens, so a hint like `"exchange rate"` could never match. `CategoryEntry`
  rejects those at load time rather than letting them sit in the file looking useful.

Status values should be explicit:

- `candidate`: discovered but not tested
- `validated`: smoke-tested and usable
- `limited`: usable with known constraints
- `requires_key`: needs a configured API key
- `disabled`: broken, deprecated, or blocked

### Planner

The planner maps a research question to APIs. Example:

```text
User asks: "Find data on electric vehicle adoption by country."

Planner selects:
- World Bank
- Data.gov / government open data
- Eurostat if Europe-specific
- NHTSA or transport datasets if US-specific
```

The planner should return a plan before execution:

```json
{
  "query": "electric vehicle adoption by country",
  "selected_apis": ["worldbank", "data_gov", "eurostat"],
  "reason": "The query asks for country-level indicators and government/open datasets.",
  "steps": [
    "Search catalog metadata",
    "Call candidate APIs",
    "Normalize returned records",
    "Rank by source quality and recency"
  ]
}
```

#### How ranking actually works

`_rank_candidates` scores an entry by counting how often the query's word tokens appear in
its `searchable_text`, adds `+2` per matching category `query_hint`, drops anything that
scored zero, and only then applies profile status and category weights. Weights re-rank what
is already relevant; they never resurrect an entry the query did not match.

Two properties of that are worth knowing before changing catalog text or scoring:

- **Matching is whole-word, not substring.** It counts tokens, not characters. It used to use
  `text.count(term)`, which meant `is` matched eleven of thirteen entries through `cisakev`
  and the like, and a question's real terms decided nothing. Both the query and the entry text
  split on every non-alphanumeric run, which is what keeps `geo-places` and `search_places`
  reachable by the word `places`.
- **Catalog text is the ranking signal, so it describes the job rather than the payload.**
  Listing a returned field in a `description` makes the entry rank for that word. Naming
  `country` and `population` among the geocoder's returned fields ranked a gazetteer into
  "population by country"; the same trap pulled Frankfurter in through a tag's `query_hints`.
  Write what a source is *for*.

- **Generic verbs belong in operation names, not prose.** `lookup` once sat in nine of thirteen
  entries' descriptions and use cases, so every "... lookup" question ranked CISA KEV and
  Frankfurter behind the right source. The prose now names the domain instead ("book
  metadata", "country profiles", "cve details by id"); only the `lookup_postal_code` and
  `lookup_host` operation names still carry the word, and those are pinned to the adapters.

### Research Profiles

[`config/research_profiles.json`](../../config/research_profiles.json) turns planner settings
into named research modes. A profile carries `max_sources`, `require_no_auth`,
`prefer_statuses`, `avoid_statuses`, and `category_weights`:

```json
{
  "security": {
    "max_sources": 3,
    "require_no_auth": true,
    "prefer_statuses": ["validated", "limited"],
    "avoid_statuses": ["disabled", "requires_key"],
    "category_weights": {"cybersecurity-threat": 4}
  }
}
```

Scoring rules:

- The first entry in `prefer_statuses` is the profile's strongest signal and scores `+3`;
  later preferred statuses score `+1`; an avoided status scores `-3`.
- `category_weights` adds its bonus to entries in that category, but only after an entry has
  already scored as relevant. A weight re-ranks relevant sources; it never resurrects
  irrelevant ones.
- Explicit `max_sources` and `require_no_auth` arguments override the profile.

The shipped profiles are `default` (no-auth first, the previous hardcoded behavior),
`catalog_expansion` (wider net for sourcing work), `security`, and `market`. A weight naming
a category the taxonomy does not define fails `scripts/validate_apis.py`.

### Executor

The executor should never let the LLM freely construct arbitrary network requests by default. Use allowlisted request templates per adapter. Plan execution may chain adapters, but only through explicit repo logic and only when both operations are already registered in the catalog.

Good:

```text
openlibrary.search_books(q="foundation isaac asimov")
worldbank.search_indicators(q="gdp per capita")
nominatim.search_places(q="Seattle", limit=1) -> openmeteo.forecast(latitude=..., longitude=...)
nasa.neo_feed(start_date="2026-08-01", end_date="2026-08-07")
```

Avoid:

```text
http_get(url="<whatever the model invented>")
```

Keep a generic HTTP fallback only for local development and keep it disabled by default. For place-name weather questions, `run_research_plan` geocodes the place with Open-Meteo Geocoding and passes the first returned coordinates into Open-Meteo instead of inventing coordinates.

### Normalizer

Every adapter should emit a shared result envelope:

```json
{
  "source_api": "openlibrary",
  "source_url": "https://openlibrary.org/search.json?q=...",
  "retrieved_at": "2026-08-17T00:00:00Z",
  "query": {},
  "records": [],
  "warnings": [],
  "raw_ref": "data/result_cache/openlibrary/..."
}
```

This makes it possible for the agent to compare results across APIs and cite where data came from.

### Result Summary Policy

`summarize_results` intentionally returns source-faithful `sample_records` rather than
inventing a cross-source schema such as `title`, `metric`, `place`, or `date_range`.
Those labels do not carry stable meanings across the current adapters: a book title, CVE
description, exchange rate, weather observation, and World Bank indicator are different
kinds of facts. A generic extractor would therefore make the summary look more comparable
than the underlying sources are.

Add typed summary fields only with a concrete reporting use case that defines their
semantics, units, cardinality, and missing-data behavior across the participating adapters.
Until then, callers should use `sample_records` for inspection and the citation pack for
source metadata.

## First 50 API Strategy

Do not pick 50 at random from the public lists. Start with 50 that are:

- HTTPS
- no-auth where possible
- useful for research rather than novelty content
- likely to return structured JSON
- stable enough to smoke test

Recommended category mix. This is the phase-1 sourcing target, not the taxonomy itself; each
API still lands in one of the slugs defined in
[`config/api_categories.json`](../../config/api_categories.json):

| Domain | Count | Examples |
|---|---:|---|
| Government / open data | 8 | Data.gov, Census, Federal Register, USAspending, FEC |
| Economics / finance | 7 | World Bank, FRED, SEC EDGAR, Treasury, exchangerate.host |
| Weather / environment | 6 | NWS, Open-Meteo, NOAA, AirNow, NASA POWER |
| Science / space | 6 | NASA, OpenAlex, Crossref, arXiv, Europe PMC |
| Books / knowledge | 5 | Open Library, Wikipedia/Wikidata, Library of Congress |
| Geography / places | 5 | Nominatim, REST Countries, GeoNames, Zippopotam |
| News / events | 4 | GDELT, Hacker News, Reddit public JSON where appropriate |
| Jobs / companies | 4 | RemoteOK, Arbeitnow, Adzuna if keyed, GitHub Jobs alternatives |
| Security / web intel | 3 | Have I Been Pwned, URLHaus, Shodan if keyed |
| Utilities / validation | 2 | email/domain/IP utilities |

For phase 1, target 15 validated adapters, not 50. The catalog can contain 50+ APIs immediately, but execution should grow only after smoke tests prove the APIs are usable.

## Recommended Implementation Stack

Use Python unless there is a strong reason to align with a JS app:

- Python 3.11+
- `httpx` for HTTP
- `pydantic` for request/result schemas
- `typer` for CLI commands
- `pytest` for adapter tests
- optional `FastMCP` server if the agent should expose tools to Codex, Claude, OpenCode, or Roundtable
- optional SQLite for persistent query/result history

The most useful interface is an MCP server with a small tool surface:

- `search_api_catalog(query, category?, tag?, auth?, limit?)`
- `plan_research(query, profile?, max_sources?, require_no_auth?)`
- `run_api_operation(api_id, operation, params)`
- `run_research_plan(query, profile?, max_sources?, require_no_auth?)`, including the geocoding-to-forecast chain for place-name weather questions
- `summarize_results(result_ids)`

This exposes five reliable tools instead of 50+ noisy ones.

The tool surface is a public contract: renaming a tool or changing a parameter breaks every
configured client silently. [`tests/test_mcp_contract.py`](../../tests/test_mcp_contract.py)
pins the five names, each tool's parameter names and defaults, and the response shapes of the
tools that read local state. `fastmcp` cannot be imported by the default test interpreter, so
the test injects a recording stub for `FastMCP` and runs the real `create_mcp_server`
registration path. A skipped test would have guarded nothing.

## Development Phases

### Phase 0: Catalog Bootstrap

- Fetch `public-api-lists` JSON feed.
- Normalize it into `config/api_registry.seed.json`.
- Filter to HTTPS APIs.
- Mark no-auth APIs as easiest first candidates.
- Add source provenance for every catalog entry.

### Phase 1: Validated No-Auth Research APIs

Build 10-15 adapters that do not require keys.

Each adapter needs:

- docs link
- supported operations
- typed input schema
- typed normalized output
- one smoke test
- one recorded example result

### Phase 2: Agent Planner

Add query-to-source selection:

- lexical search over catalog metadata
- category weighting
- auth preference
- freshness preference
- source reliability score

### Phase 3: MCP Server

Expose the small tool set over MCP so any CLI agent can use it.

### Phase 4: Keyed APIs

Add optional `.env` support for APIs with useful free tiers.

Rules:

- never commit keys
- `.env.example` documents variable names alongside a setup note: what the key unlocks, whether
  it is free, and where to request one
- a keyed adapter reads its credential through `APIAdapter.require_env` (see
  [`src/api_agent/adapters/base.py`](../../src/api_agent/adapters/base.py)) instead of checking
  `os.getenv` itself, so a missing key always raises the same `MissingAPIKeyError` shape: which
  adapter, which variable, and the setup hint for that API

## Risks

1. Public API lists include many stale, broken, deprecated, rate-limited, or marketing-gated APIs.
2. "Free" often means limited, noncommercial, attribution-required, or key-required.
3. Different APIs return incompatible shapes, so normalization is mandatory.
4. Letting an LLM freely call arbitrary URLs creates reliability and security problems.
5. Loading 50+ tools directly into an LLM context will hurt tool selection quality.

## Where This Stands

The scaffold above is built. Thirteen catalog entries have adapters behind them, and every
category the taxonomy defines now has a validated no-auth anchor:

| Category | Anchor | Second adapter | Operations |
|:---|:---|:---|:---|
| `books-media` | Open Library | — | `search_books` |
| `geo-places` | Open-Meteo Geocoding | Nominatim, Zippopotam.us | `search_places`; `search_places`, `lookup_postal_code` |
| `weather-environment` | Open-Meteo | — | `forecast` |
| `natural-hazards` | USGS Earthquake Catalog | — | `search_earthquakes` |
| `economics-development` | World Bank | — | `search_indicators`, `get_indicator_values` |
| `finance-markets` | Frankfurter | — | `get_rates` |
| `business-patents` | SEC EDGAR | — | `search_companies` |
| `cybersecurity-threat` | NVD | CISA KEV, FIRST EPSS, OSV.dev | `search_cves`; `search_known_exploited`; `get_epss_scores`; `get_vulnerability` |

REST Countries, FRED, and Shodan are the keyed entries. Each reads its credential
through shared `require_env` handling. FRED adds `search_series` in finance-markets;
Shodan adds passive `lookup_host` in cybersecurity-threat. The default profiles
still exclude keyed sources. FRED returns series metadata, and Shodan requests
compact stored host data without banners. Query-string keys are omitted from
source URLs and displayed HTTP errors by `_get_keyed_json`; redirects are disabled
for these requests. The app reads process environment variables, not `.env` files.
NASA, AirNow, GeoNames, and Adzuna variables remain reserved for future adapters.

That covers reach: every research profile now selects a real source instead of returning an
empty plan, and `validate_apis.py` reports no uncovered categories. The first adapter-expansion
batch (CISA KEV, Zippopotam.us) started adding depth inside categories that already had an
anchor. Open-Meteo Geocoding closed the last gap: Nominatim and Zippopotam.us both stay
`limited` because of a mandatory User-Agent and a 1-request-per-second cap on one and undocumented
terms on the other, so neither qualified as an anchor. The place-to-weather chain now runs through that anchor
rather than Nominatim. Most anchors still expose a single operation, and the phase-1 target of 15 validated adapters is still ahead. The named next actions
live in the [roadmap](../ROADMAP.md).

---

<p align="center">
  <a href="README.md">← Development docs</a> ·
  <a href="commands.md">Command reference</a> ·
  <a href="../../README.md">Repository home</a>
</p>
