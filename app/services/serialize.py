import json

from app.models import Course, Exercise, Lesson, Module


def lesson_to_detail(lesson: Lesson) -> dict:
    blocks = [
        {"type": b.block_type, "title": b.title, "body": b.body}
        for b in sorted(lesson.blocks, key=lambda x: x.sort_order)
    ]
    exercises = [_exercise_to_dict(e) for e in sorted(lesson.exercises, key=lambda x: x.sort_order)]
    vocabulary = [
        {"word": v.word, "translation": v.translation}
        for v in sorted(lesson.vocabulary, key=lambda x: x.sort_order)
    ]
    return {
        "id": lesson.id,
        "title": lesson.title,
        "durationMinutes": lesson.duration_minutes,
        "blocks": blocks,
        "exercises": exercises,
        "vocabulary": vocabulary,
    }


def _exercise_to_dict(ex: Exercise) -> dict:
    if ex.ex_type == "multiple_choice":
        opts = json.loads(ex.options_json or "[]")
        return {
            "id": ex.id,
            "type": "multiple_choice",
            "question": ex.question or "",
            "options": opts,
            "correctIndex": ex.correct_index,
        }
    return {
        "id": ex.id,
        "type": "fill_blank",
        "sentence": ex.sentence or "",
        "answer": ex.answer or "",
    }


def course_to_detail(course: Course) -> dict:
    mods = sorted(course.modules, key=lambda x: x.sort_order)
    return {
        "id": course.id,
        "title": course.title,
        "level": course.level,
        "description": course.description,
        "modules": [module_to_detail(m) for m in mods],
    }


def module_to_detail(mod: Module) -> dict:
    lessons = [lesson_to_detail(les) for les in sorted(mod.lessons, key=lambda x: x.sort_order)]
    return {
        "id": mod.id,
        "title": mod.title,
        "lessons": lessons,
    }


def content_block_from_json(b: dict) -> tuple[str, str, str]:
    return b["type"], b["title"], b["body"]


def exercise_from_json(
    lesson_id: str,
    exercise_id: str,
    data: dict,
    sort_order: int,
) -> Exercise:
    t = data["type"]
    if t == "multiple_choice":
        return Exercise(
            id=exercise_id,
            lesson_id=lesson_id,
            ex_type="multiple_choice",
            question=data.get("question"),
            options_json=json.dumps(data.get("options", [])),
            correct_index=data.get("correctIndex"),
            sentence=None,
            answer=None,
            sort_order=sort_order,
        )
    return Exercise(
        id=exercise_id,
        lesson_id=lesson_id,
        ex_type="fill_blank",
        question=None,
        options_json=None,
        correct_index=None,
        sentence=data.get("sentence"),
        answer=data.get("answer"),
        sort_order=sort_order,
    )
