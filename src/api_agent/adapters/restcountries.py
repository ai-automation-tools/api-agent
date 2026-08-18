from __future__ import annotations

import os
from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class RestCountriesAdapter(APIAdapter):
    api_id: ClassVar[str] = "restcountries"
    base_url: ClassVar[str] = "https://api.restcountries.com"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_country": OperationSpec(
            name="search_country",
            description="Search country profiles by country name.",
            required_params=["name"],
            optional_params=["full_text"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_country":
            raise ValueError(f"Unsupported REST Countries operation: {operation}")

        api_key = os.getenv("RESTCOUNTRIES_API_KEY")
        if not api_key:
            raise RuntimeError("REST Countries v5 requires RESTCOUNTRIES_API_KEY.")

        name = str(params["name"])
        query_params = {
            "response_fields": (
                "names.common,names.official,codes.alpha_2,codes.alpha_3,capitals,"
                "region,subregion,population,area,languages,currencies"
            )
        }
        payload, source_url = await self._get_json(
            f"/countries/v5/names.common/{name}",
            params=query_params,
            headers={"Authorization": f"Bearer {api_key}"},
        )
        raw_items = payload.get("data", {}).get("objects", []) if isinstance(payload, dict) else []
        records = [
            {
                "common_name": item.get("names", {}).get("common"),
                "official_name": item.get("names", {}).get("official"),
                "cca2": item.get("codes", {}).get("alpha_2"),
                "cca3": item.get("codes", {}).get("alpha_3"),
                "capital": item.get("capitals", []),
                "region": item.get("region"),
                "subregion": item.get("subregion"),
                "population": item.get("population"),
                "area": item.get("area"),
                "languages": item.get("languages", {}),
                "currencies": item.get("currencies", {}),
            }
            for item in raw_items
        ]
        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"name": name, **query_params},
            records=records,
            raw_payload=payload,
        )
