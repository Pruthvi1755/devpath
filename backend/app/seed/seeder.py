"""Idempotent database seeder for DevPath curriculum, assignments & achievements."""
from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.assignment import Assignment
from app.models.curriculum import Topic
from app.models.progression import Achievement
from app.seed.achievements_data import ACHIEVEMENTS
from app.seed.assignments_data import ASSIGNMENTS
from app.seed.topics_part1 import TOPICS_PART_1
from app.seed.topics_part2 import TOPICS_PART_2

ALL_TOPICS = TOPICS_PART_1 + TOPICS_PART_2


def seed_all(db: Session) -> dict[str, int]:
    topics_created = 0
    slug_to_topic: dict[str, Topic] = {}

    for data in ALL_TOPICS:
        topic = db.scalars(select(Topic).where(Topic.slug == data["slug"])).first()
        if topic is None:
            topic = Topic(**data)
            db.add(topic)
            db.flush()
            topics_created += 1
        else:
            for key, value in data.items():
                setattr(topic, key, value)
        slug_to_topic[topic.slug] = topic

    assignments_created = 0
    for data in ASSIGNMENTS:
        topic = slug_to_topic[data["topic_slug"]]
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
        "topics_total": len(ALL_TOPICS),
        "topics_created": topics_created,
        "assignments_total": len(ASSIGNMENTS),
        "assignments_created": assignments_created,
        "achievements_total": len(ACHIEVEMENTS),
        "achievements_created": achievements_created,
    }


def main() -> None:
    db = SessionLocal()
    try:
        stats = seed_all(db)
        print(f"Seeded DevPath database: {stats}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
