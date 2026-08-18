from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class WorldBankAdapter(APIAdapter):
    api_id: ClassVar[str] = "worldbank"
    base_url: ClassVar[str] = "https://api.worldbank.org"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_indicators": OperationSpec(
            name="search_indicators",
            description="Search World Bank indicators by text.",
            required_params=["q"],
            optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_indicators":
            raise ValueError(f"Unsupported World Bank operation: {operation}")

        query = str(params["q"]).lower()
        limit = int(params.get("limit", 10))
        payload, source_url = await self._get_json(
            "/v2/indicator", params={"format": "json", "per_page": 250}
        )
        raw_items = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
        records = []
        for item in raw_items:
            haystack = " ".join(
                [
                    str(item.get("id", "")),
                    str(item.get("name", "")),
                    str(item.get("sourceNote", "")),
                ]
            ).lower()
            if query in haystack or any(term in haystack for term in query.split()):
                records.append(
                    {
                        "id": item.get("id"),
                        "name": item.get("name"),
                        "source": item.get("source", {}).get("value"),
                        "source_note": item.get("sourceNote"),
                        "topics": item.get("topics", []),
                    }
                )
            if len(records) >= limit:
                break

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": query, "limit": limit},
            records=records,
            warnings=[] if records else ["No matching indicators found on the first result page."],
            raw_payload=payload,
        )

