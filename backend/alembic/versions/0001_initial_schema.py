"""Initial DevPath schema.

Revision ID: 0001_initial
Revises:
Create Date: 2026-12-22
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=64), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False, server_default=""),
        sa.Column("xp", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("rank", sa.String(length=64), nullable=False, server_default="Novice"),
        sa.Column("streak_days", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("longest_streak", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_active_date", sa.String(length=10), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_users_id", "users", ["id"])
    op.create_index("ix_users_username", "users", ["username"], unique=True)
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "github_connections",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True),
        sa.Column("github_login", sa.String(length=100), nullable=False),
        sa.Column("github_avatar_url", sa.String(length=500), nullable=False, server_default=""),
        sa.Column("encrypted_access_token", sa.Text(), nullable=False),
        sa.Column("repo_full_name", sa.String(length=255), nullable=True),
        sa.Column("default_branch", sa.String(length=100), nullable=False, server_default="main"),
        sa.Column("last_synced_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "topics",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("category", sa.String(length=80), nullable=False),
        sa.Column("tier", sa.Integer(), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False, unique=True),
        sa.Column("difficulty", sa.String(length=32), nullable=False, server_default="Beginner"),
        sa.Column("estimated_hours", sa.Integer(), nullable=False, server_default="10"),
        sa.Column("xp_reward", sa.Integer(), nullable=False, server_default="150"),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("pos_x", sa.Float(), nullable=False, server_default="0"),
        sa.Column("pos_y", sa.Float(), nullable=False, server_default="0"),
        sa.Column("prerequisites", sa.JSON(), nullable=False),
        sa.Column("subtopics", sa.JSON(), nullable=False),
        sa.Column("detailed_notes", sa.Text(), nullable=False),
        sa.Column("code_snippets", sa.JSON(), nullable=False),
        sa.Column("common_mistakes", sa.JSON(), nullable=False),
        sa.Column("real_world_applications", sa.JSON(), nullable=False),
        sa.Column("youtube_tutorials", sa.JSON(), nullable=False),
        sa.Column("official_docs", sa.JSON(), nullable=False),
        sa.Column("practice_exercises", sa.JSON(), nullable=False),
        sa.Column("completion_criteria", sa.JSON(), nullable=False),
        sa.Column("revision_questions", sa.JSON(), nullable=False),
    )
    op.create_index("ix_topics_slug", "topics", ["slug"], unique=True)

    op.create_table(
        "topic_progress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="locked"),
        sa.Column("mastery_pct", sa.Float(), nullable=False, server_default="0"),
        sa.Column("quiz_score_pct", sa.Float(), nullable=False, server_default="0"),
        sa.Column("last_reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "topic_id", name="uq_user_topic_progress"),
    )
    op.create_index("ix_topic_progress_user_id", "topic_progress", ["user_id"])
    op.create_index("ix_topic_progress_topic_id", "topic_progress", ["topic_id"])

    op.create_table(
        "subtopic_progress",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("subtopic_key", sa.String(length=100), nullable=False),
        sa.Column("completed", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.UniqueConstraint("user_id", "topic_id", "subtopic_key", name="uq_user_subtopic"),
    )
    op.create_index("ix_subtopic_progress_user_id", "subtopic_progress", ["user_id"])
    op.create_index("ix_subtopic_progress_topic_id", "subtopic_progress", ["topic_id"])

    op.create_table(
        "personal_notes",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "topic_id", name="uq_user_topic_note"),
    )
    op.create_index("ix_personal_notes_user_id", "personal_notes", ["user_id"])
    op.create_index("ix_personal_notes_topic_id", "personal_notes", ["topic_id"])

    op.create_table(
        "revision_items",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("interval_days", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("ease_factor", sa.Float(), nullable=False, server_default="2.5"),
        sa.Column("repetitions", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_confidence", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("next_review_date", sa.String(length=10), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "topic_id", name="uq_user_topic_revision"),
    )
    op.create_index("ix_revision_items_user_id", "revision_items", ["user_id"])
    op.create_index("ix_revision_items_topic_id", "revision_items", ["topic_id"])

    op.create_table(
        "assignments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=100), nullable=False),
        sa.Column("topic_id", sa.Integer(), sa.ForeignKey("topics.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("difficulty", sa.String(length=32), nullable=False, server_default="Beginner"),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("is_capstone", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("xp_reward", sa.Integer(), nullable=False, server_default="250"),
        sa.Column("language", sa.String(length=32), nullable=False, server_default="python"),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("requirements", sa.JSON(), nullable=False),
        sa.Column("constraints", sa.JSON(), nullable=False),
        sa.Column("acceptance_criteria", sa.JSON(), nullable=False),
        sa.Column("starter_files", sa.JSON(), nullable=False),
        sa.Column("test_cases", sa.JSON(), nullable=False),
        sa.Column("code_review_rubric", sa.JSON(), nullable=False),
        sa.Column("github_dir", sa.String(length=200), nullable=False, server_default="projects"),
    )
    op.create_index("ix_assignments_slug", "assignments", ["slug"], unique=True)
    op.create_index("ix_assignments_topic_id", "assignments", ["topic_id"])

    op.create_table(
        "assignment_submissions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("assignment_id", sa.Integer(), sa.ForeignKey("assignments.id", ondelete="CASCADE"), nullable=False),
        sa.Column("files", sa.JSON(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False, server_default="submitted"),
        sa.Column("tests_passed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tests_total", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("test_results", sa.JSON(), nullable=False),
        sa.Column("review_feedback", sa.Text(), nullable=False, server_default=""),
        sa.Column("stdout", sa.Text(), nullable=False, server_default=""),
        sa.Column("stderr", sa.Text(), nullable=False, server_default=""),
        sa.Column("github_commit_sha", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_assignment_submissions_user_id", "assignment_submissions", ["user_id"])
    op.create_index("ix_assignment_submissions_assignment_id", "assignment_submissions", ["assignment_id"])

    op.create_table(
        "workspace_files",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("path", sa.String(length=255), nullable=False),
        sa.Column("language", sa.String(length=32), nullable=False, server_default="python"),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("assignment_slug", sa.String(length=100), nullable=True),
        sa.Column("is_dirty_for_github", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "path", name="uq_user_workspace_path"),
    )
    op.create_index("ix_workspace_files_user_id", "workspace_files", ["user_id"])
    op.create_index("ix_workspace_files_assignment_slug", "workspace_files", ["assignment_slug"])

    op.create_table(
        "mentor_conversations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("topic_slug", sa.String(length=100), nullable=True),
        sa.Column("assignment_slug", sa.String(length=100), nullable=True),
        sa.Column("mode", sa.String(length=40), nullable=False, server_default="explain"),
        sa.Column("title", sa.String(length=200), nullable=False, server_default="Mentor Session"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_mentor_conversations_user_id", "mentor_conversations", ["user_id"])

    op.create_table(
        "mentor_messages",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("conversation_id", sa.Integer(), sa.ForeignKey("mentor_conversations.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(length=20), nullable=False),
        sa.Column("mode", sa.String(length=40), nullable=False, server_default="explain"),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("selected_code", sa.Text(), nullable=True),
        sa.Column("error_context", sa.Text(), nullable=True),
        sa.Column("provider", sa.String(length=32), nullable=False, server_default="openai"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_mentor_messages_conversation_id", "mentor_messages", ["conversation_id"])

    op.create_table(
        "activity_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("activity_type", sa.String(length=50), nullable=False),
        sa.Column("activity_date", sa.String(length=10), nullable=False),
        sa.Column("xp_awarded", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("topic_slug", sa.String(length=100), nullable=True),
        sa.Column("details", sa.Text(), nullable=False, server_default=""),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_activity_logs_user_id", "activity_logs", ["user_id"])
    op.create_index("ix_activity_logs_activity_date", "activity_logs", ["activity_date"])

    op.create_table(
        "achievements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("slug", sa.String(length=80), nullable=False, unique=True),
        sa.Column("title", sa.String(length=120), nullable=False),
        sa.Column("description", sa.String(length=300), nullable=False),
        sa.Column("icon", sa.String(length=40), nullable=False, server_default="trophy"),
        sa.Column("xp_bonus", sa.Integer(), nullable=False, server_default="50"),
        sa.Column("criteria_type", sa.String(length=50), nullable=False),
        sa.Column("criteria_value", sa.Integer(), nullable=False, server_default="1"),
    )

    op.create_table(
        "user_achievements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("achievement_id", sa.Integer(), sa.ForeignKey("achievements.id", ondelete="CASCADE"), nullable=False),
        sa.Column("unlocked_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    )
    op.create_index("ix_user_achievements_user_id", "user_achievements", ["user_id"])

    op.create_table(
        "weekly_reports",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("week_start", sa.String(length=10), nullable=False),
        sa.Column("xp_earned", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("subtopics_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("assignments_passed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("revisions_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("summary", sa.JSON(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "week_start", name="uq_user_week_report"),
    )
    op.create_index("ix_weekly_reports_user_id", "weekly_reports", ["user_id"])


def downgrade() -> None:
    op.drop_table("weekly_reports")
    op.drop_table("user_achievements")
    op.drop_table("achievements")
    op.drop_table("activity_logs")
    op.drop_table("mentor_messages")
    op.drop_table("mentor_conversations")
    op.drop_table("workspace_files")
    op.drop_table("assignment_submissions")
    op.drop_table("assignments")
    op.drop_table("revision_items")
    op.drop_table("personal_notes")
    op.drop_table("subtopic_progress")
    op.drop_table("topic_progress")
    op.drop_table("topics")
    op.drop_table("github_connections")
    op.drop_table("users")
