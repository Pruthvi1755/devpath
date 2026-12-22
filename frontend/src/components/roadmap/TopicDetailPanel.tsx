import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  CheckSquare,
  Code2,
  Download,
  ExternalLink,
  Eye,
  FileText,
  FlaskConical,
  Layers,
  MessageSquareCode,
  RefreshCw,
  Save,
  ShieldCheck,
  Target,
  Wrench,
  X,
  Youtube,
} from 'lucide-react';
import { api } from '../../api/client';
import type { SubtopicLessonDetail, SubtopicStatus, TopicDetail } from '../../types';
import { StickyNotesBoard } from '../notes/StickyNotesBoard';
import { MarkdownLite } from '../ui/MarkdownLite';
import { SubtopicExercises } from './SubtopicExercises';
import { SubtopicNotebook } from './SubtopicNotebook';
import { SubtopicRevision } from './SubtopicRevision';

interface TopicDetailPanelProps {
  slug: string;
  onClose: () => void;
  onSelectTopic: (slug: string) => void;
  onOpenInIde: (opts: {
    filename?: string;
    language?: string;
    content?: string;
    topicSlug?: string;
    assignmentSlug?: string;
  }) => void;
  onOpenAssignments: (slug?: string) => void;
  onAskMentor: (topicSlug: string) => void;
  onProgressChanged: () => void;
}

type SectionTab = 'overview' | 'notes' | 'practice' | 'resources' | 'revision' | 'personal';

const STATUS_OPTIONS: { value: SubtopicStatus; label: string; color: string }[] = [
  { value: 'not_started', label: 'Not started', color: 'text-slate-400 border-borderline' },
  { value: 'learning', label: 'Learning', color: 'text-cyanterm border-cyanterm/60' },
  { value: 'practicing', label: 'Practicing', color: 'text-amberterm border-amberterm/60' },
  { value: 'completed', label: 'Completed', color: 'text-emerald-300 border-emerald-500/60' },
  { value: 'mastered', label: 'Mastered', color: 'text-neon border-neon' },
];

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
  const [activeSubKey, setActiveSubKey] = useState<string>('');
  const [lesson, setLesson] = useState<SubtopicLessonDetail | null>(null);
  const [lessonLoading, setLessonLoading] = useState(false);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [reloadSeq, setReloadSeq] = useState(0);
  const [tab, setTab] = useState<SectionTab>('overview');
  const [noteText, setNoteText] = useState('');
  const [notePreview, setNotePreview] = useState(false);
  const [noteSavedMsg, setNoteSavedMsg] = useState('');
  const [busyKey, setBusyKey] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    setTab('overview');
    setNoteSavedMsg('');

    api
      .topic(slug)
      .then((data) => {
        if (!active) return;
        setTopic(data);
        setNoteText(data.personal_note || '');
        if (data.subtopics.length > 0) {
          setActiveSubKey(data.subtopics[0].key);
        } else {
          setActiveSubKey('');
        }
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

  // Fetch rich 11-step lesson whenever active subtopic changes
  useEffect(() => {
    if (!topic || !activeSubKey) return;
    let active = true;
    setLessonLoading(true);
    api
      .subtopicLesson(topic.slug, activeSubKey)
      .then((data) => {
        if (active) setLesson(data);
      })
      .catch(() => {
        if (active) setLesson(null);
      })
      .finally(() => {
        if (active) setLessonLoading(false);
      });
    return () => {
      active = false;
    };
  }, [topic?.slug, activeSubKey]);

  async function handleStatusChange(key: string, nextStatus: SubtopicStatus) {
    if (!topic) return;
    setBusyKey(key);
    try {
      const res = await api.setSubtopicStatus(topic.slug, key, nextStatus);
      setTopic({
        ...topic,
        mastery_pct: res.mastery_pct,
        status: res.topic_status,
        completed_subtopics: res.completed
          ? Array.from(new Set([...topic.completed_subtopics, key]))
          : topic.completed_subtopics.filter((k) => k !== key),
        subtopic_statuses: {
          ...topic.subtopic_statuses,
          [key]: { status: res.status, completed: res.completed, verified: res.verified },
        },
      });
      if (lesson && lesson.subtopic_key === key) {
        setLesson({ ...lesson, status: res.status, completed: res.completed, verified: res.verified });
      }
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
      setTimeout(() => setNoteSavedMsg(''), 2000);
    } catch (err) {
      setNoteSavedMsg(err instanceof Error ? `ERR: ${err.message}` : 'SAVE FAILED');
    }
  }

  async function handleExportMarkdown() {
    if (!topic) return;
    const md = await api.exportTopicMarkdown(topic.slug);
    const blob = new Blob([md], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${topic.slug}-notes.md`;
    a.click();
    URL.revokeObjectURL(url);
  }

  async function handleToggleResource(resourceId: string, current: boolean) {
    if (!topic || !lesson) return;
    await api.toggleResource(topic.slug, lesson.subtopic_key, resourceId, !current);
    setLesson({
      ...lesson,
      resources: lesson.resources.map((r) => (r.id === resourceId ? { ...r, completed: !current } : r)),
    });
  }

  function openSubtopicTab(subKey: string, target: SectionTab) {
    setActiveSubKey(subKey);
    setTab(target);
  }

  const tabs: { id: SectionTab; label: string; icon: React.ReactNode }[] = [
    { id: 'overview', label: 'SYLLABUS', icon: <CheckSquare className="w-3.5 h-3.5" /> },
    { id: 'notes', label: 'NOTES & CODE', icon: <Code2 className="w-3.5 h-3.5" /> },
    { id: 'practice', label: 'EXERCISES', icon: <FlaskConical className="w-3.5 h-3.5" /> },
    { id: 'resources', label: 'DOCS & VIDEO', icon: <BookOpen className="w-3.5 h-3.5" /> },
    { id: 'revision', label: 'REVISION', icon: <RefreshCw className="w-3.5 h-3.5" /> },
    { id: 'personal', label: 'MY NOTES', icon: <FileText className="w-3.5 h-3.5" /> },
  ];

  const subtopicSelector = topic && topic.subtopics.length > 0 && (
    <div className="p-2.5 bg-panel border border-borderline flex flex-wrap items-center justify-between gap-2">
      <div className="flex items-center gap-2 min-w-0 flex-1">
        <span className="text-[10px] uppercase text-slate-400 shrink-0 font-bold">SUBTOPIC:</span>
        <select
          value={activeSubKey}
          onChange={(e) => setActiveSubKey(e.target.value)}
          className="bg-void border border-borderline px-2.5 py-1 text-xs text-neon focus:border-neon focus:outline-none min-w-0 flex-1 max-w-md"
        >
          {topic.subtopics.map((s, i) => (
            <option key={s.key} value={s.key}>
              {i + 1}. {s.title} ({s.minutes}m)
            </option>
          ))}
        </select>
      </div>
      {lesson && (
        <div className="flex items-center gap-1.5 text-[10px]">
          {lesson.verified ? (
            <span className="px-1.5 py-0.5 bg-neon/15 border border-neon text-neon font-bold flex items-center gap-1">
              <ShieldCheck className="w-3 h-3" /> VERIFIED
            </span>
          ) : (
            <span className="px-1.5 py-0.5 bg-void border border-borderline text-slate-400 uppercase">
              {lesson.status.replace('_', ' ')} (self)
            </span>
          )}
        </div>
      )}
    </div>
  );

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/70 backdrop-blur-[1px]">
      <div className="absolute inset-0" onClick={onClose} />
      <aside className="relative z-10 w-full max-w-5xl bg-canvas border-l-2 border-neon/70 flex flex-col h-full shadow-[-8px_0_30px_rgba(0,0,0,0.65)]">
        {/* Header */}
        <div className="px-5 py-3.5 bg-panel border-b border-borderline flex items-start justify-between gap-4">
          <div className="min-w-0">
            {topic ? (
              <>
                <div className="flex flex-wrap items-center gap-1.5 text-[10px] uppercase tracking-wider mb-1">
                  <span className="px-1.5 py-0.5 bg-void border border-neon/50 text-neon">
                    PHASE {topic.phase_number} · {topic.phase_title}
                  </span>
                  <span className="px-1.5 py-0.5 bg-void border border-borderline text-amberterm">
                    {topic.difficulty}
                  </span>
                  {topic.is_parallel && (
                    <span className="px-1.5 py-0.5 bg-cyanterm/15 border border-cyanterm text-cyanterm font-bold">
                      PARALLEL TRACK
                    </span>
                  )}
                  {topic.is_optional && (
                    <span className="px-1.5 py-0.5 bg-amberterm/15 border border-amberterm text-amberterm font-bold">
                      OPTIONAL
                    </span>
                  )}
                  <span className="text-slate-400">~{topic.estimated_hours}h · +{topic.xp_reward} XP</span>
                </div>
                <h2 className="font-pixel text-xl sm:text-2xl text-slate-100 leading-tight">{topic.title}</h2>
                <p className="text-xs text-slate-400 mt-0.5">{topic.summary}</p>
                <div className="mt-2.5 flex flex-wrap items-center gap-3">
                  <div className="flex items-center gap-2 min-w-[200px] flex-1 max-w-xs">
                    <div className="flex-1 h-2 bg-void border border-borderline overflow-hidden">
                      <div
                        className={`h-full transition-all ${topic.status === 'completed' ? 'bg-neon' : 'bg-cyanterm'}`}
                        style={{ width: `${topic.mastery_pct}%` }}
                      />
                    </div>
                    <span className="text-[11px] font-bold text-neon tabular-nums">
                      {Math.round(topic.mastery_pct)}%
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => onAskMentor(topic.slug)}
                    className="px-2.5 py-1 text-[10px] bg-elevated border border-neon/60 text-neon hover:bg-neon hover:text-void transition-colors flex items-center gap-1.5 brutal-btn"
                  >
                    <MessageSquareCode className="w-3.5 h-3.5" /> ASK AI MENTOR
                  </button>
                  {topic.recommended_next_slug && (
                    <button
                      type="button"
                      onClick={() => onSelectTopic(topic.recommended_next_slug!)}
                      className="px-2.5 py-1 text-[10px] bg-void border border-cyanterm/60 text-cyanterm hover:bg-cyanterm hover:text-void flex items-center gap-1"
                    >
                      NEXT: {topic.recommended_next_title} <ArrowRight className="w-3 h-3" />
                    </button>
                  )}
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
        <div className="px-3 bg-void border-b border-borderline flex overflow-x-auto gap-1 shrink-0">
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
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {loading && <div className="text-xs text-neon animate-pulse">&gt; Fetching syllabus telemetry...</div>}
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
                <div className="space-y-4">
                  {/* Prerequisites */}
                  <div className="brutal-card p-4">
                    <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-2">
                      <Layers className="w-4 h-4 text-cyanterm" /> PREREQUISITES
                    </h3>
                    {topic.prerequisites.length === 0 ? (
                      <p className="text-xs text-slate-400">Entry chapter — start your engineering path here!</p>
                    ) : (
                      <div className="flex flex-wrap gap-2">
                        {topic.prerequisites.map((pr) => (
                          <button
                            key={pr}
                            type="button"
                            onClick={() => onSelectTopic(pr)}
                            className="px-2.5 py-1 text-xs bg-void border border-borderline hover:border-neon text-cyanterm hover:text-neon"
                          >
                            ← {pr}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Expandable 5-State Subtopic Checklist */}
                  <div className="brutal-card p-4">
                    <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
                      <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                        <CheckSquare className="w-4 h-4 text-neon" /> SUBTOPIC CHECKLIST (5-STATE MASTERY)
                      </h3>
                      <span className="text-[11px] text-slate-400">
                        {topic.completed_subtopics.length}/{topic.subtopics.length} completed · self-reported ≠ verified
                      </span>
                    </div>
                    <div className="space-y-2">
                      {topic.subtopics.map((sub, i) => {
                        const info = topic.subtopic_statuses[sub.key];
                        const curStatus: SubtopicStatus = info?.status || (topic.completed_subtopics.includes(sub.key) ? 'completed' : 'not_started');
                        const verified = !!info?.verified;
                        const styleMeta = STATUS_OPTIONS.find((o) => o.value === curStatus) || STATUS_OPTIONS[0];
                        return (
                          <div
                            key={sub.key}
                            className={`p-3 border bg-void flex flex-wrap items-center justify-between gap-2 ${
                              verified ? 'border-neon/70 bg-neon/5' : 'border-borderline'
                            }`}
                          >
                            <div className="min-w-0 flex-1">
                              <button
                                type="button"
                                onClick={() => openSubtopicTab(sub.key, 'notes')}
                                className="text-left text-xs font-semibold text-slate-100 hover:text-neon transition-colors"
                              >
                                {i + 1}. {sub.title}
                              </button>
                              <div className="flex flex-wrap items-center gap-2 mt-1 text-[10px]">
                                <span className="text-slate-500">{sub.minutes}m</span>
                                {verified ? (
                                  <span className="text-neon font-bold flex items-center gap-0.5">
                                    <ShieldCheck className="w-3 h-3" /> Verified mastery
                                  </span>
                                ) : curStatus !== 'not_started' ? (
                                  <span className="text-slate-500">Self-reported</span>
                                ) : null}
                                <button
                                  type="button"
                                  onClick={() => openSubtopicTab(sub.key, 'notes')}
                                  className="text-cyanterm hover:underline"
                                >
                                  Notebook
                                </button>
                                <button
                                  type="button"
                                  onClick={() => openSubtopicTab(sub.key, 'practice')}
                                  className="text-amberterm hover:underline"
                                >
                                  Exercises
                                </button>
                                <button
                                  type="button"
                                  onClick={() => openSubtopicTab(sub.key, 'revision')}
                                  className="text-emerald-400 hover:underline"
                                >
                                  Quiz
                                </button>
                              </div>
                            </div>

                            <select
                              disabled={busyKey === sub.key}
                              value={curStatus}
                              onChange={(e) => handleStatusChange(sub.key, e.target.value as SubtopicStatus)}
                              className={`px-2 py-1 text-[10px] font-bold bg-panel border focus:outline-none ${styleMeta.color}`}
                            >
                              {STATUS_OPTIONS.map((opt) => (
                                <option key={opt.value} value={opt.value}>
                                  {opt.label}
                                </option>
                              ))}
                            </select>
                          </div>
                        );
                      })}
                    </div>
                  </div>

                  {/* Completion Criteria / Mistakes / Real-world */}
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                    <div className="brutal-card p-3.5">
                      <h4 className="font-pixel text-xs text-phosphor flex items-center gap-1.5 mb-2">
                        <Target className="w-3.5 h-3.5" /> COMPLETION
                      </h4>
                      <ul className="space-y-1 text-[11px] text-slate-300">
                        {topic.completion_criteria.map((c, idx) => (
                          <li key={idx} className="flex items-start gap-1.5">
                            <CheckCircle2 className="w-3 h-3 text-phosphor shrink-0 mt-0.5" />
                            <span>{c}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div className="brutal-card p-3.5">
                      <h4 className="font-pixel text-xs text-amberterm flex items-center gap-1.5 mb-2">
                        <AlertTriangle className="w-3.5 h-3.5" /> MISTAKES
                      </h4>
                      <ul className="space-y-1 text-[11px] text-slate-300 list-disc pl-4 marker:text-amberterm">
                        {topic.common_mistakes.map((m, idx) => (
                          <li key={idx}>{m}</li>
                        ))}
                      </ul>
                    </div>
                    <div className="brutal-card p-3.5">
                      <h4 className="font-pixel text-xs text-cyanterm flex items-center gap-1.5 mb-2">
                        <Wrench className="w-3.5 h-3.5" /> REAL WORLD
                      </h4>
                      <ul className="space-y-1 text-[11px] text-slate-300 list-disc pl-4 marker:text-cyanterm">
                        {topic.real_world_applications.map((a, idx) => (
                          <li key={idx}>{a}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              )}

              {tab === 'notes' && (
                <div className="space-y-3">
                  {subtopicSelector}
                  {lessonLoading && <div className="text-xs text-neon animate-pulse">&gt; Loading 11-step notebook...</div>}
                  {lesson && !lessonLoading && (
                    <SubtopicNotebook
                      topicSlug={topic.slug}
                      subtopicKey={lesson.subtopic_key}
                      cells={lesson.lesson_cells}
                      initialAnnotation={lesson.annotation}
                    />
                  )}
                </div>
              )}

              {tab === 'practice' && (
                <div className="space-y-4">
                  {subtopicSelector}
                  {lessonLoading && <div className="text-xs text-neon animate-pulse">&gt; Loading exercises...</div>}
                  {lesson && !lessonLoading && (
                    <SubtopicExercises
                      topicSlug={topic.slug}
                      subtopicKey={lesson.subtopic_key}
                      exercises={lesson.exercises}
                      onOpenInIde={onOpenInIde}
                      onUpdated={onProgressChanged}
                    />
                  )}

                  {topic.assignments.length > 0 && (
                    <div className="brutal-card p-4 space-y-2">
                      <h3 className="font-pixel text-sm text-neon">CHAPTER PROJECTS ({topic.assignments.length})</h3>
                      {topic.assignments.map((a) => (
                        <div
                          key={a.slug}
                          className="p-3 bg-void border border-borderline flex flex-wrap items-center justify-between gap-2"
                        >
                          <div>
                            <div className="text-xs font-bold text-slate-100">{a.title}</div>
                            <div className="text-[10px] text-slate-400">
                              {a.difficulty} · +{a.xp_reward} XP {a.passed ? '· PASSED ✓' : ''}
                            </div>
                          </div>
                          <button
                            type="button"
                            onClick={() => onOpenAssignments(a.slug)}
                            className="px-3 py-1 bg-neon text-void text-[10px] font-bold brutal-btn"
                          >
                            OPEN PROJECT →
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {tab === 'resources' && (
                <div className="space-y-3">
                  {subtopicSelector}
                  {lesson && !lessonLoading && (
                    <div className="brutal-card p-4 space-y-2.5">
                      <h3 className="font-pixel text-sm text-slate-100">
                        CURATED RESOURCES — {lesson.title}
                      </h3>
                      <div className="space-y-2">
                        {lesson.resources.map((res) => (
                          <div
                            key={res.id}
                            className={`p-3 border flex items-center justify-between gap-3 ${
                              res.completed ? 'border-neon/60 bg-neon/5' : 'border-borderline bg-void'
                            }`}
                          >
                            <div className="flex items-start gap-2.5 min-w-0">
                              <input
                                type="checkbox"
                                checked={res.completed}
                                onChange={() => handleToggleResource(res.id, res.completed)}
                                className="mt-1 cursor-pointer accent-[#39ff14]"
                                title={res.kind === 'video' ? 'Mark watched' : 'Mark read'}
                              />
                              <div className="min-w-0">
                                <a
                                  href={res.url}
                                  target="_blank"
                                  rel="noopener noreferrer"
                                  className="text-xs text-slate-100 hover:text-neon font-medium flex items-center gap-1.5"
                                >
                                  {res.kind === 'video' ? (
                                    <Youtube className="w-3.5 h-3.5 text-danger shrink-0" />
                                  ) : (
                                    <BookOpen className="w-3.5 h-3.5 text-cyanterm shrink-0" />
                                  )}
                                  <span className="truncate">{res.title}</span>
                                  <ExternalLink className="w-3 h-3 shrink-0 opacity-70" />
                                </a>
                                <div className="text-[10px] text-slate-500 mt-0.5">
                                  {res.source} {res.duration ? `· ${res.duration}` : ''} {res.difficulty ? `· ${res.difficulty}` : ''}
                                </div>
                              </div>
                            </div>
                            <span className="text-[9px] uppercase text-slate-400 shrink-0">
                              {res.completed ? (res.kind === 'video' ? 'WATCHED' : 'READ') : res.kind}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {tab === 'revision' && (
                <div className="space-y-3">
                  {subtopicSelector}
                  {lesson && !lessonLoading && (
                    <SubtopicRevision
                      topicSlug={topic.slug}
                      subtopicKey={lesson.subtopic_key}
                      data={lesson.revision_data}
                      onReviewed={onProgressChanged}
                    />
                  )}
                </div>
              )}

              {tab === 'personal' && (
                <div className="space-y-4">
                  <div className="brutal-card p-4 space-y-2.5">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="font-pixel text-sm text-slate-100">CHAPTER MARKDOWN NOTES</h3>
                      <div className="flex flex-wrap items-center gap-1.5">
                        {noteSavedMsg && <span className="text-[10px] text-neon">{noteSavedMsg}</span>}
                        <button
                          type="button"
                          onClick={() => setNotePreview((v) => !v)}
                          className="px-2 py-1 text-[10px] bg-void border border-borderline hover:border-cyanterm text-cyanterm flex items-center gap-1"
                        >
                          <Eye className="w-3 h-3" /> {notePreview ? 'EDIT' : 'PREVIEW'}
                        </button>
                        <button
                          type="button"
                          onClick={handleExportMarkdown}
                          className="px-2 py-1 text-[10px] bg-void border border-borderline hover:border-amberterm text-amberterm flex items-center gap-1"
                        >
                          <Download className="w-3 h-3" /> EXPORT .MD
                        </button>
                        <button
                          type="button"
                          onClick={handleSaveNote}
                          className="px-3 py-1 bg-neon text-void text-[10px] font-bold brutal-btn flex items-center gap-1"
                        >
                          <Save className="w-3 h-3" /> SAVE
                        </button>
                      </div>
                    </div>

                    {/* Formatting quick-insert toolbar */}
                    {!notePreview && (
                      <div className="flex flex-wrap gap-1 text-[10px]">
                        {[
                          ['H2', '\n## Heading\n'],
                          ['BOLD', '**bold**'],
                          ['CODE', '`code`'],
                          ['BLOCK', '\n```python\n# example\n```\n'],
                          ['LIST', '\n- item\n'],
                        ].map(([lbl, snippet]) => (
                          <button
                            key={lbl}
                            type="button"
                            onClick={() => setNoteText((p) => p + snippet)}
                            className="px-2 py-0.5 bg-void border border-borderline text-slate-300 hover:border-neon hover:text-neon"
                          >
                            +{lbl}
                          </button>
                        ))}
                      </div>
                    )}

                    {notePreview ? (
                      <div className="p-3 bg-void border border-borderline min-h-[160px]">
                        <MarkdownLite content={noteText || '_No notes yet._'} />
                      </div>
                    ) : (
                      <textarea
                        value={noteText}
                        onChange={(e) => setNoteText(e.target.value)}
                        rows={8}
                        placeholder="# Key takeaways&#10;- Write Markdown, code blocks, and reminders..."
                        className="w-full p-3 bg-void border border-borderline focus:border-neon focus:outline-none text-xs text-slate-100 leading-relaxed resize-y"
                      />
                    )}
                  </div>

                  {/* Sticky Notes Board */}
                  <div className="brutal-card p-4 space-y-2">
                    <h3 className="font-pixel text-sm text-amberterm">STICKY NOTES BOARD (DRAG, COLOR & PIN)</h3>
                    <StickyNotesBoard topicSlug={topic.slug} />
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </aside>
    </div>
  );
}
