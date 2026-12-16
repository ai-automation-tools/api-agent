from __future__ import annotations

import re
from typing import Any, ClassVar
from urllib.parse import quote

import httpx

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

# Advisory IDs are letters, digits and dashes (GHSA-xxxx-xxxx-xxxx, PYSEC-2026-1, CVE-2024-3094,
# RUSTSEC-2024-0001, GO-2024-2687). Rejecting anything else keeps the ID a single path segment.
VULN_ID = re.compile(r"^[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)+$")
MAX_REFERENCES = 10


class OsvAdapter(APIAdapter):
    """Passive lookup of one OSV.dev open-source vulnerability record by ID."""

    api_id: ClassVar[str] = "osv"
    base_url: ClassVar[str] = "https://api.osv.dev"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "get_vulnerability": OperationSpec(
            name="get_vulnerability",
            description=(
                "Get the OSV record for one advisory ID (GHSA, PYSEC, RUSTSEC, GO, CVE, ...): "
                "affected packages, fixed versions, aliases, and references."
            ),
            required_params=["q"],
            optional_params=[],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "get_vulnerability":
            raise ValueError(f"Unsupported OSV operation: {operation}")

        vuln_id = str(params["q"]).strip()
        if not VULN_ID.match(vuln_id):
            raise ValueError(f"OSV takes an advisory ID like GHSA-q2x7-8rv6-6q7h; got {vuln_id!r}.")

        # OSV answers an unknown ID with 404, so an empty result is a warning, not an error.
        try:
            payload, source_url = await self._get_json(f"/v1/vulns/{quote(vuln_id, safe='')}")
        except httpx.HTTPStatusError as exc:
            if exc.response.status_code != 404:
                raise
            return make_envelope(
                source_api=self.api_id,
                source_url=f"{self.base_url}/v1/vulns/{quote(vuln_id, safe='')}",
                query={"q": vuln_id},
                records=[],
                warnings=[f"No OSV record for {vuln_id}."],
            )

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": vuln_id},
            records=[self._record(payload)],
            warnings=[],
            raw_payload=payload,
        )

    @staticmethod
    def _record(item: dict[str, Any]) -> dict[str, Any]:
        affected = []
        for entry in item.get("affected") or []:
            package = entry.get("package") or {}
            fixed = [
                event["fixed"]
                for rng in entry.get("ranges") or []
                for event in rng.get("events") or []
                if "fixed" in event
            ]
            affected.append(
                {"ecosystem": package.get("ecosystem"), "package": package.get("name"), "fixed_versions": fixed}
            )
        database = item.get("database_specific") or {}
        return {
            "id": item.get("id"),
            "summary": item.get("summary"),
            "aliases": item.get("aliases") or [],
            "published": item.get("published"),
            "modified": item.get("modified"),
            "severity_label": database.get("severity"),
            "cvss": [
                {"type": s.get("type"), "vector": s.get("score")} for s in item.get("severity") or []
            ],
            "cwe_ids": database.get("cwe_ids") or [],
            "affected": affected,
            "references": [r.get("url") for r in (item.get("references") or [])[:MAX_REFERENCES]],
        }
