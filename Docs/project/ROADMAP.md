<a id="roadmap-top"></a>

<h1 align="center">🧭 API Agent Roadmap</h1>

<p align="center">
  <em>The next named actions for turning the scaffold into a broader public API research agent.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-active-F59E0B?style=for-the-badge" alt="Active roadmap">
  <img src="https://img.shields.io/badge/phase-next_work-8B5CF6?style=for-the-badge" alt="Next work">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_hub-6B7280?style=for-the-badge" alt="Docs hub"></a>
</p>

---

## Now

| Action | Outcome |
|:---|:---|
| [**A02 - MCP Restart Check**](../development/commands.md) | Restart Codex and confirm the `api_agent` MCP server appears with the five intended tools. |
| [**A05 - Live No-Auth Smoke Run**](../../scripts/smoke_test_adapters.py) | Run the live smoke suite for no-auth adapters and record any reliability warnings before expanding the catalog. |

## Next

| Action | Outcome |
|:---|:---|
| [**B01 - Adapter Expansion Batch 1**](../development/architecture.md) | Add five no-auth research adapters from the phase-1 target list, starting with stable JSON APIs. |
| [**B02 - World Bank Indicator Data**](../../src/api_agent/adapters/worldbank.py) | Add a follow-up operation that fetches actual indicator values after `search_indicators` finds an indicator ID. |
| [**B03 - Place-to-Weather Plan Execution**](../../src/api_agent/executor.py) | Let `run_research_plan` chain Nominatim coordinates into Open-Meteo forecasts for place-name weather questions. |
| [**B04 - Catalog Quality Fields**](../../config/api_registry.seed.json) | Add fields for attribution, rate-limit notes, freshness, commercial-use caution, and example parameters. |
| [**B05 - Research Profile Scoring**](../../config/research_profiles.json) | Wire profile settings into planner scoring instead of keeping them as standalone metadata. |
| [**B06 - MCP Contract Tests**](../../src/api_agent/server.py) | Add tests that verify MCP tool names, parameters, and response shapes stay stable. |

## Later

| Action | Outcome |
|:---|:---|
| [**C01 - Catalog Refresh Review Queue**](../../scripts/refresh_catalog.py) | Turn refreshed public API candidates into a reviewable local file before they enter the seed registry. |
| [**C02 - Adapter Expansion Batch 2**](../development/architecture.md) | Add another no-auth adapter batch after fixtures and live-smoke reliability checks are in place. |
| [**C03 - Citation Pack Export**](../../src/api_agent/citations.py) | Export citation bundles as Markdown and JSON for research reports. |
| [**C04 - Keyed API Setup Flow**](../../.env.example) | Add clear missing-key handling and setup notes for optional APIs such as FRED, NASA, AirNow, and GeoNames. |
| [**C05 - Persistent Query Log**](../../src/api_agent/result_store.py) | Store research queries, selected APIs, result IDs, and timestamps as a query history separate from raw payload caches. |
| [**C06 - Typed Research Summaries**](../../src/api_agent/result_store.py) | Revisit whether summaries should add optional typed fields such as `title`, `metric`, `place`, and `date_range`. |

## Done

| Action | Outcome |
|:---|:---|
| [**D01 - Registry-Driven Scaffold**](../development/architecture.md) | Built the catalog, planner, executor, adapters, CLI, MCP server, validation scripts, and focused tests. |
| [**D02 - First Five APIs**](../../config/api_registry.seed.json) | Added Open Library, REST Countries, Open-Meteo, World Bank, and Nominatim with explicit status labels. |
| [**D03 - Result History**](../../src/api_agent/result_store.py) | Stored envelopes by result ID and made `summarize_results` useful from CLI and MCP. |
| [**D04 - Venv-Backed MCP Runtime**](../development/commands.md) | Isolated FastMCP dependencies in `.venv` and pointed Codex at that interpreter. |
| [**D05 - Result Summary Shape**](../../src/api_agent/result_store.py) | Kept summaries sample-based for the current scaffold and postponed typed extraction until reporting needs are clearer. |
| [**D06 - Smoke-Test Mode Split**](../../scripts/smoke_test_adapters.py) | Documented dry-run adapter discovery separately from the live smoke suite, with keyed APIs skipped when required env vars are absent. |
| [**D07 - CLI Result Listing**](../../src/api_agent/cli.py) | Added a result-history listing command for recent result IDs, source APIs, timestamps, and record counts. |
| [**D08 - Initial Git Baseline**](../../.gitattributes) | Committed the 66-file scaffold as the first commit on `master` after a green validation ladder, and pinned line endings so the baseline stays a usable diff reference. |
| [**D09 - Adapter Fixture Baseline**](../../tests/test_adapters.py) | Added mocked-HTTP tests for all five adapters covering record normalization, outgoing request details, limit handling, missing-field defaults, raw-payload caching, and unsupported-operation errors. |

<p align="right">(<a href="#roadmap-top">back to top</a>)</p>

---

<p align="center">
  <a href="../README.md">← Docs hub</a> ·
  <a href="CHANGELOG.md">Changelog</a> ·
  <a href="../../README.md">Repository home</a>
</p>
