from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Lesson, User, UserLessonCompletion, UserStats


def get_or_create_stats(db: Session, user: User) -> UserStats:
    stats = db.get(UserStats, user.id)
    if stats is None:
        stats = UserStats(user_id=user.id, xp=0, streak_days=0, last_study_date=None)
        db.add(stats)
        db.flush()
    return stats


def touch_streak(db: Session, user: User) -> None:
    stats = get_or_create_stats(db, user)
    today = date.today()
    last = stats.last_study_date
    streak = stats.streak_days or 0
    if last is None:
        stats.last_study_date = today
        stats.streak_days = 1
        return
    diff = (today - last).days
    if diff == 0:
        stats.streak_days = 1 if streak == 0 else streak
    elif diff == 1:
        stats.streak_days = streak + 1
    else:
        stats.streak_days = 1
    stats.last_study_date = today


def count_total_lessons(db: Session) -> int:
    return int(db.scalar(select(func.count()).select_from(Lesson)) or 0)


def complete_lesson(db: Session, user: User, lesson_id: str) -> None:
    exists = db.scalar(
        select(UserLessonCompletion).where(
            UserLessonCompletion.user_id == user.id,
            UserLessonCompletion.lesson_id == lesson_id,
        )
    )
    if exists is not None:
        return
    db.add(
        UserLessonCompletion(
            user_id=user.id,
            lesson_id=lesson_id,
            completed_at=datetime.now(timezone.utc),
        )
    )
    stats = get_or_create_stats(db, user)
    stats.xp = (stats.xp or 0) + 40
    touch_streak(db, user)


def add_exercise_xp(db: Session, user: User, correct: int, total: int) -> None:
    bonus = min(correct * 5, 500)
    stats = get_or_create_stats(db, user)
    stats.xp = (stats.xp or 0) + bonus
    touch_streak(db, user)
