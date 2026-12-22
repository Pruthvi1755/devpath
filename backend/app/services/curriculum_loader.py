"""Structured JSON/Markdown curriculum loader, validator, and coverage tracker.

Curriculum content lives outside React in `backend/curriculum/phases/*.json`.
Loading is strictly idempotent and preserves all existing user progress records.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.academy import SubtopicLesson
from app.models.curriculum import Topic

CURRICULUM_DIR = Path(__file__).resolve().parent.parent.parent / "curriculum" / "phases"

REQUIRED_LESSON_STEPS = [
    "title",
    "what_is_it",
    "why_needed",
    "simple_explanation",
    "syntax",
    "beginner_example",
    "step_by_step",
    "real_world_usage",
    "common_mistakes",
    "best_practices",
    "quick_check",
]

PLACEHOLDER_PATTERNS = ("todo", "tbd", "lorem ipsum", "placeholder", "coming soon")


def slugify_key(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:96] or "subtopic"


def _has_placeholder(value: str) -> bool:
    low = (value or "").lower()
    return any(p in low for p in PLACEHOLDER_PATTERNS)


def validate_subtopic_lesson(lesson: dict[str, Any]) -> list[str]:
    """Validate a subtopic lesson dict and return explicit warning messages."""
    warnings: list[str] = []
    cells = lesson.get("lesson_cells") or []
    present_sections = {c.get("section") for c in cells if isinstance(c, dict) and str(c.get("content", "")).strip()}

    if not cells:
        warnings.append("Missing notebook lesson cells")
    else:
        missing = [sec for sec in REQUIRED_LESSON_STEPS if sec not in present_sections]
        if missing:
            warnings.append(f"Missing lesson step(s): {', '.join(missing[:4])}{'...' if len(missing) > 4 else ''}")
        for c in cells:
            if _has_placeholder(str(c.get("content", ""))):
                warnings.append("Contains placeholder text in lesson cells")
                break

    if not (lesson.get("exercises") or []):
        warnings.append("Missing practical exercise")
    resources = lesson.get("resources") or []
    if not any(r.get("kind") == "doc" for r in resources):
        warnings.append("Missing official documentation link")
    if not any(r.get("kind") == "video" for r in resources):
        warnings.append("Missing YouTube video link")
    rev = lesson.get("revision_data") or {}
    if not (rev.get("flashcards") or rev.get("mcqs") or rev.get("interview_questions")):
        warnings.append("Missing revision questions/flashcards")

    return warnings


def load_phase_files() -> list[dict[str, Any]]:
    if not CURRICULUM_DIR.exists():
        return []
    phases: list[dict[str, Any]] = []
    for path in sorted(CURRICULUM_DIR.glob("phase_*.json")):
        with path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
            data["_source_file"] = path.name
            phases.append(data)
    return phases


def import_curriculum_payload(db: Session, payload: dict[str, Any], source_file: str = "cms-import") -> dict[str, Any]:
    """Import a phase JSON payload (containing `chapters`) idempotently without losing user progress."""
    phase_number = int(payload.get("phase_number", 1))
    phase_title = str(payload.get("phase_title", f"Phase {phase_number}"))
    chapters = payload.get("chapters") or []

    chapters_created = 0
    chapters_updated = 0
    lessons_created = 0
    lessons_updated = 0
    warnings: list[str] = []

    for ch in chapters:
        slug = ch["slug"]
        subtopics_list = ch.get("subtopics") or []
        subtopic_index_entries = [
            {
                "key": s["key"],
                "title": s["title"],
                "minutes": int(s.get("estimated_minutes", 20)),
            }
            for s in subtopics_list
        ]

        topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
        topic_fields = {
            "slug": slug,
            "title": ch["title"],
            "category": ch.get("category", phase_title),
            "tier": int(ch.get("tier", phase_number)),
            "order_index": int(ch["order_index"]),
            "difficulty": ch.get("difficulty", "Beginner"),
            "estimated_hours": int(ch.get("estimated_hours", max(2, round(sum(e["minutes"] for e in subtopic_index_entries) / 60)))),
            "xp_reward": int(ch.get("xp_reward", 200)),
            "summary": ch.get("summary", ""),
            "phase_number": phase_number,
            "phase_title": phase_title,
            "is_parallel": bool(ch.get("is_parallel", False)),
            "is_optional": bool(ch.get("is_optional", False)),
            "publication_status": ch.get("publication_status", "published"),
            "pos_x": float(ch.get("pos_x", 0.0)),
            "pos_y": float(ch.get("pos_y", 0.0)),
            "prerequisites": ch.get("prerequisites") or [],
            "subtopics": subtopic_index_entries,
            "detailed_notes": ch.get("detailed_notes", ""),
            "code_snippets": ch.get("code_snippets") or [],
            "common_mistakes": ch.get("common_mistakes") or [],
            "real_world_applications": ch.get("real_world_applications") or [],
            "youtube_tutorials": ch.get("youtube_tutorials") or [],
            "official_docs": ch.get("official_docs") or [],
            "practice_exercises": ch.get("practice_exercises") or [],
            "completion_criteria": ch.get("completion_criteria") or [],
            "revision_questions": ch.get("revision_questions") or [],
        }

        if topic is None:
            # Handle order_index collision cleanly during upgrades/CMS imports
            occupant = db.scalars(select(Topic).where(Topic.order_index == topic_fields["order_index"])).first()
            if occupant is not None:
                occupant.order_index = occupant.order_index + 10000
                db.flush()
            topic = Topic(**topic_fields)
            db.add(topic)
            db.flush()
            chapters_created += 1
        else:
            occupant = db.scalars(
                select(Topic).where(
                    Topic.order_index == topic_fields["order_index"],
                    Topic.id != topic.id,
                )
            ).first()
            if occupant is not None:
                occupant.order_index = occupant.order_index + 10000
                db.flush()
            for k, v in topic_fields.items():
                setattr(topic, k, v)
            db.flush()
            chapters_updated += 1

        # Upsert individual trackable subtopic lessons
        for idx, sub in enumerate(subtopics_list, start=1):
            sub_key = sub["key"]
            sub_warns = validate_subtopic_lesson(sub)
            if sub_warns:
                warnings.extend(f"{slug}/{sub_key}: {w}" for w in sub_warns)

            lesson_obj = db.scalars(
                select(SubtopicLesson).where(
                    SubtopicLesson.topic_id == topic.id,
                    SubtopicLesson.subtopic_key == sub_key,
                )
            ).first()
            if lesson_obj is None:
                lesson_obj = SubtopicLesson(
                    topic_id=topic.id,
                    subtopic_key=sub_key,
                    title=sub["title"],
                    order_index=idx,
                    estimated_minutes=int(sub.get("estimated_minutes", 20)),
                    publication_status=sub.get("publication_status", "published"),
                    source_file=source_file,
                    lesson_cells=sub.get("lesson_cells") or [],
                    exercises=sub.get("exercises") or [],
                    resources=sub.get("resources") or [],
                    revision_data=sub.get("revision_data") or {},
                )
                db.add(lesson_obj)
                lessons_created += 1
            else:
                lesson_obj.title = sub["title"]
                lesson_obj.order_index = idx
                lesson_obj.estimated_minutes = int(sub.get("estimated_minutes", 20))
                lesson_obj.publication_status = sub.get("publication_status", "published")
                lesson_obj.source_file = source_file
                lesson_obj.lesson_cells = sub.get("lesson_cells") or []
                lesson_obj.exercises = sub.get("exercises") or []
                lesson_obj.resources = sub.get("resources") or []
                lesson_obj.revision_data = sub.get("revision_data") or {}
                lessons_updated += 1

    db.commit()
    return {
        "chapters_created": chapters_created,
        "chapters_updated": chapters_updated,
        "lessons_created": lessons_created,
        "lessons_updated": lessons_updated,
        "warnings_count": len(warnings),
        "warnings": warnings[:40],
    }


def load_all_phase_files(db: Session) -> dict[str, int]:
    """Load every `backend/curriculum/phases/phase_*.json` into the database."""
    files = load_phase_files()
    totals = {
        "phases_loaded": len(files),
        "chapters_created": 0,
        "chapters_updated": 0,
        "lessons_created": 0,
        "lessons_updated": 0,
    }
    for payload in files:
        src = payload.pop("_source_file", "phase.json")
        res = import_curriculum_payload(db, payload, source_file=src)
        for k in ("chapters_created", "chapters_updated", "lessons_created", "lessons_updated"):
            totals[k] += res[k]
    return totals


def compute_coverage_report(db: Session) -> dict[str, Any]:
    """Compute exact content coverage metrics across every phase, chapter & subtopic."""
    topics = list(db.scalars(select(Topic).order_by(Topic.order_index)).all())
    lessons = list(db.scalars(select(SubtopicLesson)).all())
    lessons_by_topic: dict[int, list[SubtopicLesson]] = {}
    for les in lessons:
        lessons_by_topic.setdefault(les.topic_id, []).append(les)

    phases_map: dict[int, dict[str, Any]] = {}
    total_subtopics = 0
    with_notes = 0
    with_exercises = 0
    with_videos = 0
    with_docs = 0
    with_revision = 0
    published_count = 0
    draft_count = 0
    missing_items: list[dict[str, Any]] = []

    for t in topics:
        t_lessons = sorted(lessons_by_topic.get(t.id, []), key=lambda x: x.order_index)
        ch_total = max(len(t_lessons), len(t.subtopics or []))
        ch_notes = 0
        ch_ex = 0
        ch_vid = 0
        ch_doc = 0
        ch_rev = 0
        ch_warnings = 0

        for les in t_lessons:
            total_subtopics += 1
            if les.publication_status == "published":
                published_count += 1
            else:
                draft_count += 1

            has_cells = bool(les.lesson_cells)
            has_ex = bool(les.exercises)
            has_vid = any(r.get("kind") == "video" for r in (les.resources or []))
            has_doc = any(r.get("kind") == "doc" for r in (les.resources or []))
            rev = les.revision_data or {}
            has_rev = bool(rev.get("flashcards") or rev.get("mcqs") or rev.get("interview_questions"))

            if has_cells:
                ch_notes += 1
                with_notes += 1
            if has_ex:
                ch_ex += 1
                with_exercises += 1
            if has_vid:
                ch_vid += 1
                with_videos += 1
            if has_doc:
                ch_doc += 1
                with_docs += 1
            if has_rev:
                ch_rev += 1
                with_revision += 1

            warns = validate_subtopic_lesson(
                {
                    "lesson_cells": les.lesson_cells,
                    "exercises": les.exercises,
                    "resources": les.resources,
                    "revision_data": les.revision_data,
                }
            )
            if warns:
                ch_warnings += 1
                missing_items.append(
                    {
                        "chapter_slug": t.slug,
                        "chapter_title": t.title,
                        "subtopic_key": les.subtopic_key,
                        "subtopic_title": les.title,
                        "warnings": warns,
                    }
                )

        phase_entry = phases_map.setdefault(
            t.phase_number,
            {
                "phase_number": t.phase_number,
                "phase_title": t.phase_title,
                "chapters": [],
                "subtopics_total": 0,
                "notes_complete": 0,
                "exercises_complete": 0,
                "videos_complete": 0,
                "docs_complete": 0,
                "revision_complete": 0,
            },
        )
        phase_entry["chapters"].append(
            {
                "slug": t.slug,
                "title": t.title,
                "order_index": t.order_index,
                "is_parallel": t.is_parallel,
                "is_optional": t.is_optional,
                "publication_status": t.publication_status,
                "subtopics_total": ch_total,
                "notes_complete": ch_notes,
                "exercises_complete": ch_ex,
                "videos_complete": ch_vid,
                "docs_complete": ch_doc,
                "revision_complete": ch_rev,
                "warnings_count": ch_warnings,
            }
        )
        phase_entry["subtopics_total"] += ch_total
        phase_entry["notes_complete"] += ch_notes
        phase_entry["exercises_complete"] += ch_ex
        phase_entry["videos_complete"] += ch_vid
        phase_entry["docs_complete"] += ch_doc
        phase_entry["revision_complete"] += ch_rev

    denom = max(1, total_subtopics)
    return {
        "summary": {
            "phases_total": len(phases_map),
            "chapters_total": len(topics),
            "subtopics_total": total_subtopics,
            "published_subtopics": published_count,
            "draft_subtopics": draft_count,
            "notes_coverage_pct": round((with_notes / denom) * 100, 1),
            "exercises_coverage_pct": round((with_exercises / denom) * 100, 1),
            "videos_coverage_pct": round((with_videos / denom) * 100, 1),
            "docs_coverage_pct": round((with_docs / denom) * 100, 1),
            "revision_coverage_pct": round((with_revision / denom) * 100, 1),
            "warnings_count": len(missing_items),
        },
        "phases": [phases_map[k] for k in sorted(phases_map)],
        "missing_items": missing_items[:100],
    }
