from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class FrankfurterAdapter(APIAdapter):
    """European Central Bank reference exchange rates."""

    api_id: ClassVar[str] = "frankfurter"
    base_url: ClassVar[str] = "https://api.frankfurter.dev"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "get_rates": OperationSpec(
            name="get_rates",
            description="Fetch ECB reference exchange rates for a base currency.",
            required_params=["base"],
            optional_params=["symbols", "date"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "get_rates":
            raise ValueError(f"Unsupported Frankfurter operation: {operation}")

        base = str(params["base"]).upper()
        symbols = self._normalize_symbols(params.get("symbols"))
        # The API dates its own response, so a date is a path segment, not a filter.
        date = str(params["date"]) if params.get("date") else "latest"

        request_params: dict[str, Any] = {"base": base}
        if symbols:
            request_params["symbols"] = ",".join(symbols)

        payload, source_url = await self._get_json(f"/v1/{date}", params=request_params)

        rates = payload.get("rates", {})
        records = [
            {
                "base": payload.get("base", base),
                "quote": quote,
                "rate": rate,
                "date": payload.get("date"),
                "amount": payload.get("amount", 1.0),
            }
            for quote, rate in sorted(rates.items())
        ]

        warnings = []
        missing = sorted(set(symbols) - set(rates)) if symbols else []
        if missing:
            warnings.append(f"No rate returned for requested symbols: {', '.join(missing)}")
        if not records:
            warnings.append("No exchange rates returned for the requested base currency.")

        query: dict[str, Any] = {"base": base, "date": date}
        if symbols:
            query["symbols"] = symbols

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query,
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _normalize_symbols(symbols: Any) -> list[str]:
        """Accept either a comma-separated string or a list of currency codes."""
        if not symbols:
            return []
        if isinstance(symbols, str):
            symbols = symbols.split(",")
        return [str(symbol).strip().upper() for symbol in symbols if str(symbol).strip()]
