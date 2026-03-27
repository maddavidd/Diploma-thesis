from datetime import datetime

from pydantic import BaseModel


class FlashcardOut(BaseModel):
    id: str
    word: str
    translation: str
    next_review: datetime
    interval_days: int
    model_config = {"from_attributes": True}


class VocabularyOut(BaseModel):
    cards: list[FlashcardOut]


class VocabReviewIn(BaseModel):
    card_id: str
    known_well: bool
