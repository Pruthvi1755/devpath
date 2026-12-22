export type ViewMode = 'dashboard' | 'roadmap' | 'ide' | 'assignments' | 'github';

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
  prerequisites: string[];
  status: 'locked' | 'available' | 'in_progress' | 'completed';
  mastery_pct: number;
  subtopics_done: number;
  subtopics_total: number;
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
