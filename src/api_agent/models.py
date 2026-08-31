from __future__ import annotations

import re
from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator, model_validator

CatalogStatus = Literal["candidate", "validated", "limited", "requires_key", "disabled"]
CommercialUse = Literal["allowed", "restricted", "unknown"]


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
    tags: list[str] = Field(
        default_factory=list,
        description="Secondary category slugs this entry also answers questions in.",
    )
    research_use_cases: list[str] = Field(default_factory=list)
    supported_operations: list[str] = Field(default_factory=list)
    risk_notes: list[str] = Field(default_factory=list)
    source_catalogs: list[str] = Field(default_factory=list)

    attribution: str | None = Field(
        default=None, description="Credit line the API's terms require on published results."
    )
    rate_limit_notes: list[str] = Field(
        default_factory=list, description="Observed or documented request limits."
    )
    freshness: str | None = Field(
        default=None, description="How often the upstream data is updated, e.g. 'daily'."
    )
    commercial_use: CommercialUse = Field(
        default="unknown", description="Whether the terms permit commercial reuse."
    )
    example_params: dict[str, dict[str, Any]] = Field(
        default_factory=dict, description="One runnable parameter example per supported operation."
    )

    @model_validator(mode="after")
    def _tags_are_secondary(self) -> APIEntry:
        # A tag repeating the primary category would double-count in planner scoring.
        if self.category in self.tags:
            raise ValueError(f"tags must not repeat the primary category: {self.category}")
        duplicates = sorted({tag for tag in self.tags if self.tags.count(tag) > 1})
        if duplicates:
            raise ValueError(f"duplicate tags: {duplicates}")
        return self

    @model_validator(mode="after")
    def _example_params_match_operations(self) -> APIEntry:
        # An example for an operation the entry does not allowlist would never run,
        # so catch the drift here instead of at execution time.
        unknown = sorted(set(self.example_params) - set(self.supported_operations))
        if unknown:
            raise ValueError(f"example_params reference unsupported operations: {unknown}")
        return self

    @property
    def searchable_text(self) -> str:
        parts = [
            self.id,
            self.name,
            self.category,
            " ".join(self.tags),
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


class ResearchProfile(BaseModel):
    """A research mode: which sources a plan should reach for, and how hard."""

    model_config = ConfigDict(extra="forbid")

    max_sources: int = Field(default=3, ge=1, le=10)
    require_no_auth: bool = True
    prefer_statuses: list[CatalogStatus] = Field(default_factory=list)
    avoid_statuses: list[CatalogStatus] = Field(default_factory=list)
    category_weights: dict[str, int] = Field(
        default_factory=dict, description="Score bonus per category slug, e.g. {'finance-markets': 4}."
    )

    def status_bonus(self, status: CatalogStatus) -> int:
        if status in self.avoid_statuses:
            return -3
        if status in self.prefer_statuses:
            # The first preferred status is the profile's strongest signal.
            return 3 if self.prefer_statuses[0] == status else 1
        return 0

    def category_bonus(self, category: str) -> int:
        return self.category_weights.get(category, 0)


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

