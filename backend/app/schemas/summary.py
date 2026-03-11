from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, model_validator


class SummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    created_at: datetime
    theme_id: int
    news_item_ids: list[int] = []

    @model_validator(mode="before")
    @classmethod
    def _extract_news_ids(cls, data: Any) -> Any:
        if hasattr(data, "news_items"):
            data.news_item_ids = [ni.id for ni in data.news_items]  # type: ignore[union-attr]
        return data
