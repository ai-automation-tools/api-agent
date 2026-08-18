from __future__ import annotations

from typing import Any, ClassVar

from api_agent.adapters.base import APIAdapter
from api_agent.models import OperationSpec, ResultEnvelope
from api_agent.normalizer import make_envelope


class OpenLibraryAdapter(APIAdapter):
    api_id: ClassVar[str] = "openlibrary"
    base_url: ClassVar[str] = "https://openlibrary.org"
    operations: ClassVar[dict[str, OperationSpec]] = {
        "search_books": OperationSpec(
            name="search_books",
            description="Search Open Library books by free-text query.",
            required_params=["q"],
            optional_params=["limit"],
        )
    }

    async def run(self, operation: str, params: dict[str, Any]) -> ResultEnvelope:
        if operation != "search_books":
            raise ValueError(f"Unsupported Open Library operation: {operation}")

        query = str(params["q"])
        limit = int(params.get("limit", 5))
        payload, source_url = await self._get_json("/search.json", params={"q": query, "limit": limit})
        records = [
            {
                "title": doc.get("title"),
                "author_name": doc.get("author_name", []),
                "first_publish_year": doc.get("first_publish_year"),
                "edition_count": doc.get("edition_count"),
                "key": doc.get("key"),
            }
            for doc in payload.get("docs", [])[:limit]
        ]
        return make_envelope(
            source_api=self.api_id,
            source_url=source_url,
            query={"q": query, "limit": limit},
            records=records,
            raw_payload=payload,
        )

