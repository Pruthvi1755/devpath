export type ViewMode = 'dashboard' | 'roadmap' | 'ide' | 'assignments' | 'github' | 'cms';

export type SubtopicStatus = 'not_started' | 'learning' | 'practicing' | 'completed' | 'mastered';

export type MentorMode = 'explain' | 'clarify' | 'hint' | 'review' | 'debug' | 'interview' | 'quiz';

export interface User {
  id: number;
  username: string;
  email: string;
  display_name: string;
  xp: number;
  rank: string;
  streak_days: number;
  longest_streak: number;
  last_active_date: string | null;
  created_at: string;
}

export interface RoadmapNode {
  id: number;
  slug: string;
  title: string;
  category: string;
  tier: number;
  order_index: number;
  difficulty: string;
  estimated_hours: number;
  xp_reward: number;
  summary: string;
  pos_x: number;
  pos_y: number;
  phase_number: number;
  phase_title: string;
  is_parallel: boolean;
  is_optional: boolean;
  publication_status: string;
  prerequisites: string[];
  status: 'locked' | 'available' | 'in_progress' | 'completed';
  mastery_pct: number;
  subtopics_done: number;
  subtopics_total: number;
  verified_subtopics: number;
  assignments_passed: number;
  assignments_total: number;
}

export interface TopicDetail {
  id: number;
  slug: string;
  title: string;
  category: string;
  tier: number;
  order_index: number;
  difficulty: string;
  estimated_hours: number;
  xp_reward: number;
  summary: string;
  prerequisites: string[];
  subtopics: { key: string; title: string; minutes: number }[];
  detailed_notes: string;
  code_snippets: { title: string; language: string; code: string }[];
  common_mistakes: string[];
  real_world_applications: string[];
  youtube_tutorials: { title: string; channel: string; url: string }[];
  official_docs: { title: string; url: string }[];
  practice_exercises: { title: string; prompt: string }[];
  completion_criteria: string[];
  revision_questions: { q: string; a: string }[];
  status: string;
  mastery_pct: number;
  quiz_score_pct: number;
  completed_subtopics: string[];
  subtopic_statuses: Record<string, { status: SubtopicStatus; completed: boolean; verified: boolean }>;
  phase_number: number;
  phase_title: string;
  is_parallel: boolean;
  is_optional: boolean;
  recommended_next_slug: string | null;
  recommended_next_title: string | null;
  personal_note: string;
  next_review_date: string | null;
  assignments: {
    slug: string;
    title: string;
    difficulty: string;
    xp_reward: number;
    is_capstone: boolean;
    passed: boolean;
  }[];
}

export interface WorkspaceFile {
  id: number;
  path: string;
  language: string;
  content: string;
  assignment_slug: string | null;
  is_dirty_for_github: boolean;
  updated_at: string;
}

export interface SandboxResult {
  executed: boolean;
  status: 'ok' | 'error' | 'timeout' | 'sandbox_unavailable' | 'preview_only';
  stdout: string;
  stderr: string;
  exit_code: number | null;
  duration_ms: number;
  rows?: Record<string, unknown>[] | null;
  columns?: string[] | null;
  message: string;
  isolation: string;
}

export interface Assignment {
  id: number;
  slug: string;
  topic_id: number;
  topic_slug: string;
  topic_title: string;
  title: string;
  difficulty: string;
  order_index: number;
  is_capstone: boolean;
  xp_reward: number;
  language: string;
  description: string;
  requirements: string[];
  constraints: string[];
  acceptance_criteria: string[];
  starter_files: Record<string, string>;
  test_cases: { name: string; code: string }[];
  code_review_rubric: string[];
  github_dir: string;
  status: 'not_started' | 'attempted' | 'pending_verification' | 'passed';
  best_tests_passed: number;
  tests_total: number;
}

export interface AssignmentSubmission {
  id: number;
  assignment_id: number;
  status: string;
  tests_passed: number;
  tests_total: number;
  test_results: { name: string; passed: boolean; error: string }[];
  review_feedback: string;
  stdout: string;
  stderr: string;
  github_commit_sha: string | null;
  created_at: string;
}

export interface MentorMessage {
  id: number;
  role: 'user' | 'assistant';
  mode: string;
  content: string;
  selected_code: string | null;
  error_context: string | null;
  provider: string;
  created_at: string;
}

export interface MentorConversation {
  id: number;
  topic_slug: string | null;
  assignment_slug: string | null;
  mode: string;
  title: string;
  created_at: string;
  updated_at: string;
  messages: MentorMessage[];
}

export interface HeatmapDay {
  date: string;
  count: number;
  xp: number;
  level: 0 | 1 | 2 | 3 | 4;
}

export interface DashboardData {
  xp: number;
  level: number;
  rank: string;
  next_rank: string | null;
  next_rank_xp: number;
  ranks: { name: string; min_xp: number }[];
  streak_days: number;
  longest_streak: number;
  overall_completion_pct: number;
  average_mastery_pct: number;
  topics_completed: number;
  topics_total: number;
  assignments_passed: number;
  assignments_total: number;
  revision_queue: {
    topic_slug: string;
    topic_title: string;
    next_review_date: string;
    last_confidence: number;
    interval_days: number;
  }[];
  weak_topics: {
    slug: string;
    title: string;
    mastery_pct: number;
    quiz_score_pct: number;
    reason: string;
  }[];
  recommended_tasks: {
    type: string;
    title: string;
    topic_slug: string;
    detail: string;
  }[];
  weekly_report: {
    week_start: string;
    xp_earned: number;
    subtopics_completed: number;
    assignments_passed: number;
    revisions_completed: number;
    active_days: number;
  };
  heatmap: HeatmapDay[];
  achievements: {
    slug: string;
    title: string;
    description: string;
    icon: string;
    xp_bonus: number;
    unlocked: boolean;
    unlocked_at: string | null;
  }[];
}

export interface GitHubStatus {
  oauth_configured: boolean;
  connected: boolean;
  github_login: string | null;
  github_avatar_url: string | null;
  repo_full_name: string | null;
  default_branch: string;
  last_synced_at: string | null;
  dirty_files: string[];
  heatmap: HeatmapDay[];
}

export interface GitHubCommit {
  sha: string;
  full_sha: string;
  message: string;
  author: string;
  date: string;
  url: string;
}

export interface NotebookCell {
  id: string;
  type: 'markdown' | 'code';
  section: string;
  step: number;
  title: string;
  content: string;
  language?: string;
  output?: string;
  expandable?: string;
  runnable?: boolean;
}

export interface SubtopicExercise {
  id: string;
  kind: string;
  title: string;
  difficulty: string;
  language: string;
  problem: string;
  requirements: string[];
  expected_output: string;
  constraints: string[];
  starter_code: string;
  visible_tests: { name: string; code: string }[];
  hidden_test_count: number;
  hints_total: number;
  hints_unlocked: number;
  unlocked_hints: string[];
  attempted: boolean;
  passed: boolean;
  solution: string | null;
  last_submission: {
    status: string;
    tests_passed: number;
    tests_total: number;
    feedback: string;
    test_results: { name: string; hidden?: boolean; passed: boolean; error: string }[];
    created_at: string;
  } | null;
}

export interface SubtopicResource {
  id: string;
  kind: 'doc' | 'video' | 'tutorial' | 'reading';
  title: string;
  source: string;
  url: string;
  duration?: string;
  difficulty?: string;
  completed: boolean;
}

export interface SubtopicRevisionData {
  flashcards?: { front: string; back: string }[];
  active_recall?: { q: string; a: string }[];
  mcqs?: { id: string; question: string; options: string[]; correct_index: number; explanation: string }[];
  code_predictions?: { id: string; language: string; code: string; options: string[]; correct_index: number; explanation: string }[];
  interview_questions?: string[];
  explanation_challenges?: string[];
}

export interface SubtopicLessonDetail {
  topic_slug: string;
  topic_title: string;
  phase_number: number;
  phase_title: string;
  subtopic_key: string;
  title: string;
  order_index: number;
  estimated_minutes: number;
  publication_status: 'draft' | 'published';
  status: SubtopicStatus;
  completed: boolean;
  verified: boolean;
  lesson_cells: NotebookCell[];
  exercises: SubtopicExercise[];
  resources: SubtopicResource[];
  revision_data: SubtopicRevisionData;
  annotation: string;
}

export interface StickyNote {
  id: number;
  topic_slug: string | null;
  title: string;
  content: string;
  color: 'neon' | 'amber' | 'cyan' | 'rose' | 'slate';
  pinned: boolean;
  pos_x: number;
  pos_y: number;
}

export interface CmsCoverageReport {
  summary: {
    phases_total: number;
    chapters_total: number;
    subtopics_total: number;
    published_subtopics: number;
    draft_subtopics: number;
    notes_coverage_pct: number;
    exercises_coverage_pct: number;
    videos_coverage_pct: number;
    docs_coverage_pct: number;
    revision_coverage_pct: number;
    warnings_count: number;
  };
  phases: {
    phase_number: number;
    phase_title: string;
    subtopics_total: number;
    notes_complete: number;
    exercises_complete: number;
    videos_complete: number;
    docs_complete: number;
    revision_complete: number;
    chapters: {
      slug: string;
      title: string;
      order_index: number;
      is_parallel: boolean;
      is_optional: boolean;
      publication_status: string;
      subtopics_total: number;
      notes_complete: number;
      exercises_complete: number;
      videos_complete: number;
      docs_complete: number;
      revision_complete: number;
      warnings_count: number;
    }[];
  }[];
  missing_items: {
    chapter_slug: string;
    chapter_title: string;
    subtopic_key: string;
    subtopic_title: string;
    warnings: string[];
  }[];
}
