import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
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
  type ReactFlowInstance,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { CheckCircle2, Lock, Maximize2, Navigation, Play, Zap } from 'lucide-react';
import type { RoadmapNode } from '../../types';

type SkillNodeData = {
  topic: RoadmapNode;
};

const NODE_WIDTH = 272;

function SkillTreeNode({ data }: NodeProps<Node<SkillNodeData>>) {
  const { topic } = data;
  const statusStyles: Record<RoadmapNode['status'], string> = {
    completed: 'border-neon bg-[#0c1d13] shadow-[0_0_12px_rgba(57,255,20,0.22)]',
    in_progress: 'border-cyanterm bg-[#0d1c29] shadow-[0_0_10px_rgba(56,189,248,0.2)]',
    available: 'border-slate-300/80 bg-[#121820] hover:border-neon',
    locked: 'border-borderline bg-[#0d1218] hover:border-slate-400',
  };

  const statusText: Record<RoadmapNode['status'], string> = {
    completed: 'text-neon',
    in_progress: 'text-cyanterm',
    available: 'text-amberterm',
    locked: 'text-slate-500',
  };

  const barColor: Record<RoadmapNode['status'], string> = {
    completed: 'bg-neon',
    in_progress: 'bg-cyanterm',
    available: 'bg-amberterm/70',
    locked: 'bg-slate-600',
  };

  return (
    <div
      style={{ width: NODE_WIDTH }}
      className={`font-mono text-left p-3.5 border-2 transition-colors cursor-pointer select-none ${statusStyles[topic.status]}`}
    >
      <Handle
        type="target"
        position={Position.Top}
        className="!bg-neon !w-2.5 !h-2.5 !border-2 !border-void !-top-[6px]"
      />

      {/* Top metadata row */}
      <div className="flex items-center justify-between gap-2 mb-1.5">
        <span className="text-[10px] font-semibold uppercase tracking-wider px-1.5 py-0.5 bg-void border border-borderline text-slate-300">
          #{String(topic.order_index).padStart(2, '0')} · {topic.difficulty}
        </span>
        <span className={`flex items-center gap-1 text-[10px] font-bold uppercase ${statusText[topic.status]}`}>
          {topic.status === 'completed' && <CheckCircle2 className="w-3.5 h-3.5 shrink-0" />}
          {topic.status === 'in_progress' && <Play className="w-3.5 h-3.5 shrink-0" />}
          {topic.status === 'available' && <Zap className="w-3.5 h-3.5 shrink-0" />}
          {topic.status === 'locked' && <Lock className="w-3.5 h-3.5 shrink-0" />}
          {topic.status.replace('_', ' ')}
        </span>
      </div>

      {/* Crisp JetBrains Mono title for high readability */}
      <div className="font-mono font-bold text-[13px] leading-snug text-slate-100 mb-1">
        {topic.title}
      </div>

      {/* Category & estimate */}
      <div className="flex flex-wrap items-center gap-1 text-[10px] text-slate-400 mb-2">
        <span className="truncate">P{topic.phase_number} · ~{topic.estimated_hours}h</span>
        {topic.is_parallel && (
          <span className="px-1 py-0.2 bg-cyanterm/15 border border-cyanterm/60 text-cyanterm text-[9px] font-bold">
            PARALLEL
          </span>
        )}
        {topic.is_optional && (
          <span className="px-1 py-0.2 bg-amberterm/15 border border-amberterm/60 text-amberterm text-[9px] font-bold">
            OPTIONAL
          </span>
        )}
      </div>

      {/* Progress bar */}
      <div className="h-2 bg-void border border-borderline overflow-hidden mb-1.5">
        <div
          className={`h-full transition-all ${barColor[topic.status]}`}
          style={{ width: `${Math.max(topic.mastery_pct, topic.status === 'completed' ? 100 : 0)}%` }}
        />
      </div>

      {/* Progress footer */}
      <div className="flex items-center justify-between text-[10.5px] text-slate-400 tabular-nums">
        <span>
          {topic.subtopics_done}/{topic.subtopics_total} subs
          {topic.verified_subtopics > 0 && ` (${topic.verified_subtopics}✓)`}
          {topic.assignments_total > 0 && ` · ${topic.assignments_passed}/${topic.assignments_total} proj`}
        </span>
        <span className={`font-bold ${topic.status === 'completed' ? 'text-neon' : 'text-slate-200'}`}>
          {Math.round(topic.mastery_pct)}%
        </span>
      </div>

      <Handle
        type="source"
        position={Position.Bottom}
        className="!bg-neon !w-2.5 !h-2.5 !border-2 !border-void !-bottom-[6px]"
      />
    </div>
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
  const rfRef = useRef<ReactFlowInstance<Node<SkillNodeData>, Edge> | null>(null);
  const hasAutoFitted = useRef(false);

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
        data: { topic },
        style: { opacity: filteredSlugs.has(topic.slug) ? 1 : 0.22 },
      })),
    [topics, filteredSlugs],
  );

  const edges: Edge[] = useMemo(() => {
    const bySlug = new Map(topics.map((t) => [t.slug, t]));
    const result: Edge[] = [];
    for (const topic of topics) {
      for (const prereq of topic.prerequisites) {
        if (!bySlug.has(prereq)) continue;
        const sourceDone = bySlug.get(prereq)?.status === 'completed';
        const highlighted = filteredSlugs.has(prereq) || filteredSlugs.has(topic.slug);
        result.push({
          id: `${prereq}->${topic.slug}`,
          source: prereq,
          target: topic.slug,
          type: 'smoothstep',
          animated: sourceDone && topic.status !== 'completed',
          style: {
            stroke: sourceDone ? '#39ff14' : '#475569',
            strokeWidth: sourceDone ? 2.25 : 1.75,
            opacity: highlighted ? 1 : 0.18,
          },
          markerEnd: {
            type: MarkerType.ArrowClosed,
            width: 16,
            height: 16,
            color: sourceDone ? '#39ff14' : '#64748b',
          },
        });
      }
    }
    return result;
  }, [topics, filteredSlugs]);

  // Fit the opening branching tiers cleanly at readable scale on initial load
  const focusStartTiers = useCallback(() => {
    const instance = rfRef.current;
    if (!instance || topics.length === 0) return;
    const starterNodes = topics
      .filter((t) => t.order_index <= 6)
      .map((t) => ({ id: t.slug }));
    if (starterNodes.length > 0) {
      instance.fitView({
        nodes: starterNodes,
        padding: 0.12,
        maxZoom: 1.0,
        duration: 280,
      });
    } else {
      instance.fitView({ padding: 0.12, duration: 280 });
    }
  }, [topics]);

  const fitAllNodes = useCallback(() => {
    const instance = rfRef.current;
    if (!instance) return;
    instance.fitView({ padding: 0.08, minZoom: 0.2, maxZoom: 1.0, duration: 300 });
  }, []);

  // Re-fit when switching categories so relevant nodes are centered & readable
  useEffect(() => {
    const instance = rfRef.current;
    if (!instance || topics.length === 0) return;
    if (!hasAutoFitted.current) return;
    if (category === 'ALL') {
      focusStartTiers();
    } else {
      const targetNodes = topics
        .filter((t) => t.category === category)
        .map((t) => ({ id: t.slug }));
      if (targetNodes.length > 0) {
        instance.fitView({ nodes: targetNodes, padding: 0.22, maxZoom: 1.05, duration: 280 });
      }
    }
  }, [category, topics, focusStartTiers]);

  // Automatically adapt viewport on window resize
  useEffect(() => {
    const onResize = () => {
      if (category === 'ALL') focusStartTiers();
    };
    window.addEventListener('resize', onResize);
    return () => window.removeEventListener('resize', onResize);
  }, [category, focusStartTiers]);

  const handleInit = useCallback(
    (instance: ReactFlowInstance<Node<SkillNodeData>, Edge>) => {
      rfRef.current = instance;
      window.requestAnimationFrame(() => {
        hasAutoFitted.current = true;
        focusStartTiers();
      });
    },
    [focusStartTiers],
  );

  const doneCount = topics.filter((t) => t.status === 'completed').length;

  return (
    <div className="h-[calc(100vh-56px)] flex flex-col">
      {/* Compact Header Toolbar */}
      <div className="px-4 py-2 bg-panel border-b border-borderline flex flex-wrap items-center justify-between gap-2 shrink-0">
        <div className="flex flex-wrap items-center gap-3">
          <h2 className="font-pixel text-base text-neon tracking-wide">BACKEND SKILL TREE</h2>
          <span className="font-mono text-[11px] text-slate-400">
            {doneCount}/{topics.length} mastered · Top-to-bottom path · Click any node
          </span>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={focusStartTiers}
            className="px-2 py-1 text-[10px] font-mono border border-cyanterm/60 bg-void text-cyanterm hover:bg-cyanterm hover:text-void flex items-center gap-1 transition-colors"
          >
            <Navigation className="w-3 h-3" /> FOCUS START
          </button>
          <button
            type="button"
            onClick={fitAllNodes}
            className="px-2 py-1 text-[10px] font-mono border border-neon/60 bg-void text-neon hover:bg-neon hover:text-void flex items-center gap-1 transition-colors"
          >
            <Maximize2 className="w-3 h-3" /> FIT ALL
          </button>
        </div>
      </div>

      {/* Category Filter Strip */}
      <div className="px-4 py-1.5 bg-void border-b border-borderline flex items-center gap-1 overflow-x-auto shrink-0">
        {categories.map((cat) => (
          <button
            key={cat}
            type="button"
            onClick={() => setCategory(cat)}
            className={`px-2 py-0.5 text-[10px] font-mono border whitespace-nowrap transition-colors ${
              category === cat
                ? 'border-neon bg-neon text-void font-bold'
                : 'border-borderline bg-panel text-slate-400 hover:text-slate-100 hover:border-slate-500'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Full-Bleed Vertical Branching Canvas */}
      <div className="flex-1 w-full bg-[#090d12] min-h-0">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          nodeTypes={nodeTypes}
          onInit={handleInit}
          onNodeClick={(_event, node) => onSelectTopic(node.id)}
          minZoom={0.2}
          maxZoom={1.5}
          nodesDraggable={false}
          nodesConnectable={false}
          elementsSelectable={false}
          panOnScroll
          zoomOnPinch
          proOptions={{ hideAttribution: true }}
        >
          <Background color="#1a2430" gap={28} size={1} />
          <Controls showInteractive={false} />
          <MiniMap
            pannable
            zoomable
            style={{ backgroundColor: '#0f1621', border: '1px solid #334155' }}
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
