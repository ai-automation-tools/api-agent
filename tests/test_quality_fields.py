import pytest
from pydantic import ValidationError

from api_agent.catalog import Catalog


def test_seed_entries_carry_quality_metadata() -> None:
    for entry in Catalog.load().entries:
        assert entry.attribution, entry.id
        assert entry.rate_limit_notes, entry.id
        assert entry.freshness, entry.id
        assert entry.commercial_use in {"allowed", "restricted"}, entry.id
        assert set(entry.supported_operations) <= set(entry.example_params), entry.id


def test_example_params_must_name_an_allowlisted_operation() -> None:
    entry = Catalog.load().get("openlibrary").model_dump(mode="json")
    entry["example_params"] = {"not_allowlisted": {}}
    with pytest.raises(ValidationError, match="not_allowlisted"):
        Catalog.load().get("openlibrary").model_validate(entry)
