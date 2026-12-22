import {
  AlertTriangle,
  ArrowRight,
  Award,
  Calendar,
  Flame,
  RefreshCw,
  Shield,
  Target,
  TrendingUp,
} from 'lucide-react';
import type { DashboardData } from '../../types';
import { StickyNotesBoard } from '../notes/StickyNotesBoard';
import { Heatmap } from '../ui/Heatmap';

interface DashboardViewProps {
  data: DashboardData;
  onOpenTopic: (slug: string) => void;
  onNavigate: (view: 'roadmap' | 'ide' | 'assignments' | 'github') => void;
}

export function DashboardView({ data, onOpenTopic, onNavigate }: DashboardViewProps) {
  const rankProgressPct = data.next_rank
    ? Math.min(100, Math.round((data.xp / Math.max(1, data.next_rank_xp)) * 100))
    : 100;

  return (
    <div className="p-4 lg:p-6 space-y-5 max-w-[1440px] mx-auto">
      {/* Top Banner */}
      <div className="brutal-card p-5 border-l-4 border-l-neon flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <div className="text-[11px] uppercase tracking-widest text-neon mb-1">
            // SYSTEM STATUS :: ONLINE
          </div>
          <h1 className="font-pixel text-2xl sm:text-3xl text-slate-100 tracking-wide">
            RANK: <span className="text-neon">{data.rank.toUpperCase()}</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Level {data.level} · {data.xp} XP earned from demonstrated mastery & verified tests.
          </p>
          <div className="mt-3 max-w-md">
            <div className="flex justify-between text-[10px] text-slate-400 mb-1">
              <span>{data.rank}</span>
              <span>
                {data.next_rank ? `${data.xp} / ${data.next_rank_xp} XP → ${data.next_rank}` : 'MAX RANK'}
              </span>
            </div>
            <div className="h-2.5 bg-void border border-borderline overflow-hidden">
              <div
                className="h-full bg-neon shadow-[0_0_8px_rgba(57,255,20,0.5)] transition-all"
                style={{ width: `${rankProgressPct}%` }}
              />
            </div>
          </div>
        </div>

        {/* Rank ladder pills */}
        <div className="flex flex-wrap gap-1.5">
          {data.ranks.map((r) => {
            const active = r.name === data.rank;
            const reached = data.xp >= r.min_xp;
            return (
              <div
                key={r.name}
                className={`px-2.5 py-1.5 text-[10px] border ${
                  active
                    ? 'border-neon bg-neon/15 text-neon font-bold'
                    : reached
                      ? 'border-neon-dim text-emerald-400 bg-void'
                      : 'border-borderline text-slate-500 bg-void'
                }`}
              >
                {r.name}
              </div>
            );
          })}
        </div>
      </div>

      {/* Stat Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
        <StatCard
          label="ROADMAP COMPLETION"
          value={`${data.overall_completion_pct}%`}
          sub={`${data.topics_completed} / ${data.topics_total} topics mastered`}
          icon={<Target className="w-4 h-4 text-neon" />}
        />
        <StatCard
          label="AVG TOPIC MASTERY"
          value={`${data.average_mastery_pct}%`}
          sub="Checklist + tests + recall"
          icon={<TrendingUp className="w-4 h-4 text-cyanterm" />}
        />
        <StatCard
          label="PROJECTS VERIFIED"
          value={`${data.assignments_passed} / ${data.assignments_total}`}
          sub="Passing sandbox test suite"
          icon={<Shield className="w-4 h-4 text-phosphor" />}
        />
        <StatCard
          label="DAILY STREAK"
          value={`${data.streak_days}d`}
          sub={`Longest: ${data.longest_streak}d`}
          icon={<Flame className="w-4 h-4 text-amberterm" />}
        />
      </div>

      {/* Activity Heatmap */}
      <Heatmap days={data.heatmap} title="LEARNING ACTIVITY HEATMAP" />

      {/* Pinned Sticky Notes */}
      <StickyNotesBoard pinnedOnly compact />

      {/* 3-Column Operational Panels */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Daily Recommended Tasks */}
        <div className="brutal-card p-4 flex flex-col">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
              <Calendar className="w-4 h-4 text-neon" /> DAILY DIRECTIVES
            </h3>
            <button
              onClick={() => onNavigate('roadmap')}
              className="text-[10px] text-neon hover:underline"
            >
              ROADMAP →
            </button>
          </div>
          <div className="space-y-2 flex-1">
            {data.recommended_tasks.map((task, idx) => (
              <button
                key={idx}
                onClick={() => onOpenTopic(task.topic_slug)}
                className="w-full text-left p-2.5 bg-void border border-borderline hover:border-neon/70 transition-colors flex items-center justify-between gap-2"
              >
                <div>
                  <div className="text-[10px] uppercase text-neon">{task.type}</div>
                  <div className="text-xs text-slate-100 font-medium">{task.title}</div>
                  <div className="text-[10px] text-slate-500">{task.detail}</div>
                </div>
                <ArrowRight className="w-3.5 h-3.5 text-slate-500 shrink-0" />
              </button>
            ))}
          </div>
        </div>

        {/* Weak Topics & Revision Tracker */}
        <div className="brutal-card p-4 space-y-4">
          <div>
            <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-2.5">
              <AlertTriangle className="w-4 h-4 text-amberterm" /> WEAK-TOPIC RADAR
            </h3>
            {data.weak_topics.length === 0 ? (
              <p className="text-xs text-slate-500 bg-void border border-borderline p-3">
                No weak topics flagged yet. Start learning and record revision confidence to populate diagnostics.
              </p>
            ) : (
              <div className="space-y-2">
                {data.weak_topics.map((wt) => (
                  <button
                    key={wt.slug}
                    onClick={() => onOpenTopic(wt.slug)}
                    className="w-full text-left p-2.5 bg-void border border-amberterm/40 hover:border-amberterm transition-colors"
                  >
                    <div className="flex justify-between text-xs">
                      <span className="text-slate-100">{wt.title}</span>
                      <span className="text-amberterm font-bold">{wt.mastery_pct}%</span>
                    </div>
                    <div className="text-[10px] text-slate-500 mt-0.5">{wt.reason}</div>
                  </button>
                ))}
              </div>
            )}
          </div>

          <div className="border-t border-borderline pt-3">
            <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2 mb-2">
              <RefreshCw className="w-4 h-4 text-cyanterm" /> REVISION QUEUE ({data.revision_queue.length})
            </h3>
            {data.revision_queue.length === 0 ? (
              <p className="text-xs text-slate-500">All spaced-repetition reviews caught up for today.</p>
            ) : (
              <div className="space-y-1.5">
                {data.revision_queue.slice(0, 4).map((r) => (
                  <button
                    key={r.topic_slug}
                    onClick={() => onOpenTopic(r.topic_slug)}
                    className="w-full text-left px-2.5 py-2 bg-void border border-cyanterm/40 hover:border-cyanterm text-xs flex justify-between"
                  >
                    <span className="text-slate-200 truncate">{r.topic_title}</span>
                    <span className="text-cyanterm text-[10px] shrink-0 ml-2">DUE</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* Weekly Report */}
        <div className="brutal-card p-4">
          <h3 className="font-pixel text-sm text-slate-100 mb-3">
            WEEKLY PROGRESS REPORT
          </h3>
          <div className="text-[10px] text-slate-500 mb-3">
            Week starting <span className="text-slate-300">{data.weekly_report.week_start}</span>
          </div>
          <div className="grid grid-cols-2 gap-2.5 text-xs">
            <div className="bg-void border border-borderline p-3">
              <div className="text-[10px] text-slate-500">XP GAINED</div>
              <div className="text-lg font-bold text-neon mt-0.5">+{data.weekly_report.xp_earned}</div>
            </div>
            <div className="bg-void border border-borderline p-3">
              <div className="text-[10px] text-slate-500">ACTIVE DAYS</div>
              <div className="text-lg font-bold text-slate-100 mt-0.5">{data.weekly_report.active_days}/7</div>
            </div>
            <div className="bg-void border border-borderline p-3">
              <div className="text-[10px] text-slate-500">SUBTOPICS</div>
              <div className="text-lg font-bold text-cyanterm mt-0.5">{data.weekly_report.subtopics_completed}</div>
            </div>
            <div className="bg-void border border-borderline p-3">
              <div className="text-[10px] text-slate-500">TESTS PASSED</div>
              <div className="text-lg font-bold text-phosphor mt-0.5">{data.weekly_report.assignments_passed}</div>
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-borderline flex gap-2">
            <button
              onClick={() => onNavigate('ide')}
              className="flex-1 py-2 bg-neon text-void text-xs font-bold brutal-btn hover:bg-phosphor"
            >
              OPEN IDE
            </button>
            <button
              onClick={() => onNavigate('assignments')}
              className="flex-1 py-2 bg-elevated text-slate-100 text-xs font-bold brutal-btn hover:border-neon"
            >
              PROJECTS
            </button>
          </div>
        </div>
      </div>

      {/* Achievements */}
      <div className="brutal-card p-4">
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-pixel text-sm text-slate-100 flex items-center gap-2">
            <Award className="w-4 h-4 text-neon" /> ACHIEVEMENTS
          </h3>
          <span className="text-[11px] text-slate-400">
            {data.achievements.filter((a) => a.unlocked).length} / {data.achievements.length} unlocked
          </span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5">
          {data.achievements.map((a) => (
            <div
              key={a.slug}
              className={`p-3 border ${
                a.unlocked
                  ? 'border-neon/60 bg-neon/5'
                  : 'border-borderline bg-void opacity-60'
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className={`font-pixel text-sm ${a.unlocked ? 'text-neon' : 'text-slate-400'}`}>
                  {a.title}
                </span>
                <span className="text-[10px] text-amberterm">+{a.xp_bonus}XP</span>
              </div>
              <p className="text-[11px] text-slate-400 mt-1">{a.description}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function StatCard({
  label,
  value,
  sub,
  icon,
}: {
  label: string;
  value: string;
  sub: string;
  icon: React.ReactNode;
}) {
  return (
    <div className="brutal-card p-4">
      <div className="flex items-center justify-between mb-2">
        <span className="text-[10px] tracking-wider text-slate-400">{label}</span>
        {icon}
      </div>
      <div className="font-mono font-bold tabular-nums text-2xl text-slate-100">{value}</div>
      <div className="text-[10px] text-slate-500 mt-0.5">{sub}</div>
    </div>
  );
}
