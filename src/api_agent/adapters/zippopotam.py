from __future__ import annotations

from typing import Any, ClassVar

import httpx

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class ZippopotamAdapter(APIAdapter):
    """Postal/ZIP code to place name, region, and coordinate lookup."""

    api_id: ClassVar[str] = "zippopotam"
    base_url: ClassVar[str] = "https://api.zippopotam.us"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "lookup_postal_code": OperationSpec(
            name="lookup_postal_code",
            description="Resolve a country's postal/ZIP code to place names, region, and coordinates.",
            required_params=["country", "postal_code"],
            optional_params=[],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "lookup_postal_code":
            raise ValueError(f"Unsupported Zippopotam operation: {operation}")

        country = str(params["country"]).strip()
        postal_code = str(params["postal_code"]).strip()
        query = {"country": country, "postal_code": postal_code}

        try:
            payload, source_url = await self._get_json(f"/{country}/{postal_code}")
        except httpx.HTTPStatusError as exc:
            # An unrecognized postal code is a normal "no match", not an adapter failure.
            if exc.response.status_code != 404:
                raise
            return make_envelope(
                source_api=self.api_id,
                source_url=str(exc.response.url),
                query=query,
                records=[],
                warnings=[f"No place found for {country!r} postal code {postal_code!r}."],
            )

        records = [
            {
                "place_name": place.get("place name"),
                "state": place.get("state"),
                "state_abbreviation": place.get("state abbreviation"),
                "latitude": place.get("latitude"),
                "longitude": place.get("longitude"),
                "country": payload.get("country"),
                "country_abbreviation": payload.get("country abbreviation"),
                "post_code": payload.get("post code"),
            }
            for place in payload.get("places", [])
        ]

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query,
            records=records,
            raw_payload=payload,
        )
