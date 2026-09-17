<a id="development-top"></a>

<h1 align="center">🛠️ Development Docs</h1>

<p align="center">
  <em>Architecture and commands — how to change API Agent without widening its tool surface.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/scope-builders-8B5CF6?style=for-the-badge" alt="Builders">
  <img src="https://img.shields.io/badge/docs-2-2ea44f?style=for-the-badge" alt="Two development docs">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_hub-6B7280?style=for-the-badge" alt="Docs hub"></a>
</p>

---

## 📚 Documents

| Document | Purpose |
|:---|:---|
| [**Architecture**](architecture.md) | The registry, planner, adapter boundary, result envelope, and MCP tool surface. |
| [**Command Reference**](commands.md) | CLI, chained research execution, validation, smoke-test, catalog refresh, and MCP setup commands. |
| [**Research skill**](../../.claude/skills/api-agent-research/SKILL.md) | The repo-local skill that keeps catalog and adapter work inside the project rules. Lives in `.claude/skills/`, not here — one copy, no sync step. |

## 🧭 Working Rule

Start with the architecture note when a change touches registry metadata, planner scoring, adapter execution, normalization, citations, or MCP tools. Use the command reference when you need exact syntax, including chained plan execution. The research skill loads itself when the work matches its description, so there is nothing to read up front.

<p align="right">(<a href="#development-top">back to top</a>)</p>

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="../user-guide/README.md">User guide</a> ·
  <a href="../project/README.md">Project notes</a>
</p>
