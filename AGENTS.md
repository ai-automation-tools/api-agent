# AGENTS.md

## Project Purpose

Build this repository as a registry-driven API research agent. Keep the tool surface small: catalog search, research planning, allowlisted adapter execution, plan execution, and result summarization.

Do not model this repo as an agent with dozens of unrelated raw API tools. The registry and adapters are the boundary.

## Branch workflow

**Work on `mike_desktop`. Never commit to `main`.**

| Step | What |
|:---|:---|
| 1 | Check the branch before the first commit — `git branch --show-current` must say `mike_desktop` |
| 2 | Commit there, then `git push origin mike_desktop` |
| 3 | `gh pr create --base main --head mike_desktop` |
| 4 | **Stop.** Mike (the maintainer) merges the PR. |

Never merge into `main` locally and push the result, and never force-push. If
`mike_desktop` has fallen behind, merge `origin/main` into it and push that — a PR is how
work reaches `main`, every time, including for a one-line fix.

`main` is the deploy branch and the reviewed state. `mike_desktop` is where work happens.
The two only meet on GitHub. CI runs on push, so a red `mike_desktop` is visible before the
PR is opened, not after.

## Architecture Rules

- Add new public APIs to `config/api_registry.seed.json` or `config/api_registry.local.json` before wiring execution.
- Execute external APIs only through adapters in `src/api_agent/adapters/`.
- Do not add a default arbitrary `http_get(url=...)` tool. Keep any generic HTTP fallback disabled unless the user explicitly asks for local development experimentation.
- Every adapter operation must produce a `ResultEnvelope` with `source_api`, `source_url`, `retrieved_at`, `query`, `records`, `warnings`, and optional `raw_ref`.
- Keep adapter operation names synchronized with each catalog entry's `supported_operations` list.
- Prefer no-auth, HTTPS, structured JSON APIs for phase-1 expansion.
- Mark catalog statuses explicitly: `candidate`, `validated`, `limited`, `requires_key`, or `disabled`.
- Never commit API keys. Add only variable names and setup notes to `.env.example`.

## Repository Map

| Path | Purpose |
|:---|:---|
| [**README.md**](README.md) | Project front door, quick start, current API coverage, and validation commands. |
| [**docs/**](docs/README.md) | User guide, development notes, architecture, commands, roadmap, changelog, intel, and the reference pages (capabilities, resources). |
| [**config/**](config/api_registry.seed.json) | API registry seed, local overrides, category taxonomy, and research profiles. |
| [**src/api_agent/**](src/api_agent/) | Catalog, planner, executor, normalization, citations, CLI, and MCP server. |
| [**src/api_agent/adapters/**](src/api_agent/adapters/) | API-specific allowlisted execution. |
| [**scripts/**](scripts/) | Catalog refresh, validation, smoke testing, and local skill helpers. |
| [**tests/**](tests/) | Focused tests for planner, catalog, and executor behavior. |

## Commands

Run from the repository root:

```powershell
python -m pip install -e ".[dev]"
pytest
python -m api_agent.cli catalog search "world bank gdp" --limit 5
python -m api_agent.cli plan "population by country"
python -m api_agent.cli run openlibrary search_books --params '{"q":"foundation isaac asimov","limit":3}'
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python -m ruff check .
```

If editable install is blocked in the local Python environment, run from source in PowerShell:

```powershell
$env:PYTHONPATH='src'
pytest
python -m api_agent.cli plan "population by country"
```

Use `python -m api_agent.cli --help` to inspect the Typer CLI. See [**docs/development/commands.md**](docs/development/commands.md) for the full command reference.

## Development Workflow

- Start with catalog metadata and tests before adding live network behavior.
- Keep planner heuristics deterministic and easy to inspect.
- Add one smoke-testable operation per new adapter before adding more operations.
- Cache raw payloads through `make_envelope(..., raw_payload=payload)` unless the payload is sensitive.
- If an API requires attribution, rate-limit handling, or commercial-use caution, capture it in `risk_notes`.
- Update README command examples when changing CLI behavior.
- Update `docs/README.md` when adding, renaming, or moving project docs.

## Validation Expectations

Before handing off code changes, run the narrowest useful checks and broaden them when shared behavior changes:

```powershell
pytest
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python -m ruff check .
```

For live adapter work, run `python scripts\smoke_test_adapters.py` when network access and required keys are available.

## Skills

One repo-local skill, at [`.claude/skills/api-agent-research/SKILL.md`](.claude/skills/api-agent-research/SKILL.md).
Use it for catalog, planner, adapter, executor, normalization, citation, smoke-test, and
MCP-tool-surface work here.

> [!NOTE]
> That file is the only copy. It used to exist in three places — `skills/`,
> `.agents/skills/`, and a mirrored doc under `docs/development/` — with a manual
> sync step written into this file, and the copies had already drifted apart by one
> planner-ranking rule. The duplicates were removed on 2026-09-17.

For README and documentation-tree work, use the user-scoped `repo-docs-builder` skill.
Keep links relative so GitHub and Obsidian both render the docs.

## Other agent CLIs

This workspace is built for Claude Code, and `scripts/gen-vendor-configs.py` generates what
it can for **Codex** (`.codex/`) and **Antigravity** (`.agents/`): the wired skills, MCP
servers, command rules and guard hooks.
**Not every guardrail carries over.** [`docs/reference/OTHER-CLIS.md`](docs/reference/OTHER-CLIS.md)
lists what doesn't, per CLI; read it before working here outside Claude Code. Codex loads
`.codex/` only after you trust the folder. To change any of it, edit `.claude/` or
`.mcp.json` and rerun the script; never edit the generated files.

## Capabilities

Every API, allowlisted operation, CLI command and MCP tool is in
[`docs/reference/CAPABILITIES.md`](docs/reference/CAPABILITIES.md), generated by
`scripts/gen_capabilities.py` from the registry and the CLI/MCP source. CI runs it with
`--check`, so regenerate it in the same commit as any registry, CLI or MCP change. Don't
restate its counts elsewhere; link to it.

- **Wired skill:** `api-agent-research` (above), for work inside this repo's boundary.
- **Portable skills:** five API-engineering skills in [`skills/`](skills/README.md) that install
  into any agent CLI.

## Resources and intel

- [`docs/intel/`](docs/intel/README.md) holds facts about the outside world for this
  workspace's domain, refreshed weekly: changes to registry APIs, candidate new APIs, and API
  spec/practice changes, each dated and sourced. Check it before giving version, deprecation,
  pricing, or platform advice about any API this repo touches.
- [`docs/reference/RESOURCES.md`](docs/reference/RESOURCES.md) is the curated list of API
  directories, specs, the registry APIs' own docs, tools and MCP material. Start there before
  searching the web.

## Automations

Two scheduled jobs open PRs here. Neither merges. Both are the maintainer's own runs on his
machine; a fresh clone has neither, and nothing in the repo needs them to work.

| Job | Branch | May change |
|:---|:---|:---|
| Weekly roadmap | `roadmap/auto-*` | What the next `docs/ROADMAP.md` item needs (code, tests, registry, docs), plus CHANGELOG and the tick |
| Weekly upkeep | `workspace/refresh-*` | `docs/intel/`, `skills/`, `.claude/` skills and rules, `docs/reference/RESOURCES.md`, regenerated CAPABILITIES, new `🔭 Later` roadmap items |

Changes to `.claude/settings.json`, `.claude/hooks/`, `.mcp.json` and
`config/api_registry.seed.json` are held for a person, whichever job makes them. The registry
is the execution allowlist, so a new or re-statused entry widens what the agent can call.

## Standing defaults

Decisions a scheduled job takes without asking. It records each as a proposal in
[`docs/operations/OPEN-QUESTIONS.md`](docs/operations/OPEN-QUESTIONS.md) with a `Proceeds`
date seven days out and applies it then unless Mike has answered no.

- **Visibility:** headed public (2026-10-20). When every item under `## 🚦 Public release` is ticked, the daily Agent Graduate job runs the org's release gates and asks Mike on a `release-approval` issue; only his approval flips it. No job ever changes visibility.
- **Real targets:** research questions answered from the registry's no-auth public APIs. Keyed APIs only once their key is in `.env`.
- **Third-party skills, MCP servers and tools:** evaluated in a write-up first, then adopted
  by proposal; never installed silently. A `.mcp.json` change still waits in its held PR.

**Only these wait for Mike's answer:** spending money; accounts, keys or credentials;
making anything public; real-world or outward actions (posting, emailing, publishing,
scanning or testing systems that aren't a sandbox); widening what an agent may do.
