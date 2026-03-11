"""Google News collector via RSS feed.

Google Custom Search API credentials are not required — this collector
parses the publicly available Google News RSS endpoint.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from urllib.parse import quote_plus

import feedparser

from app.services.collectors.base import CollectedItem, NewsCollector

logger = logging.getLogger(__name__)

_RSS_BASE = "https://news.google.com/rss/search?q={query}&hl=pt-BR&gl=BR&ceid=BR:pt-419"


class GoogleRSSCollector(NewsCollector):
    def collect(self, query: str, max_results: int = 10) -> list[CollectedItem]:
        url = _RSS_BASE.format(query=quote_plus(query))
        logger.info("Google RSS: fetching %s", url)

        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            logger.warning("Google RSS: feed parse error — %s", feed.bozo_exception)
            return []

        items: list[CollectedItem] = []
        for entry in feed.entries[:max_results]:
            pub_dt = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                pub_dt = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)

            items.append(
                CollectedItem(
                    title=entry.get("title", ""),
                    url=entry.get("link", ""),
                    source="google",
                    published_at=pub_dt,
                    content=entry.get("summary", None),
                    raw_data={
                        "source_name": entry.get("source", {}).get("title"),
                        "source_url": entry.get("source", {}).get("href"),
                    },
                )
            )

        logger.info("Google RSS: collected %d items for query=%r", len(items), query)
        return items
