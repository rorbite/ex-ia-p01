from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.channel import Channel
from app.models.theme import Theme
from app.schemas.channel import ChannelCreate, ChannelRead, ChannelUpdate

router = APIRouter(prefix="/channels", tags=["channels"])


@router.post("", response_model=ChannelRead, status_code=201)
def create_channel(payload: ChannelCreate, db: Session = Depends(get_db)):
    if db.query(Channel).filter(Channel.name == payload.name).first():
        raise HTTPException(status_code=409, detail="Channel already exists")
    channel = Channel(**payload.model_dump())
    db.add(channel)
    db.commit()
    db.refresh(channel)
    return channel


@router.get("", response_model=list[ChannelRead])
def list_channels(db: Session = Depends(get_db)):
    return db.query(Channel).order_by(Channel.id).all()


@router.get("/{channel_id}", response_model=ChannelRead)
def get_channel(channel_id: int, db: Session = Depends(get_db)):
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return channel


@router.patch("/{channel_id}", response_model=ChannelRead)
def update_channel(
    channel_id: int, payload: ChannelUpdate, db: Session = Depends(get_db)
):
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(channel, field, value)
    db.commit()
    db.refresh(channel)
    return channel


@router.post("/seed", response_model=list[ChannelRead], status_code=200)
def seed_channels(db: Session = Depends(get_db)):
    """Idempotently create the default channels (Google, Facebook, Twitter)."""
    defaults = [
        {"name": "Google", "channel_type": "google", "config": {}},
        {"name": "Facebook", "channel_type": "facebook", "config": {}},
        {"name": "Twitter", "channel_type": "twitter", "config": {}},
    ]
    seeded: list[Channel] = []
    for item in defaults:
        existing = db.query(Channel).filter(Channel.name == item["name"]).first()
        if existing:
            seeded.append(existing)
        else:
            ch = Channel(**item)
            db.add(ch)
            seeded.append(ch)
    db.commit()
    for ch in seeded:
        db.refresh(ch)
    return seeded


# --- N:N association: theme <-> channel ---


@router.get("/{channel_id}/themes", response_model=list[int])
def list_channel_themes(channel_id: int, db: Session = Depends(get_db)):
    channel = db.get(Channel, channel_id)
    if not channel:
        raise HTTPException(status_code=404, detail="Channel not found")
    return [t.id for t in channel.themes]
