# API Changes

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-10-06.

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
