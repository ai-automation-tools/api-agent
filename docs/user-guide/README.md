<a id="user-guide-top"></a>

<h1 align="center">🧭 API Agent User Guide</h1>

<p align="center">
  <em>How to find APIs, plan research, run allowlisted operations, and summarize stored results.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/audience-users-8B5CF6?style=for-the-badge" alt="Users">
  <img src="https://img.shields.io/badge/interface-CLI-0078D4?style=for-the-badge" alt="CLI interface">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_hub-6B7280?style=for-the-badge" alt="Docs hub"></a>
</p>

---

## 🎯 What API Agent Does

API Agent helps you answer research questions with public APIs while keeping execution narrow. It searches a local registry, picks likely sources, runs only adapter operations that the repo has allowlisted, and stores normalized results with source URLs and timestamps.

| Capability | What it gives you |
|:---|:---|
| [**Catalog search**](../development/commands.md#catalog) | Find candidate APIs by topic, category, or auth mode before calling anything. |
| [**Research planning**](../development/commands.md#planning) | See which sources the planner would use for a question, under the default profile or a named research mode. |
| [**Research plan execution**](../development/commands.md#research-plan-execution) | Run a planned flow. Place-name weather questions geocode through Open-Meteo Geocoding before Open-Meteo is called. |
| [**Adapter execution**](../development/commands.md#adapter-execution) | Run a named operation such as `openlibrary.search_books` or `worldbank.get_indicator_values`. |
| [**Result history**](../development/commands.md#adapter-execution) | List recent result IDs and summarize saved envelopes later. |
| [**Citation export**](../development/commands.md#citation-export) | Export a JSON or Markdown citation pack for saved results, ready to drop into a research report. |
| [**MCP server**](../development/commands.md#mcp-setup) | Expose the same small tool surface to Codex after the MCP server is configured. |

## 🚀 Setup

Run these commands from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev,mcp]"
pytest
```

If editable install is blocked in the local Python environment, run commands from source:

```powershell
$env:PYTHONPATH='src'
pytest
```

## 🧪 First Run

1. Check the catalog status.

```powershell
python -m api_agent.cli catalog status
```

2. Search for APIs related to the question.

```powershell
python -m api_agent.cli catalog search "country population" --limit 5
```

3. Ask the planner which sources it would use.

```powershell
python -m api_agent.cli plan "population by country"
python -m api_agent.cli plan "recent cve disclosures" --profile security
```

Profiles are research modes: `default` sticks to no-auth, smoke-tested sources, `market`
favors finance and business sources, `security` favors vulnerability sources, and
`catalog_expansion` casts a wider net for sourcing work. Run `python -m api_agent.cli
profiles` to see the settings behind each one.

4. Run a chained research plan when the question needs more than one source.

```powershell
python -m api_agent.cli research "weather forecast in Seattle tomorrow" --max-sources 1
```

5. Run one allowlisted operation directly when you already know the API and operation.

```powershell
python -m api_agent.cli run worldbank search_indicators --params '{"q":"population","limit":3}'
python -m api_agent.cli run worldbank get_indicator_values --params '{"country":"usa","indicator":"SP.POP.TOTL","mrv":1,"limit":1}'
```

6. List and summarize saved results.

```powershell
python -m api_agent.cli results --limit 10
python -m api_agent.cli summarize worldbank_<result_hash>
```

7. Export a citation pack for a research report.

```powershell
python -m api_agent.cli citations worldbank_<result_hash> --format markdown --output report_sources.md
```

## 🔌 Current APIs

| API | What to use it for |
|:---|:---|
| [**Frankfurter**](https://frankfurter.dev/) | European Central Bank reference exchange rates, latest or for a past date, through `get_rates`. |
| [**SEC EDGAR**](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | U.S. public company lookup through `search_companies`: a name or ticker in, a CIK identifier out. |
| [**NVD CVE**](https://nvd.nist.gov/developers/vulnerabilities) | Published vulnerability lookup through `search_cves`, by CVE ID or keyword, with CVSS scores. Passive lookup only. |
| [**CISA KEV**](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Known-exploited-vulnerability lookup through `search_known_exploited`, by CVE ID, vendor, product, or name keyword. Passive lookup only. |
| [**FIRST EPSS**](https://api.first.org/epss/) | Exploit-probability and percentile lookup through `get_epss_scores`, for one or more comma-separated CVE IDs. Passive lookup only. |
| [**OSV.dev**](https://google.github.io/osv.dev/api/) | Open-source advisory lookup through `get_vulnerability`, by advisory ID (GHSA, PYSEC, RUSTSEC, Go, CVE): affected packages, fixed versions, CVE aliases and references. Passive lookup only. |
| [**USGS Earthquakes**](https://earthquake.usgs.gov/fdsnws/event/1/) | Recent earthquakes above a magnitude through `search_earthquakes`: magnitude, place, time, depth and tsunami flag, largest first. Passive read of published events only. |
| [**Open Library**](https://openlibrary.org/developers/api) | Book and author searches through `search_books`. |
| [**Open-Meteo**](https://open-meteo.com/en/docs) | Weather forecasts by latitude and longitude. Research plan execution feeds it coordinates from Open-Meteo Geocoding, so a place-name weather question works without supplying coordinates. |
| [**Open-Meteo Geocoding**](https://open-meteo.com/en/docs/geocoding-api) | Place name to coordinates, region, and timezone through `search_places`. The default source for place lookup and weather-plan chaining. |
| [**World Bank**](https://datahelpdesk.worldbank.org/knowledgebase/topics/125589-developer-information) | Indicator discovery and country-level indicator values for economic and development data. |
| [**Nominatim**](https://nominatim.org/release-docs/latest/api/Overview/) | OpenStreetMap place lookup, including street-level detail the gazetteer does not carry. Respect its public-use limits: one request per second and a descriptive User-Agent. |
| [**Zippopotam.us**](https://www.zippopotam.us/) | Postal/ZIP code to place name, region, and coordinates through `lookup_postal_code`. |
| [**REST Countries**](https://restcountries.com/docs/countries) | Country profile lookup when `RESTCOUNTRIES_API_KEY` is set. |

## 🧯 Common Problems

| Symptom | What to check |
|:---|:---|
| [**Import error**](../development/commands.md#setup) | Activate `.venv`, install the package, or set `$env:PYTHONPATH='src'`. |
| [**Missing API key**](../../.env.example) | Set only the documented environment variable. Do not put real keys in the repo. |
| [**No MCP tools**](../development/commands.md#mcp-setup) | Restart Codex after changing MCP config. The server is loaded at startup. |
| [**Unexpected source choice**](../development/architecture.md#research-profiles) | Check the catalog entry metadata and the active profile's status and category weights. |
| [**`detected dubious ownership` from Git**](../development/commands.md#git-environment) | `.git` was created by the Codex sandbox account. Add the repo path to `safe.directory` once. |
| [**`PermissionError [WinError 5]` in pytest**](../development/commands.md#validation) | Stale sandbox-owned caches, not a failing test. Re-run with `--basetemp`, then clear them from an elevated shell. |
| [**Whole repo shows as modified**](../development/commands.md#git-environment) | `.gitattributes` is missing or overridden. It pins `eol=lf` against the machine-global `core.autocrlf=true`. |

<p align="right">(<a href="#user-guide-top">back to top</a>)</p>

For FRED series metadata and passive Shodan IP lookups, see
[**Keyed API setup**](../development/commands.md#keyed-api-setup). Configure the relevant
process environment variable before running either adapter.

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="../development/README.md">Development</a> ·
  <a href="../ROADMAP.md">Roadmap</a>
</p>
