import pytest

from api_agent.executor import Executor, run_sync


def test_executor_rejects_unallowlisted_operation() -> None:
    with pytest.raises(ValueError, match="not allowlisted"):
        run_sync(Executor().run_api_operation("openlibrary", "raw_http_get", {"url": "https://example.com"}))

