from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from api_agent.models import ResultEnvelope


def make_envelope(
    *,
    source_api: str,
    source_url: str,
    query: dict[str, Any],
    records: list[dict[str, Any]],
    warnings: list[str] | None = None,
    raw_payload: Any | None = None,
    cache_dir: Path | str | None = "data/result_cache",
) -> ResultEnvelope:
    raw_ref = None
    if raw_payload is not None and cache_dir is not None:
        raw_ref = write_raw_payload(source_api, query, raw_payload, Path(cache_dir))

    return ResultEnvelope(
        source_api=source_api,
        source_url=source_url,
        query=query,
        records=records,
        warnings=warnings or [],
        raw_ref=raw_ref,
    )


def write_raw_payload(source_api: str, query: dict[str, Any], raw_payload: Any, cache_dir: Path) -> str:
    digest = hashlib.sha256(
        json.dumps({"source_api": source_api, "query": query}, sort_keys=True).encode("utf-8")
    ).hexdigest()[:16]
    api_dir = cache_dir / source_api
    api_dir.mkdir(parents=True, exist_ok=True)
    path = api_dir / f"{digest}.json"
    path.write_text(json.dumps(raw_payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path.as_posix()

