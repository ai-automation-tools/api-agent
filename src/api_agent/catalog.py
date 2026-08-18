from __future__ import annotations

import json
from pathlib import Path

from api_agent.models import APIEntry

DEFAULT_SEED_PATH = Path("config/api_registry.seed.json")
DEFAULT_LOCAL_PATH = Path("config/api_registry.local.json")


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
        auth: str | None = None,
        limit: int = 10,
    ) -> list[APIEntry]:
        terms = [term for term in query.lower().replace("/", " ").split() if term]
        scored: list[tuple[int, APIEntry]] = []
        for entry in self.entries:
            if category and category.lower() not in entry.category.lower():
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

