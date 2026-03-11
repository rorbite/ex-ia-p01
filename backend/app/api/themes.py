import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.channel import Channel
from app.models.news_item import NewsItem
from app.models.summary import Summary
from app.models.theme import Theme
from app.schemas.channel import ChannelRead
from app.schemas.news_item import NewsItemRead
from app.schemas.summary import SummaryRead
from app.schemas.theme import ThemeCreate, ThemeRead
from app.services.collectors import get_collector
from app.services.summarizer import OpenAISummarizer

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/themes", tags=["themes"])


@router.post("", response_model=ThemeRead, status_code=201)
def create_theme(payload: ThemeCreate, db: Session = Depends(get_db)):
    if db.query(Theme).filter(Theme.name == payload.name).first():
        raise HTTPException(status_code=409, detail="Theme already exists")
    theme = Theme(name=payload.name, description=payload.description)
    db.add(theme)
    db.commit()
    db.refresh(theme)
    return theme


@router.get("", response_model=list[ThemeRead])
def list_themes(db: Session = Depends(get_db)):
    return db.query(Theme).order_by(Theme.id).all()


@router.get("/{theme_id}", response_model=ThemeRead)
def get_theme(theme_id: int, db: Session = Depends(get_db)):
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return theme


@router.delete("/{theme_id}", status_code=204)
def delete_theme(theme_id: int, db: Session = Depends(get_db)):
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    db.delete(theme)
    db.commit()


# --- N:N association: theme <-> channel ---


@router.get("/{theme_id}/channels", response_model=list[ChannelRead])
def list_theme_channels(theme_id: int, db: Session = Depends(get_db)):
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return theme.channels


@router.post("/{theme_id}/channels/{channel_id}", status_code=204)
def associate_channel_to_theme(
    theme_id: int, channel_id: int, db: Session = Depends(get_db)
):
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    if channel in theme.channels:
        raise HTTPException(status_code=409, detail="Association already exists")
    theme.channels.append(channel)
    db.commit()


@router.delete("/{theme_id}/channels/{channel_id}", status_code=204)
def disassociate_channel_from_theme(
    theme_id: int, channel_id: int, db: Session = Depends(get_db)
):
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    if channel not in theme.channels:
        raise HTTPException(status_code=404, detail="Association not found")
    theme.channels.remove(channel)
    db.commit()


# --- News collection ---


@router.post("/{theme_id}/collect", response_model=list[NewsItemRead])
def collect_news(theme_id: int, db: Session = Depends(get_db)):
    """Trigger news collection for a theme across all its active channels."""
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")

    if not theme.channels:
        raise HTTPException(
            status_code=400,
            detail="Theme has no channels associated — add channels first",
        )

    collected: list[NewsItem] = []
    errors: list[str] = []

    for channel in theme.channels:
        if not channel.active:
            continue
        collector = get_collector(channel.channel_type)
        if collector is None:
            errors.append(f"No collector for channel type '{channel.channel_type}'")
            continue
        try:
            items = collector.collect(theme.name)
        except Exception:
            logger.exception("Collector %s failed for theme %r", channel.channel_type, theme.name)
            errors.append(f"Collector '{channel.channel_type}' raised an error")
            continue

        for item in items:
            news = NewsItem(
                title=item.title,
                url=item.url,
                source=item.source,
                published_at=item.published_at,
                content=item.content,
                raw_data=item.raw_data,
                theme_id=theme.id,
                channel_id=channel.id,
            )
            db.add(news)
            collected.append(news)

    db.commit()
    for n in collected:
        db.refresh(n)

    if errors:
        logger.warning("Collection for theme %d had errors: %s", theme_id, errors)

    return collected


@router.get("/{theme_id}/news", response_model=list[NewsItemRead])
def list_theme_news(theme_id: int, db: Session = Depends(get_db)):
    """Return all collected news items for a theme, newest first."""
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return (
        db.query(NewsItem)
        .filter(NewsItem.theme_id == theme_id)
        .order_by(NewsItem.collected_at.desc())
        .all()
    )


# --- Summarization ---

_summarizer = OpenAISummarizer()


@router.post("/{theme_id}/summarize", response_model=SummaryRead)
def summarize_theme(theme_id: int, db: Session = Depends(get_db)):
    """Generate a summary for a theme based on its collected news."""
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")

    news_items = (
        db.query(NewsItem)
        .filter(NewsItem.theme_id == theme_id)
        .order_by(NewsItem.collected_at.desc())
        .limit(50)
        .all()
    )
    if not news_items:
        raise HTTPException(
            status_code=400,
            detail="No news items to summarize — collect news first",
        )

    texts = [
        f"{n.title}. {n.content}" if n.content else n.title
        for n in news_items
    ]

    try:
        summary_text = _summarizer.summarize(theme.name, texts)
    except Exception:
        logger.exception("Summarization failed for theme %d", theme_id)
        raise HTTPException(status_code=502, detail="Summarization service error")

    summary = Summary(text=summary_text, theme_id=theme.id)
    summary.news_items = list(news_items)
    db.add(summary)
    db.commit()
    db.refresh(summary)
    return summary


@router.get("/{theme_id}/summaries", response_model=list[SummaryRead])
def list_theme_summaries(theme_id: int, db: Session = Depends(get_db)):
    """Return all summaries for a theme, newest first."""
    theme = db.get(Theme, theme_id)
    if not theme:
        raise HTTPException(status_code=404, detail="Theme not found")
    return (
        db.query(Summary)
        .filter(Summary.theme_id == theme_id)
        .order_by(Summary.created_at.desc())
        .all()
    )
