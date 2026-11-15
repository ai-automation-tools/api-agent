from __future__ import annotations

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

QUERY_LOG_PATH = Path("data/query_log/index.json")


class QueryLog:
    """A history of research queries: what was asked, which APIs answered it, and when.

    Kept separate from `ResultStore` (one row per envelope) and the raw payload cache
    under `data/result_cache/` (one file per fetched response): this is one row per
    research invocation, linking a query back to the result IDs it produced.
    """

    def __init__(self, path: Path | str = QUERY_LOG_PATH) -> None:
        self.path = Path(path)

    def record(
        self,
        *,
        query: str,
        profile: str | None,
        selected_apis: list[str],
        result_ids: list[str],
    ) -> str:
        entries = self._load()
        logged_at = datetime.now(UTC).isoformat()
        # Windows' clock can return the same microsecond twice; entries never shrink, so
        # the running count keeps two back-to-back identical records distinct.
        query_id = self._query_id(query, profile, selected_apis, result_ids, f"{logged_at}#{len(entries)}")
        entries[query_id] = {
            "query": query,
            "profile": profile,
            "selected_apis": selected_apis,
            "result_ids": result_ids,
            "logged_at": logged_at,
        }
        self._write(entries)
        return query_id

    def list_recent(self, limit: int = 20) -> dict[str, Any]:
        items = [{"query_id": query_id, **entry} for query_id, entry in self._load().items()]
        items.sort(key=lambda item: (item["logged_at"], item["query_id"]), reverse=True)
        limited = items[:limit]
        return {"total": len(items), "returned": len(limited), "queries": limited}

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, payload: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def _query_id(
        query: str,
        profile: str | None,
        selected_apis: list[str],
        result_ids: list[str],
        logged_at: str,
    ) -> str:
        # logged_at (microsecond resolution) makes every invocation distinct, even a
        # literal repeat of the same query against the same sources.
        key = {
            "query": query,
            "profile": profile,
            "selected_apis": selected_apis,
            "result_ids": result_ids,
            "logged_at": logged_at,
        }
        digest = hashlib.sha256(json.dumps(key, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return f"query_{digest}"
