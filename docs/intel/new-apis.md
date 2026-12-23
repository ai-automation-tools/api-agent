# New API Candidates

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-12-22.
>
> Candidates only. Adding one of these to the registry means writing an adapter in `src/`,
> which is a separate job from this log.

## 2026-12-22: OPM Federal Workforce Data API

- **Category:** economics-development
- **Auth:** none
- **Docs:** https://data.opm.gov/get-data/api-access
- **Fit:** U.S. federal workforce employment, accessions and separations files, updated monthly
  (data as of October 2026). Adds U.S. government workforce data that `worldbank` does not have.
- **Risk notes:** It serves dataset files rather than a query API. The page lists a `429`
  quota/throttling response and a 25 MB request limit; no terms of use were checked.
- **Source:** https://data.opm.gov/get-data/api-access (retrieved 2026-12-22)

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
