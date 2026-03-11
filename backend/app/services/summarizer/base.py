from __future__ import annotations

from abc import ABC, abstractmethod


class Summarizer(ABC):
    """Interface that every summarization backend must implement."""

    @abstractmethod
    def summarize(self, theme_name: str, news_texts: list[str]) -> str:
        """Return a textual summary for *theme_name* given a list of news excerpts."""
