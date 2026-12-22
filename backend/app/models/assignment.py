from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.curriculum import Topic


def _utcnow() -> datetime:
    return datetime.now(UTC)


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slug: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    topic_id: Mapped[int] = mapped_column(ForeignKey("topics.id", ondelete="CASCADE"), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    difficulty: Mapped[str] = mapped_column(String(32), default="Beginner", nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    is_capstone: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=250, nullable=False)
    language: Mapped[str] = mapped_column(String(32), default="python", nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    constraints: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    acceptance_criteria: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    starter_files: Mapped[dict[str, str]] = mapped_column(JSON, default=dict, nullable=False)
    test_cases: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    code_review_rubric: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    github_dir: Mapped[str] = mapped_column(String(200), default="projects", nullable=False)

    topic: Mapped["Topic"] = relationship(back_populates="assignments")
    submissions: Mapped[list["AssignmentSubmission"]] = relationship(
        back_populates="assignment", cascade="all, delete-orphan"
    )


class AssignmentSubmission(Base):
    __tablename__ = "assignment_submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True, nullable=False)
    assignment_id: Mapped[int] = mapped_column(ForeignKey("assignments.id", ondelete="CASCADE"), index=True, nullable=False)
    files: Mapped[dict[str, str]] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="submitted", nullable=False)  # pending_verification|failed|passed
    tests_passed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tests_total: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    test_results: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    review_feedback: Mapped[str] = mapped_column(Text, default="", nullable=False)
    stdout: Mapped[str] = mapped_column(Text, default="", nullable=False)
    stderr: Mapped[str] = mapped_column(Text, default="", nullable=False)
    github_commit_sha: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow, nullable=False)

    assignment: Mapped[Assignment] = relationship(back_populates="submissions")
