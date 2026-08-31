"""Contract tests for the MCP tool surface.

The tool surface is the agent's public API: renaming a tool or changing a
parameter breaks every configured client silently. These tests pin the five
tool names, their parameter names and defaults, and the response shapes of the
tools that read local state.

`fastmcp` cannot be imported by the default test interpreter (it lives in
`.venv`), so a skipped test here would guard nothing. Instead a recording stub
stands in for `FastMCP`, which runs the real `create_mcp_server` registration
code on every `pytest` run.
"""

from __future__ import annotations

import inspect
import sys
import types
from pathlib import Path

import pytest

from api_agent.server import create_mcp_server

REPO_ROOT = Path(__file__).resolve().parents[1]

# name -> [(parameter, default)], where inspect.Parameter.empty means required.
EXPECTED_TOOLS: dict[str, list[tuple[str, object]]] = {
    "search_api_catalog": [
        ("query", inspect.Parameter.empty),
        ("category", None),
        ("tag", None),
        ("auth", None),
        ("limit", 10),
    ],
    "plan_research": [
        ("query", inspect.Parameter.empty),
        ("profile", None),
        ("max_sources", None),
        ("require_no_auth", None),
    ],
    "run_api_operation": [
        ("api_id", inspect.Parameter.empty),
        ("operation", inspect.Parameter.empty),
        ("params", inspect.Parameter.empty),
    ],
    "run_research_plan": [
        ("query", inspect.Parameter.empty),
        ("profile", None),
        ("max_sources", None),
        ("require_no_auth", None),
    ],
    "summarize_results": [("result_ids", inspect.Parameter.empty)],
}


class RecordingMCP:
    """Stands in for FastMCP and keeps the functions the server registers."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.tools: dict[str, object] = {}

    def tool(self, fn):
        self.tools[fn.__name__] = fn
        return fn


@pytest.fixture
def tools(monkeypatch: pytest.MonkeyPatch) -> dict:
    stub = types.ModuleType("fastmcp")
    stub.FastMCP = RecordingMCP
    monkeypatch.setitem(sys.modules, "fastmcp", stub)
    # Catalog and profile loading resolve against the working directory.
    monkeypatch.chdir(REPO_ROOT)
    return create_mcp_server().tools


def test_server_registers_exactly_the_documented_tools(tools: dict) -> None:
    assert sorted(tools) == sorted(EXPECTED_TOOLS)


@pytest.mark.parametrize("tool_name", sorted(EXPECTED_TOOLS))
def test_tool_parameters_and_defaults_are_stable(tools: dict, tool_name: str) -> None:
    parameters = inspect.signature(tools[tool_name]).parameters
    actual = [(name, param.default) for name, param in parameters.items()]
    assert actual == EXPECTED_TOOLS[tool_name]


def test_missing_mcp_extra_reports_the_install_command(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(sys.modules, "fastmcp", None)
    with pytest.raises(RuntimeError, match=r"pip install -e \.\[mcp\]"):
        create_mcp_server()


def test_search_api_catalog_returns_catalog_entry_shape(tools: dict) -> None:
    results = tools["search_api_catalog"]("exchange rate", auth="none", limit=5)

    assert isinstance(results, list) and results
    entry = results[0]
    assert {"id", "name", "category", "auth", "status", "supported_operations"} <= set(entry)
    # Quality fields ship as part of the response, not just the local model.
    assert {"attribution", "rate_limit_notes", "freshness", "commercial_use"} <= set(entry)


def test_plan_research_returns_plan_shape_and_honors_profile(tools: dict) -> None:
    plan = tools["plan_research"]("usd to eur exchange rate", profile="market")

    assert set(plan) == {"query", "selected_apis", "reason", "steps"}
    assert "frankfurter" in plan["selected_apis"]


def test_plan_research_rejects_an_unknown_profile(tools: dict) -> None:
    with pytest.raises(KeyError, match="Unknown research profile"):
        tools["plan_research"]("anything", profile="not-a-profile")


def test_summarize_results_reports_unknown_ids_instead_of_failing(tools: dict) -> None:
    summary = tools["summarize_results"](["definitely_missing"])

    assert summary["missing"] == ["definitely_missing"]
    assert summary["found"] == 0
    assert summary["results"] == []
