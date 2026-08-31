from __future__ import annotations

import re
from datetime import UTC, datetime, timedelta
from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

CVE_ID = re.compile(r"^CVE-\d{4}-\d{4,}$", re.IGNORECASE)
# NVD rejects a published-date window wider than this.
MAX_WINDOW_DAYS = 120
NVD_TIMESTAMP = "%Y-%m-%dT%H:%M:%S.000"
# Richest metric first: an entry scored under several CVSS versions reports the newest.
METRIC_KEYS = ("cvssMetricV40", "cvssMetricV31", "cvssMetricV30", "cvssMetricV2")


class NvdAdapter(APIAdapter):
    """Passive lookup of published CVE records from the NVD."""

    api_id: ClassVar[str] = "nvd"
    base_url: ClassVar[str] = "https://services.nvd.nist.gov"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_cves": OperationSpec(
            name="search_cves",
            description="Search published CVE records by keyword or fetch one by CVE ID.",
            required_params=["q"],
            optional_params=["limit", "published_since"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_cves":
            raise ValueError(f"Unsupported NVD operation: {operation}")

        query = str(params["q"]).strip()
        limit = int(params.get("limit", 10))

        request_params: dict[str, Any] = {"resultsPerPage": limit}
        if CVE_ID.match(query):
            request_params["cveId"] = query.upper()
        else:
            request_params["keywordSearch"] = query

        warnings: list[str] = []
        window = self._published_window(params.get("published_since"), warnings)
        request_params.update(window)

        payload, source_url = await self._get_json(
            "/rest/json/cves/2.0",
            params=request_params,
            headers={"User-Agent": "api-agent/0.1 (research; contact: local-development)"},
        )

        vulnerabilities = payload.get("vulnerabilities", [])
        records = [self._record(item.get("cve", {})) for item in vulnerabilities]

        total = payload.get("totalResults", len(records))
        if not records:
            warnings.append(f"No published CVE records matched {query!r}.")
        elif total > len(records):
            # Worth saying out loud: the first page is the oldest CVEs, not the newest.
            advice = "" if window else " Narrow with published_since for recent disclosures."
            warnings.append(
                f"Showing {len(records)} of {total} matches. "
                f"NVD returns CVEs in ID order, not by date.{advice}"
            )

        query_record: dict[str, Any] = {"q": query, "limit": limit}
        if window:
            query_record["published_since"] = window["pubStartDate"][:10]

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query=query_record,
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _published_window(published_since: Any, warnings: list[str]) -> dict[str, str]:
        """NVD needs both ends of a published-date window, and caps it at 120 days."""
        if not published_since:
            return {}
        start = datetime.fromisoformat(str(published_since)).replace(tzinfo=UTC)
        end = datetime.now(UTC)
        if end - start > timedelta(days=MAX_WINDOW_DAYS):
            start = end - timedelta(days=MAX_WINDOW_DAYS)
            warnings.append(
                f"NVD caps a published-date window at {MAX_WINDOW_DAYS} days; "
                f"searched from {start.date().isoformat()} instead."
            )
        return {
            "pubStartDate": start.strftime(NVD_TIMESTAMP),
            "pubEndDate": end.strftime(NVD_TIMESTAMP),
        }

    @classmethod
    def _record(cls, cve: dict[str, Any]) -> dict[str, Any]:
        cve_id = cve.get("id")
        metric = cls._best_metric(cve.get("metrics", {}))
        return {
            "cve_id": cve_id,
            "published": cve.get("published"),
            "last_modified": cve.get("lastModified"),
            "status": cve.get("vulnStatus"),
            "description": cls._english_description(cve.get("descriptions", [])),
            "cvss_version": metric.get("version"),
            "base_score": metric.get("baseScore"),
            "severity": metric.get("baseSeverity") or metric.get("severity"),
            "vector_string": metric.get("vectorString"),
            "weaknesses": [
                description.get("value")
                for weakness in cve.get("weaknesses", [])
                for description in weakness.get("description", [])
                if description.get("value")
            ],
            "reference_urls": [
                reference.get("url") for reference in cve.get("references", []) if reference.get("url")
            ],
            "nvd_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}" if cve_id else None,
        }

    @staticmethod
    def _best_metric(metrics: dict[str, Any]) -> dict[str, Any]:
        for key in METRIC_KEYS:
            entries = metrics.get(key) or []
            if entries:
                # CVSS v2 keeps its severity beside cvssData rather than inside it.
                return {**entries[0], **entries[0].get("cvssData", {})}
        return {}

    @staticmethod
    def _english_description(descriptions: list[dict[str, Any]]) -> str | None:
        for description in descriptions:
            if description.get("lang") == "en":
                return description.get("value")
        return descriptions[0].get("value") if descriptions else None
