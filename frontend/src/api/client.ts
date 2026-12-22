import type {
  Assignment,
  AssignmentSubmission,
  DashboardData,
  GitHubCommit,
  GitHubStatus,
  MentorConversation,
  MentorMode,
  RoadmapNode,
  SandboxResult,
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
};
