import { useEffect, useRef, useState } from 'react';
import {
  Bot,
  Bug,
  HelpCircle,
  Lightbulb,
  MessageSquarePlus,
  Send,
  ShieldAlert,
  Sparkles,
  UserCheck,
  X,
} from 'lucide-react';
import { api } from '../../api/client';
import type { MentorConversation, MentorMode } from '../../types';
import { MarkdownLite } from '../ui/MarkdownLite';

interface MentorPanelProps {
  topicSlug?: string | null;
  assignmentSlug?: string | null;
  selectedCode?: string;
  errorContext?: string;
  compact?: boolean;
  onClose?: () => void;
}

const MODES: { id: MentorMode; label: string; desc: string; icon: React.ReactNode }[] = [
  { id: 'explain', label: 'EXPLAIN', desc: 'Break down a concept deeply', icon: <Sparkles className="w-3 h-3" /> },
  { id: 'clarify', label: 'CLARIFY', desc: 'Clear up a specific doubt', icon: <HelpCircle className="w-3 h-3" /> },
  { id: 'hint', label: 'HINT', desc: 'Socratic nudge, no full answer', icon: <Lightbulb className="w-3 h-3" /> },
  { id: 'review', label: 'REVIEW', desc: 'Critique design & edge cases', icon: <ShieldAlert className="w-3 h-3" /> },
  { id: 'debug', label: 'DEBUG', desc: 'Trace runtime/test errors', icon: <Bug className="w-3 h-3" /> },
  { id: 'interview', label: 'INTERVIEW', desc: 'Mock backend interview', icon: <UserCheck className="w-3 h-3" /> },
  { id: 'quiz', label: 'QUIZ ME', desc: 'Test your recall live', icon: <Bot className="w-3 h-3" /> },
];

export function MentorPanel({
  topicSlug,
  assignmentSlug,
  selectedCode = '',
  errorContext = '',
  compact = false,
  onClose,
}: MentorPanelProps) {
  const [mode, setMode] = useState<MentorMode>('explain');
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [statusInfo, setStatusInfo] = useState<{ openai_configured: boolean; model: string } | null>(null);
  const [conversations, setConversations] = useState<MentorConversation[]>([]);
  const [activeId, setActiveId] = useState<number | null>(null);
  const [error, setError] = useState('');
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api.mentorStatus().then(setStatusInfo).catch(() => {});
    api
      .conversations()
      .then((list) => {
        setConversations(list);
        if (list.length > 0 && !activeId) {
          setActiveId(list[0].id);
        }
      })
      .catch(() => {});
  }, []);

  const activeConvo = conversations.find((c) => c.id === activeId) || null;

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [activeConvo?.messages.length, sending]);

  async function handleSend() {
    const trimmed = input.trim();
    if (!trimmed || sending) return;
    setSending(true);
    setError('');
    try {
      const res = await api.mentorChat({
        conversation_id: activeId,
        mode,
        message: trimmed,
        topic_slug: topicSlug || null,
        assignment_slug: assignmentSlug || null,
        selected_code: selectedCode.trim() ? selectedCode.slice(0, 4000) : null,
        error_context: errorContext.trim() ? errorContext.slice(0, 2000) : null,
      });

      setConversations((prev) => {
        const exists = prev.find((c) => c.id === res.conversation_id);
        if (exists) {
          return prev.map((c) =>
            c.id === res.conversation_id
              ? { ...c, mode, messages: [...c.messages, res.user_message, res.assistant_message] }
              : c,
          );
        }
        const created: MentorConversation = {
          id: res.conversation_id,
          topic_slug: topicSlug || null,
          assignment_slug: assignmentSlug || null,
          mode,
          title: trimmed.slice(0, 64),
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString(),
          messages: [res.user_message, res.assistant_message],
        };
        return [created, ...prev];
      });
      setActiveId(res.conversation_id);
      setInput('');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Mentor request failed');
    } finally {
      setSending(false);
    }
  }

  return (
    <div className={`flex flex-col h-full bg-panel border-borderline ${compact ? '' : 'border'}`}>
      {/* Header */}
      <div className="px-3 py-2 bg-elevated border-b border-borderline flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <Bot className="w-4 h-4 text-neon shrink-0" />
          <div className="min-w-0">
            <div className="font-pixel text-xs text-slate-100 truncate">AI SOCRATIC MENTOR</div>
            <div
              className="text-[9px] text-slate-400 truncate"
              title={
                statusInfo?.openai_configured
                  ? `Connected to OpenAI (${statusInfo.model})`
                  : 'Using built-in Socratic fallback. Set OPENAI_API_KEY in backend .env for live GPT responses.'
              }
            >
              {statusInfo?.openai_configured ? `LIVE · ${statusInfo.model}` : 'LOCAL FALLBACK · Socratic Mode'}
            </div>
          </div>
        </div>
        <div className="flex items-center gap-1.5 shrink-0">
          <button
            type="button"
            onClick={() => setActiveId(null)}
            title="New conversation"
            className="px-2 py-1 text-[10px] bg-void border border-borderline hover:border-neon text-slate-300 flex items-center gap-1"
          >
            <MessageSquarePlus className="w-3 h-3" /> NEW
          </button>
          {onClose && (
            <button
              type="button"
              onClick={onClose}
              aria-label="Close Mentor Drawer"
              className="p-1 bg-void border border-borderline hover:border-danger text-slate-400 hover:text-danger"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Mode Selector */}
      <div className="px-2 py-1.5 bg-void border-b border-borderline flex flex-wrap gap-1">
        {MODES.map((m) => (
          <button
            key={m.id}
            type="button"
            title={m.desc}
            onClick={() => setMode(m.id)}
            className={`px-2 py-1 text-[9px] border flex items-center gap-1 transition-colors ${
              mode === m.id
                ? 'border-neon bg-neon/15 text-neon font-bold'
                : 'border-borderline text-slate-400 hover:text-slate-200'
            }`}
          >
            {m.icon}
            {m.label}
          </button>
        ))}
      </div>

      {/* Context Pills & Conversation Selector */}
      <div className="px-2.5 py-1.5 bg-canvas border-b border-borderline flex flex-wrap items-center justify-between gap-2 text-[9px]">
        <div className="flex flex-wrap gap-1">
          {topicSlug && (
            <span className="px-1.5 py-0.5 bg-void border border-cyanterm/50 text-cyanterm">
              TOPIC: {topicSlug}
            </span>
          )}
          {assignmentSlug && (
            <span className="px-1.5 py-0.5 bg-void border border-amberterm/50 text-amberterm">
              PROJ: {assignmentSlug}
            </span>
          )}
          {selectedCode.trim() && (
            <span className="px-1.5 py-0.5 bg-void border border-neon/50 text-neon">
              CODE ATTACHED ({selectedCode.split('\n').length}L)
            </span>
          )}
          {errorContext.trim() && (
            <span className="px-1.5 py-0.5 bg-void border border-danger/60 text-danger">
              ERR ATTACHED
            </span>
          )}
        </div>

        {conversations.length > 0 && (
          <select
            value={activeId ?? ''}
            onChange={(e) => setActiveId(e.target.value ? Number(e.target.value) : null)}
            className="bg-void border border-borderline text-slate-300 text-[9px] px-1.5 py-0.5 max-w-[160px] focus:border-neon focus:outline-none"
          >
            <option value="">+ New Thread</option>
            {conversations.map((c) => (
              <option key={c.id} value={c.id}>
                [{c.mode}] {c.title.slice(0, 28)}
              </option>
            ))}
          </select>
        )}
      </div>

      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto p-3 space-y-3 bg-void/60 min-h-[180px]">
        {!activeConvo || activeConvo.messages.length === 0 ? (
          <div className="p-3 border border-borderline bg-panel/60 text-xs text-slate-400 space-y-2">
            <div className="text-neon font-pixel text-xs">&gt; SOCRATIC MODE ACTIVE</div>
            <p className="text-[11px] leading-relaxed">
              Ask a question, paste a bug, or select code in the editor. I will guide your reasoning with targeted questions and hints — never spoiling full assignment solutions.
            </p>
            <div className="flex flex-wrap gap-1.5 pt-1">
              {[
                'Explain ACID vs BASE simply',
                'Give me a hint for my current code',
                'Quiz me on HTTP status codes',
                'Interview me on indexing',
              ].map((prompt) => (
                <button
                  key={prompt}
                  type="button"
                  onClick={() => setInput(prompt)}
                  className="text-[10px] px-2 py-1 bg-void border border-borderline hover:border-neon text-slate-300"
                >
                  {prompt}
                </button>
              ))}
            </div>
          </div>
        ) : (
          activeConvo.messages.map((msg) => (
            <div
              key={msg.id}
              className={`p-2.5 border text-xs ${
                msg.role === 'user'
                  ? 'ml-5 border-cyanterm/40 bg-cyanterm/5 text-slate-100'
                  : 'mr-2 border-neon/40 bg-panel text-slate-200'
              }`}
            >
              <div className="flex items-center justify-between text-[9px] uppercase mb-1 text-slate-400">
                <span className={msg.role === 'user' ? 'text-cyanterm font-bold' : 'text-neon font-bold'}>
                  {msg.role === 'user' ? 'YOU' : `MENTOR · ${msg.mode}`}
                </span>
                {msg.role === 'assistant' && <span>{msg.provider}</span>}
              </div>
              {msg.role === 'assistant' ? (
                <MarkdownLite content={msg.content} />
              ) : (
                <p className="whitespace-pre-wrap text-[12px] leading-relaxed">{msg.content}</p>
              )}
            </div>
          ))
        )}
        {sending && (
          <div className="p-2.5 border border-neon/40 bg-panel text-[11px] text-neon animate-pulse">
            &gt; Thinking through your problem (Socratic mode)...
          </div>
        )}
        {error && (
          <div className="p-2 border border-danger/60 bg-danger/10 text-danger text-[11px]">
            [ERR] {error}
          </div>
        )}
      </div>

      {/* Composer */}
      <div className="p-2.5 bg-elevated border-t border-borderline flex gap-2">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              handleSend();
            }
          }}
          rows={2}
          placeholder={`Ask mentor [${mode.toUpperCase()}]... (Enter to send)`}
          className="flex-1 bg-void border border-borderline px-2.5 py-1.5 text-xs text-slate-100 focus:border-neon focus:outline-none resize-none"
        />
        <button
          type="button"
          disabled={sending || !input.trim()}
          onClick={handleSend}
          className="px-3 bg-neon text-void font-bold brutal-btn hover:bg-phosphor disabled:opacity-50 flex items-center justify-center"
        >
          <Send className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
}
