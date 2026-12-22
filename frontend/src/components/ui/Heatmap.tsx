import type { HeatmapDay } from '../../types';

const LEVEL_COLORS: Record<number, string> = {
  0: 'bg-[#161b22] border-[#1f2937]',
  1: 'bg-[#0e4429] border-[#155e39]',
  2: 'bg-[#006d32] border-[#0a8744]',
  3: 'bg-[#26a641] border-[#2fc44e]',
  4: 'bg-[#39ff14] border-[#6dff51] shadow-[0_0_6px_rgba(57,255,20,0.45)]',
};

interface HeatmapProps {
  days: HeatmapDay[];
  title?: string;
}

export function Heatmap({ days, title = 'LEARNING ACTIVITY HEATMAP' }: HeatmapProps) {
  const weeks: HeatmapDay[][] = [];
  for (let i = 0; i < days.length; i += 7) {
    weeks.push(days.slice(i, i + 7));
  }
  const totalActions = days.reduce((acc, d) => acc + d.count, 0);
  const totalXp = days.reduce((acc, d) => acc + d.xp, 0);

  return (
    <div className="brutal-card p-4">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2">
          <span className="inline-block w-2 h-2 bg-neon" />
          <h3 className="font-pixel text-sm tracking-wider text-slate-100 uppercase">{title}</h3>
        </div>
        <div className="text-[11px] text-slate-400">
          <span className="text-neon font-semibold">{totalActions}</span> verified{' '}
          {totalActions === 1 ? 'action' : 'actions'} ·{' '}
          <span className="text-phosphor font-semibold">{totalXp} XP</span> (last {days.length}d)
        </div>
      </div>

      <div className="overflow-x-auto pb-1">
        <div
          className="grid gap-[4px] min-w-[360px]"
          style={{ gridTemplateColumns: `repeat(${weeks.length}, minmax(12px, 1fr))` }}
        >
          {weeks.map((week, wIdx) => (
            <div key={wIdx} className="grid grid-rows-7 gap-[4px]">
              {week.map((day) => (
                <div
                  key={day.date}
                  title={`${day.date}: ${day.count} action(s), +${day.xp} XP`}
                  className={`h-[14px] w-full border ${LEVEL_COLORS[day.level]} transition-transform hover:scale-110 hover:z-10`}
                />
              ))}
            </div>
          ))}
        </div>
      </div>

      <div className="flex items-center justify-end gap-1.5 mt-2 text-[10px] text-slate-500">
        <span>LESS</span>
        {[0, 1, 2, 3, 4].map((lvl) => (
          <span key={lvl} className={`inline-block w-[10px] h-[10px] border ${LEVEL_COLORS[lvl]}`} />
        ))}
        <span>MORE</span>
      </div>
    </div>
  );
}
