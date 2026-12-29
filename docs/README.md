<a id="docs-top"></a>

<h1 align="center">📚 API Agent Docs</h1>

<p align="center">
  <em>Guides, development notes, and project history for the registry-driven API research agent.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/audience-users_and_builders-8B5CF6?style=for-the-badge" alt="Users and builders">
  <img src="https://img.shields.io/badge/sections-4-2ea44f?style=for-the-badge" alt="Four documentation sections">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-repository_root-6B7280?style=for-the-badge" alt="Repository root"></a>
</p>

---

## 📍 Start Here

| Section | What to read there |
|:---|:---|
| [**📋 reference/CAPABILITIES.md**](reference/CAPABILITIES.md) | **Start here.** Every API and allowlisted operation with a runnable command line, plus the CLI commands and MCP tools. Generated from the registry and the CLI/MCP source; CI fails if it is stale. |
| [**🔀 reference/OTHER-CLIS.md**](reference/OTHER-CLIS.md) | What Codex and Antigravity get from this workspace, and which guardrails don't carry over; generated |
| [**🔗 reference/RESOURCES.md**](reference/RESOURCES.md) | Curated API directories, specs, the registry APIs' own docs and policies, tools and MCP material, each link verified and dated. |
| [**📋 Reference**](reference/README.md) | The index of the three reference pages above: capabilities, other agent CLIs and vetted resources. |
| [**📡 Intel**](intel/README.md) | Dated, sourced changes to registry APIs, candidate new APIs, and API practice, refreshed weekly. Check it before version or deprecation advice. |
| [**🧭 User Guide**](user-guide/README.md) | Install the project, search the catalog, run chained weather research, call adapters directly, and summarize saved results. |
| [**🛠️ Development**](development/README.md) | Architecture and the full command reference. |
| [**🗺️ Roadmap**](ROADMAP.md) | Done phases, what is queued next, and the go-live gates. |
| [**📋 reports/2026-12-28-release-checklist.md**](reports/2026-12-28-release-checklist.md) | Public release checklist rows A06, A07, A08, B04 and C10, checked with evidence |
| [**📋 reports/2026-11-13-release-checklist.md**](reports/2026-11-13-release-checklist.md) | The earlier check, superseded by the 2026-12-28 one |
| [**⚙️ operations/**](operations/README.md) | The scheduled jobs: branches, what each may change, what's held for a person |
| [**❓ operations/OPEN-QUESTIONS.md**](operations/OPEN-QUESTIONS.md) | Proposals the scheduled jobs will apply unless Mike vetoes, and the few questions only he can answer |
| [**📜 Changelog**](CHANGELOG.md) | Dated entries that show what changed and why. |
| [**🧩 Portable Skills**](../skills/README.md) | Five vendor-neutral API-engineering skills that install into any agent CLI, distinct from the repo-specific `api-agent-research` skill. |
| [**🤖 Agent doctrine**](../AGENTS.md) | The rules every agent session here follows: registry first, adapters only, small MCP surface. |

## 🧩 Fast Paths

| Need | First stop |
|:---|:---|
| [**Run a query**](user-guide/README.md#-first-run) | Use catalog search, planning, chained research execution, direct operations, and result summaries in order. |
| [**Change agent behavior**](development/architecture.md) | Read the registry, planner, adapter, envelope, and MCP boundaries before editing code. |
| [**Check commands**](development/commands.md) | Copy the exact CLI, validation, smoke-test, and MCP setup commands. |
| [**Review project status**](ROADMAP.md) | Phases 1-4 are done; check the known follow-up conditions and the go-live gates before defining the next task. |
| [**Configure keyed APIs**](development/commands.md#keyed-api-setup) | Set up FRED and Shodan credentials and run their allowlisted operations. |

## 🔎 Navigation Audit

| Check | Status |
|:---|:---|
| [**Root README links here**](../README.md) | The repository front door points to this docs hub. |
| [**Section indexes exist**](README.md) | User guide, development and intel each have their own folder entry point, reference pages sit in `reference/`, and only the roadmap and changelog sit beside this hub. |
| [**Leaf docs are reachable**](development/README.md) | Each moved document is linked from its section index instead of living only in a flat folder. |
| [**Back-links are present**](ROADMAP.md) | Section indexes link back to this hub, and this hub links back to the repository root. |

<p align="right">(<a href="#docs-top">back to top</a>)</p>

---

<p align="center">
  <a href="../README.md">← Repository home</a> ·
  <a href="user-guide/README.md">User guide</a> ·
  <a href="development/README.md">Development</a> ·
  <a href="ROADMAP.md">Roadmap</a>
</p>
