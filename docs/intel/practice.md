# API Spec & Practice Changes

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-12-22.

## 2026-12-22: OAuth 2.1 draft -18, still not an RFC

- **What:** `draft-ietf-oauth-v2-1-18` is dated 2026-12-11. Its history lists a restriction of
  access token values to the `token68` syntax and a reference to RFC 10027 on consent phishing.
  It expires 2027-06-14.
- **Why it matters here:** No registry adapter uses OAuth. Cite -18, and treat OAuth 2.1 as a
  draft.
- **Source:** https://www.ietf.org/archive/id/draft-ietf-oauth-v2-1-18.txt (retrieved 2026-12-22)

## 2026-12-22: RateLimit header draft -12 uses `RateLimit` and `RateLimit-Policy`

- **What:** `draft-ietf-httpapi-ratelimit-headers-12` (2026-11-20) defines two structured fields,
  for example `RateLimit: "default";a=50;w=30`, where `a` is the available quota and `w` the
  effective window. `RateLimit-Policy` carries the quota `q` and window `w`. When a response
  also has `Retry-After`, `Retry-After` takes precedence.
- **Why it matters here:** `RateLimit-Limit`, `-Remaining` and `-Reset` are older vendor or
  early-draft forms. Parse whichever the provider documents. The portable
  `rate-limit-and-quota-management` skill now says so.
- **Source:** https://www.ietf.org/archive/id/draft-ietf-httpapi-ratelimit-headers-12.txt
  (retrieved 2026-12-22)

## 2026-12-22: checked, no change

- **OpenAPI:** `3.2.1` (2026-09-10) is still the latest release
  (https://github.com/OAI/OpenAPI-Specification/releases, retrieved 2026-12-22).
- **OWASP API Security Top 10:** the site still shows the 2023 edition
  (https://api-security.owasp.org/, retrieved 2026-12-22).

## 2026-12-08: checked, no change

- **OAuth 2.1:** `-17` (2026-10-31) is still the newest revision, no RFC number
  (https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/, retrieved 2026-12-08).
- **OpenAPI:** `3.2.1` (2026-09-10) is still the latest release
  (https://github.com/OAI/OpenAPI-Specification/releases, retrieved 2026-12-08).
- **OWASP API Security Top 10:** the site still shows only the 2023 edition
  (https://api-security.owasp.org/, retrieved 2026-12-08).

## 2026-11-24: checked, no change

- **OAuth 2.1:** `-17` (2026-10-31) is still the newest revision, an Active Internet-Draft
  with no RFC number (https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/, retrieved
  2026-11-24).
- **OpenAPI:** `3.2.1` is still the latest release (https://github.com/OAI/OpenAPI-Specification/releases,
  retrieved 2026-11-24).
- **OWASP API Security Top 10:** still the 2023 edition, no new draft listed
  (https://api-security.owasp.org/, retrieved 2026-11-24).

## 2026-11-10: OAuth 2.1 draft -17 published, still not an RFC

- **What:** `draft-ietf-oauth-v2-1-17` is dated 2026-10-31, after -16 (2026-09-02). It is an
  Active Internet-Draft with no RFC number; it expires 2027-05-04.
- **Why it matters here:** No action. No registry adapter uses OAuth. Treat OAuth 2.1 as a
  draft if a candidate API needs it.
- **Source:** https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ (retrieved 2026-11-10)

## Checked, nothing notable

- **OpenAPI Specification** — `3.2.1` published 2026-09-10, but per its own release notes
  it's editorial-only corrections. The substantive `3.2.0` release shipped 2025-09-19,
  outside this run's window. (https://github.com/OAI/OpenAPI-Specification/releases/tag/3.2.1)
- **OWASP API Security Top 10** — still the 2023 edition; no new edition or draft found on
  the project's own site. (https://api-security.owasp.org/)
- **Major platform practice (Stripe/GitHub/Google/cloud)** — no confirmed, broadly-relevant
  auth/pagination/rate-limit shift found from a primary source in this window.
