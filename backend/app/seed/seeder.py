"""Idempotent database seeder for DevPath Academy curriculum, 15 projects & achievements."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.assignment import Assignment
from app.models.curriculum import Topic
from app.models.progression import Achievement
from app.seed.achievements_data import ACHIEVEMENTS
from app.seed.assignments_data import ASSIGNMENTS
from app.seed.extra_assignments_data import EXTRA_ASSIGNMENTS
from app.services.curriculum_loader import load_all_phase_files

ALL_ASSIGNMENTS = ASSIGNMENTS + EXTRA_ASSIGNMENTS


def seed_all(db: Session) -> dict[str, int]:
    """Load 12-phase curriculum JSON files, 15 progressive projects & achievements without losing user progress."""
    curriculum_stats = load_all_phase_files(db)
    slug_to_topic: dict[str, Topic] = {
        t.slug: t for t in db.scalars(select(Topic)).all()
    }

    assignments_created = 0
    for data in ALL_ASSIGNMENTS:
        topic = slug_to_topic.get(data["topic_slug"])
        if topic is None:
            continue
        payload = {k: v for k, v in data.items() if k != "topic_slug"}
        payload["topic_id"] = topic.id

        assignment = db.scalars(select(Assignment).where(Assignment.slug == data["slug"])).first()
        if assignment is None:
            assignment = Assignment(**payload)
            db.add(assignment)
            assignments_created += 1
        else:
            for key, value in payload.items():
                setattr(assignment, key, value)

    achievements_created = 0
    for data in ACHIEVEMENTS:
        ach = db.scalars(select(Achievement).where(Achievement.slug == data["slug"])).first()
        if ach is None:
            db.add(Achievement(**data))
            achievements_created += 1
        else:
            for key, value in data.items():
                setattr(ach, key, value)

    db.commit()
    return {
        **curriculum_stats,
        "topics_total": len(slug_to_topic),
        "assignments_total": len(ALL_ASSIGNMENTS),
        "assignments_created": assignments_created,
        "achievements_total": len(ACHIEVEMENTS),
        "achievements_created": achievements_created,
    }


def main() -> None:
    db = SessionLocal()
    try:
        stats = seed_all(db)
        print(f"Seeded DevPath Academy database: {stats}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
