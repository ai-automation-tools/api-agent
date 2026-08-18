# API Agent Commands

Run commands from the repository root. If the package is not installed, prefix commands with `$env:PYTHONPATH='src';` in PowerShell.

## Setup

```powershell
python -m pip install -e ".[dev,mcp]"
```

If editable install is slow or blocked, run directly with:

```powershell
$env:PYTHONPATH='src'
```

## Catalog

```powershell
python -m api_agent.cli catalog status
python -m api_agent.cli catalog search "country population" --limit 5
python -m api_agent.cli catalog search "weather forecast" --auth none
```

## Planning

```powershell
python -m api_agent.cli plan "electric vehicle adoption by country"
python -m api_agent.cli plan "country profile for Canada" --require-no-auth false
```

## Adapter Execution

```powershell
python -m api_agent.cli run openlibrary search_books --params '{"q":"foundation isaac asimov","limit":3}'
python -m api_agent.cli run openmeteo forecast --params '{"latitude":47.6062,"longitude":-122.3321,"days":1}'
python -m api_agent.cli run worldbank search_indicators --params '{"q":"population","limit":3}'
python -m api_agent.cli run nominatim search_places --params '{"q":"Seattle, Washington","limit":1}'
```

Each successful run stores a normalized envelope in `data/result_history/index.json` and returns a stable `result_id` based on the source, query, records, warnings, and raw cache reference. List recent IDs before selecting entries for summarization.

```powershell
python -m api_agent.cli results --limit 10
python -m api_agent.cli summarize openlibrary_<result_hash>
```

REST Countries currently requires `RESTCOUNTRIES_API_KEY`:

```powershell
$env:RESTCOUNTRIES_API_KEY='...'
python -m api_agent.cli run restcountries search_country --params '{"name":"Canada"}'
```

## MCP Setup

Codex is configured to expose the API Agent FastMCP server with this entry in `C:\\Users\\mikes\\.codex\\config.toml`:

```toml
[mcp_servers.api_agent]
command = "D:/AI_Agents/Projects/Mikes_AI_Lab/Agents/Specialized/API_Agent/.venv/Scripts/python.exe"
args = ["-m", "api_agent.server"]
cwd = "D:/AI_Agents/Projects/Mikes_AI_Lab/Agents/Specialized/API_Agent"

```

Restart Codex after changing MCP config so the new tool server is loaded.

## Validation

```powershell
pytest
python scripts\validate_apis.py
python scripts\smoke_test_adapters.py --dry-run
python scripts\smoke_test_adapters.py
```

## Catalog Refresh

```powershell
python scripts\refresh_catalog.py
python scripts\refresh_catalog.py --output data\catalog_cache\public_api_lists.normalized.json
```
---

<p align="center">
  <a href="README.md">← Development docs</a> ·
  <a href="../README.md">Docs home</a> ·
  <a href="../../README.md">Repository home</a>
</p>