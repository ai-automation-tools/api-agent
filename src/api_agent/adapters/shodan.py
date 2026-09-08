from __future__ import annotations

from ipaddress import ip_address
from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter, KeyedAPIError
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class ShodanAdapter(APIAdapter):
    api_id: ClassVar[str] = "shodan"
    base_url: ClassVar[str] = "https://api.shodan.io"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "lookup_host": OperationSpec(
            name="lookup_host", description="Look up stored host metadata without banners or scans.",
            required_params=["ip"],
        )
    }

    def default_params_for_query(self, query: str, operation: str | None = None) -> dict[str, Any]:
        # Only an explicit address can drive a lookup; do not infer a target from prose.
        try:
            return {"ip": str(ip_address(query.strip()))}
        except ValueError:
            return {}

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "lookup_host":
            raise ValueError(f"Unsupported Shodan operation: {operation}")
        address = str(ip_address(str(params["ip"]).strip()))
        key = self.require_env(
            "SHODAN_API_KEY", setup_hint="Check host-lookup access at https://account.shodan.io/"
        )
        path = f"/shodan/host/{address}"
        try:
            payload, source_url = await self._get_keyed_json(
                path, params={"minify": "true"}, key_param="key", key=key,
            )
        except KeyedAPIError as exc:
            if exc.status_code != 404:
                raise
            return make_envelope(
                source_api=self.api_id, source_url=f"{self.base_url}{path}?minify=true",
                query={"ip": address}, records=[],
                warnings=["No stored Shodan information found for this IP."],
            )
        record = {field: payload.get(field) for field in (
            "ip_str", "org", "isp", "asn", "country_code", "country_name", "city", "last_update",
        )}
        for field in ("ports", "hostnames", "domains", "tags"):
            record[field] = payload.get(field) or []
        return make_envelope(
            source_api=self.api_id, source_url=source_url, query={"ip": address},
            records=[record], warnings=["Stored observations may not reflect current host exposure."],
            raw_payload=payload,
        )
