from __future__ import annotations

from typing import Any

from api_agent.catalog import Catalog
from api_agent.executor import Executor, run_sync
from api_agent.planner import Planner
from api_agent.result_store import ResultStore


def create_mcp_server() -> Any:
    try:
        from fastmcp import FastMCP
    except ImportError as exc:
        raise RuntimeError("Install the MCP extras first: python -m pip install -e .[mcp]") from exc

    mcp = FastMCP("api-agent")

    @mcp.tool
    def search_api_catalog(
        query: str,
        category: str | None = None,
        tag: str | None = None,
        auth: str | None = None,
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        catalog = Catalog.load()
        return [
            entry.model_dump(mode="json")
            for entry in catalog.search(query, category=category, tag=tag, auth=auth, limit=limit)
        ]

    @mcp.tool
    def plan_research(
        query: str,
        profile: str | None = None,
        max_sources: int | None = None,
        require_no_auth: bool | None = None,
    ) -> dict[str, Any]:
        plan = Planner(Catalog.load()).plan(
            query, profile=profile, max_sources=max_sources, require_no_auth=require_no_auth
        )
        return plan.model_dump(mode="json")

    @mcp.tool
    def run_api_operation(api_id: str, operation: str, params: dict[str, Any]) -> dict[str, Any]:
        envelope = run_sync(Executor().run_api_operation(api_id, operation, params))
        payload = envelope.model_dump(mode="json")
        payload["result_id"] = ResultStore.result_id(envelope)
        return payload

    @mcp.tool
    def run_research_plan(
        query: str,
        profile: str | None = None,
        max_sources: int | None = None,
        require_no_auth: bool | None = None,
    ) -> list[dict[str, Any]]:
        envelopes = run_sync(
            Executor().run_research_plan(
                query,
                profile=profile,
                max_sources=max_sources,
                require_no_auth=require_no_auth,
            )
        )
        results = []
        for envelope in envelopes:
            payload = envelope.model_dump(mode="json")
            payload["result_id"] = ResultStore.result_id(envelope)
            results.append(payload)
        return results

    @mcp.tool
    def summarize_results(result_ids: list[str]) -> dict[str, Any]:
        return ResultStore().summarize(result_ids)

    return mcp


if __name__ == "__main__":
    create_mcp_server().run()