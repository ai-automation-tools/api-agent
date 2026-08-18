from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx
import pytest

FIXTURE_DIR = Path(__file__).parent / "fixtures"


def load_fixture(name: str) -> Any:
    """Read a recorded API payload from tests/fixtures."""
    return json.loads((FIXTURE_DIR / name).read_text(encoding="utf-8"))


class MockHTTP:
    """Serve canned payloads to adapters and record the requests they send."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self._monkeypatch = monkeypatch
        self.requests: list[httpx.Request] = []

    def serve(self, payload: Any, *, status_code: int = 200) -> None:
        self.serve_with(lambda _request: httpx.Response(status_code, json=payload))

    def serve_with(self, handler: Callable[[httpx.Request], httpx.Response]) -> None:
        real_client = httpx.AsyncClient

        def recording_handler(request: httpx.Request) -> httpx.Response:
            self.requests.append(request)
            return handler(request)

        def client_factory(**kwargs: Any) -> httpx.AsyncClient:
            return real_client(transport=httpx.MockTransport(recording_handler), **kwargs)

        self._monkeypatch.setattr(httpx, "AsyncClient", client_factory)

    @property
    def request(self) -> httpx.Request:
        assert len(self.requests) == 1, f"expected exactly one request, got {len(self.requests)}"
        return self.requests[0]


@pytest.fixture
def mock_http(monkeypatch: pytest.MonkeyPatch) -> MockHTTP:
    return MockHTTP(monkeypatch)
