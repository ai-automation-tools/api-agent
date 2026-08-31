from __future__ import annotations

import json
from pathlib import Path

from api_agent.models import APIEntry, CategoryEntry, ResearchProfile

DEFAULT_SEED_PATH = Path("config/api_registry.seed.json")
DEFAULT_LOCAL_PATH = Path("config/api_registry.local.json")
DEFAULT_CATEGORIES_PATH = Path("config/api_categories.json")
DEFAULT_PROFILES_PATH = Path("config/research_profiles.json")
DEFAULT_PROFILE = "default"


class Catalog:
    def __init__(self, entries: list[APIEntry]) -> None:
        self.entries = entries
        self.by_id = {entry.id: entry for entry in entries}

    @classmethod
    def load(
        cls,
        seed_path: Path | str = DEFAULT_SEED_PATH,
        local_path: Path | str = DEFAULT_LOCAL_PATH,
    ) -> Catalog:
        entries: dict[str, APIEntry] = {}
        for path in [Path(seed_path), Path(local_path)]:
            if not path.exists():
                continue
            raw_entries = json.loads(path.read_text(encoding="utf-8"))
            for raw_entry in raw_entries:
                entry = APIEntry.model_validate(raw_entry)
                entries[entry.id] = entry
        return cls(sorted(entries.values(), key=lambda item: item.id))

    def get(self, api_id: str) -> APIEntry:
        try:
            return self.by_id[api_id]
        except KeyError as exc:
            raise KeyError(f"Unknown API id: {api_id}") from exc

    def search(
        self,
        query: str,
        *,
        category: str | None = None,
        tag: str | None = None,
        auth: str | None = None,
        limit: int = 10,
    ) -> list[APIEntry]:
        terms = [term for term in query.lower().replace("/", " ").split() if term]
        scored: list[tuple[int, APIEntry]] = []
        for entry in self.entries:
            if category and category.lower() not in entry.category.lower():
                continue
            if tag and tag.lower() not in {existing.lower() for existing in entry.tags}:
                continue
            if auth and entry.auth.lower() != auth.lower():
                continue
            text = entry.searchable_text
            score = sum(text.count(term) for term in terms)
            if query and score == 0:
                continue
            scored.append((score, entry))
        scored.sort(key=lambda pair: (-pair[0], pair[1].name))
        return [entry for _, entry in scored[:limit]]

    def statuses(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for entry in self.entries:
            counts[entry.status] = counts.get(entry.status, 0) + 1
        return dict(sorted(counts.items()))


class CategoryTaxonomy:
    """The controlled vocabulary every catalog entry's category must resolve to."""

    def __init__(self, categories: list[CategoryEntry]) -> None:
        self.categories = categories
        self.by_id = {category.id: category for category in categories}

    @classmethod
    def load(cls, path: Path | str = DEFAULT_CATEGORIES_PATH) -> CategoryTaxonomy:
        raw_categories = json.loads(Path(path).read_text(encoding="utf-8"))
        categories = [CategoryEntry.model_validate(raw) for raw in raw_categories]
        counts: dict[str, int] = {}
        for category in categories:
            counts[category.id] = counts.get(category.id, 0) + 1
        duplicates = sorted(cid for cid, count in counts.items() if count > 1)
        if duplicates:
            raise ValueError(f"Duplicate category ids: {duplicates}")
        return cls(categories)

    def get(self, category_id: str) -> CategoryEntry:
        try:
            return self.by_id[category_id]
        except KeyError as exc:
            raise KeyError(f"Unknown category id: {category_id}") from exc

    def hints_for(self, category_id: str) -> list[str]:
        category = self.by_id.get(category_id)
        return category.query_hints if category else []

    def unknown_categories(self, catalog: Catalog) -> list[dict[str, str]]:
        """Catalog entries whose category is not part of the taxonomy."""
        return [
            {"api": entry.id, "category": entry.category}
            for entry in catalog.entries
            if entry.category not in self.by_id
        ]

    def unknown_tags(self, catalog: Catalog) -> list[dict[str, str]]:
        """Catalog entry tags that no taxonomy slug backs."""
        return [
            {"api": entry.id, "tag": tag}
            for entry in catalog.entries
            for tag in entry.tags
            if tag not in self.by_id
        ]


class ProfileRegistry:
    """Named research modes that drive planner scoring."""

    def __init__(self, profiles: dict[str, ResearchProfile]) -> None:
        self.profiles = profiles

    @classmethod
    def load(cls, path: Path | str = DEFAULT_PROFILES_PATH) -> ProfileRegistry:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls({name: ResearchProfile.model_validate(body) for name, body in raw.items()})

    def get(self, name: str | None) -> ResearchProfile:
        if name is None:
            name = DEFAULT_PROFILE
        try:
            return self.profiles[name]
        except KeyError as exc:
            known = ", ".join(sorted(self.profiles))
            raise KeyError(f"Unknown research profile: {name}. Known profiles: {known}") from exc

    def unknown_categories(self, taxonomy: CategoryTaxonomy) -> list[dict[str, str]]:
        """Profile category weights that no taxonomy slug backs."""
        return [
            {"profile": name, "category": category}
            for name, profile in sorted(self.profiles.items())
            for category in sorted(profile.category_weights)
            if category not in taxonomy.by_id
        ]
