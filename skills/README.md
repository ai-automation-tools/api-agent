<a id="skills-top"></a>

<h1 align="center">🧩 Portable Skills — API Agent</h1>

<p align="center">
  <em>Vendor-neutral skills for building against public and third-party APIs, packaged to install into any agent CLI that reads the Agent Skills format.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/skills-5-8B5CF6?style=for-the-badge" alt="5 skills">
  <img src="https://img.shields.io/badge/format-SKILL.md-2ea44f?style=for-the-badge" alt="Agent Skills format">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-API_Agent-6B7280?style=for-the-badge" alt="Back to API Agent"></a>
</p>

---

These are **portable** skills. Each is a self-contained `SKILL.md` — plain Markdown with a
name-and-description frontmatter, following the [Agent Skills spec](https://agentskills.io/specification.md) —
and none of them references this repository's code, so they work anywhere.

That is the difference from [`.claude/skills/`](../.claude/skills/), which holds
`api-agent-research`: that one is wired to this repo's registry, adapters, and CLI, and only makes
sense here. The skills below are the general craft of talking to somebody else's API, and they
carry over to any project.

## Installing them elsewhere

Copy a skill's folder into wherever your tool looks for skills, keeping the folder-name-equals-`name`
rule intact:

```bash
# Claude Code (project or user scope)
cp -r skills/api-client-resilience ~/.claude/skills/

# any other CLI that reads SKILL.md — point it at the folder the same way
```

The folder name must match the `name:` in the frontmatter, or the skill silently fails to load.

## The skills

| Skill | What it covers |
|:---|:---|
| [**🔎 public-api-evaluation**](public-api-evaluation/SKILL.md) | Vet an API before writing code against it — auth, limits, licensing, freshness, stability, and the seven questions that decide whether it is safe to depend on. |
| [**🛡️ api-client-resilience**](api-client-resilience/SKILL.md) | Clients that fail predictably instead of hanging: timeouts, retry-only-what's-retryable, backoff with jitter, circuit breaking, idempotency, terminating pagination. |
| [**🧬 api-response-normalization**](api-response-normalization/SKILL.md) | One envelope carrying its own provenance, so every value traces back to the source and timestamp that produced it, and citations fall out for free. |
| [**⏱️ rate-limit-and-quota-management**](rate-limit-and-quota-management/SKILL.md) | Staying inside limits on purpose — reading limit headers, a token bucket, budgeting a finite quota across callers, and catching silent throttling. |
| [**🧪 api-integration-testing**](api-integration-testing/SKILL.md) | Testing API code without hammering live services or passing against a fantasy — recorded fixtures, contract tests, an opt-in live suite, and error-path coverage. |

---

<p align="center">
  <a href="../README.md">← API Agent home</a> ·
  <a href="../Docs/README.md">Docs hub</a> ·
  <a href="../.claude/skills/api-agent-research/SKILL.md">The repo-specific skill</a>
</p>

<p align="right">(<a href="#skills-top">back to top</a>)</p>
