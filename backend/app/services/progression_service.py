"""Progression engine: XP, ranks, mastery %, prerequisite unlocking, streaks, weak topics & reports."""
from __future__ import annotations

from collections import defaultdict
from datetime import UTC, date, datetime, timedelta
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.assignment import Assignment, AssignmentSubmission
from app.models.curriculum import RevisionItem, SubtopicProgress, Topic, TopicProgress
from app.models.progression import Achievement, ActivityLog, UserAchievement, WeeklyReport
from app.models.user import User

RANKS: list[tuple[int, str]] = [
    (0, "Novice"),
    (600, "Apprentice"),
    (1800, "Developer"),
    (3800, "Software Engineer"),
    (6500, "Backend Engineer"),
]


def compute_rank(xp: int) -> tuple[str, int, str | None]:
    current_rank = RANKS[0][1]
    next_threshold: int | None = RANKS[1][0]
    next_rank: str | None = RANKS[1][1]
    for idx, (threshold, rank_name) in enumerate(RANKS):
        if xp >= threshold:
            current_rank = rank_name
            if idx + 1 < len(RANKS):
                next_threshold, next_rank = RANKS[idx + 1]
            else:
                next_threshold, next_rank = threshold, None
    return current_rank, next_threshold or 0, next_rank


def compute_level(xp: int) -> int:
    return max(1, (xp // 250) + 1)


def today_iso() -> str:
    return datetime.now(UTC).date().isoformat()


def log_activity(
    db: Session,
    user: User,
    activity_type: str,
    xp_awarded: int,
    topic_slug: str | None = None,
    details: str = "",
) -> None:
    today_str = today_iso()
    db.add(
        ActivityLog(
            user_id=user.id,
            activity_type=activity_type,
            activity_date=today_str,
            xp_awarded=xp_awarded,
            topic_slug=topic_slug,
            details=details,
        )
    )

    if xp_awarded > 0:
        user.xp += xp_awarded
        user.rank, _, _ = compute_rank(user.xp)

    # Update daily learning streak (only meaningful activity logs call this)
    if user.last_active_date != today_str:
        yesterday_str = (datetime.now(UTC).date() - timedelta(days=1)).isoformat()
        if user.last_active_date == yesterday_str:
            user.streak_days += 1
        else:
            user.streak_days = 1
        user.last_active_date = today_str
        user.longest_streak = max(user.longest_streak, user.streak_days)


def recompute_user_topic_graph(db: Session, user: User) -> dict[int, TopicProgress]:
    """Recompute mastery percentages and prerequisite-based lock/unlock state for all topics."""
    topics = list(db.scalars(select(Topic).order_by(Topic.order_index)).all())
    slug_to_topic = {t.slug: t for t in topics}

    existing_progress = {
        tp.topic_id: tp
        for tp in db.scalars(select(TopicProgress).where(TopicProgress.user_id == user.id)).all()
    }

    sub_done_by_topic: dict[int, set[str]] = defaultdict(set)
    for sp in db.scalars(
        select(SubtopicProgress).where(SubtopicProgress.user_id == user.id, SubtopicProgress.completed.is_(True))
    ).all():
        sub_done_by_topic[sp.topic_id].add(sp.subtopic_key)

    assignments_by_topic: dict[int, list[Assignment]] = defaultdict(list)
    for a in db.scalars(select(Assignment)).all():
        assignments_by_topic[a.topic_id].append(a)

    passed_assignment_ids = set(
        db.scalars(
            select(AssignmentSubmission.assignment_id).where(
                AssignmentSubmission.user_id == user.id,
                AssignmentSubmission.status == "passed",
            )
        ).all()
    )

    completed_slugs: set[str] = set()

    # Pass 1: compute mastery % based on demonstrated checklist, passed assignments, and revision score
    for topic in topics:
        tp = existing_progress.get(topic.id)
        if tp is None:
            tp = TopicProgress(user_id=user.id, topic_id=topic.id, status="locked", mastery_pct=0.0)
            db.add(tp)
            existing_progress[topic.id] = tp

        total_subs = max(1, len(topic.subtopics))
        done_subs = len(sub_done_by_topic.get(topic.id, set()))
        sub_ratio = min(1.0, done_subs / total_subs)

        topic_assignments = assignments_by_topic.get(topic.id, [])
        if topic_assignments:
            passed_cnt = sum(1 for a in topic_assignments if a.id in passed_assignment_ids)
            assign_ratio = passed_cnt / len(topic_assignments)
            quiz_ratio = min(1.0, (tp.quiz_score_pct or 0.0) / 100.0)
            mastery = (sub_ratio * 0.45 + assign_ratio * 0.40 + quiz_ratio * 0.15) * 100.0
            is_complete = sub_ratio >= 1.0 and assign_ratio >= 1.0
        else:
            quiz_ratio = min(1.0, (tp.quiz_score_pct or 0.0) / 100.0)
            mastery = (sub_ratio * 0.75 + quiz_ratio * 0.25) * 100.0
            is_complete = sub_ratio >= 1.0 and (tp.quiz_score_pct >= 60.0 or tp.last_reviewed_at is not None)

        tp.mastery_pct = round(min(100.0, mastery), 1)
        if is_complete:
            if tp.status != "completed":
                tp.completed_at = datetime.now(UTC)
                log_activity(db, user, "topic", topic.xp_reward, topic.slug, f"Mastered {topic.title}")
            tp.status = "completed"
            completed_slugs.add(topic.slug)

    # Pass 2: unlock status from prerequisites
    for topic in topics:
        tp = existing_progress[topic.id]
        if tp.status == "completed":
            continue
        prereqs_met = all(
            p in completed_slugs
            or p not in slug_to_topic
            or (slug_to_topic[p].is_parallel and not topic.is_parallel)
            for p in (topic.prerequisites or [])
        )
        has_work = tp.mastery_pct > 0 or bool(sub_done_by_topic.get(topic.id))
        if has_work:
            tp.status = "in_progress"
        elif prereqs_met:
            tp.status = "available"
        else:
            tp.status = "locked"

    db.flush()
    evaluate_achievements(db, user)
    return existing_progress


def evaluate_achievements(db: Session, user: User) -> list[str]:
    """Unlock any achievements newly satisfied by demonstrated metrics."""
    achievements = list(db.scalars(select(Achievement)).all())
    owned = set(
        db.scalars(select(UserAchievement.achievement_id).where(UserAchievement.user_id == user.id)).all()
    )

    topics_completed = db.scalar(
        select(func.count(TopicProgress.id)).where(
            TopicProgress.user_id == user.id, TopicProgress.status == "completed"
        )
    ) or 0
    subtopics_completed = db.scalar(
        select(func.count(SubtopicProgress.id)).where(
            SubtopicProgress.user_id == user.id, SubtopicProgress.completed.is_(True)
        )
    ) or 0
    assignments_passed = db.scalar(
        select(func.count(func.distinct(AssignmentSubmission.assignment_id))).where(
            AssignmentSubmission.user_id == user.id, AssignmentSubmission.status == "passed"
        )
    ) or 0
    capstone_passed = db.scalar(
        select(func.count(func.distinct(AssignmentSubmission.assignment_id)))
        .join(Assignment, Assignment.id == AssignmentSubmission.assignment_id)
        .where(
            AssignmentSubmission.user_id == user.id,
            AssignmentSubmission.status == "passed",
            Assignment.is_capstone.is_(True),
        )
    ) or 0
    github_commits = db.scalar(
        select(func.count(ActivityLog.id)).where(
            ActivityLog.user_id == user.id, ActivityLog.activity_type == "commit"
        )
    ) or 0
    revisions_completed = db.scalar(
        select(func.count(ActivityLog.id)).where(
            ActivityLog.user_id == user.id, ActivityLog.activity_type == "revision"
        )
    ) or 0

    metrics = {
        "topics_completed": topics_completed,
        "subtopics_completed": subtopics_completed,
        "assignments_passed": assignments_passed,
        "capstone_passed": capstone_passed,
        "streak_days": user.streak_days,
        "github_commits": github_commits,
        "revisions_completed": revisions_completed,
    }

    newly_unlocked: list[str] = []
    for ach in achievements:
        if ach.id in owned:
            continue
        if metrics.get(ach.criteria_type, 0) >= ach.criteria_value:
            db.add(UserAchievement(user_id=user.id, achievement_id=ach.id))
            user.xp += ach.xp_bonus
            user.rank, _, _ = compute_rank(user.xp)
            newly_unlocked.append(ach.slug)
    return newly_unlocked


def build_heatmap(db: Session, user_id: int, days: int = 140) -> list[dict[str, Any]]:
    today = datetime.now(UTC).date()
    start = today - timedelta(days=days - 1)
    rows = db.execute(
        select(
            ActivityLog.activity_date,
            func.count(ActivityLog.id),
            func.coalesce(func.sum(ActivityLog.xp_awarded), 0),
        )
        .where(ActivityLog.user_id == user_id, ActivityLog.activity_date >= start.isoformat())
        .group_by(ActivityLog.activity_date)
    ).all()
    by_date = {r[0]: (int(r[1]), int(r[2])) for r in rows}

    result = []
    for offset in range(days):
        d = (start + timedelta(days=offset)).isoformat()
        count, xp = by_date.get(d, (0, 0))
        if count == 0:
            level = 0
        elif count == 1:
            level = 1
        elif count <= 3:
            level = 2
        elif count <= 5:
            level = 3
        else:
            level = 4
        result.append({"date": d, "count": count, "xp": xp, "level": level})
    return result


def get_progression_dashboard(db: Session, user: User) -> dict[str, Any]:
    progress_map = recompute_user_topic_graph(db, user)
    topics = list(db.scalars(select(Topic).order_by(Topic.order_index)).all())
    today = datetime.now(UTC).date()
    today_str = today.isoformat()

    completed_topics = sum(1 for tp in progress_map.values() if tp.status == "completed")
    overall_completion = round((completed_topics / max(1, len(topics))) * 100.0, 1)
    avg_mastery = round(
        sum(tp.mastery_pct for tp in progress_map.values()) / max(1, len(topics)), 1
    )

    assignments_total = db.scalar(select(func.count(Assignment.id))) or 0
    assignments_passed = db.scalar(
        select(func.count(func.distinct(AssignmentSubmission.assignment_id))).where(
            AssignmentSubmission.user_id == user.id, AssignmentSubmission.status == "passed"
        )
    ) or 0

    # Due revisions (spaced repetition)
    due_revisions = db.scalars(
        select(RevisionItem).where(
            RevisionItem.user_id == user.id, RevisionItem.next_review_date <= today_str
        )
    ).all()
    topic_by_id = {t.id: t for t in topics}
    revision_queue = [
        {
            "topic_slug": topic_by_id[ri.topic_id].slug,
            "topic_title": topic_by_id[ri.topic_id].title,
            "next_review_date": ri.next_review_date,
            "last_confidence": ri.last_confidence,
            "interval_days": ri.interval_days,
        }
        for ri in due_revisions
        if ri.topic_id in topic_by_id
    ]

    # Weak topics: started/reviewed with low mastery or low quiz confidence
    weak_topics = []
    for t in topics:
        tp = progress_map[t.id]
        if tp.status in ("in_progress", "completed") and (tp.mastery_pct < 65 or (0 < tp.quiz_score_pct < 70)):
            weak_topics.append(
                {
                    "slug": t.slug,
                    "title": t.title,
                    "mastery_pct": tp.mastery_pct,
                    "quiz_score_pct": tp.quiz_score_pct,
                    "reason": "Low mastery" if tp.mastery_pct < 65 else "Low recall score",
                }
            )
    weak_topics.sort(key=lambda x: x["mastery_pct"])

    # Daily recommended tasks
    recommended: list[dict[str, str]] = []
    for ri in revision_queue[:2]:
        recommended.append(
            {
                "type": "revision",
                "title": f"Review: {ri['topic_title']}",
                "topic_slug": ri["topic_slug"],
                "detail": "Spaced repetition review due today",
            }
        )
    for t in topics:
        if len(recommended) >= 5:
            break
        tp = progress_map[t.id]
        if tp.status == "in_progress":
            recommended.append(
                {
                    "type": "continue",
                    "title": f"Continue: {t.title}",
                    "topic_slug": t.slug,
                    "detail": f"{tp.mastery_pct:.0f}% mastery — finish checklist or project",
                }
            )
    for t in topics:
        if len(recommended) >= 5:
            break
        tp = progress_map[t.id]
        if tp.status == "available":
            recommended.append(
                {
                    "type": "start",
                    "title": f"Start: {t.title}",
                    "topic_slug": t.slug,
                    "detail": f"Est. {t.estimated_hours}h · +{t.xp_reward} XP",
                }
            )

    # Weekly progress report (Monday -> Sunday)
    week_start_date = today - timedelta(days=today.weekday())
    week_start_str = week_start_date.isoformat()
    week_logs = list(
        db.scalars(
            select(ActivityLog).where(
                ActivityLog.user_id == user.id, ActivityLog.activity_date >= week_start_str
            )
        ).all()
    )
    weekly_xp = sum(entry.xp_awarded for entry in week_logs)
    weekly_subs = sum(1 for entry in week_logs if entry.activity_type == "subtopic")
    weekly_assigns = sum(1 for entry in week_logs if entry.activity_type == "assignment")
    weekly_revs = sum(1 for entry in week_logs if entry.activity_type == "revision")
    active_days_week = len({entry.activity_date for entry in week_logs})

    report = db.scalars(
        select(WeeklyReport).where(
            WeeklyReport.user_id == user.id, WeeklyReport.week_start == week_start_str
        )
    ).first()
    summary_payload = {
        "active_days": active_days_week,
        "weak_topics_count": len(weak_topics),
        "overall_completion_pct": overall_completion,
    }
    if report is None:
        report = WeeklyReport(
            user_id=user.id,
            week_start=week_start_str,
            xp_earned=weekly_xp,
            subtopics_completed=weekly_subs,
            assignments_passed=weekly_assigns,
            revisions_completed=weekly_revs,
            summary=summary_payload,
        )
        db.add(report)
    else:
        report.xp_earned = weekly_xp
        report.subtopics_completed = weekly_subs
        report.assignments_passed = weekly_assigns
        report.revisions_completed = weekly_revs
        report.summary = summary_payload

    # Achievements
    all_achievements = list(db.scalars(select(Achievement)).all())
    unlocked_map = {
        ua.achievement_id: ua.unlocked_at.isoformat()
        for ua in db.scalars(select(UserAchievement).where(UserAchievement.user_id == user.id)).all()
    }
    achievements_out = [
        {
            "slug": a.slug,
            "title": a.title,
            "description": a.description,
            "icon": a.icon,
            "xp_bonus": a.xp_bonus,
            "unlocked": a.id in unlocked_map,
            "unlocked_at": unlocked_map.get(a.id),
        }
        for a in all_achievements
    ]

    rank, next_threshold, next_rank = compute_rank(user.xp)
    db.commit()

    return {
        "xp": user.xp,
        "level": compute_level(user.xp),
        "rank": rank,
        "next_rank": next_rank,
        "next_rank_xp": next_threshold,
        "ranks": [{"name": name, "min_xp": xp} for xp, name in RANKS],
        "streak_days": user.streak_days,
        "longest_streak": user.longest_streak,
        "overall_completion_pct": overall_completion,
        "average_mastery_pct": avg_mastery,
        "topics_completed": completed_topics,
        "topics_total": len(topics),
        "assignments_passed": assignments_passed,
        "assignments_total": assignments_total,
        "revision_queue": revision_queue,
        "weak_topics": weak_topics[:6],
        "recommended_tasks": recommended,
        "weekly_report": {
            "week_start": week_start_str,
            "xp_earned": weekly_xp,
            "subtopics_completed": weekly_subs,
            "assignments_passed": weekly_assigns,
            "revisions_completed": weekly_revs,
            "active_days": active_days_week,
        },
        "heatmap": build_heatmap(db, user.id, days=140),
        "achievements": achievements_out,
    }


def schedule_sm2_revision(
    db: Session, user: User, topic: Topic, confidence: int, quiz_score_pct: float | None = None
) -> RevisionItem:
    """Simplified SM-2 spaced repetition scheduling."""
    item = db.scalars(
        select(RevisionItem).where(RevisionItem.user_id == user.id, RevisionItem.topic_id == topic.id)
    ).first()
    if item is None:
        item = RevisionItem(
            user_id=user.id,
            topic_id=topic.id,
            interval_days=1,
            ease_factor=2.5,
            repetitions=0,
            last_confidence=confidence,
            next_review_date=today_iso(),
        )
        db.add(item)

    if confidence < 3:
        item.repetitions = 0
        item.interval_days = 1
    else:
        ladder = [1, 3, 7, 14, 30]
        if item.repetitions < len(ladder):
            base = ladder[item.repetitions]
            # Slightly extend on perfect recall (5/5), keep tight on 3/5
            item.interval_days = base if confidence <= 4 else min(30, round(base * 1.15)) if item.repetitions > 0 else 1
        else:
            item.interval_days = max(30, round(item.interval_days * item.ease_factor))
        item.repetitions += 1

    ef = item.ease_factor + (0.1 - (5 - confidence) * (0.08 + (5 - confidence) * 0.02))
    item.ease_factor = round(max(1.3, ef), 2)
    item.last_confidence = confidence
    item.next_review_date = (date.today() + timedelta(days=item.interval_days)).isoformat()

    tp = db.scalars(
        select(TopicProgress).where(TopicProgress.user_id == user.id, TopicProgress.topic_id == topic.id)
    ).first()
    if tp is None:
        tp = TopicProgress(user_id=user.id, topic_id=topic.id, status="in_progress")
        db.add(tp)
    tp.last_reviewed_at = datetime.now(UTC)
    if quiz_score_pct is not None:
        tp.quiz_score_pct = max(tp.quiz_score_pct, round(quiz_score_pct, 1))

    xp = 15 if confidence >= 3 else 5
    log_activity(db, user, "revision", xp, topic.slug, f"Reviewed {topic.title} (confidence {confidence}/5)")
    db.flush()
    recompute_user_topic_graph(db, user)
    db.commit()
    db.refresh(item)
    return item
