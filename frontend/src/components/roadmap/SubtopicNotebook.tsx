import { useEffect, useState } from 'react';
import {
  ChevronDown,
  ChevronRight,
  Copy,
  Play,
  PlayCircle,
  RotateCcw,
  Save,
} from 'lucide-react';
import { api } from '../../api/client';
import type { NotebookCell, SandboxResult } from '../../types';
import { MarkdownLite } from '../ui/MarkdownLite';

interface SubtopicNotebookProps {
  topicSlug: string;
  subtopicKey: string;
  cells: NotebookCell[];
  initialAnnotation: string;
  onAnnotationSaved?: (text: string) => void;
}

export function SubtopicNotebook({
  topicSlug,
  subtopicKey,
  cells,
  initialAnnotation,
  onAnnotationSaved,
}: SubtopicNotebookProps) {
  const [cellCode, setCellCode] = useState<Record<string, string>>({});
  const [cellOutputs, setCellOutputs] = useState<Record<string, SandboxResult | { static: string }>>({});
  const [runningCell, setRunningCell] = useState<string | null>(null);
  const [runningAll, setRunningAll] = useState(false);
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [annotation, setAnnotation] = useState(initialAnnotation);
  const [annStatus, setAnnStatus] = useState('');

  useEffect(() => {
    const initCode: Record<string, string> = {};
    const initOut: Record<string, { static: string }> = {};
    for (const c of cells) {
      if (c.type === 'code') {
        initCode[c.id] = c.content;
        if (c.output) initOut[c.id] = { static: c.output };
      }
    }
    setCellCode(initCode);
    setCellOutputs(initOut);
    setExpanded({});
    setAnnotation(initialAnnotation);
    setAnnStatus('');
  }, [topicSlug, subtopicKey, cells, initialAnnotation]);

  async function runSingleCell(cell: NotebookCell) {
    const code = cellCode[cell.id] ?? cell.content;
    const lang = (cell.language || 'python').toLowerCase();
    setRunningCell(cell.id);
    try {
      const res = await api.runCode({ language: lang === 'shell' ? 'bash' : lang, code });
      setCellOutputs((prev) => ({ ...prev, [cell.id]: res }));
    } catch (err) {
      setCellOutputs((prev) => ({
        ...prev,
        [cell.id]: {
          executed: false,
          status: 'error',
          stdout: '',
          stderr: err instanceof Error ? err.message : 'Execution failed',
          exit_code: 1,
          duration_ms: 0,
          isolation: 'error',
          message: '',
        },
      }));
    } finally {
      setRunningCell(null);
    }
  }

  async function runAllCells() {
    setRunningAll(true);
    for (const c of cells) {
      if (c.type === 'code') {
        await runSingleCell(c);
      }
    }
    setRunningAll(false);
  }

  function resetExamples() {
    const initCode: Record<string, string> = {};
    const initOut: Record<string, { static: string }> = {};
    for (const c of cells) {
      if (c.type === 'code') {
        initCode[c.id] = c.content;
        if (c.output) initOut[c.id] = { static: c.output };
      }
    }
    setCellCode(initCode);
    setCellOutputs(initOut);
  }

  async function handleSaveAnnotation() {
    setAnnStatus('SAVING...');
    try {
      await api.saveAnnotation(topicSlug, subtopicKey, annotation);
      onAnnotationSaved?.(annotation);
      setAnnStatus('SAVED ✓');
      setTimeout(() => setAnnStatus(''), 2000);
    } catch {
      setAnnStatus('SAVE ERR');
    }
  }

  return (
    <div className="space-y-3">
      {/* Notebook Toolbar */}
      <div className="p-2.5 bg-elevated border border-borderline flex flex-wrap items-center justify-between gap-2">
        <div className="text-[11px] font-mono text-slate-300">
          <span className="text-neon font-bold">NOTEBOOK</span> · {cells.length} structured cells (11-step format)
        </div>
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            disabled={runningAll}
            onClick={runAllCells}
            className="px-2.5 py-1 text-[10px] bg-neon text-void font-bold brutal-btn flex items-center gap-1 hover:bg-phosphor disabled:opacity-50"
          >
            <PlayCircle className="w-3.5 h-3.5" /> {runningAll ? 'RUNNING...' : 'RUN ALL'}
          </button>
          <button
            type="button"
            onClick={resetExamples}
            className="px-2.5 py-1 text-[10px] bg-void border border-borderline hover:border-amberterm text-slate-300 flex items-center gap-1"
          >
            <RotateCcw className="w-3 h-3" /> RESET
          </button>
        </div>
      </div>

      {/* Notebook Cells */}
      {cells.map((cell) => {
        if (cell.type === 'markdown') {
          return (
            <div key={cell.id} className="brutal-card p-3.5 border-l-2 border-l-cyanterm/70">
              <div className="text-[10px] uppercase tracking-wider text-cyanterm font-bold mb-1">
                In [{cell.step}] · Markdown · {cell.title}
              </div>
              <MarkdownLite content={cell.content} />
              {cell.expandable && (
                <div className="mt-2.5 border-t border-borderline/60 pt-2">
                  <button
                    type="button"
                    onClick={() => setExpanded((p) => ({ ...p, [cell.id]: !p[cell.id] }))}
                    className="text-[10px] text-amberterm flex items-center gap-1 hover:underline"
                  >
                    {expanded[cell.id] ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
                    {expanded[cell.id] ? 'Hide Deep Explanation' : 'Expand Deep Explanation'}
                  </button>
                  {expanded[cell.id] && (
                    <div className="mt-1.5 p-2.5 bg-void border border-borderline text-xs text-slate-300">
                      <MarkdownLite content={cell.expandable} />
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        }

        const out = cellOutputs[cell.id];
        const isRunning = runningCell === cell.id;
        return (
          <div key={cell.id} className="brutal-card overflow-hidden border-l-2 border-l-neon">
            <div className="px-3 py-1.5 bg-elevated border-b border-borderline flex flex-wrap items-center justify-between gap-2">
              <div className="text-[10px] font-mono text-neon font-bold uppercase">
                In [{cell.step}] · Code ({cell.language || 'python'}) · {cell.title}
              </div>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => {
                    navigator.clipboard.writeText(cellCode[cell.id] ?? cell.content).catch(() => {});
                    setCopiedId(cell.id);
                    setTimeout(() => setCopiedId(null), 1200);
                  }}
                  className="px-2 py-0.5 text-[10px] bg-void border border-borderline hover:border-neon text-slate-300 flex items-center gap-1"
                >
                  <Copy className="w-3 h-3" /> {copiedId === cell.id ? 'COPIED' : 'COPY'}
                </button>
                <button
                  type="button"
                  disabled={isRunning}
                  onClick={() => runSingleCell(cell)}
                  className="px-2 py-0.5 text-[10px] bg-neon/15 border border-neon text-neon hover:bg-neon hover:text-void font-bold flex items-center gap-1"
                >
                  <Play className="w-3 h-3" /> {isRunning ? 'RUN...' : 'RUN CELL'}
                </button>
              </div>
            </div>
            <textarea
              value={cellCode[cell.id] ?? cell.content}
              onChange={(e) => setCellCode((p) => ({ ...p, [cell.id]: e.target.value }))}
              rows={Math.min(12, Math.max(3, (cellCode[cell.id] ?? cell.content).split('\n').length + 1))}
              spellCheck={false}
              className="w-full p-3 bg-void font-mono text-[12px] text-emerald-300 focus:outline-none focus:ring-1 focus:ring-neon/60 resize-y"
            />
            {out && (
              <div className="px-3 py-2 bg-[#0a0f14] border-t border-borderline text-[11px] font-mono">
                {'static' in out ? (
                  <>
                    <div className="text-[9px] uppercase text-slate-500 mb-1">
                      Out [{cell.step}] · Verified Reference Output
                    </div>
                    <pre className="text-slate-300 whitespace-pre-wrap">{out.static}</pre>
                  </>
                ) : (
                  <>
                    <div className="flex flex-wrap items-center gap-2 text-[9px] uppercase mb-1">
                      <span className="text-slate-500">Out [{cell.step}]</span>
                      <span
                        className={
                          out.status === 'ok'
                            ? 'text-neon font-bold'
                            : out.status === 'sandbox_unavailable'
                              ? 'text-amberterm font-bold'
                              : 'text-danger font-bold'
                        }
                      >
                        [{out.status}]
                      </span>
                      <span className="text-slate-500">{out.isolation}</span>
                    </div>
                    {out.stdout && <pre className="text-emerald-300 whitespace-pre-wrap">{out.stdout}</pre>}
                    {out.stderr && <pre className="text-danger whitespace-pre-wrap">{out.stderr}</pre>}
                    {out.status === 'sandbox_unavailable' && (
                      <div className="text-amberterm text-[10.5px] mt-1">{out.message}</div>
                    )}
                  </>
                )}
              </div>
            )}
          </div>
        );
      })}

      {/* Personal Notebook Annotations */}
      <div className="brutal-card p-3.5 space-y-2 border-t-2 border-t-amberterm/70">
        <div className="flex items-center justify-between gap-2">
          <span className="font-pixel text-xs text-amberterm">PERSONAL NOTEBOOK ANNOTATION</span>
          <div className="flex items-center gap-2">
            {annStatus && <span className="text-[10px] text-neon">{annStatus}</span>}
            <button
              type="button"
              onClick={handleSaveAnnotation}
              className="px-2.5 py-1 text-[10px] bg-amberterm text-void font-bold flex items-center gap-1 brutal-btn"
            >
              <Save className="w-3 h-3" /> SAVE
            </button>
          </div>
        </div>
        <textarea
          value={annotation}
          onChange={(e) => setAnnotation(e.target.value)}
          rows={3}
          placeholder="Add your own explanation, edge cases, or doubts for this subtopic..."
          className="w-full p-2.5 bg-void border border-borderline text-xs text-slate-200 focus:border-amberterm focus:outline-none"
        />
      </div>
    </div>
  );
}
