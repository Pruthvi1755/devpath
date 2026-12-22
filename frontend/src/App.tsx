import { useCallback, useEffect, useState } from 'react';
import {
  Bot,
  Code2,
  Database,
  Flame,
  FolderGit2,
  GitBranch,
  LayoutDashboard,
  LogOut,
  Map,
  Monitor,
} from 'lucide-react';
import { api, clearStoredTokens, getStoredToken } from './api/client';
import { AssignmentsView } from './components/assignments/AssignmentsView';
import { CmsView } from './components/cms/CmsView';
import { DashboardView } from './components/dashboard/DashboardView';
import { GitHubView } from './components/github/GitHubView';
import { IdeView } from './components/ide/IdeView';
import { MentorPanel } from './components/ide/MentorPanel';
import { AuthScreen } from './components/layout/AuthScreen';
import { RoadmapView } from './components/roadmap/RoadmapView';
import { TopicDetailPanel } from './components/roadmap/TopicDetailPanel';
import type { Assignment, DashboardData, RoadmapNode, User, ViewMode } from './types';

interface PendingIdeFile {
  filename?: string;
  language?: string;
  content?: string;
  topicSlug?: string;
  assignmentSlug?: string;
}

export default function App() {
  const [user, setUser] = useState<User | null>(null);
  const [booting, setBooting] = useState(true);
  const [view, setView] = useState<ViewMode>(() => {
    if (window.location.pathname.includes('/github/callback') || new URLSearchParams(window.location.search).has('code')) {
      return 'github';
    }
    return 'dashboard';
  });
  const [crtEnabled, setCrtEnabled] = useState(true);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [roadmap, setRoadmap] = useState<RoadmapNode[]>([]);
  const [openTopicSlug, setOpenTopicSlug] = useState<string | null>(null);
  const [assignmentFocusSlug, setAssignmentFocusSlug] = useState<string | null>(null);
  const [pendingIdeFile, setPendingIdeFile] = useState<PendingIdeFile | null>(null);
  const [mentorDrawerOpen, setMentorDrawerOpen] = useState(false);
  const [mentorTopicSlug, setMentorTopicSlug] = useState<string | null>(null);

  const loadCoreData = useCallback(async () => {
    try {
      const [me, dash, map] = await Promise.all([api.me(), api.dashboard(), api.roadmap()]);
      setUser(me);
      setDashboard(dash);
      setRoadmap(map);
    } catch {
      clearStoredTokens();
      setUser(null);
    }
  }, []);

  useEffect(() => {
    if (!getStoredToken()) {
      setBooting(false);
      return;
    }
    loadCoreData().finally(() => setBooting(false));
  }, [loadCoreData]);

  useEffect(() => {
    const root = document.documentElement;
    if (crtEnabled) root.classList.add('crt-enabled');
    else root.classList.remove('crt-enabled');
  }, [crtEnabled]);

  function handleLogout() {
    clearStoredTokens();
    setUser(null);
    setDashboard(null);
    setRoadmap([]);
    setOpenTopicSlug(null);
  }

  function handleOpenAssignmentInIde(a: Assignment) {
    const firstEntry = Object.entries(a.starter_files)[0];
    if (firstEntry) {
      setPendingIdeFile({
        filename: `${a.github_dir}/${firstEntry[0]}`,
        language: a.language,
        content: firstEntry[1],
        topicSlug: a.topic_slug,
        assignmentSlug: a.slug,
      });
    } else {
      setPendingIdeFile({
        topicSlug: a.topic_slug,
        assignmentSlug: a.slug,
      });
    }
    setAssignmentFocusSlug(a.slug);
    setMentorTopicSlug(a.topic_slug);
    setView('ide');
  }

  if (booting) {
    return (
      <div className="min-h-screen bg-void flex items-center justify-center font-mono text-neon text-xs">
        &gt; BOOTING DEVPATH OS<span className="cursor-blink ml-1">█</span>
      </div>
    );
  }

  if (!user) {
    return (
      <AuthScreen
        onAuthenticated={(u) => {
          setUser(u);
          loadCoreData();
        }}
      />
    );
  }

  const navItems: { id: ViewMode; label: string; icon: React.ReactNode }[] = [
    { id: 'dashboard', label: 'DASHBOARD', icon: <LayoutDashboard className="w-3.5 h-3.5" /> },
    { id: 'roadmap', label: 'ROADMAP', icon: <Map className="w-3.5 h-3.5" /> },
    { id: 'ide', label: 'IDE', icon: <Code2 className="w-3.5 h-3.5" /> },
    { id: 'assignments', label: 'PROJECTS', icon: <FolderGit2 className="w-3.5 h-3.5" /> },
    { id: 'github', label: 'GITHUB', icon: <GitBranch className="w-3.5 h-3.5" /> },
    { id: 'cms', label: 'CMS', icon: <Database className="w-3.5 h-3.5" /> },
  ];

  return (
    <div className="min-h-screen bg-canvas text-slate-200 flex flex-col">
      {/* Top Navigation Bar */}
      <header className="h-14 bg-void border-b border-borderline px-3 lg:px-4 flex items-center justify-between gap-2 sticky top-0 z-40 shrink-0">
        <div className="flex items-center gap-3 min-w-0">
          <button
            type="button"
            onClick={() => setView('dashboard')}
            className="flex items-center gap-2 shrink-0 group"
          >
            <span className="inline-block w-2.5 h-2.5 bg-neon shadow-[0_0_8px_rgba(57,255,20,0.6)]" />
            <span className="font-pixel text-lg text-slate-100 group-hover:text-neon tracking-wider">
              DEVPATH<span className="text-neon">//OS</span>
            </span>
          </button>

          <nav className="flex items-center gap-1 overflow-x-auto">
            {navItems.map((item) => {
              const active = view === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setView(item.id)}
                  className={`px-2.5 py-1.5 text-[10px] tracking-wider flex items-center gap-1.5 border transition-colors whitespace-nowrap ${
                    active
                      ? 'border-neon bg-neon/15 text-neon font-bold'
                      : 'border-transparent text-slate-400 hover:text-slate-100 hover:border-borderline'
                  }`}
                >
                  {item.icon}
                  <span className="hidden md:inline">{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        <div className="flex items-center gap-2 shrink-0">
          {/* Live Telemetry Pill */}
          <div className="hidden xl:flex items-center gap-3 px-2.5 py-1 bg-panel border border-borderline text-[10px]">
            <span className="text-neon font-bold">{user.rank.toUpperCase()}</span>
            <span className="text-slate-400">{user.xp} XP</span>
            <span className="text-amberterm flex items-center gap-1">
              <Flame className="w-3 h-3" /> {user.streak_days}d
            </span>
          </div>

          <button
            type="button"
            onClick={() => setMentorDrawerOpen((v) => !v)}
            title="Toggle AI Socratic Mentor Drawer"
            className={`px-2 py-1.5 text-[10px] border flex items-center gap-1 brutal-btn ${
              mentorDrawerOpen
                ? 'border-neon bg-neon text-void font-bold'
                : 'border-borderline bg-panel text-neon hover:border-neon'
            }`}
          >
            <Bot className="w-3.5 h-3.5" />
            <span className="hidden sm:inline">MENTOR</span>
          </button>

          <button
            type="button"
            onClick={() => setCrtEnabled((v) => !v)}
            title="Toggle subtle CRT scanlines"
            className={`p-1.5 border ${
              crtEnabled ? 'border-neon/60 text-neon bg-panel' : 'border-borderline text-slate-500 bg-panel'
            }`}
          >
            <Monitor className="w-3.5 h-3.5" />
          </button>

          <button
            type="button"
            onClick={handleLogout}
            title={`Logout (@${user.username})`}
            className="p-1.5 border border-borderline bg-panel text-slate-400 hover:text-danger hover:border-danger"
          >
            <LogOut className="w-3.5 h-3.5" />
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 min-h-0">
        {view === 'dashboard' && dashboard && (
          <DashboardView
            data={dashboard}
            onOpenTopic={(slug) => setOpenTopicSlug(slug)}
            onNavigate={(v) => setView(v)}
          />
        )}
        {view === 'dashboard' && !dashboard && (
          <div className="p-6 text-xs text-neon animate-pulse">&gt; Loading operator telemetry...</div>
        )}
        {view === 'roadmap' && (
          <RoadmapView topics={roadmap} onSelectTopic={(slug) => setOpenTopicSlug(slug)} />
        )}
        {view === 'ide' && (
          <IdeView
            pendingFile={pendingIdeFile}
            onPendingFileConsumed={() => setPendingIdeFile(null)}
            activeTopicSlug={mentorTopicSlug}
            activeAssignmentSlug={assignmentFocusSlug}
            onAssignmentPassed={loadCoreData}
          />
        )}
        {view === 'assignments' && (
          <AssignmentsView
            initialSlug={assignmentFocusSlug}
            onOpenInIde={handleOpenAssignmentInIde}
            onOpenTopic={(slug) => setOpenTopicSlug(slug)}
            onProgressChanged={loadCoreData}
          />
        )}
        {view === 'github' && <GitHubView onProgressChanged={loadCoreData} />}
        {view === 'cms' && <CmsView onCurriculumChanged={loadCoreData} />}
      </main>

      {/* Topic Learning Panel Overlay */}
      {openTopicSlug && (
        <TopicDetailPanel
          slug={openTopicSlug}
          onClose={() => setOpenTopicSlug(null)}
          onSelectTopic={(s) => setOpenTopicSlug(s)}
          onOpenInIde={(opts) => {
            setPendingIdeFile(opts);
            setMentorTopicSlug(opts.topicSlug || openTopicSlug);
            setOpenTopicSlug(null);
            setView('ide');
          }}
          onOpenAssignments={(aSlug) => {
            setAssignmentFocusSlug(aSlug || null);
            setOpenTopicSlug(null);
            setView('assignments');
          }}
          onAskMentor={(tSlug) => {
            setMentorTopicSlug(tSlug);
            setMentorDrawerOpen(true);
          }}
          onProgressChanged={loadCoreData}
        />
      )}

      {/* Global Floating AI Mentor Drawer */}
      {mentorDrawerOpen && (
        <div className="fixed bottom-3 right-3 z-50 w-[calc(100vw-24px)] max-w-md h-[520px] max-h-[80vh] shadow-[6px_6px_0_#000] border-2 border-neon/70 flex flex-col bg-panel">
          <MentorPanel
            compact
            topicSlug={mentorTopicSlug || openTopicSlug}
            assignmentSlug={assignmentFocusSlug}
            onClose={() => setMentorDrawerOpen(false)}
          />
        </div>
      )}
    </div>
  );
}
