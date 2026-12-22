from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class RegisterRequest(BaseModel):
    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_-]+$")
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(default="", max_length=120)


class LoginRequest(BaseModel):
    identifier: str = Field(min_length=1, max_length=255, description="Username or email")
    password: str = Field(min_length=1, max_length=128)


class RefreshRequest(BaseModel):
    refresh_token: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    email: str
    display_name: str
    xp: int
    rank: str
    streak_days: int
    longest_streak: int
    last_active_date: str | None
    created_at: datetime


class AuthResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class RoadmapNodeOut(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    tier: int
    order_index: int
    difficulty: str
    estimated_hours: int
    xp_reward: int
    summary: str
    pos_x: float
    pos_y: float
    phase_number: int = 1
    phase_title: str = "Developer Foundations"
    is_parallel: bool = False
    is_optional: bool = False
    publication_status: str = "published"
    prerequisites: list[str]
    status: str
    mastery_pct: float
    subtopics_done: int
    subtopics_total: int
    verified_subtopics: int = 0
    assignments_passed: int
    assignments_total: int


class TopicDetailOut(BaseModel):
    id: int
    slug: str
    title: str
    category: str
    tier: int
    order_index: int
    difficulty: str
    estimated_hours: int
    xp_reward: int
    summary: str
    prerequisites: list[str]
    subtopics: list[dict[str, Any]]
    detailed_notes: str
    code_snippets: list[dict[str, Any]]
    common_mistakes: list[str]
    real_world_applications: list[str]
    youtube_tutorials: list[dict[str, str]]
    official_docs: list[dict[str, str]]
    practice_exercises: list[dict[str, Any]]
    completion_criteria: list[str]
    revision_questions: list[dict[str, str]]
    status: str
    mastery_pct: float
    quiz_score_pct: float
    completed_subtopics: list[str]
    subtopic_statuses: dict[str, dict[str, Any]] = {}
    phase_number: int = 1
    phase_title: str = "Developer Foundations"
    is_parallel: bool = False
    is_optional: bool = False
    recommended_next_slug: str | None = None
    recommended_next_title: str | None = None
    personal_note: str
    next_review_date: str | None
    assignments: list[dict[str, Any]]


class SubtopicToggleRequest(BaseModel):
    completed: bool


class PersonalNoteUpdateRequest(BaseModel):
    content: str = Field(max_length=50000)


class RevisionReviewRequest(BaseModel):
    confidence: int = Field(ge=1, le=5, description="1=Forgot, 5=Mastered")
    quiz_score_pct: float | None = Field(default=None, ge=0.0, le=100.0)


class WorkspaceFileIn(BaseModel):
    path: str = Field(min_length=1, max_length=255)
    language: str = Field(default="python", max_length=32)
    content: str = Field(default="", max_length=500000)
    assignment_slug: str | None = Field(default=None, max_length=100)


class WorkspaceFileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    path: str
    language: str
    content: str
    assignment_slug: str | None
    is_dirty_for_github: bool
    updated_at: datetime


class SandboxRunRequest(BaseModel):
    language: Literal["python", "javascript", "bash", "sql", "html", "css", "json", "yaml"]
    code: str = Field(max_length=200000)
    stdin: str = Field(default="", max_length=50000)
    files: dict[str, str] | None = None


class SandboxRunResponse(BaseModel):
    executed: bool
    status: str  # ok | error | timeout | sandbox_unavailable | preview_only
    stdout: str = ""
    stderr: str = ""
    exit_code: int | None = None
    duration_ms: int = 0
    rows: list[dict[str, Any]] | None = None
    columns: list[str] | None = None
    message: str = ""
    isolation: str = ""


class AssignmentOut(BaseModel):
    id: int
    slug: str
    topic_id: int
    topic_slug: str
    topic_title: str
    title: str
    difficulty: str
    order_index: int
    is_capstone: bool
    xp_reward: int
    language: str
    description: str
    requirements: list[str]
    constraints: list[str]
    acceptance_criteria: list[str]
    starter_files: dict[str, str]
    test_cases: list[dict[str, Any]]
    code_review_rubric: list[str]
    github_dir: str
    status: str  # not_started | attempted | pending_verification | passed
    best_tests_passed: int
    tests_total: int


class AssignmentSubmitRequest(BaseModel):
    files: dict[str, str]


class AssignmentSubmissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    assignment_id: int
    status: str
    tests_passed: int
    tests_total: int
    test_results: list[dict[str, Any]]
    review_feedback: str
    stdout: str
    stderr: str
    github_commit_sha: str | None
    created_at: datetime


class MentorChatRequest(BaseModel):
    conversation_id: int | None = None
    mode: Literal["explain", "clarify", "hint", "review", "debug", "interview", "quiz"] = "explain"
    message: str = Field(min_length=1, max_length=10000)
    topic_slug: str | None = None
    assignment_slug: str | None = None
    selected_code: str | None = Field(default=None, max_length=50000)
    error_context: str | None = Field(default=None, max_length=20000)


class MentorMessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    mode: str
    content: str
    selected_code: str | None
    error_context: str | None
    provider: str
    created_at: datetime


class MentorConversationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic_slug: str | None
    assignment_slug: str | None
    mode: str
    title: str
    created_at: datetime
    updated_at: datetime
    messages: list[MentorMessageOut] = []


class GitHubConnectRequest(BaseModel):
    code: str | None = None
    access_token: str | None = None
    repo_full_name: str | None = None
    default_branch: str = "main"


class GitHubRepoSelectRequest(BaseModel):
    repo_full_name: str = Field(pattern=r"^[a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+$")
    default_branch: str = Field(default="main", max_length=100)


class GitHubCommitRequest(BaseModel):
    commit_message: str | None = Field(default=None, max_length=250)
    paths: list[str] | None = None
    assignment_slug: str | None = None
