from __future__ import annotations

import asyncio
from typing import Any

from api_agent.adapters import ADAPTERS
from api_agent.catalog import Catalog
from api_agent.models import ResultEnvelope
from api_agent.planner import Planner
from api_agent.query_log import QueryLog
from api_agent.result_store import ResultStore

WEATHER_COORDINATE_API = "openmeteo"
PLACE_LOOKUP_API = "openmeteogeo"
PLACE_LOOKUP_OPERATION = "search_places"
# Coordinate field names are part of choosing the place-lookup adapter, not a
# property of geocoders in general: Nominatim returns lat/lon, Open-Meteo
# geocoding returns latitude/longitude. Swap both together.
PLACE_LOOKUP_COORDINATE_FIELDS = ("latitude", "longitude")
PLACE_LOOKUP_CATEGORY = "geo-places"
WEATHER_STOPWORDS = {
    "a",
    "an",
    "are",
    "at",
    "be",
    "by",
    "conditions",
    "current",
    "daily",
    "forecast",
    "for",
    "get",
    "give",
    "humidity",
    "in",
    "is",
    "me",
    "near",
    "please",
    "rain",
    "show",
    "snow",
    "temperature",
    "the",
    "today",
    "tomorrow",
    "tonight",
    "weather",
    "week",
    "weekend",
    "weekly",
    "what",
    "whats",
    "wind",
}


class Executor:
    def __init__(
        self,
        catalog: Catalog | None = None,
        result_store: ResultStore | None = None,
        query_log: QueryLog | None = None,
    ) -> None:
        self.catalog = catalog or Catalog.load()
        self.result_store = result_store or ResultStore()
        self.query_log = query_log or QueryLog()

    async def run_api_operation(
        self,
        api_id: str,
        operation: str,
        params: dict[str, Any],
    ) -> ResultEnvelope:
        entry = self.catalog.get(api_id)
        if entry.status == "disabled":
            raise ValueError(f"API is disabled: {api_id}")
        if operation not in entry.supported_operations:
            raise ValueError(f"Operation {operation!r} is not allowlisted for {api_id}")
        adapter_cls = ADAPTERS.get(api_id)
        if adapter_cls is None:
            raise ValueError(f"No adapter registered for API id: {api_id}")
        envelope = await adapter_cls().run(operation, params)
        self.result_store.save(envelope)
        return envelope

    async def run_research_plan(
        self,
        query: str,
        *,
        profile: str | None = None,
        max_sources: int | None = None,
        require_no_auth: bool | None = None,
    ) -> list[ResultEnvelope]:
        planner = Planner(self.catalog)
        plan = planner.plan(
            query, profile=profile, max_sources=max_sources, require_no_auth=require_no_auth
        )
        envelopes: list[ResultEnvelope] = []
        seen_api_ids: set[str] = set()
        if self._plan_triggers_place_weather_chain(query, plan.selected_apis):
            # The chain geocodes the place name extracted from the query. Every other
            # place-lookup source in the same plan would be handed the raw question
            # instead ("weather in Seattle" is not a place), so it would spend a call
            # to return nothing. Suppress them up front rather than per adapter: this
            # is order-independent, and a second geocode of an already-resolved place
            # adds nothing either way.
            seen_api_ids.update(self._place_lookup_api_ids() - {PLACE_LOOKUP_API})
        for api_id in plan.selected_apis:
            if api_id in seen_api_ids:
                continue
            adapter_cls = ADAPTERS.get(api_id)
            if adapter_cls is None:
                continue
            adapter = adapter_cls()
            operation = adapter.default_operation()
            params = adapter.default_params_for_query(query, operation)
            if api_id == WEATHER_COORDINATE_API and not params:
                geocoded_envelopes = await self._run_place_weather_chain(query, envelopes)
                envelopes.extend(geocoded_envelopes)
                seen_api_ids.update(envelope.source_api for envelope in geocoded_envelopes)
                continue
            if not params:
                continue
            envelopes.append(await self.run_api_operation(api_id, operation, params))
            seen_api_ids.add(api_id)

        self.query_log.record(
            query=query,
            profile=profile,
            selected_apis=[envelope.source_api for envelope in envelopes],
            result_ids=[self.result_store.result_id(envelope) for envelope in envelopes],
        )
        return envelopes

    def _place_lookup_api_ids(self) -> set[str]:
        return {
            entry.id
            for entry in self.catalog.entries
            if entry.category == PLACE_LOOKUP_CATEGORY
        }

    def _plan_triggers_place_weather_chain(self, query: str, selected_apis: list[str]) -> bool:
        """Mirror the loop's chain condition without running anything."""
        if WEATHER_COORDINATE_API not in selected_apis:
            return False
        adapter_cls = ADAPTERS.get(WEATHER_COORDINATE_API)
        if adapter_cls is None:
            return False
        adapter = adapter_cls()
        operation = adapter.default_operation()
        return not adapter.default_params_for_query(query, operation)

    async def _run_place_weather_chain(
        self, query: str, existing_envelopes: list[ResultEnvelope]
    ) -> list[ResultEnvelope]:
        place_record = self._first_coordinate_record(existing_envelopes)
        chained: list[ResultEnvelope] = []

        if place_record is None:
            place_query = self._place_query_from_weather_query(query)
            place_envelope = await self.run_api_operation(
                PLACE_LOOKUP_API,
                PLACE_LOOKUP_OPERATION,
                {"q": place_query, "limit": 1},
            )
            chained.append(place_envelope)
            place_record = self._first_coordinate_record([place_envelope])

        if place_record is None:
            return chained

        weather_envelope = await self.run_api_operation(
            WEATHER_COORDINATE_API,
            "forecast",
            {
                "latitude": place_record[PLACE_LOOKUP_COORDINATE_FIELDS[0]],
                "longitude": place_record[PLACE_LOOKUP_COORDINATE_FIELDS[1]],
            },
        )
        chained.append(weather_envelope)
        return chained

    def _first_coordinate_record(self, envelopes: list[ResultEnvelope]) -> dict[str, Any] | None:
        for envelope in envelopes:
            if envelope.source_api != PLACE_LOOKUP_API:
                continue
            for record in envelope.records:
                if all(record.get(field) is not None for field in PLACE_LOOKUP_COORDINATE_FIELDS):
                    return record
        return None

    def _place_query_from_weather_query(self, query: str) -> str:
        terms: list[str] = []
        for token in query.replace("-", " ").split():
            cleaned = token.strip(" \t\r\n.,;:!?()[]{}\"'")
            if cleaned and cleaned.lower().replace("'", "") not in WEATHER_STOPWORDS:
                terms.append(cleaned)
        return " ".join(terms) or query


def run_sync(awaitable: Any) -> Any:
    return asyncio.run(awaitable)
