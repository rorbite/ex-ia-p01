from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ChannelCreate(BaseModel):
    name: str
    channel_type: str
    config: dict[str, Any] | None = None
    active: bool = True


class ChannelUpdate(BaseModel):
    name: str | None = None
    channel_type: str | None = None
    config: dict[str, Any] | None = None
    active: bool | None = None


class ChannelRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    channel_type: str
    config: dict[str, Any] | None
    active: bool
    created_at: datetime
    updated_at: datetime
