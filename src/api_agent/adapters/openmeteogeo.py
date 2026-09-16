from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class OpenMeteoGeocodingAdapter(APIAdapter):
    """Place-name search backed by the GeoNames gazetteer, served by Open-Meteo.

    Separate from OpenMeteoAdapter because geocoding lives on its own host, and
    base_url is per-adapter. Unlike Nominatim this has no mandatory User-Agent and
    no 1-request-per-second cap, so it is the no-auth anchor for `geo-places`.
    """

    api_id: ClassVar[str] = "openmeteogeo"
    base_url: ClassVar[str] = "https://geocoding-api.open-meteo.com"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_places": OperationSpec(
            name="search_places",
            description="Search places by name and return coordinates, country, and timezone.",
            required_params=["q"],
            optional_params=["limit", "language", "country_code"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_places":
            raise ValueError(f"Unsupported Open-Meteo geocoding operation: {operation}")

        name = str(params["q"]).strip()
        limit = int(params.get("limit", 5))
        language = str(params.get("language", "en"))
        query: dict[str, Any] = {"q": name, "limit": limit, "language": language}

        request_params: dict[str, Any] = {
            "name": name,
            "count": limit,
            "language": language,
            "format": "json",
        }
        country_code = params.get("country_code")
        if country_code:
            request_params["countryCode"] = str(country_code).upper()
            query["country_code"] = request_params["countryCode"]

        payload, source_url = await self._get_json("/v1/search", params=request_params)

        # A no-match response is a 200 with the "results" key absent entirely,
        # not an empty list and not an error status.
        results = payload.get("results")
        if not results:
            return make_envelope(
                source_api=self.api_id,
                source_url=source_url,
                query=query,
                records=[],
                warnings=[f"No place found for {name!r}."],
                raw_payload=payload,
            )

        records = [
            {
                "name": item.get("name"),
                "latitude": item.get("latitude"),
                "longitude": item.get("longitude"),
                "country": item.get("country"),
                "country_code": item.get("country_code"),
                "admin1": item.get("admin1"),
                "admin2": item.get("admin2"),
                "timezone": item.get("timezone"),
                "population": item.get("population"),
                "elevation": item.get("elevation"),
                "feature_code": item.get("feature_code"),
            }
            # "postcodes" is dropped: one city can carry 50+ entries and swamp a summary.
            # The full item stays in the cached raw payload.
            for item in results[:limit]
        ]

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query,
            records=records,
            raw_payload=payload,
        )
