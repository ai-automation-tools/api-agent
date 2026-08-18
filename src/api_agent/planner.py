from __future__ import annotations

from api_agent.catalog import Catalog, CategoryTaxonomy
from api_agent.models import APIEntry, ResearchPlan

STOPWORDS = {"a", "an", "and", "by", "for", "from", "in", "of", "on", "the", "to", "with"}


class Planner:
    def __init__(self, catalog: Catalog, taxonomy: CategoryTaxonomy | None = None) -> None:
        self.catalog = catalog
        self.taxonomy = taxonomy or CategoryTaxonomy.load()

    def plan(
        self,
        query: str,
        *,
        max_sources: int = 3,
        require_no_auth: bool = True,
    ) -> ResearchPlan:
        candidates = self._rank_candidates(query, require_no_auth=require_no_auth)
        selected = candidates[:max_sources]
        if not selected:
            return ResearchPlan(
                query=query,
                selected_apis=[],
                reason="No catalog entries matched the query and constraints.",
                steps=["Relax constraints or add a catalog entry before execution."],
            )

        names = ", ".join(entry.name for entry in selected)
        return ResearchPlan(
            query=query,
            selected_apis=[entry.id for entry in selected],
            reason=f"Selected {names} based on catalog text, category hints, auth constraints, and status.",
            steps=[
                "Search catalog metadata",
                "Select candidate APIs with allowlisted operations",
                "Call adapter operations with typed parameters",
                "Normalize returned records",
                "Return citations, timestamps, warnings, and source links",
            ],
        )

    def _rank_candidates(self, query: str, *, require_no_auth: bool) -> list[APIEntry]:
        query_terms = {
            term for term in query.lower().replace("/", " ").split() if term and term not in STOPWORDS
        }
        scored: list[tuple[int, APIEntry]] = []

        for entry in self.catalog.entries:
            if entry.status == "disabled":
                continue
            if require_no_auth and entry.auth != "none":
                continue

            text = entry.searchable_text
            relevance_score = sum(text.count(term) for term in query_terms)
            relevance_score += self._category_score(entry, query_terms)
            if relevance_score <= 0:
                continue

            score = relevance_score
            if entry.status == "validated":
                score += 3
            elif entry.status == "limited":
                score += 1
            elif entry.status == "requires_key":
                score -= 3

            scored.append((score, entry))

        scored.sort(key=lambda pair: (-pair[0], pair[1].name))
        return [entry for _, entry in scored]

    def _category_score(self, entry: APIEntry, query_terms: set[str]) -> int:
        hints = self.taxonomy.hints_for(entry.category)
        return sum(2 for hint in hints if hint in query_terms)

