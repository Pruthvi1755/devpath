import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import Editor, { type OnMount } from '@monaco-editor/react';
import type * as Monaco from 'monaco-editor';
import {
  Bug,
  CheckCircle2,
  ChevronRight,
  Database,
  Eye,
  FileCode2,
  FilePlus,
  FlaskConical,
  Folder,
  FolderOpen,
  PanelBottom,
  PanelRight,
  Play,
  Save,
  ShieldAlert,
  ShieldCheck,
  Terminal as TerminalIcon,
  Trash2,
  X,
  XCircle,
} from 'lucide-react';
import { api } from '../../api/client';
import type { Assignment, AssignmentSubmission, SandboxResult, WorkspaceFile } from '../../types';
import { MentorPanel } from './MentorPanel';

interface IdeViewProps {
  pendingFile?: {
    filename?: string;
    language?: string;
    content?: string;
    topicSlug?: string;
    assignmentSlug?: string;
  } | null;
  onPendingFileConsumed?: () => void;
  activeTopicSlug?: string | null;
  activeAssignmentSlug?: string | null;
  onAssignmentPassed?: () => void;
}

type BottomTab = 'console' | 'terminal' | 'tests' | 'sql' | 'preview' | 'debug';

const LANG_OPTIONS = ['python', 'sql', 'javascript', 'html', 'css', 'json', 'bash', 'yaml'] as const;

function guessLanguage(path: string): string {
  const lower = path.toLowerCase();
  if (lower.endsWith('.py')) return 'python';
  if (lower.endsWith('.sql')) return 'sql';
  if (lower.endsWith('.js') || lower.endsWith('.mjs')) return 'javascript';
  if (lower.endsWith('.html') || lower.endsWith('.htm')) return 'html';
  if (lower.endsWith('.css')) return 'css';
  if (lower.endsWith('.json')) return 'json';
  if (lower.endsWith('.sh') || lower.endsWith('.bash')) return 'bash';
  if (lower.endsWith('.yml') || lower.endsWith('.yaml')) return 'yaml';
  return 'python';
}

function monacoLang(lang: string): string {
  if (lang === 'bash') return 'shell';
  return lang;
}

export function IdeView({
  pendingFile,
  onPendingFileConsumed,
  activeTopicSlug,
  activeAssignmentSlug,
  onAssignmentPassed,
}: IdeViewProps) {
  const [files, setFiles] = useState<WorkspaceFile[]>([]);
  const [openPaths, setOpenPaths] = useState<string[]>([]);
  const [activePath, setActivePath] = useState<string>('');
  const [assignments, setAssignments] = useState<Assignment[]>([]);
  const [selectedAssignmentSlug, setSelectedAssignmentSlug] = useState<string | null>(
    activeAssignmentSlug || null,
  );
  const [sandboxStatus, setSandboxStatus] = useState<{
    available: boolean;
    reason?: string;
    docker_version?: string;
  } | null>(null);

  const [saveState, setSaveState] = useState<'idle' | 'saving' | 'saved' | 'error'>('idle');
  const [running, setRunning] = useState(false);
  const [stdinText, setStdinText] = useState('');
  const [runResult, setRunResult] = useState<SandboxResult | null>(null);
  const [submission, setSubmission] = useState<AssignmentSubmission | null>(null);
  const [grading, setGrading] = useState(false);
  const [sqlQuickQuery, setSqlQuickQuery] = useState(
    'SELECT category, COUNT(*) AS items, ROUND(SUM(amount_cents)/100.0, 2) AS total_usd FROM expenses GROUP BY category ORDER BY total_usd DESC;',
  );
  const [sqlResult, setSqlResult] = useState<SandboxResult | null>(null);

  // Panel layout & resizing
  const [explorerWidth, setExplorerWidth] = useState(235);
  const [bottomHeight, setBottomHeight] = useState(230);
  const [mentorWidth, setMentorWidth] = useState(335);
  const [showBottom, setShowBottom] = useState(true);
  const [showMentor, setShowMentor] = useState(true);
  const [bottomTab, setBottomTab] = useState<BottomTab>('console');
  const [newFileName, setNewFileName] = useState('');
  const [creatingFile, setCreatingFile] = useState(false);
  const [expandedFolders, setExpandedFolders] = useState<Record<string, boolean>>({});
  const [breakpoints, setBreakpoints] = useState<number[]>([]);

  // Terminal state
  const [termInput, setTermInput] = useState('');
  const [termLines, setTermLines] = useState<string[]>([
    'DevPath OS Shell v1.0 — Workspace Terminal (browser-safe command router)',
    'Type `help` for commands: ls, cat <file>, run, status, clear, pwd, whoami',
  ]);

  // Editor selection for Mentor
  const [selectedCode, setSelectedCode] = useState('');
  const editorRef = useRef<Monaco.editor.IStandaloneCodeEditor | null>(null);
  const monacoRef = useRef<typeof Monaco | null>(null);
  const autoSaveTimer = useRef<number | null>(null);
  const termEndRef = useRef<HTMLDivElement>(null);

  const loadWorkspace = useCallback(async () => {
    try {
      const [fileList, assignList, sbStatus] = await Promise.all([
        api.listFiles(),
        api.assignments(),
        api.sandboxStatus(),
      ]);
      setFiles(fileList);
      setAssignments(assignList);
      setSandboxStatus(sbStatus);
      if (fileList.length > 0 && !activePath) {
        setOpenPaths([fileList[0].path]);
        setActivePath(fileList[0].path);
      }
    } catch (err) {
      setTermLines((prev) => [
        ...prev,
        `[ERR] Failed to initialize workspace: ${err instanceof Error ? err.message : String(err)}`,
      ]);
    }
  }, [activePath]);

  useEffect(() => {
    loadWorkspace();
  }, []);

  // Handle incoming snippet/exercise/assignment file open requests
  useEffect(() => {
    if (!pendingFile) return;
    let cancelled = false;

    async function applyPending() {
      if (!pendingFile) return;
      if (pendingFile.assignmentSlug) {
        setSelectedAssignmentSlug(pendingFile.assignmentSlug);
      }
      if (pendingFile.filename && pendingFile.content !== undefined) {
        const path = pendingFile.filename;
        const lang = pendingFile.language || guessLanguage(path);
        try {
          const saved = await api.saveFile({
            path,
            language: lang,
            content: pendingFile.content,
            assignment_slug: pendingFile.assignmentSlug || null,
          });
          if (cancelled) return;
          setFiles((prev) => {
            const exists = prev.some((f) => f.path === saved.path);
            return exists ? prev.map((f) => (f.path === saved.path ? saved : f)) : [...prev, saved];
          });
          setOpenPaths((prev) => (prev.includes(saved.path) ? prev : [...prev, saved.path]));
          setActivePath(saved.path);
        } catch (err) {
          console.error(err);
        }
      }
      onPendingFileConsumed?.();
    }

    applyPending();
    return () => {
      cancelled = true;
    };
  }, [pendingFile, onPendingFileConsumed]);

  useEffect(() => {
    if (termEndRef.current) {
      termEndRef.current.scrollIntoView({ behavior: 'smooth' });
    }
  }, [termLines.length]);

  const activeFile = useMemo(
    () => files.find((f) => f.path === activePath) || null,
    [files, activePath],
  );

  const activeAssignment = useMemo(
    () => assignments.find((a) => a.slug === (selectedAssignmentSlug || activeFile?.assignment_slug)) || null,
    [assignments, selectedAssignmentSlug, activeFile?.assignment_slug],
  );

  // Build folder tree map
  const folderTree = useMemo(() => {
    const rootFiles: WorkspaceFile[] = [];
    const folders: Record<string, WorkspaceFile[]> = {};
    for (const f of [...files].sort((a, b) => a.path.localeCompare(b.path))) {
      const slash = f.path.indexOf('/');
      if (slash === -1) {
        rootFiles.push(f);
      } else {
        const dir = f.path.slice(0, slash);
        folders[dir] = folders[dir] || [];
        folders[dir].push(f);
      }
    }
    return { rootFiles, folders };
  }, [files]);

  // Parse stderr line errors into Monaco inline markers (error highlighting!)
  useEffect(() => {
    if (!editorRef.current || !monacoRef.current || !activeFile) return;
    const model = editorRef.current.getModel();
    if (!model) return;
    const markers: Monaco.editor.IMarkerData[] = [];
    const stderr = runResult?.stderr || '';
    if (stderr) {
      const pyMatch = stderr.match(/line\s+(\d+)/i);
      const colMatch = stderr.match(/col\s+(\d+)/i);
      const lineNum = pyMatch ? Math.max(1, Math.min(model.getLineCount(), Number(pyMatch[1]))) : 1;
      const colNum = colMatch ? Math.max(1, Number(colMatch[1])) : 1;
      markers.push({
        severity: monacoRef.current.MarkerSeverity.Error,
        message: stderr.trim().slice(0, 240),
        startLineNumber: lineNum,
        startColumn: colNum,
        endLineNumber: lineNum,
        endColumn: model.getLineMaxColumn(lineNum),
      });
    }
    monacoRef.current.editor.setModelMarkers(model, 'devpath-sandbox', markers);
  }, [runResult, activeFile]);

  const handleEditorMount: OnMount = (editor, monaco) => {
    editorRef.current = editor;
    monacoRef.current = monaco;
    editor.onDidChangeCursorSelection(() => {
      const model = editor.getModel();
      const sel = editor.getSelection();
      if (model && sel && !sel.isEmpty()) {
        setSelectedCode(model.getValueInRange(sel));
      } else {
        setSelectedCode('');
      }
    });
    editor.onMouseDown((e) => {
      if (e.target.type === monaco.editor.MouseTargetType.GUTTER_LINE_NUMBERS && e.target.position) {
        const line = e.target.position.lineNumber;
        setBreakpoints((prev) =>
          prev.includes(line) ? prev.filter((l) => l !== line) : [...prev, line].sort((a, b) => a - b),
        );
      }
    });
  };

  function handleOpenTab(path: string) {
    setOpenPaths((prev) => (prev.includes(path) ? prev : [...prev, path]));
    setActivePath(path);
    setBreakpoints([]);
  }

  function handleCloseTab(path: string, e: React.MouseEvent) {
    e.stopPropagation();
    const next = openPaths.filter((p) => p !== path);
    setOpenPaths(next);
    if (activePath === path) {
      setActivePath(next[next.length - 1] || '');
    }
  }

  async function saveFileToBackend(file: WorkspaceFile) {
    setSaveState('saving');
    try {
      const updated = await api.saveFile({
        path: file.path,
        language: file.language,
        content: file.content,
        assignment_slug: file.assignment_slug,
      });
      setFiles((prev) => prev.map((f) => (f.path === updated.path ? updated : f)));
      setSaveState('saved');
      setTimeout(() => setSaveState((s) => (s === 'saved' ? 'idle' : s)), 1500);
    } catch {
      setSaveState('error');
    }
  }

  function handleContentChange(value: string | undefined) {
    if (!activeFile || value === undefined) return;
    const updated: WorkspaceFile = { ...activeFile, content: value, is_dirty_for_github: true };
    setFiles((prev) => prev.map((f) => (f.path === activeFile.path ? updated : f)));
    setSaveState('idle');
    if (autoSaveTimer.current) window.clearTimeout(autoSaveTimer.current);
    autoSaveTimer.current = window.setTimeout(() => {
      saveFileToBackend(updated);
    }, 900);
  }

  async function handleCreateFile() {
    const clean = newFileName.trim().replace(/^\/+/, '');
    if (!clean) return;
    const lang = guessLanguage(clean);
    try {
      const created = await api.saveFile({
        path: clean,
        language: lang,
        content: lang === 'python' ? '# New DevPath file\n' : '',
        assignment_slug: selectedAssignmentSlug,
      });
      setFiles((prev) => {
        const exists = prev.some((f) => f.path === created.path);
        return exists ? prev.map((f) => (f.path === created.path ? created : f)) : [...prev, created];
      });
      handleOpenTab(created.path);
      setNewFileName('');
      setCreatingFile(false);
    } catch (err) {
      setTermLines((prev) => [
        ...prev,
        `[ERR] Create failed: ${err instanceof Error ? err.message : String(err)}`,
      ]);
    }
  }

  async function handleDeleteFile(path: string, e: React.MouseEvent) {
    e.stopPropagation();
    try {
      await api.deleteFile(path);
      setFiles((prev) => prev.filter((f) => f.path !== path));
      const nextTabs = openPaths.filter((p) => p !== path);
      setOpenPaths(nextTabs);
      if (activePath === path) setActivePath(nextTabs[nextTabs.length - 1] || '');
    } catch (err) {
      setTermLines((prev) => [
        ...prev,
        `[ERR] Delete failed: ${err instanceof Error ? err.message : String(err)}`,
      ]);
    }
  }

  async function handleLoadAssignmentStarter(a: Assignment) {
    setSelectedAssignmentSlug(a.slug);
    const createdPaths: string[] = [];
    for (const [fname, content] of Object.entries(a.starter_files)) {
      const targetPath = `${a.github_dir}/${fname}`;
      const existing = files.find((f) => f.path === targetPath);
      if (!existing) {
        try {
          const saved = await api.saveFile({
            path: targetPath,
            language: guessLanguage(fname),
            content,
            assignment_slug: a.slug,
          });
          setFiles((prev) => [...prev, saved]);
        } catch {
          // ignore
        }
      }
      createdPaths.push(targetPath);
    }
    setExpandedFolders((prev) => ({ ...prev, [a.github_dir.split('/')[0]]: true }));
    if (createdPaths.length > 0) {
      setOpenPaths((prev) => Array.from(new Set([...prev, ...createdPaths])));
      setActivePath(createdPaths[0]);
    }
    setBottomTab('tests');
    setShowBottom(true);
  }

  async function handleRun() {
    if (!activeFile || running) return;
    setRunning(true);
    setShowBottom(true);
    if (activeFile.language === 'html' || activeFile.language === 'css') {
      setBottomTab('preview');
      setRunning(false);
      return;
    }
    setBottomTab('console');
    try {
      await saveFileToBackend(activeFile);
      const siblingFiles: Record<string, string> = {};
      const dir = activeFile.path.includes('/') ? activeFile.path.slice(0, activeFile.path.lastIndexOf('/')) : '';
      for (const f of files) {
        if (!dir && !f.path.includes('/')) {
          siblingFiles[f.path] = f.content;
        } else if (dir && f.path.startsWith(`${dir}/`)) {
          siblingFiles[f.path.slice(dir.length + 1)] = f.content;
        }
      }
      const res = await api.runCode({
        language: activeFile.language,
        code: activeFile.content,
        stdin: stdinText,
        files: siblingFiles,
      });
      setRunResult(res);
      setTermLines((prev) => [
        ...prev,
        `$ run ${activeFile.path}`,
        res.status === 'ok'
          ? `[OK ${res.duration_ms}ms] ${res.stdout.trim().slice(0, 200) || '(no stdout)'}`
          : `[${res.status.toUpperCase()}] ${(res.stderr || res.message).trim().slice(0, 240)}`,
      ]);
    } catch (err) {
      setTermLines((prev) => [
        ...prev,
        `[ERR] ${err instanceof Error ? err.message : String(err)}`,
      ]);
    } finally {
      setRunning(false);
    }
  }

  async function handleRunAssignmentTests() {
    if (!activeAssignment || grading) return;
    setGrading(true);
    setBottomTab('tests');
    setShowBottom(true);
    try {
      const payloadFiles: Record<string, string> = {};
      const prefix = `${activeAssignment.github_dir}/`;
      for (const f of files) {
        if (f.path.startsWith(prefix)) {
          payloadFiles[f.path.slice(prefix.length)] = f.content;
        } else if (f.assignment_slug === activeAssignment.slug) {
          payloadFiles[f.path.split('/').pop() || f.path] = f.content;
        }
      }
      if (Object.keys(payloadFiles).length === 0 && activeFile) {
        payloadFiles[activeFile.path.split('/').pop() || activeFile.path] = activeFile.content;
      }
      const res = await api.submitAssignment(activeAssignment.slug, payloadFiles);
      setSubmission(res);
      if (res.status === 'passed') {
        onAssignmentPassed?.();
        const refreshed = await api.assignments();
        setAssignments(refreshed);
      }
    } catch (err) {
      setTermLines((prev) => [
        ...prev,
        `[ERR] Grading failed: ${err instanceof Error ? err.message : String(err)}`,
      ]);
    } finally {
      setGrading(false);
    }
  }

  async function handleRunQuickSql() {
    try {
      const res = await api.runCode({ language: 'sql', code: sqlQuickQuery });
      setSqlResult(res);
    } catch (err) {
      setSqlResult({
        executed: false,
        status: 'error',
        stdout: '',
        stderr: err instanceof Error ? err.message : String(err),
        exit_code: 1,
        duration_ms: 0,
        isolation: 'ephemeral-sqlite-memory',
        message: 'Failed to execute SQL query.',
      });
    }
  }

  function handleTerminalCommand(e: React.FormEvent) {
    e.preventDefault();
    const raw = termInput.trim();
    if (!raw) return;
    setTermInput('');
    const parts = raw.split(/\s+/);
    const cmd = parts[0].toLowerCase();
    const arg = parts.slice(1).join(' ');
    const out: string[] = [`devpath@os:~$ ${raw}`];

    if (cmd === 'help') {
      out.push(
        'Commands: help | ls | cat <path> | run | status | clear | pwd | whoami | hint',
        'Note: Arbitrary host shell execution is blocked for security; `run` executes inside the isolated Docker sandbox.',
      );
    } else if (cmd === 'ls') {
      out.push(files.map((f) => `${f.path} (${f.language})`).join('   ') || '(empty workspace)');
    } else if (cmd === 'pwd') {
      out.push('/workspace');
    } else if (cmd === 'whoami') {
      out.push('devpath-engineer (isolated sandbox session)');
    } else if (cmd === 'clear') {
      setTermLines([]);
      return;
    } else if (cmd === 'cat') {
      const target = files.find((f) => f.path === arg);
      if (!target) out.push(`cat: ${arg}: No such file`);
      else out.push(...target.content.split('\n').slice(0, 30));
    } else if (cmd === 'status') {
      out.push(
        `Docker sandbox: ${sandboxStatus?.available ? `ONLINE (${sandboxStatus.docker_version})` : `UNAVAILABLE (${sandboxStatus?.reason || 'not running'})`}`,
        `Files in workspace: ${files.length} | Dirty for GitHub: ${files.filter((f) => f.is_dirty_for_github).length}`,
      );
    } else if (cmd === 'run') {
      setTermLines((prev) => [...prev, ...out]);
      handleRun();
      return;
    } else if (cmd === 'hint') {
      out.push('Open the AI Socratic Mentor on the right and switch to HINT mode for a nudge without spoilers.');
    } else {
      out.push(`Command not available in browser-safe router: ${cmd}. Type \`help\` or run scripts via the Docker sandbox.`);
    }
    setTermLines((prev) => [...prev, ...out]);
  }

  // Drag-resize helper
  function startResize(
    axis: 'x' | 'y',
    startVal: number,
    setter: (v: number) => void,
    min: number,
    max: number,
    invert = false,
  ) {
    return (e: React.MouseEvent) => {
      e.preventDefault();
      const startPos = axis === 'x' ? e.clientX : e.clientY;
      const onMove = (ev: MouseEvent) => {
        const delta = (axis === 'x' ? ev.clientX : ev.clientY) - startPos;
        const next = Math.max(min, Math.min(max, startVal + (invert ? -delta : delta)));
        setter(next);
      };
      const onUp = () => {
        window.removeEventListener('mousemove', onMove);
        window.removeEventListener('mouseup', onUp);
      };
      window.addEventListener('mousemove', onMove);
      window.addEventListener('mouseup', onUp);
    };
  }

  const previewHtml = useMemo(() => {
    if (!activeFile) return '';
    if (activeFile.language === 'html') return activeFile.content;
    if (activeFile.language === 'css') {
      return `<!doctype html><html><head><style>${activeFile.content}</style></head><body style="background:#0d1117;color:#e2e8f0;font-family:monospace;padding:24px"><div class="box"><h2>CSS Preview</h2><p>Apply styles to body, .box, h2, p.</p></div></body></html>`;
    }
    return `<!doctype html><html><body style="background:#0d1117;color:#94a3b8;font-family:monospace;padding:24px">Open an .html or .css file to see live preview.</body></html>`;
  }, [activeFile]);

  const errorContextForMentor = runResult?.stderr || submission?.stderr || '';

  return (
    <div className="h-[calc(100vh-56px)] flex flex-col bg-void text-slate-200 overflow-hidden">
      {/* IDE Toolbar */}
      <div className="px-3 py-1.5 bg-panel border-b border-borderline flex flex-wrap items-center justify-between gap-2 shrink-0">
        <div className="flex items-center gap-2 min-w-0">
          <span className="font-pixel text-sm text-neon tracking-wide">DEVPATH IDE</span>
          {activeFile && (
            <select
              value={activeFile.language}
              onChange={(e) => {
                const updated = { ...activeFile, language: e.target.value };
                setFiles((prev) => prev.map((f) => (f.path === activeFile.path ? updated : f)));
                saveFileToBackend(updated);
              }}
              className="bg-void border border-borderline text-[10px] px-2 py-0.5 text-cyanterm focus:border-neon focus:outline-none uppercase"
            >
              {LANG_OPTIONS.map((l) => (
                <option key={l} value={l}>
                  {l}
                </option>
              ))}
            </select>
          )}
          <span className="text-[10px] text-slate-500 hidden sm:inline">
            {saveState === 'saving'
              ? 'SAVING...'
              : saveState === 'saved'
                ? 'AUTO-SAVED ✓'
                : saveState === 'error'
                  ? 'SAVE ERR'
                  : 'AUTO-SAVE ON'}
          </span>
        </div>

        <div className="flex items-center gap-1.5">
          {/* Sandbox status pill */}
          <span
            title={sandboxStatus?.reason || `Docker ${sandboxStatus?.docker_version || ''}`}
            className={`hidden md:flex items-center gap-1 px-2 py-1 text-[9px] border ${
              sandboxStatus?.available
                ? 'border-neon/60 text-neon bg-neon/10'
                : 'border-amberterm/50 text-amberterm bg-amberterm/10'
            }`}
          >
            {sandboxStatus?.available ? (
              <ShieldCheck className="w-3 h-3" />
            ) : (
              <ShieldAlert className="w-3 h-3" />
            )}
            {sandboxStatus?.available ? 'DOCKER SANDBOX READY' : 'SANDBOX OFFLINE (FAIL-CLOSED)'}
          </span>

          <button
            type="button"
            disabled={!activeFile}
            onClick={() => activeFile && saveFileToBackend(activeFile)}
            className="px-2.5 py-1 text-[10px] bg-void border border-borderline hover:border-neon text-slate-200 flex items-center gap-1 brutal-btn disabled:opacity-40"
          >
            <Save className="w-3 h-3" /> SAVE
          </button>
          <button
            type="button"
            disabled={!activeFile || running}
            onClick={handleRun}
            className="px-3 py-1 text-[10px] bg-neon text-void font-bold flex items-center gap-1 brutal-btn hover:bg-phosphor disabled:opacity-50"
          >
            <Play className="w-3 h-3" /> {running ? 'RUNNING...' : 'RUN'}
          </button>
          {activeAssignment && (
            <button
              type="button"
              disabled={grading}
              onClick={handleRunAssignmentTests}
              className="px-2.5 py-1 text-[10px] bg-cyanterm/20 border border-cyanterm text-cyanterm font-bold hover:bg-cyanterm hover:text-void flex items-center gap-1"
            >
              <FlaskConical className="w-3 h-3" /> {grading ? 'GRADING...' : 'RUN TESTS'}
            </button>
          )}
          <button
            type="button"
            onClick={() => setShowBottom((v) => !v)}
            title="Toggle bottom console panel"
            className={`p-1 border ${showBottom ? 'border-neon text-neon' : 'border-borderline text-slate-400'}`}
          >
            <PanelBottom className="w-3.5 h-3.5" />
          </button>
          <button
            type="button"
            onClick={() => setShowMentor((v) => !v)}
            title="Toggle AI Mentor panel"
            className={`p-1 border ${showMentor ? 'border-neon text-neon' : 'border-borderline text-slate-400'}`}
          >
            <PanelRight className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Main 3-column IDE Layout */}
      <div className="flex-1 flex min-h-0 overflow-hidden">
        {/* Left Explorer */}
        <aside
          style={{ width: explorerWidth }}
          className="hidden sm:flex flex-col bg-panel border-r border-borderline shrink-0 overflow-hidden"
        >
          <div className="px-2.5 py-2 border-b border-borderline flex items-center justify-between">
            <span className="text-[10px] uppercase tracking-wider text-slate-400 font-bold">
              EXPLORER ({files.length})
            </span>
            <button
              type="button"
              onClick={() => setCreatingFile((v) => !v)}
              title="New file"
              className="text-slate-400 hover:text-neon"
            >
              <FilePlus className="w-3.5 h-3.5" />
            </button>
          </div>

          {creatingFile && (
            <div className="p-2 border-b border-borderline bg-void flex gap-1">
              <input
                autoFocus
                value={newFileName}
                onChange={(e) => setNewFileName(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter') handleCreateFile();
                  if (e.key === 'Escape') setCreatingFile(false);
                }}
                placeholder="src/app.py"
                className="flex-1 min-w-0 px-2 py-1 bg-panel border border-borderline text-[11px] focus:border-neon focus:outline-none"
              />
              <button
                type="button"
                onClick={handleCreateFile}
                className="px-2 py-1 bg-neon text-void text-[10px] font-bold"
              >
                +
              </button>
            </div>
          )}

          <div className="flex-1 overflow-y-auto p-1.5 space-y-0.5 text-[11px]">
            {folderTree.rootFiles.map((f) => (
              <div
                key={f.path}
                onClick={() => handleOpenTab(f.path)}
                className={`group px-2 py-1.5 flex items-center justify-between cursor-pointer border border-transparent ${
                  activePath === f.path
                    ? 'bg-neon/10 border-neon/40 text-neon'
                    : 'text-slate-300 hover:bg-elevated'
                }`}
              >
                <div className="flex items-center gap-1.5 min-w-0">
                  <FileCode2 className="w-3.5 h-3.5 shrink-0 opacity-80" />
                  <span className="truncate">{f.path}</span>
                  {f.is_dirty_for_github && (
                    <span title="Modified (unsynced to GitHub)" className="w-1.5 h-1.5 rounded-full bg-amberterm shrink-0" />
                  )}
                </div>
                <button
                  type="button"
                  onClick={(e) => handleDeleteFile(f.path, e)}
                  className="opacity-0 group-hover:opacity-100 text-slate-500 hover:text-danger"
                >
                  <Trash2 className="w-3 h-3" />
                </button>
              </div>
            ))}

            {Object.entries(folderTree.folders).map(([dir, dirFiles]) => {
              const isOpen = expandedFolders[dir] !== false;
              return (
                <div key={dir}>
                  <button
                    type="button"
                    onClick={() => setExpandedFolders((prev) => ({ ...prev, [dir]: !isOpen }))}
                    className="w-full px-1.5 py-1.5 flex items-center gap-1 text-slate-400 hover:text-slate-200 hover:bg-elevated"
                  >
                    <ChevronRight className={`w-3 h-3 transition-transform ${isOpen ? 'rotate-90' : ''}`} />
                    {isOpen ? (
                      <FolderOpen className="w-3.5 h-3.5 text-amberterm" />
                    ) : (
                      <Folder className="w-3.5 h-3.5 text-amberterm" />
                    )}
                    <span className="truncate">{dir}</span>
                  </button>
                  {isOpen && (
                    <div className="pl-3 space-y-0.5">
                      {dirFiles.map((f) => (
                        <div
                          key={f.path}
                          onClick={() => handleOpenTab(f.path)}
                          className={`group px-2 py-1 flex items-center justify-between cursor-pointer border border-transparent ${
                            activePath === f.path
                              ? 'bg-neon/10 border-neon/40 text-neon'
                              : 'text-slate-300 hover:bg-elevated'
                          }`}
                        >
                          <div className="flex items-center gap-1.5 min-w-0">
                            <FileCode2 className="w-3 h-3 shrink-0 opacity-75" />
                            <span className="truncate">{f.path.slice(dir.length + 1)}</span>
                            {f.is_dirty_for_github && (
                              <span className="w-1.5 h-1.5 rounded-full bg-amberterm shrink-0" />
                            )}
                          </div>
                          <button
                            type="button"
                            onClick={(e) => handleDeleteFile(f.path, e)}
                            className="opacity-0 group-hover:opacity-100 text-slate-500 hover:text-danger"
                          >
                            <Trash2 className="w-3 h-3" />
                          </button>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              );
            })}

            {/* Quick Assignment Loader */}
            <div className="mt-4 pt-2 border-t border-borderline">
              <div className="px-2 pb-1 text-[9px] uppercase tracking-wider text-slate-500 font-bold">
                LOAD PROJECT STARTER
              </div>
              <div className="space-y-0.5">
                {assignments.map((a) => (
                  <button
                    key={a.slug}
                    type="button"
                    onClick={() => handleLoadAssignmentStarter(a)}
                    className={`w-full text-left px-2 py-1 text-[10px] truncate hover:bg-elevated flex items-center justify-between gap-1 ${
                      activeAssignment?.slug === a.slug ? 'text-cyanterm' : 'text-slate-400'
                    }`}
                  >
                    <span className="truncate">
                      {a.order_index}. {a.title}
                    </span>
                    {a.status === 'passed' && <CheckCircle2 className="w-3 h-3 text-neon shrink-0" />}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </aside>

        {/* Left Resizer */}
        <div
          onMouseDown={startResize('x', explorerWidth, setExplorerWidth, 160, 420)}
          className="hidden sm:block w-1 cursor-col-resize bg-void hover:bg-neon/50 transition-colors shrink-0"
        />

        {/* Center Editor + Bottom Dock */}
        <div className="flex-1 flex flex-col min-w-0 min-h-0 overflow-hidden">
          {/* Open Tabs */}
          <div className="flex bg-void border-b border-borderline overflow-x-auto shrink-0">
            {openPaths.map((p) => {
              const f = files.find((x) => x.path === p);
              const isAct = p === activePath;
              return (
                <div
                  key={p}
                  onClick={() => setActivePath(p)}
                  className={`px-3 py-1.5 text-[11px] flex items-center gap-2 border-r border-borderline cursor-pointer whitespace-nowrap ${
                    isAct
                      ? 'bg-canvas text-neon border-t-2 border-t-neon'
                      : 'bg-panel text-slate-400 hover:text-slate-200 border-t-2 border-t-transparent'
                  }`}
                >
                  <span>{p.split('/').pop()}</span>
                  {f?.is_dirty_for_github && <span className="w-1.5 h-1.5 rounded-full bg-amberterm" />}
                  <button
                    type="button"
                    onClick={(e) => handleCloseTab(p, e)}
                    className="text-slate-500 hover:text-danger"
                  >
                    <X className="w-3 h-3" />
                  </button>
                </div>
              );
            })}
          </div>

          {/* Monaco Editor */}
          <div className="flex-1 min-h-[160px] relative bg-[#1e1e1e]">
            {activeFile ? (
              <Editor
                height="100%"
                theme="vs-dark"
                language={monacoLang(activeFile.language)}
                value={activeFile.content}
                onChange={handleContentChange}
                onMount={handleEditorMount}
                options={{
                  fontFamily: '"JetBrains Mono", monospace',
                  fontSize: 13,
                  minimap: { enabled: false },
                  scrollBeyondLastLine: false,
                  automaticLayout: true,
                  tabSize: 4,
                  lineNumbersMinChars: 3,
                  padding: { top: 10 },
                  bracketPairColorization: { enabled: true },
                }}
              />
            ) : (
              <div className="h-full flex items-center justify-center bg-canvas text-xs text-slate-500">
                Select or create a file from the Explorer to start coding.
              </div>
            )}
          </div>

          {/* Bottom Resizer + Dock */}
          {showBottom && (
            <>
              <div
                onMouseDown={startResize('y', bottomHeight, setBottomHeight, 120, 480, true)}
                className="h-1 cursor-row-resize bg-void hover:bg-neon/50 transition-colors shrink-0"
              />
              <div
                style={{ height: bottomHeight }}
                className="flex flex-col bg-panel border-t border-borderline shrink-0 overflow-hidden"
              >
                {/* Bottom Tabs */}
                <div className="px-2 bg-void border-b border-borderline flex items-center gap-1 overflow-x-auto shrink-0">
                  {(
                    [
                      ['console', 'CONSOLE', <Play key="c" className="w-3 h-3" />],
                      ['terminal', 'TERMINAL', <TerminalIcon key="t" className="w-3 h-3" />],
                      ['tests', 'TESTS', <FlaskConical key="ts" className="w-3 h-3" />],
                      ['sql', 'DB QUERY', <Database key="q" className="w-3 h-3" />],
                      ['preview', 'PREVIEW', <Eye key="p" className="w-3 h-3" />],
                      ['debug', 'DEBUG', <Bug key="d" className="w-3 h-3" />],
                    ] as [BottomTab, string, React.ReactNode][]
                  ).map(([id, label, icon]) => (
                    <button
                      key={id}
                      type="button"
                      onClick={() => setBottomTab(id)}
                      className={`px-2.5 py-1.5 text-[10px] flex items-center gap-1 border-b-2 whitespace-nowrap ${
                        bottomTab === id
                          ? 'border-neon text-neon bg-panel font-bold'
                          : 'border-transparent text-slate-400 hover:text-slate-200'
                      }`}
                    >
                      {icon}
                      {label}
                    </button>
                  ))}
                </div>

                {/* Bottom Body */}
                <div className="flex-1 overflow-y-auto p-3 text-xs bg-void/70">
                  {bottomTab === 'console' && (
                    <div className="space-y-2">
                      {!runResult ? (
                        <p className="text-slate-500">
                          Click <span className="text-neon">RUN</span> to execute Python/JS/Bash inside the isolated Docker sandbox, validate JSON/YAML, or run SQL in an ephemeral in-memory database.
                        </p>
                      ) : (
                        <>
                          <div className="flex flex-wrap items-center gap-2 text-[10px]">
                            <span
                              className={`px-1.5 py-0.5 border font-bold uppercase ${
                                runResult.status === 'ok'
                                  ? 'border-neon text-neon bg-neon/10'
                                  : runResult.status === 'sandbox_unavailable'
                                    ? 'border-amberterm text-amberterm bg-amberterm/10'
                                    : 'border-danger text-danger bg-danger/10'
                              }`}
                            >
                              {runResult.status}
                            </span>
                            <span className="text-slate-400">{runResult.duration_ms}ms</span>
                            <span className="text-slate-500">{runResult.isolation}</span>
                          </div>
                          {runResult.message && (
                            <div className="p-2 bg-panel border border-borderline text-[11px] text-slate-300">
                              {runResult.message}
                            </div>
                          )}
                          {runResult.stdout && (
                            <pre className="p-2 bg-void border border-borderline text-emerald-300 whitespace-pre-wrap">
                              {runResult.stdout}
                            </pre>
                          )}
                          {runResult.stderr && (
                            <pre className="p-2 bg-danger/10 border border-danger/50 text-danger whitespace-pre-wrap">
                              {runResult.stderr}
                            </pre>
                          )}
                          {runResult.columns && runResult.rows && (
                            <SqlTable columns={runResult.columns} rows={runResult.rows} />
                          )}
                        </>
                      )}
                    </div>
                  )}

                  {bottomTab === 'terminal' && (
                    <div className="flex flex-col h-full font-mono text-[11px]">
                      <div className="flex-1 overflow-y-auto space-y-1 text-emerald-300 pb-2">
                        {termLines.map((line, i) => (
                          <div key={i} className="whitespace-pre-wrap">
                            {line}
                          </div>
                        ))}
                        <div ref={termEndRef} />
                      </div>
                      <form onSubmit={handleTerminalCommand} className="flex items-center gap-2 border-t border-borderline pt-1.5">
                        <span className="text-neon shrink-0">devpath@os:~$</span>
                        <input
                          value={termInput}
                          onChange={(e) => setTermInput(e.target.value)}
                          placeholder="help | ls | run | status | clear"
                          className="flex-1 bg-transparent focus:outline-none text-slate-100"
                        />
                      </form>
                    </div>
                  )}

                  {bottomTab === 'tests' && (
                    <div className="space-y-3">
                      {!activeAssignment ? (
                        <p className="text-slate-500">
                          Load any assignment from the Explorer sidebar (`LOAD PROJECT STARTER`) to run automated sandbox tests.
                        </p>
                      ) : (
                        <>
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div>
                              <span className="font-pixel text-sm text-slate-100">{activeAssignment.title}</span>
                              <span className="ml-2 text-[10px] text-slate-400">
                                {activeAssignment.tests_total} automated test(s) · +{activeAssignment.xp_reward} XP
                              </span>
                            </div>
                            <button
                              type="button"
                              disabled={grading}
                              onClick={handleRunAssignmentTests}
                              className="px-3 py-1 bg-neon text-void text-[10px] font-bold brutal-btn hover:bg-phosphor"
                            >
                              {grading ? 'RUNNING SUITE...' : 'SUBMIT & GRADE'}
                            </button>
                          </div>

                          {submission ? (
                            <div className="space-y-2">
                              <div
                                className={`p-2 border text-[11px] font-bold ${
                                  submission.status === 'passed'
                                    ? 'border-neon bg-neon/10 text-neon'
                                    : submission.status === 'pending_verification'
                                      ? 'border-amberterm bg-amberterm/10 text-amberterm'
                                      : 'border-danger bg-danger/10 text-danger'
                                }`}
                              >
                                STATUS: {submission.status.toUpperCase()} ({submission.tests_passed}/{submission.tests_total} passed)
                              </div>
                              {submission.review_feedback && (
                                <pre className="p-2 bg-panel border border-borderline text-[11px] text-slate-300 whitespace-pre-wrap">
                                  {submission.review_feedback}
                                </pre>
                              )}
                              {submission.test_results.map((tr, i) => (
                                <div
                                  key={i}
                                  className="p-2 bg-panel border border-borderline flex items-start gap-2 text-[11px]"
                                >
                                  {tr.passed ? (
                                    <CheckCircle2 className="w-3.5 h-3.5 text-neon shrink-0 mt-0.5" />
                                  ) : (
                                    <XCircle className="w-3.5 h-3.5 text-danger shrink-0 mt-0.5" />
                                  )}
                                  <div className="min-w-0">
                                    <div className="text-slate-200">{tr.name}</div>
                                    {tr.error && <div className="text-danger text-[10px] mt-0.5">{tr.error}</div>}
                                  </div>
                                </div>
                              ))}
                            </div>
                          ) : (
                            <div className="space-y-1">
                              {activeAssignment.test_cases.map((tc, i) => (
                                <div key={i} className="px-2 py-1 bg-panel border border-borderline text-[11px] text-slate-400">
                                  [ ] {tc.name}
                                </div>
                              ))}
                            </div>
                          )}
                        </>
                      )}
                    </div>
                  )}

                  {bottomTab === 'sql' && (
                    <div className="space-y-2">
                      <div className="text-[10px] text-slate-400">
                        Tables available: <code className="text-cyanterm">users</code>,{' '}
                        <code className="text-cyanterm">expenses</code>,{' '}
                        <code className="text-cyanterm">api_logs</code> (ephemeral in-memory SQLite authorizer sandbox)
                      </div>
                      <div className="flex gap-2">
                        <textarea
                          value={sqlQuickQuery}
                          onChange={(e) => setSqlQuickQuery(e.target.value)}
                          rows={2}
                          className="flex-1 bg-panel border border-borderline p-2 text-[11px] text-emerald-300 focus:border-neon focus:outline-none"
                        />
                        <button
                          type="button"
                          onClick={handleRunQuickSql}
                          className="px-3 bg-neon text-void text-[10px] font-bold brutal-btn hover:bg-phosphor"
                        >
                          RUN SQL
                        </button>
                      </div>
                      {sqlResult?.stderr && (
                        <pre className="p-2 border border-danger/60 bg-danger/10 text-danger text-[11px]">
                          {sqlResult.stderr}
                        </pre>
                      )}
                      {sqlResult?.columns && sqlResult.rows && (
                        <SqlTable columns={sqlResult.columns} rows={sqlResult.rows} />
                      )}
                    </div>
                  )}

                  {bottomTab === 'preview' && (
                    <iframe
                      title="DevPath Sandboxed Project Preview"
                      sandbox="allow-scripts"
                      srcDoc={previewHtml}
                      className="w-full h-full min-h-[150px] bg-void border border-borderline"
                    />
                  )}

                  {bottomTab === 'debug' && (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-[11px]">
                      <div className="p-2.5 bg-panel border border-borderline space-y-2">
                        <div className="text-neon font-bold text-[10px] uppercase">STDIN PAYLOAD (FOR RUN)</div>
                        <textarea
                          value={stdinText}
                          onChange={(e) => setStdinText(e.target.value)}
                          rows={3}
                          placeholder="Optional standard input passed to sandbox..."
                          className="w-full bg-void border border-borderline p-2 text-[11px] text-slate-200 focus:border-neon focus:outline-none"
                        />
                      </div>
                      <div className="p-2.5 bg-panel border border-borderline space-y-2">
                        <div className="text-cyanterm font-bold text-[10px] uppercase">
                          BREAKPOINT MARKERS ({breakpoints.length})
                        </div>
                        <p className="text-[10px] text-slate-400">
                          Click any line number in the editor gutter to toggle inspection markers. Live interactive step debugging (`pdb`/`node --inspect`) requires Docker sandbox mode.
                        </p>
                        {breakpoints.length > 0 && (
                          <div className="flex flex-wrap gap-1">
                            {breakpoints.map((ln) => (
                              <span key={ln} className="px-1.5 py-0.5 bg-danger/20 border border-danger text-danger text-[10px]">
                                Line {ln}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </>
          )}
        </div>

        {/* Right AI Mentor Panel */}
        {showMentor && (
          <>
            <div
              onMouseDown={startResize('x', mentorWidth, setMentorWidth, 260, 520, true)}
              className="hidden lg:block w-1 cursor-col-resize bg-void hover:bg-neon/50 transition-colors shrink-0"
            />
            <aside
              style={{ width: mentorWidth }}
              className="hidden lg:flex flex-col shrink-0 border-l border-borderline overflow-hidden"
            >
              <MentorPanel
                compact
                topicSlug={activeTopicSlug || activeAssignment?.topic_slug || null}
                assignmentSlug={activeAssignment?.slug || null}
                selectedCode={selectedCode || activeFile?.content.slice(0, 1200) || ''}
                errorContext={errorContextForMentor}
              />
            </aside>
          </>
        )}
      </div>
    </div>
  );
}

function SqlTable({ columns, rows }: { columns: string[]; rows: Record<string, unknown>[] }) {
  return (
    <div className="overflow-x-auto border border-borderline">
      <table className="w-full text-[11px] border-collapse">
        <thead className="bg-elevated text-neon">
          <tr>
            {columns.map((col) => (
              <th key={col} className="px-2.5 py-1.5 text-left border-b border-borderline font-semibold">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.length === 0 ? (
            <tr>
              <td colSpan={columns.length} className="px-2.5 py-2 text-slate-500">
                (0 rows returned)
              </td>
            </tr>
          ) : (
            rows.map((row, idx) => (
              <tr key={idx} className="border-b border-borderline/50 last:border-b-0 hover:bg-panel/60">
                {columns.map((col) => (
                  <td key={col} className="px-2.5 py-1 text-slate-300">
                    {String(row[col] ?? 'NULL')}
                  </td>
                ))}
              </tr>
            ))
          )}
        </tbody>
      </table>
    </div>
  );
}
