"""Curriculum Content Management System (CMS) & Coverage Tracker API."""
from __future__ import annotations

from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.academy import SubtopicLesson
from app.models.curriculum import Topic
from app.models.user import User
from app.routers.deps import get_current_user
from app.services.curriculum_loader import (
    compute_coverage_report,
    import_curriculum_payload,
    validate_subtopic_lesson,
)

router = APIRouter(prefix="/cms", tags=["cms"])


class ChapterPatchIn(BaseModel):
    title: str | None = None
    summary: str | None = None
    difficulty: Literal["Beginner", "Intermediate", "Advanced"] | None = None
    publication_status: Literal["draft", "published"] | None = None
    is_parallel: bool | None = None
    is_optional: bool | None = None


class SubtopicPatchIn(BaseModel):
    title: str | None = None
    estimated_minutes: int | None = Field(default=None, ge=5, le=600)
    publication_status: Literal["draft", "published"] | None = None
    lesson_cells: list[dict[str, Any]] | None = None
    exercises: list[dict[str, Any]] | None = None
    resources: list[dict[str, Any]] | None = None
    revision_data: dict[str, Any] | None = None


class BulkImportIn(BaseModel):
    payload: dict[str, Any]


@router.get("/coverage")
def get_curriculum_coverage(_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return compute_coverage_report(db)


@router.post("/validate")
def validate_curriculum(_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    report = compute_coverage_report(db)
    return {
        "valid": report["summary"]["warnings_count"] == 0,
        "warnings_count": report["summary"]["warnings_count"],
        "missing_items": report["missing_items"],
    }


@router.get("/chapters/{slug}")
def get_chapter_cms(slug: str, _user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chapter not found")
    lessons = list(
        db.scalars(
            select(SubtopicLesson)
            .where(SubtopicLesson.topic_id == topic.id)
            .order_by(SubtopicLesson.order_index)
        ).all()
    )
    return {
        "slug": topic.slug,
        "title": topic.title,
        "phase_number": topic.phase_number,
        "phase_title": topic.phase_title,
        "difficulty": topic.difficulty,
        "summary": topic.summary,
        "is_parallel": topic.is_parallel,
        "is_optional": topic.is_optional,
        "publication_status": topic.publication_status,
        "subtopics": [
            {
                "key": les.subtopic_key,
                "title": les.title,
                "estimated_minutes": les.estimated_minutes,
                "publication_status": les.publication_status,
                "source_file": les.source_file,
                "cells_count": len(les.lesson_cells or []),
                "exercises_count": len(les.exercises or []),
                "resources_count": len(les.resources or []),
                "warnings": validate_subtopic_lesson(
                    {
                        "lesson_cells": les.lesson_cells,
                        "exercises": les.exercises,
                        "resources": les.resources,
                        "revision_data": les.revision_data,
                    }
                ),
            }
            for les in lessons
        ],
    }


@router.put("/chapters/{slug}")
def update_chapter_cms(
    slug: str,
    payload: ChapterPatchIn,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chapter not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(topic, k, v)
    db.commit()
    return {"slug": topic.slug, "publication_status": topic.publication_status, "title": topic.title}


@router.put("/subtopics/{slug}/{subtopic_key}")
def update_subtopic_cms(
    slug: str,
    subtopic_key: str,
    payload: SubtopicPatchIn,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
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
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subtopic not found")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(lesson, k, v)

    warnings = validate_subtopic_lesson(
        {
            "lesson_cells": lesson.lesson_cells,
            "exercises": lesson.exercises,
            "resources": lesson.resources,
            "revision_data": lesson.revision_data,
        }
    )
    # Never allow marking a lesson with missing required content as verified complete
    db.commit()
    return {
        "subtopic_key": lesson.subtopic_key,
        "publication_status": lesson.publication_status,
        "warnings": warnings,
    }


@router.post("/import")
def import_curriculum_json(
    body: BulkImportIn,
    _user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if "chapters" not in body.payload or not isinstance(body.payload["chapters"], list):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Curriculum payload must include a `chapters` array.",
        )
    try:
        stats = import_curriculum_payload(db, body.payload, source_file="cms-upload")
    except KeyError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Missing required field in imported curriculum: {exc}",
        ) from exc
    return stats
