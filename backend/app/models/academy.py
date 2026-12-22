"""Academy upgrade models: structured subtopic lessons, exercises, resources, sticky notes & annotations."""
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def _utcnow() -> datetime:
    return datetime.now(UTC)


class SubtopicLesson(Base):
    """Stores structured 11-step notebook, exercises, resources & revision data per subtopic."""

    __tablename__ = "subtopic_lessons"
    __table_args__ = (UniqueConstraint("topic_id", "subtopic_key", name="uq_subtopic_lesson"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    subtopic_key: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, default=20, nullable=False)
    publication_status: Mapped[str] = mapped_column(String(24), default="published", nullable=False)  # draft|published
    source_file: Mapped[str] = mapped_column(String(200), default="", nullable=False)

    # Exact 11-step Jupyter-style notebook cells
    lesson_cells: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    # Practical exercises with visible/hidden tests, progressive hints & solution (locked until attempt)
    exercises: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    # Official docs, verified YouTube videos, tutorials, reading
    resources: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    # Flashcards, MCQs, code predictions, interview questions, explanation challenges
    revision_data: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class ExerciseSubmission(Base):
    """Tracks learner attempts per subtopic exercise; unlocks solution/hints strictly after attempt."""

    __tablename__ = "exercise_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    subtopic_key: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    exercise_id: Mapped[str] = mapped_column(String(120), index=True, nullable=False)
    code: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="attempted", nullable=False)  # attempted|pending_verification|passed
    tests_passed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tests_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    test_results: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    hints_unlocked: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    feedback: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)


class ResourceProgress(Base):
    """Tracks watched/read state for individual subtopic resources."""

    __tablename__ = "resource_progress"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", "subtopic_key", "resource_id", name="uq_user_resource_prog"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    subtopic_key: Mapped[str] = mapped_column(String(120), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(120), nullable=False)
    completed: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=True)


class StickyNote(Base):
    """Draggable, pinnable, color-customizable sticky notes for topic pages and dashboard."""

    __tablename__ = "sticky_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_slug: Mapped[str | None] = mapped_column(String(120), index=True, nullable=True)
    title: Mapped[str] = mapped_column(String(160), default="Note", nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    color: Mapped[str] = mapped_column(String(24), default="neon", nullable=False)  # neon|amber|cyan|rose|slate
    pinned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    pos_x: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    pos_y: Mapped[float] = mapped_column(Float, default=20.0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)


class NotebookAnnotation(Base):
    """Personal annotations attached to a subtopic's interactive notebook."""

    __tablename__ = "notebook_annotations"
    __table_args__ = (UniqueConstraint("user_id", "topic_id", "subtopic_key", name="uq_user_nb_annotation"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    subtopic_key: Mapped[str] = mapped_column(String(120), nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, onupdate=_utcnow, nullable=False)
