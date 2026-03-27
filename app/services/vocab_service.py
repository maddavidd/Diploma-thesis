from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import User, UserFlashcard, VocabEntry


def ensure_flashcards(db: Session, user: User) -> None:
    existing = db.scalar(
        select(UserFlashcard.id).where(UserFlashcard.user_id == user.id).limit(1)
    )
    if existing is not None:
        return
    rows = db.scalars(select(VocabEntry)).all()
    now = datetime.now(timezone.utc)
    for v in rows:
        lesson_id = v.lesson_id
        card_id = f"{lesson_id}_{v.word}"
        db.add(
            UserFlashcard(
                user_id=user.id,
                card_id=card_id,
                word=v.word,
                translation=v.translation,
                next_review=now,
                interval_days=0,
            )
        )
    db.flush()


def review_card(db: Session, user: User, card_id: str, known_well: bool) -> None:
    row = db.scalar(
        select(UserFlashcard).where(
            UserFlashcard.user_id == user.id,
            UserFlashcard.card_id == card_id,
        )
    )
    if row is None:
        return
    now = datetime.now(timezone.utc)
    interval = row.interval_days or 0
    if known_well:
        interval = 1 if interval <= 0 else min(interval * 2, 60)
    else:
        interval = 1
    row.interval_days = interval
    row.next_review = now + timedelta(days=interval)
