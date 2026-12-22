import { useEffect, useState } from 'react';
import { Brain, CheckCircle2, HelpCircle, RotateCcw, Send, XCircle } from 'lucide-react';
import { api } from '../../api/client';
import type { SubtopicRevisionData } from '../../types';

interface SubtopicRevisionProps {
  topicSlug: string;
  subtopicKey: string;
  data: SubtopicRevisionData;
  onReviewed: () => void;
}

export function SubtopicRevision({ topicSlug, subtopicKey, data, onReviewed }: SubtopicRevisionProps) {
  const [flipped, setFlipped] = useState<Record<number, boolean>>({});
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [quizResult, setQuizResult] = useState<{
    score_pct: number;
    correct: number;
    total: number;
    next_review_date: string;
    interval_days: number;
    results: { id: string; correct: boolean; correct_index: number; explanation: string }[];
  } | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    setFlipped({});
    setAnswers({});
    setQuizResult(null);
  }, [topicSlug, subtopicKey]);

  const flashcards = data.flashcards || [];
  const mcqs = data.mcqs || [];
  const predictions = data.code_predictions || [];
  const interviews = data.interview_questions || [];
  const challenges = data.explanation_challenges || [];
  const totalQ = mcqs.length + predictions.length;

  async function handleGradeQuiz() {
    if (totalQ === 0 || submitting) return;
    setSubmitting(true);
    try {
      const res = await api.submitQuiz(topicSlug, subtopicKey, answers);
      setQuizResult(res);
      onReviewed();
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="space-y-4">
      {/* Flashcards */}
      {flashcards.length > 0 && (
        <div className="brutal-card p-4 space-y-2.5">
          <h4 className="font-pixel text-sm text-neon flex items-center gap-2">
            <RotateCcw className="w-4 h-4" /> FLASHCARDS (CLICK TO FLIP)
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {flashcards.map((fc, idx) => {
              const isBack = !!flipped[idx];
              return (
                <button
                  key={idx}
                  type="button"
                  onClick={() => setFlipped((p) => ({ ...p, [idx]: !p[idx] }))}
                  className={`text-left p-3.5 min-h-[100px] border transition-colors ${
                    isBack
                      ? 'border-neon bg-neon/10 text-emerald-200'
                      : 'border-borderline bg-void text-slate-200 hover:border-cyanterm'
                  }`}
                >
                  <div className="text-[9px] uppercase tracking-wider mb-1 text-slate-400">
                    {isBack ? 'ANSWER' : `CARD #${idx + 1} · QUESTION`}
                  </div>
                  <div className="text-xs leading-relaxed">{isBack ? fc.back : fc.front}</div>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* MCQs + Code Output Predictions */}
      {totalQ > 0 && (
        <div className="brutal-card p-4 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h4 className="font-pixel text-sm text-cyanterm flex items-center gap-2">
              <Brain className="w-4 h-4" /> QUIZ & CODE OUTPUT PREDICTION
            </h4>
            <span className="text-[10px] text-slate-400">
              SM-2 intervals: 1 → 3 → 7 → 14 → 30 days
            </span>
          </div>

          {mcqs.map((q, idx) => {
            const graded = quizResult?.results.find((r) => r.id === q.id);
            return (
              <div key={q.id} className="p-3 bg-void border border-borderline space-y-2">
                <div className="text-xs font-semibold text-slate-100">
                  MCQ {idx + 1}. {q.question}
                </div>
                <div className="space-y-1">
                  {q.options.map((opt, oi) => {
                    const selected = answers[q.id] === oi;
                    return (
                      <button
                        key={oi}
                        type="button"
                        onClick={() => setAnswers((p) => ({ ...p, [q.id]: oi }))}
                        className={`w-full text-left px-2.5 py-1.5 text-xs border transition-colors ${
                          graded && oi === q.correct_index
                            ? 'border-neon bg-neon/15 text-neon'
                            : selected
                              ? 'border-cyanterm bg-cyanterm/15 text-cyanterm'
                              : 'border-borderline bg-panel text-slate-300 hover:border-slate-500'
                        }`}
                      >
                        {opt}
                      </button>
                    );
                  })}
                </div>
                {graded && (
                  <div className={`text-[11px] flex items-start gap-1.5 ${graded.correct ? 'text-neon' : 'text-danger'}`}>
                    {graded.correct ? <CheckCircle2 className="w-3.5 h-3.5 shrink-0 mt-0.5" /> : <XCircle className="w-3.5 h-3.5 shrink-0 mt-0.5" />}
                    <span>{graded.explanation}</span>
                  </div>
                )}
              </div>
            );
          })}

          {predictions.map((p, idx) => {
            const graded = quizResult?.results.find((r) => r.id === p.id);
            return (
              <div key={p.id} className="p-3 bg-void border border-borderline space-y-2">
                <div className="text-xs font-semibold text-amberterm">
                  Code Output Prediction {idx + 1}: What does this print?
                </div>
                <pre className="p-2.5 bg-panel border border-borderline text-xs text-emerald-300 overflow-x-auto">
                  <code>{p.code}</code>
                </pre>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-1.5">
                  {p.options.map((opt, oi) => {
                    const selected = answers[p.id] === oi;
                    return (
                      <button
                        key={oi}
                        type="button"
                        onClick={() => setAnswers((prev) => ({ ...prev, [p.id]: oi }))}
                        className={`px-2 py-1.5 text-xs border font-mono ${
                          graded && oi === p.correct_index
                            ? 'border-neon bg-neon/15 text-neon'
                            : selected
                              ? 'border-cyanterm bg-cyanterm/15 text-cyanterm'
                              : 'border-borderline bg-panel text-slate-300'
                        }`}
                      >
                        {opt}
                      </button>
                    );
                  })}
                </div>
                {graded && (
                  <div className={`text-[11px] ${graded.correct ? 'text-neon' : 'text-danger'}`}>
                    {graded.explanation}
                  </div>
                )}
              </div>
            );
          })}

          <div className="flex flex-wrap items-center justify-between gap-2">
            <button
              type="button"
              disabled={submitting || Object.keys(answers).length === 0}
              onClick={handleGradeQuiz}
              className="px-4 py-1.5 bg-neon text-void text-xs font-bold brutal-btn flex items-center gap-1.5 disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" /> {submitting ? 'GRADING...' : 'GRADE QUIZ & SCHEDULE REVIEW'}
            </button>
            {quizResult && (
              <div className="text-xs text-neon font-bold">
                Score: {quizResult.correct}/{quizResult.total} ({quizResult.score_pct}%) · Next review:{' '}
                {quizResult.next_review_date} (+{quizResult.interval_days}d)
              </div>
            )}
          </div>
        </div>
      )}

      {/* Interview Questions & Explanation Challenges */}
      {(interviews.length > 0 || challenges.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
          {interviews.length > 0 && (
            <div className="brutal-card p-3.5 space-y-2">
              <h4 className="font-pixel text-xs text-amberterm flex items-center gap-1.5">
                <HelpCircle className="w-3.5 h-3.5" /> INTERVIEW QUESTIONS
              </h4>
              <ul className="space-y-1.5 text-xs text-slate-300 list-disc pl-4 marker:text-amberterm">
                {interviews.map((q, i) => (
                  <li key={i}>{q}</li>
                ))}
              </ul>
            </div>
          )}
          {challenges.length > 0 && (
            <div className="brutal-card p-3.5 space-y-2">
              <h4 className="font-pixel text-xs text-phosphor">CONCEPT EXPLANATION CHALLENGE</h4>
              <ul className="space-y-1.5 text-xs text-slate-300 list-disc pl-4 marker:text-phosphor">
                {challenges.map((c, i) => (
                  <li key={i}>{c}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
