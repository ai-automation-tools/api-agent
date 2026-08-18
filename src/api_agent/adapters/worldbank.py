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
        ),
        "get_indicator_values": OperationSpec(
            name="get_indicator_values",
            description="Fetch World Bank indicator values for a country or country group.",
            required_params=["country", "indicator"],
            optional_params=["date", "limit", "mrv", "mrnev"],
        ),
    }

    def default_operation(self) -> str:
        return "search_indicators"

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation == "search_indicators":
            return await self._search_indicators(params)
        if operation == "get_indicator_values":
            return await self._get_indicator_values(params)
        raise ValueError(f"Unsupported World Bank operation: {operation}")

    async def _search_indicators(self, params: dict[str, Any]) -> ResultEnvelope:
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

    async def _get_indicator_values(self, params: dict[str, Any]) -> ResultEnvelope:
        country = str(params["country"]).lower()
        indicator = str(params["indicator"]).upper()
        limit = int(params.get("limit", 10))
        request_params: dict[str, Any] = {"format": "json"}
        if "mrv" not in params and "mrnev" not in params:
            request_params["per_page"] = limit
        for optional_name in ("date", "mrv", "mrnev"):
            if optional_name in params and params[optional_name] is not None:
                request_params[optional_name] = params[optional_name]

        payload, source_url = await self._get_json(
            f"/v2/country/{country}/indicator/{indicator}", params=request_params
        )
        raw_items = payload[1] if isinstance(payload, list) and len(payload) > 1 else []
        records = [
            {
                "country": item.get("country", {}).get("value"),
                "country_id": item.get("country", {}).get("id"),
                "countryiso3code": item.get("countryiso3code"),
                "indicator_id": item.get("indicator", {}).get("id"),
                "indicator_name": item.get("indicator", {}).get("value"),
                "date": item.get("date"),
                "value": item.get("value"),
                "unit": item.get("unit"),
                "obs_status": item.get("obs_status"),
                "decimal": item.get("decimal"),
            }
            for item in raw_items[:limit]
        ]

        query = {"country": country, "indicator": indicator, "limit": limit}
        for optional_name in ("date", "mrv", "mrnev"):
            if optional_name in request_params:
                query[optional_name] = request_params[optional_name]

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query,
            records=records,
            warnings=[] if records else ["No indicator values found for the requested country."],
            raw_payload=payload,
        )
