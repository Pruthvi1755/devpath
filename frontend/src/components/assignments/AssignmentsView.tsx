import { useEffect, useState } from 'react';
import {
  CheckCircle2,
  Clock,
  Code2,
  FlaskConical,
  ListChecks,
  ShieldAlert,
  ShieldCheck,
  XCircle,
} from 'lucide-react';
import { api } from '../../api/client';
import type { Assignment, AssignmentSubmission } from '../../types';

interface AssignmentsViewProps {
  initialSlug?: string | null;
  onOpenInIde: (a: Assignment) => void;
  onOpenTopic: (slug: string) => void;
  onProgressChanged: () => void;
}

export function AssignmentsView({
  initialSlug,
  onOpenInIde,
  onOpenTopic,
  onProgressChanged,
}: AssignmentsViewProps) {
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>(initialSlug || '');
  const [submissions, setSubmissions] = useState<AssignmentSubmission[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    api
      .assignments()
      .then((list) => {
        setAssignments(list);
        if (initialSlug && list.some((a) => a.slug === initialSlug)) {
          setSelectedSlug(initialSlug);
        } else if (list.length > 0) {
          setSelectedSlug(list[0].slug);
        }
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Failed to load assignments'))
      .finally(() => setLoading(false));
  }, [initialSlug]);

  useEffect(() => {
    if (!selectedSlug) return;
    api
      .submissions(selectedSlug)
      .then(setSubmissions)
      .catch(() => setSubmissions([]));
  }, [selectedSlug]);

  const active = assignments.find((a) => a.slug === selectedSlug) || null;

  async function handleQuickVerifyStarter() {
    if (!active || submitting) return;
    setSubmitting(true);
    setError('');
    try {
      const sub = await api.submitAssignment(active.slug, active.starter_files);
      setSubmissions((prev) => [sub, ...prev]);
      const updated = await api.assignments();
      setAssignments(updated);
      if (sub.status === 'passed') onProgressChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Submission failed');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="p-4 lg:p-6 max-w-[1440px] mx-auto space-y-4">
      <div className="brutal-card p-4 border-l-4 border-l-cyanterm flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-[10px] uppercase tracking-widest text-cyanterm">// HANDS-ON ENGINEERING TRACK</div>
          <h1 className="font-pixel text-2xl text-slate-100">ASSIGNMENTS & PROGRESSIVE PROJECTS</h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Projects are never marked complete just for submitting code — every test must pass inside the isolated Docker sandbox.
          </p>
        </div>
        <div className="text-right">
          <div className="font-pixel text-2xl text-neon">
            {assignments.filter((a) => a.status === 'passed').length} / {assignments.length}
          </div>
          <div className="text-[10px] text-slate-400">VERIFIED PASSING</div>
        </div>
      </div>

      {error && (
        <div className="p-3 border border-danger/60 bg-danger/10 text-danger text-xs">[ERR] {error}</div>
      )}

      {loading ? (
        <div className="text-xs text-neon animate-pulse">&gt; Loading project specs...</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
          {/* Assignment List */}
          <div className="lg:col-span-4 space-y-2">
            {assignments.map((a) => {
              const selected = a.slug === selectedSlug;
              return (
                <button
                  key={a.slug}
                  type="button"
                  onClick={() => setSelectedSlug(a.slug)}
                  className={`w-full text-left p-3 border transition-colors ${
                    selected
                      ? 'border-neon bg-neon/10 shadow-brutal'
                      : 'border-borderline bg-panel hover:border-slate-500'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <span className="text-[10px] text-slate-400">
                      #{String(a.order_index).padStart(2, '0')} · {a.difficulty}
                    </span>
                    <StatusBadge status={a.status} />
                  </div>
                  <div className="font-pixel text-sm text-slate-100 flex items-center gap-1.5">
                    {a.title}
                    {a.is_capstone && (
                      <span className="text-[9px] px-1 py-0.5 border border-amberterm text-amberterm">
                        CAPSTONE
                      </span>
                    )}
                  </div>
                  <div className="text-[10px] text-slate-400 mt-1 flex items-center justify-between">
                    <span>{a.topic_title}</span>
                    <span className="text-amberterm">+{a.xp_reward} XP</span>
                  </div>
                </button>
              );
            })}
          </div>

          {/* Detail Spec */}
          <div className="lg:col-span-8">
            {active ? (
              <div className="brutal-card p-5 space-y-5">
                <div className="flex flex-wrap items-start justify-between gap-3 border-b border-borderline pb-4">
                  <div>
                    <div className="flex flex-wrap items-center gap-2 text-[10px] uppercase mb-1">
                      <span className="px-1.5 py-0.5 bg-void border border-borderline text-cyanterm">
                        {active.language}
                      </span>
                      <button
                        type="button"
                        onClick={() => onOpenTopic(active.topic_slug)}
                        className="px-1.5 py-0.5 bg-void border border-borderline text-slate-300 hover:border-neon hover:text-neon"
                      >
                        TOPIC: {active.topic_title} →
                      </button>
                      <span className="text-slate-400">
                        GitHub dir:{' '}
                        <code className="px-1 py-0.5 bg-void border border-borderline text-neon text-[10px]">
                          {active.github_dir}/
                        </code>
                      </span>
                    </div>
                    <h2 className="font-pixel text-2xl text-slate-100">{active.title}</h2>
                    <p className="text-xs text-slate-300 mt-1.5 leading-relaxed">
                      <InlineCode text={active.description} />
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2 shrink-0">
                    <button
                      type="button"
                      onClick={() => onOpenInIde(active)}
                      className="px-4 py-2 bg-neon text-void text-xs font-bold brutal-btn hover:bg-phosphor flex items-center gap-1.5"
                    >
                      <Code2 className="w-4 h-4" /> BUILD IN IDE
                    </button>
                    <button
                      type="button"
                      disabled={submitting}
                      onClick={handleQuickVerifyStarter}
                      className="px-4 py-1.5 bg-elevated border border-borderline hover:border-cyanterm text-slate-200 text-[10px] flex items-center justify-center gap-1.5"
                    >
                      <FlaskConical className="w-3.5 h-3.5" /> {submitting ? 'VERIFYING...' : 'TEST STARTER'}
                    </button>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="p-3 bg-void border border-borderline">
                    <h3 className="font-pixel text-xs text-neon mb-2 flex items-center gap-1.5">
                      <ListChecks className="w-3.5 h-3.5" /> REQUIREMENTS
                    </h3>
                    <ul className="space-y-1.5 text-xs text-slate-300 list-disc pl-4 marker:text-neon">
                      {active.requirements.map((r, i) => (
                        <li key={i}>
                          <InlineCode text={r} />
                        </li>
                      ))}
                    </ul>
                  </div>

                  <div className="p-3 bg-void border border-borderline">
                    <h3 className="font-pixel text-xs text-amberterm mb-2 flex items-center gap-1.5">
                      <ShieldAlert className="w-3.5 h-3.5" /> CONSTRAINTS
                    </h3>
                    <ul className="space-y-1.5 text-xs text-slate-300 list-disc pl-4 marker:text-amberterm">
                      {active.constraints.map((c, i) => (
                        <li key={i}>
                          <InlineCode text={c} />
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>

                <div className="p-3 bg-void border border-borderline">
                  <h3 className="font-pixel text-xs text-cyanterm mb-2 flex items-center gap-1.5">
                    <ShieldCheck className="w-3.5 h-3.5" /> ACCEPTANCE CRITERIA & CODE REVIEW RUBRIC
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs text-slate-300">
                    <ul className="space-y-1">
                      {active.acceptance_criteria.map((ac, i) => (
                        <li key={i} className="flex items-start gap-1.5">
                          <CheckCircle2 className="w-3.5 h-3.5 text-cyanterm shrink-0 mt-0.5" />
                          <span>{ac}</span>
                        </li>
                      ))}
                    </ul>
                    <ul className="space-y-1 text-slate-400">
                      {active.code_review_rubric.map((rub, i) => (
                        <li key={i}>• {rub}</li>
                      ))}
                    </ul>
                  </div>
                </div>

                {/* Submission History */}
                <div className="border-t border-borderline pt-4">
                  <h3 className="font-pixel text-sm text-slate-100 mb-2.5 flex items-center gap-2">
                    <Clock className="w-4 h-4 text-slate-400" /> SUBMISSION HISTORY ({submissions.length})
                  </h3>
                  {submissions.length === 0 ? (
                    <p className="text-xs text-slate-500">
                      No submissions yet. Click <span className="text-neon">BUILD IN IDE</span> to implement and run automated tests.
                    </p>
                  ) : (
                    <div className="space-y-2">
                      {submissions.slice(0, 6).map((s) => (
                        <div key={s.id} className="p-3 bg-void border border-borderline text-xs space-y-1.5">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div className="flex items-center gap-2">
                              {s.status === 'passed' ? (
                                <CheckCircle2 className="w-4 h-4 text-neon" />
                              ) : s.status === 'pending_verification' ? (
                                <ShieldAlert className="w-4 h-4 text-amberterm" />
                              ) : (
                                <XCircle className="w-4 h-4 text-danger" />
                              )}
                              <span className="font-bold uppercase text-slate-100">{s.status}</span>
                              <span className="text-slate-400">
                                ({s.tests_passed}/{s.tests_total} tests passed)
                              </span>
                            </div>
                            <span className="text-[10px] text-slate-500">
                              {new Date(s.created_at).toLocaleString()}
                            </span>
                          </div>
                          {s.review_feedback && (
                            <pre className="text-[11px] text-slate-300 whitespace-pre-wrap bg-panel p-2 border border-borderline/60">
                              {s.review_feedback}
                            </pre>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            ) : (
              <div className="brutal-card p-6 text-xs text-slate-500">Select an assignment to inspect specs.</div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function InlineCode({ text }: { text: string }) {
  const parts = text.split(/(`[^`]+`)/g);
  return (
    <>
      {parts.map((part, idx) =>
        part.startsWith('`') && part.endsWith('`') && part.length > 2 ? (
          <code
            key={idx}
            className="px-1 py-0.5 bg-panel border border-borderline text-neon text-[11px] rounded-[2px]"
          >
            {part.slice(1, -1)}
          </code>
        ) : (
          <span key={idx}>{part}</span>
        ),
      )}
    </>
  );
}

function StatusBadge({ status }: { status: Assignment['status'] }) {
  if (status === 'passed') {
    return (
      <span className="px-1.5 py-0.5 text-[9px] bg-neon/15 border border-neon text-neon font-bold">
        PASSED
      </span>
    );
  }
  if (status === 'pending_verification') {
    return (
      <span className="px-1.5 py-0.5 text-[9px] bg-amberterm/15 border border-amberterm text-amberterm font-bold">
        UNVERIFIED
      </span>
    );
  }
  if (status === 'attempted') {
    return (
      <span className="px-1.5 py-0.5 text-[9px] bg-danger/15 border border-danger text-danger font-bold">
        FAILED
      </span>
    );
  }
  return (
    <span className="px-1.5 py-0.5 text-[9px] bg-void border border-borderline text-slate-500">
      TODO
    </span>
  );
}
