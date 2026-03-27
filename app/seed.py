import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ContentBlock, Course, Lesson, Module, VocabEntry
from app.services.serialize import content_block_from_json, exercise_from_json


def seed_courses_if_empty(db: Session, courses_json: Path) -> bool:
    if db.scalar(select(Course).limit(1)) is not None:
        return False
    if not courses_json.is_file():
        raise FileNotFoundError(f"courses.json not found: {courses_json}")
    data = json.loads(courses_json.read_text(encoding="utf-8"))
    for c in data["courses"]:
        db.add(
            Course(
                id=c["id"],
                title=c["title"],
                level=c["level"],
                description=c.get("description", ""),
            )
        )
        for mi, m in enumerate(c["modules"]):
            db.add(
                Module(
                    id=m["id"],
                    course_id=c["id"],
                    title=m["title"],
                    sort_order=mi,
                )
            )
            for li, les in enumerate(m["lessons"]):
                db.add(
                    Lesson(
                        id=les["id"],
                        module_id=m["id"],
                        title=les["title"],
                        duration_minutes=les["durationMinutes"],
                        sort_order=li,
                    )
                )
                for bi, block in enumerate(les.get("blocks", [])):
                    bt, title, body = content_block_from_json(block)
                    db.add(
                        ContentBlock(
                            lesson_id=les["id"],
                            block_type=bt,
                            title=title,
                            body=body,
                            sort_order=bi,
                        )
                    )
                for ei, ex in enumerate(les.get("exercises", [])):
                    db.add(exercise_from_json(les["id"], ex["id"], ex, ei))
                for vi, voc in enumerate(les.get("vocabulary", [])):
                    db.add(
                        VocabEntry(
                            lesson_id=les["id"],
                            word=voc["word"],
                            translation=voc["translation"],
                            sort_order=vi,
                        )
                    )
    db.commit()
    return True
