from __future__ import annotations

import re
from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

USER_AGENT = "api-agent/0.1 (research; contact: local-development)"
CVE_ID = re.compile(r"^CVE-\d{4}-\d{4,}$")
# The endpoint puts CVE IDs in the query string; cap the batch so the URL stays short.
MAX_CVES = 30


class EpssAdapter(APIAdapter):
    """Passive lookup of FIRST.org EPSS exploit-prediction scores by CVE ID."""

    api_id: ClassVar[str] = "epss"
    base_url: ClassVar[str] = "https://api.first.org"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "get_epss_scores": OperationSpec(
            name="get_epss_scores",
            description=(
                "Get the EPSS exploitation probability and percentile for one or more "
                "comma-separated CVE IDs."
            ),
            required_params=["q"],
            optional_params=[],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "get_epss_scores":
            raise ValueError(f"Unsupported EPSS operation: {operation}")

        raw = str(params["q"])
        cves = [part.strip().upper() for part in raw.split(",") if part.strip()]
        bad = [cve for cve in cves if not CVE_ID.match(cve)]
        if not cves or bad:
            raise ValueError(f"EPSS takes CVE IDs like CVE-2024-3094; got {bad or raw!r}.")
        if len(cves) > MAX_CVES:
            raise ValueError(f"EPSS lookup accepts at most {MAX_CVES} CVE IDs per call.")

        payload, source_url = await self._get_json(
            "/data/v1/epss", params={"cve": ",".join(cves)}, headers={"User-Agent": USER_AGENT}
        )

        records = [self._record(item) for item in payload.get("data", [])]
        found = {record["cve_id"] for record in records}
        warnings = [f"No EPSS score published for {cve}." for cve in cves if cve not in found]

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": ",".join(cves)},
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _record(item: dict[str, Any]) -> dict[str, Any]:
        # The API serves scores as strings; convert so callers can compare them.
        def number(value: Any) -> float | None:
            try:
                return float(value)
            except (TypeError, ValueError):
                return None

        return {
            "cve_id": item.get("cve"),
            "epss": number(item.get("epss")),
            "percentile": number(item.get("percentile")),
            "score_date": item.get("date"),
        }
