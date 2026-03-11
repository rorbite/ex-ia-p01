from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class NewsItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    url: str
    source: str
    published_at: datetime | None
    content: str | None
    raw_data: dict[str, Any] | None
    collected_at: datetime
    theme_id: int
    channel_id: int | None
