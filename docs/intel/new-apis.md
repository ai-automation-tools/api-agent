# New API Candidates

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-11-24.
>
> Candidates only. Adding one of these to the registry means writing an adapter in `src/`,
> which is a separate job from this log.

## 2026-09-22: OSV.dev — Open Source Vulnerabilities

- **Category:** cybersecurity-threat
- **Auth:** none
- **Docs:** https://google.github.io/osv.dev/api/
- **Fit:** Looks up known vulnerabilities by package ecosystem (PyPI, npm, Go, Maven,
  Debian, etc.) plus version or commit hash, rather than by CVE ID. That's additive to the
  existing `nvd` and `cisakev` entries, not overlapping with them.
- **Risk notes:** No documented rate limit as of this run (could tighten later). No explicit
  terms-of-use or attribution requirement found on the fetched docs page — check Google's
  OSV terms before wiring execution.
- **Source:** https://google.github.io/osv.dev/api/ (retrieved 2026-09-22)

## 2026-09-22: EPSS — Exploit Prediction Scoring System (FIRST.org)

> Update 2026-11-24: now in the registry as `epss` (PR #52). The docs page states a limit of
> 1000 requests per minute; see `api-changes.md`.

- **Category:** cybersecurity-threat
- **Auth:** none
- **Docs:** https://api.first.org/epss/
- **Fit:** Returns predicted exploitation likelihood for a given CVE. Natural companion to
  `nvd` (CVSS severity) and `cisakev` (confirmed exploited) — CVSS + KEV + EPSS is the
  standard three-signal stack for vulnerability triage.
- **Risk notes:** The endpoint is explicitly labeled BETA by FIRST.org. A copyright notice
  is present, so attribution is likely expected in downstream output. Specific rate-limit
  numbers weren't visible on the fetched page; confirm before high-volume use.
- **Source:** https://api.first.org/epss/ (retrieved 2026-09-22)

## 2026-09-22: Crossref Data Citations API (beta)

- **Category:** books-media
- **Auth:** none (a `mailto` param is requested for Crossref's "polite pool")
- **Docs:** https://www.crossref.org/documentation/retrieve-metadata/data-citations/
- **Fit:** Finds what dataset(s) a scholarly work cites. Extends `books-media` beyond Open
  Library's book/edition metadata into publication-to-dataset citation links.
- **Risk notes:** Still in beta — it's the replacement for Crossref's Event Data service,
  which was retired 2026-04-23. Crossref said it would decide "later this year" whether to
  promote it to production, and that decision window is roughly now (September 2026). Rate
  limit is 3 concurrent requests / 3 req per second, enforced via response headers with 429
  on excess. If added, mark `candidate` status and re-check after Crossref's production
  decision lands.
- **Source:** https://www.crossref.org/documentation/retrieve-metadata/data-citations/,
  https://www.crossref.org/blog/strengthening-support-for-data-citations-and-saying-goodbye-to-event-data/
  (retrieved 2026-09-22)

## Re-checked 2026-10-20

- **EPSS** is still labeled BETA, no rate limit or terms on the `/epss` page
  (https://api.first.org/epss/, retrieved 2026-10-20).
- **Crossref Data Citations** is still beta, with no promotion date
  (https://www.crossref.org/documentation/retrieve-metadata/data-citations/, retrieved
  2026-10-20).

## Checked, not recorded

- **ECB Data Portal API** (`data-api.ecb.europa.eu`) — would fit `finance-markets` beyond
  Frankfurter's FX-only scope, but every direct fetch this run (docs page and the raw API
  endpoint) returned HTTP 503. Retry next sweep.
- **USPTO Open Data Portal** (patents) — consolidating PatentsView and related APIs, but as
  of 2026-06-18 it now requires a USPTO.gov sign-in, moving away from no-auth. Not
  recommended against this registry's no-auth preference.
- Geocoding services (LocationIQ, MapTiler, OpenCage, Kiprio), IMF's `data.imf.org`, and
  GLEIF/OpenCorporates identifier changes — all established or already covered, nothing new
  in the last 30 days that clears the bar.
