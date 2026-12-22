import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Database,
  RefreshCw,
  ShieldCheck,
  Upload,
} from 'lucide-react';
import { api } from '../../api/client';
import type { CmsCoverageReport } from '../../types';

export function CmsView({ onCurriculumChanged }: { onCurriculumChanged: () => void }) {
  const [report, setReport] = useState<CmsCoverageReport | null>(null);
  const [selectedSlug, setSelectedSlug] = useState<string>('');
  const [chapterDetail, setChapterDetail] = useState<Awaited<ReturnType<typeof api.cmsChapter>> | null>(null);
  const [importText, setImportText] = useState('');
  const [banner, setBanner] = useState<{ kind: 'ok' | 'err'; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  async function loadCoverage() {
    try {
      const data = await api.cmsCoverage();
      setReport(data);
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Failed to load coverage' });
    }
  }

  useEffect(() => {
    loadCoverage();
  }, []);

  useEffect(() => {
    if (!selectedSlug) return;
    api
      .cmsChapter(selectedSlug)
      .then(setChapterDetail)
      .catch(() => setChapterDetail(null));
  }, [selectedSlug]);

  async function handleValidate() {
    setBusy(true);
    try {
      const res = await api.cmsValidate();
      setBanner({
        kind: res.valid ? 'ok' : 'err',
        text: res.valid
          ? 'Curriculum validation passed: 0 warnings, 0 placeholders.'
          : `Validation found ${res.warnings_count} item(s) with missing sections.`,
      });
      await loadCoverage();
    } finally {
      setBusy(false);
    }
  }

  async function handleToggleChapterStatus() {
    if (!chapterDetail) return;
    const next = chapterDetail.publication_status === 'published' ? 'draft' : 'published';
    await api.cmsUpdateChapter(chapterDetail.slug, { publication_status: next });
    setChapterDetail({ ...chapterDetail, publication_status: next });
    await loadCoverage();
    onCurriculumChanged();
  }

  async function handleToggleSubtopicStatus(subKey: string, current: 'draft' | 'published') {
    if (!chapterDetail) return;
    const next = current === 'published' ? 'draft' : 'published';
    await api.cmsUpdateSubtopic(chapterDetail.slug, subKey, { publication_status: next });
    setChapterDetail({
      ...chapterDetail,
      subtopics: chapterDetail.subtopics.map((s) => (s.key === subKey ? { ...s, publication_status: next } : s)),
    });
    await loadCoverage();
  }

  async function handleImport() {
    setBusy(true);
    setBanner(null);
    try {
      const parsed = JSON.parse(importText) as Record<string, unknown>;
      const res = await api.cmsImport(parsed);
      setBanner({
        kind: 'ok',
        text: `Imported: +${res.chapters_created} ch (${res.chapters_updated} updated), +${res.lessons_created} lessons (${res.lessons_updated} updated). Warnings: ${res.warnings_count}.`,
      });
      setImportText('');
      await loadCoverage();
      onCurriculumChanged();
    } catch (err) {
      setBanner({ kind: 'err', text: err instanceof Error ? err.message : 'Invalid JSON import' });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="p-4 lg:p-6 max-w-[1440px] mx-auto space-y-5">
      <div className="brutal-card p-4 border-l-4 border-l-neon flex flex-wrap items-center justify-between gap-3">
        <div>
          <div className="text-[10px] uppercase tracking-widest text-neon">// CURRICULUM CONTENT ENGINE</div>
          <h1 className="font-pixel text-2xl text-slate-100">CMS & COVERAGE TRACKER</h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Structured lessons stored in <code>backend/curriculum/phases/*.json</code>. Updates preserve all user progress.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            type="button"
            disabled={busy}
            onClick={handleValidate}
            className="px-3 py-1.5 bg-void border border-cyanterm/60 text-cyanterm hover:bg-cyanterm hover:text-void text-xs font-bold flex items-center gap-1.5"
          >
            <ShieldCheck className="w-3.5 h-3.5" /> VALIDATE
          </button>
          <button
            type="button"
            onClick={loadCoverage}
            className="px-3 py-1.5 bg-void border border-borderline hover:border-neon text-xs flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" /> REFRESH
          </button>
        </div>
      </div>

      {banner && (
        <div
          className={`p-3 border text-xs ${
            banner.kind === 'ok'
              ? 'border-neon/60 bg-neon/10 text-neon'
              : 'border-danger/60 bg-danger/10 text-danger'
          }`}
        >
          {banner.text}
        </div>
      )}

      {report && (
        <>
          {/* Summary KPI Grid */}
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-2.5 text-xs">
            {[
              ['PHASES / CH', `${report.summary.phases_total} / ${report.summary.chapters_total}`, 'text-neon'],
              ['SUBTOPICS', `${report.summary.subtopics_total}`, 'text-slate-100'],
              ['NOTES', `${report.summary.notes_coverage_pct}%`, 'text-cyanterm'],
              ['EXERCISES', `${report.summary.exercises_coverage_pct}%`, 'text-phosphor'],
              ['DOCS / VID', `${report.summary.docs_coverage_pct}% / ${report.summary.videos_coverage_pct}%`, 'text-amberterm'],
              ['WARNINGS', `${report.summary.warnings_count}`, report.summary.warnings_count === 0 ? 'text-neon' : 'text-danger'],
            ].map(([lbl, val, cls]) => (
              <div key={lbl} className="brutal-card p-3">
                <div className="text-[9px] text-slate-400">{lbl}</div>
                <div className={`font-mono font-bold text-lg mt-0.5 tabular-nums ${cls}`}>{val}</div>
              </div>
            ))}
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4">
            {/* Phase/Chapter List */}
            <div className="lg:col-span-6 brutal-card p-4 max-h-[540px] overflow-y-auto space-y-3">
              <h2 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
                <Database className="w-4 h-4 text-neon" /> 12-PHASE CURRICULUM COVERAGE
              </h2>
              {report.phases.map((p) => (
                <div key={p.phase_number} className="border border-borderline bg-void p-2.5 space-y-1.5">
                  <div className="flex justify-between text-xs font-bold text-neon">
                    <span>
                      Phase {p.phase_number}: {p.phase_title}
                    </span>
                    <span className="text-slate-400 font-normal">{p.subtopics_total} subs</span>
                  </div>
                  <div className="space-y-1">
                    {p.chapters.map((ch) => (
                      <button
                        key={ch.slug}
                        type="button"
                        onClick={() => setSelectedSlug(ch.slug)}
                        className={`w-full text-left px-2 py-1.5 text-[11px] border flex items-center justify-between gap-2 ${
                          selectedSlug === ch.slug
                            ? 'border-neon bg-neon/10 text-slate-100'
                            : 'border-borderline/60 bg-panel text-slate-300 hover:border-slate-500'
                        }`}
                      >
                        <span className="truncate">
                          #{String(ch.order_index).padStart(2, '0')} {ch.title}
                          {ch.is_parallel && <span className="ml-1.5 text-[9px] text-cyanterm">[PARALLEL]</span>}
                          {ch.is_optional && <span className="ml-1.5 text-[9px] text-amberterm">[OPT]</span>}
                        </span>
                        <span className="text-[10px] text-slate-400 shrink-0 tabular-nums">
                          {ch.notes_complete}/{ch.subtopics_total} · {ch.publication_status}
                          {ch.warnings_count > 0 && <AlertTriangle className="inline w-3 h-3 text-amberterm ml-1" />}
                        </span>
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Right: Chapter Inspector + Bulk Import */}
            <div className="lg:col-span-6 space-y-4">
              <div className="brutal-card p-4 space-y-2.5 max-h-[310px] overflow-y-auto">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h2 className="font-pixel text-sm text-cyanterm">
                    {chapterDetail ? chapterDetail.title : 'CHAPTER INSPECTOR'}
                  </h2>
                  {chapterDetail && (
                    <button
                      type="button"
                      onClick={handleToggleChapterStatus}
                      className="px-2 py-0.5 text-[10px] border border-neon text-neon uppercase"
                    >
                      {chapterDetail.publication_status} → TOGGLE
                    </button>
                  )}
                </div>
                {!chapterDetail ? (
                  <p className="text-xs text-slate-500">Select any chapter on the left to inspect subtopics & publication status.</p>
                ) : (
                  <div className="space-y-1">
                    {chapterDetail.subtopics.map((s) => (
                      <div key={s.key} className="px-2.5 py-1.5 bg-void border border-borderline flex items-center justify-between gap-2 text-[11px]">
                        <div className="min-w-0">
                          <div className="text-slate-200 truncate">{s.title}</div>
                          <div className="text-[9px] text-slate-500">
                            {s.cells_count} cells · {s.exercises_count} ex · {s.resources_count} res
                          </div>
                        </div>
                        <button
                          type="button"
                          onClick={() => handleToggleSubtopicStatus(s.key, s.publication_status)}
                          className={`px-2 py-0.5 text-[9px] uppercase border shrink-0 ${
                            s.publication_status === 'published'
                              ? 'border-neon/60 text-neon bg-neon/10'
                              : 'border-amberterm/60 text-amberterm bg-amberterm/10'
                          }`}
                        >
                          {s.publication_status === 'published' ? <CheckCircle2 className="inline w-2.5 h-2.5 mr-0.5" /> : null}
                          {s.publication_status}
                        </button>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="brutal-card p-4 space-y-2.5">
                <h2 className="font-pixel text-sm text-amberterm flex items-center gap-2">
                  <Upload className="w-4 h-4" /> BULK JSON CURRICULUM IMPORT
                </h2>
                <textarea
                  value={importText}
                  onChange={(e) => setImportText(e.target.value)}
                  rows={6}
                  placeholder='{"phase_number": 1, "phase_title": "Custom", "chapters": [ ... ]}'
                  className="w-full p-2.5 bg-void border border-borderline text-[11px] font-mono text-emerald-300 focus:border-neon focus:outline-none"
                />
                <button
                  type="button"
                  disabled={busy || !importText.trim()}
                  onClick={handleImport}
                  className="w-full py-2 bg-neon text-void text-xs font-bold brutal-btn disabled:opacity-50"
                >
                  {busy ? 'IMPORTING...' : 'IMPORT CURRICULUM JSON'}
                </button>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
