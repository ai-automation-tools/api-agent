<a id="changelog-top"></a>

<h1 align="center">📋 API Agent Changelog</h1>

<p align="center">
  <em>What changed while the API Agent moved from architecture note to working MCP-backed scaffold.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/status-active-F59E0B?style=for-the-badge" alt="Active changelog">
  <img src="https://img.shields.io/badge/releases-local_history-8B5CF6?style=for-the-badge" alt="Local project history">
  <a href="README.md"><img src="https://img.shields.io/badge/↩-docs_hub-6B7280?style=for-the-badge" alt="Docs hub"></a>
</p>

---

## 2026-12-30

- *Public release:* the repository was made public and Dependabot version updates (`pip`, `github-actions`) were added.

## 2026-12-28 (roadmap)

- *Public release:* release-checklist gate closed. CI actions pinned by commit SHA (`checkout` v7.0.1, `setup-python` v7.1.0, which also closes the Later bump item), `.github/CODEOWNERS` added, and the README's API count corrected from 14 to 16. A06, A07, A08, B04 and C10 pass in [`reports/2026-12-28-release-checklist.md`](reports/2026-12-28-release-checklist.md).

## 2026-12-22

- *Upkeep:* weekly refresh. Intel records Open-Meteo 1.9.0 to 1.10.1, Frankfurter v2.7.0, Open Library's 1 or 3 requests-per-second limits, OAuth 2.1 -18, the RateLimit header draft -12 and an OPM API candidate; September entries archived. `rate-limit-and-quota-management` now covers the draft `RateLimit` fields and its token bucket rejects a request larger than its capacity. Resources: two RFCs added. One roadmap proposal.

## 2026-12-18

- *Docs:* docs sweep. `docs/operations/README.md` gets the folder header the other doc folders use; the `OPEN-QUESTIONS.md` link to AGENTS.md now points at *Automations and standing defaults*.

## 2026-12-16

- *Docs:* slimmer agent instructions. AGENTS.md 173 → 80 lines: *Commands* and *Validation Expectations* merged into one block, the *Repository Map* (README has it), the note about skill copies removed on 2026-09-17 and "update README examples" are gone; the job table moved to `docs/operations/README.md`. `scripts/gen-vendor-configs.py` re-vendored from agent-skills (#173), which writes a `.claude/rules` file with `paths:` as an Antigravity glob rule (this repo has no rules, so no output changed).

## 2026-12-14

- **2026-12-14: OSV.dev adapter** *(Phase 5, real-use gate, 3 of 3)*. `osv` / `get_vulnerability` returns one open-source advisory by ID (GHSA, PYSEC, RUSTSEC, Go, CVE): affected packages with fixed versions, CVE aliases, CVSS vectors and references. An unknown ID is a warning, not an error. Only the single-advisory GET is allowlisted; the package/version query is POST-only and stays unwired. Validated by a live run; the real-use gate is ticked.

## 2026-12-08

- *Upkeep:* weekly refresh. Intel records REST Countries' December bot protection and `Authorization` CORS header, plus no-change checks on releases, specs and docs links. Resources: 23 rows re-verified. No skill or wired-config changes; the rotation items (`api-response-normalization`, `api-agent-research`) needed nothing.

## 2026-12-04

- *Docs:* docs sweep. `docs/reference/README.md` is linked from the docs hub. The two FIRST EPSS links (root README, user guide) point at `https://api.first.org/epss/`, since `www.first.org/epss/api` returns 404. `docs/development/architecture.md` names Roundtable, not Agent-Chat.

## 2026-11-30

- **2026-11-30: USGS earthquake adapter** *(Phase 5, real-use gate, 2 of 3)*. `usgs_earthquakes` / `search_earthquakes` lists recent earthquakes at or above a magnitude, largest first (`min_magnitude`, `days` 1-365, `limit` capped at 100). Validated by a live run. New `natural-hazards` taxonomy category: filed under `weather-environment` it scored into every weather plan and displaced the place geocoder.

## 2026-11-30 (report fix)

- *Tests:* `test_nvd_does_not_suggest_a_window_the_caller_already_set` passed a fixed `published_since` of 2026-08-01, which fell outside NVD's 120-day cap on 2026-11-29 and turned `main` CI red with an extra clamp warning. It now uses a date 30 days back, like its neighbours.

## 2026-11-27

- **2026-11-27: no more CLAUDE.md.** Claude Code reads `AGENTS.md` directly, so the `@AGENTS.md` import is gone. `scripts/check-structure.py` now fails on a `CLAUDE.md` (agent-workspace-builder standard).

## 2026-11-24 (upkeep)

- *Intel:* the `epss` registry entry's `docs_url` returned 404; it now points at `https://api.first.org/epss/` (data field only). Re-checked registry API releases, OAuth 2.1 (-17), OpenAPI 3.2.1 and OWASP: no change.
- *Wired config:* `api-agent-research` now lists `ruff check` and the capabilities generator among its validation steps; capabilities and vendor copies regenerated.
- *Resources:* 17 rows re-verified, OAuth 2.1 and RateLimit draft revisions updated, EPSS row points at the adapter.
- *Scripts:* synced the shared scripts with agent-skills.

## 2026-11-16 (roadmap)

- *Public release (In real use, 1 of 3):* landed FIRST EPSS as a second no-auth `cybersecurity-threat` adapter, `get_epss_scores`, taking one or more comma-separated CVE IDs (validated against `CVE-YYYY-N`, at most 30) and returning the exploitation probability, percentile and score date as numbers. Fixture and mocked-HTTP tests, a live smoke case, the quality block filled; `validated` after a live run returned records. Real question: how likely is CVE-2024-3094 (the xz backdoor) to be exploited, recorded in the PR. The gate stays open until two more adapters land.

## 2026-11-16 (gate change)

- **2026-11-16: go-live gate changed** (owner's decision, org agents usefulness review). The *In daily use* gate (`usage.py --min-days 10`) is now *In real use*: three reviewed deliverables. `usage.py` counts only the owner's own sessions, which no job can produce, so the gate could never tick and Graduate skipped forever. `usage.py` stays as information.

## 2026-11-13 (roadmap)

- *Fix:* `QueryLog.record` mixed the entry count into the query id, since two identical records in the same clock tick overwrote each other and flaked `test_query_log_records_repeated_identical_queries_as_separate_entries` on Windows.
- *Public release:* checked the release-checklist rows. `docs/reports/2026-11-13-release-checklist.md` records A06 (gitleaks clean), A07, A08 and C10 as passing and B04 as partly met (no `CODEOWNERS`; actions pinned by tag), so the gate stays open until B04 is fully met (Mike, 2026-11-13).

## 2026-11-13 (docs sweep)

- *Docs:* added `docs/reference/README.md` as the index for the three reference pages, and gave `docs/intel/README.md` the section header and an up-link footer.

## 2026-11-11 (roadmap recheck)

- *Roadmap:* rechecked against the org's 2026-11 requirements. The intro names the roadmap routine and the upkeep job's scope instead of a weekday and time; the "In daily use" gate loses its `small` tag, since `usage.py` reads local logs and CI never runs it; a public-release-checklist gate (A06, A07, A08, B04, C10) and a Later item to bump the CI action pins to `@v7` were added.

## 2026-11-10 (weekly upkeep)

- *Intel:* OAuth 2.1 draft -17 recorded; no new releases for Open-Meteo, Nominatim, Frankfurter, REST Countries or NVD.
- *Skills and wired config:* rotation items (`api-response-normalization`, `api-agent-research`) matched the repo and needed nothing.

## 2026-11-03 (weekly upkeep)

- *Intel:* Open-Meteo 1.8.0 (`X-RateLimit-*` headers, quota rejection) and Nominatim 5.3.3 (debug view off by default) recorded; Frankfurter, REST Countries and NVD unchanged.
- *Skills:* `public-api-evaluation` now checks for `Deprecation`/`Sunset` headers; `api-response-normalization` (rotation) matched the repo and needed nothing.
- *Resources:* 39 rows re-verified; SEC EDGAR and FRED returned 403/no response to a script and kept their old date.
- *Roadmap:* one Later item proposed (surface provider headers as warnings).

## 2026-11-02 (release gate: dry run)

- *Public release:* **"Release dry run" ticked.** `Publish-OrgRepo.ps1 -Kind workspace -CheckOnly` at `26ef9e2` reports `prs`, `emails`, `secrets`, `paths` and `ci` as `ok`; only `roadmap` fails, on the two open gates (this one and "In daily use"). "In daily use" stays open: `usage.py --check --min-days 10` counts 1 active day of the 10 needed.

## 2026-10-27 (weekly upkeep)

- *Intel:* no new entries. Frankfurter (v2.6.1 still latest), REST Countries, NVD, CISA KEV, OpenAPI 3.2.1 and OAuth 2.1 draft -16 checked; nothing changed since 2026-10-20.
- *Skills:* `api-integration-testing` (rotation) gained a contract-test rule: assert only fields the provider always populates, from the 2026-10-06 NVD enrichment entry.

## 2026-10-26 (release gate: ready for a stranger)

- *Public release:* **"Ready for a stranger" ticked.** The README quick start (`venv`, `pip install -e ".[dev,mcp]"`, `pytest`) passes from a fresh clone with 185 tests. The README has a new *Other agent CLIs* section (Codex, opencode, Antigravity) linking `docs/reference/OTHER-CLIS.md`. `SECURITY.md` points reporters at the repo's private vulnerability report instead of "tell Mike directly"; `AGENTS.md` and `docs/operations/OPEN-QUESTIONS.md` now say Mike is the maintainer and the scheduled jobs are his own runs. `.env.example` checked: names only.

## 2026-10-24 (roadmap sweep)

- *Roadmap:* Phase 5 heading marked done (2026-10-20, both items ticked); the "now" badge points at Public release; the follow-up note no longer says FRED and Shodan still need live verification.

## 2026-10-20 (weekly upkeep)

- *Intel:* REST Countries v5 limits and the Nauru rename recorded; Frankfurter, EPSS and Crossref re-checked with no change.
- *Skills:* `api-client-resilience` now says throttling arrives as `503` + `Retry-After` (Frankfurter) or a quota `403` (REST Countries), not only `429`.

## 2026-10-20 (release gate: other CLIs)

- *Public release:* the "Ready for a stranger" gate now also requires the README to say the workspace works with Codex, Gemini CLI and Antigravity and to link `docs/reference/OTHER-CLIS.md`.

## 2026-10-20 (other agent CLIs)

- *Tooling:* `scripts/gen-vendor-configs.py` generates Codex (`.codex/`), Gemini CLI (`.gemini/`, `.geminiignore`) and Antigravity (`.agents/`) config from `.claude/` and `.mcp.json`: shared skills, MCP servers, command rules and guard hooks, with every guardrail that doesn't carry over listed in `docs/reference/OTHER-CLIS.md`. AGENTS.md points there; CI checks the generated files are current.

## 2026-10-20 (release prep)

- **Two Public release gates ticked.** Full-history secret scan clean (gitleaks over every ref, run by the release dry run) and an Apache-2.0 `LICENSE` with a README badge. `docs/development/commands.md` no longer names a local clone path (the release gates' `paths` check flagged it).

## 2026-10-20 (headed public)

- **2026-10-20: headed public.** The roadmap's go-live phase is now `## 🚦 Public release` above `## After public release`, with release-prep gates added (LICENSE, ready-for-a-stranger README, release dry run). The daily Agent Graduate job takes it public once they're all ticked and Mike approves the release issue. `AGENTS.md` *Standing defaults* updated.

## 2026-10-20 (FRED live-verified)

- **FRED adapter verified live; keyed adapters done.** With `FRED_API_KEY` in `.env`, `python -m api_agent.cli run fred search_series --params '{"q":"federal funds rate","limit":3}'` returned FEDFUNDS, DFF and FF (3 of 103,276 matches), and the envelope's `source_url` carries no key. The roadmap's live-verify item is ticked.

## 2026-10-20 (Shodan live-verified)

- **Shodan adapter verified live.** With `SHODAN_API_KEY` in `.env`, `python -m api_agent.cli run shodan lookup_host --params '{"ip":"8.8.8.8"}'` returned the stored host record (Google LLC, AS15169, ports 53 and 443) on Shodan's free `oss` plan, so host lookups don't need a paid plan. FRED remains unverified.

## 2026-10-20 (proceed unless vetoed)

- **2026-10-20: proceed unless vetoed.** Mike wants fewer asks. `🔒 Needs owner` now marks
  only money, credentials, going public, outward actions and permission changes; other
  judgment calls are proposals in `docs/operations/OPEN-QUESTIONS.md` that apply after
  seven days unless vetoed. AGENTS.md gains *Standing defaults*. The "Mike says it's in
  daily use" gate is now measured by `scripts/usage.py`.

## 2026-10-20 (secrets in .env)

- **2026-10-20: secrets in `.env`, names in `.env.example`** (the agent workspace standard,
  agent-skills #48). Real values live in a gitignored `.env`, not in shell profiles or user
  environment variables, so the workspace says what it needs wherever it's cloned.
  `scripts/envfile.py` loads it; the adapters load it through `require_env`'s module, and `check-structure.py` now enforces the rule.

## 2026-10-20 (agent workspace standard)

### Docs

| Area | Change |
|:---|:---|
| [**Docs folder**](README.md) | Renamed `Docs/` to `docs/`. Windows hid the difference, but every `Docs/` link was broken on GitHub's case-sensitive paths. Fixed in the root README, AGENTS.md, CLAUDE.md, the roadmap, `skills/README.md`, the `api-agent-research` skill and `.claude/settings.json` (the `Edit`/`Write` allow rules). |
| [**Capability reference**](reference/CAPABILITIES.md) | Moved `docs/CAPABILITIES.md` to `docs/reference/CAPABILITIES.md`, so the docs root holds only README, ROADMAP and CHANGELOG. [`scripts/gen_capabilities.py`](../scripts/gen_capabilities.py) now writes there and emits links one level deeper; the page was regenerated. |
| [**Resources**](reference/RESOURCES.md) | New: 40 curated resources for public-API research and integration (OpenAPI, JSON Schema, RFC 9457, the RateLimit and OAuth 2.1 drafts, each registry API's own docs and usage policy, HTTP tooling, MCP spec and FastMCP, API directories), every link opened and dated 2026-10-20. |
| [**Docs index**](README.md) | Added rows for RESOURCES, intel and AGENTS.md; CAPABILITIES row points at `reference/`. |
| [**AGENTS.md**](../AGENTS.md) | Added Capabilities, Resources and intel, and Automations sections. The "current domain intel" note moved here from CLAUDE.md, since it isn't Claude-specific. The Automations table names the `roadmap/auto-*` and `workspace/refresh-*` jobs and holds settings, hooks, `.mcp.json` and the registry seed for a person. |
| [**CLAUDE.md**](../AGENTS.md) | Now only the import comment and `@AGENTS.md`. |
| [**SECURITY.md**](../SECURITY.md) | New: how to report a problem, and the guardrails (registry allowlist, adapters only, no generic HTTP tool, permission rules, date hook, held paths, env-only keys). |

### Added

| Area | Change |
|:---|:---|
| [**Workspace checks**](../scripts/) | `check-structure.py`, `validate-skills.py` and `check-links.py` from the agent-workspace-builder skill. The repo keeps its own registry-driven `gen_capabilities.py`. |
| [**CI**](../.github/workflows/ci.yml) | Runs the three checks and their self-checks after the existing lint, test, catalog and capability steps; the workflow is now `permissions: contents: read`. |

## 2026-10-19 (catalog text for common verbs)

### Fixed

| Area | Change |
|:---|:---|
| [**Catalog**](../config/api_registry.seed.json) | *Phase 5: Verification.* Improve catalog text for common verbs: `lookup` sat in the prose of nine of thirteen entries, so "company cik lookup" planned SEC EDGAR, CISA KEV and Frankfurter. Rewrote eight `description` / `research_use_cases` strings to name the domain instead ("book metadata", "country profiles", "cve details by id", "company name to CIK"); the word now survives only in the `lookup_postal_code` and `lookup_host` operation names. The query now plans SEC EDGAR and Zippopotam.us. No scorer change. Regression test in [`tests/test_planner.py`](../tests/test_planner.py); [`CAPABILITIES.md`](reference/CAPABILITIES.md) regenerated. |

## 2026-10-19 (roadmap standard)

### Docs

| Area | Change |
|:---|:---|
| [**Roadmap**](ROADMAP.md) | Moved from `Docs/project/ROADMAP.md` to `Docs/ROADMAP.md` and onto the lab roadmap standard: every action a checkbox line, the Done table split into four dated phases by id series, Next as Phase 5, a Go-live gate phase, and Later under `## After go-live`. No items added or dropped apart from the go-live gates. This changelog moved beside it, and `Docs/project/` is gone. |

## 2026-10-04 (planner noise words)

### Fixed

| Area | Change |
|:---|:---|
| [**Planner**](../src/api_agent/planner.py) | `api`, `apis`, `data`, `info`, and `information` are now stopwords. "data" appears in four catalog descriptions, so `plan "microsoft company filings and market data" --profile market` ranked Open-Meteo and World Bank alongside SEC EDGAR and Frankfurter. Covered by a new planner test. |
| [**Commands**](development/commands.md#adapter-execution) | Added a note on `--params` quoting: the examples are written for PowerShell 7+, and Windows PowerShell 5.1 needs the inner quotes backslash-escaped. |

## 2026-09-21 (portable skills)

### Added

| Area | Change |
|:---|:---|
| [**`skills/`**](../skills/README.md) | A root-level, vendor-neutral set of five API-engineering skills — `public-api-evaluation`, `api-client-resilience`, `api-response-normalization`, `rate-limit-and-quota-management`, `api-integration-testing` — as plain `SKILL.md` files that install into any agent CLI. They are the general craft of building against someone else's API, deliberately separate from the repo-specific `api-agent-research` skill in `.claude/`, which is wired to this repo's registry and adapters. Catalogued in `skills/README.md` and linked from the repo README and docs hub. |
| **Weekly maintenance task** | A Windows scheduled task now reviews and refreshes the portable skills across all five specialized workspaces on a weekly cadence — see the automations inventory. |

## 2026-09-19 (capability reference)

### Added

| Area | Change |
|:---|:---|
| [**Capability reference**](reference/CAPABILITIES.md) | One page answering "what can I ask this for": every API and allowlisted operation with a copy-paste command line, the 10 CLI commands, and the 5 MCP tools. The answer was previously spread across the registry, `commands.md` and `server.py`, and no page listed the MCP tools at all. |
| [**`scripts/gen_capabilities.py`**](../scripts/gen_capabilities.py) | Builds that page from `config/api_registry.seed.json` plus an `ast` parse of `cli.py` and `server.py` -- no import, so it runs in CI where the `mcp` extra is not installed. A command or tool with no blurb, a keyed source with no named environment variable, or an unrecognized `auth` value each fail the script rather than producing a page that silently omits them. CI runs `--check`. |

## 2026-09-16 (planner scoring)

### Fixed

| Area | Change |
|:---|:---|
| [**Query content reaching the ranking**](../src/api_agent/planner.py) | `_rank_candidates` scored `text.count(term)`, which is substring matching. For `where is Isle of Man` the only term that scored was `is`, matching 11 of 13 entries through `cisakev` and the like, while `where` and `man` matched nothing. Scoring now counts whole-word tokens, and `is` and `what` match zero entries. |
| [**Spoken-question filler**](../src/api_agent/executor.py) | `is it going to rain in Seattle` stripped to `it going to Seattle` and matched no place, because `PLACE_QUERY_STOPWORDS` held prepositions but not auxiliaries or pronouns. Added them. Words that commonly sit inside real place names stay out, so `Isle of Man` and `Sao Tome and Principe` are unchanged. |

### Changed

| Area | Change |
|:---|:---|
| [**Tokenization**](../src/api_agent/planner.py) | Both the query and each entry's searchable text split on every non-alphanumeric run. This is what keeps recall under whole-word scoring: `geo-places` and `search_places` still answer to "places", and `CVE-2024-3094` splits into tokens instead of being one term that matched nothing. |

### Measured

Rankings were captured for 32 representative queries before and after the scoring
change. Eight changed, all of them improvements:

| Query | Before | After |
|:---|:---|:---|
| `what is the population of canada` | `cisakev, frankfurter, nvd` | `worldbank` |
| `is it going to rain` | `cisakev, nvd, openmeteo` | `openmeteo` |
| `CVE-2024-3094` | none | `nvd, cisakev` |
| `apple sec filings` | `secedgar, cisakev, nvd` | `secedgar` |
| `where is Isle of Man` | `cisakev, frankfurter, nvd` | none |

The empty plan for the last one is the honest answer: no catalog entry describes the
Isle of Man, and an empty plan beats ranking the catalog by an accident of spelling.
A `STOPWORDS` expansion was planned alongside this and turned out to be unnecessary
once scoring counted words, so it was not added.

### Known

Whole-word scoring leaves a smaller version of the same problem, in catalog wording
rather than in scoring: `lookup` appears in nine of thirteen entries, so
`company cik lookup` still trails two unrelated sources behind the right one. Tracked
on the roadmap as catalog text to tighten.

### Verified

`python -m pytest -q`: 183 passed, including five new planner tests pinning the
substring trap, content-word ranking, the empty plan for filler-only queries, compound
recall, and identifier splitting. `ruff check .`: clean. Live, `what is the population
of canada` returns World Bank records and `is it going to rain in Seattle` geocodes and
forecasts in two calls; both previously returned nothing useful.

---

## 2026-09-16 (place-name extraction)

### Fixed

| Area | Change |
|:---|:---|
| [**Direct geocoding questions**](../src/api_agent/executor.py) | `coordinates for Seattle` reached the gazetteer as that raw string and returned nothing, because only the weather chain stripped filler words. Place-lookup sources now receive the extracted place name wherever they are called from, so a direct question resolves through both geocoders. |

### Changed

| Area | Change |
|:---|:---|
| [**Stopword set**](../src/api_agent/executor.py) | `WEATHER_STOPWORDS` is now `PLACE_QUERY_STOPWORDS`, extended with geocoding filler. Generalizing the chain's existing helper rather than adding a second stripping mechanism, so both callers share one path. Conjunctions that commonly sit inside place names are deliberately absent, so `Isle of Man` and `Sao Tome and Principe` survive stripping. The ceiling is recorded in the source: this is a stopword list, not parsing, and `The Hague` still strips to `Hague`. |
| [**CI triggers and actions**](../.github/workflows/ci.yml) | Dropped `mike_desktop` from the `push` trigger, since work reaches `main` through a pull request and each commit was running the workflow twice for the same result. Bumped `actions/checkout` to v5 and `actions/setup-python` to v6, clearing the Node 20 deprecation warning. |

### Known

Planner ranking uses substring matching: `_rank_candidates` scores `text.count(term)`.
For `where is Isle of Man` the only scoring term is `is`, which matches 11 of 13 catalog
entries (`c-is-akev`), while `where` and `man` match nothing, so the query's content does
not affect the result. `is` is also missing from the planner's `STOPWORDS`. Found while
testing this change, unchanged by it, and tracked on the roadmap: a fix shifts every
ranking in the repo.

### Verified

`python -m pytest -q`: 177 passed. `ruff check .`: clean. Live, `coordinates for Seattle`
now returns records from both geocoders where it previously returned none; `weather in
Seattle` still makes exactly two calls; `books by isaac asimov` still reaches Open Library
with the full query untouched.

---

## 2026-09-16 (place-to-weather chain)

### Fixed

| Area | Change |
|:---|:---|
| [**Duplicate geocoding call**](../src/api_agent/executor.py) | A plan wide enough to select a second place-lookup source handed it the raw question as a place name. `run_research_plan("weather in Seattle")` spent a third call geocoding the literal string `"weather in Seattle"` and returned an empty envelope with a warning. Regression from the geocoding anchor landing earlier the same day. Sibling place-lookup sources are now suppressed before the loop starts when the chain will run, so the fix does not depend on the order the planner returns. |

### Changed

| Area | Change |
|:---|:---|
| [**Chain source**](../src/api_agent/executor.py) | `PLACE_LOOKUP_API` is Open-Meteo Geocoding rather than Nominatim, so the chain runs through the validated anchor instead of a `limited` source with a mandatory User-Agent and a 1 req/s cap. Coordinate field names moved next to the constant: Nominatim returns `lat`/`lon`, the anchor returns `latitude`/`longitude`, and the two swap together. |
| [**Chain tests**](../tests/test_executor.py) | The existing chain test passed `max_sources=1`, which is why it never caught the duplicate call. Retargeted it at the anchor and added two tests: one for a wide plan that must not re-geocode through a sibling, one pinning the suppression boundary so ordinary geocoding questions still reach those sources. |

### Known

A direct geocoding question such as `coordinates for Seattle` still reaches the
gazetteer as that raw string and finds nothing. Only the weather path strips filler
words, using a stopword list written for weather. Tracked on the roadmap; unchanged
by this work.

### Verified

`python -m pytest -q`: 173 passed. `ruff check .`: clean. Live, `weather in Seattle`
and `weather forecast in Paris tomorrow` each now make exactly two calls, geocode then
forecast, with no warnings.

---

## 2026-09-16 (CI and the geography anchor)

### Added

| Area | Change |
|:---|:---|
| [**CI workflow**](../.github/workflows/ci.yml) | GitHub Actions runs `ruff check`, `pytest`, `validate_apis.py`, and `smoke_test_adapters.py --dry-run` on Python 3.11 and 3.13, for pushes to `main` and `mike_desktop` and pull requests into `main`. Every step is network-free; the live smoke suite stays manual so a third-party outage cannot fail a pull request. |
| [**Open-Meteo Geocoding adapter**](../src/api_agent/adapters/openmeteogeo.py) | `search_places` resolves a place name to coordinates, administrative regions, and timezone. A no-match response is HTTP 200 with the `results` key absent, so it returns an empty result with a warning rather than raising. The bulky `postcodes` list is dropped from records and kept in the cached raw payload. Separate from `OpenMeteoAdapter` because geocoding lives on its own host and `base_url` is per-adapter. |
| [**Regression coverage**](../tests/test_adapters.py) | Added a recorded fixture and seven tests covering normalization, the dropped `postcodes` list, outgoing request parameters, country-code upper-casing, limit handling, the no-match path, and unknown-operation rejection. |

### Changed

| Area | Change |
|:---|:---|
| [**Catalog**](../config/api_registry.seed.json) | Thirteen entries now have adapters. Open-Meteo Geocoding is `validated` with the full quality block filled, and is the `geo-places` anchor; Nominatim and Zippopotam.us stay `limited`. |
| [**Coverage tests**](../tests/test_category_coverage.py) | `uncovered_categories` is now empty for the shipped catalog, so the two tests asserting a `geo-places` gap were updated to assert the anchor instead. |
| [**Lint**](../tests/) | Fixed three pre-existing `ruff` findings (one `ISC004` in `test_adapters.py`, two `C408` in `test_citations.py`) that newer rule defaults surface. They were red on `HEAD` and would have failed CI's first run. |

### Verified

`python -m pytest -q`: 171 passed. `ruff check .`: clean. `validate_apis.py`:
`uncovered_categories` is empty, `missing_adapters` is empty. The live smoke suite
returned records with no warnings for all eleven no-auth operations, including the
new `openmeteogeo search_places`; FRED, Shodan, and REST Countries were skipped for
unset keys. The four CI steps were run in a clean checkout with a fresh virtualenv
on pytest 9.1.1 and ruff 0.16.7, and `validate_apis.py` was confirmed to exit 1 on a
deliberately broken catalog category.

---

## 2026-09-08 (keyed category tiers)

### Added

| Area | Change |
|:---|:---|
| [**FRED adapter**](../src/api_agent/adapters/fred.py) | `search_series` returns a bounded page of series metadata using `FRED_API_KEY`. Includes normalization, empty-result and truncation warnings, and raw-payload caching. |
| [**Shodan adapter**](../src/api_agent/adapters/shodan.py) | `lookup_host` fetches compact existing IP observations using `SHODAN_API_KEY`. HTTP 404 returns an empty result. The adapter exposes no scan or submission operation. |
| [**Keyed HTTP handling**](../src/api_agent/adapters/base.py) | Query-string credentials are excluded from source URLs and displayed upstream errors. Redirects are disabled for keyed requests. |
| [**Regression coverage**](../tests/test_keyed_adapters.py) | Added fixtures and 26 tests for request shape, saved results, missing credentials, input validation, upstream failures, and planner opt-in. |

### Changed

| Area | Change |
|:---|:---|
| [**Catalog**](../config/api_registry.seed.json) | Twelve entries now have adapters. FRED and Shodan carry quality metadata and remain `requires_key`; existing no-auth profiles still exclude them. |
| [**Setup and commands**](development/commands.md#keyed-api-setup) | Documented process environment setup, direct calls, planner opt-in, and conditional smoke cases. `.env` is not loaded automatically. |
| [**Roadmap and docs**](ROADMAP.md) | Completed C08, reconciled the docs hub and project index, and recorded live-key verification, limited geography coverage, and the broader validated-adapter target as follow-up conditions. No named roadmap items remain. |

### Verified

`python -m pytest -q`: 164 passed. Ruff, registry validation, and smoke dry-run passed.
`FRED_API_KEY` and `SHODAN_API_KEY` were unset in this session, so live keyed calls
were not run. Catalog status remains `requires_key` until credentials are configured.

---

## 2026-09-08 (category coverage report)

### Added

| Area | Change |
|:---|:---|
| [**Category coverage**](../scripts/validate_apis.py) | Registry validation now reports `category_coverage.by_category` with catalog APIs and validated no-auth adapters, plus `uncovered_categories`. Coverage requires a registered adapter with an implemented allowlisted operation. Uses primary categories, matching planner hints; gaps are advisory and do not change the exit status. Both geography adapters are marked limited, so `geo-places` appears as uncovered. |
| [**Regression tests**](../tests/test_category_coverage.py) | Covers empty categories, secondary tags, non-validated statuses, keyed sources, absent adapters, missing or mismatched operations, and advisory command output. |

### Changed

| Area | Change |
|:---|:---|
| [**Roadmap**](ROADMAP.md) | Completed C07; C08 is the next item. |

---

## 2026-09-07 (typed-summary review)

### Decided

| Question | Call |
|:---|:---|
| [**C06 - Typed research summaries**](development/architecture.md#result-summary-policy) | Keep `ResultStore.summarize` source-faithful and retain `sample_records` as its only record-level summary shape. `title`, `metric`, `place`, and `date_range` do not have consistent semantics across the current book, CVE, market-rate, weather, geography, and indicator adapters. Add typed fields only when a reporting use case specifies their meaning, units, cardinality, and missing-data behavior for the participating sources. |

### Changed

| Area | Change |
|:---|:---|
| [**Roadmap**](ROADMAP.md) | Moved C06 from Later to Done; C07 is now the next actionable item. |

---

## 2026-09-04 (catalog review queue, second-adapter batch, citations, keyed setup, query log)

### Added

| Area | Change |
|:---|:---|
| [**Catalog refresh review queue**](../scripts/refresh_catalog.py) | `refresh_catalog.py` now maps each feed's free-text category onto a taxonomy slug via `FEED_CATEGORY_MAP`, flags an unmapped or stale mapping with `needs_category_review`, and writes a reviewable `data/catalog_cache/candidate_review_queue.json` instead of writing the feed's own label straight through. |
| [**CISA KEV adapter**](../src/api_agent/adapters/cisakev.py) | Added a second `cybersecurity-threat` adapter. `search_known_exploited` matches a CVE ID, vendor, product, or vulnerability-name keyword against the full KEV catalog (no server-side search) and returns remediation due dates and ransomware-use flags. |
| [**Zippopotam adapter**](../src/api_agent/adapters/zippopotam.py) | Added a second `geo-places` adapter. `lookup_postal_code` resolves a country's postal/ZIP code to place name, region, and coordinates, treating an upstream 404 as a normal no-match rather than an error. |
| [**Citation pack export**](../src/api_agent/citations.py) | Added `build_citation_pack` / `render_citation_pack_markdown`, a `ResultStore.citation_pack` method enriching sources with catalog attribution and commercial-use terms, and a `citations` CLI command exporting the pack as JSON or Markdown, to stdout or a file. Kept off the MCP tool surface to stay within the five documented tools. |
| [**Shared missing-key handling**](../src/api_agent/adapters/base.py) | Added `APIAdapter.require_env` and `MissingAPIKeyError` so every keyed adapter fails the same way: naming the adapter, the missing variable, a setup hint, and pointing at `.env.example`. |
| [**Persistent query log**](../src/api_agent/query_log.py) | Added `QueryLog`, writing one row per `run_research_plan` invocation (query, profile, APIs actually executed after any chain expansion, result IDs, timestamp) to `data/query_log/index.json`, separate from `ResultStore`'s envelope history and the raw payload cache. Wired into `Executor` and exposed as a new `queries` CLI command. |

### Changed

| Area | Change |
|:---|:---|
| [**REST Countries adapter**](../src/api_agent/adapters/restcountries.py) | Moved its missing-key check onto the shared `require_env` helper instead of an ad hoc `RuntimeError`. |
| [**Environment example**](../.env.example) | Rewrote with a per-variable setup note (what the key unlocks, whether it is free, where to request it) for `RESTCOUNTRIES_API_KEY` plus the FRED, NASA, AirNow, GeoNames, Adzuna, and Shodan keys reserved for the C08 keyed batch. |
| [**Catalog**](../config/api_registry.seed.json) | Added CISA KEV and Zippopotam.us entries with the full quality block filled; ten catalog entries now have adapters behind them, up from eight. |
| [**Documentation refresh**](README.md) | Updated the root README, user guide, architecture note, and command reference for the two new adapters, citation export, and the query log; added `data/query_log/` to `.gitignore`. |
| [**Roadmap**](ROADMAP.md) | Moved C01-C05 from Later to Done. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 127 tests. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 10 entries, no missing adapters, no unknown categories, no unknown tags, no unknown profile categories, and no missing quality fields. |
| [**Live runs**](../src/api_agent/cli.py) | `run cisakev search_known_exploited --params '{"q":"CVE-2021-44228"}'` returned the Log4j2 KEV record; `run zippopotam lookup_postal_code --params '{"country":"us","postal_code":"90210"}'` returned Beverly Hills, CA; `citations` exported a working JSON and Markdown pack from a live Frankfurter run; a missing `RESTCOUNTRIES_API_KEY` raised a `MissingAPIKeyError` naming the variable and the setup URL; `research "population by country"` logged `worldbank` and its result ID to `queries`. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-31 (cybersecurity anchor)

### Added

| Area | Change |
|:---|:---|
| [**NVD adapter**](../src/api_agent/adapters/nvd.py) | Added the first no-auth `cybersecurity-threat` adapter. `search_cves` takes one `q` that is either a CVE ID or a keyword, plus optional `limit` and `published_since`, and returns CVSS version, base score, severity, vector, CWE mappings, and reference URLs per record. |
| [**NVD catalog entry**](../config/api_registry.seed.json) | Registered NVD as `validated` with the quality block filled. `risk_notes` pin the category's hard boundary: this entry is passive lookup of published records and must never carry a scanning, submission, or exploitation operation. It also records that a CVSS score is not an exploitability signal. |
| [**NVD tests and smoke case**](../tests/test_adapters.py) | Added mocked-HTTP coverage for record normalization, CVSS v2 severity living beside `cvssData` rather than inside it, CVE-ID versus keyword routing, both ends of a published-date window, the 120-day clamp, both truncation warnings, the no-match warning, and unsupported operations, plus a live smoke case. |

### Changed

| Area | Change |
|:---|:---|
| [**Cybersecurity reachability**](../config/research_profiles.json) | `--profile security` now selects NVD. It was the last profile weighting a category with no catalog entry behind it, so it returned an empty plan. |
| [**Documentation refresh**](README.md) | Added NVD to the API coverage tables, the user guide's API list, and the command reference, including the ID-ordering trap and the window rules. |
| [**Roadmap**](ROADMAP.md) | Moved B10 to Done and closed B01, whose per-category anchor batches B08-B10 have all landed. Next is empty for the first time. |

### Decided

| Question | Call |
|:---|:---|
| [**NVD over CISA KEV or OSV**](../config/api_categories.json) | NVD. KEV is a static file with no query interface and OSV needs a POST body the shared `_get_json` helper does not send, so NVD is the only candidate offering a real GET search endpoint today. Its aggressive unkeyed rate limit is recorded rather than designed around. |
| [**Reporting NVD's result ordering**](../src/api_agent/adapters/nvd.py) | Warn instead of re-sorting. NVD returns keyword matches in CVE ID order, so the first page of "recent" results is the oldest. Sorting the page locally would only reorder the wrong rows, so a truncated response says so and points at `published_since`, and stops pointing at it once the caller has set one. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 94 tests, 10 of them new. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 8 entries, no missing adapters, no unknown categories, no unknown tags, no unknown profile categories, and no missing quality fields. |
| [**Live runs**](../src/api_agent/cli.py) | `run nvd search_cves --params '{"q":"CVE-2024-3094"}'` returned the xz backdoor record at CVSS 10.0 CRITICAL. The keyword form with `published_since` returned two July 2026 OpenSSL CVEs and the ID-order warning. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-31 (business and patents anchor)

### Added

| Area | Change |
|:---|:---|
| [**SEC EDGAR adapter**](../src/api_agent/adapters/secedgar.py) | Added the first no-auth `business-patents` adapter. `search_companies` takes a company name or ticker and returns the SEC CIK, the zero-padded form the other EDGAR endpoints key on, and the company's submissions URL. |
| [**SEC EDGAR catalog entry**](../config/api_registry.seed.json) | Registered SEC EDGAR as `validated` with the quality block filled, tagged `finance-markets`, and the caveats in `risk_notes`: U.S. registrants only, a contact `User-Agent` is mandatory, filings are as-reported and unaudited, and the ticker index is one 800 KB file with no server-side search. |
| [**SEC EDGAR tests and smoke case**](../tests/test_adapters.py) | Added mocked-HTTP coverage for exact-ticker ranking, title-prefix over substring, the required contact `User-Agent`, limit handling, the no-match warning, and unsupported operations, plus a live smoke case. |

### Changed

| Area | Change |
|:---|:---|
| [**Business-patents reachability**](../config/research_profiles.json) | `--profile market` now selects SEC EDGAR for company questions. The `business-patents` category had a taxonomy slug and profile weight but no catalog entry behind it. |
| [**Documentation refresh**](README.md) | Added SEC EDGAR to the API coverage tables, the user guide's API list, and the command reference, with the local-matching behavior written down. |
| [**Roadmap**](ROADMAP.md) | Moved B09 from Next to Done. |

### Decided

| Question | Call |
|:---|:---|
| [**Which business-patents anchor**](../config/api_categories.json) | SEC EDGAR, not a patent source. Every open patent API in the category's scope notes has since moved behind a key or OAuth: PatentsView requires an API key, EPO OPS requires OAuth, and the USPTO Open Data Portal requires a key. EDGAR is the only no-auth anchor the category can actually reach today. |
| [**One operation, not four**](../src/api_agent/adapters/secedgar.py) | Landed `search_companies` alone. Filings and company-facts operations need `data.sec.gov` rather than `www.sec.gov`, so they wait until a second host is worth the plumbing. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 84 tests, 6 of them new. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 7 entries, no missing adapters, no unknown categories, no unknown tags, no unknown profile categories, and no missing quality fields. |
| [**Live run**](../src/api_agent/cli.py) | `run secedgar search_companies --params '{"q":"Apple","limit":2}'` returned Apple Hospitality REIT and Apple Inc. with no warnings. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-31 (category tags)

### Added

| Area | Change |
|:---|:---|
| [**Entry tags**](../src/api_agent/models.py) | Added a `tags` list to `APIEntry` for entries that sit in one primary category but answer questions in another. Tags are taxonomy slugs, may not repeat the primary category, and may not repeat each other. |
| [**Tag filtering**](../src/api_agent/catalog.py) | `catalog.search` takes a case-insensitive `tag` filter, exposed as `catalog search --tag` on the CLI and as a `tag` parameter on the MCP `search_api_catalog` tool. Tags also join `searchable_text`. |
| [**Tag validation**](../scripts/validate_apis.py) | `validate_apis.py` reports `unknown_tags` and exits non-zero on a tag the taxonomy does not define, matching how it already treats `category`. |
| [**Tag tests**](../tests/test_tags.py) | Covered filtering, case-insensitivity, the tag filter not matching a primary category, the two rejection rules, shipped tags resolving against the taxonomy, and tags staying out of planner ranking. |

### Changed

| Area | Change |
|:---|:---|
| [**Seed tags**](../config/api_registry.seed.json) | Tagged the two cross-cutting entries: Frankfurter (`finance-markets`) with `economics-development`, and REST Countries (`economics-development`) with `geo-places`. |
| [**MCP contract**](../tests/test_mcp_contract.py) | Pinned the new `tag` parameter in `search_api_catalog`'s signature. |
| [**Documentation refresh**](README.md) | Documented tags as a filter-only dimension in the architecture note, added a `--tag` example to the README and command reference, and listed `tag` in the MCP tool surface. |
| [**Roadmap**](ROADMAP.md) | Moved B07 from Next to Done. |

### Decided

| Question | Call |
|:---|:---|
| [**Tags as a planner signal**](../src/api_agent/planner.py) | Rejected. Scoring a tag's `query_hints` at half weight made `population by country` select Frankfurter, because `country` is an `economics-development` hint. Tags are a filter dimension; primary category still drives ranking. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 78 tests, 8 of them new. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 6 entries, no missing adapters, no unknown categories, no unknown tags, and no unknown profile categories. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-26 (finance anchor and MCP contract)

### Added

| Area | Change |
|:---|:---|
| [**Frankfurter adapter**](../src/api_agent/adapters/frankfurter.py) | Added the first no-auth `finance-markets` adapter: `get_rates` returns ECB reference exchange rates for a base currency, with optional `symbols` and a `date` that becomes a path segment rather than a query filter. Records are one row per quote currency. |
| [**Frankfurter catalog entry**](../config/api_registry.seed.json) | Registered Frankfurter as `validated` with the quality block filled and ECB caveats in `risk_notes`: reference rates are not tradable prices, and non-working-day requests return the previous working day. |
| [**Frankfurter tests and smoke case**](../tests/test_adapters.py) | Added mocked-HTTP coverage for record normalization, uppercasing and joining symbols, date-in-path handling, omitted symbols, missing-symbol warnings, empty rate sets, and unsupported operations, plus a live smoke case. |
| [**MCP contract tests**](../tests/test_mcp_contract.py) | Pinned the five tool names, every tool's parameter names and defaults, and the response shapes of the tools that read local state. A recording stub stands in for `FastMCP` so the contract runs on every `pytest` rather than skipping in the interpreter that cannot import `fastmcp`. |

### Changed

| Area | Change |
|:---|:---|
| [**Market profile reachability**](../config/research_profiles.json) | `--profile market` now selects Frankfurter for exchange-rate questions. It returned an empty plan before, because the profile weighted a category with no catalog entries. |
| [**Documentation refresh**](README.md) | Added Frankfurter to the API coverage tables and command reference, and documented the MCP contract test in the architecture note. |
| [**Roadmap**](ROADMAP.md) | Moved B06 and B08 from Next to Done. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 70 tests. |
| [**Contract drift check**](../tests/test_mcp_contract.py) | Renaming the `plan_research` `profile` parameter failed 3 contract tests, confirming the guard bites. The change was reverted. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 6 entries, no missing adapters, no unknown categories, no unknown profile categories, and no missing quality fields. |
| [**Live smoke**](../scripts/smoke_test_adapters.py) | `python scripts\smoke_test_adapters.py` returned records with no warnings for Frankfurter, Open Library, Open-Meteo, World Bank, and Nominatim. REST Countries was skipped because `RESTCOUNTRIES_API_KEY` is unset. One earlier run aborted on an Open Library `ConnectTimeout`; the retry passed. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-26 (research profiles and catalog quality)

### Added

| Area | Change |
|:---|:---|
| [**Catalog quality fields**](../config/api_registry.seed.json) | Added `attribution`, `rate_limit_notes`, `freshness`, `commercial_use`, and `example_params` to `APIEntry`, and filled them in for all five seed entries. `example_params` must name an allowlisted operation, so runnable examples cannot drift away from `supported_operations`. |
| [**Research profiles as scoring input**](../config/research_profiles.json) | Added the `ResearchProfile` model and `ProfileRegistry` loader, and wired both into planner ranking. `prefer_statuses` and `avoid_statuses` replace the hardcoded status weights, and `category_weights` re-rank entries that already scored as relevant. |
| [**Security and market research modes**](../config/research_profiles.json) | Added a `security` profile weighted toward `cybersecurity-threat` and a `market` profile weighted toward `finance-markets` and `business-patents`. |
| [**Profile selection on the tool surface**](../src/api_agent/cli.py) | Added `--profile` to `plan` and `research`, a `profile` argument to the `plan_research` and `run_research_plan` MCP tools, and a `python -m api_agent.cli profiles` command that prints each mode's settings. |
| [**Profile and quality tests**](../tests/test_profiles.py) | Added coverage for profile loading, the default profile reproducing the previous status weights, category weights reordering equally relevant sources without resurrecting irrelevant ones, explicit arguments overriding profile settings, and seed-entry quality metadata. |

### Changed

| Area | Change |
|:---|:---|
| [**Registry validation**](../scripts/validate_apis.py) | Reports `profiles`, `unknown_profile_categories`, and advisory `missing_quality_fields`. A profile weighting a category the taxonomy does not define now fails the check; an unfilled quality field is reported, not failed. |
| [**Planner arguments**](../src/api_agent/planner.py) | `max_sources` and `require_no_auth` default to `None` and fall back to the active profile. Passing either explicitly still overrides it. |
| [**Command reference**](development/commands.md) | Corrected the documented `--require-no-auth false` example to `--no-require-no-auth`. It was always a flag pair, so the documented form was a parse error. |
| [**Documentation refresh**](README.md) | Updated the root README, user guide, architecture note, and command reference for the quality block and research profiles. |
| [**Roadmap**](ROADMAP.md) | Moved B04 and B05 from Next to Done. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q` passed: 52 tests. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 5 entries, no missing adapters, no unknown categories, no unknown profile categories, and no missing quality fields. |
| [**Adapter dry run**](../scripts/smoke_test_adapters.py) | `python scripts\smoke_test_adapters.py --dry-run` listed the registered smoke operations without live API calls. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-26

### Added

| Area | Change |
|:---|:---|
| [**Executor plan chaining**](../src/api_agent/executor.py) | Added a place-to-weather execution path for `run_research_plan`: when Open-Meteo is selected for a place-name weather query, the executor geocodes the place through Nominatim and feeds the first returned coordinates into the Open-Meteo forecast operation. |
| [**Executor regression test**](../tests/test_executor.py) | Added a mocked-HTTP test proving a Seattle weather question calls Nominatim with the extracted place name, then calls Open-Meteo with the returned latitude and longitude while persisting both envelopes. |

### Changed

| Area | Change |
|:---|:---|
| [**Documentation refresh**](README.md) | Updated the root README, docs hub, user guide, development index, project notes, architecture note, command reference, roadmap, changelog, and mirrored skill docs for the place-to-weather execution path. |
| [**Roadmap**](ROADMAP.md) | Moved B03 from Next to Done. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `python -m pytest -q -p no:cacheprovider --basetemp $env:TEMP\api-agent-pytest-b03-final` passed: 44 tests. |
| [**Registry validation**](../scripts/validate_apis.py) | `python scripts\validate_apis.py` reported 5 entries, no missing adapters, and no unknown categories. |
| [**Adapter dry run**](../scripts/smoke_test_adapters.py) | `python scripts\smoke_test_adapters.py --dry-run` listed the 6 registered smoke operations without live API calls. |
| [**Ruff**](../pyproject.toml) | `python -m ruff check .` passed. |

## 2026-08-18

### Added

| Area | Change |
|:---|:---|
| [**Result history**](../src/api_agent/result_store.py) | Added `ResultStore`, stable `result_id` generation, persisted envelope lookup, sample records, warning summaries, and citation output. |
| [**CLI summarization**](../src/api_agent/cli.py) | Added `python -m api_agent.cli summarize <result_id>` and included `result_id` in `run` and `research` output. |
| [**CLI result listing**](../src/api_agent/cli.py) | Added `python -m api_agent.cli results --limit 10` for recent result IDs, source APIs, timestamps, and record counts. |
| [**Docs tree**](README.md) | Grouped the docs into user guide, development, and project-note sections with folder indexes. |
| [**User guide**](user-guide/README.md) | Added a first-run guide for catalog search, planning, adapter execution, result history, and common setup problems. |
| [**MCP summarization**](../src/api_agent/server.py) | Replaced the placeholder `summarize_results` response with stored-result lookup and citation summaries. |
| [**MCP runtime**](development/commands.md) | Added a project-local `.venv` and wired Codex to run `api_agent.server` from that interpreter. |
| [**Result store test**](../tests/test_result_store.py) | Added coverage for saving an envelope, summarizing it, returning sample records, and reporting missing IDs. |
| [**Adapter fixture tests**](../tests/test_adapters.py) | Added mocked-HTTP coverage for all five adapters: record normalization, envelope fields, outgoing query params and headers, limit truncation, missing-field defaults, raw-payload caching, empty-result warnings, and unsupported-operation errors. |
| [**HTTP mock harness**](../tests/conftest.py) | Added a `mock_http` fixture that routes adapter traffic through `httpx.MockTransport` and records the requests, so adapter tests never touch the network. |
| [**Category taxonomy**](../config/api_categories.json) | Added seven slug-keyed research categories with display names, descriptions, `query_hints`, and `scope_notes`. `finance-markets`, `business-patents`, and `cybersecurity-threat` are declared with their no-auth anchor candidates recorded; `cybersecurity-threat` is scoped to passive lookup of published data only. |
| [**Category model**](../src/api_agent/models.py) | Added `CategoryEntry`, which rejects any `query_hint` that is not a single lowercase token, because planner scoring matches hints against whitespace-split query terms and could never match a multi-word hint. |
| [**Taxonomy loader**](../src/api_agent/catalog.py) | Added `CategoryTaxonomy` with `hints_for`, duplicate-id rejection, and `unknown_categories` for validation. |
| [**Category tests**](../tests/test_categories.py) | Added coverage for taxonomy membership, duplicate ids, hint token rules, and a regression test proving a category hint alone can still select a source. |
| [**Recorded payloads**](../tests/fixtures/) | Added trimmed response fixtures for Open Library, Nominatim, Open-Meteo, World Bank, and REST Countries. |
| [**Registry sync test**](../tests/test_adapters.py) | Added a check that every adapter's operation names match its catalog entry's `supported_operations`. |
| [**Git baseline**](../.gitattributes) | Committed the scaffold as the repository's first commit (66 files) so adapter work has a clean comparison point. |
| [**Line-ending policy**](../.gitattributes) | Added `.gitattributes` pinning `eol=lf` (CRLF for `*.ps1`) so the machine-global `core.autocrlf=true` cannot turn the baseline into a whole-repo phantom diff. |
| [**Shared agent instructions**](../AGENTS.md) | Replaced the prose pointer in `CLAUDE.md` with an `@AGENTS.md` import so Claude Code actually loads the rules Codex reads, with a stripped HTML comment explaining why the bare import form is required. |
| [**Git environment notes**](development/commands.md) | Documented the cross-account `safe.directory` requirement, the `.gitattributes` line-ending policy, and the sandbox-owned cache recovery steps in the command reference. |
| [**Troubleshooting rows**](user-guide/README.md) | Added user-guide entries for `detected dubious ownership`, pytest `WinError 5` cache permissions, and a whole-repo phantom diff. |
| [**World Bank values operation**](../src/api_agent/adapters/worldbank.py) | Added `get_indicator_values` for country and country-group indicator data after an indicator code is known. It supports `date`, `mrv`, `mrnev`, and local `limit` truncation. |
| [**World Bank values fixture**](../tests/fixtures/worldbank_indicator_values.json) | Added a trimmed response fixture for the new indicator-values operation. |

### Changed

| Area | Change |
|:---|:---|
| [**Dependency metadata**](../pyproject.toml) | Raised the MCP extra to `fastmcp>=3.4.7` so fresh installs avoid the older FastMCP/Pydantic import failure. |
| [**Executor**](../src/api_agent/executor.py) | Persisted every successful adapter envelope after allowlisted execution. |
| [**Adapters**](../src/api_agent/adapters/) | Annotated adapter class configuration as `ClassVar` so the stricter venv Ruff baseline stays clean. |
| [**Models**](../src/api_agent/models.py) | Switched UTC timestamp defaults to `datetime.UTC` after Ruff auto-fix. |
| [**Planner**](../src/api_agent/planner.py) | Replaced the hardcoded `CATEGORY_HINTS` dict with hints read from the taxonomy. A category whose display string drifted by one character used to lose its scoring boost silently. |
| [**Registry**](../config/api_registry.seed.json) | Migrated the five seed entries to category slugs. REST Countries moved from geography to `economics-development`, which matches its country-profile use cases. |
| [**Registry validation**](../scripts/validate_apis.py) | Fails on any catalog entry whose category is not defined in the taxonomy, and reports the known category list. |
| [**Docs**](README.md) | Documented result history, MCP setup, and the venv-backed command path. |
| [**World Bank adapter**](../src/api_agent/adapters/worldbank.py) | Kept `search_indicators` as the default operation while adding the explicit values fetch path. |
| [**Smoke suite**](../scripts/smoke_test_adapters.py) | Added a live no-auth check for `worldbank.get_indicator_values`. |
| [**User-facing docs**](README.md) | Updated the root README, user guide, and command reference with the new World Bank values command. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | `.venv\Scripts\python.exe -m pytest` passed with 8 tests. |
| [**Adapter fixture ladder**](../tests/test_adapters.py) | After the adapter fixtures landed: `pytest` 32 passed, `validate_apis.py` 5 entries with 0 missing adapters, `smoke_test_adapters.py --dry-run` 5 operations discovered, `ruff check .` clean. |
| [**Taxonomy enforcement**](../scripts/validate_apis.py) | Confirmed by reintroducing the drift: reverting one entry to `Economics / finance` made `validate_apis.py` exit 1 and failed two tests, including the one showing that entry is no longer selected for `income`. |
| [**Registry validation**](../scripts/validate_apis.py) | Five catalog entries validated with no missing adapters. |
| [**Adapter dry run**](../scripts/smoke_test_adapters.py) | All registered smoke cases were discovered without live API calls. |
| [**Ruff**](../pyproject.toml) | `.venv\Scripts\python.exe -m ruff check .` passed. |
| [**MCP import**](../src/api_agent/server.py) | `create_mcp_server()` constructed a `FastMCP` server from the project venv. |
| [**Live CLI smoke**](../src/api_agent/cli.py) | Open Library returned `openlibrary_674ef53ff4438e50`, and `summarize` found it with one record and a citation. |
| [**Pre-baseline ladder**](../tests/) | Before the first commit: `pytest` 10 passed, `validate_apis.py` 5 entries with 0 missing adapters, `smoke_test_adapters.py --dry-run` 5 operations discovered, `ruff check .` clean. |
| [**Baseline contents**](../.gitignore) | Confirmed no secrets, caches, `.venv`, or `settings.local.json` entered the commit, and that runtime data directories are recreated on demand. |
| [**Cache permissions cleared**](development/commands.md) | After removing the sandbox-owned caches, plain `pytest` passed 10 of 10 with no `--basetemp` override. |
| [**MCP restart check**](development/commands.md#mcp-setup) | The active Codex session exposed the five intended `api_agent` tools. The already-running MCP process still needs a Codex restart to load `get_indicator_values`. |
| [**B02 validation ladder**](../tests/) | After adding World Bank values: `pytest` 43 passed, `validate_apis.py` reported no missing adapters, dry-run smoke listed 6 operations, `ruff check .` passed, and live smoke returned one record for the new operation with no warnings. |

## 2026-08-17

### Added

| Area | Change |
|:---|:---|
| [**Architecture note**](development/architecture.md) | Captured the registry-first design, adapter boundary, result envelope shape, MCP tool surface, and phased implementation plan. |
| [**Project instructions**](../AGENTS.md) | Added repo rules for registry updates, allowlisted adapter execution, envelope fields, status labels, secrets, and validation. |
| [**API registry**](../config/api_registry.seed.json) | Seeded five curated APIs: Open Library, REST Countries, Open-Meteo, World Bank, and Nominatim. |
| [**Research profiles**](../config/research_profiles.json) | Added profile metadata for no-auth-first research and broader candidate exploration. |
| [**Catalog loader**](../src/api_agent/catalog.py) | Added seed/local registry loading, entry lookup, status counts, and metadata search. |
| [**Planner**](../src/api_agent/planner.py) | Added deterministic source ranking with stopword handling, category hints, auth preference, and status weights. |
| [**Executor**](../src/api_agent/executor.py) | Added allowlisted operation dispatch and disabled-API rejection. |
| [**Normalizer**](../src/api_agent/normalizer.py) | Added `make_envelope` and raw payload caching under `data/result_cache/`. |
| [**Citations**](../src/api_agent/citations.py) | Added citation line generation from result envelopes. |
| [**Adapters**](../src/api_agent/adapters/) | Added API-specific adapters for Open Library, REST Countries, Open-Meteo, World Bank, and Nominatim. |
| [**CLI**](../src/api_agent/cli.py) | Added catalog status/search, research planning, direct adapter runs, and plan execution. |
| [**MCP server**](../src/api_agent/server.py) | Added the five-tool FastMCP surface: catalog search, planning, operation execution, plan execution, and result summarization. |
| [**Scripts**](../scripts/) | Added catalog refresh, registry validation, adapter smoke testing, and local skill helper scripts. |
| [**Tests**](../tests/) | Added focused tests for catalog loading, planner behavior, and executor allowlist enforcement. |
| [**Docs hub**](README.md) | Added the docs index, command reference, and repo-local skill specification. |
| [**Root README**](README.md) | Added the project front door, API coverage table, architecture shape, setup commands, and validation notes. |
| [**Environment example**](../.env.example) | Documented optional API key variable names without committing secrets. |
| [**Git ignore rules**](../.gitignore) | Ignored virtualenvs, Python caches, local env files, runtime result caches, and temp output. |
| [**Git repository**](README.md) | Initialized the local Git repository for the project workspace. |

### Verified

| Check | Result |
|:---|:---|
| [**Pytest**](../tests/) | Initial scaffold test suite passed. |
| [**Registry validation**](../scripts/validate_apis.py) | Registry entries matched registered adapters. |
| [**Adapter dry run**](../scripts/smoke_test_adapters.py) | Smoke cases resolved without live API calls. |
| [**Ruff**](../pyproject.toml) | Linting passed on the project code. |

<p align="right">(<a href="#changelog-top">back to top</a>)</p>

---

<p align="center">
  <a href="README.md">← Docs hub</a> ·
  <a href="ROADMAP.md">Roadmap</a> ·
  <a href="../README.md">Repository home</a>
</p>
