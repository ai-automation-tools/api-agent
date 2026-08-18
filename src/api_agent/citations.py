from __future__ import annotations

from api_agent.models import ResultEnvelope


def citation_lines(envelopes: list[ResultEnvelope]) -> list[str]:
    lines: list[str] = []
    for envelope in envelopes:
        timestamp = envelope.retrieved_at.isoformat()
        lines.append(f"{envelope.source_api}: {envelope.source_url} (retrieved {timestamp})")
    return lines

