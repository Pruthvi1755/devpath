import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  CheckSquare,
  ChevronDown,
  ChevronRight,
  Code2,
  Copy,
  ExternalLink,
  FileText,
  FlaskConical,
  Layers,
  MessageSquareCode,
  Play,
  RefreshCw,
  Save,
  Square,
  Target,
  Wrench,
  X,
  Youtube,
} from 'lucide-react';
import { api } from '../../api/client';
import type { TopicDetail } from '../../types';
import { MarkdownLite } from '../ui/MarkdownLite';

interface TopicDetailPanelProps {
  slug: string;
  onClose: () => void;
  onSelectTopic: (slug: string) => void;
  onOpenInIde: (opts: { filename?: string; language?: string; content?: string; topicSlug?: string; assignmentSlug?: string }) => void;
  onOpenAssignments: (slug?: string) => void;
  onAskMentor: (topicSlug: string) => void;
  onProgressChanged: () => void;
}

type SectionTab = 'overview' | 'notes' | 'practice' | 'resources' | 'revision' | 'personal';

export function TopicDetailPanel({
  slug,
  onClose,
  onSelectTopic,
  onOpenInIde,
  onOpenAssignments,
  onAskMentor,
  onProgressChanged,
}: TopicDetailPanelProps) {
  const [topic, setTopic] = useState<TopicDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [tab, setTab] = useState<SectionTab>('overview');
  const [noteText, setNoteText] = useState('');
  const [noteSavedMsg, setNoteSavedMsg] = useState('');
  const [busyKey, setBusyKey] = useState<string | null>(null);
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);
  const [openAnswers, setOpenAnswers] = useState<Record<number, boolean>>({});
  const [reviewMsg, setReviewMsg] = useState('');
  const [reloadSeq, setReloadSeq] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    setTab('overview');
    setOpenAnswers({});
    setReviewMsg('');
    setNoteSavedMsg('');

    api
      .topic(slug)
      .then((data) => {
        if (!active) return;
        setTopic(data);
        setNoteText(data.personal_note || '');
      })
      .catch((err) => {
        if (!active) return;
        setError(err instanceof Error ? err.message : 'Failed to load topic');
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [slug, reloadSeq]);

  async function handleToggleSubtopic(key: string) {
    if (!topic) return;
    const isDone = topic.completed_subtopics.includes(key);
    setBusyKey(key);
    try {
      const res = await api.toggleSubtopic(topic.slug, key, !isDone);
      const nextDone = !isDone
        ? [...topic.completed_subtopics, key]
        : topic.completed_subtopics.filter((k) => k !== key);
      setTopic({
        ...topic,
        completed_subtopics: nextDone,
        mastery_pct: res.mastery_pct,
        status: res.status,
      });
      onProgressChanged();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not update subtopic');
    } finally {
      setBusyKey(null);
    }
  }

  async function handleSaveNote() {
    if (!topic) return;
    setNoteSavedMsg('SAVING...');
    try {
      await api.saveNote(topic.slug, noteText);
      setTopic({ ...topic, personal_note: noteText });
      setNoteSavedMsg('SAVED ✓');
      setTimeout(() => setNoteSavedMsg(''), 2500);
    } catch (err) {
      setNoteSavedMsg(err instanceof Error ? `ERR: ${err.message}` : 'SAVE FAILED');
    }
  }

  async function handleReview(confidence: number) {
    if (!topic) return;
    const quizScore = confidence * 20;
    try {
      const res = await api.reviewTopic(topic.slug, confidence, quizScore);
      setTopic({ ...topic, next_review_date: res.next_review_date, quiz_score_pct: quizScore });
      setReviewMsg(`Logged recall (${confidence}/5). Next review: ${res.next_review_date} (+${res.interval_days}d interval)`);
      onProgressChanged();
    } catch (err) {
      setReviewMsg(err instanceof Error ? `ERR: ${err.message}` : 'Review failed');
    }
  }

  function handleCopy(code: string, idx: number) {
    navigator.clipboard.writeText(code).catch(() => {});
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  }

  function languageToExt(lang: string): string {
    const map: Record<string, string> = {
      python: 'py',
      sql: 'sql',
      javascript: 'js',
      bash: 'sh',
      shell: 'sh',
      html: 'html',
      css: 'css',
      json: 'json',
      yaml: 'yaml',
    };
    return map[lang.toLowerCase()] || 'txt';
  }

  const tabs: { id: SectionTab; label: string; icon: React.ReactNode }[] = [
    { id: 'overview', label: 'SYLLABUS', icon: <CheckSquare className="w-3.5 h-3.5" /> },
    { id: 'notes', label: 'NOTES & CODE', icon: <Code2 className="w-3.5 h-3.5" /> },
    { id: 'practice', label: 'EXERCISES', icon: <FlaskConical className="w-3.5 h-3.5" /> },
    { id: 'resources', label: 'DOCS & VIDEO', icon: <BookOpen className="w-3.5 h-3.5" /> },
    { id: 'revision', label: 'REVISION', icon: <RefreshCw className="w-3.5 h-3.5" /> },
    { id: 'personal', label: 'MY NOTES', icon: <FileText className="w-3.5 h-3.5" /> },
  ];

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/70 backdrop-blur-[1px]">
      <div className="absolute inset-0" onClick={onClose} />
      <aside className="relative z-10 w-full max-w-4xl bg-canvas border-l-2 border-neon/70 flex flex-col h-full shadow-[-8px_0_30px_rgba(0,0,0,0.65)]">
        {/* Header */}
        <div className="px-5 py-4 bg-panel border-b border-borderline flex items-start justify-between gap-4">
          <div className="min-w-0">
            {topic ? (
              <>
                <div className="flex flex-wrap items-center gap-2 text-[10px] uppercase tracking-wider mb-1">
                  <span className="px-1.5 py-0.5 bg-void border border-borderline text-neon">
                    NODE #{String(topic.order_index).padStart(2, '0')}
                  </span>
                  <span className="px-1.5 py-0.5 bg-void border border-borderline text-slate-300">
                    {topic.category}
                  </span>
                  <span className="px-1.5 py-0.5 bg-void border border-borderline text-amberterm">
                    {topic.difficulty}
                  </span>
                  <span className="text-slate-400">~{topic.estimated_hours}h · +{topic.xp_reward} XP</span>
                </div>
                <h2 className="font-pixel text-xl sm:text-2xl text-slate-100 leading-tight">{topic.title}</h2>
                <p className="text-xs text-slate-400 mt-1">{topic.summary}</p>
                <div className="mt-3 flex flex-wrap items-center gap-3">
                  <div className="flex items-center gap-2 min-w-[200px] flex-1 max-w-xs">
                    <div className="flex-1 h-2 bg-void border border-borderline overflow-hidden">
                      <div
                        className={`h-full transition-all ${
                          topic.status === 'completed' ? 'bg-neon' : 'bg-cyanterm'
                        }`}
                        style={{ width: `${topic.mastery_pct}%` }}
                      />
                    </div>
                    <span className="text-[11px] font-bold text-neon">{Math.round(topic.mastery_pct)}%</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => onAskMentor(topic.slug)}
                    className="px-2.5 py-1 text-[10px] bg-elevated border border-neon/60 text-neon hover:bg-neon hover:text-void transition-colors flex items-center gap-1.5 brutal-btn"
                  >
                    <MessageSquareCode className="w-3.5 h-3.5" /> ASK AI MENTOR
                  </button>
                </div>
              </>
            ) : (
              <div className="font-pixel text-lg text-slate-300">
                {loading ? 'LOADING MODULE...' : 'MODULE ERROR'}
              </div>
            )}
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close topic panel"
            className="p-1.5 border border-borderline bg-void text-slate-400 hover:text-neon hover:border-neon"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Sub-navigation Tabs */}
        <div className="px-3 bg-void border-b border-borderline flex overflow-x-auto gap-1">
          {tabs.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setTab(t.id)}
              className={`px-3 py-2.5 text-[10px] uppercase tracking-wider flex items-center gap-1.5 border-b-2 whitespace-nowrap transition-colors ${
                tab === t.id
                  ? 'border-neon text-neon bg-panel/60 font-bold'
                  : 'border-transparent text-slate-400 hover:text-slate-200'
              }`}
            >
              {t.icon}
              {t.label}
            </button>
          ))}
        </div>

        {/* Scrollable Content */}
        <div className="flex-1 overflow-y-auto p-5 space-y-5">
          {loading && (
            <div className="text-xs text-neon animate-pulse">&gt; Fetching syllabus telemetry...</div>
          )}
          {error && (
            <div className="p-3 border border-danger/60 bg-danger/10 text-danger text-xs flex flex-wrap items-center justify-between gap-2">
              <span>[ERR] {error}</span>
              <button
                type="button"
                onClick={() => setReloadSeq((n) => n + 1)}
                className="px-2.5 py-1 bg-void border border-danger text-danger hover:bg-danger hover:text-void text-[10px] font-bold"
              >
                RETRY
              </button>
            </div>
          )}

          {topic && !loading && (
            <>
              {tab === 'overview' && (
                <div className="space-y-5">
                  {/* Prerequisites */}
                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-2.5">
                      <Layers className="w-4 h-4 text-cyanterm" /> PREREQUISITES
                    </h3>
                    {topic.prerequisites.length === 0 ? (
                      <p className="text-xs text-slate-400">
                        Entry node — no prior modules required. Start your engineering path here!
                      </p>
                    ) : (
                      <div className="flex flex-wrap gap-2">
                        {topic.prerequisites.map((pr) => (
                          <button
                            key={pr}
                            type="button"
                            onClick={() => onSelectTopic(pr)}
                            className="px-2.5 py-1 text-xs bg-void border border-borderline hover:border-neon text-cyanterm hover:text-neon transition-colors"
                          >
                            ← {pr}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Interactive Subtopic Checklist */}
                  <div className="brutal-card p-4">
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                        <CheckSquare className="w-4 h-4 text-neon" /> WHAT TO LEARN (INTERACTIVE CHECKLIST)
                      </h3>
                      <span className="text-[11px] text-slate-400">
                        {topic.completed_subtopics.length} / {topic.subtopics.length} done
                      </span>
                    </div>
                    <div className="space-y-2">
                      {topic.subtopics.map((sub) => {
                        const checked = topic.completed_subtopics.includes(sub.key);
                        return (
                          <button
                            key={sub.key}
                            type="button"
                            disabled={busyKey === sub.key}
                            onClick={() => handleToggleSubtopic(sub.key)}
                            className={`w-full text-left px-3 py-2.5 border flex items-center justify-between gap-3 transition-colors ${
                              checked
                                ? 'border-neon/60 bg-neon/10 text-slate-100'
                                : 'border-borderline bg-void text-slate-300 hover:border-slate-500'
                            }`}
                          >
                            <div className="flex items-center gap-2.5 min-w-0">
                              {checked ? (
                                <CheckSquare className="w-4 h-4 text-neon shrink-0" />
                              ) : (
                                <Square className="w-4 h-4 text-slate-500 shrink-0" />
                              )}
                              <span className={`text-xs ${checked ? 'line-through text-slate-300' : ''}`}>
                                {sub.title}
                              </span>
                            </div>
                            <span className="text-[10px] text-slate-500 shrink-0">{sub.minutes}m</span>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Completion Criteria */}
                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-2.5">
                      <Target className="w-4 h-4 text-phosphor" /> COMPLETION CRITERIA
                    </h3>
                    <ul className="space-y-1.5 text-xs text-slate-300">
                      {topic.completion_criteria.map((c, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <CheckCircle2 className="w-3.5 h-3.5 text-phosphor shrink-0 mt-0.5" />
                          <span>{c}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* Common Mistakes & Real-World Applications */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="brutal-card p-4">
                      <h3 className="font-pixel text-sm text-amberterm flex items-center gap-2 mb-2.5">
                        <AlertTriangle className="w-4 h-4" /> COMMON MISTAKES
                      </h3>
                      <ul className="space-y-2 text-xs text-slate-300">
                        {topic.common_mistakes.map((m, idx) => (
                          <li key={idx} className="p-2 bg-void border-l-2 border-amberterm">
                            {m}
                          </li>
                        ))}
                      </ul>
                    </div>

                    <div className="brutal-card p-4">
                      <h3 className="font-pixel text-sm text-cyanterm flex items-center gap-2 mb-2.5">
                        <Wrench className="w-4 h-4" /> REAL-WORLD APPLICATIONS
                      </h3>
                      <ul className="space-y-2 text-xs text-slate-300">
                        {topic.real_world_applications.map((app, idx) => (
                          <li key={idx} className="p-2 bg-void border-l-2 border-cyanterm">
                            {app}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              )}

              {tab === 'notes' && (
                <div className="space-y-5">
                  <div className="brutal-card p-5">
                    <h3 className="font-pixel text-sm text-slate-100 mb-2 border-b border-borderline pb-2">
                      DETAILED ENGINEERING NOTES
                    </h3>
                    <MarkdownLite content={topic.detailed_notes} />
                  </div>

                  {topic.code_snippets.length > 0 && (
                    <div className="space-y-3">
                      <h3 className="font-pixel text-sm text-neon flex items-center gap-2">
                        <Code2 className="w-4 h-4" /> SYNTAX & PRACTICAL SNIPPETS
                      </h3>
                      {topic.code_snippets.map((snip, idx) => (
                        <div key={idx} className="brutal-card overflow-hidden">
                          <div className="px-3 py-2 bg-elevated border-b border-borderline flex flex-wrap items-center justify-between gap-2">
                            <div className="text-xs text-slate-100 font-semibold">
                              {snip.title}{' '}
                              <span className="ml-1.5 text-[10px] uppercase text-neon">[{snip.language}]</span>
                            </div>
                            <div className="flex items-center gap-2">
                              <button
                                type="button"
                                onClick={() => handleCopy(snip.code, idx)}
                                className="px-2 py-1 text-[10px] bg-void border border-borderline hover:border-neon text-slate-300 flex items-center gap-1"
                              >
                                <Copy className="w-3 h-3" />
                                {copiedIdx === idx ? 'COPIED' : 'COPY'}
                              </button>
                              <button
                                type="button"
                                onClick={() =>
                                  onOpenInIde({
                                    filename: `snippets/${topic.slug}_${idx + 1}.${languageToExt(snip.language)}`,
                                    language: snip.language === 'shell' ? 'bash' : snip.language,
                                    content: snip.code,
                                    topicSlug: topic.slug,
                                  })
                                }
                                className="px-2 py-1 text-[10px] bg-neon/15 border border-neon text-neon hover:bg-neon hover:text-void flex items-center gap-1 font-bold"
                              >
                                <Play className="w-3 h-3" /> RUN IN IDE
                              </button>
                            </div>
                          </div>
                          <pre className="p-3 bg-void text-[12px] leading-relaxed text-emerald-300 overflow-x-auto">
                            <code>{snip.code}</code>
                          </pre>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {tab === 'practice' && (
                <div className="space-y-5">
                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-neon mb-3 flex items-center gap-2">
                      <FlaskConical className="w-4 h-4" /> HANDS-ON PRACTICE EXERCISES
                    </h3>
                    <div className="space-y-2.5">
                      {topic.practice_exercises.map((ex, idx) => (
                        <div key={idx} className="p-3 bg-void border border-borderline">
                          <div className="text-xs font-bold text-slate-100 mb-1">
                            #{idx + 1} · {ex.title}
                          </div>
                          <p className="text-xs text-slate-300 leading-relaxed">{ex.prompt}</p>
                          <button
                            type="button"
                            onClick={() =>
                              onOpenInIde({
                                filename: `exercises/${topic.slug}_ex${idx + 1}.py`,
                                language: 'python',
                                content: `# Exercise: ${ex.title}\n# ${ex.prompt}\n\n`,
                                topicSlug: topic.slug,
                              })
                            }
                            className="mt-2 px-2.5 py-1 text-[10px] border border-cyanterm/60 text-cyanterm hover:bg-cyanterm hover:text-void transition-colors"
                          >
                            OPEN SCRATCHPAD →
                          </button>
                        </div>
                      ))}
                    </div>
                  </div>

                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-slate-100 mb-3">
                      ASSIGNMENTS & MINI-PROJECTS ({topic.assignments.length})
                    </h3>
                    {topic.assignments.length === 0 ? (
                      <p className="text-xs text-slate-400">
                        No standalone graded project attached to this node. Complete the exercises above and verify mastery in the IDE!
                      </p>
                    ) : (
                      <div className="space-y-2.5">
                        {topic.assignments.map((a) => (
                          <div
                            key={a.slug}
                            className={`p-3 border flex flex-wrap items-center justify-between gap-3 ${
                              a.passed ? 'border-neon/60 bg-neon/5' : 'border-borderline bg-void'
                            }`}
                          >
                            <div>
                              <div className="flex items-center gap-2">
                                <span className="font-pixel text-sm text-slate-100">{a.title}</span>
                                {a.is_capstone && (
                                  <span className="text-[9px] px-1.5 py-0.5 bg-amberterm/20 border border-amberterm text-amberterm">
                                    CAPSTONE
                                  </span>
                                )}
                                {a.passed && (
                                  <span className="text-[9px] px-1.5 py-0.5 bg-neon/20 border border-neon text-neon">
                                    PASSED ✓
                                  </span>
                                )}
                              </div>
                              <div className="text-[11px] text-slate-400 mt-0.5">
                                {a.difficulty} · +{a.xp_reward} XP
                              </div>
                            </div>
                            <button
                              type="button"
                              onClick={() => onOpenAssignments(a.slug)}
                              className="px-3 py-1.5 text-[11px] bg-neon text-void font-bold brutal-btn hover:bg-phosphor"
                            >
                              OPEN PROJECT →
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              {tab === 'resources' && (
                <div className="space-y-5">
                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-danger mb-3 flex items-center gap-2">
                      <Youtube className="w-4 h-4" /> CURATED YOUTUBE TUTORIALS
                    </h3>
                    <div className="space-y-2">
                      {topic.youtube_tutorials.map((vid, idx) => (
                        <a
                          key={idx}
                          href={vid.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="p-3 bg-void border border-borderline hover:border-neon flex items-center justify-between gap-3 transition-colors group"
                        >
                          <div>
                            <div className="text-xs text-slate-100 group-hover:text-neon font-medium">
                              {vid.title}
                            </div>
                            <div className="text-[10px] text-slate-500 mt-0.5">{vid.channel}</div>
                          </div>
                          <ExternalLink className="w-3.5 h-3.5 text-slate-500 group-hover:text-neon shrink-0" />
                        </a>
                      ))}
                    </div>
                  </div>

                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-cyanterm mb-3 flex items-center gap-2">
                      <BookOpen className="w-4 h-4" /> OFFICIAL DOCUMENTATION
                    </h3>
                    <div className="space-y-2">
                      {topic.official_docs.map((doc, idx) => (
                        <a
                          key={idx}
                          href={doc.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="p-3 bg-void border border-borderline hover:border-cyanterm flex items-center justify-between gap-3 transition-colors group"
                        >
                          <div>
                            <div className="text-xs text-slate-100 group-hover:text-cyanterm font-medium">
                              {doc.title}
                            </div>
                            <div className="text-[10px] text-slate-500 truncate max-w-md mt-0.5">{doc.url}</div>
                          </div>
                          <ExternalLink className="w-3.5 h-3.5 text-slate-500 group-hover:text-cyanterm shrink-0" />
                        </a>
                      ))}
                    </div>
                  </div>
                </div>
              )}

              {tab === 'revision' && (
                <div className="space-y-5">
                  <div className="brutal-card p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                      <h3 className="font-pixel text-sm text-neon flex items-center gap-2">
                        <RefreshCw className="w-4 h-4" /> ACTIVE RECALL & REVISION QUESTIONS
                      </h3>
                      {topic.next_review_date && (
                        <span className="text-[10px] px-2 py-0.5 bg-void border border-cyanterm/50 text-cyanterm">
                          NEXT REVIEW: {topic.next_review_date}
                        </span>
                      )}
                    </div>
                    <div className="space-y-2.5">
                      {topic.revision_questions.map((rq, idx) => {
                        const isOpen = !!openAnswers[idx];
                        return (
                          <div key={idx} className="border border-borderline bg-void">
                            <button
                              type="button"
                              onClick={() => setOpenAnswers((prev) => ({ ...prev, [idx]: !prev[idx] }))}
                              className="w-full text-left px-3 py-2.5 flex items-start justify-between gap-2 hover:bg-panel/60"
                            >
                              <span className="text-xs text-slate-100 font-medium">
                                Q{idx + 1}. {rq.q}
                              </span>
                              {isOpen ? (
                                <ChevronDown className="w-4 h-4 text-neon shrink-0" />
                              ) : (
                                <ChevronRight className="w-4 h-4 text-slate-500 shrink-0" />
                              )}
                            </button>
                            {isOpen && (
                              <div className="px-3 py-2.5 border-t border-borderline bg-panel/40 text-xs text-emerald-300 leading-relaxed">
                                {rq.a}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Spaced Repetition Confidence */}
                  <div className="brutal-card p-4">
                    <h4 className="font-pixel text-xs text-slate-100 mb-1">
                      LOG RECALL CONFIDENCE (SPACED REPETITION)
                    </h4>
                    <p className="text-[11px] text-slate-400 mb-3">
                      Be honest — low scores keep this topic in your Weak-Topic Radar and schedule earlier reviews.
                    </p>
                    <div className="grid grid-cols-5 gap-2">
                      {[
                        { val: 1, label: '1 · BLANK', cls: 'border-danger/60 text-danger hover:bg-danger/20' },
                        { val: 2, label: '2 · SHAKY', cls: 'border-amberterm/60 text-amberterm hover:bg-amberterm/20' },
                        { val: 3, label: '3 · OKAY', cls: 'border-slate-500 text-slate-200 hover:bg-slate-700/40' },
                        { val: 4, label: '4 · SOLID', cls: 'border-cyanterm/60 text-cyanterm hover:bg-cyanterm/20' },
                        { val: 5, label: '5 · SHARP', cls: 'border-neon/70 text-neon hover:bg-neon/20' },
                      ].map((btn) => (
                        <button
                          key={btn.val}
                          type="button"
                          onClick={() => handleReview(btn.val)}
                          className={`py-2 px-1 text-[10px] border bg-void font-bold transition-colors ${btn.cls}`}
                        >
                          {btn.label}
                        </button>
                      ))}
                    </div>
                    {reviewMsg && (
                      <div className="mt-3 p-2 bg-void border border-neon/40 text-[11px] text-neon">
                        {reviewMsg}
                      </div>
                    )}
                  </div>
                </div>
              )}

              {tab === 'personal' && (
                <div className="brutal-card p-4 space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                      <FileText className="w-4 h-4 text-neon" /> PERSONAL ENGINEERING NOTES
                    </h3>
                    <div className="flex items-center gap-2">
                      {noteSavedMsg && <span className="text-[10px] text-neon">{noteSavedMsg}</span>}
                      <button
                        type="button"
                        onClick={handleSaveNote}
                        className="px-3 py-1.5 bg-neon text-void text-xs font-bold brutal-btn flex items-center gap-1.5 hover:bg-phosphor"
                      >
                        <Save className="w-3.5 h-3.5" /> SAVE NOTE
                      </button>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-400">
                    Record mental models, debugging gotchas, and command cheat sheets for <span className="text-slate-200">{topic.title}</span>. Stored persistently in your backend DB.
                  </p>
                  <textarea
                    value={noteText}
                    onChange={(e) => setNoteText(e.target.value)}
                    placeholder="# Key takeaways&#10;- ...&#10;&#10;# Commands I always forget&#10;- ..."
                    rows={14}
                    className="w-full p-3 bg-void border border-borderline focus:border-neon focus:outline-none text-xs text-slate-100 leading-relaxed resize-y"
                  />
                </div>
              )}
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
