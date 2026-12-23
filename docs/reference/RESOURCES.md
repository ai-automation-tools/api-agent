# 🔗 Resources: public-API research and integration

> Curated starting points for agents and people finding, vetting and wiring public APIs into
> this agent's registry. Every link was opened on the date in its row. Kept current by the
> weekly upkeep run, which re-checks links, retires dead ones and adds what's new.
> Last updated: 2026-12-22.

**Source** says who stands behind a resource: `first-party` (the vendor, a standards body,
the maintainer's own repo) or `community`. Community repos listed here had commits within the
last year when verified.

## 📘 Official docs and standards

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [OpenAPI Specification (latest)](https://spec.openapis.org/oas/latest.html) | Reading or writing an API description; currently resolves to v3.2.1 | first-party | 2026-12-22 |
| [JSON Schema specification](https://json-schema.org/specification) | Validating response shapes and `example_params`; the draft an API's schema targets matters | first-party | 2026-12-22 |
| [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html) | Settling what a status code, method or header actually means before an adapter retries on it | first-party | 2026-12-22 |
| [RFC 9457: Problem Details for HTTP APIs](https://www.rfc-editor.org/rfc/rfc9457.html) | Parsing `application/problem+json` error bodies into envelope warnings | first-party | 2026-12-22 |
| [RateLimit header fields (IETF draft)](https://datatracker.ietf.org/doc/draft-ietf-httpapi-ratelimit-headers/) | Reading `RateLimit` / `RateLimit-Policy` headers; still a draft (-12), so expect vendor variants | first-party | 2026-12-22 |
| [RFC 9745: Deprecation header](https://www.rfc-editor.org/rfc/rfc9745.html) | Reading the `Deprecation` header Frankfurter V1 sends, and its `Link` to the successor | first-party | 2026-12-22 |
| [RFC 6585: status 429](https://www.rfc-editor.org/rfc/rfc6585.html) | What `429 Too Many Requests` and its optional `Retry-After` promise | first-party | 2026-12-22 |
| [OAuth 2.1 (IETF draft)](https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/) | The consolidated OAuth flow rules before wiring any keyed source that uses OAuth (draft -18) | first-party | 2026-12-22 |
| [OWASP API Security Top 10](https://api-security.owasp.org/) | Checking an adapter or MCP tool against the common API failure classes (SSRF, broken auth, unsafe consumption) | first-party | 2026-12-22 |

## 🌐 Registry APIs: their own docs and policies

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [Open-Meteo API docs](https://open-meteo.com/en/docs) | Parameters for the `openmeteo` adapter's forecast operations | first-party | 2026-12-22 |
| [Open-Meteo terms](https://open-meteo.com/en/terms) | Free tier is non-commercial, CC-BY 4.0, 10,000 calls a day per IP; check before a bulk run | first-party | 2026-12-22 |
| [NVD vulnerabilities API](https://nvd.nist.gov/developers/vulnerabilities) | CVE API 2.0 parameters for the `nvd` adapter | first-party | 2026-12-08 |
| [CISA KEV catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | The feed behind `cisakev`; formats and update cadence | first-party | 2026-12-08 |
| [SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | data.sec.gov submissions and XBRL endpoints for `secedgar`; no key, no CORS, automated access under SEC fair-access policy | first-party | 2026-11-24 |
| [World Bank developer information](https://datahelpdesk.worldbank.org/knowledgebase/topics/125589-developer-information) | Indicators API v2 query structure for `worldbank` | first-party | 2026-12-22 |
| [FRED API docs](https://fred.stlouisfed.org/docs/api/fred/) | Endpoints and key setup for `fred`; also describes a bulk-oriented API version 2 | first-party | 2026-11-24 |
| [Nominatim usage policy](https://operations.osmfoundation.org/policies/nominatim/) | Why `nominatim` is `limited`: at most one request a second, a real User-Agent (not a library default), bulk geocoding discouraged, cache results | first-party | 2026-12-22 |
| [Nominatim API overview](https://nominatim.org/release-docs/latest/api/Overview/) | Search and reverse endpoints and their parameters | first-party | 2026-12-22 |
| [Open Library APIs](https://openlibrary.org/developers/api) | Search and book endpoints for `openlibrary` | first-party | 2026-12-22 |
| [Frankfurter](https://frankfurter.dev/) | Exchange-rate endpoints for `frankfurter` | first-party | 2026-12-22 |
| [Shodan developer API](https://developer.shodan.io/api) | Host lookup for `shodan`; entitlement depends on the account plan | first-party | 2026-12-22 |
| [REST Countries](https://restcountries.com/) | Country data and token sign-up for `restcountries` | first-party | 2026-12-22 |
| [Zippopotam.us](https://www.zippopotam.us/) | Postal-code lookup for `zippopotam` and its country coverage | first-party | 2026-12-22 |

## 🛠️ Tools and CLIs

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [HTTPX](https://www.python-httpx.org/) | The HTTP client every adapter uses: timeouts, transports, and `MockTransport` for tests | first-party | 2026-12-22 |
| [HTTPie CLI docs](https://httpie.io/docs/cli) | Poking an endpoint by hand before writing its adapter | first-party | 2026-12-22 |
| [Bruno](https://www.usebruno.com/) | A Git-native API client; collections live as files beside the code | first-party | 2026-12-22 |
| [Schemathesis](https://schemathesis.readthedocs.io/en/stable/) | Property-based testing of an API against its OpenAPI spec, to find what the docs don't say | first-party | 2026-12-22 |
| [Prism](https://github.com/stoplightio/prism) | Mock server and validation proxy from an OpenAPI file; diff a live API against its spec | first-party | 2026-12-22 |
| [Spectral](https://github.com/stoplightio/spectral) | Linting an OpenAPI document before trusting it | first-party | 2026-12-22 |
| [VCR.py](https://github.com/kevin1024/vcrpy) | Recording real responses once as test cassettes, the alternative to hand-written fixtures | community | 2026-12-22 |

## 🔌 MCP servers and APIs

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [MCP specification (latest)](https://modelcontextprotocol.io/specification/latest) | The protocol `src/api_agent/server.py` speaks; currently resolves to the 2026-07-28 revision | first-party | 2026-12-22 |
| [FastMCP docs](https://gofastmcp.com/) | The framework behind the five-tool server (`[mcp]` extra) | first-party | 2026-12-22 |
| [Official MCP Registry](https://registry.modelcontextprotocol.io/) | Finding published MCP servers before proposing one as a roadmap item | first-party | 2026-12-22 |
| [MCP reference servers](https://github.com/modelcontextprotocol/servers) | Reference implementations, including the `memory` server in `.mcp.json` | first-party | 2026-12-22 |
| [public-apis](https://github.com/public-apis/public-apis) | The broad list of free APIs; the first stop when looking for a new registry candidate | community | 2026-12-22 |
| [APIs.guru](https://apis.guru/) | Directory of machine-readable OpenAPI definitions for public APIs | community | 2026-12-22 |
| [OSV API](https://google.github.io/osv.dev/api/) | Open-source vulnerability data; the docs for the `osv` adapter | first-party | 2026-12-22 |
| [FIRST EPSS API](https://api.first.org/epss/) | Exploit-probability scores per CVE; the docs for the `epss` adapter (still BETA, 1000 requests a minute) | first-party | 2026-12-22 |

## 🧩 Skills, agents and prompts

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [Agent Skills](https://agentskills.io/) | The open `SKILL.md` format the portable skills in `skills/` follow | first-party | 2026-12-22 |
| [anthropics/skills](https://github.com/anthropics/skills) | Published example skills to compare against before writing a new one | first-party | 2026-12-22 |

## 📚 Learning and community

| Resource | What it's for | Source | Verified |
|:---|:---|:---|:---|
| [Google API design guide](https://docs.cloud.google.com/apis/design) | Resource-oriented design reasoning when judging how well an API is built | first-party | 2026-12-22 |
| [Microsoft REST API guidelines](https://github.com/microsoft/api-guidelines) | Conventions for pagination, errors and versioning to compare a candidate API against | first-party | 2026-12-22 |

## 🪦 Retired

| Resource | Why it left | Date |
|:---|:---|:---|

---

<p align="center">
  <a href="../README.md">← Docs</a> ·
  <a href="CAPABILITIES.md">Capabilities</a> ·
  <a href="../intel/README.md">Intel</a>
</p>
