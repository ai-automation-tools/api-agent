import json
from datetime import UTC, datetime
from pathlib import Path

from typer.testing import CliRunner

from api_agent.cli import app
from api_agent.models import ResultEnvelope
from api_agent.result_store import ResultStore


def test_results_command_lists_recent_history(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    store = ResultStore(Path("data/result_history/index.json"))
    result_id = store.save(
        ResultEnvelope(
            source_api="example",
            source_url="https://example.com/data",
            retrieved_at=datetime(2026, 8, 18, tzinfo=UTC),
            query={"q": "population"},
            records=[{"name": "record 1"}],
            warnings=[],
        )
    )

    result = CliRunner().invoke(app, ["results", "--limit", "1"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["total"] == 1
    assert payload["returned"] == 1
    assert payload["results"][0]["result_id"] == result_id
    assert payload["results"][0]["source_api"] == "example"
    assert payload["results"][0]["record_count"] == 1