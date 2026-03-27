from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Lesson, Module, User, UserLessonCompletion
from app.schemas.progress import ExerciseResultIn, ProgressOut
from app.services.progress_service import add_exercise_xp, complete_lesson, count_total_lessons, get_or_create_stats

router = APIRouter(prefix="/users/me/progress", tags=["progress"])


@router.get("", response_model=ProgressOut)
def get_progress(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> ProgressOut:
    stats = get_or_create_stats(db, user)
    completed_ids = list(
        db.scalars(
            select(UserLessonCompletion.lesson_id).where(UserLessonCompletion.user_id == user.id)
        ).all()
    )
    total = count_total_lessons(db)
    ratio = 0.0 if total == 0 else len(completed_ids) / total
    return ProgressOut(
        completed_lesson_ids=completed_ids,
        total_lessons=total,
        xp=stats.xp or 0,
        streak_days=stats.streak_days or 0,
        completion_ratio=ratio,
    )


@router.post("/lessons/{lesson_id}/complete")
def mark_lesson_complete(
    lesson_id: str,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    if db.get(Lesson, lesson_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    complete_lesson(db, user, lesson_id)
    db.commit()
    return {"ok": True}


@router.post("/exercise")
def post_exercise_result(
    body: ExerciseResultIn,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> dict:
    if db.get(Lesson, body.lesson_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    add_exercise_xp(db, user, body.correct, body.total)
    db.commit()
    return {"ok": True}
