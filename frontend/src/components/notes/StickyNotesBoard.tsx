import { useCallback, useEffect, useRef, useState } from 'react';
import { GripVertical, Pin, Plus, Search, Trash2 } from 'lucide-react';
import { api, getStoredToken } from '../../api/client';
import type { StickyNote } from '../../types';

const COLOR_STYLES: Record<StickyNote['color'], { card: string; swatch: string }> = {
  neon: { card: 'border-neon/70 bg-[#0d1f14]', swatch: 'bg-neon' },
  amber: { card: 'border-amberterm/70 bg-[#231a09]', swatch: 'bg-amberterm' },
  cyan: { card: 'border-cyanterm/70 bg-[#0c1d28]', swatch: 'bg-cyanterm' },
  rose: { card: 'border-rose-400/70 bg-[#240d16]', swatch: 'bg-rose-400' },
  slate: { card: 'border-slate-400/70 bg-[#151b23]', swatch: 'bg-slate-400' },
};

const COLORS: StickyNote['color'][] = ['amber', 'neon', 'cyan', 'rose', 'slate'];

export function StickyNotesBoard({
  topicSlug,
  pinnedOnly = false,
  compact = false,
}: {
  topicSlug?: string;
  pinnedOnly?: boolean;
  compact?: boolean;
}) {
  const [notes, setNotes] = useState<StickyNote[]>([]);
  const [query, setQuery] = useState('');
  const [draggingId, setDraggingId] = useState<number | null>(null);
  const dragOffset = useRef<{ dx: number; dy: number }>({ dx: 0, dy: 0 });
  const boardRef = useRef<HTMLDivElement>(null);

  const loadNotes = useCallback(async () => {
    if (!getStoredToken()) return;
    try {
      const list = await api.listStickyNotes({
        topic_slug: topicSlug,
        q: query.trim() || undefined,
        pinned_only: pinnedOnly || undefined,
      });
      setNotes(list);
    } catch {
      // ignore transient error
    }
  }, [topicSlug, query, pinnedOnly]);

  useEffect(() => {
    loadNotes();
  }, [loadNotes]);

  async function handleAdd() {
    const offset = (notes.length % 5) * 28;
    const created = await api.createStickyNote({
      topic_slug: topicSlug || null,
      title: 'Quick Note',
      content: '',
      color: COLORS[notes.length % COLORS.length],
      pinned: pinnedOnly,
      pos_x: 16 + offset,
      pos_y: 16 + offset,
    });
    setNotes((prev) => [created, ...prev]);
  }

  async function handlePatch(id: number, patch: Partial<Omit<StickyNote, 'id'>>) {
    setNotes((prev) => prev.map((n) => (n.id === id ? { ...n, ...patch } : n)));
    try {
      await api.updateStickyNote(id, patch);
    } catch {
      // ignore
    }
  }

  async function handleDelete(id: number) {
    setNotes((prev) => prev.filter((n) => n.id !== id));
    await api.deleteStickyNote(id).catch(() => {});
  }

  function startDrag(note: StickyNote, e: React.MouseEvent) {
    if (compact || !boardRef.current) return;
    e.preventDefault();
    const rect = boardRef.current.getBoundingClientRect();
    setDraggingId(note.id);
    dragOffset.current = {
      dx: e.clientX - rect.left - note.pos_x,
      dy: e.clientY - rect.top - note.pos_y,
    };
  }

  useEffect(() => {
    if (draggingId === null) return;
    const onMove = (e: MouseEvent) => {
      if (!boardRef.current) return;
      const rect = boardRef.current.getBoundingClientRect();
      const x = Math.max(0, Math.min(rect.width - 220, e.clientX - rect.left - dragOffset.current.dx));
      const y = Math.max(0, Math.min(rect.height - 140, e.clientY - rect.top - dragOffset.current.dy));
      setNotes((prev) => prev.map((n) => (n.id === draggingId ? { ...n, pos_x: x, pos_y: y } : n)));
    };
    const onUp = () => {
      const target = notes.find((n) => n.id === draggingId);
      if (target) {
        api.updateStickyNote(target.id, { pos_x: target.pos_x, pos_y: target.pos_y }).catch(() => {});
      }
      setDraggingId(null);
    };
    window.addEventListener('mousemove', onMove);
    window.addEventListener('mouseup', onUp);
    return () => {
      window.removeEventListener('mousemove', onMove);
      window.removeEventListener('mouseup', onUp);
    };
  }, [draggingId, notes]);

  if (compact) {
    return (
      <div className="brutal-card p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <h3 className="font-pixel text-sm text-amberterm flex items-center gap-2">
            <Pin className="w-4 h-4" /> STICKY NOTES
          </h3>
          <button
            type="button"
            onClick={handleAdd}
            className="px-2 py-1 text-[10px] bg-void border border-amberterm/60 text-amberterm hover:bg-amberterm hover:text-void flex items-center gap-1"
          >
            <Plus className="w-3 h-3" /> NEW
          </button>
        </div>
        {notes.length === 0 ? (
          <p className="text-xs text-slate-500">
            No sticky notes yet. Pin notes inside any topic page or click NEW above.
          </p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5">
            {notes.slice(0, 6).map((note) => (
              <div key={note.id} className={`p-3 border space-y-1.5 ${COLOR_STYLES[note.color].card}`}>
                <div className="flex items-center justify-between gap-2">
                  <input
                    value={note.title}
                    onChange={(e) => handlePatch(note.id, { title: e.target.value })}
                    className="bg-transparent text-xs font-bold text-slate-100 focus:outline-none w-full"
                  />
                  <button type="button" onClick={() => handleDelete(note.id)} className="text-slate-400 hover:text-danger">
                    <Trash2 className="w-3 h-3" />
                  </button>
                </div>
                <textarea
                  value={note.content}
                  onChange={(e) => handlePatch(note.id, { content: e.target.value })}
                  rows={2}
                  placeholder="Write reminder..."
                  className="w-full bg-transparent text-[11px] text-slate-200 focus:outline-none resize-none"
                />
              </div>
            ))}
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="space-y-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2 bg-void border border-borderline px-2 py-1">
          <Search className="w-3.5 h-3.5 text-slate-500" />
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search sticky notes..."
            className="bg-transparent text-xs text-slate-200 focus:outline-none w-44"
          />
        </div>
        <button
          type="button"
          onClick={handleAdd}
          className="px-3 py-1 bg-amberterm text-void text-[11px] font-bold brutal-btn flex items-center gap-1"
        >
          <Plus className="w-3.5 h-3.5" /> ADD STICKY NOTE
        </button>
      </div>

      <div
        ref={boardRef}
        className="relative min-h-[340px] bg-[#080c11] border border-borderline overflow-hidden"
        style={{
          backgroundImage: 'radial-gradient(#1f2937 1px, transparent 1px)',
          backgroundSize: '20px 20px',
        }}
      >
        {notes.length === 0 && (
          <div className="p-6 text-xs text-slate-500">
            Drag-and-drop sticky board is empty. Click <span className="text-amberterm">ADD STICKY NOTE</span> to pin ideas, commands, or reminders!
          </div>
        )}
        {notes.map((note) => (
          <div
            key={note.id}
            style={{ left: note.pos_x, top: note.pos_y, width: 220 }}
            className={`absolute border-2 shadow-[3px_3px_0_#000] p-2.5 space-y-1.5 ${COLOR_STYLES[note.color].card}`}
          >
            <div className="flex items-center justify-between gap-1">
              <div
                onMouseDown={(e) => startDrag(note, e)}
                className="flex items-center gap-1 cursor-grab active:cursor-grabbing text-slate-400"
              >
                <GripVertical className="w-3.5 h-3.5" />
              </div>
              <input
                value={note.title}
                onChange={(e) => handlePatch(note.id, { title: e.target.value })}
                className="bg-transparent text-xs font-bold text-slate-100 focus:outline-none min-w-0 flex-1"
              />
              <button
                type="button"
                onClick={() => handlePatch(note.id, { pinned: !note.pinned })}
                className={note.pinned ? 'text-neon' : 'text-slate-500 hover:text-slate-200'}
                title="Pin to Dashboard"
              >
                <Pin className="w-3 h-3" />
              </button>
              <button
                type="button"
                onClick={() => handleDelete(note.id)}
                className="text-slate-500 hover:text-danger"
              >
                <Trash2 className="w-3 h-3" />
              </button>
            </div>

            <textarea
              value={note.content}
              onChange={(e) => handlePatch(note.id, { content: e.target.value })}
              rows={4}
              placeholder="Write sticky note..."
              className="w-full bg-transparent text-[11px] text-slate-200 focus:outline-none resize-none"
            />

            <div className="flex items-center gap-1 pt-1 border-t border-white/10">
              {COLORS.map((c) => (
                <button
                  key={c}
                  type="button"
                  onClick={() => handlePatch(note.id, { color: c })}
                  className={`w-3.5 h-3.5 rounded-full ${COLOR_STYLES[c].swatch} ${
                    note.color === c ? 'ring-2 ring-white' : 'opacity-60 hover:opacity-100'
                  }`}
                />
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
