import { useState } from 'react';
import { ShieldCheck, Terminal } from 'lucide-react';
import { api, setStoredTokens } from '../../api/client';
import type { User } from '../../types';

const ASCII_LOGO = `
 ██████╗ ███████╗██╗   ██╗██████╗  █████╗ ████████╗██╗  ██╗
 ██╔══██╗██╔════╝██║   ██║██╔══██╗██╔══██╗╚══██╔══╝██║  ██║
 ██║  ██║█████╗  ██║   ██║██████╔╝███████║   ██║   ███████║
 ██║  ██║██╔══╝  ╚██╗ ██╔╝██╔═══╝ ██╔══██║   ██║   ██╔══██║
 ██████╔╝███████╗ ╚████╔╝ ██║     ██║  ██║   ██║   ██║  ██║
 ╚═════╝ ╚══════╝  ╚═══╝  ╚═╝     ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝`.trim();

export function AuthScreen({ onAuthenticated }: { onAuthenticated: (user: User) => void }) {
  const [mode, setMode] = useState<'login' | 'register'>('register');
  const [identifier, setIdentifier] = useState('');
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [displayName, setDisplayName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError('');
    setLoading(true);
    try {
      const res =
        mode === 'login'
          ? await api.login({ identifier, password })
          : await api.register({ username, email, password, display_name: displayName });
      setStoredTokens(res.access_token, res.refresh_token);
      onAuthenticated(res.user);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Authentication failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-void flex flex-col items-center justify-center p-4 relative overflow-hidden">
      <div
        className="pointer-events-none absolute inset-0 opacity-20"
        style={{
          backgroundImage:
            'linear-gradient(to right, #1f2937 1px, transparent 1px), linear-gradient(to bottom, #1f2937 1px, transparent 1px)',
          backgroundSize: '36px 36px',
        }}
      />

      <div className="relative z-10 w-full max-w-xl">
        <pre className="text-neon text-[6.5px] sm:text-[9.5px] leading-[1.15] text-center mb-2 select-none overflow-hidden whitespace-pre">
          {ASCII_LOGO}
        </pre>
        <p className="text-center text-xs text-slate-400 mb-6 tracking-widest uppercase">
          Personal Software Engineering OS <span className="text-neon">v1.0</span>{' '}
          <span className="cursor-blink text-neon">█</span>
        </p>

        <div className="brutal-card p-6 border-neon/40">
          <div className="flex items-center justify-between border-b border-borderline pb-3 mb-5">
            <div className="flex items-center gap-2">
              <Terminal className="w-4 h-4 text-neon" />
              <span className="font-pixel text-lg text-slate-100">
                {mode === 'login' ? 'OPERATOR LOGIN' : 'INITIALIZE WORKSPACE'}
              </span>
            </div>
            <div className="flex text-[11px] border border-borderline">
              <button
                type="button"
                onClick={() => {
                  setMode('login');
                  setError('');
                }}
                className={`px-3 py-1 ${mode === 'login' ? 'bg-neon text-void font-bold' : 'text-slate-400 hover:text-slate-200'}`}
              >
                LOGIN
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode('register');
                  setError('');
                }}
                className={`px-3 py-1 ${mode === 'register' ? 'bg-neon text-void font-bold' : 'text-slate-400 hover:text-slate-200'}`}
              >
                SIGN UP
              </button>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            {mode === 'login' ? (
              <div>
                <label className="block text-[11px] text-slate-400 uppercase mb-1">Username or Email</label>
                <input
                  required
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="devlearner"
                  className="w-full px-3 py-2 bg-void border border-borderline focus:border-neon focus:outline-none text-sm text-slate-100"
                />
              </div>
            ) : (
              <>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-[11px] text-slate-400 uppercase mb-1">Username</label>
                    <input
                      required
                      minLength={3}
                      value={username}
                      onChange={(e) => setUsername(e.target.value)}
                      placeholder="pruthvi_dev"
                      className="w-full px-3 py-2 bg-void border border-borderline focus:border-neon focus:outline-none text-sm text-slate-100"
                    />
                  </div>
                  <div>
                    <label className="block text-[11px] text-slate-400 uppercase mb-1">Display Name</label>
                    <input
                      value={displayName}
                      onChange={(e) => setDisplayName(e.target.value)}
                      placeholder="Pruthvi"
                      className="w-full px-3 py-2 bg-void border border-borderline focus:border-neon focus:outline-none text-sm text-slate-100"
                    />
                  </div>
                </div>
                <div>
                  <label className="block text-[11px] text-slate-400 uppercase mb-1">Email</label>
                  <input
                    required
                    type="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    className="w-full px-3 py-2 bg-void border border-borderline focus:border-neon focus:outline-none text-sm text-slate-100"
                  />
                </div>
              </>
            )}

            <div>
              <label className="block text-[11px] text-slate-400 uppercase mb-1">Password</label>
              <input
                required
                minLength={mode === 'register' ? 8 : 1}
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                className="w-full px-3 py-2 bg-void border border-borderline focus:border-neon focus:outline-none text-sm text-slate-100"
              />
              {mode === 'register' && (
                <p className="text-[10px] text-slate-500 mt-1">Minimum 8 chars. Hashed with salted scrypt.</p>
              )}
            </div>

            {error && (
              <div className="p-2.5 border border-danger/60 bg-danger/10 text-danger text-xs">
                [ERR] {error}
              </div>
            )}

            <button
              type="submit"
              disabled={loading}
              className="w-full py-2.5 bg-neon text-void font-bold font-pixel text-base tracking-wider brutal-btn hover:bg-phosphor disabled:opacity-60"
            >
              {loading ? 'AUTHENTICATING...' : mode === 'login' ? '> BOOT SESSION' : '> CREATE ENGINEER ACCOUNT'}
            </button>
          </form>

          <div className="mt-5 pt-4 border-t border-borderline flex items-start gap-2 text-[11px] text-slate-400">
            <ShieldCheck className="w-4 h-4 text-neon shrink-0 mt-0.5" />
            <span>
              22-topic backend curriculum · 10 progressive projects · Isolated Docker sandbox · Socratic AI Mentor ·
              Encrypted GitHub OAuth sync.
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
