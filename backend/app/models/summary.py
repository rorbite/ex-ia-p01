from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Table, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

summary_news_items = Table(
    "summary_news_items",
    Base.metadata,
    Column(
        "summary_id",
        ForeignKey("summaries.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "news_item_id",
        ForeignKey("news_items.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Summary(Base):
    __tablename__ = "summaries"

    id: Mapped[int] = mapped_column(primary_key=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    theme_id: Mapped[int] = mapped_column(
        ForeignKey("themes.id", ondelete="CASCADE"), nullable=False
    )

    theme: Mapped["Theme"] = relationship(back_populates="summaries")  # noqa: F821
    news_items: Mapped[list["NewsItem"]] = relationship(  # noqa: F821
        secondary=summary_news_items,
    )
