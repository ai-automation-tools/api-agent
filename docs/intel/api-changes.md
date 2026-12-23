# API Changes

> Maintained weekly by the Domain Intel routine. Newest first. Entries older than 90 days
> move to `archive/<yyyy-Qn>.md`. Last updated: 2026-12-22.

## 2026-12-22: openmeteo: server 1.9.0 to 1.10.1 tighten request errors

- **What:** `1.9.0` (2026-12-14) returns `400` for requests without coordinates, rejects start or
  end dates that do not exist in the month, fails incomplete forecast streams on data errors,
  removes ICON visibility and drops GeoSphere AROME Austria from `geosphere_seamless`. `1.10.0`
  (2026-12-22) changes the direct normal irradiance calculation; `1.10.1` the same day is a CI
  build fix. The notes name no auth or limit change.
- **Why it matters here:** The `openmeteo` adapter does not request visibility. Treat a `400` as a
  bad request to report, not to retry. Irradiance values may differ from earlier pulls. No
  registry field was changed.
- **Source:** https://github.com/open-meteo/open-meteo/releases (retrieved 2026-12-22)

## 2026-12-22: frankfurter: v2.7.0 adds providers and returns 422 in two V2 cases

- **What:** `v2.7.0` (2026-12-15) adds many central-bank, customs and crypto providers, returns
  `422` for `format=csv` (use the `.csv` suffix) and for a base the selected providers never
  quote (previously an empty list), and writes rates under 0.0001 as plain decimals. The notes
  announce no V1 sunset.
- **Why it matters here:** The adapter calls V1. A move to V2 should treat `422` as a request
  error, not as "no data". No registry field was changed.
- **Source:** https://github.com/lineofflight/frankfurter/releases (retrieved 2026-12-22)

## 2026-12-22: openlibrary: documented rate limits are 1 or 3 requests per second

- **What:** The developer page states 1 request per second for non-identified requests and 3 per
  second for requests whose User-Agent names the application and a contact email. It also asks
  clients to cache, not to spread requests across IPs and not to make bulk single-book calls.
  The page does not say when the limits were introduced.
- **Why it matters here:** The `openlibrary` adapter sends no identifying User-Agent, so pace it
  at 1 request per second. The registry still says "no documented hard limit";
  `rate_limit_notes` is outside this job's fields, so it is on the roadmap.
- **Source:** https://openlibrary.org/developers/api (retrieved 2026-12-22)

## 2026-12-22: checked, no change

- **nominatim:** `v5.3.3` (2026-10-14) is still the latest release
  (https://github.com/osm-search/Nominatim/releases, retrieved 2026-12-22).
- **restcountries:** no auth, limit or sunset change since the 2026-12-08 entry
  (https://restcountries.com/changelog, retrieved 2026-12-22).
- **nvd:** newest announcement is still 2026-08-26 (https://www.nist.gov/itl/nvd, retrieved
  2026-12-22).
- **docs_url reachability:** no 404s. `fred` (timeout), `cisakev` and `secedgar` (403) refused
  scripted requests, which is inconclusive; the CISA KEV JSON feed answered 200.

## 2026-12-08: restcountries: December changelog adds bot protection and an `Authorization` CORS header

- **What:** The REST Countries changelog's December 2026 entries add "protections to prevent
  abuse from bots and automated agents", and a CORS change: the preflight response now lists
  `Authorization` in `Access-Control-Allow-Headers`, ahead of browsers rejecting preflights
  that omit it. It also adds checks that hold back transient or incorrect upstream country
  data before it reaches the API. The page states no auth, limit or sunset change.
- **Why it matters here:** The adapter sends its bearer key from a server, so the CORS change
  doesn't affect it. The bot protection could return blocks to scripted clients; if a `403` or
  challenge page appears, report it as a warning and keep a real User-Agent. No registry field
  was changed.
- **Source:** https://restcountries.com/changelog (retrieved 2026-12-08)

## 2026-12-08: checked, no change

- **openmeteo** `1.8.0` (2026-11-03), **nominatim** `v5.3.3` (2026-10-14) and **frankfurter**
  `v2.6.1` (2026-10-02) are still the latest releases (`gh api repos/<owner>/<repo>/releases`,
  retrieved 2026-12-08).
- **nvd:** newest announcement is still 2026-08-26 (https://www.nist.gov/itl/nvd, retrieved
  2026-12-08).
- **docs_url reachability:** 13 of 15 registry `docs_url`s answered 200. `fred` (no response)
  and `secedgar` (403) are known to refuse scripted requests, so that is inconclusive, not a
  dead link. `epss` still answers 200 and its `cve` lookup returned 200.

## 2026-11-24: epss: registry docs_url returned 404; moved to the API docs page

- **What:** The `epss` entry's `docs_url` (`https://www.first.org/epss/api`) returns 404. The
  live reference is `https://api.first.org/epss/`: endpoint `https://api.first.org/data/v1/epss`,
  still labelled BETA, public endpoints limited to 1000 requests per minute with `429` and a
  temporary block on abuse, and a `cve` filter of up to 2000 characters of comma-separated IDs.
  `https://api.first.org/data/v1/epss?cve=CVE-2021-44228` answered 200. This run changed
  `docs_url` only.
- **Why it matters here:** Batch CVE lookups into one comma-separated `cve` call instead of
  looping, and keep the BETA flag in `risk_notes`. The 1000/min limit is not in the entry's
  notes; that is a separate hold-path edit for a person.
- **Source:** https://api.first.org/epss/ and https://api.first.org/ (retrieved 2026-11-24)

## 2026-11-24: checked, no change

- **openmeteo** `1.8.0` (2026-11-03), **nominatim** `v5.3.3` (2026-10-14) and **frankfurter**
  `v2.6.1` (2026-10-02) are still the latest releases (`gh api repos/<owner>/<repo>/releases`,
  retrieved 2026-11-24).
- **restcountries:** the changelog's newest entries are November 2026 performance and billing
  items (about 10% faster requests, invoice PDFs and email); no auth, limit or sunset change
  (https://restcountries.com/changelog, retrieved 2026-11-24).
- **nvd:** newest announcement is still 2026-08-26 (https://www.nist.gov/itl/nvd, retrieved
  2026-11-24).

## 2026-11-10: checked, no change

- **openmeteo:** `1.8.0` (2026-11-03) is still the latest release; **nominatim:** `v5.3.3`
  (2026-10-14) and **frankfurter:** `v2.6.1` (2026-10-02) likewise
  (`gh api repos/<owner>/<repo>/releases`, retrieved 2026-11-10).
- **restcountries:** newest changelog entry is still October's Nauru to Naoero rename
  (https://restcountries.com/changelog, retrieved 2026-11-10).
- **nvd:** newest announcement is still 2026-08-26 (https://www.nist.gov/itl/nvd, retrieved
  2026-11-10).

## 2026-11-03: openmeteo: server 1.8.0 adds `X-RateLimit-*` headers and quota rejection

- **What:** Open-Meteo `1.8.0` (2026-11-03) lists `X-RateLimit-*` response headers as a feature
  and rejects API requests once a quota is exceeded. It removes the GloFAS reader, makes date
  parameter errors return their message, and changes best-match model selection and the IFS
  saturation vapour pressure formula, so some output values can shift. `1.7.0` (2026-10-16)
  migrated ICON to v1 URLs, dropped Météo-France HD 15-minute precipitation and snow, and
  changed HRRR and NAM wind direction to true north. The release notes label nothing breaking,
  and name no change to auth. The notes describe the server software; the hosted free tier's
  limits are not stated there.
- **Why it matters here:** The `openmeteo` adapter should read `X-RateLimit-*` headers when
  present and treat an over-quota rejection as a warning in the `ResultEnvelope`, not an
  empty result. Wind-direction and best-match values may differ from earlier pulls. No
  registry field was changed.
- **Source:** https://github.com/open-meteo/open-meteo/releases (retrieved 2026-11-03)

## 2026-11-03: nominatim: 5.3.3 disables the debug view and tightens API validation

- **What:** Nominatim `5.3.3` (2026-10-14) turns the debug view off by default (re-enabled with
  `NOMINATIM_SERVE_DEBUG_OUTPUT=yes`), validates API parameters more strictly, escapes API
  output differently, restricts overlong query terms, and skips country searches when a country
  restriction is set. No migration is needed. This applies to self-hosted servers; the public
  instance's policy is unchanged in these notes.
- **Why it matters here:** Don't rely on `debug=1` output. Expect stricter rejection of odd
  input, and keep one request per second with a real User-Agent on the public instance. No
  registry field was changed.
- **Source:** https://github.com/osm-search/Nominatim/releases (retrieved 2026-11-03)

## 2026-11-03: checked, no change

- **frankfurter:** `v2.6.1` (2026-10-02) is still the latest release, no sunset date for V1
  (https://github.com/lineofflight/frankfurter/releases, retrieved 2026-11-03).
- **restcountries:** the changelog's newest entry is still the October Nauru to Naoero rename
  (https://restcountries.com/changelog, retrieved 2026-11-03).
- **nvd:** newest announcement is still 2026-08-26 (https://www.nist.gov/itl/nvd, retrieved
  2026-11-03).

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
