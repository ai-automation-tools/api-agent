import json
from datetime import UTC, datetime
from pathlib import Path

from typer.testing import CliRunner

from api_agent.cli import app
from api_agent.models import ResultEnvelope
from api_agent.query_log import QueryLog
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


def test_queries_command_lists_logged_research_queries(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)
    log = QueryLog(Path("data/query_log/index.json"))
    log.record(query="population by country", profile=None, selected_apis=["worldbank"], result_ids=["worldbank_x"])

    result = CliRunner().invoke(app, ["queries", "--limit", "5"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["total"] == 1
    assert payload["queries"][0]["query"] == "population by country"


def test_citations_command_defaults_to_json(tmp_path, monkeypatch) -> None:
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

    result = CliRunner().invoke(app, ["citations", result_id])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["sources"][0]["source_api"] == "example"
    assert payload["missing_result_ids"] == []


def test_citations_command_renders_markdown(tmp_path, monkeypatch) -> None:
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

    result = CliRunner().invoke(app, ["citations", result_id, "--format", "markdown"])

    assert result.exit_code == 0
    assert "# Sources" in result.stdout


def test_citations_command_writes_to_a_file(tmp_path, monkeypatch) -> None:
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
    output_path = tmp_path / "citations.md"

    result = CliRunner().invoke(
        app, ["citations", result_id, "--format", "markdown", "--output", str(output_path)]
    )

    assert result.exit_code == 0
    assert "# Sources" in output_path.read_text(encoding="utf-8")


def test_citations_command_rejects_an_unknown_format(tmp_path, monkeypatch) -> None:
    monkeypatch.chdir(tmp_path)

    result = CliRunner().invoke(app, ["citations", "some_id", "--format", "yaml"])

    assert result.exit_code != 0