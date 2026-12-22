import { useEffect, useState } from 'react';
import {
  ExternalLink,
  GitBranch,
  GitCommitHorizontal,
  Link2,
  RefreshCw,
  ShieldCheck,
  Unlink,
  Upload,
} from 'lucide-react';
import { api } from '../../api/client';
import type { GitHubCommit, GitHubStatus } from '../../types';
import { Heatmap } from '../ui/Heatmap';

export function GitHubView({ onProgressChanged }: { onProgressChanged: () => void }) {
  const [status, setStatus] = useState<GitHubStatus | null>(null);
  const [repos, setRepos] = useState<
    { full_name: string; default_branch: string; private: boolean; html_url: string }[]
  >([]);
  const [commits, setCommits] = useState<GitHubCommit[]>([]);
  const [patToken, setPatToken] = useState('');
  const [commitMsg, setCommitMsg] = useState('');
  const [selectedPaths, setSelectedPaths] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [banner, setBanner] = useState<{ kind: 'ok' | 'err'; text: string } | null>(null);

  async function refreshAll() {
    try {
      const st = await api.githubStatus();
      setStatus(st);
      setSelectedPaths(st.dirty_files);
      if (st.connected) {
        const [repoRes, commitRes] = await Promise.all([
          api.githubRepos().catch(() => ({ repos: [] })),
          st.repo_full_name ? api.githubCommits().catch(() => ({ commits: [] })) : Promise.resolve({ commits: [] }),
        ]);
        setRepos(repoRes.repos);
        setCommits(commitRes.commits);
      } else {
        setRepos([]);
        setCommits([]);
      }
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Failed to fetch GitHub status' });
    }
  }

  useEffect(() => {
    // Handle OAuth callback query parameter if present
    const params = new URLSearchParams(window.location.search);
    const code = params.get('code');
    if (code) {
      api
        .githubConnect({ code })
        .then(() => {
          window.history.replaceState({}, '', window.location.pathname);
          setBanner({ kind: 'ok', text: 'GitHub OAuth connected successfully.' });
          refreshAll();
        })
        .catch((err) => {
          setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'OAuth exchange failed' });
        });
    } else {
      refreshAll();
    }
  }, []);

  async function handleOAuthStart() {
    setBusy(true);
    setBanner(null);
    try {
      const res = await api.githubAuthorizeUrl();
      window.location.href = res.url;
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'OAuth unavailable' });
    } finally {
      setBusy(false);
    }
  }

  async function handlePatConnect(e: React.FormEvent) {
    e.preventDefault();
    if (!patToken.trim()) return;
    setBusy(true);
    setBanner(null);
    try {
      const res = await api.githubConnect({ access_token: patToken.trim() });
      setPatToken('');
      setBanner({ kind: 'ok', text: `Connected to GitHub as @${res.github_login}. Token encrypted at rest.` });
      await refreshAll();
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Token rejected' });
    } finally {
      setBusy(false);
    }
  }

  async function handleSelectRepo(fullName: string) {
    const repo = repos.find((r) => r.full_name === fullName);
    if (!repo) return;
    setBusy(true);
    try {
      await api.githubSelectRepo(repo.full_name, repo.default_branch);
      setBanner({ kind: 'ok', text: `Linked repository: ${repo.full_name} (${repo.default_branch})` });
      await refreshAll();
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Could not link repo' });
    } finally {
      setBusy(false);
    }
  }

  async function handleCommit() {
    if (selectedPaths.length === 0) {
      setBanner({
        kind: 'err',
        text: 'Select at least one changed file. DevPath never creates empty or artificial commits.',
      });
      return;
    }
    setBusy(true);
    setBanner(null);
    try {
      const res = await api.githubCommit({
        paths: selectedPaths,
        commit_message: commitMsg.trim() || undefined,
      });
      setCommitMsg('');
      setBanner({
        kind: 'ok',
        text: `Committed ${res.committed_paths.length} file(s) → ${res.sha.slice(0, 7)}: ${res.message}`,
      });
      onProgressChanged();
      await refreshAll();
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Commit failed' });
    } finally {
      setBusy(false);
    }
  }

  async function handleDisconnect() {
    await api.githubDisconnect();
    setBanner({ kind: 'ok', text: 'GitHub account disconnected.' });
    refreshAll();
  }

  function suggestCommitMessage() {
    if (selectedPaths.length === 0) return;
    const dirs = Array.from(
      new Set(
        selectedPaths.map((p) => (p.includes('/') ? p.split('/').slice(0, 2).join('/') : p)),
      ),
    );
    setCommitMsg(`feat: update ${dirs.slice(0, 3).join(', ')} (${selectedPaths.length} file${selectedPaths.length > 1 ? 's' : ''})`);
  }

  return (
    <div className="p-4 lg:p-6 max-w-[1440px] mx-auto space-y-5">
      <div className="brutal-card p-4 border-l-4 border-l-neon flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-[10px] uppercase tracking-widest text-neon">// VERSION CONTROL BRIDGE</div>
          <h1 className="font-pixel text-2xl text-slate-100">GITHUB REPOSITORY SYNC</h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Commit real assignment code directly to your learning repository. Zero empty or fake commits.
          </p>
        </div>
        <button
          type="button"
          onClick={refreshAll}
          className="px-3 py-1.5 bg-void border border-borderline hover:border-neon text-xs flex items-center gap-1.5 brutal-btn"
        >
          <RefreshCw className="w-3.5 h-3.5" /> REFRESH
        </button>
      </div>

      {banner && (
        <div
          className={`p-3 border text-xs ${
            banner.kind === 'ok'
              ? 'border-neon/60 bg-neon/10 text-neon'
              : 'border-danger/60 bg-danger/10 text-danger'
          }`}
        >
          {banner.text}
        </div>
      )}

      {status && (
        <>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {/* Connection Card */}
            <div className="brutal-card p-4 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                  <Link2 className="w-4 h-4 text-neon" /> AUTHORIZATION STATUS
                </h2>
                <span
                  className={`px-2 py-0.5 text-[10px] border font-bold ${
                    status.connected
                      ? 'border-neon text-neon bg-neon/10'
                      : 'border-slate-500 text-slate-400 bg-void'
                  }`}
                >
                  {status.connected ? `CONNECTED: @${status.github_login}` : 'NOT CONNECTED'}
                </span>
              </div>

              {!status.connected ? (
                <div className="space-y-4">
                  <div className="p-3 bg-void border border-borderline text-xs space-y-2">
                    <div className="text-slate-200 font-semibold">Option 1: GitHub OAuth</div>
                    {status.oauth_configured ? (
                      <button
                        type="button"
                        disabled={busy}
                        onClick={handleOAuthStart}
                        className="px-4 py-2 bg-neon text-void text-xs font-bold brutal-btn hover:bg-phosphor"
                      >
                        AUTHORIZE WITH GITHUB OAUTH
                      </button>
                    ) : (
                      <p className="text-[11px] text-amberterm">
                        OAuth requires <code>GITHUB_CLIENT_ID</code> and <code>GITHUB_CLIENT_SECRET</code> in backend <code>.env</code>. You can connect immediately below with a fine-grained Personal Access Token.
                      </p>
                    )}
                  </div>

                  <form onSubmit={handlePatConnect} className="p-3 bg-void border border-borderline space-y-2.5">
                    <div className="text-xs text-slate-200 font-semibold">
                      Option 2: Fine-Grained Personal Access Token
                    </div>
                    <input
                      type="password"
                      value={patToken}
                      onChange={(e) => setPatToken(e.target.value)}
                      placeholder="github_pat_..."
                      className="w-full px-3 py-2 bg-panel border border-borderline text-xs focus:border-neon focus:outline-none"
                    />
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[10px] text-slate-500 flex items-center gap-1">
                        <ShieldCheck className="w-3.5 h-3.5 text-neon" /> Encrypted with Fernet on backend
                      </span>
                      <button
                        type="submit"
                        disabled={busy || !patToken.trim()}
                        className="px-3 py-1.5 bg-cyanterm text-void text-xs font-bold brutal-btn disabled:opacity-50"
                      >
                        CONNECT TOKEN
                      </button>
                    </div>
                  </form>
                </div>
              ) : (
                <div className="space-y-3">
                  <div className="flex items-center justify-between p-3 bg-void border border-borderline">
                    <div className="flex items-center gap-3">
                      {status.github_avatar_url && (
                        <img
                          src={status.github_avatar_url}
                          alt={status.github_login || 'GitHub'}
                          className="w-9 h-9 border border-neon/50"
                        />
                      )}
                      <div>
                        <div className="text-xs font-bold text-slate-100">@{status.github_login}</div>
                        <div className="text-[10px] text-slate-400">
                          Last synced: {status.last_synced_at ? new Date(status.last_synced_at).toLocaleString() : 'Never'}
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={handleDisconnect}
                      className="px-2.5 py-1 text-[10px] border border-danger/60 text-danger hover:bg-danger/15 flex items-center gap-1"
                    >
                      <Unlink className="w-3 h-3" /> DISCONNECT
                    </button>
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-[10px] uppercase text-slate-400 flex items-center gap-1">
                      <GitBranch className="w-3 h-3 text-cyanterm" /> Target Learning Repository
                    </label>
                    <select
                      value={status.repo_full_name || ''}
                      onChange={(e) => handleSelectRepo(e.target.value)}
                      className="w-full px-3 py-2 bg-void border border-borderline text-xs text-slate-100 focus:border-neon focus:outline-none"
                    >
                      <option value="">-- Select a repository --</option>
                      {repos.map((r) => (
                        <option key={r.full_name} value={r.full_name}>
                          {r.full_name} ({r.default_branch}){r.private ? ' [private]' : ''}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              )}
            </div>

            {/* Changed Files & Commit Builder */}
            <div className="brutal-card p-4 space-y-3">
              <div className="flex items-center justify-between">
                <h2 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                  <Upload className="w-4 h-4 text-amberterm" /> CHANGED FILES ({status.dirty_files.length})
                </h2>
                {selectedPaths.length > 0 && (
                  <button
                    type="button"
                    onClick={suggestCommitMessage}
                    className="text-[10px] text-cyanterm hover:underline"
                  >
                    AUTO-GENERATE MESSAGE
                  </button>
                )}
              </div>

              {status.dirty_files.length === 0 ? (
                <p className="text-xs text-slate-500 p-3 bg-void border border-borderline">
                  Working tree clean — edit files in the IDE to stage meaningful changes for commit.
                </p>
              ) : (
                <div className="max-h-40 overflow-y-auto space-y-1 bg-void border border-borderline p-2">
                  {status.dirty_files.map((p) => {
                    const checked = selectedPaths.includes(p);
                    return (
                      <label key={p} className="flex items-center gap-2 text-xs text-slate-300 cursor-pointer">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() =>
                            setSelectedPaths((prev) =>
                              checked ? prev.filter((x) => x !== p) : [...prev, p],
                            )
                          }
                        />
                        <span className="truncate">{p}</span>
                      </label>
                    );
                  })}
                </div>
              )}

              <input
                value={commitMsg}
                onChange={(e) => setCommitMsg(e.target.value)}
                placeholder="feat: implement expense tracker CLI (auto-generated if blank)"
                className="w-full px-3 py-2 bg-void border border-borderline text-xs focus:border-neon focus:outline-none"
              />

              <button
                type="button"
                disabled={busy || !status.connected || !status.repo_full_name || selectedPaths.length === 0}
                onClick={handleCommit}
                className="w-full py-2 bg-neon text-void text-xs font-bold brutal-btn hover:bg-phosphor disabled:opacity-50"
              >
                {busy ? 'COMMITTING...' : `COMMIT & PUSH ${selectedPaths.length} FILE(S)`}
              </button>
            </div>
          </div>

          <Heatmap days={status.heatmap} title="CONTRIBUTION & ACTIVITY HEATMAP" />

          {/* Commit History */}
          <div className="brutal-card p-4">
            <h2 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-3">
              <GitCommitHorizontal className="w-4 h-4 text-neon" /> COMMIT HISTORY
            </h2>
            {commits.length === 0 ? (
              <p className="text-xs text-slate-500">
                {status.connected && status.repo_full_name
                  ? 'No commits returned for this branch yet.'
                  : 'Connect GitHub and select a repository to browse commit history.'}
              </p>
            ) : (
              <div className="space-y-2">
                {commits.map((c) => (
                  <a
                    key={c.full_sha}
                    href={c.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="p-2.5 bg-void border border-borderline hover:border-neon flex items-center justify-between gap-3 transition-colors group"
                  >
                    <div className="min-w-0">
                      <div className="text-xs text-slate-100 group-hover:text-neon truncate">{c.message}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">
                        <code className="text-cyanterm">{c.sha}</code> · {c.author} ·{' '}
                        {new Date(c.date).toLocaleString()}
                      </div>
                    </div>
                    <ExternalLink className="w-3.5 h-3.5 text-slate-500 group-hover:text-neon shrink-0" />
                  </a>
                ))}
              </div>
            )}
          </div>
        </>
      )}
    </div>
  );
}
