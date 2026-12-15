# API Agent Commands

Run commands from the repository root. If the package is not installed, prefix commands with `$env:PYTHONPATH='src';` in PowerShell.

## Setup

```powershell
python -m pip install -e ".[dev,mcp]"
```

If editable install is slow or blocked, run directly with:

```powershell
$env:PYTHONPATH='src'
```

## Git Environment

This workspace is driven by more than one agent, and Codex has run here under a
different Windows account (`CodexSandboxOnline`) than the interactive user. That
leaves two artifacts worth knowing about.

Git refuses to touch a repository whose `.git` belongs to another account, so the
path needs a one-time exception:

```powershell
git config --global --add safe.directory (Resolve-Path .).Path.Replace('\', '/')   # run from the clone root
```

Without it, every Git command in this repo fails with `detected dubious ownership`.

`.gitattributes` pins `eol=lf` for the tree and `eol=crlf` for `*.ps1`. Keep it.
The machine-global `core.autocrlf=true` would otherwise check the LF tree out as
CRLF and turn any ordinary change into a whole-repo diff, which is exactly what
the baseline commit exists to prevent.

Tool caches written by the sandbox account (`.pytest_cache`, `.ruff_cache`, and
`%LOCALAPPDATA%\Temp\pytest-of-<user>`) inherit its ACLs and cannot be deleted
without elevation. See [Validation](#validation) for the symptom and the fix.

## Catalog

```powershell
python -m api_agent.cli catalog status
python -m api_agent.cli catalog search "country population" --limit 5
python -m api_agent.cli catalog search "weather forecast" --auth none
python -m api_agent.cli catalog search "" --category economics-development
python -m api_agent.cli catalog search "" --tag geo-places
```

## Planning

```powershell
python -m api_agent.cli plan "electric vehicle adoption by country"
python -m api_agent.cli plan "country profile for Canada" --no-require-no-auth
python -m api_agent.cli plan "recent cve disclosures" --profile security
python -m api_agent.cli profiles
```

`--profile` selects a research mode from
[`config/research_profiles.json`](../../config/research_profiles.json): `default`,
`catalog_expansion`, `security`, or `market`. The profile supplies `max_sources` and the
no-auth constraint, and weights the categories that mode cares about. Passing
`--max-sources` or `--no-require-no-auth` overrides the profile for that run.

`require_no_auth` is a flag pair, not a value option. Use `--no-require-no-auth` to include
keyed APIs; `--require-no-auth false` is a parse error.

## Research Plan Execution

```powershell
python -m api_agent.cli research "weather forecast in Seattle tomorrow" --max-sources 1
python -m api_agent.cli research "gdp growth by country" --profile market
```

For place-name weather questions, plan execution geocodes the place through Open-Meteo Geocoding and then uses the first returned coordinates for the Open-Meteo forecast call. Other place-lookup sources in the same plan are skipped for that query, since the chain has already resolved the place. Outside the chain, place-lookup sources receive the place name extracted from the question rather than the whole question, because they match an exact name instead of searching free text.

## Adapter Execution

```powershell
python -m api_agent.cli run frankfurter get_rates --params '{"base":"USD","symbols":"EUR,GBP"}'
python -m api_agent.cli run frankfurter get_rates --params '{"base":"EUR","symbols":"USD","date":"2026-08-20"}'
python -m api_agent.cli run openlibrary search_books --params '{"q":"foundation isaac asimov","limit":3}'
python -m api_agent.cli run openmeteo forecast --params '{"latitude":47.6062,"longitude":-122.3321,"days":1}'
python -m api_agent.cli run worldbank search_indicators --params '{"q":"population","limit":3}'
python -m api_agent.cli run worldbank get_indicator_values --params '{"country":"usa","indicator":"SP.POP.TOTL","mrv":1,"limit":1}'
python -m api_agent.cli run nominatim search_places --params '{"q":"Seattle, Washington","limit":1}'
python -m api_agent.cli run zippopotam lookup_postal_code --params '{"country":"us","postal_code":"90210"}'
python -m api_agent.cli run secedgar search_companies --params '{"q":"Apple","limit":3}'
python -m api_agent.cli run nvd search_cves --params '{"q":"CVE-2024-3094"}'
python -m api_agent.cli run nvd search_cves --params '{"q":"openssl","limit":5,"published_since":"2026-07-01"}'
python -m api_agent.cli run cisakev search_known_exploited --params '{"q":"CVE-2021-44228"}'
python -m api_agent.cli run epss get_epss_scores --params '{"q":"CVE-2024-3094,CVE-2021-44228"}'
python -m api_agent.cli run osv get_vulnerability --params '{"q":"GHSA-q2x7-8rv6-6q7h"}'
python -m api_agent.cli run usgs_earthquakes search_earthquakes --params '{"min_magnitude":6,"days":30,"limit":5}'
```

> [!NOTE]
> These lines are written for PowerShell 7+, which passes the JSON's inner double quotes through as written: don't backslash-escape them. Windows PowerShell 5.1 strips them instead, so there use `--params '{\"q\":\"Apple\"}'`.

Frankfurter `get_rates` requires `base` and accepts optional `symbols` (a comma-separated string or a list) and `date`. Omitting `date` returns the latest published rates; a weekend or holiday date returns the previous working day.

NVD `search_cves` requires `q` and accepts optional `limit` and `published_since`. A `q` shaped like `CVE-2024-3094` becomes an ID lookup; anything else becomes a keyword search. NVD returns keyword matches in CVE ID order rather than by date, so an unfiltered first page is the oldest matches, not the newest: pass `published_since` for recent disclosures. The API needs both ends of a date window and rejects one wider than 120 days, so the adapter supplies the end date and clamps a wider window with a warning. Unkeyed callers get 5 requests per rolling 30 seconds.

SEC EDGAR `search_companies` requires `q` (a company name or ticker) and accepts an optional `limit`. EDGAR publishes its ticker-to-CIK index as one file with no server-side search, so the adapter fetches the whole index and matches locally: an exact ticker ranks above a title that starts with the query, which ranks above any other substring. Each record carries the zero-padded `cik_padded` and the `submissions_url` the other EDGAR endpoints key on.

World Bank `get_indicator_values` accepts `country`, `indicator`, and optional `date`, `mrv`, `mrnev`, and `limit`. Use `search_indicators` first when you do not know the indicator code.

Each successful run stores a normalized envelope in `data/result_history/index.json` and returns a stable `result_id` based on the source, query, records, warnings, and raw cache reference. List recent IDs before selecting entries for summarization.

```powershell
python -m api_agent.cli results --limit 10
python -m api_agent.cli summarize openlibrary_<result_hash>
```

## Query Log

`run_research_plan` (the `research` CLI command and the matching MCP tool) logs every
invocation to `data/query_log/index.json`: the query text, the profile, the APIs actually
executed (after any weather-chain expansion), the resulting result IDs, and a timestamp. This
is separate from `data/result_history/index.json` (one row per envelope) and the raw payload
cache under `data/result_cache/` (one file per fetched response) — it is the only place that
links a query back to everything it produced. A direct `run` of a single operation is not
logged here; only planned research is.

```powershell
python -m api_agent.cli queries --limit 10
```

## Citation Export

Export a citation pack for one or more result IDs, enriched with each source's catalog
attribution and commercial-use terms, ready to drop into a research report:

```powershell
python -m api_agent.cli citations openlibrary_<result_hash>
python -m api_agent.cli citations openlibrary_<result_hash> nvd_<result_hash> --format markdown
python -m api_agent.cli citations openlibrary_<result_hash> --format markdown --output report_sources.md
```

`--format` accepts `json` (default) or `markdown`. Without `--output`, the pack prints to
stdout; with it, the pack is written to that file instead. A result ID that is not in
`data/result_history/index.json` is reported in `missing_result_ids` rather than failing
the whole export.

REST Countries currently requires `RESTCOUNTRIES_API_KEY`:

```powershell
$env:RESTCOUNTRIES_API_KEY='...'
python -m api_agent.cli run restcountries search_country --params '{"name":"Canada"}'
```

## MCP Setup

To expose the API Agent FastMCP server to Codex, add this entry to `~/.codex/config.toml`, with `<clone>` replaced by the absolute path of your clone (forward slashes):

```toml
[mcp_servers.api_agent]
command = "<clone>/.venv/Scripts/python.exe"
args = ["-m", "api_agent.server"]
cwd = "<clone>"

```

Restart Codex after changing MCP config so the new tool server is loaded.

## Keyed API setup

Copy [**`.env.example`**](../../.env.example) to `.env` and set `FRED_API_KEY` or
`SHODAN_API_KEY` there. The adapters load `.env` on import; a variable already in the
environment wins. Variable names and account links are in the example; a missing
key raises `MissingAPIKeyError` with the setup link.

| Source | Access | Operation |
|:---|:---|:---|
| [**FRED setup**](https://fred.stlouisfed.org/docs/api/api_key.html) | Register for a key and set `FRED_API_KEY`. | `search_series` returns metadata, not observation values. |
| [**Shodan account**](https://account.shodan.io/) | Set `SHODAN_API_KEY`; your account must allow host lookups. | `lookup_host` queries stored IP metadata with `minify=true`. |

With the relevant variable configured:

```powershell
python -m api_agent.cli run fred search_series --params '{"q":"federal funds rate","limit":3}'
python -m api_agent.cli run shodan lookup_host --params '{"ip":"8.8.8.8"}'
python -m api_agent.cli plan "fred interest rates" --profile market --no-require-no-auth
```

The default, market, and security profiles exclude keyed sources. Use
`--no-require-no-auth` (MCP: `require_no_auth=false`) to include them in planning.
Shodan host lookup needs an explicit IP; use `run` for it. General security prose
does not supply a host target and plan execution skips that lookup.

FRED accepts `q` and a `limit` from 1 to 1000, returning one page with a warning
when more matches exist. Shodan returns an empty result on HTTP 404. Authentication,
rate-limit, and server errors remain failures; neither adapter retries automatically.
Keyed request URLs omit credentials from saved source links, and HTTP errors omit
credential-bearing request details. Both sources remain `requires_key`; fixture tests
do not establish live account access. Smoke tests skip them when their variables are unset.

## Validation

```powershell
pytest
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python scripts\smoke_test_adapters.py
```

`validate_apis.py` includes an advisory `category_coverage` report. `by_category`
lists each primary category's catalog APIs and `validated_no_auth_adapters`;
`uncovered_categories` lists categories without such an anchor. An anchor must
have a registered adapter and at least one implemented, allowlisted operation.
Secondary tags do not count because planner category hints use primary categories.
Coverage gaps do not fail validation and do not measure live API availability.
A limited source can still be usable even when its category lacks a validated anchor.

Run the first three before handing off any change. The fourth makes live calls, so
save it for adapter work when network access and keys are available.

If `pytest` reports `PermissionError: [WinError 5]` on `.pytest_cache` or on
`%LOCALAPPDATA%\Temp\pytest-of-<user>`, the caches are owned by the sandbox
account rather than by a failing test. Confirm the suite is actually green by
sidestepping them:

```powershell
.\.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider --basetemp $env:TEMP\api-agent-pytest
```

Then clear the stale directories from an elevated shell so plain `pytest` works again:

```powershell
Remove-Item -Recurse -Force .pytest_cache, .ruff_cache -ErrorAction SilentlyContinue
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Temp\pytest-of-$env:USERNAME" -ErrorAction SilentlyContinue
```

## Catalog Refresh

```powershell
python scripts\refresh_catalog.py
python scripts\refresh_catalog.py --output data\catalog_cache\candidate_review_queue.json
```
---

<p align="center">
  <a href="README.md">← Development docs</a> ·
  <a href="../README.md">Docs home</a> ·
  <a href="../../README.md">Repository home</a>
</p>
