# API Changes

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-10-20.

## 2026-10-20: restcountries: v5 edge limit, soft monthly cap, Nauru renamed to Naoero

- **What:** The REST Countries changelog records bearer-token auth on `/v5` endpoints (April
  2026), a soft monthly request cap with a grace period before `403` (April 2026), and edge
  rate limiting that returns `429` (June 2026). The changelog says the threshold is 20
  requests per second; the docs page says 20 requests per 10 seconds. Treat the lower rate as
  the limit. The free plan caps page size at 100. In October 2026 Nauru was renamed Naoero in
  `names.common`, `names.official` and `names.native`; the old names moved to
  `names.alternates`, country codes are unchanged. September 2026 added `descriptions.short`
  and `descriptions.long`. The changelog says nothing about a v3.1 sunset.
- **Why it matters here:** The registry entry (`requires_key`, bearer, `api.restcountries.com`)
  already matches. Match countries by code, not by common name, and expect `429` on bursts
  above the limit. Cite the `rc_live_demo` demo key only as sample data, not as research
  output. The edge limit is not yet in the entry's `rate_limit_notes`; that file is a hold
  path, so this run left it unchanged.
- **Source:** https://restcountries.com/changelog and https://restcountries.com/docs/countries
  (retrieved 2026-10-20)

## 2026-10-20: frankfurter: no release after v2.6.1

- **What:** `v2.6.1` (2026-10-02) is still the latest release; no breaking change, deprecation
  or V1 sunset is announced. Its upgrade notes ask self-hosters to run a full backfill and a
  blend rebuild.
- **Why it matters here:** Nothing to change. The 2026-09-22 `risk_notes` line stays accurate.
- **Source:** https://github.com/lineofflight/frankfurter/releases (retrieved 2026-10-20)

## 2026-10-13: frankfurter: v2.6.0/v2.6.1 tighten V2 validation, drop BCRP, relabel history

- **What:** `v2.6.0` (2026-09-30) removed Banco Central de Reserva del Perú (BCRP) as a data
  provider and fixed V2 behavior: 404 for trailing path segments, strict `YYYY-MM-DD` date
  validation, and validation of unsupported currency scopes. `v2.6.1` (2026-10-02) changed
  retired-currency names to CLDR names with year ranges instead of "(old)", and relabelled
  several historical series under successor currency codes. The release notes mark nothing as
  breaking or deprecated, and V1 still has no announced sunset date (see 2026-09-22).
- **Why it matters here:** These changes touch V2 only; the `frankfurter` adapter calls V1,
  so nothing breaks. When the adapter moves to V2, send strict ISO dates and no trailing
  slashes, and don't parse currency names. Historical rates for relabelled currencies can
  differ from earlier pulls. No registry field was changed.
- **Source:** https://github.com/lineofflight/frankfurter/releases (retrieved 2026-10-13)

## 2026-10-06: nvd: enrichment is now risk-prioritized; CVE pages and history feed changed

- **What:** NIST announced on 2026-04-15 that NVD enriches CVEs by priority: CISA KEV entries
  first (goal: one business day), then software used by the US federal government, then
  "critical software" under EO 14028. Other CVEs are listed with "Lowest Priority" status and
  may lack CPE/CVSS enrichment. On 2026-08-26 NVD changed the `/cvehistory` changelog to link
  to GitHub instead of embedding full affected-product JSON, and added affected lists and SSVC
  scores to CVE detail pages. Since 2026-06-17 records carry CISA SSVC and "affected" data.
- **Why it matters here:** Results from the `nvd` adapter can have empty enrichment fields for
  non-KEV CVEs. Treat missing CVSS/CPE as "not yet enriched", not "none", and prefer `cisakev`
  to confirm exploitation status. No registry field was changed.
- **Source:** https://www.nist.gov/itl/nvd (retrieved 2026-10-06)

## 2026-09-22: Frankfurter marks V1 responses as deprecated in favor of V2

- **What:** Frankfurter `v2.4.0` (released 2026-09-09) added RFC 9745 `Deprecation` and
  `Link` HTTP response headers to every V1 API response, pointing callers to V2. V1 still
  works and no sunset date has been announced. The follow-up `v2.5.0`/`v2.5.1` releases
  (2026-09-10) added new data providers and changed V2 range-query behavior: a live range
  computation that gets rate-limited now returns 503 with `Retry-After`, and single-provider
  cross-rate logic changed.
- **Why it matters here:** The `frankfurter` registry entry and its adapter call V1. Nothing
  breaks today, but plan a move to V2 before Frankfurter sets a sunset date. This run added
  a line to the entry's `risk_notes` recording the deprecation signal.
- **Source:** https://github.com/lineofflight/frankfurter/releases/tag/v2.4.0 (retrieved 2026-09-22)
