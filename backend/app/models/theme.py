from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Theme(Base):
    __tablename__ = "themes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    description: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    channels: Mapped[list["Channel"]] = relationship(  # noqa: F821
        secondary="theme_channels", back_populates="themes"
    )

    news_items: Mapped[list["NewsItem"]] = relationship(  # noqa: F821
        back_populates="theme", cascade="all, delete-orphan"
    )

    summaries: Mapped[list["Summary"]] = relationship(  # noqa: F821
        back_populates="theme", cascade="all, delete-orphan"
    )
