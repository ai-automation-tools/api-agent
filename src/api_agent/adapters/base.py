from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, ClassVar

import httpx

from api_agent.models import OperationSpec, ResultEnvelope


class APIAdapter(ABC):
    api_id: ClassVar[str]
    base_url: ClassVar[str]
    operations: ClassVar[dict[str, OperationSpec]]

    def __init__(self, timeout: float = 20.0) -> None:
        self.timeout = timeout

    def operation_names(self) -> list[str]:
        return sorted(self.operations)

    def default_operation(self) -> str:
        return self.operation_names()[0]

    def default_params_for_query(self, query: str, operation: str | None = None) -> dict[str, Any]:
        operation_name = operation or self.default_operation()
        spec = self.operations[operation_name]
        if "q" in spec.required_params:
            return {"q": query}
        if "name" in spec.required_params:
            return {"name": query}
        return {}

    async def _get_json(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[Any, str]:
        url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json(), str(response.url)

    @abstractmethod
    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        raise NotImplementedError

