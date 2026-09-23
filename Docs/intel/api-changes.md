# API Changes

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-09-22.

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
