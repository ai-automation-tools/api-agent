# Security

## Reporting a problem

If you find a leaked key, an unsafe default, or a way to make the agent call something
outside its allowlist, report it privately through the repository's **Security** tab
(**Report a vulnerability**), not in a public issue.

## Guardrails in this repo

| Guardrail | Where | What it stops |
|:---|:---|:---|
| Registry allowlist | [`config/api_registry.seed.json`](config/api_registry.seed.json) and `config/api_registry.local.json` | Calls to any API or operation not listed in the catalog; each entry's `supported_operations` is the whole menu |
| Adapters only | [`src/api_agent/adapters/`](src/api_agent/adapters/) | Network access from anywhere else. Every external call goes through an adapter and returns a `ResultEnvelope` with its source URL and retrieval time |
| No generic HTTP tool | [`src/api_agent/server.py`](src/api_agent/server.py), [AGENTS.md](AGENTS.md#architecture-rules) | An `http_get(url=...)` style escape hatch. The MCP server exposes five tools, none of which takes a URL |
| Permission rules | [`.claude/settings.json`](.claude/settings.json) | Reading `.env` / `.env.*`, `rm -rf`, `git reset --hard`, `git push --force`, `git clean -fdx` (denied); installs, commits, pushes, merges, `curl` and `wget` (ask first). Edits are scoped to `src/`, `tests/`, `docs/`, `config/` and `scripts/` |
| Date hook | [`.claude/hooks/inject-date.ps1`](.claude/hooks/inject-date.ps1) | Advice anchored on the model's training cutoff. Fails open: it only adds the real date to context and never blocks a prompt |
| Held paths | the merge gate | Automated PRs that touch `.claude/settings.json`, `.claude/hooks/`, `.mcp.json` or the registry seed wait for a person |

## Secrets

Keyed sources (FRED, Shodan, REST Countries) read their key from the repo's gitignored
`.env`, loaded by `src/api_agent/adapters/base.py`; a variable already in the environment wins. [`.env.example`](.env.example) holds variable
names and where to get a value, nothing else. Never commit `.env*`, keys or tokens, and keep
sensitive payloads out of the raw cache (`make_envelope(..., raw_payload=...)`).

If a key is committed, rotate it at the provider first, then clean up; rewriting history
comes last.
