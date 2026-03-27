from pydantic import BaseModel, Field


class ProgressOut(BaseModel):
    completed_lesson_ids: list[str]
    total_lessons: int
    xp: int
    streak_days: int
    completion_ratio: float


class ExerciseResultIn(BaseModel):
    lesson_id: str
    correct: int = Field(ge=0)
    total: int = Field(ge=1)
