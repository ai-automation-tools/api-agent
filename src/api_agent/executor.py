from __future__ import annotations

import asyncio
from typing import Any

from api_agent.adapters import ADAPTERS
from api_agent.catalog import Catalog
from api_agent.models import ResultEnvelope
from api_agent.planner import Planner
from api_agent.result_store import ResultStore


class Executor:
    def __init__(self, catalog: Catalog | None = None, result_store: ResultStore | None = None) -> None:
        self.catalog = catalog or Catalog.load()
        self.result_store = result_store or ResultStore()

    async def run_api_operation(
        self,
        api_id: str,
        operation: str,
        params: dict[str, Any],
    ) -> ResultEnvelope:
        entry = self.catalog.get(api_id)
        if entry.status == "disabled":
            raise ValueError(f"API is disabled: {api_id}")
        if operation not in entry.supported_operations:
            raise ValueError(f"Operation {operation!r} is not allowlisted for {api_id}")
        adapter_cls = ADAPTERS.get(api_id)
        if adapter_cls is None:
            raise ValueError(f"No adapter registered for API id: {api_id}")
        envelope = await adapter_cls().run(operation, params)
        self.result_store.save(envelope)
        return envelope

    async def run_research_plan(
        self,
        query: str,
        *,
        max_sources: int = 3,
        require_no_auth: bool = True,
    ) -> list[ResultEnvelope]:
        planner = Planner(self.catalog)
        plan = planner.plan(query, max_sources=max_sources, require_no_auth=require_no_auth)
        envelopes: list[ResultEnvelope] = []
        for api_id in plan.selected_apis:
            adapter_cls = ADAPTERS.get(api_id)
            if adapter_cls is None:
                continue
            adapter = adapter_cls()
            operation = adapter.default_operation()
            params = adapter.default_params_for_query(query, operation)
            if not params:
                continue
            envelopes.append(await self.run_api_operation(api_id, operation, params))
        return envelopes


def run_sync(awaitable: Any) -> Any:
    return asyncio.run(awaitable)