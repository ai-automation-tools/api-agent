from datetime import UTC, datetime

from api_agent.catalog import Catalog
from api_agent.citations import (
    build_citation_pack,
    build_citation_records,
    citation_lines,
    render_citation_pack_markdown,
)
from api_agent.models import APIEntry, ResultEnvelope


def make_entry(**overrides) -> APIEntry:
    defaults = {
        "id": "example",
        "name": "Example API",
        "category": "books-media",
        "description": "Example entry.",
        "docs_url": "https://example.com/docs",
        "auth": "none",
        "base_url": "https://example.com",
        "status": "validated",
        "attribution": "Data from Example API.",
        "commercial_use": "allowed",
    }
    defaults.update(overrides)
    return APIEntry(**defaults)


def make_envelope(**overrides) -> ResultEnvelope:
    defaults = {
        "source_api": "example",
        "source_url": "https://example.com/data",
        "retrieved_at": datetime(2026, 8, 18, tzinfo=UTC),
        "query": {"q": "population"},
        "records": [{"name": "record 1"}, {"name": "record 2"}],
        "warnings": [],
    }
    defaults.update(overrides)
    return ResultEnvelope(**defaults)


def test_citation_lines_are_unchanged_one_liners() -> None:
    envelope = make_envelope()
    assert citation_lines([envelope]) == [
        "example: https://example.com/data (retrieved 2026-08-18T00:00:00+00:00)"
    ]


def test_citation_records_pull_attribution_and_commercial_use_from_the_catalog() -> None:
    catalog = Catalog([make_entry()])
    envelope = make_envelope(warnings=["heads up"])

    records = build_citation_records([envelope], catalog)

    assert records == [
        {
            "source_api": "example",
            "name": "Example API",
            "source_url": "https://example.com/data",
            "retrieved_at": "2026-08-18T00:00:00+00:00",
            "attribution": "Data from Example API.",
            "commercial_use": "allowed",
            "record_count": 2,
            "warnings": ["heads up"],
        }
    ]


def test_citation_record_falls_back_when_source_is_not_in_the_catalog() -> None:
    catalog = Catalog([])
    envelope = make_envelope(source_api="unregistered")

    records = build_citation_records([envelope], catalog)

    assert records[0]["name"] == "unregistered"
    assert records[0]["attribution"] is None
    assert records[0]["commercial_use"] == "unknown"


def test_citation_pack_carries_missing_result_ids() -> None:
    catalog = Catalog([make_entry()])
    envelope = make_envelope()

    pack = build_citation_pack([envelope], ["missing_one"], catalog)

    assert pack["missing_result_ids"] == ["missing_one"]
    assert len(pack["sources"]) == 1


def test_markdown_render_includes_attribution_and_warnings() -> None:
    catalog = Catalog([make_entry(commercial_use="restricted")])
    envelope = make_envelope(warnings=["Sample data quality caveat."])

    pack = build_citation_pack([envelope], catalog=catalog)
    markdown = render_citation_pack_markdown(pack)

    assert "# Sources" in markdown
    assert "Example API" in markdown
    assert "Attribution: Data from Example API." in markdown
    assert "Commercial use: restricted" in markdown
    assert "Warning: Sample data quality caveat." in markdown


def test_markdown_render_omits_commercial_use_line_when_allowed() -> None:
    catalog = Catalog([make_entry(commercial_use="allowed")])
    pack = build_citation_pack([make_envelope()], catalog=catalog)

    markdown = render_citation_pack_markdown(pack)

    assert "Commercial use" not in markdown


def test_markdown_render_notes_missing_result_ids() -> None:
    pack = build_citation_pack([], ["gone_id"], Catalog([]))

    markdown = render_citation_pack_markdown(pack)

    assert "Result IDs not found: gone_id." in markdown


def test_markdown_render_handles_no_sources() -> None:
    pack = build_citation_pack([], [], Catalog([]))

    assert render_citation_pack_markdown(pack) == "# Sources\n\n_No sources cited._\n"
