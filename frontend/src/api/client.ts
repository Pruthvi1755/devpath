import type {
  Assignment,
  AssignmentSubmission,
  CmsCoverageReport,
  DashboardData,
  GitHubCommit,
  GitHubStatus,
  MentorConversation,
  MentorMode,
  RoadmapNode,
  SandboxResult,
  StickyNote,
  SubtopicLessonDetail,
  SubtopicStatus,
  TopicDetail,
  User,
  WorkspaceFile,
} from '../types';

const API_BASE = import.meta.env.VITE_API_BASE_URL || '/api/v1';

const TOKEN_KEY = 'devpath_access_token';
const REFRESH_KEY = 'devpath_refresh_token';

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setStoredTokens(access: string, refresh: string): void {
  localStorage.setItem(TOKEN_KEY, access);
  localStorage.setItem(REFRESH_KEY, refresh);
}

export function clearStoredTokens(): void {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...((init.headers as Record<string, string>) || {}),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  let res: Response;
  try {
    res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  } catch {
    throw new ApiError(
      0,
      `Cannot reach DevPath API (${API_BASE}${path}). Verify the FastAPI backend is running on http://127.0.0.1:8000 and check CORS/proxy settings.`,
    );
  }
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      if (typeof data.detail === 'string') {
        detail = data.detail;
      } else if (Array.isArray(data.detail)) {
        detail = data.detail
          .map((item: { loc?: (string | number)[]; msg?: string }) => {
            const field = item.loc ? String(item.loc[item.loc.length - 1] ?? '') : '';
            return field ? `${field}: ${item.msg || 'invalid value'}` : item.msg || 'invalid value';
          })
          .join(' · ');
      }
    } catch {
      // ignore non-JSON body
    }
    throw new ApiError(res.status, detail);
  }
  return res.json() as Promise<T>;
}

export const api = {
  // Auth
  register: (payload: { username: string; email: string; password: string; display_name?: string }) =>
    request<{ access_token: string; refresh_token: string; user: User }>('/auth/register', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  login: (payload: { identifier: string; password: string }) =>
    request<{ access_token: string; refresh_token: string; user: User }>('/auth/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  me: () => request<User>('/auth/me'),

  // Curriculum
  roadmap: () => request<RoadmapNode[]>('/curriculum/roadmap'),
  topic: (slug: string) => request<TopicDetail>(`/curriculum/topics/${slug}`),
  toggleSubtopic: (slug: string, key: string, completed: boolean) =>
    request<{ mastery_pct: number; status: string; xp: number; rank: string }>(
      `/curriculum/topics/${slug}/subtopics/${key}`,
      { method: 'PUT', body: JSON.stringify({ completed }) },
    ),
  saveNote: (slug: string, content: string) =>
    request<{ content: string; updated_at: string }>(`/curriculum/topics/${slug}/notes`, {
      method: 'PUT',
      body: JSON.stringify({ content }),
    }),
  reviewTopic: (slug: string, confidence: number, quiz_score_pct?: number) =>
    request<{ next_review_date: string; interval_days: number; xp: number; rank: string }>(
      `/curriculum/topics/${slug}/review`,
      { method: 'POST', body: JSON.stringify({ confidence, quiz_score_pct }) },
    ),

  // Progression
  dashboard: () => request<DashboardData>('/progression/dashboard'),

  // Workspace & Sandbox
  listFiles: () => request<WorkspaceFile[]>('/workspace/files'),
  saveFile: (payload: { path: string; language: string; content: string; assignment_slug?: string | null }) =>
    request<WorkspaceFile>('/workspace/files', { method: 'PUT', body: JSON.stringify(payload) }),
  deleteFile: (path: string) =>
    request<{ deleted: string }>(`/workspace/files?path=${encodeURIComponent(path)}`, { method: 'DELETE' }),
  sandboxStatus: () => request<{ available: boolean; reason?: string; docker_version?: string }>('/sandbox/status'),
  runCode: (payload: { language: string; code: string; stdin?: string; files?: Record<string, string> }) =>
    request<SandboxResult>('/sandbox/run', { method: 'POST', body: JSON.stringify(payload) }),

  // Assignments
  assignments: () => request<Assignment[]>('/assignments'),
  submissions: (slug: string) => request<AssignmentSubmission[]>(`/assignments/${slug}/submissions`),
  submitAssignment: (slug: string, files: Record<string, string>) =>
    request<AssignmentSubmission>(`/assignments/${slug}/submit`, {
      method: 'POST',
      body: JSON.stringify({ files }),
    }),

  // AI Mentor
  mentorStatus: () => request<{ openai_configured: boolean; model: string }>('/mentor/status'),
  conversations: () => request<MentorConversation[]>('/mentor/conversations'),
  mentorChat: (payload: {
    conversation_id?: number | null;
    mode: MentorMode;
    message: string;
    topic_slug?: string | null;
    assignment_slug?: string | null;
    selected_code?: string | null;
    error_context?: string | null;
  }) =>
    request<{
      conversation_id: number;
      provider: string;
      user_message: MentorConversation['messages'][0];
      assistant_message: MentorConversation['messages'][0];
    }>('/mentor/chat', { method: 'POST', body: JSON.stringify(payload) }),

  // GitHub
  githubStatus: () => request<GitHubStatus>('/github/status'),
  githubAuthorizeUrl: () => request<{ url: string; state: string }>('/github/authorize-url'),
  githubConnect: (payload: { code?: string; access_token?: string; repo_full_name?: string; default_branch?: string }) =>
    request<{ connected: boolean; github_login: string; repo_full_name: string | null }>('/github/connect', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  githubRepos: () =>
    request<{ repos: { full_name: string; default_branch: string; private: boolean; html_url: string }[] }>(
      '/github/repos',
    ),
  githubSelectRepo: (repo_full_name: string, default_branch = 'main') =>
    request<{ repo_full_name: string; default_branch: string }>('/github/repo', {
      method: 'PUT',
      body: JSON.stringify({ repo_full_name, default_branch }),
    }),
  githubCommits: () => request<{ commits: GitHubCommit[] }>('/github/commits'),
  githubCommit: (payload: { commit_message?: string; paths?: string[]; assignment_slug?: string }) =>
    request<{ sha: string; commit_url: string; committed_paths: string[]; message: string }>('/github/commit', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  githubDisconnect: () => request<{ connected: boolean }>('/github/disconnect', { method: 'DELETE' }),

  // Academy: Notebooks, 5-state subtopics, exercises, resources & quizzes
  subtopicLesson: (slug: string, key: string) =>
    request<SubtopicLessonDetail>(`/academy/topics/${slug}/subtopics/${key}`),
  setSubtopicStatus: (slug: string, key: string, status: SubtopicStatus) =>
    request<{
      subtopic_key: string;
      status: SubtopicStatus;
      completed: boolean;
      verified: boolean;
      mastery_pct: number;
      topic_status: string;
      xp: number;
      rank: string;
    }>(`/academy/topics/${slug}/subtopics/${key}/status`, {
      method: 'PUT',
      body: JSON.stringify({ status }),
    }),
  saveAnnotation: (slug: string, key: string, content: string) =>
    request<{ content: string; updated_at: string }>(`/academy/topics/${slug}/subtopics/${key}/annotation`, {
      method: 'PUT',
      body: JSON.stringify({ content }),
    }),
  unlockHint: (slug: string, key: string, exerciseId: string) =>
    request<{ hints_unlocked: number; hints_total: number; unlocked_hints: string[] }>(
      `/academy/topics/${slug}/subtopics/${key}/exercises/${exerciseId}/hint`,
      { method: 'POST' },
    ),
  submitExercise: (slug: string, key: string, exerciseId: string, code: string) =>
    request<{
      status: string;
      tests_passed: number;
      tests_total: number;
      test_results: { name: string; hidden?: boolean; passed: boolean; error: string }[];
      feedback: string;
      solution: string | null;
      verified: boolean;
    }>(`/academy/topics/${slug}/subtopics/${key}/exercises/${exerciseId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ code }),
    }),
  toggleResource: (slug: string, key: string, resourceId: string, completed: boolean) =>
    request<{ resource_id: string; completed: boolean }>(
      `/academy/topics/${slug}/subtopics/${key}/resources/${resourceId}`,
      { method: 'PUT', body: JSON.stringify({ completed }) },
    ),
  submitQuiz: (slug: string, key: string, answers: Record<string, number>) =>
    request<{
      score_pct: number;
      correct: number;
      total: number;
      results: { id: string; correct: boolean; chosen_index: number | null; correct_index: number; explanation: string }[];
      next_review_date: string;
      interval_days: number;
    }>(`/academy/topics/${slug}/subtopics/${key}/quiz`, {
      method: 'POST',
      body: JSON.stringify({ answers }),
    }),

  // Sticky Notes & Markdown Export
  listStickyNotes: (params?: { topic_slug?: string; q?: string; pinned_only?: boolean }) => {
    const qs = new URLSearchParams();
    if (params?.topic_slug) qs.set('topic_slug', params.topic_slug);
    if (params?.q) qs.set('q', params.q);
    if (params?.pinned_only) qs.set('pinned_only', 'true');
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request<StickyNote[]>(`/notes/sticky${suffix}`);
  },
  createStickyNote: (payload: Omit<StickyNote, 'id'>) =>
    request<StickyNote>('/notes/sticky', { method: 'POST', body: JSON.stringify(payload) }),
  updateStickyNote: (id: number, payload: Partial<Omit<StickyNote, 'id'>>) =>
    request<StickyNote>(`/notes/sticky/${id}`, { method: 'PUT', body: JSON.stringify(payload) }),
  deleteStickyNote: (id: number) =>
    request<{ deleted: number }>(`/notes/sticky/${id}`, { method: 'DELETE' }),
  exportTopicMarkdown: async (slug: string): Promise<string> => {
    const token = getStoredToken();
    const res = await fetch(`${API_BASE}/notes/export/${slug}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!res.ok) throw new ApiError(res.status, 'Export failed');
    return res.text();
  },

  // CMS & Coverage Tracker
  cmsCoverage: () => request<CmsCoverageReport>('/cms/coverage'),
  cmsValidate: () => request<{ valid: boolean; warnings_count: number; missing_items: CmsCoverageReport['missing_items'] }>('/cms/validate', { method: 'POST' }),
  cmsChapter: (slug: string) =>
    request<{
      slug: string;
      title: string;
      phase_number: number;
      phase_title: string;
      difficulty: string;
      summary: string;
      is_parallel: boolean;
      is_optional: boolean;
      publication_status: 'draft' | 'published';
      subtopics: {
        key: string;
        title: string;
        estimated_minutes: number;
        publication_status: 'draft' | 'published';
        source_file: string;
        cells_count: number;
        exercises_count: number;
        resources_count: number;
        warnings: string[];
      }[];
    }>(`/cms/chapters/${slug}`),
  cmsUpdateChapter: (slug: string, payload: { publication_status?: 'draft' | 'published'; title?: string; summary?: string }) =>
    request(`/cms/chapters/${slug}`, { method: 'PUT', body: JSON.stringify(payload) }),
  cmsUpdateSubtopic: (slug: string, key: string, payload: Record<string, unknown>) =>
    request<{ subtopic_key: string; publication_status: string; warnings: string[] }>(
      `/cms/subtopics/${slug}/${key}`,
      { method: 'PUT', body: JSON.stringify(payload) },
    ),
  cmsImport: (payload: Record<string, unknown>) =>
    request<{
      chapters_created: number;
      chapters_updated: number;
      lessons_created: number;
      lessons_updated: number;
      warnings_count: number;
      warnings: string[];
    }>('/cms/import', { method: 'POST', body: JSON.stringify({ payload }) }),
};
