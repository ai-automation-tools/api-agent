# Release checklist: API Agent, 2026-12-28

Rows of the org's public release checklist that apply to a workspace repo, re-checked against
`8cfcebc` plus this change, and the repo's GitHub settings (read-only). Replaces the
[2026-11-13 check](2026-11-13-release-checklist.md). A snapshot, not a legal opinion. Rows
A01-A05, A09, A10, B01-B03, B05-B10 and C01-C09, C11-C15 do not apply to a repo with no site,
accounts, uploads, tracking or paid service; they reopen if it gains one.

| Row | Result | Evidence |
|:---|:---|:---|
| **A06** history scan | Pass | `gitleaks git --redact -v .` over full history: 104 commits, ~943 KB, no leaks. `.env.example` holds variable names only. CI reads no secrets. No built pages or source maps exist. |
| **A07** claims | Pass | Claims are the README's coverage table and `CAPABILITIES.md`. The README said 14 APIs and "five" workspaces; corrected to 16 and no count. "validated" covers 11 entries, and all 11 returned records with no warnings in a live smoke run today. `limited` and `requires_key` entries are labelled as such; the three keyed ones were skipped (no keys in this run). No performance, security or affiliation claims. |
| **A08** licence | Pass | `LICENSE` is Apache-2.0 and the README points at it. API data stays with its providers, whose terms are in each entry's `attribution` and `commercial_use`. |
| **B04** repo controls | Pass | Org rulesets on `main` block deletion and force-push and require a pull request. Default workflow token is `read`, and Actions cannot approve PRs. `ci.yml` sets `permissions: contents: read` and runs on `pull_request`, not `pull_request_target`. Actions are pinned by commit SHA. `.github/CODEOWNERS` names the maintainer; code-owner review is not required by the ruleset (single maintainer). |
| **C10** API terms | Pass, with cautions | `allowed` (9): CISA KEV, FIRST EPSS, Frankfurter, NVD, Open Library, OSV.dev, SEC EDGAR, USGS Earthquakes, World Bank. `restricted` (7): Open-Meteo and Open-Meteo Geocoding (free tier is non-commercial; CC BY 4.0), Nominatim (ODbL; public-instance usage policy), Zippopotam.us, FRED, REST Countries, Shodan (key terms). The repo is a free, non-commercial tool, so the restrictions hold; `attribution` is carried into `citations` output. Anyone running it commercially must read the `restricted` entries first. |

Not checked: counsel review, account-level integration scopes, DNS or hosting rows (this repo has
no site).
