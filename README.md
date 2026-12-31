<a id="readme-top"></a>

<h1 align="center">🔎 API Agent</h1>

<p align="center">
  <em>A small tool surface for finding public APIs, planning research, and running only allowlisted adapter operations.<br>Built for source-backed results instead of a pile of raw HTTP tools.</em>
</p>

<p align="center">
  <a href="docs/README.md"><strong>Explore the docs &raquo;</strong></a>
  &nbsp;·&nbsp;
  <a href="skills/README.md"><strong>Browse the skills &raquo;</strong></a>
</p>

<p align="center">
  <a href="docs/user-guide/README.md">User Guide</a>
  ·
  <a href="docs/development/commands.md">Commands</a>
  ·
  <a href="docs/development/architecture.md">Architecture</a>
  ·
  <a href="docs/ROADMAP.md">Roadmap</a>
  ·
  <a href="config/api_registry.seed.json">API Registry</a>
  ·
  <a href="https://github.com/ai-automation-tools">The other agent workspaces</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-MVP_Prototype-F59E0B?style=for-the-badge" alt="Status: MVP Prototype">
  <img src="https://img.shields.io/badge/stage-public_since_2026--12--30-2ea44f?style=for-the-badge" alt="Public since 2026-12-30">
  <img src="https://img.shields.io/badge/catalog-16_APIs-2ea44f?style=for-the-badge" alt="Catalog has 16 APIs">
  <img src="https://img.shields.io/badge/org-ai--automation--tools-0078D4?style=for-the-badge&logo=github&logoColor=white" alt="Org: ai-automation-tools">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11 plus">
  <img src="https://img.shields.io/badge/Typer-CLI-0078D4?style=flat-square" alt="Typer CLI">
  <img src="https://img.shields.io/badge/Pydantic-2.x-e92063?style=flat-square&logo=pydantic&logoColor=white" alt="Pydantic 2">
  <img src="https://img.shields.io/badge/httpx-HTTP-2ea44f?style=flat-square" alt="httpx">
  <img src="https://img.shields.io/badge/pytest-tests-0A9EDC?style=flat-square&logo=pytest&logoColor=white" alt="pytest">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-Apache_2.0-2ea44f?style=flat-square" alt="Apache-2.0"></a>
</p>

---

## What this is

One of the specialized agent workspaces in the
[`ai-automation-tools`](https://github.com/ai-automation-tools) organization. This one is the
**public-API research surface** the others call when they need sourced external data.

API Agent is a registry-driven research scaffold. It searches a curated API catalog, builds a deterministic source plan, runs selected operations through adapters, stores normalized result envelopes, and returns source URLs, timestamps, records, warnings, cache references, and result IDs.

The important constraint is the point of the project: external APIs are not exposed as dozens of loose tools. Execution stays behind allowlisted adapter operations in `src/api_agent/adapters/`, so research workflows can grow without turning the model context into a junk drawer.

## Quick start

```powershell
# 1. Create and activate a local virtual environment.
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install the package with development tools.
python -m pip install -e ".[dev,mcp]"

# 3. Run the test suite.
pytest
```

> [!TIP]
> If editable install is blocked by the local Python script-entry state, run commands from source with `$env:PYTHONPATH='src'` before the command.

## What you can do

> [!TIP]
> **[📋 `docs/reference/CAPABILITIES.md`](docs/reference/CAPABILITIES.md) is the full reference** — all 16 APIs and
> every allowlisted operation with a copy-paste command line, plus the 10 CLI commands and the 5
> MCP tools. It's generated from the registry and from the CLI/MCP source, so it can't drift from
> what's actually installed.

**If you don't know which API you need, don't pick one.** Ask the question and let the planner
rank the sources:

```powershell
python -m api_agent.cli research "weather forecast in Seattle tomorrow" --max-sources 1
python -m api_agent.cli plan "recent cve disclosures" --profile security
python -m api_agent.cli catalog search "country population" --limit 5
```

| If you want to… | Run |
|:---|:---|
| See what the catalog covers | `catalog status`, `catalog search "<topic>"` |
| See which sources a question would use, calling nothing | `plan "<question>"` |
| Actually run that plan and store the results | `research "<question>"` |
| Call one operation directly | `run <api> <operation> --params '{...}'` |
| Find what you already fetched | `results`, `queries` |
| Turn results into report-ready sources | `citations <result_id> --format markdown` |

## Common commands

```powershell
python -m api_agent.cli catalog status
python -m api_agent.cli catalog search "country population" --limit 5
python -m api_agent.cli catalog search "" --tag geo-places
python -m api_agent.cli plan "population by country"
python -m api_agent.cli plan "recent cve disclosures" --profile security
python -m api_agent.cli run frankfurter get_rates --params '{"base":"USD","symbols":"EUR,GBP"}'
python -m api_agent.cli run secedgar search_companies --params '{"q":"Apple","limit":3}'
python -m api_agent.cli run nvd search_cves --params '{"q":"CVE-2024-3094"}'
python -m api_agent.cli run cisakev search_known_exploited --params '{"q":"CVE-2021-44228"}'
python -m api_agent.cli run epss get_epss_scores --params '{"q":"CVE-2024-3094"}'
python -m api_agent.cli run osv get_vulnerability --params '{"q":"GHSA-q2x7-8rv6-6q7h"}'
python -m api_agent.cli run usgs_earthquakes search_earthquakes --params '{"min_magnitude":6,"days":30,"limit":5}'
python -m api_agent.cli run zippopotam lookup_postal_code --params '{"country":"us","postal_code":"90210"}'
python -m api_agent.cli research "weather forecast in Seattle tomorrow" --max-sources 1
python -m api_agent.cli run openlibrary search_books --params '{"q":"foundation isaac asimov","limit":3}'
python -m api_agent.cli results --limit 10
python -m api_agent.cli queries --limit 10
python -m api_agent.cli citations openlibrary_<result_hash> --format markdown
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
```

See [**API Agent Commands**](docs/development/commands.md) for the full command list.

## What's in here

| Area | What it holds |
|:---|:---|
| [**📚 Docs**](docs/README.md) | User guide, development notes, command reference, roadmap, changelog, and repo-local skill rules. |
| [**⚙️ Config**](config/api_registry.seed.json) | Curated API registry metadata, local overrides, category taxonomy, and research profiles. |
| [**🐍 Source**](src/api_agent/) | Catalog search, planner logic, adapter execution, normalization, citations, CLI, and MCP server code. |
| [**🔌 Adapters**](src/api_agent/adapters/) | Allowlisted API clients for Frankfurter, FRED, Shodan, SEC EDGAR, NVD, CISA KEV, FIRST EPSS, OSV.dev, USGS Earthquakes, Open Library, REST Countries, Open-Meteo, Open-Meteo Geocoding, World Bank, Nominatim, and Zippopotam.us. |
| [**🧪 Tests**](tests/) | Focused coverage for catalog loading, planner ranking, research profiles, the MCP tool contract, executor dispatch, result history, and mocked-HTTP adapter normalization. |
| [**🛠️ Scripts**](scripts/) | Catalog refresh, registry validation, and adapter smoke tests. |
| [**🧩 skills/**](skills/README.md) | Portable, vendor-neutral API-engineering skills that install into any agent CLI — separate from the repo-specific `api-agent-research` skill in `.claude/`. |
| [**⚙️ .claude/**](.claude/settings.json) | Agent config: the `api-agent-research` skill, the date hook, and scoped permissions. |

## Other agent CLIs

Built for Claude Code, but the workspace also works with **Codex**, **opencode** and
**Antigravity**: all three read [`AGENTS.md`](AGENTS.md), the doctrine every CLI shares.
Codex (`.codex/`) and Antigravity (`.agents/`) also get generated skills, MCP server config and
command rules; opencode gets the doctrine only. Some guardrails don't carry over (Codex can't
block reading `.env`, and only Claude Code runs the date hook), so read
[**`docs/reference/OTHER-CLIS.md`**](docs/reference/OTHER-CLIS.md) before relying on one
outside Claude Code.

## Architecture shape

| Component | Job |
|:---|:---|
| [**Catalog**](src/api_agent/catalog.py) | Loads `config/api_registry.seed.json` and `config/api_registry.local.json`, then exposes search, primary-category and secondary-tag filters, and status counts. |
| [**Planner**](src/api_agent/planner.py) | Ranks catalog entries with deterministic query terms, category hints, auth filters, and the active research profile's status and category weights. |
| [**Executor**](src/api_agent/executor.py) | Dispatches only allowlisted operations, persists result history, logs every research-plan invocation to the query log, and chains Open-Meteo Geocoding coordinates into Open-Meteo forecasts for place-name weather questions. |
| [**Adapters**](src/api_agent/adapters/) | Build API-specific requests and return `ResultEnvelope` objects. |
| [**Query Log**](src/api_agent/query_log.py) | Records each research query, the APIs actually executed for it, the result IDs produced, and a timestamp, separate from the result history and raw payload cache. |
| [**Citations**](src/api_agent/citations.py) | Builds a citation pack from result envelopes, enriched with each source's catalog attribution and commercial-use terms, and renders it as JSON or Markdown. |
| [**MCP Server**](src/api_agent/server.py) | Exposes catalog search, planning, operation execution, plan execution, and result summarization through FastMCP. |

## Current API coverage

| API | Status | Operations |
|:---|:---|:---|
| [**Frankfurter**](https://frankfurter.dev/) | `validated` | `get_rates` |
| [**SEC EDGAR**](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | `validated` | `search_companies` |
| [**NVD CVE**](https://nvd.nist.gov/developers/vulnerabilities) | `validated` | `search_cves` |
| [**CISA KEV**](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | `validated` | `search_known_exploited` |
| [**FIRST EPSS**](https://api.first.org/epss/) | `validated` | `get_epss_scores` |
| [**OSV.dev**](https://google.github.io/osv.dev/api/) | `validated` | `get_vulnerability` |
| [**USGS Earthquakes**](https://earthquake.usgs.gov/fdsnws/event/1/) | `validated` | `search_earthquakes` |
| [**Open Library**](https://openlibrary.org/developers/api) | `validated` | `search_books` |
| [**Open-Meteo**](https://open-meteo.com/en/docs) | `validated` | `forecast`; chained from Open-Meteo Geocoding during place-name weather research |
| [**Open-Meteo Geocoding**](https://open-meteo.com/en/docs/geocoding-api) | `validated` | `search_places` |
| [**World Bank**](https://datahelpdesk.worldbank.org/knowledgebase/topics/125589-developer-information) | `validated` | `search_indicators`, `get_indicator_values` |
| [**Nominatim**](https://nominatim.org/release-docs/latest/api/Overview/) | `limited` | `search_places` |
| [**Zippopotam.us**](https://www.zippopotam.us/) | `limited` | `lookup_postal_code` |
| [**REST Countries**](https://restcountries.com/docs/countries) | `requires_key` | `search_country` |
| [**FRED**](https://fred.stlouisfed.org/docs/api/fred/series_search.html) | `requires_key` | `search_series` (metadata) |
| [**Shodan**](https://developer.shodan.io/api) | `requires_key` | `lookup_host` (stored IP metadata) |

REST Countries, FRED, and Shodan read `RESTCOUNTRIES_API_KEY`, `FRED_API_KEY`, and
`SHODAN_API_KEY` from `.env` (copy `.env.example`). See [**Keyed API setup**](docs/development/commands.md#keyed-api-setup) for commands and account links.
The default, market, and security profiles remain no-auth; keyed sources require an explicit opt-in.

## Validation

```powershell
pytest
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python -m ruff check .
```

The dry-run smoke test lists configured cases without touching live APIs. Registry
validation checks adapter registration and reports categories without a validated
no-auth adapter. Runtime result history is written under `data/result_history/`, the query log under `data/query_log/`, and raw payload cache files under `data/result_cache/`; all three are ignored by Git.

## Documentation

| Document | Why read it |
|:---|:---|
| [**Docs Hub**](docs/README.md) | Start here when you want the repo map instead of a command snippet. |
| [**Capabilities**](docs/reference/CAPABILITIES.md) | Every API, allowlisted operation, CLI command and MCP tool, generated from the registry and source. |
| [**Resources**](docs/reference/RESOURCES.md) | Curated, dated links for public-API research and integration: directories, specs, the registry APIs' own docs, tools, MCP. |
| [**Security**](SECURITY.md) | How to report a problem, and the guardrails that keep execution inside the allowlist. |
| [**User Guide**](docs/user-guide/README.md) | Install the project, search the catalog, run chained weather research, execute adapters, and summarize saved results. |
| [**Architecture Note**](docs/development/architecture.md) | The original design decision: registry first, adapters only, small MCP surface. |
| [**Command Reference**](docs/development/commands.md) | Setup, catalog, planning, execution, validation, and refresh commands. |
| [**Changelog**](docs/CHANGELOG.md) | What changed while the scaffold, adapters, MCP setup, and result history came together. |
| [**Roadmap**](docs/ROADMAP.md) | Named next actions for API expansion, planner behavior, result history, and MCP hardening. |
| [**Research skill**](.claude/skills/api-agent-research/SKILL.md) | The repo-local skill that keeps catalog and adapter changes inside the registry-and-adapters boundary. |

<p align="right">(<a href="#readme-top">back to top</a>)</p>

---

<p align="center">
  <a href="https://github.com/ai-automation-tools">← The other agent workspaces</a> ·
  <a href="docs/README.md">📚 Docs</a> ·
  <a href="AGENTS.md">Agent doctrine</a> ·
  <a href="#readme-top">back to top ↑</a>
</p>
