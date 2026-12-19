<h1 align="center">⚙️ Operations</h1>

<p align="center">
  <em>How the maintainer's scheduled jobs work on this repo.</em>
</p>

<p align="center">
  <a href="../README.md"><img src="https://img.shields.io/badge/%E2%86%A9-Docs-6B7280?style=for-the-badge" alt="Back to Docs"></a>
</p>

---

How the maintainer's scheduled jobs work on this repo. They run on the maintainer's machine, not in the repo: a
fresh clone has neither, and nothing in the repo needs them to work.

## Scheduled jobs

Two jobs open PRs here. Neither merges.

| Job | Branch | May change |
|:---|:---|:---|
| Weekly roadmap | `roadmap/auto-*` | What the next `docs/ROADMAP.md` item needs (code, tests, registry, docs), plus CHANGELOG and the tick |
| Weekly upkeep | `workspace/refresh-*` | `docs/intel/`, `skills/`, `.claude/` skills and rules, `docs/reference/RESOURCES.md`, regenerated CAPABILITIES, new `🔭 Later` roadmap items |

Changes to `.claude/settings.json`, `.claude/hooks/`, `.mcp.json` and `config/api_registry.seed.json` are held for
a person, whichever job makes them. The registry is the execution allowlist, so a new or re-statused entry widens
what the agent can call. What a job may decide on its own is AGENTS.md's *Standing defaults*; questions for Mike go
in [`OPEN-QUESTIONS.md`](OPEN-QUESTIONS.md).

<p align="center"><a href="../README.md">← Docs hub</a></p>
