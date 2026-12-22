# DevPath — Personal Software Engineering OS

```
 ██████╗ ███████╗██╗   ██╗██████╗  █████╗ ████████╗██╗  ██╗
 ██╔══██╗██╔════╝██║   ██║██╔══██╗██╔══██╗╚══██╔══╝██║  ██║
 ██║  ██║█████╗  ██║   ██║██████╔╝███████║   ██║   ███████║
 ██║  ██║██╔══╝  ╚██╗ ██╔╝██╔═══╝ ██╔══██║   ██║   ██╔══██║
 ██████╔╝███████╗ ╚████╔╝ ██║     ██║  ██║   ██║   ██║  ██║
 ╚═════╝ ╚══════╝  ╚═══╝  ╚═╝     ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝
```

**DevPath** is a full-stack, Retro Developer Core learning operating system built to transform a beginner into a job-ready **Backend & Software Engineer** through structured skill trees, an Eclipse-inspired browser IDE, isolated Docker code execution, a Socratic AI mentor, progressive projects, and real GitHub sync.

---

## Core Modules

1. **Retro Developer Core UI**
   - Dark GitHub-inspired canvas (`#080b0f`, `#0d1117`, `#121820`) with neon green accents (`#39ff14`).
   - **Pixelify Sans** headings + **JetBrains Mono** code and interface typography.
   - Brutalist borders, offset shadows, togglable subtle CRT scanline overlay, ASCII branding, and contribution heatmaps.
2. **Interactive 22-Topic Skill Tree (`React Flow`)**
   - Directed prerequisite graph with locked/available/in-progress/completed states, category filtering, minimap, zoom/pan controls, and per-node mastery progress bars.
   - Clicking any node opens the full **Topic Learning Panel** with prerequisites, interactive subtopic checklist, detailed engineering notes, runnable code snippets, common mistakes, real-world applications, curated YouTube tutorials, official documentation, practice exercises, linked assignments, completion criteria, spaced-repetition revision questions, and persistent personal notes.
3. **Eclipse-Inspired Built-in IDE (`Monaco Editor`)**
   - Resizable File & Folder Explorer with create/delete, unsynced GitHub dirty indicators, and one-click assignment starter loader.
   - Multiple editor tabs, syntax highlighting & autocomplete, inline stderr error markers, gutter breakpoint markers, and debounced auto-save to the backend DB.
   - Languages: **Python, SQL, JavaScript, HTML, CSS, JSON, Bash, YAML**.
   - Bottom dock: **Output Console**, browser-safe **Integrated Terminal**, **Automated Assignment Tests**, **SQL DB Query Editor** (ephemeral in-memory SQLite authorizer sandbox), **Sandboxed Project Preview** (`<iframe sandbox="allow-scripts">`), and **Debug / stdin Watch**.
4. **AI Engineering Mentor (OpenAI API + Socratic Fallback)**
   - Contextual panel aware of current topic, mastery progress, assignment requirements, selected editor code, runtime/test errors, and conversation history.
   - Seven teaching modes: `explain`, `clarify`, `hint`, `review`, `debug`, `interview`, `quiz`.
   - Enforces a Socratic approach — guides reasoning without handing out full assignment solutions.
5. **10 Progressive Hands-On Projects**
   - Strict automated grading: **no assignment is ever marked complete merely because code was submitted**. XP is awarded only when all test cases pass inside the isolated Docker sandbox.
6. **GitHub Integration (OAuth or Fine-Grained PAT)**
   - Fernet-encrypted token storage on the backend, repository selector, descriptive commit message generator, changed-file staging, commit history viewer, and activity heatmap.
   - **Never generates empty or artificial commits.**
7. **Mastery Progression Engine**
   - Ranks: `Novice → Apprentice → Developer → Software Engineer → Backend Engineer`.
   - Overall completion, topic mastery percentage, daily streak, XP & level, spaced-repetition revision queue, weak-topic radar, daily directives, weekly report, and achievements.

---

## Curriculum (22 Topics)

1. Terminal, Shell Scripting & Linux
2. Git & GitHub Workflows
3. Python Fundamentals & Advanced Python
4. OOP & Design Patterns
5. Data Structures & Algorithms
6. Operating Systems & Computer Networks
7. HTTP, REST & Internet Fundamentals
8. SQL & PostgreSQL
9. FastAPI, Pydantic & SQLAlchemy
10. Authentication & Authorization
11. Software Architecture & Clean Code
12. Testing & Debugging
13. Asynchronous Programming & Concurrency
14. Redis & Caching Strategies
15. Message Queues & Background Workers
16. Application Security
17. Docker & CI/CD Pipelines
18. Cloud Computing & Deployment
19. Logging, Monitoring & Observability
20. System Design & Distributed Systems
21. Production-Grade Projects & Capstone
22. Technical Interview Preparation

## Progressive Projects (10 Assignments)

| # | Project | Topic | XP |
|---|---------|-------|----|
| 01 | CLI File Organizer | `python-core` | +200 |
| 02 | Expense Tracker (OOP Ledger) | `oop-patterns` | +240 |
| 03 | Streaming Log Analyzer | `dsa` | +280 |
| 04 | REST API Service Layer | `fastapi-stack` | +300 |
| 05 | Authentication & RBAC Service | `auth-authz` | +320 |
| 06 | URL Shortener Engine | `sql-postgresql` | +300 |
| 07 | Priority Job Scheduling System | `async-concurrency` | +340 |
| 08 | Redis-Backed Rate Limiter (Algorithms) | `redis-caching` | +350 |
| 09 | Background Task Processing System | `message-queues` | +360 |
| 10 | Production-Grade Booking Platform *(Capstone)* | `production-projects` | +600 |

---

## Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, TypeScript, Tailwind CSS, Vite |
| Roadmap | React Flow (`@xyflow/react`) |
| Code Editor | Monaco Editor (`@monaco-editor/react`) |
| Backend | Python 3.12, FastAPI, Pydantic v2 |
| Database / ORM | PostgreSQL 16 (SQLite supported for local dev/tests), SQLAlchemy 2, Alembic |
| Cache | Redis 7 (graceful fallback when unreachable) |
| Sandbox | Ephemeral Docker containers (`--network none`, `--read-only`, `--cap-drop ALL`, mem/cpu/pid limits) |
| AI Mentor | OpenAI API (kept strictly server-side) |
| GitHub | GitHub OAuth & REST API |
| CI / Deploy | Docker Compose, GitHub Actions |

---

## Quick Start

### Option A: Local Development (Zero External Services)

SQLite is used automatically when `DATABASE_URL` is unset or points to `sqlite:///...`.

```bash
# 1. Backend
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt
DATABASE_URL=sqlite:///./devpath.db uvicorn app.main:app --reload --port 8000

# 2. Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** and create your account. The backend seeds all 22 topics, 10 assignments, and achievements on first boot.

### Option B: Full Stack with Docker Compose (PostgreSQL + Redis + Sandboxes)

```bash
cp .env.example .env
# Edit .env with strong SECRET_KEY / FERNET_KEY and optional API credentials

# Build isolated code-execution sandbox images
docker compose --profile sandbox-build build

# Start PostgreSQL, Redis, FastAPI backend, and Nginx-served React frontend
docker compose up --build
```

Frontend runs at **http://localhost:5173**, API & OpenAPI docs at **http://localhost:8000/docs**.

---

## Features Requiring External Credentials or Infrastructure

DevPath works cleanly out of the box and degrades **safely and transparently** when optional integrations are not configured:

| Feature | Required Config / Infrastructure | Behavior When Unconfigured |
|---------|----------------------------------|----------------------------|
| **Live AI Socratic Mentor** | `OPENAI_API_KEY` (and optional `OPENAI_MODEL`) in `.env` | Uses built-in local Socratic fallback coach and clearly labels responses |
| **Isolated Python / JS / Bash Execution & Auto-Grading** | Running Docker daemon + built `sandbox-python` & `sandbox-node` images | **Fails closed** (`sandbox_unavailable`). Arbitrary code is **never** executed on the host. Submissions stay `pending_verification`. |
| **GitHub OAuth Authorization** | `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET`, `GITHUB_REDIRECT_URI` | Users can still connect with a fine-grained GitHub Personal Access Token (encrypted with Fernet at rest) |
| **PostgreSQL & Redis** | `DATABASE_URL`, `REDIS_URL` (included in `docker-compose.yml`) | Falls back to SQLite and in-memory cache for local dev/testing |

> **Security Note:** Never commit `.env`, API keys, OAuth secrets, or database files. `.gitignore` excludes all secret patterns by default.

---

## Verification & CI Commands

```bash
# Backend lint, migrations, and test suite
cd backend
ruff check app tests
alembic upgrade head
pytest -v

# Frontend strict typecheck & production build
cd frontend
npm run typecheck
npm run build
```

GitHub Actions (`.github/workflows/ci.yml`) runs both backend lint/migrations/tests and frontend typecheck/build on every push and pull request to `main`.

---

## Architecture

```
devpath/
├── backend/
│   ├── alembic/              # Database schema migrations
│   ├── app/
│   │   ├── models/           # SQLAlchemy ORM models (User, Topic, Assignment, Mentor, Workspace)
│   │   ├── routers/          # FastAPI REST routers (/api/v1/*)
│   │   ├── schemas/          # Pydantic request/response validation
│   │   ├── seed/             # 22-topic curriculum, 10 assignments, achievements
│   │   ├── services/         # Sandbox runner, grader, AI mentor, GitHub sync, progression
│   │   └── utils/            # Scrypt password hashing, JWT, Fernet encryption, Redis cache
│   └── tests/                # Pytest integration suite
├── frontend/
│   └── src/
│       ├── api/              # Typed REST client
│       ├── components/
│       │   ├── assignments/  # Progressive projects & submission history
│       │   ├── dashboard/    # Progression HUD, heatmap, radar, weekly report
│       │   ├── github/       # OAuth/PAT connect, diff staging, commit history
│       │   ├── ide/          # Eclipse-inspired Monaco IDE + AI Socratic Mentor
│       │   ├── layout/       # Retro ASCII Auth screen
│       │   ├── roadmap/      # React Flow skill tree + full Topic Learning Panel
│       │   └── ui/           # Contribution Heatmap & MarkdownLite renderer
│       └── types/            # Shared TypeScript interfaces
├── sandbox/                  # Hardened non-root Python & Node sandbox Dockerfiles
└── docker-compose.yml        # Full-stack orchestration
```
