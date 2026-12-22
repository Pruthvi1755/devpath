from collections import defaultdict
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.assignment import Assignment, AssignmentSubmission
from app.models.curriculum import PersonalNote, RevisionItem, SubtopicProgress, Topic
from app.models.user import User
from app.routers.deps import get_current_user
from app.schemas import (
    PersonalNoteUpdateRequest,
    RevisionReviewRequest,
    RoadmapNodeOut,
    SubtopicToggleRequest,
    TopicDetailOut,
)
from app.services.progression_service import (
    log_activity,
    recompute_user_topic_graph,
    schedule_sm2_revision,
)

router = APIRouter(prefix="/curriculum", tags=["curriculum"])


@router.get("/roadmap", response_model=list[RoadmapNodeOut])
def get_roadmap(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    progress_map = recompute_user_topic_graph(db, user)
    topics = list(db.scalars(select(Topic).order_by(Topic.order_index)).all())

    sub_done: dict[int, int] = defaultdict(int)
    sub_verified: dict[int, int] = defaultdict(int)
    for sp in db.scalars(
        select(SubtopicProgress).where(SubtopicProgress.user_id == user.id)
    ).all():
        if sp.completed:
            sub_done[sp.topic_id] += 1
        if sp.verified:
            sub_verified[sp.topic_id] += 1

    assigns_by_topic: dict[int, list[int]] = defaultdict(list)
    for a in db.scalars(select(Assignment)).all():
        assigns_by_topic[a.topic_id].append(a.id)

    passed_ids = set(
        db.scalars(
            select(AssignmentSubmission.assignment_id).where(
                AssignmentSubmission.user_id == user.id, AssignmentSubmission.status == "passed"
            )
        ).all()
    )

    db.commit()
    nodes = []
    for t in topics:
        tp = progress_map[t.id]
        a_ids = assigns_by_topic.get(t.id, [])
        nodes.append(
            RoadmapNodeOut(
                id=t.id,
                slug=t.slug,
                title=t.title,
                category=t.category,
                tier=t.tier,
                order_index=t.order_index,
                difficulty=t.difficulty,
                estimated_hours=t.estimated_hours,
                xp_reward=t.xp_reward,
                summary=t.summary,
                pos_x=t.pos_x,
                pos_y=t.pos_y,
                phase_number=t.phase_number,
                phase_title=t.phase_title,
                is_parallel=t.is_parallel,
                is_optional=t.is_optional,
                publication_status=t.publication_status,
                prerequisites=t.prerequisites or [],
                status=tp.status,
                mastery_pct=tp.mastery_pct,
                subtopics_done=sub_done.get(t.id, 0),
                subtopics_total=len(t.subtopics or []),
                verified_subtopics=sub_verified.get(t.id, 0),
                assignments_passed=sum(1 for aid in a_ids if aid in passed_ids),
                assignments_total=len(a_ids),
            )
        )
    return nodes


@router.get("/topics/{slug}", response_model=TopicDetailOut)
def get_topic_detail(slug: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    progress_map = recompute_user_topic_graph(db, user)
    tp = progress_map[topic.id]
    all_sp = list(
        db.scalars(
            select(SubtopicProgress).where(
                SubtopicProgress.user_id == user.id,
                SubtopicProgress.topic_id == topic.id,
            )
        ).all()
    )
    completed_subs = [sp.subtopic_key for sp in all_sp if sp.completed]
    subtopic_statuses = {
        sp.subtopic_key: {
            "status": sp.status if sp.status else ("completed" if sp.completed else "not_started"),
            "completed": sp.completed,
            "verified": sp.verified,
        }
        for sp in all_sp
    }

    # Find recommended next chapter
    ordered_topics = list(db.scalars(select(Topic).order_by(Topic.order_index)).all())
    next_topic = None
    for cand in ordered_topics:
        if cand.id == topic.id:
            continue
        ctp = progress_map.get(cand.id)
        if cand.order_index > topic.order_index and ctp and ctp.status in ("available", "in_progress"):
            next_topic = cand
            break
    if next_topic is None:
        for cand in ordered_topics:
            if cand.id != topic.id and cand.order_index == topic.order_index + 1:
                next_topic = cand
                break
    note = db.scalars(
        select(PersonalNote).where(PersonalNote.user_id == user.id, PersonalNote.topic_id == topic.id)
    ).first()
    rev = db.scalars(
        select(RevisionItem).where(RevisionItem.user_id == user.id, RevisionItem.topic_id == topic.id)
    ).first()

    assigns = list(db.scalars(select(Assignment).where(Assignment.topic_id == topic.id)).all())
    passed_ids = set(
        db.scalars(
            select(AssignmentSubmission.assignment_id).where(
                AssignmentSubmission.user_id == user.id, AssignmentSubmission.status == "passed"
            )
        ).all()
    )

    db.commit()
    return TopicDetailOut(
        id=topic.id,
        slug=topic.slug,
        title=topic.title,
        category=topic.category,
        tier=topic.tier,
        order_index=topic.order_index,
        difficulty=topic.difficulty,
        estimated_hours=topic.estimated_hours,
        xp_reward=topic.xp_reward,
        summary=topic.summary,
        prerequisites=topic.prerequisites or [],
        subtopics=topic.subtopics or [],
        detailed_notes=topic.detailed_notes,
        code_snippets=topic.code_snippets or [],
        common_mistakes=topic.common_mistakes or [],
        real_world_applications=topic.real_world_applications or [],
        youtube_tutorials=topic.youtube_tutorials or [],
        official_docs=topic.official_docs or [],
        practice_exercises=topic.practice_exercises or [],
        completion_criteria=topic.completion_criteria or [],
        revision_questions=topic.revision_questions or [],
        status=tp.status,
        mastery_pct=tp.mastery_pct,
        quiz_score_pct=tp.quiz_score_pct,
        completed_subtopics=completed_subs,
        subtopic_statuses=subtopic_statuses,
        phase_number=topic.phase_number,
        phase_title=topic.phase_title,
        is_parallel=topic.is_parallel,
        is_optional=topic.is_optional,
        recommended_next_slug=next_topic.slug if next_topic else None,
        recommended_next_title=next_topic.title if next_topic else None,
        personal_note=note.content if note else "",
        next_review_date=rev.next_review_date if rev else None,
        assignments=[
            {
                "slug": a.slug,
                "title": a.title,
                "difficulty": a.difficulty,
                "xp_reward": a.xp_reward,
                "is_capstone": a.is_capstone,
                "passed": a.id in passed_ids,
            }
            for a in assigns
        ],
    )


@router.put("/topics/{slug}/subtopics/{subtopic_key}")
def toggle_subtopic(
    slug: str,
    subtopic_key: str,
    payload: SubtopicToggleRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    valid_keys = {s["key"] for s in (topic.subtopics or [])}
    if subtopic_key not in valid_keys:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subtopic not found")

    sp = db.scalars(
        select(SubtopicProgress).where(
            SubtopicProgress.user_id == user.id,
            SubtopicProgress.topic_id == topic.id,
            SubtopicProgress.subtopic_key == subtopic_key,
        )
    ).first()
    was_completed = sp.completed if sp else False

    if sp is None:
        sp = SubtopicProgress(
            user_id=user.id,
            topic_id=topic.id,
            subtopic_key=subtopic_key,
            completed=payload.completed,
            status="completed" if payload.completed else "not_started",
            verified=False,
            completed_at=datetime.now(UTC) if payload.completed else None,
        )
        db.add(sp)
    else:
        sp.completed = payload.completed
        sp.status = "completed" if payload.completed else "not_started"
        sp.completed_at = datetime.now(UTC) if payload.completed else None

    if payload.completed and not was_completed:
        log_activity(db, user, "subtopic", 20, topic.slug, f"Completed subtopic: {subtopic_key}")

    db.flush()
    progress_map = recompute_user_topic_graph(db, user)
    tp = progress_map[topic.id]
    db.commit()
    return {
        "topic_slug": slug,
        "subtopic_key": subtopic_key,
        "completed": payload.completed,
        "mastery_pct": tp.mastery_pct,
        "status": tp.status,
        "xp": user.xp,
        "rank": user.rank,
    }


@router.put("/topics/{slug}/notes")
def save_personal_note(
    slug: str,
    payload: PersonalNoteUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")

    note = db.scalars(
        select(PersonalNote).where(PersonalNote.user_id == user.id, PersonalNote.topic_id == topic.id)
    ).first()
    if note is None:
        note = PersonalNote(user_id=user.id, topic_id=topic.id, content=payload.content)
        db.add(note)
    else:
        note.content = payload.content
    db.commit()
    db.refresh(note)
    return {"topic_slug": slug, "content": note.content, "updated_at": note.updated_at.isoformat()}


@router.post("/topics/{slug}/review")
def record_revision_review(
    slug: str,
    payload: RevisionReviewRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    topic = db.scalars(select(Topic).where(Topic.slug == slug)).first()
    if topic is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found")
    item = schedule_sm2_revision(db, user, topic, payload.confidence, payload.quiz_score_pct)
    return {
        "topic_slug": slug,
        "next_review_date": item.next_review_date,
        "interval_days": item.interval_days,
        "ease_factor": item.ease_factor,
        "xp": user.xp,
        "rank": user.rank,
    }
