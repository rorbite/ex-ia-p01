"""Facebook collector via Graph API.

Uses the FACEBOOK_ACCESS_TOKEN env-var to search public Pages matching
the query and fetches their most recent posts.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime, timezone

import httpx

from app.services.collectors.base import CollectedItem, NewsCollector

logger = logging.getLogger(__name__)

GRAPH_BASE = "https://graph.facebook.com/v21.0"


class FacebookCollector(NewsCollector):
    def __init__(self, access_token: str | None = None):
        self.access_token = access_token or os.getenv("FACEBOOK_ACCESS_TOKEN", "")

    # ------------------------------------------------------------------
    def collect(self, query: str, max_results: int = 10) -> list[CollectedItem]:
        if not self.access_token:
            logger.warning("Facebook: no access token configured — skipping")
            return []

        pages = self._search_pages(query, limit=min(max_results, 5))
        items: list[CollectedItem] = []
        remaining = max_results

        for page in pages:
            if remaining <= 0:
                break
            posts = self._get_page_posts(page["id"], limit=remaining)
            for post in posts:
                pub_dt = None
                if post.get("created_time"):
                    pub_dt = datetime.fromisoformat(
                        post["created_time"].replace("+0000", "+00:00")
                    )

                message = post.get("message", "")
                title = message[:120] + ("…" if len(message) > 120 else "") if message else page.get("name", "")
                permalink = post.get("permalink_url", f"https://facebook.com/{post.get('id', '')}")

                items.append(
                    CollectedItem(
                        title=title,
                        url=permalink,
                        source="facebook",
                        published_at=pub_dt,
                        content=message or None,
                        raw_data={"page_id": page["id"], "page_name": page.get("name"), "post": post},
                    )
                )
                remaining -= 1

        logger.info("Facebook: collected %d items for query=%r", len(items), query)
        return items

    # ------------------------------------------------------------------
    def _search_pages(self, query: str, limit: int = 5) -> list[dict]:
        try:
            resp = httpx.get(
                f"{GRAPH_BASE}/pages/search",
                params={"q": query, "limit": limit, "access_token": self.access_token},
                timeout=15,
            )
            resp.raise_for_status()
            return resp.json().get("data", [])
        except httpx.HTTPStatusError as exc:
            logger.warning("Facebook page search failed: %s — %s", exc.response.status_code, exc.response.text[:300])
            return []
        except httpx.RequestError as exc:
            logger.warning("Facebook page search error: %s", exc)
            return []

    def _get_page_posts(self, page_id: str, limit: int = 5) -> list[dict]:
        try:
            resp = httpx.get(
                f"{GRAPH_BASE}/{page_id}/feed",
                params={
                    "fields": "id,message,created_time,permalink_url",
                    "limit": limit,
                    "access_token": self.access_token,
                },
                timeout=15,
            )
            resp.raise_for_status()
            return resp.json().get("data", [])
        except httpx.HTTPStatusError as exc:
            logger.warning("Facebook feed for page %s failed: %s", page_id, exc.response.status_code)
            return []
        except httpx.RequestError as exc:
            logger.warning("Facebook feed error for page %s: %s", page_id, exc)
            return []
