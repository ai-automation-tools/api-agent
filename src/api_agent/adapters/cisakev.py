from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope

# CISA does not ask for a specific User-Agent, but every other .gov adapter here identifies
# itself, so this one does too rather than looking like an anonymous scraper.
USER_AGENT = "api-agent/0.1 (research; contact: local-development)"
KEV_FEED_PATH = "/sites/default/files/feeds/known_exploited_vulnerabilities.json"


class CisaKevAdapter(APIAdapter):
    """Passive lookup against CISA's Known Exploited Vulnerabilities catalog."""

    api_id: ClassVar[str] = "cisakev"
    base_url: ClassVar[str] = "https://www.cisa.gov"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_known_exploited": OperationSpec(
            name="search_known_exploited",
            description=(
                "Search the CISA Known Exploited Vulnerabilities catalog by CVE ID, vendor, "
                "product, or vulnerability name keyword."
            ),
            required_params=["q"],
            optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_known_exploited":
            raise ValueError(f"Unsupported CISA KEV operation: {operation}")

        query = str(params["q"]).strip()
        limit = int(params.get("limit", 10))

        # The catalog ships as one file with no server-side search, so the whole
        # thing comes back and matching happens locally, the same shape as SEC EDGAR.
        payload, source_url = await self._get_json(KEV_FEED_PATH, headers={"User-Agent": USER_AGENT})

        needle = query.lower()
        matches = [item for item in payload.get("vulnerabilities", []) if self._matches(needle, item)]
        records = [self._record(item) for item in matches[:limit]]

        warnings = []
        if not records:
            warnings.append(f"No known-exploited-vulnerability record matched {query!r}.")
        elif len(matches) > limit:
            warnings.append(f"Showing {limit} of {len(matches)} matches.")

        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": query, "limit": limit},
            records=records,
            warnings=warnings,
            raw_payload=payload,
        )

    @staticmethod
    def _matches(needle: str, item: dict[str, Any]) -> bool:
        if needle == str(item.get("cveID", "")).lower():
            return True
        haystacks = (item.get("vendorProject"), item.get("product"), item.get("vulnerabilityName"))
        return any(needle in str(field).lower() for field in haystacks if field)

    @staticmethod
    def _record(item: dict[str, Any]) -> dict[str, Any]:
        cve_id = item.get("cveID")
        return {
            "cve_id": cve_id,
            "vendor_project": item.get("vendorProject"),
            "product": item.get("product"),
            "vulnerability_name": item.get("vulnerabilityName"),
            "date_added": item.get("dateAdded"),
            "due_date": item.get("dueDate"),
            "required_action": item.get("requiredAction"),
            "known_ransomware_campaign_use": item.get("knownRansomwareCampaignUse"),
            "notes": item.get("notes"),
            "nvd_url": f"https://nvd.nist.gov/vuln/detail/{cve_id}" if cve_id else None,
        }
