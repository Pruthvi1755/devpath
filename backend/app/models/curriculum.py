from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.assignment import Assignment
    from app.models.user import User


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Topic(Base):
    __tablename__ = "topics"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    category: Mapped[str] = mapped_column(String(80), nullable=False)
    tier: Mapped[int] = mapped_column(Integer, nullable=False)  # 1..6 for layout ordering
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, unique=True)
    difficulty: Mapped[str] = mapped_column(String(32), default="Beginner", nullable=False)
    estimated_hours: Mapped[int] = mapped_column(Integer, default=10, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=150, nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)

    # Phase & track metadata (12-phase structured academy)
    phase_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    phase_title: Mapped[str] = mapped_column(String(120), default="Developer Foundations", nullable=False)
    is_parallel: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_optional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    publication_status: Mapped[str] = mapped_column(String(24), default="published", nullable=False)

    # React Flow coordinates
    pos_x: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    pos_y: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Graph edges & rich educational content (real structured JSON)
    prerequisites: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    subtopics: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    detailed_notes: Mapped[str] = mapped_column(Text, nullable=False)
    code_snippets: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    common_mistakes: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    real_world_applications: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    youtube_tutorials: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    official_docs: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    practice_exercises: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    completion_criteria: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    revision_questions: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)

    assignments: Mapped[list["Assignment"]] = relationship(
        back_populates="topic"
    )


class TopicProgress(Base):
    __tablename__ = "topic_progress"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic_progress"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="locked", nullable=False)  # locked|available|in_progress|completed
    mastery_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    quiz_score_pct: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    last_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)

    user: Mapped["User"] = relationship(back_populates="topic_progress")
    topic: Mapped[Topic] = relationship()


class SubtopicProgress(Base):
    __tablename__ = "subtopic_progress"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", "subtopic_key", name="uq_user_subtopic"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    subtopic_key: Mapped[str] = mapped_column(String(120), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="not_started", nullable=False)  # not_started|learning|practicing|completed|mastered
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PersonalNote(Base):
    __tablename__ = "personal_notes"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic_note"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class RevisionItem(Base):
    __tablename__ = "revision_items"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", name="uq_user_topic_revision"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    interval_days: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    ease_factor: Mapped[float] = mapped_column(Float, default=2.5, nullable=False)
    repetitions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_confidence: Mapped[int] = mapped_column(Integer, default=0, nullable=False)  # 1..5
    next_review_date: Mapped[str] = mapped_column(String(10), nullable=False)  # YYYY-MM-DD
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
