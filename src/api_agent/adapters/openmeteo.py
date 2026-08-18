from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class OpenMeteoAdapter(APIAdapter):
    api_id: ClassVar[str] = "openmeteo"
    base_url: ClassVar[str] = "https://api.open-meteo.com"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "forecast": OperationSpec(
            name="forecast",
            description="Fetch weather forecast by latitude and longitude.",
            required_params=["latitude", "longitude"],
            optional_params=["days"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "forecast":
            raise ValueError(f"Unsupported Open-Meteo operation: {operation}")

        days = int(params.get("days", 3))
        query_params = {
            "latitude": float(params["latitude"]),
            "longitude": float(params["longitude"]),
            "current": "temperature_2m,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_sum",
            "forecast_days": days,
            "timezone": "UTC",
        }
        payload, source_url = await self._get_json("/v1/forecast", params=query_params)
        records = [
            {
                "current": payload.get("current", {}),
                "current_units": payload.get("current_units", {}),
                "daily": payload.get("daily", {}),
                "daily_units": payload.get("daily_units", {}),
            }
        ]
        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query_params,
            records=records,
            raw_payload=payload,
        )

