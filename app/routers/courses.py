from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Course, Lesson, Module
from app.services.serialize import course_to_detail, lesson_to_detail

router = APIRouter(prefix="/courses", tags=["courses"])


@router.get("")
def list_courses(db: Annotated[Session, Depends(get_db)]) -> list[dict]:
    rows = db.scalars(select(Course).order_by(Course.id)).all()
    out: list[dict] = []
    for c in rows:
        n = db.scalar(
            select(func.count(Lesson.id))
            .join(Module, Lesson.module_id == Module.id)
            .where(Module.course_id == c.id)
        )
        out.append(
            {
                "id": c.id,
                "title": c.title,
                "level": c.level,
                "description": c.description,
                "total_lessons": int(n or 0),
            }
        )
    return out


@router.get("/{course_id}")
def get_course(course_id: str, db: Annotated[Session, Depends(get_db)]) -> dict:
    course = db.get(Course, course_id)
    if course is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    return course_to_detail(course)


@router.get("/{course_id}/lessons/{lesson_id}")
def get_lesson(course_id: str, lesson_id: str, db: Annotated[Session, Depends(get_db)]) -> dict:
    lesson = db.get(Lesson, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    mod = lesson.module
    if mod.course_id != course_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lesson not found")
    return lesson_to_detail(lesson)
