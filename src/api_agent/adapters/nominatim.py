from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class NominatimAdapter(APIAdapter):
    api_id: ClassVar[str] = "nominatim"
    base_url: ClassVar[str] = "https://nominatim.openstreetmap.org"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_places": OperationSpec(
            name="search_places",
            description="Search OpenStreetMap places by free-text query.",
            required_params=["q"],
            optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_places":
            raise ValueError(f"Unsupported Nominatim operation: {operation}")

        query = str(params["q"])
        limit = int(params.get("limit", 5))
        payload, source_url = await self._get_json(
            "/search",
            params={"q": query, "format": "jsonv2", "limit": limit},
            headers={"User-Agent": "api-agent/0.1 (research; contact: local-development)"},
        )
        records = [
            {
                "display_name": item.get("display_name"),
                "lat": item.get("lat"),
                "lon": item.get("lon"),
                "category": item.get("category"),
                "type": item.get("type"),
                "importance": item.get("importance"),
            }
            for item in payload[:limit]
        ]
        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": query, "limit": limit},
            records=records,
            raw_payload=payload,
        )

