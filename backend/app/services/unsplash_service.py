from __future__ import annotations

from typing import Any, Optional

import logging

import requests

logger = logging.getLogger(__name__)


class UnsplashService:
    def __init__(self, access_key: str) -> None:
        self.access_key = access_key.strip()
        self.base_url = "https://api.unsplash.com"

    def get_photo_url(self, query: str) -> Optional[str]:
        return self.get_photo_url_from_queries([query])

    def get_photo_url_from_queries(self, queries: list[str]) -> Optional[str]:
        return self.get_ranked_photo_url(queries)

    def get_ranked_photo_url(
        self,
        queries: list[str],
        preferred_terms: list[str] | None = None,
    ) -> Optional[str]:
        if not self.access_key:
            return None

        try:
            normalized_terms = [term.strip().lower() for term in preferred_terms or [] if term.strip()]

            for query in queries:
                if not query.strip():
                    continue

                results = self._search(query)
                if not results:
                    continue

                if not normalized_terms:
                    return self._extract_photo_url(results[0])

                ranked = sorted(
                    results,
                    key=lambda photo: self._score_photo(photo, normalized_terms),
                    reverse=True,
                )
                best_photo = ranked[0]
                if self._score_photo(best_photo, normalized_terms) > 0:
                    return self._extract_photo_url(best_photo)
                return self._extract_photo_url(results[0])
            return None
        except Exception as exc:  # noqa: BLE001
            logger.warning("Unsplash query failed: %s", exc)
            return None

    def _search(self, query: str) -> list[dict[str, Any]]:
        response = requests.get(
            f"{self.base_url}/search/photos",
            params={
                "query": query,
                "per_page": 6,
                "orientation": "landscape",
                "content_filter": "high",
                "order_by": "relevant",
                "client_id": self.access_key,
            },
            timeout=10,
        )
        response.raise_for_status()
        payload = response.json()
        return payload.get("results", [])

    def _extract_photo_url(self, photo: dict[str, Any]) -> Optional[str]:
        urls = photo.get("urls", {})
        return urls.get("regular") or urls.get("full") or urls.get("small")

    def _score_photo(self, photo: dict[str, Any], preferred_terms: list[str]) -> int:
        searchable_text = self._searchable_text(photo)
        score = 0
        for term in preferred_terms:
            if term in searchable_text:
                score += 10
            else:
                parts = [part for part in term.replace("'", " ").split() if part]
                matched_parts = sum(1 for part in parts if part in searchable_text)
                score += matched_parts * 2

        likes = int(photo.get("likes") or 0)
        score += min(likes // 50, 5)
        return score

    def _searchable_text(self, photo: dict[str, Any]) -> str:
        tags = " ".join(
            tag.get("title", "")
            for tag in photo.get("tags", [])
            if isinstance(tag, dict)
        )
        tags_preview = " ".join(
            tag.get("title", "")
            for tag in photo.get("tags_preview", [])
            if isinstance(tag, dict)
        )
        location = photo.get("location") or {}
        text_chunks = [
            photo.get("description", ""),
            photo.get("alt_description", ""),
            location.get("title", ""),
            location.get("name", ""),
            location.get("city", ""),
            location.get("country", ""),
            tags,
            tags_preview,
        ]
        return " ".join(chunk for chunk in text_chunks if chunk).lower()
