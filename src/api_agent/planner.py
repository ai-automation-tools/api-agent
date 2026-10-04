from __future__ import annotations

import re
from collections import Counter

from api_agent.catalog import Catalog, CategoryTaxonomy, ProfileRegistry
from api_agent.models import APIEntry, ResearchPlan, ResearchProfile

STOPWORDS = {"a", "an", "and", "by", "for", "from", "in", "of", "on", "the", "to", "with"}
# Words that describe every source rather than any one. "data" sits in the descriptions
# of World Bank, Open-Meteo, REST Countries and FRED, so a finance question that said
# "market data" ranked a weather API.
STOPWORDS |= {"api", "apis", "data", "info", "information"}

_WORD = re.compile(r"[a-z0-9]+")


def tokenize(text: str) -> list[str]:
    """Split text into lowercase word tokens for whole-word scoring.

    Splitting on every non-alphanumeric run is what keeps recall: it breaks the
    catalog's own compounds apart, so `geo-places` and `search_places` both yield
    `places` and a query for that word still reaches them.
    """
    return _WORD.findall(text.lower())


class Planner:
    def __init__(
        self,
        catalog: Catalog,
        taxonomy: CategoryTaxonomy | None = None,
        profiles: ProfileRegistry | None = None,
    ) -> None:
        self.catalog = catalog
        self.taxonomy = taxonomy or CategoryTaxonomy.load()
        self.profiles = profiles or ProfileRegistry.load()

    def plan(
        self,
        query: str,
        *,
        profile: str | None = None,
        max_sources: int | None = None,
        require_no_auth: bool | None = None,
    ) -> ResearchPlan:
        """Rank catalog entries for a query. Explicit arguments override profile settings."""
        settings = self.profiles.get(profile)
        if max_sources is None:
            max_sources = settings.max_sources
        if require_no_auth is None:
            require_no_auth = settings.require_no_auth

        candidates = self._rank_candidates(query, settings, require_no_auth=require_no_auth)
        selected = candidates[:max_sources]
        if not selected:
            return ResearchPlan(
                query=query,
                selected_apis=[],
                reason="No catalog entries matched the query and constraints.",
                steps=["Relax constraints or add a catalog entry before execution."],
            )

        names = ", ".join(entry.name for entry in selected)
        profile_name = profile or "default"
        return ResearchPlan(
            query=query,
            selected_apis=[entry.id for entry in selected],
            reason=(
                f"Selected {names} based on catalog text, category hints, auth constraints, "
                f"and the {profile_name} research profile."
            ),
            steps=[
                "Search catalog metadata",
                "Select candidate APIs with allowlisted operations",
                "Call adapter operations with typed parameters",
                "Normalize returned records",
                "Return citations, timestamps, warnings, and source links",
            ],
        )

    def _rank_candidates(
        self, query: str, settings: ResearchProfile, *, require_no_auth: bool
    ) -> list[APIEntry]:
        query_terms = {term for term in tokenize(query) if term not in STOPWORDS}
        scored: list[tuple[int, APIEntry]] = []

        for entry in self.catalog.entries:
            if entry.status == "disabled":
                continue
            if require_no_auth and entry.auth != "none":
                continue

            # Whole-word counts, not substring counts. `text.count("is")` matched 11 of
            # 13 entries through "cisakev" and the like, so a question containing "is"
            # scored everything and its real terms decided nothing.
            word_counts = Counter(tokenize(entry.searchable_text))
            relevance_score = sum(word_counts[term] for term in query_terms)
            relevance_score += self._category_score(entry, query_terms)
            if relevance_score <= 0:
                continue

            # Profile weights re-rank relevant entries; they never resurrect irrelevant ones.
            score = relevance_score
            score += settings.status_bonus(entry.status)
            score += settings.category_bonus(entry.category)

            scored.append((score, entry))

        scored.sort(key=lambda pair: (-pair[0], pair[1].name))
        return [entry for _, entry in scored]

    def _category_score(self, entry: APIEntry, query_terms: set[str]) -> int:
        hints = self.taxonomy.hints_for(entry.category)
        return sum(2 for hint in hints if hint in query_terms)
