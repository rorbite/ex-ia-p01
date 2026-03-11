"""Map channel_type strings to concrete NewsCollector instances."""

from __future__ import annotations

from app.services.collectors.base import NewsCollector
from app.services.collectors.facebook import FacebookCollector
from app.services.collectors.google import GoogleRSSCollector
from app.services.collectors.twitter import TwitterCollector

_COLLECTORS: dict[str, NewsCollector] = {
    "google": GoogleRSSCollector(),
    "facebook": FacebookCollector(),
    "twitter": TwitterCollector(),
}


def get_collector(channel_type: str) -> NewsCollector | None:
    """Return the collector for *channel_type*, or ``None`` if unsupported."""
    return _COLLECTORS.get(channel_type)
