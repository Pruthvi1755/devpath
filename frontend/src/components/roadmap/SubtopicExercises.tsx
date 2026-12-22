import { useEffect, useState } from 'react';
import {
  CheckCircle2,
  Code2,
  EyeOff,
  Lightbulb,
  Lock,
  Send,
  ShieldAlert,
  XCircle,
} from 'lucide-react';
import { api } from '../../api/client';
import type { SubtopicExercise } from '../../types';
import { MarkdownLite } from '../ui/MarkdownLite';

interface SubtopicExercisesProps {
  topicSlug: string;
  subtopicKey: string;
  exercises: SubtopicExercise[];
  onOpenInIde: (opts: { filename: string; language: string; content: string; topicSlug: string }) => void;
  onUpdated: () => void;
}

export function SubtopicExercises({
  topicSlug,
  subtopicKey,
  exercises: initialExercises,
  onOpenInIde,
  onUpdated,
}: SubtopicExercisesProps) {
  const [exercises, setExercises] = useState<SubtopicExercise[]>(initialExercises);
  const [draftCode, setDraftCode] = useState<Record<string, string>>({});
  const [busyId, setBusyId] = useState<string | null>(null);
  const [showSolution, setShowSolution] = useState<Record<string, boolean>>({});

  useEffect(() => {
    setExercises(initialExercises);
    const drafts: Record<string, string> = {};
    for (const ex of initialExercises) {
      drafts[ex.id] = ex.starter_code;
    }
    setDraftCode(drafts);
    setShowSolution({});
  }, [topicSlug, subtopicKey, initialExercises]);

  async function handleHint(ex: SubtopicExercise) {
    setBusyId(ex.id);
    try {
      const res = await api.unlockHint(topicSlug, subtopicKey, ex.id);
      setExercises((prev) =>
        prev.map((item) =>
          item.id === ex.id
            ? { ...item, hints_unlocked: res.hints_unlocked, unlocked_hints: res.unlocked_hints }
            : item,
        ),
      );
    } finally {
      setBusyId(null);
    }
  }

  async function handleSubmit(ex: SubtopicExercise) {
    const code = draftCode[ex.id] ?? ex.starter_code;
    setBusyId(ex.id);
    try {
      const res = await api.submitExercise(topicSlug, subtopicKey, ex.id, code);
      setExercises((prev) =>
        prev.map((item) =>
          item.id === ex.id
            ? {
                ...item,
                attempted: true,
                passed: res.status === 'passed',
                solution: res.solution,
                last_submission: {
                  status: res.status,
                  tests_passed: res.tests_passed,
                  tests_total: res.tests_total,
                  feedback: res.feedback,
                  test_results: res.test_results,
                  created_at: new Date().toISOString(),
                },
              }
            : item,
        ),
      );
      if (res.verified) onUpdated();
    } finally {
      setBusyId(null);
    }
  }

  return (
    <div className="space-y-4">
      {exercises.map((ex, idx) => (
        <div key={ex.id} className="brutal-card p-4 space-y-3">
          <div className="flex flex-wrap items-start justify-between gap-2 border-b border-borderline pb-2.5">
            <div>
              <div className="flex flex-wrap items-center gap-1.5 text-[10px] uppercase mb-1">
                <span className="px-1.5 py-0.5 bg-void border border-borderline text-cyanterm">{ex.kind}</span>
                <span className="px-1.5 py-0.5 bg-void border border-borderline text-amberterm">{ex.difficulty}</span>
                {ex.passed && (
                  <span className="px-1.5 py-0.5 bg-neon/15 border border-neon text-neon font-bold">
                    VERIFIED ✓
                  </span>
                )}
                {ex.hidden_test_count > 0 && (
                  <span className="px-1.5 py-0.5 bg-void border border-borderline text-slate-400 flex items-center gap-1">
                    <EyeOff className="w-2.5 h-2.5" /> {ex.hidden_test_count} hidden test(s)
                  </span>
                )}
              </div>
              <h4 className="font-mono font-bold text-sm text-slate-100">
                #{idx + 1} · {ex.title}
              </h4>
            </div>
            <button
              type="button"
              onClick={() =>
                onOpenInIde({
                  filename: `exercises/${topicSlug}/${subtopicKey}_${ex.id}.py`,
                  language: ex.language,
                  content: draftCode[ex.id] ?? ex.starter_code,
                  topicSlug,
                })
              }
              className="px-2.5 py-1 text-[10px] bg-elevated border border-cyanterm/60 text-cyanterm hover:bg-cyanterm hover:text-void flex items-center gap-1"
            >
              <Code2 className="w-3 h-3" /> OPEN IN IDE
            </button>
          </div>

          <MarkdownLite content={ex.problem} />

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
            <div className="p-2.5 bg-void border border-borderline">
              <div className="text-[10px] uppercase text-neon font-bold mb-1">Requirements</div>
              <ul className="list-disc pl-4 space-y-1 text-slate-300 marker:text-neon">
                {ex.requirements.map((r, i) => (
                  <li key={i}>{r}</li>
                ))}
              </ul>
            </div>
            <div className="p-2.5 bg-void border border-borderline space-y-1.5">
              <div>
                <div className="text-[10px] uppercase text-cyanterm font-bold mb-0.5">Expected Output</div>
                <code className="text-[11px] text-emerald-300">{ex.expected_output}</code>
              </div>
              <div>
                <div className="text-[10px] uppercase text-amberterm font-bold mb-0.5">Constraints</div>
                <ul className="list-disc pl-4 text-slate-400 space-y-0.5">
                  {ex.constraints.map((c, i) => (
                    <li key={i}>{c}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>

          {/* Code Editor Box */}
          <textarea
            value={draftCode[ex.id] ?? ex.starter_code}
            onChange={(e) => setDraftCode((p) => ({ ...p, [ex.id]: e.target.value }))}
            rows={6}
            spellCheck={false}
            className="w-full p-3 bg-void border border-borderline focus:border-neon focus:outline-none font-mono text-[12px] text-emerald-300"
          />

          {/* Action Row */}
          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              disabled={busyId === ex.id}
              onClick={() => handleSubmit(ex)}
              className="px-3 py-1.5 bg-neon text-void text-xs font-bold brutal-btn hover:bg-phosphor flex items-center gap-1.5 disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" /> {busyId === ex.id ? 'VERIFYING...' : 'SUBMIT & VERIFY'}
            </button>
            <button
              type="button"
              disabled={busyId === ex.id || ex.hints_unlocked >= ex.hints_total}
              onClick={() => handleHint(ex)}
              className="px-3 py-1.5 bg-void border border-amberterm/60 text-amberterm text-xs hover:bg-amberterm/15 flex items-center gap-1 disabled:opacity-40"
            >
              <Lightbulb className="w-3.5 h-3.5" /> HINT ({ex.hints_unlocked}/{ex.hints_total})
            </button>
            {ex.attempted && ex.solution ? (
              <button
                type="button"
                onClick={() => setShowSolution((p) => ({ ...p, [ex.id]: !p[ex.id] }))}
                className="px-3 py-1.5 bg-void border border-slate-500 text-slate-300 text-xs hover:border-neon hover:text-neon"
              >
                {showSolution[ex.id] ? 'HIDE SOLUTION' : 'VIEW REFERENCE SOLUTION'}
              </button>
            ) : (
              <span className="text-[10px] text-slate-500 flex items-center gap-1">
                <Lock className="w-3 h-3" /> Solution unlocks after your first submission attempt
              </span>
            )}
          </div>

          {/* Unlocked Hints */}
          {ex.unlocked_hints.length > 0 && (
            <div className="p-2.5 bg-amberterm/10 border border-amberterm/40 space-y-1 text-xs text-amber-200">
              {ex.unlocked_hints.map((h, i) => (
                <div key={i}>
                  <span className="font-bold">Hint {i + 1}:</span> {h}
                </div>
              ))}
            </div>
          )}

          {/* Submission Feedback */}
          {ex.last_submission && (
            <div
              className={`p-2.5 border text-xs space-y-1.5 ${
                ex.last_submission.status === 'passed'
                  ? 'border-neon bg-neon/10 text-neon'
                  : ex.last_submission.status === 'pending_verification'
                    ? 'border-amberterm bg-amberterm/10 text-amberterm'
                    : 'border-danger bg-danger/10 text-danger'
              }`}
            >
              <div className="font-bold flex items-center gap-1.5 uppercase">
                {ex.last_submission.status === 'passed' ? (
                  <CheckCircle2 className="w-3.5 h-3.5" />
                ) : ex.last_submission.status === 'pending_verification' ? (
                  <ShieldAlert className="w-3.5 h-3.5" />
                ) : (
                  <XCircle className="w-3.5 h-3.5" />
                )}
                {ex.last_submission.status} ({ex.last_submission.tests_passed}/{ex.last_submission.tests_total})
              </div>
              <p className="text-[11px] opacity-90">{ex.last_submission.feedback}</p>
            </div>
          )}

          {/* Reference Solution (only after attempt!) */}
          {showSolution[ex.id] && ex.solution && (
            <div className="border border-borderline bg-void">
              <div className="px-2.5 py-1 bg-elevated border-b border-borderline text-[10px] text-slate-400">
                REFERENCE SOLUTION (unlocked post-attempt)
              </div>
              <pre className="p-3 text-xs text-emerald-300 overflow-x-auto">
                <code>{ex.solution}</code>
              </pre>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
