<a id="development-top"></a>

<h1 align="center">🛠️ Development Docs</h1>

<p align="center">
  <em>Architecture, commands, and local agent rules for changing API Agent without widening its tool surface.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/scope-builders-8B5CF6?style=for-the-badge" alt="Builders">
  <img src="https://img.shields.io/badge/docs-3-2ea44f?style=for-the-badge" alt="Three development docs">
  <a href="../README.md"><img src="https://img.shields.io/badge/↩-docs_hub-6B7280?style=for-the-badge" alt="Docs hub"></a>
</p>

---

## 📚 Documents

| Document | Purpose |
|:---|:---|
| [**Architecture**](architecture.md) | The registry, planner, adapter boundary, result envelope, and MCP tool surface. |
| [**Command Reference**](commands.md) | CLI, chained research execution, validation, smoke-test, catalog refresh, and MCP setup commands. |
| [**Research Skill Spec**](api-agent-research-skill.md) | The repo-local Codex skill that keeps API catalog and adapter work inside the project rules. |

## 🧭 Working Rule

Start with the architecture note when a change touches registry metadata, planner scoring, adapter execution, normalization, citations, or MCP tools. Use the command reference when you need exact syntax, including chained plan execution. Check the skill spec before Codex edits the API-agent surface.

<p align="right">(<a href="#development-top">back to top</a>)</p>

---

<p align="center">
  <a href="../README.md">← Docs home</a> ·
  <a href="../user-guide/README.md">User guide</a> ·
  <a href="../project/README.md">Project notes</a>
</p>
