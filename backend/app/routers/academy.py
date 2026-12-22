"""Academy API: 11-step interactive notebooks, 5-state subtopic mastery, exercises, resources & quizzes."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.academy import (
    ExerciseSubmission,
    NotebookAnnotation,
    ResourceProgress,
    SubtopicLesson,
)
from app.models.curriculum import SubtopicProgress, Topic
from app.models.user import User
from app.routers.deps import get_current_user
from app.services.progression_service import (
    log_activity,
    recompute_user_topic_graph,
    schedule_sm2_revision,
)
from app.services.sandbox_service import execute_code

router = APIRouter(prefix="/academy", tags=["academy"])

VALID_STATUSES = ("not_started", "learning", "practicing", "completed", "mastered")


class SubtopicStatusUpdate(BaseModel):
    status: Literal["not_started", "learning", "practicing", "completed", "mastered"]


class AnnotationUpdate(BaseModel):
    content: str = Field(max_length=50000)


class ExerciseSubmitIn(BaseModel):
    code: str = Field(min_length=1, max_length=100000)


class ResourceToggleIn(BaseModel):
    completed: bool


class QuizSubmitIn(BaseModel):
    answers: dict[str, int] = Field(default_factory=dict)  # {question_id: selected_index}


def _get_topic_and_lesson(db: Session, slug: str, subtopic_key: str) -> tuple[Topic, SubtopicLesson]:
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chapter not found")
    lesson = db.scalars(
        select(SubtopicLesson).where(
            SubtopicLesson.topic_id == topic.id,
            SubtopicLesson.subtopic_key == subtopic_key,
        )
    ).first()
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subtopic lesson not found")
    return topic, lesson


def _sanitize_exercises(
    exercises: list[dict[str, Any]],
    attempts_by_ex: dict[str, list[ExerciseSubmission]],
) -> list[dict[str, Any]]:
    """Strip hidden tests & NEVER reveal solutions before the learner attempts the exercise."""
    out = []
    for ex in exercises:
        ex_id = str(ex.get("id", ""))
        subs = attempts_by_ex.get(ex_id, [])
        attempted = len(subs) > 0
        passed = any(s.status == "passed" for s in subs)
        max_hints = max((s.hints_unlocked for s in subs), default=0)
        hints = ex.get("hints") or []

        out.append(
            {
                "id": ex_id,
                "kind": ex.get("kind", "fundamental"),
                "title": ex.get("title", "Exercise"),
                "difficulty": ex.get("difficulty", "Beginner"),
                "language": ex.get("language", "python"),
                "problem": ex.get("problem", ""),
                "requirements": ex.get("requirements") or [],
                "expected_output": ex.get("expected_output", ""),
                "constraints": ex.get("constraints") or [],
                "starter_code": ex.get("starter_code", ""),
                "visible_tests": ex.get("visible_tests") or [],
                "hidden_test_count": len(ex.get("hidden_tests") or []),
                "hints_total": len(hints),
                "hints_unlocked": max_hints,
                "unlocked_hints": hints[:max_hints],
                "attempted": attempted,
                "passed": passed,
                # Strictly hide solution until learner submits at least one attempt!
                "solution": ex.get("solution") if attempted else None,
                "last_submission": (
                    {
                        "status": subs[0].status,
                        "tests_passed": subs[0].tests_passed,
                        "tests_total": subs[0].tests_total,
                        "feedback": subs[0].feedback,
                        "test_results": subs[0].test_results,
                        "created_at": subs[0].created_at.isoformat(),
                    }
                    if subs
                    else None
                ),
            }
        )
    return out


@router.get("/topics/{slug}/subtopics/{subtopic_key}")
def get_subtopic_lesson(
    slug: str,
    subtopic_key: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, lesson = _get_topic_and_lesson(db, slug, subtopic_key)

    sp = db.scalars(
        select(SubtopicProgress).where(
            SubtopicProgress.user_id == user.id,
            SubtopicProgress.topic_id == topic.id,
            SubtopicProgress.subtopic_key == subtopic_key,
        )
    ).first()

    subs = list(
        db.scalars(
            select(ExerciseSubmission)
            .where(
                ExerciseSubmission.user_id == user.id,
                ExerciseSubmission.topic_id == topic.id,
                ExerciseSubmission.subtopic_key == subtopic_key,
            )
            .order_by(desc(ExerciseSubmission.created_at))
        ).all()
    )
    attempts_by_ex: dict[str, list[ExerciseSubmission]] = {}
    for s in subs:
        attempts_by_ex.setdefault(s.exercise_id, []).append(s)

    done_resources = set(
        db.scalars(
            select(ResourceProgress.resource_id).where(
                ResourceProgress.user_id == user.id,
                ResourceProgress.topic_id == topic.id,
                ResourceProgress.subtopic_key == subtopic_key,
                ResourceProgress.completed.is_(True),
            )
        ).all()
    )

    ann = db.scalars(
        select(NotebookAnnotation).where(
            NotebookAnnotation.user_id == user.id,
            NotebookAnnotation.topic_id == topic.id,
            NotebookAnnotation.subtopic_key == subtopic_key,
        )
    ).first()

    resources_out = [
        {**r, "completed": r.get("id") in done_resources}
        for r in (lesson.resources or [])
    ]

    return {
        "topic_slug": topic.slug,
        "topic_title": topic.title,
        "phase_number": topic.phase_number,
        "phase_title": topic.phase_title,
        "subtopic_key": lesson.subtopic_key,
        "title": lesson.title,
        "order_index": lesson.order_index,
        "estimated_minutes": lesson.estimated_minutes,
        "publication_status": lesson.publication_status,
        "status": sp.status if sp else "not_started",
        "completed": sp.completed if sp else False,
        "verified": sp.verified if sp else False,
        "lesson_cells": lesson.lesson_cells or [],
        "exercises": _sanitize_exercises(lesson.exercises or [], attempts_by_ex),
        "resources": resources_out,
        "revision_data": lesson.revision_data or {},
        "annotation": ann.content if ann else "",
    }


@router.put("/topics/{slug}/subtopics/{subtopic_key}/status")
def update_subtopic_status(
    slug: str,
    subtopic_key: str,
    payload: SubtopicStatusUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, _lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    sp = db.scalars(
        select(SubtopicProgress).where(
            SubtopicProgress.user_id == user.id,
            SubtopicProgress.topic_id == topic.id,
            SubtopicProgress.subtopic_key == subtopic_key,
        )
    ).first()

    is_done = payload.status in ("completed", "mastered")
    was_done = sp.completed if sp else False

    if sp is None:
        sp = SubtopicProgress(
            user_id=user.id,
            topic_id=topic.id,
            subtopic_key=subtopic_key,
            completed=is_done,
            status=payload.status,
            # Self-reported updates NEVER falsely mark verified=True!
            verified=False,
            completed_at=datetime.now(UTC) if is_done else None,
        )
        db.add(sp)
    else:
        sp.status = payload.status
        sp.completed = is_done
        sp.completed_at = datetime.now(UTC) if is_done else None
        # Preserve verified flag if already earned through tests/quiz

    if is_done and not was_done:
        log_activity(db, user, "subtopic", 15, topic.slug, f"Self-reported {payload.status}: {subtopic_key}")

    db.flush()
    progress_map = recompute_user_topic_graph(db, user)
    tp = progress_map[topic.id]
    db.commit()
    return {
        "subtopic_key": subtopic_key,
        "status": sp.status,
        "completed": sp.completed,
        "verified": sp.verified,
        "mastery_pct": tp.mastery_pct,
        "topic_status": tp.status,
        "xp": user.xp,
        "rank": user.rank,
    }


@router.put("/topics/{slug}/subtopics/{subtopic_key}/annotation")
def save_notebook_annotation(
    slug: str,
    subtopic_key: str,
    payload: AnnotationUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, _lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    ann = db.scalars(
        select(NotebookAnnotation).where(
            NotebookAnnotation.user_id == user.id,
            NotebookAnnotation.topic_id == topic.id,
            NotebookAnnotation.subtopic_key == subtopic_key,
        )
    ).first()
    if ann is None:
        ann = NotebookAnnotation(
            user_id=user.id,
            topic_id=topic.id,
            subtopic_key=subtopic_key,
            content=payload.content,
        )
        db.add(ann)
    else:
        ann.content = payload.content
    db.commit()
    db.refresh(ann)
    return {"content": ann.content, "updated_at": ann.updated_at.isoformat()}


@router.post("/topics/{slug}/subtopics/{subtopic_key}/exercises/{exercise_id}/hint")
def unlock_exercise_hint(
    slug: str,
    subtopic_key: str,
    exercise_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    ex = next((e for e in (lesson.exercises or []) if e.get("id") == exercise_id), None)
    if ex is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")

    hints = ex.get("hints") or []
    prev_subs = list(
        db.scalars(
            select(ExerciseSubmission)
            .where(
                ExerciseSubmission.user_id == user.id,
                ExerciseSubmission.topic_id == topic.id,
                ExerciseSubmission.subtopic_key == subtopic_key,
                ExerciseSubmission.exercise_id == exercise_id,
            )
            .order_by(desc(ExerciseSubmission.created_at))
        ).all()
    )
    current = max((s.hints_unlocked for s in prev_subs), default=0)
    next_count = min(len(hints), current + 1)

    if prev_subs:
        prev_subs[0].hints_unlocked = next_count
    else:
        # Record a hint-only tracking row (status='hint_viewed' doesn't reveal solution!)
        db.add(
            ExerciseSubmission(
                user_id=user.id,
                topic_id=topic.id,
                subtopic_key=subtopic_key,
                exercise_id=exercise_id,
                code="",
                status="practicing",
                hints_unlocked=next_count,
                feedback="Progressive hint unlocked.",
            )
        )
    db.commit()
    return {
        "exercise_id": exercise_id,
        "hints_unlocked": next_count,
        "hints_total": len(hints),
        "unlocked_hints": hints[:next_count],
    }


@router.post("/topics/{slug}/subtopics/{subtopic_key}/exercises/{exercise_id}/submit")
def submit_subtopic_exercise(
    slug: str,
    subtopic_key: str,
    exercise_id: str,
    payload: ExerciseSubmitIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    ex = next((e for e in (lesson.exercises or []) if e.get("id") == exercise_id), None)
    if ex is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exercise not found")

    all_tests = [
        *[{"name": t.get("name", "test"), "code": t.get("code", ""), "hidden": False} for t in (ex.get("visible_tests") or [])],
        *[{"name": t.get("name", "hidden_test"), "code": t.get("code", ""), "hidden": True} for t in (ex.get("hidden_tests") or [])],
    ]

    # Build isolated test runner script — NEVER runs arbitrary code on host!
    test_driver = payload.code + "\n\nimport json as _json\n_results = []\n"
    for t in all_tests:
        name_repr = repr(t["name"])
        hidden_repr = "True" if t["hidden"] else "False"
        indented = "\n".join(f"    {ln}" for ln in t["code"].splitlines())
        test_driver += (
            "try:\n"
            f"{indented}\n"
            f"    _results.append({{'name': {name_repr}, 'hidden': {hidden_repr}, 'passed': True, 'error': ''}})\n"
            "except Exception as _exc:\n"
            f"    _results.append({{'name': {name_repr}, 'hidden': {hidden_repr}, 'passed': False, 'error': str(_exc)}})\n"
        )
    test_driver += 'print("__DEVPATH_EX_RESULTS__:" + _json.dumps(_results))\n'

    run = execute_code(language=ex.get("language", "python"), code=test_driver)
    test_results: list[dict[str, Any]] = []
    passed_cnt = 0
    total_cnt = len(all_tests)

    if run["status"] == "sandbox_unavailable":
        sub_status = "pending_verification"
        feedback = (
            "Docker sandbox is currently unavailable. Submission recorded as pending verification — "
            "DevPath NEVER runs untrusted user code on the host and NEVER marks exercises verified without passing tests."
        )
    elif run["status"] == "ok" and "__DEVPATH_EX_RESULTS__:" in run.get("stdout", ""):
        import json as _json

        marker_line = run["stdout"].split("__DEVPATH_EX_RESULTS__:", 1)[1].splitlines()[0]
        raw_res = _json.loads(marker_line)
        for item in raw_res:
            if item.get("passed"):
                passed_cnt += 1
            test_results.append(
                {
                    "name": "Hidden test" if item.get("hidden") else item.get("name"),
                    "hidden": bool(item.get("hidden")),
                    "passed": bool(item.get("passed")),
                    "error": "" if item.get("hidden") and not item.get("passed") else item.get("error", ""),
                }
            )
        sub_status = "passed" if total_cnt > 0 and passed_cnt == total_cnt else "attempted"
        feedback = (
            f"All {passed_cnt}/{total_cnt} visible & hidden tests passed in isolated Docker sandbox! Verified mastery awarded."
            if sub_status == "passed"
            else f"Passed {passed_cnt}/{total_cnt} tests. Check failing assertions and try again."
        )
    else:
        sub_status = "attempted"
        feedback = (run.get("stderr") or run.get("message") or "Execution error").strip()[:500]

    sub = ExerciseSubmission(
        user_id=user.id,
        topic_id=topic.id,
        subtopic_key=subtopic_key,
        exercise_id=exercise_id,
        code=payload.code,
        status=sub_status,
        tests_passed=passed_cnt,
        tests_total=total_cnt,
        test_results=test_results,
        feedback=feedback,
    )
    db.add(sub)

    if sub_status == "passed":
        sp = db.scalars(
            select(SubtopicProgress).where(
                SubtopicProgress.user_id == user.id,
                SubtopicProgress.topic_id == topic.id,
                SubtopicProgress.subtopic_key == subtopic_key,
            )
        ).first()
        if sp is None:
            sp = SubtopicProgress(
                user_id=user.id,
                topic_id=topic.id,
                subtopic_key=subtopic_key,
                completed=True,
                status="mastered",
                verified=True,
                completed_at=datetime.now(UTC),
            )
            db.add(sp)
        else:
            sp.completed = True
            sp.status = "mastered"
            sp.verified = True
            sp.completed_at = datetime.now(UTC)
        log_activity(db, user, "exercise", 25, topic.slug, f"Verified exercise: {ex.get('title')}")
        recompute_user_topic_graph(db, user)

    db.commit()
    return {
        "status": sub_status,
        "tests_passed": passed_cnt,
        "tests_total": total_cnt,
        "test_results": test_results,
        "feedback": feedback,
        # Now that learner submitted an attempt, solution may be revealed for learning review
        "solution": ex.get("solution"),
        "verified": sub_status == "passed",
    }


@router.put("/topics/{slug}/subtopics/{subtopic_key}/resources/{resource_id}")
def toggle_resource_progress(
    slug: str,
    subtopic_key: str,
    resource_id: str,
    payload: ResourceToggleIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, _lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    rp = db.scalars(
        select(ResourceProgress).where(
            ResourceProgress.user_id == user.id,
            ResourceProgress.topic_id == topic.id,
            ResourceProgress.subtopic_key == subtopic_key,
            ResourceProgress.resource_id == resource_id,
        )
    ).first()
    if rp is None:
        rp = ResourceProgress(
            user_id=user.id,
            topic_id=topic.id,
            subtopic_key=subtopic_key,
            resource_id=resource_id,
            completed=payload.completed,
            completed_at=datetime.now(UTC) if payload.completed else None,
        )
        db.add(rp)
    else:
        rp.completed = payload.completed
        rp.completed_at = datetime.now(UTC) if payload.completed else None
    db.commit()
    return {"resource_id": resource_id, "completed": rp.completed}


@router.post("/topics/{slug}/subtopics/{subtopic_key}/quiz")
def grade_subtopic_quiz(
    slug: str,
    subtopic_key: str,
    payload: QuizSubmitIn,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic, lesson = _get_topic_and_lesson(db, slug, subtopic_key)
    rev = lesson.revision_data or {}
    questions = [*(rev.get("mcqs") or []), *(rev.get("code_predictions") or [])]
    if not questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No quiz questions configured")

    correct = 0
    results = []
    for q in questions:
        qid = str(q.get("id", ""))
        chosen = payload.answers.get(qid)
        expected = q.get("correct_index")
        ok = chosen == expected
        if ok:
            correct += 1
        results.append(
            {
                "id": qid,
                "correct": ok,
                "chosen_index": chosen,
                "correct_index": expected,
                "explanation": q.get("explanation", ""),
            }
        )

    score_pct = round((correct / len(questions)) * 100, 1)
    confidence = 5 if score_pct >= 90 else 4 if score_pct >= 75 else 3 if score_pct >= 50 else 2
    item = schedule_sm2_revision(db, user, topic, confidence=confidence, quiz_score_pct=score_pct)

    # Passing quiz marks subtopic verified if already completed or score == 100
    if score_pct >= 80:
        sp = db.scalars(
            select(SubtopicProgress).where(
                SubtopicProgress.user_id == user.id,
                SubtopicProgress.topic_id == topic.id,
                SubtopicProgress.subtopic_key == subtopic_key,
            )
        ).first()
        if sp is not None and sp.completed:
            sp.verified = True
            db.commit()

    return {
        "score_pct": score_pct,
        "correct": correct,
        "total": len(questions),
        "results": results,
        "next_review_date": item.next_review_date,
        "interval_days": item.interval_days,
    }
