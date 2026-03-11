"""Twitter/X collector via API v2 recent-search endpoint.

Uses the TWITTER_BEARER_TOKEN env-var.
"""

from __future__ import annotations

import logging
import os
from datetime import datetime, timezone

import httpx

from app.services.collectors.base import CollectedItem, NewsCollector

logger = logging.getLogger(__name__)

SEARCH_URL = "https://api.twitter.com/2/tweets/search/recent"


class TwitterCollector(NewsCollector):
    def __init__(self, bearer_token: str | None = None):
        self.bearer_token = bearer_token or os.getenv("TWITTER_BEARER_TOKEN", "")

    def collect(self, query: str, max_results: int = 10) -> list[CollectedItem]:
        if not self.bearer_token:
            logger.warning("Twitter: no bearer token configured — skipping")
            return []

        api_max = max(10, min(max_results, 100))

        try:
            resp = httpx.get(
                SEARCH_URL,
                params={
                    "query": query,
                    "max_results": api_max,
                    "tweet.fields": "created_at,author_id,text",
                },
                headers={"Authorization": f"Bearer {self.bearer_token}"},
                timeout=15,
            )
            resp.raise_for_status()
        except httpx.HTTPStatusError as exc:
            logger.warning(
                "Twitter search failed: %s — %s",
                exc.response.status_code,
                exc.response.text[:300],
            )
            return []
        except httpx.RequestError as exc:
            logger.warning("Twitter search error: %s", exc)
            return []

        data = resp.json()
        tweets = data.get("data", [])

        items: list[CollectedItem] = []
        for tweet in tweets[:max_results]:
            pub_dt = None
            if tweet.get("created_at"):
                pub_dt = datetime.fromisoformat(tweet["created_at"].replace("Z", "+00:00"))

            tweet_id = tweet.get("id", "")
            author = tweet.get("author_id", "")
            url = f"https://twitter.com/{author}/status/{tweet_id}" if tweet_id else ""

            items.append(
                CollectedItem(
                    title=tweet.get("text", "")[:120],
                    url=url,
                    source="twitter",
                    published_at=pub_dt,
                    content=tweet.get("text"),
                    raw_data=tweet,
                )
            )

        logger.info("Twitter: collected %d items for query=%r", len(items), query)
        return items
