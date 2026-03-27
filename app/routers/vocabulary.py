from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import User, UserFlashcard
from app.schemas.vocab import FlashcardOut, VocabReviewIn, VocabularyOut
from app.services.vocab_service import ensure_flashcards, review_card

router = APIRouter(prefix="/users/me/vocabulary", tags=["vocabulary"])


@router.get("", response_model=VocabularyOut)
def get_vocabulary(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> VocabularyOut:
    ensure_flashcards(db, user)
    db.commit()
    rows = db.scalars(select(UserFlashcard).where(UserFlashcard.user_id == user.id)).all()
    cards = [
        FlashcardOut(
            id=r.card_id,
            word=r.word,
            translation=r.translation,
            next_review=r.next_review,
            interval_days=r.interval_days,
        )
        for r in rows
    ]
    return VocabularyOut(cards=cards)


@router.post("/review")
def post_review(
    body: VocabReviewIn,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    ensure_flashcards(db, user)
    review_card(db, user, body.card_id, body.known_well)
    db.commit()
    return {"ok": True}
