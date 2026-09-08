from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class FredAdapter(APIAdapter):
    api_id: ClassVar[str] = "fred"
    base_url: ClassVar[str] = "https://api.stlouisfed.org"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_series": OperationSpec(
            name="search_series", description="Find FRED series metadata, not observations.",
            required_params=["q"], optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_series":
            raise ValueError(f"Unsupported FRED operation: {operation}")
        query = str(params["q"]).strip()
        limit = int(params.get("limit", 10))
        if not query or not 1 <= limit <= 1000:
            raise ValueError("FRED requires non-empty q and limit between 1 and 1000.")
        key = self.require_env(
            "FRED_API_KEY", setup_hint="Get a key at https://fred.stlouisfed.org/docs/api/api_key.html"
        )
        payload, source_url = await self._get_keyed_json(
            "/fred/series/search", params={"search_text": query, "file_type": "json", "limit": limit},
            key_param="api_key", key=key,
        )
        records = [
            {field: item.get(field) for field in (
                "id", "title", "frequency", "units", "seasonal_adjustment",
                "observation_start", "observation_end", "last_updated", "notes",
            )}
            for item in payload.get("seriess", [])[:limit]
        ]
        warnings = []
        if not records:
            warnings.append("No FRED series matched the search.")
        elif payload.get("count", len(records)) > len(records):
            warnings.append(f"Showing {len(records)} of {payload['count']} matching series.")
        return make_envelope(
            source_api=self.api_id, source_url=source_url, query={"q": query, "limit": limit},
            records=records, warnings=warnings, raw_payload=payload,
        )
