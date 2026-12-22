import { useMemo, useState } from 'react';
import {
  Background,
  Controls,
  Edge,
  Handle,
  MarkerType,
  MiniMap,
  Node,
  NodeProps,
  Position,
  ReactFlow,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { CheckCircle2, Lock, Play, Zap } from 'lucide-react';
import type { RoadmapNode } from '../../types';

type SkillNodeData = {
  topic: RoadmapNode;
  onSelect: (slug: string) => void;
};

function SkillTreeNode({ data }: NodeProps<Node<SkillNodeData>>) {
  const { topic, onSelect } = data;
  const statusStyles: Record<RoadmapNode['status'], string> = {
    completed: 'border-neon bg-[#0d1f14] shadow-[0_0_12px_rgba(57,255,20,0.25)]',
    in_progress: 'border-cyanterm bg-[#0d1a26] shadow-[0_0_10px_rgba(56,189,248,0.2)]',
    available: 'border-slate-400 bg-[#121820] hover:border-neon',
    locked: 'border-borderline bg-[#0b0f14] opacity-75 hover:opacity-100',
  };

  return (
    <button
      type="button"
      onClick={() => onSelect(topic.slug)}
      className={`w-[225px] text-left p-3 border-2 transition-all cursor-pointer ${statusStyles[topic.status]}`}
    >
      <Handle type="target" position={Position.Left} className="!bg-neon !w-2 !h-2 !border-void" />
      <div className="flex items-center justify-between gap-1 mb-1">
        <span className="text-[9px] uppercase tracking-wider px-1.5 py-0.5 bg-void border border-borderline text-slate-400">
          #{String(topic.order_index).padStart(2, '0')} · {topic.difficulty}
        </span>
        {topic.status === 'completed' && <CheckCircle2 className="w-3.5 h-3.5 text-neon shrink-0" />}
        {topic.status === 'in_progress' && <Play className="w-3.5 h-3.5 text-cyanterm shrink-0" />}
        {topic.status === 'available' && <Zap className="w-3.5 h-3.5 text-amberterm shrink-0" />}
        {topic.status === 'locked' && <Lock className="w-3.5 h-3.5 text-slate-500 shrink-0" />}
      </div>

      <div className="font-pixel text-[13px] leading-snug text-slate-100 mb-2">{topic.title}</div>

      <div className="h-1.5 bg-void border border-borderline overflow-hidden mb-1.5">
        <div
          className={`h-full transition-all ${
            topic.status === 'completed' ? 'bg-neon' : topic.status === 'in_progress' ? 'bg-cyanterm' : 'bg-slate-600'
          }`}
          style={{ width: `${topic.mastery_pct}%` }}
        />
      </div>

      <div className="flex items-center justify-between text-[10px] text-slate-400">
        <span>
          {topic.subtopics_done}/{topic.subtopics_total} subs
          {topic.assignments_total > 0 && ` · ${topic.assignments_passed}/${topic.assignments_total} proj`}
        </span>
        <span className={topic.status === 'completed' ? 'text-neon font-bold' : 'text-slate-300'}>
          {Math.round(topic.mastery_pct)}%
        </span>
      </div>
      <Handle type="source" position={Position.Right} className="!bg-neon !w-2 !h-2 !border-void" />
    </button>
  );
}

const nodeTypes = { skillNode: SkillTreeNode };

export function RoadmapView({
  topics,
  onSelectTopic,
}: {
  topics: RoadmapNode[];
  onSelectTopic: (slug: string) => void;
}) {
  const [category, setCategory] = useState<string>('ALL');

  const categories = useMemo(
    () => ['ALL', ...Array.from(new Set(topics.map((t) => t.category)))],
    [topics],
  );

  const filteredSlugs = useMemo(() => {
    if (category === 'ALL') return new Set(topics.map((t) => t.slug));
    return new Set(topics.filter((t) => t.category === category).map((t) => t.slug));
  }, [topics, category]);

  const nodes: Node<SkillNodeData>[] = useMemo(
    () =>
      topics.map((topic) => ({
        id: topic.slug,
        type: 'skillNode',
        position: { x: topic.pos_x, y: topic.pos_y },
        data: { topic, onSelect: onSelectTopic },
        style: { opacity: filteredSlugs.has(topic.slug) ? 1 : 0.25 },
      })),
    [topics, filteredSlugs, onSelectTopic],
  );

  const edges: Edge[] = useMemo(() => {
    const bySlug = new Map(topics.map((t) => [t.slug, t]));
    const result: Edge[] = [];
    for (const topic of topics) {
      for (const prereq of topic.prerequisites) {
        if (!bySlug.has(prereq)) continue;
        const sourceDone = bySlug.get(prereq)?.status === 'completed';
        result.push({
          id: `${prereq}->${topic.slug}`,
          source: prereq,
          target: topic.slug,
          animated: sourceDone && topic.status !== 'completed',
          style: {
            stroke: sourceDone ? '#39ff14' : '#334155',
            strokeWidth: sourceDone ? 2 : 1.5,
          },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            color: sourceDone ? '#39ff14' : '#475569',
          },
        });
      }
    }
    return result;
  }, [topics]);

  const doneCount = topics.filter((t) => t.status === 'completed').length;

  return (
    <div className="h-[calc(100vh-88px)] flex flex-col">
      <div className="px-4 py-2.5 bg-panel border-b border-borderline flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-3">
          <h2 className="font-pixel text-base text-neon">INTERACTIVE SKILL TREE</h2>
          <span className="text-[11px] text-slate-400">
            {doneCount}/{topics.length} mastered · Click any node to open full syllabus
          </span>
        </div>
        <div className="flex flex-wrap gap-1">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setCategory(cat)}
              className={`px-2 py-1 text-[10px] border transition-colors ${
                category === cat
                  ? 'border-neon bg-neon text-void font-bold'
                  : 'border-borderline bg-void text-slate-400 hover:text-slate-100'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>
      </div>

      <div className="flex-1 w-full bg-[#090d12]">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          fitView
          fitViewOptions={{ padding: 0.15 }}
          minZoom={0.25}
          maxZoom={1.5}
          proOptions={{ hideAttribution: true }}
        >
          <Background color="#1a2430" gap={28} size={1} />
          <Controls />
          <MiniMap
            style={{ backgroundColor: '#111827', border: '1px solid #334155' }}
            nodeColor={(n) => {
              const status = (n.data as SkillNodeData)?.topic?.status;
              if (status === 'completed') return '#39ff14';
              if (status === 'in_progress') return '#38bdf8';
              if (status === 'available') return '#f59e0b';
              return '#64748b';
            }}
            maskColor="rgba(8, 11, 15, 0.55)"
          />
        </ReactFlow>
      </div>
    </div>
  );
}
