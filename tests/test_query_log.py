from api_agent.query_log import QueryLog


def test_query_log_records_and_lists_an_entry(tmp_path) -> None:
    log = QueryLog(tmp_path / "index.json")

    query_id = log.record(
        query="population by country",
        profile=None,
        selected_apis=["worldbank"],
        result_ids=["worldbank_abc123"],
    )

    listing = log.list_recent()
    assert listing["total"] == 1
    assert listing["returned"] == 1
    entry = listing["queries"][0]
    assert entry["query_id"] == query_id
    assert entry["query"] == "population by country"
    assert entry["profile"] is None
    assert entry["selected_apis"] == ["worldbank"]
    assert entry["result_ids"] == ["worldbank_abc123"]
    assert "logged_at" in entry


def test_query_log_records_repeated_identical_queries_as_separate_entries(tmp_path) -> None:
    log = QueryLog(tmp_path / "index.json")

    first_id = log.record(query="cve lookup", profile="security", selected_apis=["nvd"], result_ids=["nvd_1"])
    second_id = log.record(query="cve lookup", profile="security", selected_apis=["nvd"], result_ids=["nvd_1"])

    assert first_id != second_id
    assert log.list_recent()["total"] == 2


def test_query_log_lists_newest_first_and_respects_limit(tmp_path) -> None:
    log = QueryLog(tmp_path / "index.json")
    log.record(query="older", profile=None, selected_apis=[], result_ids=[])
    log.record(query="newer", profile=None, selected_apis=[], result_ids=[])

    listing = log.list_recent(limit=1)

    assert listing["total"] == 2
    assert listing["returned"] == 1
    assert listing["queries"][0]["query"] == "newer"


def test_query_log_starts_empty_when_no_file_exists(tmp_path) -> None:
    log = QueryLog(tmp_path / "missing" / "index.json")

    assert log.list_recent() == {"total": 0, "returned": 0, "queries": []}
