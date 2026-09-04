from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter

from api_agent.catalog import Catalog
from api_agent.citations import build_citation_pack, citation_lines
from api_agent.models import ResultEnvelope

RESULT_HISTORY_PATH = Path("data/result_history/index.json")


class ResultStore:
    def __init__(self, path: Path | str = RESULT_HISTORY_PATH) -> None:
        self.path = Path(path)

    def save(self, envelope: ResultEnvelope) -> str:
        result_id = self.result_id(envelope)
        payload = self._load()
        payload[result_id] = envelope.model_dump(mode="json")
        self._write(payload)
        return result_id

    def get_many(self, result_ids: list[str]) -> tuple[list[ResultEnvelope], list[str]]:
        envelopes_by_id, missing = self._get_by_id(result_ids)
        envelopes = [envelopes_by_id[result_id] for result_id in result_ids if result_id in envelopes_by_id]
        return envelopes, missing

    def list_recent(self, limit: int = 20) -> dict[str, Any]:
        adapter = TypeAdapter(ResultEnvelope)
        items = []

        for result_id, record in self._load().items():
            envelope = adapter.validate_python(record)
            items.append(
                {
                    "result_id": result_id,
                    "source_api": envelope.source_api,
                    "source_url": envelope.source_url,
                    "retrieved_at": envelope.retrieved_at.isoformat(),
                    "record_count": len(envelope.records),
                    "warning_count": len(envelope.warnings),
                }
            )

        items.sort(key=lambda item: (item["retrieved_at"], item["result_id"]), reverse=True)
        limited_items = items[:limit]
        return {"total": len(items), "returned": len(limited_items), "results": limited_items}

    def summarize(self, result_ids: list[str]) -> dict[str, Any]:
        envelopes_by_id, missing = self._get_by_id(result_ids)
        results = []
        envelopes: list[ResultEnvelope] = []

        for result_id in result_ids:
            envelope = envelopes_by_id.get(result_id)
            if envelope is None:
                continue
            envelopes.append(envelope)
            results.append(
                {
                    "result_id": result_id,
                    "source_api": envelope.source_api,
                    "source_url": envelope.source_url,
                    "retrieved_at": envelope.retrieved_at.isoformat(),
                    "record_count": len(envelope.records),
                    "warnings": envelope.warnings,
                    "sample_records": envelope.records[:3],
                    "raw_ref": envelope.raw_ref,
                }
            )

        return {
            "requested_result_ids": result_ids,
            "found": len(envelopes),
            "missing": missing,
            "results": results,
            "citations": citation_lines(envelopes),
        }

    def citation_pack(self, result_ids: list[str], catalog: Catalog | None = None) -> dict[str, Any]:
        envelopes, missing = self.get_many(result_ids)
        return build_citation_pack(envelopes, missing, catalog)

    def _get_by_id(self, result_ids: list[str]) -> tuple[dict[str, ResultEnvelope], list[str]]:
        payload = self._load()
        adapter = TypeAdapter(ResultEnvelope)
        envelopes_by_id: dict[str, ResultEnvelope] = {}
        missing: list[str] = []

        for result_id in result_ids:
            record = payload.get(result_id)
            if record is None:
                missing.append(result_id)
                continue
            envelopes_by_id[result_id] = adapter.validate_python(record)

        return envelopes_by_id, missing

    def _load(self) -> dict[str, Any]:
        if not self.path.exists():
            return {}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def _write(self, payload: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

    @staticmethod
    def result_id(envelope: ResultEnvelope) -> str:
        key = envelope.model_dump(mode="json", exclude={"retrieved_at"})
        digest = hashlib.sha256(json.dumps(key, sort_keys=True).encode("utf-8")).hexdigest()[:16]
        return f"{envelope.source_api}_{digest}"