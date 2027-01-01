<h1 align="center">🗺️ Roadmap</h1>

<p align="center">
  <em>From a working registry-driven scaffold to an API research agent in real use, its skills harvested.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/now-public_release-F59E0B?style=for-the-badge" alt="Now: Public release">
  <img src="https://img.shields.io/badge/stage-private-2ea44f?style=for-the-badge" alt="Stage: private">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-docs_home-6B7280?style=for-the-badge" alt="Back to docs"></a>
</p>

---

The **API-Agent roadmap** routine works this file top to bottom, one item per run, as
`roadmap/auto-` PRs (it skips `🔒 Needs owner` items); it is also worked by hand. The upkeep job
(the Org Agents refresh) owns `docs/intel/`, `skills/`, `docs/reference/RESOURCES.md` and routine
`.claude/` drift, and adds proposals under `### 🔭 Later`. **Every item above
`## After public release` is a go-live gate**; go-live means the workspace is in real use (three reviewed deliverables) with its
skills harvested into agent-skills. Ticking an item adds its line to the
[changelog](CHANGELOG.md) and updates any doc it made stale, in the same commit. Item ids (`D01`,
`B04`, `C14`, …) are referenced from the changelog and commit messages; keep them.

Markers: `- [ ]` open, `- [-]` claimed by a run in progress, `- [x]` done, `- [!]` blocked
(the reason follows on the line). `small` marks an item a check verifies; `🔒 Needs owner`
marks one only the owner can do.

> [!NOTE]
> **Known follow-up conditions.**
> FRED and Shodan were live-verified on 2026-10-20 (Phase 5); both remain
> `requires_key`. The coverage report no longer flags any category: Open-Meteo
> Geocoding is the `geo-places` anchor, while Nominatim and Zippopotam.us stay
> `limited` because a usable adapter does not necessarily qualify as a validated
> anchor. The broader target of 15 validated adapters remains ahead of the current
> eleven. CI runs the offline ladder only; the live smoke suite is still manual, so
> an upstream API breaking its response shape surfaces on the next manual run rather
> than in a pull request.

## 🧱 Phase 1: Scaffold (done 2026-08-18)

- [x] [**D01 - Registry-Driven Scaffold**](development/architecture.md): Built the catalog, planner, executor, adapters, CLI, MCP server, validation scripts, and focused tests.
- [x] [**D02 - First Five APIs**](../config/api_registry.seed.json): Added Open Library, REST Countries, Open-Meteo, World Bank, and Nominatim with explicit status labels.
- [x] [**D03 - Result History**](../src/api_agent/result_store.py): Stored envelopes by result ID and made `summarize_results` useful from CLI and MCP.
- [x] [**D04 - Venv-Backed MCP Runtime**](development/commands.md): Isolated FastMCP dependencies in `.venv` and pointed Codex at that interpreter.
- [x] [**D05 - Result Summary Shape**](../src/api_agent/result_store.py): Kept summaries sample-based for the current scaffold and postponed typed extraction until reporting needs are clearer.
- [x] [**D06 - Smoke-Test Mode Split**](../scripts/smoke_test_adapters.py): Documented dry-run adapter discovery separately from the live smoke suite, with keyed APIs skipped when required env vars are absent.
- [x] [**D07 - CLI Result Listing**](../src/api_agent/cli.py): Added a result-history listing command for recent result IDs, source APIs, timestamps, and record counts.
- [x] [**D08 - Initial Git Baseline**](../.gitattributes): Committed the 66-file scaffold as the first commit on `master` after a green validation ladder, and pinned line endings so the baseline stays a usable diff reference.
- [x] [**D09 - Adapter Fixture Baseline**](../tests/test_adapters.py): Added mocked-HTTP tests for all five adapters covering record normalization, outgoing request details, limit handling, missing-field defaults, raw-payload caching, and unsupported-operation errors.
- [x] [**D10 - Category Taxonomy**](../config/api_categories.json): Replaced the free-text `category` field with a slug taxonomy in `config/api_categories.json`. The planner reads `query_hints` from it instead of a hardcoded dict, `validate_apis.py` fails on a category the taxonomy does not define, and the five seed entries moved to slugs.
- [x] [**A02 - MCP Restart Check**](development/commands.md): Confirmed the active Codex session exposes the five intended `api_agent` MCP tools: `search_api_catalog`, `plan_research`, `run_api_operation`, `run_research_plan`, and `summarize_results`.
- [x] [**A05 - Live No-Auth Smoke Run**](../scripts/smoke_test_adapters.py): Ran the live smoke suite. Open Library, Open-Meteo, World Bank, and Nominatim returned records with no warnings; REST Countries was skipped because `RESTCOUNTRIES_API_KEY` was unset.

## 🔌 Phase 2: Anchors, profiles and catalog quality (done 2026-08-31)

- [x] [**B01 - Adapter Expansion Batch 1**](development/architecture.md): Closed by the per-category anchor batches B08-B10. Every taxonomy category with a no-auth anchor candidate now has one: Frankfurter for `finance-markets`, SEC EDGAR for `business-patents`, and NVD for `cybersecurity-threat`.
- [x] [**B02 - World Bank Indicator Data**](../src/api_agent/adapters/worldbank.py): Added `get_indicator_values` for country/indicator data with optional date, `mrv`, `mrnev`, and limit handling; updated catalog allowlisting, fixture tests, and live smoke coverage.
- [x] [**B03 - Place-to-Weather Plan Execution**](../src/api_agent/executor.py): `run_research_plan` now geocodes place-name weather questions through Nominatim and chains the first returned coordinates into an Open-Meteo forecast, with mocked-HTTP regression coverage.
- [x] [**B04 - Catalog Quality Fields**](../config/api_registry.seed.json): Added `attribution`, `rate_limit_notes`, `freshness`, `commercial_use`, and `example_params` to `APIEntry`, populated all five seed entries, rejected `example_params` naming an unsupported operation, and made `validate_apis.py` report the gaps as advisory `missing_quality_fields`.
- [x] [**B05 - Research Profile Scoring**](../config/research_profiles.json): Profiles now drive planner scoring through `ResearchProfile` and `ProfileRegistry`: `prefer_statuses` and `avoid_statuses` replace the hardcoded status weights, `category_weights` re-rank relevant entries, and `security` and `market` modes were added. Exposed as `--profile` on `plan` and `research`, as a `profile` argument on the MCP tools, and as a new `profiles` CLI command.
- [x] [**B06 - MCP Contract Tests**](../tests/test_mcp_contract.py): Pinned the five MCP tool names, each tool's parameter names and defaults, and the response shapes of the tools that read local state. A recording stub stands in for `FastMCP` so the contract runs on every `pytest` instead of skipping in the interpreter that cannot import `fastmcp`.
- [x] [**B07 - Category Tags**](../src/api_agent/models.py): Added a `tags` list of taxonomy slugs to `APIEntry` for cross-cutting entries, wired tag filtering through `catalog.search`, `catalog search --tag`, and the MCP `search_api_catalog` tool, and made `validate_apis.py` fail on a tag no slug backs. Tags stayed out of planner scoring: a tag's `query_hints` pulled Frankfurter into "population by country".
- [x] [**B08 - Finance Anchor Adapter**](../src/api_agent/adapters/frankfurter.py): Landed Frankfurter (ECB reference rates) as the no-auth `finance-markets` anchor with a `get_rates` operation, fixture tests, a live smoke case, and the quality block filled. `--profile market` now selects a real source instead of returning an empty plan.
- [x] [**B09 - Business and Patents Anchor Adapter**](../src/api_agent/adapters/secedgar.py): Landed SEC EDGAR as the no-auth `business-patents` anchor with a `search_companies` operation that resolves a company name or ticker to a CIK, fixture tests, a live smoke case, and the quality block filled. Tagged `finance-markets`, so `--profile market` reaches it too.
- [x] [**B10 - Cybersecurity Anchor Adapter**](../src/api_agent/adapters/nvd.py): Landed NVD as the no-auth `cybersecurity-threat` anchor with a `search_cves` operation that takes a CVE ID or a keyword, fixture tests, a live smoke case, and the quality block filled. Passive lookup only, with the ID-ordering trap, the 120-day window cap, and the unkeyed rate limit recorded.

## 🧪 Phase 3: Coverage, CI and planner hardening (done 2026-09-16)

- [x] [**C01 - Catalog Refresh Review Queue**](../scripts/refresh_catalog.py): `refresh_catalog.py` now writes a reviewable `candidate_review_queue.json`, mapping each feed's free-text category onto a taxonomy slug via `FEED_CATEGORY_MAP` and flagging unmapped or stale mappings with `needs_category_review` instead of writing the feed's free-text label straight through.
- [x] [**C02 - Adapter Expansion Batch 2**](development/architecture.md): Added CISA KEV (`search_known_exploited`) as a second `cybersecurity-threat` adapter and Zippopotam.us (`lookup_postal_code`) as a second `geo-places` adapter, each with fixture tests, a live smoke case, and the quality block filled. Ten catalog entries now have adapters behind them, up from eight.
- [x] [**C03 - Citation Pack Export**](../src/api_agent/citations.py): Added `build_citation_pack`/`render_citation_pack_markdown` to `citations.py`, a `ResultStore.citation_pack` method that enriches sources with catalog attribution and commercial-use terms, and a `citations` CLI command exporting the pack as JSON (default) or Markdown, to stdout or a file. Kept off the MCP tool surface to stay within the five documented tools.
- [x] [**C04 - Keyed API Setup Flow**](../.env.example): Added `APIAdapter.require_env` so every keyed adapter fails with the same clear `MissingAPIKeyError` shape (adapter, variable, setup hint), moved REST Countries onto it, and rewrote `.env.example` with a per-variable setup note (what it unlocks, whether it's free, where to request it) for REST Countries plus the FRED, NASA, AirNow, GeoNames, Adzuna, and Shodan keys reserved for C08.
- [x] [**C05 - Persistent Query Log**](../src/api_agent/query_log.py): Added `QueryLog`, writing one row per `run_research_plan` invocation (query, profile, APIs actually executed, result IDs, timestamp) to `data/query_log/index.json`, separate from `ResultStore`'s envelope history and the raw payload cache. Wired into `Executor` (covering both the `research` CLI command and the MCP tool) and exposed as a new `queries` CLI command.
- [x] [**C06 - Typed Research Summaries**](development/architecture.md#result-summary-policy): Reviewed the current normalized shapes and kept summaries source-faithful: `sample_records` remains the contract. The same typed fields would mean different things across books, CVEs, rates, forecasts, and indicators, so they will be added only for a defined cross-source reporting use case with explicit semantics and missing-data rules.
- [x] [**C07 - Category Coverage Report**](../scripts/validate_apis.py): Added advisory per-category catalog and validated no-auth adapter lists, plus uncovered categories. Requires an implemented allowlisted operation; secondary tags do not mask primary-category gaps. The current `geo-places` adapters are both limited, so that category is reported.
- [x] [**C08 - Keyed Category Tiers**](development/commands.md#keyed-api-setup): Added FRED series metadata search and passive Shodan host lookup with catalog quality fields, shared missing-key handling, credential-free source URLs and errors, fixture tests, and conditional smoke cases. Both remain requires_key; live verification needs configured credentials.
- [x] [**C09 - Geography Anchor Adapter**](../src/api_agent/adapters/openmeteogeo.py): Landed Open-Meteo Geocoding as the no-auth `geo-places` anchor with a `search_places` operation, fixture tests, a live smoke case, and the quality block filled. Closes the last uncovered category. The catalog description deliberately omits the returned `country` and `population` fields, because enumerating them ranked a gazetteer into "population by country". Catalog text is still the ranking signal after C14; only the substring matching described here changed.
- [x] [**C10 - Continuous Integration**](../.github/workflows/ci.yml): Added a GitHub Actions workflow running lint, tests, registry validation, and smoke-case discovery on Python 3.11 and 3.13 for pushes to `main` and `mike_desktop` and for pull requests into `main`. Network-free by design: the live smoke suite stays manual so CI never depends on a third-party API being up. Verified the four steps in a clean checkout with a fresh venv, and confirmed the validation step exits non-zero on a broken catalog rather than passing silently. Fixed three pre-existing `ruff` findings (one `ISC004`, two `C408`) that newer rule defaults surface and that would have failed the first run.
- [x] [**C11 - Chain Through the Geo Anchor**](../src/api_agent/executor.py): Pointed `PLACE_LOOKUP_API` at Open-Meteo Geocoding and moved the coordinate field names beside it, since Nominatim returns `lat`/`lon` and the anchor returns `latitude`/`longitude`. Fixed the regression C09 introduced: a plan wide enough to select a second geocoder handed it the whole question as a place name, spending a call to return nothing. Sibling place-lookup sources are now suppressed up front when the chain runs, which is order-independent. The original chain test passed `max_sources=1`, which hid it; two regression tests now cover the wide plan and the suppression boundary.
- [x] [**C12 - Place Names Outside the Weather Path**](../src/api_agent/executor.py): Generalized the chain's existing stopword stripping instead of adding a second mechanism: `WEATHER_STOPWORDS` became `PLACE_QUERY_STOPWORDS` with geocoding filler added, and every place-lookup source now receives the extracted place name rather than the whole question. `coordinates for Seattle` returned nothing before and now resolves through both geocoders. Conjunctions that sit inside real place names are deliberately excluded, so `Isle of Man` survives; the empty-result fallback is kept and tested.
- [x] [**C13 - CI Trigger and Action Versions**](../.github/workflows/ci.yml): Dropped `mike_desktop` from the `push` trigger, since work reaches `main` through a pull request and every commit was running twice for the same result, and bumped `actions/checkout` to v5 and `actions/setup-python` to v6 to clear the Node 20 deprecation warning.
- [x] [**C14 - Whole-Word Planner Scoring**](../src/api_agent/planner.py): `_rank_candidates` scored `text.count(term)`, so `is` matched 11 of 13 entries through `c-is-akev` and a question's real terms decided nothing. Scoring now counts whole-word tokens; `is` and `what` match zero entries. Tokenizing on every non-alphanumeric run preserves recall, so `geo-places` and `search_places` still answer to "places" and `CVE-2024-3094` splits into searchable tokens instead of matching nothing. Measured across 32 queries before and after: 8 rankings changed, all of them improvements, including "what is the population of canada" moving from a vulnerability database to World Bank. The planned `STOPWORDS` expansion turned out to be unnecessary and was not added.
- [x] [**C15 - Spoken-Question Filler**](../src/api_agent/executor.py): Extended `PLACE_QUERY_STOPWORDS` with auxiliaries and pronouns after "is it going to rain in Seattle" stripped to "it going to Seattle" and matched no place. Words that commonly sit inside real place names stay out, so `Isle of Man` and `Sao Tome and Principe` are unaffected.

## 🧰 Phase 4: Portable skills (done 2026-09-21)

- [x] [**S01 - Portable Skill Bundle**](../skills/README.md): Added a root `skills/` directory with five vendor-neutral API-engineering skills (`public-api-evaluation`, `api-client-resilience`, `api-response-normalization`, `rate-limit-and-quota-management`, `api-integration-testing`) as plain `SKILL.md` files that install into any agent CLI. Kept separate from the repo-specific `api-agent-research` skill in `.claude/`, which is wired to this repo's registry and adapters. A weekly Windows scheduled task reviews and refreshes them across all five specialized workspaces.

## 🔎 Phase 5: Verification (done 2026-10-20)

- [x] **Live-verify the keyed adapters** — done 2026-10-20: both keys in `.env`. Shodan: `run shodan lookup_host` on 8.8.8.8 returned the stored host record on the free `oss` plan. FRED: `run fred search_series` for "federal funds rate" returned FEDFUNDS, DFF and FF (3 of 103,276), with the key kept out of the recorded `source_url`
- [x] **Improve catalog text for common verbs**: Whole-word scoring left a smaller version of the same problem: `lookup` appears in nine of thirteen entries, so "company cik lookup" still trails two unrelated sources behind the right one. This is catalog wording, not scoring: the fix is tightening `description` and `research_use_cases`, the way C09 did for `country` and `population`. — done 2026-10-19: reworded `description` and `research_use_cases` in `config/api_registry.seed.json` so `lookup` survives only in the `lookup_postal_code` and `lookup_host` operation names; "company cik lookup" now plans SEC EDGAR and Zippopotam.us instead of SEC EDGAR, CISA KEV and Frankfurter; regression test in `tests/test_planner.py`

## 🚦 Public release

- [x] CI green on push and PR: lint, tests, registry validation, smoke-case discovery — done 2026-09-16: C10, `.github/workflows/ci.yml`
- [x] Portable skills harvested into agent-skills — done 2026-09-22: the five `skills/` bundles are in `skills/domain/api/` of `ai-automation-tools/agent-skills`
- [x] `small` Full-history secret scan (gitleaks or equivalent) comes back clean; only variable names in `.env.example` — done 2026-10-20: the `Publish-OrgRepo.ps1 -Kind workspace -CheckOnly` gitleaks pass over every ref is clean; `.env.example` holds names only (supersedes PR #26, which predated the `docs/` move)
- [x] In real use: Three new adapters in real use: each added to the registry, passing `python scripts/validate_apis.py` and `python scripts/smoke_test_adapters.py`, with contract tests, and each used to answer one real question recorded in its PR. Replaced the `usage.py` daily-use gate on 2026-11-16 (owner's decision): an agent can produce and a reviewer can check this — progress 2026-11-16, 1 of 3: FIRST.org EPSS (`epss`, `get_epss_scores`), validated live, real question (exploit likelihood of CVE-2024-3094, the xz backdoor) recorded in its PR; progress 2026-11-30, 2 of 3: USGS Earthquake Catalog (`usgs_earthquakes`, `search_earthquakes`), validated live, real question (largest earthquakes of the last 30 days: M7.4 near Attu Station, Alaska, 2026-11-30, tsunami flag set) recorded in its PR; new `natural-hazards` category keeps it out of weather plans; done 2026-12-14, 3 of 3: OSV.dev (`osv`, `get_vulnerability`), validated live, real question (which jinja2 version fixes the sandbox breakout GHSA-q2x7-8rv6-6q7h, and its CVE alias: 3.1.5, CVE-2024-56326) recorded in its PR
- [x] `small` `LICENSE` at the root: Apache-2.0, the org's default for public tools (Agent-Chat, cronsole, edge-spectrum), with the README's licence line pointing at it — done 2026-10-20: `LICENSE` (Apache-2.0, same text as media-studio) and a licence badge in the README
- [x] `small` Ready for a stranger: the README's setup works from a fresh clone with only what it says to install; no doc points at Mike's local folders, private repos or scheduled jobs as if the reader had them (say what they are, or drop the line); `.env.example` holds names only; the README says the workspace also works with Codex, opencode and Antigravity and links [`docs/reference/OTHER-CLIS.md`](reference/OTHER-CLIS.md) for what each gets and which guardrails don't carry over — done 2026-10-26: README quick start passes from a fresh clone (185 tests); README gains an "Other agent CLIs" section linking OTHER-CLIS.md; SECURITY.md reports through the Security tab instead of "tell Mike"; AGENTS.md and OPEN-QUESTIONS.md say who Mike and the scheduled jobs are; `.env.example` holds names only
- [x] `small` Release dry run: `Publish-OrgRepo.ps1 -Name <repo> -Path <clone> -Kind workspace -CheckOnly` (the org's release gates: open PRs, commit emails, gitleaks over all history, local paths, CI) reports every gate but `roadmap` as `ok`; paste its output in the PR — done 2026-11-02: run at `26ef9e2` with no PR open; `prs`, `emails`, `secrets`, `paths`, `ci` all `ok`, `roadmap` failing only on the two open gates; output in the PR
- [x] Public release checklist (the org's `PUBLIC-RELEASE-CHECKLIST.md`) rows that apply to a workspace checked: A06 history scan, A07 claims, A08 licence, B04 repo controls, and C10 for the API terms each adapter's `commercial_use` field records; result in `docs/reports/<date>-release-checklist.md` — checked 2026-11-13: [`docs/reports/2026-11-13-release-checklist.md`](reports/2026-11-13-release-checklist.md); A06, A07, A08, C10 pass. Stays open until B04 is fully met: add `CODEOWNERS` and pin the CI actions by commit SHA — done 2026-12-28: both added; A06, A07, A08, B04 and C10 pass in [`docs/reports/2026-12-28-release-checklist.md`](reports/2026-12-28-release-checklist.md)

## After public release

Nothing below blocks go-live.

- [ ] **Cronsole template catalog**: publish the work a user would schedule as Cronsole templates (Registry v1, ids `api-agent-<job>`, one pack `api-agent`): the live adapter check (`python scripts/smoke_test_adapters.py`) and the catalog review queue (`python scripts/refresh_catalog.py`). Done when: a builder script modelled on edge-spectrum's `site/scripts/build-registry.mjs` writes deterministic LF bytes with a sha256 index, has a `--check` mode that CI runs, and the README links each template's gallery page (`https://cronsole.ai-automation-tools.dev/#/t/<id>`). Templates use only commands the repo has. Rule: the org's Cronsole catalog playbook (proposed by graduate 2026-12-31)
- [ ] **Serve the Cronsole catalog** 🔒 Needs owner: this workspace has no homepage host, so decide where `/registry/` is served. Done when: `/registry/index.json` is live with `Access-Control-Allow-Origin: *`, a daily *Registry drift* check confirms it and Cronsole's gallery lists it (proposed by graduate 2026-12-31)

### 🔭 Later

- [ ] **Reach 15 validated adapters**: Eleven validated no-auth adapters exist against a phase-1 target of 15. Depth inside existing categories, not new categories, is what is missing.
- [ ] **Measure test coverage**: 197 tests are collected but cover an unknown share of the package. `pytest-cov` is not installed, so there is no number to act on.
- [ ] **Exercise the MCP server against a real client**: `test_mcp_contract.py` records against a stub FastMCP. Nothing proves a real client can start `api_agent.server` and call the five tools; only the manual A02 check has.
- [ ] **Surface provider deprecation and rate-limit headers as envelope warnings**: Frankfurter V1 already sends RFC 9745 `Deprecation` headers and Open-Meteo 1.8.0 adds `X-RateLimit-*` headers, but adapters drop response headers, so `ResultEnvelope.warnings` never shows them. Source: https://github.com/lineofflight/frankfurter/releases, https://github.com/open-meteo/open-meteo/releases (proposed by upkeep 2026-11-03)
- [x] `small` Bump `actions/checkout` and `actions/setup-python` in `.github/workflows/ci.yml` to the agent-workspace-builder pins (`@v7`); CI green — done 2026-12-28: pinned by commit SHA at v7.0.1 and v7.1.0 as part of the B04 row above
- [ ] `small` **Identify the `openlibrary` adapter and record its limit**: it sends no identifying User-Agent, so it gets 1 request per second instead of 3, and its `rate_limit_notes` says no hard limit is documented. Take the contact email from `.env`, never a committed one. Source: https://openlibrary.org/developers/api (proposed by upkeep 2026-12-22)

---

<p align="center">
  <a href="README.md">← Docs home</a> ·
  <a href="CHANGELOG.md">Changelog →</a>
</p>
