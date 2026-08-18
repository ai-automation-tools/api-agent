from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl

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

