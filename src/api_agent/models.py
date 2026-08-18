from __future__ import annotations

import re
from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

CatalogStatus = Literal["candidate", "validated", "limited", "requires_key", "disabled"]


class APIEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]*$")
    name: str
    category: str
    description: str
    docs_url: HttpUrl
    auth: str
    base_url: HttpUrl
    status: CatalogStatus
    research_use_cases: list[str] = Field(default_factory=list)
    supported_operations: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)
    source_catalogs: list[str] = Field(default_factory=list)

    @property
    def searchable_text(self) -> str:
        parts = [
            self.id,
            self.name,
            self.category,
            self.description,
            self.auth,
            " ".join(self.research_use_cases),
            " ".join(self.supported_operations),
        ]
        return " ".join(parts).lower()


class CategoryEntry(BaseModel):
    """One research domain in the catalog taxonomy."""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^[a-z0-9][a-z0-9-]*$")
    name: str
    description: str
    query_hints: list[str] = Field(default_factory=list)
    scope_notes: list[str] = Field(default_factory=list)

    @field_validator("query_hints")
    @classmethod
    def _reject_unmatchable_hints(cls, hints: list[str]) -> list[str]:
        # Planner scoring tests each hint against whitespace-split query terms,
        # so a hint carrying a space or an uppercase letter could never match.
        invalid = [hint for hint in hints if not re.fullmatch(r"[a-z0-9]+", hint)]
        if invalid:
            raise ValueError(f"query hints must be single lowercase tokens: {invalid}")
        return hints


class ResearchPlan(BaseModel):
    query: str
    selected_apis: list[str]
    reason: str
    steps: list[str]


class ResultEnvelope(BaseModel):
    source_api: str
    source_url: str
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    query: dict[str, Any]
    records: list[dict[str, Any]]
    warnings: list[str] = Field(default_factory=list)
    raw_ref: str | None = None


class OperationSpec(BaseModel):
    name: str
    description: str
    required_params: list[str] = Field(default_factory=list)
    optional_params: list[str] = Field(default_factory=list)

