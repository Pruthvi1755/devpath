"""Academy upgrade: 12-phase metadata, 5-state subtopic status, notebooks, exercises, resources & sticky notes.

Revision ID: 0002_academy_upgrade
Revises: 0001_initial
Create Date: 2026-12-22
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002_academy_upgrade"
down_revision: str | None = "0001_initial"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # Extend topics with 12-phase & parallel/optional/publication metadata
    with op.batch_alter_table("topics") as batch_op:
        batch_op.add_column(sa.Column("phase_number", sa.Integer(), nullable=False, server_default="1"))
        batch_op.add_column(sa.Column("phase_title", sa.String(length=120), nullable=False, server_default="Developer Foundations"))
        batch_op.add_column(sa.Column("is_parallel", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column("is_optional", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column("publication_status", sa.String(length=24), nullable=False, server_default="published"))

    # Extend subtopic_progress with 5-state status & verified mastery flag
    with op.batch_alter_table("subtopic_progress") as batch_op:
        batch_op.add_column(sa.Column("status", sa.String(length=24), nullable=False, server_default="not_started"))
        batch_op.add_column(sa.Column("verified", sa.Boolean(), nullable=False, server_default=sa.false()))

    # SubtopicLesson (structured 11-step notebook, exercises, resources, revision)
    op.create_table(
        "subtopic_lessons",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subtopic_key", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False, server_default="20"),
        sa.Column("publication_status", sa.String(length=24), nullable=False, server_default="published"),
        sa.Column("source_file", sa.String(length=200), nullable=False, server_default=""),
        sa.Column("lesson_cells", sa.JSON(), nullable=False),
        sa.Column("exercises", sa.JSON(), nullable=False),
        sa.Column("resources", sa.JSON(), nullable=False),
        sa.Column("revision_data", sa.JSON(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("topic_id", "subtopic_key", name="uq_subtopic_lesson"),
    )
    op.create_index("ix_subtopic_lessons_topic_id", "subtopic_lessons", ["topic_id"])
    op.create_index("ix_subtopic_lessons_subtopic_key", "subtopic_lessons", ["subtopic_key"])

    # ExerciseSubmission
    op.create_table(
        "exercise_submissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subtopic_key", sa.String(length=120), nullable=False),
        sa.Column("exercise_id", sa.String(length=120), nullable=False),
        sa.Column("code", sa.Text(), nullable=False, server_default=""),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="attempted"),
        sa.Column("tests_passed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tests_total", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("test_results", sa.JSON(), nullable=False),
        sa.Column("hints_unlocked", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("feedback", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_exercise_submissions_user_id", "exercise_submissions", ["user_id"])
    op.create_index("ix_exercise_submissions_topic_id", "exercise_submissions", ["topic_id"])
    op.create_index("ix_exercise_submissions_subtopic_key", "exercise_submissions", ["subtopic_key"])
    op.create_index("ix_exercise_submissions_exercise_id", "exercise_submissions", ["exercise_id"])

    # ResourceProgress
    op.create_table(
        "resource_progress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subtopic_key", sa.String(length=120), nullable=False),
        sa.Column("resource_id", sa.String(length=120), nullable=False),
        sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "topic_id", "subtopic_key", "resource_id", name="uq_user_resource_prog"),
    )
    op.create_index("ix_resource_progress_user_id", "resource_progress", ["user_id"])
    op.create_index("ix_resource_progress_topic_id", "resource_progress", ["topic_id"])

    # StickyNote
    op.create_table(
        "sticky_notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_slug", sa.String(length=120), nullable=True),
        sa.Column("title", sa.String(length=160), nullable=False, server_default="Note"),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("color", sa.String(length=24), nullable=False, server_default="neon"),
        sa.Column("pinned", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("pos_x", sa.Float(), nullable=False, server_default="20.0"),
        sa.Column("pos_y", sa.Float(), nullable=False, server_default="20.0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_sticky_notes_user_id", "sticky_notes", ["user_id"])
    op.create_index("ix_sticky_notes_topic_slug", "sticky_notes", ["topic_slug"])

    # NotebookAnnotation
    op.create_table(
        "notebook_annotations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subtopic_key", sa.String(length=120), nullable=False),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "topic_id", "subtopic_key", name="uq_user_nb_annotation"),
    )
    op.create_index("ix_notebook_annotations_user_id", "notebook_annotations", ["user_id"])
    op.create_index("ix_notebook_annotations_topic_id", "notebook_annotations", ["topic_id"])


def downgrade() -> None:
    op.drop_table("notebook_annotations")
    op.drop_table("sticky_notes")
    op.drop_table("resource_progress")
    op.drop_table("exercise_submissions")
    op.drop_table("subtopic_lessons")
    with op.batch_alter_table("subtopic_progress") as batch_op:
        batch_op.drop_column("verified")
        batch_op.drop_column("status")
    with op.batch_alter_table("topics") as batch_op:
        batch_op.drop_column("publication_status")
        batch_op.drop_column("is_optional")
        batch_op.drop_column("is_parallel")
        batch_op.drop_column("phase_title")
        batch_op.drop_column("phase_number")
