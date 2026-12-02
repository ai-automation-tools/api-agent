from __future__ import annotations

import math
from datetime import UTC, datetime, timedelta
from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

DEFAULT_DAYS = 7
MAX_DAYS = 365
DEFAULT_LIMIT = 10
MAX_LIMIT = 100
DEFAULT_MIN_MAGNITUDE = 4.5


class UsgsEarthquakeAdapter(APIAdapter):
    """Recent earthquakes from the USGS Earthquake Catalog (FDSN event service)."""

    api_id: ClassVar[str] = "usgs_earthquakes"
    base_url: ClassVar[str] = "https://earthquake.usgs.gov"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_earthquakes": OperationSpec(
            name="search_earthquakes",
            description="List recent earthquakes at or above a magnitude, largest first.",
            required_params=[],
            optional_params=["min_magnitude", "days", "limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_earthquakes":
            raise ValueError(f"Unsupported USGS operation: {operation}")

        try:
            min_magnitude = float(params.get("min_magnitude", DEFAULT_MIN_MAGNITUDE))
            days = int(params.get("days", DEFAULT_DAYS))
            limit = int(params.get("limit", DEFAULT_LIMIT))
        except (TypeError, ValueError):
            raise ValueError("USGS min_magnitude must be a number; days and limit whole numbers.") from None
        if not math.isfinite(min_magnitude):
            raise ValueError("USGS min_magnitude must be a finite number.")
        if not 1 <= days <= MAX_DAYS:
            raise ValueError(f"USGS days must be between 1 and {MAX_DAYS}; got {days}.")
        limit = max(1, min(limit, MAX_LIMIT))

        start = (datetime.now(UTC) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S")
        payload, source_url = await self._get_json(
            "/fdsnws/event/1/query",
            params={
                "format": "geojson",
                "starttime": start,
                "minmagnitude": min_magnitude,
                "orderby": "magnitude",
                "limit": limit,
            },
        )

        records = [self._record(feature) for feature in payload.get("features", [])]
        warnings = []
        if not records:
            warnings.append(f"No earthquakes at M{min_magnitude:g} or above in the last {days} days.")

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"min_magnitude": min_magnitude, "days": days, "limit": limit},
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _record(feature: dict[str, Any]) -> dict[str, Any]:
        props = feature.get("properties") or {}
        coords = (feature.get("geometry") or {}).get("coordinates") or [None, None, None]
        longitude, latitude, depth_km = (list(coords) + [None, None, None])[:3]
        millis = props.get("time")
        time = (
            datetime.fromtimestamp(millis / 1000, UTC).isoformat(timespec="seconds")
            if isinstance(millis, int | float)
            else None
        )
        return {
            "event_id": feature.get("id"),
            "magnitude": props.get("mag"),
            "place": props.get("place"),
            "time": time,
            "latitude": latitude,
            "longitude": longitude,
            "depth_km": depth_km,
            "tsunami_flag": bool(props.get("tsunami")),
            "alert": props.get("alert"),
            "url": props.get("url"),
        }
