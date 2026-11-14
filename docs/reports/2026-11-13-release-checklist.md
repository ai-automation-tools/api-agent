# Release checklist: API Agent, 2026-11-13

Rows of the org's public release checklist that apply to a workspace repo, checked against
`origin/main` at `3c7af37` and the repo's GitHub settings (read-only). A snapshot, not a
legal opinion. Rows A01-A05, A09, A10, B01-B03, B05-B10 and C01-C09, C11-C15 do not apply to
a repo with no site, accounts, uploads, tracking or paid service; they reopen if it gains one.

| Row | Result | Evidence |
|:---|:---|:---|
| **A06** history scan | Pass | `gitleaks git --redact -v .` over full history: 71 commits, ~794 KB, no leaks. `.env.example` holds variable names only. No built pages, release files or source maps exist. |
| **A07** claims | Pass | Claims are the README's coverage table and `CAPABILITIES.md`. "validated" means exercised against the live API (8 entries, each with a live smoke case); `limited` and `requires_key` entries are labelled as such. No performance, security or affiliation claims. |
| **A08** licence | Pass | `LICENSE` is Apache-2.0 and the README points at it. No third-party code is vendored; API data stays with its providers, whose terms are in each entry's `attribution` and `commercial_use`. No NOTICE file needed. |
| **B04** repo controls | Partly met | Org rulesets "Default branch safety" and "Require a pull request" are active. Default workflow token is `read`, and Actions cannot approve PRs. `ci.yml` sets `permissions: contents: read`. Open: no `CODEOWNERS` (single maintainer, optional); actions pinned by tag (`checkout@v5`, `setup-python@v6`), not SHA; tracked by the Later item bumping them to `@v7`. |
| **C10** API terms | Pass, with cautions | Per `commercial_use`: `allowed` for CISA KEV, Frankfurter, NVD, Open Library, SEC EDGAR, World Bank. `restricted` for Open-Meteo, Open-Meteo Geocoding (free tier is non-commercial; CC BY 4.0 attribution), Nominatim (ODbL; public-instance usage policy), Zippopotam.us, FRED, REST Countries, Shodan (key terms). The repo is a free, non-commercial tool, so the restrictions hold; the `attribution` field is carried into `citations` output. Anyone running it commercially must read the `restricted` entries first. |

Not checked: counsel review, DNS or hosting rows (this repo has none).
