from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

# SEC asks every automated caller to identify itself with a contact address.
USER_AGENT = "api-agent/0.1 (research; contact: local-development)"


class SecEdgarAdapter(APIAdapter):
    """SEC EDGAR company records: name or ticker to CIK."""

    api_id: ClassVar[str] = "secedgar"
    base_url: ClassVar[str] = "https://www.sec.gov"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_companies": OperationSpec(
            name="search_companies",
            description="Resolve a company name or ticker to its SEC CIK identifier.",
            required_params=["q"],
            optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_companies":
            raise ValueError(f"Unsupported SEC EDGAR operation: {operation}")

        query = str(params["q"]).strip()
        limit = int(params.get("limit", 10))

        # EDGAR publishes the ticker-to-CIK map as one file with no search endpoint,
        # so the whole index comes back and the match happens here.
        payload, source_url = await self._get_json(
            "/files/company_tickers.json", headers={"User-Agent": USER_AGENT}
        )

        scored = []
        for item in payload.values():
            score = self._match_score(query, item)
            if score:
                scored.append((score, str(item.get("title", "")), item))
        scored.sort(key=lambda row: (-row[0], row[1]))

        records = [self._record(item) for _, _, item in scored[:limit]]

        warnings = []
        if not records:
            warnings.append(f"No SEC-registered company matched {query!r}.")

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": query, "limit": limit},
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _match_score(query: str, item: dict[str, Any]) -> int:
        """Rank an exact ticker above a title that starts with the query above any substring."""
        needle = query.lower()
        ticker = str(item.get("ticker", "")).lower()
        title = str(item.get("title", "")).lower()
        if ticker == needle:
            return 3
        if title.startswith(needle):
            return 2
        if needle in title or needle in ticker:
            return 1
        return 0

    @staticmethod
    def _record(item: dict[str, Any]) -> dict[str, Any]:
        cik = int(item.get("cik_str", 0))
        # Every other EDGAR endpoint keys on the zero-padded 10-digit form.
        cik_padded = f"{cik:010d}"
        return {
            "cik": cik,
            "cik_padded": cik_padded,
            "ticker": item.get("ticker"),
            "title": item.get("title"),
            "submissions_url": f"https://data.sec.gov/submissions/CIK{cik_padded}.json",
        }
