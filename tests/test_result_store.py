from datetime import UTC, datetime

from api_agent.catalog import Catalog
from api_agent.models import APIEntry, ResultEnvelope
from api_agent.result_store import ResultStore


def test_result_store_saves_and_summarizes_envelopes(tmp_path) -> None:
    store = ResultStore(tmp_path / "index.json")
    envelope = ResultEnvelope(
        source_api="example",
        source_url="https://example.com/data",
        retrieved_at=datetime(2026, 8, 18, tzinfo=UTC),
        query={"q": "population"},
        records=[{"name": "record 1"}, {"name": "record 2"}],
        warnings=["sample warning"],
        raw_ref="data/result_cache/example/raw.json",
    )

    result_id = store.save(envelope)
    summary = store.summarize([result_id, "missing_id"])

    assert summary["found"] == 1
    assert summary["missing"] == ["missing_id"]
    assert summary["results"][0]["result_id"] == result_id
    assert summary["results"][0]["record_count"] == 2
    assert summary["results"][0]["sample_records"] == [{"name": "record 1"}, {"name": "record 2"}]
    assert summary["citations"] == [
        "example: https://example.com/data (retrieved 2026-08-18T00:00:00+00:00)"
    ]

def test_result_store_lists_recent_results(tmp_path) -> None:
    store = ResultStore(tmp_path / "index.json")
    older = ResultEnvelope(
        source_api="older_api",
        source_url="https://example.com/older",
        retrieved_at=datetime(2026, 8, 17, 12, tzinfo=UTC),
        query={"q": "older"},
        records=[{"name": "older"}],
        warnings=[],
    )
    newer = ResultEnvelope(
        source_api="newer_api",
        source_url="https://example.com/newer",
        retrieved_at=datetime(2026, 8, 18, 12, tzinfo=UTC),
        query={"q": "newer"},
        records=[{"name": "newer"}, {"name": "newer 2"}],
        warnings=["sample warning"],
    )

    older_id = store.save(older)
    newer_id = store.save(newer)
    listing = store.list_recent(limit=1)

    assert listing == {
        "total": 2,
        "returned": 1,
        "results": [
            {
                "result_id": newer_id,
                "source_api": "newer_api",
                "source_url": "https://example.com/newer",
                "retrieved_at": "2026-08-18T12:00:00+00:00",
                "record_count": 2,
                "warning_count": 1,
            }
        ],
    }
    assert older_id != newer_id


def test_result_store_builds_a_citation_pack(tmp_path) -> None:
    store = ResultStore(tmp_path / "index.json")
    envelope = ResultEnvelope(
        source_api="example",
        source_url="https://example.com/data",
        retrieved_at=datetime(2026, 8, 18, tzinfo=UTC),
        query={"q": "population"},
        records=[{"name": "record 1"}],
        warnings=[],
    )
    result_id = store.save(envelope)
    catalog = Catalog(
        [
            APIEntry(
                id="example",
                name="Example API",
                category="books-media",
                description="Example entry.",
                docs_url="https://example.com/docs",
                auth="none",
                base_url="https://example.com",
                status="validated",
                attribution="Data from Example API.",
                commercial_use="allowed",
            )
        ]
    )

    pack = store.citation_pack([result_id, "missing_id"], catalog=catalog)

    assert pack["missing_result_ids"] == ["missing_id"]
    assert pack["sources"] == [
        {
            "source_api": "example",
            "name": "Example API",
            "source_url": "https://example.com/data",
            "retrieved_at": "2026-08-18T00:00:00+00:00",
            "attribution": "Data from Example API.",
            "commercial_use": "allowed",
            "record_count": 1,
            "warnings": [],
        }
    ]
