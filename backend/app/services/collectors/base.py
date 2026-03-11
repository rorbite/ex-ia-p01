from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CollectedItem:
    """Normalized result returned by every collector."""

    title: str
    url: str
    source: str
    published_at: datetime | None = None
    content: str | None = None
    raw_data: dict | None = field(default=None, repr=False)


class NewsCollector(ABC):
    """Protocol that every news-source collector must implement."""

    @abstractmethod
    def collect(self, query: str, max_results: int = 10) -> list[CollectedItem]:
        """Fetch news items matching *query*. Return up to *max_results*."""
