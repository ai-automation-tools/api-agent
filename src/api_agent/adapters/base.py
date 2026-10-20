from __future__ import annotations

import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, ClassVar

import httpx
from dotenv import load_dotenv

# Keys live in the repo's gitignored .env (names in .env.example). Loaded once, here,
# because every keyed adapter reads its key through require_env below. An existing
# environment variable wins (override=False); a missing file is a no-op.
load_dotenv(Path(__file__).resolve().parents[3] / ".env", override=False)

from api_agent.models import OperationSpec, ResultEnvelope


class MissingAPIKeyError(RuntimeError):
    """Raised when a keyed adapter's required environment variable is not set."""


class KeyedAPIError(RuntimeError):
    """Upstream failure without credential-bearing request or response details."""

    def __init__(self, api_id: str, status_code: int | None = None) -> None:
        self.status_code = status_code
        detail = f"HTTP {status_code}" if status_code is not None else "request failed"
        super().__init__(f"{api_id}: {detail}. Check API access and service availability.")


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

    def require_env(self, var_name: str, *, setup_hint: str) -> str:
        """Read a required credential from the environment with one consistent error shape.

        Every keyed adapter should call this instead of checking os.getenv itself, so a
        missing key always fails the same way: naming the adapter, the variable, and where
        to get a value, instead of a bare KeyError or an adapter-specific message.
        """
        value = os.getenv(var_name)
        if value:
            return value
        raise MissingAPIKeyError(
            f"{self.api_id} requires {var_name}, which is not set. {setup_hint} "
            f"See .env.example for every optional API key this project supports."
        )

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

    async def _get_keyed_json(
        self, path: str, *, params: dict[str, Any], key_param: str, key: str
    ) -> tuple[Any, str]:
        """Keep query-string credentials out of envelopes and displayed exceptions."""
        url = f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"
        public_url = str(httpx.URL(url, params=params))
        try:
            # Keyed endpoints must not forward credentials through redirects.
            async with httpx.AsyncClient(timeout=self.timeout, follow_redirects=False) as client:
                response = await client.get(url, params={**params, key_param: key})
                response.raise_for_status()
                payload = response.json()
        except httpx.HTTPStatusError as exc:
            raise KeyedAPIError(self.api_id, exc.response.status_code) from None
        except (httpx.RequestError, ValueError):
            raise KeyedAPIError(self.api_id) from None
        return payload, public_url

    @abstractmethod
    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        raise NotImplementedError
