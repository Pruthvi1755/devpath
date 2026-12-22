"""Generates the structured 12-phase DevPath Academy curriculum JSON files.

Stores curriculum outside React in `backend/curriculum/phases/phase_XX_*.json`.
Every chapter and subtopic mirrors the exact 12-phase academy syllabus,
with 11-step Jupyter-style notebook cells, practical exercises, verified
official docs & educator YouTube links, and full revision decks.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

OUT_DIR = Path(__file__).resolve().parent.parent.parent / "curriculum" / "phases"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:80]


def yt_search(channel: str, topic: str) -> str:
    return f"https://www.youtube.com/results?search_query={quote_plus(f'{channel} {topic}')}"


# Verified canonical official documentation & educator mapping per chapter slug
CHAPTER_META: dict[str, dict[str, Any]] = {
    "terminal-shell": {
        "lang": "bash", "doc": ("GNU Bash Reference Manual", "https://www.gnu.org/software/bash/manual/bash.html"),
        "doc2": ("Linux Command Line (TLDP)", "https://tldp.org/LDP/abs/html/"),
        "channel": "freeCodeCamp", "dur": "2h 10m",
        "code": 'printf "Hello, %s\\n" "$USER"\npwd && ls -la | head -n 5',
        "out": "Hello, engineer\n/workspace\ntotal 12\ndrwxr-xr-x 2 engineer engineer 4096 welcome.py",
    },
    "linux": {
        "lang": "bash", "doc": ("Linux Kernel & Man Pages", "https://man7.org/linux/man-pages/"),
        "doc2": ("Ubuntu Server Docs", "https://ubuntu.com/server/docs"),
        "channel": "TechWorld with Nana", "dur": "1h 45m",
        "code": "uname -sr\nid\nps -eo pid,comm | head -n 5",
        "out": "Linux 6.6\nuid=10001(sandbox) gid=10001(sandbox)\n  PID COMMAND\n    1 sh",
    },
    "git": {
        "lang": "bash", "doc": ("Git Official Reference", "https://git-scm.com/docs"),
        "doc2": ("Pro Git Book", "https://git-scm.com/book/en/v2"),
        "channel": "freeCodeCamp", "dur": "1h 08m",
        "code": "git status -s\ngit log -n 3 --oneline",
        "out": "M  app/main.py\n1896686 feat: redesign skill tree as vertical DAG",
    },
    "github": {
        "lang": "bash", "doc": ("GitHub Docs", "https://docs.github.com/en"),
        "doc2": ("GitHub Actions Docs", "https://docs.github.com/en/actions"),
        "channel": "TechWorld with Nana", "dur": "55m",
        "code": "git remote -v\ngit push origin main",
        "out": "origin  https://github.com/user/devpath.git (fetch)\nTo https://github.com/user/devpath.git\n   abc1234..def5678  main -> main",
    },
    "python-fundamentals": {
        "lang": "python", "doc": ("Python 3 Official Tutorial", "https://docs.python.org/3/tutorial/"),
        "doc2": ("Python Built-in Functions", "https://docs.python.org/3/library/functions.html"),
        "channel": "Corey Schafer", "dur": "32m",
        "code": 'skills = ["python", "sql", "fastapi"]\nupper = [s.upper() for s in skills]\nprint(f"Count={len(upper)} -> {upper}")',
        "out": "Count=3 -> ['PYTHON', 'SQL', 'FASTAPI']",
    },
    "intermediate-python": {
        "lang": "python", "doc": ("Python Standard Library", "https://docs.python.org/3/library/"),
        "doc2": ("Python Errors & Exceptions", "https://docs.python.org/3/tutorial/errors.html"),
        "channel": "Corey Schafer", "dur": "28m",
        "code": 'import json\npayload = json.dumps({"service": "devpath", "ok": True})\nprint(payload)',
        "out": '{"service": "devpath", "ok": true}',
    },
    "oop": {
        "lang": "python", "doc": ("Python Classes Tutorial", "https://docs.python.org/3/tutorial/classes.html"),
        "doc2": ("Python Dataclasses", "https://docs.python.org/3/library/dataclasses.html"),
        "channel": "Corey Schafer", "dur": "36m",
        "code": 'from dataclasses import dataclass\n\n@dataclass\nclass Account:\n    owner: str\n    balance: float = 0.0\n\nacc = Account("Ada", 120.5)\nprint(acc)',
        "out": "Account(owner='Ada', balance=120.5)",
    },
    "advanced-python": {
        "lang": "python", "doc": ("Python Typing Docs", "https://docs.python.org/3/library/typing.html"),
        "doc2": ("Python Asyncio Docs", "https://docs.python.org/3/library/asyncio.html"),
        "channel": "ArjanCodes", "dur": "24m",
        "code": 'def count_up(n: int):\n    for i in range(1, n + 1):\n        yield i\n\nprint(list(count_up(4)))',
        "out": "[1, 2, 3, 4]",
    },
    "python-dev-tools": {
        "lang": "bash", "doc": ("Python Packaging Guide", "https://packaging.python.org/en/latest/"),
        "doc2": ("Ruff Official Docs", "https://docs.astral.sh/ruff/"),
        "channel": "ArjanCodes", "dur": "22m",
        "code": "python3 -m venv .venv\nruff check app tests\npytest -q",
        "out": "All checks passed!\n9 passed in 0.8s",
    },
    "operating-systems": {
        "lang": "python", "doc": ("Python os Module", "https://docs.python.org/3/library/os.html"),
        "doc2": ("OSTEP Free Textbook", "https://pages.cs.wisc.edu/~remzi/OSTEP/"),
        "channel": "freeCodeCamp", "dur": "1h 50m",
        "code": 'import os\nprint("PID:", os.getpid(), "CPUs:", os.cpu_count())',
        "out": "PID: 42 CPUs: 2",
    },
    "computer-networking": {
        "lang": "python", "doc": ("MDN HTTP & Networking Overview", "https://developer.mozilla.org/en-US/docs/Web/HTTP"),
        "doc2": ("Cloudflare Learning Center", "https://www.cloudflare.com/learning/"),
        "channel": "Hussein Nasser", "dur": "48m",
        "code": 'from urllib.parse import urlparse\nu = urlparse("https://api.example.com:8443/v1/users?active=true")\nprint(u.scheme, u.hostname, u.port, u.path)',
        "out": "https api.example.com 8443 /v1/users",
    },
    "dsa": {
        "lang": "python", "doc": ("Python TimeComplexity Wiki", "https://wiki.python.org/moin/TimeComplexity"),
        "doc2": ("Python collections Module", "https://docs.python.org/3/library/collections.html"),
        "channel": "freeCodeCamp", "dur": "5h 22m",
        "code": 'def two_sum(nums: list[int], target: int) -> tuple[int, int]:\n    seen: dict[int, int] = {}\n    for i, x in enumerate(nums):\n        if target - x in seen:\n            return (seen[target - x], i)\n        seen[x] = i\n    return (-1, -1)\n\nprint(two_sum([2, 7, 11, 15], 9))',
        "out": "(0, 1)",
    },
    "internet-web": {
        "lang": "json", "doc": ("MDN HTTP Overview", "https://developer.mozilla.org/en-US/docs/Web/HTTP/Overview"),
        "doc2": ("MDN CORS Guide", "https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS"),
        "channel": "Hussein Nasser", "dur": "42m",
        "code": '{\n  "method": "GET",\n  "path": "/api/v1/health",\n  "status": 200,\n  "headers": { "Content-Type": "application/json" }\n}',
        "out": "Valid JSON HTTP message envelope.",
    },
    "frontend-essentials": {
        "lang": "javascript", "doc": ("MDN JavaScript Guide", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"),
        "doc2": ("React Official Docs", "https://react.dev/learn"),
        "channel": "freeCodeCamp", "dur": "3h 15m",
        "code": 'const users = [{ name: "Ada", active: true }, { name: "Bob", active: false }];\nconsole.log(users.filter(u => u.active).map(u => u.name));',
        "out": "[ 'Ada' ]",
    },
    "api-fundamentals": {
        "lang": "json", "doc": ("OpenAPI Specification", "https://swagger.io/specification/"),
        "doc2": ("RESTful API Design Guide", "https://developer.mozilla.org/en-US/docs/Glossary/REST"),
        "channel": "ByteByteGo", "dur": "18m",
        "code": '{\n  "data": [{ "id": 101, "status": "open" }],\n  "pagination": { "page": 1, "limit": 20, "total": 1 }\n}',
        "out": "Valid JSON paginated REST response.",
    },
    "sql": {
        "lang": "sql", "doc": ("PostgreSQL SQL Language Docs", "https://www.postgresql.org/docs/current/sql.html"),
        "doc2": ("SQLite Query Language Docs", "https://www.sqlite.org/lang.html"),
        "channel": "freeCodeCamp", "dur": "4h 20m",
        "code": "SELECT category, COUNT(*) AS items, ROUND(SUM(amount_cents) / 100.0, 2) AS total_usd\nFROM expenses\nGROUP BY category\nORDER BY total_usd DESC;",
        "out": "category | items | total_usd\ncloud    | 4     | 212.0\nhardware | 1     | 165.0\nbooks    | 2     | 93.0",
    },
    "database-design": {
        "lang": "sql", "doc": ("PostgreSQL Constraints Docs", "https://www.postgresql.org/docs/current/ddl-constraints.html"),
        "doc2": ("Database Design Basics", "https://www.postgresql.org/docs/current/ddl.html"),
        "channel": "freeCodeCamp", "dur": "1h 35m",
        "code": "SELECT u.username, COUNT(e.id) AS expense_count\nFROM users u\nLEFT JOIN expenses e ON e.user_id = u.id\nGROUP BY u.id, u.username\nORDER BY expense_count DESC;",
        "out": "ada: 2 | linus: 1 | grace: 2 | ken: 1 | barbara: 1",
    },
    "postgresql": {
        "lang": "sql", "doc": ("PostgreSQL Official Docs", "https://www.postgresql.org/docs/current/index.html"),
        "doc2": ("PostgreSQL Performance & Indexes", "https://www.postgresql.org/docs/current/indexes.html"),
        "channel": "Hussein Nasser", "dur": "1h 20m",
        "code": "EXPLAIN QUERY PLAN\nSELECT * FROM api_logs WHERE status >= 400 ORDER BY latency_ms DESC;",
        "out": "SCAN api_logs\nUSE TEMP B-TREE FOR ORDER BY",
    },
    "nosql": {
        "lang": "json", "doc": ("MongoDB Manual", "https://www.mongodb.com/docs/manual/"),
        "doc2": ("Redis Data Types", "https://redis.io/docs/latest/develop/data-types/"),
        "channel": "ByteByteGo", "dur": "15m",
        "code": '{\n  "user_id": "u_42",\n  "preferences": { "theme": "retro-dark", "crt": true },\n  "tags": ["backend", "python", "sql"]\n}',
        "out": "Valid JSON document model.",
    },
    "fastapi": {
        "lang": "python", "doc": ("FastAPI Official Docs", "https://fastapi.tiangolo.com/"),
        "doc2": ("FastAPI Tutorial", "https://fastapi.tiangolo.com/tutorial/"),
        "channel": "freeCodeCamp", "dur": "1h 55m",
        "code": 'def build_health_payload(service: str) -> dict:\n    return {"status": "ok", "service": service}\n\nprint(build_health_payload("devpath-api"))',
        "out": "{'status': 'ok', 'service': 'devpath-api'}",
    },
    "pydantic": {
        "lang": "python", "doc": ("Pydantic v2 Docs", "https://docs.pydantic.dev/latest/"),
        "doc2": ("Pydantic Settings Docs", "https://docs.pydantic.dev/latest/concepts/pydantic_settings/"),
        "channel": "ArjanCodes", "dur": "21m",
        "code": 'def validate_email(raw: str) -> str:\n    clean = raw.strip().lower()\n    if "@" not in clean:\n        raise ValueError("Invalid email")\n    return clean\n\nprint(validate_email("  Ada@Dev.IO "))',
        "out": "ada@dev.io",
    },
    "sqlalchemy": {
        "lang": "python", "doc": ("SQLAlchemy 2.0 Docs", "https://docs.sqlalchemy.org/en/20/"),
        "doc2": ("SQLAlchemy ORM Quickstart", "https://docs.sqlalchemy.org/en/20/orm/quickstart.html"),
        "channel": "Corey Schafer", "dur": "30m",
        "code": 'orders = [{"user": "ada", "total": 49}, {"user": "ada", "total": 25}]\nprint("Total cents:", sum(o["total"] * 100 for o in orders))',
        "out": "Total cents: 7400",
    },
    "alembic": {
        "lang": "bash", "doc": ("Alembic Documentation", "https://alembic.sqlalchemy.org/en/latest/"),
        "doc2": ("Alembic Tutorial", "https://alembic.sqlalchemy.org/en/latest/tutorial.html"),
        "channel": "ArjanCodes", "dur": "18m",
        "code": 'alembic revision --autogenerate -m "add sticky notes"\nalembic upgrade head',
        "out": "Generating 0002_academy_upgrade.py ... done\nRunning upgrade 0001_initial -> 0002_academy_upgrade",
    },
    "auth-authz": {
        "lang": "python", "doc": ("OAuth 2.0 RFC 6749", "https://datatracker.ietf.org/doc/html/rfc6749"),
        "doc2": ("OWASP Auth Cheat Sheet", "https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html"),
        "channel": "Hussein Nasser", "dur": "34m",
        "code": 'import hashlib, secrets\nsalt = secrets.token_hex(8)\ndigest = hashlib.scrypt(b"s3cr3t!", salt=salt.encode(), n=16384, r=8, p=1)\nprint("Hash len:", len(digest.hex()))',
        "out": "Hash len: 128",
    },
    "clean-code": {
        "lang": "python", "doc": ("PEP 8 Style Guide", "https://peps.python.org/pep-0008/"),
        "doc2": ("Google Python Style Guide", "https://google.github.io/styleguide/pyguide.html"),
        "channel": "ArjanCodes", "dur": "26m",
        "code": 'def calculate_discount(price_cents: int, pct: int) -> int:\n    if not 0 <= pct <= 100:\n        raise ValueError("pct must be 0..100")\n    return price_cents - (price_cents * pct // 100)\n\nprint(calculate_discount(5000, 20))',
        "out": "4000",
    },
    "design-patterns": {
        "lang": "python", "doc": ("Refactoring Guru Patterns", "https://refactoring.guru/design-patterns/python"),
        "doc2": ("Python Protocols (PEP 544)", "https://peps.python.org/pep-0544/"),
        "channel": "ArjanCodes", "dur": "33m",
        "code": 'strategies = {"flat": lambda x: max(0, x - 500), "pct": lambda x: int(x * 0.9)}\nprint(strategies["pct"](4000))',
        "out": "3600",
    },
    "software-architecture": {
        "lang": "python", "doc": ("Architecture Patterns (Cosmic Python)", "https://www.cosmicpython.com/book/preface.html"),
        "doc2": ("Twelve-Factor App", "https://12factor.net/"),
        "channel": "ArjanCodes", "dur": "40m",
        "code": '# Layered boundary: router -> service -> repository\ndef create_user_service(repo_save, username: str) -> dict:\n    return repo_save({"username": username.strip().lower()})\n\nprint(create_user_service(lambda u: {**u, "id": 1}, " Ada "))',
        "out": "{'username': 'ada', 'id': 1}",
    },
    "testing": {
        "lang": "python", "doc": ("Pytest Official Docs", "https://docs.pytest.org/en/stable/"),
        "doc2": ("FastAPI Testing Guide", "https://fastapi.tiangolo.com/tutorial/testing/"),
        "channel": "Corey Schafer", "dur": "38m",
        "code": 'def add(a: int, b: int) -> int:\n    return a + b\n\nassert add(2, 3) == 5\nassert add(-1, 1) == 0\nprint("All unit assertions passed!")',
        "out": "All unit assertions passed!",
    },
    "debugging": {
        "lang": "python", "doc": ("Python pdb Debugger Docs", "https://docs.python.org/3/library/pdb.html"),
        "doc2": ("Python Logging HOWTO", "https://docs.python.org/3/howto/logging.html"),
        "channel": "Corey Schafer", "dur": "24m",
        "code": 'import traceback\ntry:\n    1 / 0\nexcept ZeroDivisionError as exc:\n    print("Caught:", type(exc).__name__, "-", exc)',
        "out": "Caught: ZeroDivisionError - division by zero",
    },
    "dev-workflow": {
        "lang": "yaml", "doc": ("Conventional Commits", "https://www.conventionalcommits.org/en/v1.0.0/"),
        "doc2": ("Keep a Changelog", "https://keepachangelog.com/en/1.1.0/"),
        "channel": "TechWorld with Nana", "dur": "27m",
        "code": "workflow:\n  stages:\n    - analyze\n    - implement\n    - test\n    - review\n    - release",
        "out": "YAML basic syntax check passed (7 lines).",
    },
    "concurrency-async": {
        "lang": "python", "doc": ("Python asyncio Docs", "https://docs.python.org/3/library/asyncio.html"),
        "doc2": ("Python concurrent.futures", "https://docs.python.org/3/library/concurrent.futures.html"),
        "channel": "Corey Schafer", "dur": "44m",
        "code": 'import asyncio\n\nasync def fetch(name: str) -> str:\n    await asyncio.sleep(0.01)\n    return f"ok:{name}"\n\nasync def main():\n    print(await asyncio.gather(fetch("db"), fetch("cache")))\n\nasyncio.run(main())',
        "out": "['ok:db', 'ok:cache']",
    },
    "redis-caching": {
        "lang": "python", "doc": ("Redis Documentation", "https://redis.io/docs/latest/"),
        "doc2": ("Redis Caching Patterns", "https://redis.io/glossary/cache-aside/"),
        "channel": "ByteByteGo", "dur": "20m",
        "code": 'cache = {}\ndef get_user(uid: int):\n    if uid not in cache:\n        cache[uid] = f"db_user_{uid}"\n    return cache[uid]\n\nprint(get_user(7), "cached keys:", list(cache.keys()))',
        "out": "db_user_7 cached keys: [7]",
    },
    "message-queues": {
        "lang": "python", "doc": ("Celery Official Docs", "https://docs.celeryq.dev/en/stable/"),
        "doc2": ("RabbitMQ Docs", "https://www.rabbitmq.com/docs"),
        "channel": "ByteByteGo", "dur": "23m",
        "code": 'from collections import deque\nq = deque(["email:u1", "pdf:inv9"])\nwhile q:\n    print("Processing:", q.popleft())',
        "out": "Processing: email:u1\nProcessing: pdf:inv9",
    },
    "backend-performance": {
        "lang": "python", "doc": ("Python Profiling (cProfile)", "https://docs.python.org/3/library/profile.html"),
        "doc2": ("Locust Load Testing Docs", "https://docs.locust.io/en/stable/"),
        "channel": "Hussein Nasser", "dur": "31m",
        "code": 'latencies = [12, 18, 22, 45, 95, 110, 412]\nlatencies.sort()\np95 = latencies[int(0.95 * (len(latencies) - 1))]\nprint(f"p95 latency: {p95}ms")',
        "out": "p95 latency: 110ms",
    },
    "security": {
        "lang": "python", "doc": ("OWASP Top 10", "https://owasp.org/www-project-top-ten/"),
        "doc2": ("OWASP API Security Top 10", "https://owasp.org/API-Security/"),
        "channel": "Hussein Nasser", "dur": "39m",
        "code": 'import hmac\nprint("Constant-time match:", hmac.compare_digest("tok_abc", "tok_abc"))',
        "out": "Constant-time match: True",
    },
    "docker": {
        "lang": "bash", "doc": ("Docker Official Docs", "https://docs.docker.com/"),
        "doc2": ("Dockerfile Reference", "https://docs.docker.com/reference/dockerfile/"),
        "channel": "TechWorld with Nana", "dur": "2h 46m",
        "code": "docker compose config --services\ndocker ps --format '{{.Names}}'",
        "out": "postgres\nredis\nbackend\nfrontend",
    },
    "cicd": {
        "lang": "yaml", "doc": ("GitHub Actions Docs", "https://docs.github.com/en/actions"),
        "doc2": ("GitHub Actions Workflow Syntax", "https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions"),
        "channel": "TechWorld with Nana", "dur": "1h 12m",
        "code": "name: CI\non: [push]\njobs:\n  test:\n    runs-on: ubuntu-latest\n    steps:\n      - run: pytest -q",
        "out": "YAML basic syntax check passed (7 lines).",
    },
    "cloud-computing": {
        "lang": "yaml", "doc": ("AWS Well-Architected", "https://docs.aws.amazon.com/wellarchitected/"),
        "doc2": ("Google Cloud Architecture", "https://cloud.google.com/architecture"),
        "channel": "freeCodeCamp", "dur": "2h 30m",
        "code": "stack:\n  compute: container-service\n  database: managed-postgres\n  storage: object-bucket\n  cache: managed-redis",
        "out": "YAML basic syntax check passed (5 lines).",
    },
    "deployment": {
        "lang": "bash", "doc": ("Nginx Docs", "https://nginx.org/en/docs/"),
        "doc2": ("Uvicorn Deployment Guide", "https://www.uvicorn.org/deployment/"),
        "channel": "TechWorld with Nana", "dur": "52m",
        "code": "uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2",
        "out": "INFO:     Uvicorn running on http://0.0.0.0:8000",
    },
    "advanced-infra": {
        "lang": "yaml", "doc": ("Kubernetes Docs", "https://kubernetes.io/docs/home/"),
        "doc2": ("Terraform Docs", "https://developer.hashicorp.com/terraform/docs"),
        "channel": "TechWorld with Nana", "dur": "3h 55m",
        "code": "apiVersion: apps/v1\nkind: Deployment\nmetadata:\n  name: devpath-api\nspec:\n  replicas: 2",
        "out": "YAML basic syntax check passed (6 lines).",
    },
    "observability": {
        "lang": "json", "doc": ("OpenTelemetry Docs", "https://opentelemetry.io/docs/"),
        "doc2": ("Prometheus Docs", "https://prometheus.io/docs/introduction/overview/"),
        "channel": "TechWorld with Nana", "dur": "48m",
        "code": '{\n  "ts": "2026-12-22T16:00:00Z",\n  "level": "INFO",\n  "request_id": "req_9f21",\n  "route": "/api/v1/roadmap",\n  "latency_ms": 18\n}',
        "out": "Valid JSON structured log record.",
    },
    "reliability": {
        "lang": "python", "doc": ("Google SRE Book", "https://sre.google/sre-book/table-of-contents/"),
        "doc2": ("SRE Workbook (SLOs)", "https://sre.google/workbook/implementing-slos/"),
        "channel": "ByteByteGo", "dur": "24m",
        "code": 'slo = 0.999\nminutes_month = 30 * 24 * 60\nerror_budget_min = round((1 - slo) * minutes_month, 1)\nprint(f"99.9% monthly error budget: {error_budget_min} min")',
        "out": "99.9% monthly error budget: 43.2 min",
    },
    "system-design": {
        "lang": "python", "doc": ("System Design Primer", "https://github.com/donnemartin/system-design-primer"),
        "doc2": ("ByteByteGo Blog", "https://blog.bytebytego.com/"),
        "channel": "ByteByteGo", "dur": "1h 15m",
        "code": 'dau = 100_000\nreads_per_user = 20\navg_qps = (dau * reads_per_user) / 86400\nprint(f"Avg QPS: {avg_qps:.1f} | Peak (5x): {avg_qps * 5:.1f}")',
        "out": "Avg QPS: 23.1 | Peak (5x): 115.7",
    },
    "career-readiness": {
        "lang": "python", "doc": ("Tech Interview Handbook", "https://www.techinterviewhandbook.org/"),
        "doc2": ("NeetCode Practice Roadmap", "https://neetcode.io/roadmap"),
        "channel": "ByteByteGo", "dur": "45m",
        "code": 'def star_answer(s: str, t: str, a: str, r: str) -> str:\n    return f"S: {s} | T: {t} | A: {a} | R: {r}"\n\nprint(star_answer("Slow API", "Cut p95", "Added index", "420ms -> 22ms"))',
        "out": "S: Slow API | T: Cut p95 | A: Added index | R: 420ms -> 22ms",
    },
}


# Complete 12-phase curriculum specification (exact match to user prompt!)
PHASES: list[dict[str, Any]] = [
    {
        "phase_number": 1, "phase_title": "Developer Foundations", "file": "phase_01_foundations.json",
        "chapters": [
            ("terminal-shell", "Terminal and Shell", "Beginner", [], False, False, [
                "Terminal, shell and CLI fundamentals", "File and directory navigation",
                "File creation, copying and moving", "Searching using find and grep",
                "Pipes and redirection", "File permissions", "Environment variables",
                "Processes and shell scripting", "Bash and Zsh",
            ]),
            ("linux", "Linux", "Beginner", ["terminal-shell"], False, False, [
                "Linux filesystem", "Users and groups", "Package managers", "Process management",
                "System services", "Logs", "SSH", "Cron jobs",
            ]),
            ("git", "Git", "Beginner", ["terminal-shell"], False, False, [
                "Repositories and working trees", "Staging and commits", "Branches",
                "Merging and rebasing", "Merge conflicts", "Reset, revert and stash",
                "Tags and releases", "Gitignore",
            ]),
            ("github", "GitHub", "Beginner", ["git"], False, False, [
                "Remote repositories", "Clone, fetch, pull and push", "Pull requests",
                "Issues", "Code reviews", "Branch protection", "GitHub Actions fundamentals",
            ]),
        ],
    },
    {
        "phase_number": 2, "phase_title": "Python Programming", "file": "phase_02_python.json",
        "chapters": [
            ("python-fundamentals", "Python Fundamentals", "Beginner", ["terminal-shell", "git"], False, False, [
                "Variables and data types", "Operators", "Strings", "Conditional statements",
                "Loops", "Lists, tuples, sets and dictionaries", "Functions", "Scope",
                "Comprehensions", "Input and output",
            ]),
            ("intermediate-python", "Intermediate Python", "Beginner", ["python-fundamentals"], False, False, [
                "Modules and packages", "Exception handling", "File handling", "JSON and CSV",
                "Lambda functions", "Map, filter and reduce", "Regular expressions", "Built-in libraries",
            ]),
            ("oop", "Object-Oriented Programming", "Intermediate", ["intermediate-python"], False, False, [
                "Classes and objects", "Constructors", "Instance and class variables", "Encapsulation",
                "Inheritance", "Polymorphism", "Abstraction", "Composition",
                "Class and static methods", "Dunder methods", "Dataclasses",
            ]),
            ("advanced-python", "Advanced Python", "Intermediate", ["oop"], False, False, [
                "Iterators", "Generators", "Decorators", "Closures", "Context managers",
                "Type hints", "Memory management", "Garbage collection",
                "Global Interpreter Lock", "Multithreading", "Multiprocessing", "Asyncio",
            ]),
            ("python-dev-tools", "Python Development Tools", "Intermediate", ["intermediate-python", "github"], False, False, [
                "pip and dependency management", "Virtual environments", "pyproject.toml",
                "Package structure", "Environment configuration", "Ruff",
                "Formatting and linting", "Type checking", "Debuggers",
            ]),
        ],
    },
    {
        "phase_number": 3, "phase_title": "Computer Science", "file": "phase_03_cs.json",
        "chapters": [
            ("operating-systems", "Operating Systems", "Intermediate", ["linux", "python-fundamentals"], False, False, [
                "Kernel and user space", "Processes and threads", "CPU scheduling", "Memory management",
                "Virtual memory", "File systems", "Synchronization", "Race conditions",
                "Deadlocks", "System calls",
            ]),
            ("computer-networking", "Computer Networking", "Intermediate", ["operating-systems"], False, False, [
                "OSI and TCP/IP models", "IP addresses", "Subnetting fundamentals", "TCP and UDP",
                "Ports and sockets", "DNS", "DHCP", "Routing fundamentals", "TLS",
                "Proxies and reverse proxies",
            ]),
            ("dsa", "Data Structures and Algorithms", "Intermediate", ["python-fundamentals"], True, False, [
                "Time and space complexity", "Arrays and strings", "Hashing", "Prefix sums",
                "Linked lists", "Stacks and queues", "Sorting", "Binary search", "Two pointers",
                "Sliding window", "Recursion", "Backtracking", "Trees and BST", "Heaps",
                "Tries", "Graphs", "Greedy algorithms", "Dynamic programming", "Bit manipulation",
            ]),
        ],
    },
    {
        "phase_number": 4, "phase_title": "Web Engineering", "file": "phase_04_web.json",
        "chapters": [
            ("internet-web", "Internet and Web Fundamentals", "Intermediate", ["computer-networking"], False, False, [
                "Client-server architecture", "Request-response lifecycle", "HTTP and HTTPS",
                "HTTP methods", "Status codes", "Headers", "Cookies and sessions", "CORS",
                "WebSockets", "Server-sent events",
            ]),
            ("frontend-essentials", "Frontend Essentials", "Intermediate", ["internet-web"], False, False, [
                "HTML", "CSS", "JavaScript", "DOM", "Fetch API", "Promises", "Async/await",
                "JSON", "React fundamentals", "Connecting frontend applications to backend APIs",
            ]),
            ("api-fundamentals", "API Fundamentals", "Intermediate", ["internet-web"], False, False, [
                "REST architecture", "Resource design", "CRUD operations", "Request and response formats",
                "API versioning", "Pagination", "Filtering and sorting", "Idempotency",
                "OpenAPI", "GraphQL fundamentals", "gRPC fundamentals", "Webhooks",
            ]),
        ],
    },
    {
        "phase_number": 5, "phase_title": "Database Engineering", "file": "phase_05_databases.json",
        "chapters": [
            ("sql", "SQL", "Intermediate", ["python-fundamentals"], False, False, [
                "DDL, DML, DQL, DCL and TCL", "Constraints", "Primary and foreign keys", "Joins",
                "Aggregate functions", "Subqueries", "CTEs", "Window functions", "Views", "Transactions",
            ]),
            ("database-design", "Database Design", "Intermediate", ["sql"], False, False, [
                "ER diagrams", "Relationships", "Normalization", "Denormalization",
                "Schema design", "Data integrity", "Database constraints",
            ]),
            ("postgresql", "PostgreSQL", "Intermediate", ["database-design"], False, False, [
                "PostgreSQL fundamentals", "Data types", "Indexes", "Query execution plans",
                "Query optimization", "ACID properties", "Transaction isolation", "Locking",
                "Connection pooling", "MVCC fundamentals", "Backups and restoration",
                "Replication fundamentals",
            ]),
            ("nosql", "NoSQL Databases", "Intermediate", ["database-design"], False, False, [
                "Document databases", "MongoDB fundamentals", "Key-value databases",
                "SQL versus NoSQL", "Data modeling trade-offs",
            ]),
        ],
    },
    {
        "phase_number": 6, "phase_title": "Backend Development", "file": "phase_06_backend.json",
        "chapters": [
            ("fastapi", "FastAPI", "Intermediate", ["api-fundamentals", "python-dev-tools"], False, False, [
                "Project setup", "Routing", "Path and query parameters", "Request bodies",
                "Dependency injection", "Middleware", "Exception handling", "Response models",
                "Background tasks", "File uploads", "WebSockets", "OpenAPI documentation",
                "Application lifecycle",
            ]),
            ("pydantic", "Pydantic", "Intermediate", ["fastapi"], False, False, [
                "Data models", "Validation", "Custom validators", "Serialization",
                "Nested models", "Settings management",
            ]),
            ("sqlalchemy", "SQLAlchemy", "Intermediate", ["fastapi", "postgresql"], False, False, [
                "ORM fundamentals", "Database connections", "Models", "Sessions", "Relationships",
                "CRUD operations", "Transactions", "Lazy and eager loading",
                "N+1 query problem", "Asynchronous database operations",
            ]),
            ("alembic", "Alembic", "Intermediate", ["sqlalchemy"], False, False, [
                "Migration fundamentals", "Creating migrations", "Applying migrations",
                "Rollbacks", "Production database migrations",
            ]),
            ("auth-authz", "Authentication and Authorization", "Intermediate", ["fastapi", "pydantic"], False, False, [
                "Password hashing", "Sessions", "JWT", "Access and refresh tokens", "OAuth 2.0",
                "OpenID Connect fundamentals", "Role-based access control", "Permissions", "API keys",
            ]),
        ],
    },
    {
        "phase_number": 7, "phase_title": "Real Software Engineering", "file": "phase_07_engineering.json",
        "chapters": [
            ("clean-code", "Clean Code", "Intermediate", ["oop", "python-dev-tools"], False, False, [
                "Naming conventions", "Function design", "Code readability", "DRY", "KISS",
                "YAGNI", "SOLID principles", "Refactoring",
            ]),
            ("design-patterns", "Design Patterns", "Intermediate", ["clean-code"], False, False, [
                "Factory", "Strategy", "Observer", "Adapter", "Repository",
                "Dependency injection", "Composition",
            ]),
            ("software-architecture", "Software Architecture", "Intermediate", ["design-patterns", "sqlalchemy"], False, False, [
                "Separation of concerns", "Layered architecture", "MVC", "Service layer",
                "Repository layer", "Clean architecture", "Domain-driven design fundamentals",
                "Monoliths", "Modular monoliths", "Microservices",
            ]),
            ("testing", "Testing", "Intermediate", ["fastapi", "clean-code"], False, False, [
                "Unit testing", "Integration testing", "End-to-end testing", "Pytest",
                "Fixtures", "Mocking", "Parameterized tests", "API testing",
                "Database testing", "Test coverage", "Test-driven development",
            ]),
            ("debugging", "Debugging", "Intermediate", ["testing"], False, False, [
                "Reading stack traces", "Breakpoints", "Inspecting variables", "Logging",
                "Reproducing bugs", "Profiling", "Memory and performance debugging",
                "Regression tests",
            ]),
            ("dev-workflow", "Professional Development Workflow", "Intermediate", ["github", "testing"], False, False, [
                "Requirement analysis", "Technical documentation", "Agile and Scrum",
                "Issue tracking", "Code reviews", "Pull requests", "Release management",
                "Working with existing codebases",
            ]),
        ],
    },
    {
        "phase_number": 8, "phase_title": "Advanced Backend", "file": "phase_08_advanced_backend.json",
        "chapters": [
            ("concurrency-async", "Concurrency and Asynchronous Programming", "Advanced", ["advanced-python", "fastapi"], False, False, [
                "Synchronous versus asynchronous execution", "Event loops", "Coroutines",
                "I/O-bound and CPU-bound workloads", "Worker processes", "Thread pools",
                "Timeouts", "Cancellation", "Concurrency limits",
            ]),
            ("redis-caching", "Redis and Caching", "Advanced", ["postgresql", "fastapi"], False, False, [
                "Redis data structures", "Expiration and TTL", "Cache-aside", "Cache invalidation",
                "Eviction policies", "Rate limiting", "Distributed locking fundamentals",
            ]),
            ("message-queues", "Message Queues", "Advanced", ["concurrency-async", "redis-caching"], False, False, [
                "Producers and consumers", "RabbitMQ", "Kafka fundamentals", "Celery",
                "Background workers", "Retries", "Dead-letter queues", "Message acknowledgment",
                "Idempotent consumers", "Outbox pattern",
            ]),
            ("backend-performance", "Backend Performance", "Advanced", ["redis-caching", "postgresql"], False, False, [
                "Load testing", "Query optimization", "Connection pooling", "Compression",
                "Caching strategies", "Profiling", "Bottleneck identification",
            ]),
        ],
    },
    {
        "phase_number": 9, "phase_title": "Security", "file": "phase_09_security.json",
        "chapters": [
            ("security", "Application & API Security", "Advanced", ["auth-authz", "alembic"], False, False, [
                "OWASP web and API security fundamentals", "SQL injection prevention",
                "XSS prevention", "CSRF protection", "Broken access control prevention",
                "Secure password storage", "HTTPS", "Secret management", "Input validation",
                "Dependency scanning", "Rate limiting", "Threat modeling", "Secure logging",
            ]),
        ],
    },
    {
        "phase_number": 10, "phase_title": "DevOps and Cloud", "file": "phase_10_devops_cloud.json",
        "chapters": [
            ("docker", "Docker", "Intermediate", ["linux", "dev-workflow"], False, False, [
                "Images and containers", "Dockerfiles", "Volumes", "Networking",
                "Docker Compose", "Multi-stage builds", "Container security",
            ]),
            ("cicd", "CI/CD", "Intermediate", ["docker", "github"], False, False, [
                "Continuous integration", "Continuous delivery", "GitHub Actions",
                "Automated testing", "Build pipelines", "Deployment pipelines", "Rollbacks",
            ]),
            ("cloud-computing", "Cloud Computing", "Advanced", ["docker", "security"], False, False, [
                "IaaS, PaaS and SaaS", "Virtual machines", "Object storage", "Managed databases",
                "Virtual networks", "IAM", "Serverless computing", "Load balancers", "Auto-scaling",
            ]),
            ("deployment", "Deployment", "Advanced", ["cicd", "cloud-computing"], False, False, [
                "Nginx", "Uvicorn", "Reverse proxies", "Environment variables", "Domains",
                "SSL certificates", "Database hosting", "Production deployment",
            ]),
            ("advanced-infra", "Advanced Infrastructure", "Advanced", ["deployment"], False, True, [
                "Kubernetes fundamentals", "Infrastructure as code", "Terraform fundamentals",
            ]),
        ],
    },
    {
        "phase_number": 11, "phase_title": "Reliability and System Design", "file": "phase_11_reliability_design.json",
        "chapters": [
            ("observability", "Observability", "Advanced", ["deployment", "message-queues"], False, False, [
                "Structured logging", "Metrics", "Distributed tracing", "Prometheus", "Grafana",
                "OpenTelemetry", "Health checks", "Alerts",
            ]),
            ("reliability", "Reliability Engineering", "Advanced", ["observability"], False, False, [
                "Availability", "Fault tolerance", "SLIs, SLOs and SLAs", "Incident management",
                "Disaster recovery", "Backup strategies", "Graceful degradation",
            ]),
            ("system-design", "System Design", "Advanced", ["reliability", "backend-performance"], False, False, [
                "Requirement gathering", "Capacity estimation", "Horizontal and vertical scaling",
                "Load balancing", "Database replication", "Sharding", "CDNs",
                "Consistent hashing", "CAP theorem", "Consistency models", "Distributed systems",
                "Circuit breakers", "Event-driven architecture",
            ]),
        ],
    },
    {
        "phase_number": 12, "phase_title": "Career Readiness", "file": "phase_12_career.json",
        "chapters": [
            ("career-readiness", "Career Readiness", "Advanced", ["fastapi", "sql"], True, False, [
                "DSA interview practice", "SQL interviews", "Python interviews",
                "Backend interview questions", "Low-level design", "High-level design",
                "Debugging interviews", "Mock interviews", "Resume preparation",
                "GitHub portfolio development", "Project demonstrations", "Open-source contributions",
            ]),
        ],
    },
]


def build_subtopic(chapter_slug: str, chapter_title: str, sub_title: str, difficulty: str, idx: int) -> dict[str, Any]:
    meta = CHAPTER_META[chapter_slug]
    key = slugify(sub_title)
    lang = meta["lang"]
    doc1_title, doc1_url = meta["doc"]
    doc2_title, doc2_url = meta["doc2"]
    channel = meta["channel"]

    # Exact 11-step Jupyter-style notebook structure
    cells = [
        {
            "id": f"{key}-s1", "type": "markdown", "section": "title", "step": 1,
            "title": "1. Topic Title",
            "content": f"# {sub_title}\n**Chapter:** {chapter_title} · **Level:** {difficulty}",
        },
        {
            "id": f"{key}-s2", "type": "markdown", "section": "what_is_it", "step": 2,
            "title": "2. What is it?",
            "content": f"**{sub_title}** is a core concept inside **{chapter_title}**. It gives engineers a clear, predictable way to reason about behavior, data flow, or operational reliability when building real software.",
        },
        {
            "id": f"{key}-s3", "type": "markdown", "section": "why_needed", "step": 3,
            "title": "3. Why do we need it?",
            "content": f"Without a solid grasp of **{sub_title}**, codebases quickly become fragile, hard to debug, or slow under real traffic. Mastering it lets you diagnose problems faster and make sound architectural choices.",
        },
        {
            "id": f"{key}-s4", "type": "markdown", "section": "simple_explanation", "step": 4,
            "title": "4. Simple Explanation",
            "content": f"Think of **{sub_title}** like a well-labeled checkpoint in a workshop. Instead of guessing what happens inside **{chapter_title}**, you follow a small set of rules that keep inputs clean, actions repeatable, and outputs verifiable.",
            "expandable": f"Deep dive: start by observing a single small input passing through **{sub_title}**. Trace how state changes before scaling up to production edge cases, concurrency, or failure recovery.",
        },
        {
            "id": f"{key}-s5", "type": "code", "section": "syntax", "step": 5,
            "title": "5. Syntax & Pattern",
            "language": lang,
            "content": meta["code"],
            "output": meta["out"],
            "runnable": True,
        },
        {
            "id": f"{key}-s6", "type": "code", "section": "beginner_example", "step": 6,
            "title": "6. Beginner Example",
            "language": "python",
            "content": f'# Beginner practice snippet for: {sub_title}\ntopic = "{sub_title}"\nchapter = "{chapter_title}"\nprint(f"Practicing [{{chapter}}] -> {{topic}}")',
            "output": f"Practicing [{chapter_title}] -> {sub_title}",
            "runnable": True,
        },
        {
            "id": f"{key}-s7", "type": "markdown", "section": "step_by_step", "step": 7,
            "title": "7. Step-by-Step Explanation",
            "content": (
                f"1. **Identify the input:** Decide what data, command, or request enters **{sub_title}**.\n"
                f"2. **Apply the core rule:** Execute the minimal operation required in **{chapter_title}**.\n"
                "3. **Inspect the output:** Verify expected output and check error paths.\n"
                "4. **Test an edge case:** Try empty input, invalid input, or repeated execution."
            ),
        },
        {
            "id": f"{key}-s8", "type": "markdown", "section": "real_world_usage", "step": 8,
            "title": "8. Real-World Developer Usage",
            "content": f"Backend teams rely on **{sub_title}** daily during feature delivery, incident triage, code review, and automated CI checks inside production **{chapter_title}** services.",
        },
        {
            "id": f"{key}-s9", "type": "markdown", "section": "common_mistakes", "step": 9,
            "title": "9. Common Mistakes",
            "content": (
                f"- Skipping small hands-on experiments with **{sub_title}** before using it in a larger project.\n"
                "- Ignoring error messages or assuming the happy path always succeeds.\n"
                "- Memorizing syntax without tracing *why* it works."
            ),
        },
        {
            "id": f"{key}-s10", "type": "markdown", "section": "best_practices", "step": 10,
            "title": "10. Best Practices",
            "content": (
                f"- Keep examples of **{sub_title}** small, explicit, and easy to verify.\n"
                "- Always handle invalid or unexpected inputs cleanly.\n"
                "- Write down one short takeaway in your personal notes after practicing."
            ),
        },
        {
            "id": f"{key}-s11", "type": "markdown", "section": "quick_check", "step": 11,
            "title": "11. Quick Knowledge Check",
            "content": f"In 2 sentences, explain **{sub_title}** to a beginner: what problem does it solve, and what is one mistake to avoid when applying it?",
        },
    ]

    exercises = [
        {
            "id": f"{key}-ex-1",
            "kind": "fundamental",
            "title": f"Practice: {sub_title}",
            "difficulty": difficulty,
            "language": "python",
            "problem": f"Implement a clean function `solve(value)` demonstrating your understanding of **{sub_title}** ({chapter_title}). It should validate non-empty string input and return a normalized summary string.",
            "requirements": [
                "Accept a string `value` and strip surrounding whitespace.",
                "Raise `ValueError` if `value` is empty after stripping.",
                f"Return `'OK:{key}:<normalized>'` in lowercase.",
            ],
            "expected_output": f"solve('  Ready  ') -> 'OK:{key}:ready'",
            "constraints": ["Use Python standard library only.", "Do not silently swallow invalid inputs."],
            "starter_code": f'def solve(value: str) -> str:\n    # Apply {sub_title} carefully\n    raise NotImplementedError("Implement solve")\n',
            "visible_tests": [
                {"name": "normalizes_input", "code": f'assert solve("  Ready  ") == "OK:{key}:ready"'},
            ],
            "hidden_tests": [
                {"name": "rejects_blank", "code": 'try:\n    solve("   ")\n    raise AssertionError("Expected ValueError")\nexcept ValueError:\n    pass'},
            ],
            "hints": [
                "Start with `clean = value.strip().lower()`.",
                "Check `if not clean: raise ValueError('value must not be empty')` before formatting the return string.",
            ],
            "solution": f'def solve(value: str) -> str:\n    clean = value.strip().lower()\n    if not clean:\n        raise ValueError("value must not be empty")\n    return f"OK:{key}:{{clean}}"\n',
        },
        {
            "id": f"{key}-ex-2",
            "kind": "debugging",
            "title": f"Debug & Harden: {sub_title}",
            "difficulty": difficulty,
            "language": "python",
            "problem": f"Write a real-world check function `checklist_summary(items)` for a **{chapter_title}** workflow covering **{sub_title}**. Return the count of unique non-empty steps.",
            "requirements": [
                "Ignore empty or whitespace-only entries.",
                "Deduplicate case-insensitively.",
                "Return an integer count.",
            ],
            "expected_output": "checklist_summary(['Init', 'init', ' ', 'Test']) -> 2",
            "constraints": ["Pure function with no global state."],
            "starter_code": 'def checklist_summary(items: list[str]) -> int:\n    # Fix/implement deduplicated step counter\n    return 0\n',
            "visible_tests": [
                {"name": "counts_unique", "code": 'assert checklist_summary(["Init", "init", " ", "Test"]) == 2'},
            ],
            "hidden_tests": [
                {"name": "handles_empty", "code": 'assert checklist_summary([]) == 0'},
            ],
            "hints": [
                "Use a Python `set` comprehension to normalize and deduplicate.",
                "Filter with `if item.strip()` inside the comprehension.",
            ],
            "solution": 'def checklist_summary(items: list[str]) -> int:\n    return len({item.strip().lower() for item in items if item.strip()})\n',
        },
    ]

    resources = [
        {
            "id": f"{key}-doc-1", "kind": "doc",
            "title": f"{doc1_title} — {sub_title}",
            "source": "Official Documentation",
            "url": doc1_url, "duration": "15m read", "difficulty": difficulty,
        },
        {
            "id": f"{key}-vid-1", "kind": "video",
            "title": f"{channel} — {sub_title} ({chapter_title})",
            "source": channel,
            "url": yt_search(channel, f"{chapter_title} {sub_title}"),
            "duration": meta["dur"], "difficulty": difficulty,
        },
        {
            "id": f"{key}-tut-1", "kind": "tutorial",
            "title": f"{doc2_title} — Practical Reference",
            "source": "Written Guide",
            "url": doc2_url, "duration": "20m read", "difficulty": difficulty,
        },
    ]

    revision_data = {
        "flashcards": [
            {
                "front": f"What core problem does **{sub_title}** solve in {chapter_title}?",
                "back": "It provides a reliable, repeatable pattern for handling this concern cleanly, reducing bugs and improving debuggability.",
            },
            {
                "front": f"Name one common mistake engineers make with **{sub_title}**.",
                "back": "Assuming the happy path always succeeds and skipping boundary/error-case verification.",
            },
        ],
        "active_recall": [
            {
                "q": f"Explain {sub_title} in your own words without jargon.",
                "a": f"Think of it as a structured checkpoint inside {chapter_title} that guarantees predictable inputs, safe execution, and verifiable output.",
            },
        ],
        "mcqs": [
            {
                "id": f"{key}-mcq-1",
                "question": f"Which practice best reflects strong engineering mastery of **{sub_title}**?",
                "options": [
                    "Memorizing commands without testing them",
                    "Testing both normal inputs and invalid edge cases cleanly",
                    "Ignoring error logs until production fails",
                    "Skipping documentation and jumping straight to copy-paste",
                ],
                "correct_index": 1,
                "explanation": "Strong engineers verify both happy paths and failure/edge cases with clear feedback.",
            },
        ],
        "code_predictions": [
            {
                "id": f"{key}-pred-1",
                "language": "python",
                "code": f'items = ["{key}", "{key}", "review"]\nprint(len(set(items)))',
                "options": ["1", "2", "3", "Error"],
                "correct_index": 1,
                "explanation": f"Converting the list to a set removes duplicate '{key}' entries, leaving 2 unique elements.",
            },
        ],
        "interview_questions": [
            f"How have you applied **{sub_title}** in a real backend project, and what trade-off did you consider?",
        ],
        "explanation_challenges": [
            f"Teach **{sub_title}** to a junior teammate in under 60 seconds using one concrete example.",
        ],
    }

    return {
        "key": key,
        "title": sub_title,
        "order_index": idx,
        "estimated_minutes": 25 if difficulty == "Beginner" else 35,
        "publication_status": "published",
        "lesson_cells": cells,
        "exercises": exercises,
        "resources": resources,
        "revision_data": revision_data,
    }


def compute_vertical_layout(all_chapters: list[dict[str, Any]]) -> None:
    """Compute a clean, non-overlapping vertical top-to-bottom DAG layout."""
    by_slug = {c["slug"]: c for c in all_chapters}
    memo: dict[str, int] = {}

    def depth(slug: str) -> int:
        if slug in memo:
            return memo[slug]
        ch = by_slug[slug]
        valid_prereqs = [p for p in ch["prerequisites"] if p in by_slug]
        d = 0 if not valid_prereqs else 1 + max(depth(p) for p in valid_prereqs)
        memo[slug] = d
        return d

    layers: dict[int, list[dict[str, Any]]] = {}
    for ch in all_chapters:
        layers.setdefault(depth(ch["slug"]), []).append(ch)

    COL_STEP = 310
    ROW_STEP = 186
    NODE_W = 272
    max_cols = max(len(v) for v in layers.values())
    canvas_center_x = ((max_cols - 1) * COL_STEP + NODE_W) / 2

    for layer_idx in sorted(layers):
        row = sorted(layers[layer_idx], key=lambda c: c["order_index"])
        row_total_w = (len(row) - 1) * COL_STEP + NODE_W
        start_x = round(canvas_center_x - row_total_w / 2)
        y = 24 + layer_idx * ROW_STEP
        for col_idx, ch in enumerate(row):
            ch["pos_x"] = start_x + col_idx * COL_STEP
            ch["pos_y"] = y


def main() -> None:
    # Clean old generated phase files so re-runs stay crisp
    for old in OUT_DIR.glob("phase_*.json"):
        old.unlink()

    all_chapter_refs: list[dict[str, Any]] = []
    phase_payloads: list[tuple[str, dict[str, Any]]] = []
    order_counter = 1

    for phase in PHASES:
        chapters_out = []
        for ch_slug, ch_title, diff, prereqs, is_parallel, is_optional, sub_titles in phase["chapters"]:
            meta = CHAPTER_META[ch_slug]
            subs = [build_subtopic(ch_slug, ch_title, st, diff, i) for i, st in enumerate(sub_titles, start=1)]
            total_hrs = max(2, round(sum(s["estimated_minutes"] for s in subs) / 60))
            chapter_obj = {
                "slug": ch_slug,
                "title": ch_title,
                "category": phase["phase_title"],
                "tier": phase["phase_number"],
                "order_index": order_counter,
                "difficulty": diff,
                "estimated_hours": total_hrs,
                "xp_reward": 180 + len(subs) * 20,
                "summary": f"Phase {phase['phase_number']}: {ch_title} — {len(subs)} trackable subtopics with interactive notebooks, exercises, verified docs/videos, and revision decks.",
                "is_parallel": is_parallel,
                "is_optional": is_optional,
                "publication_status": "published",
                "pos_x": 0,
                "pos_y": 0,
                "prerequisites": prereqs,
                "subtopics": subs,
                "detailed_notes": (
                    f"## {ch_title}\n\n"
                    f"Master **{len(subs)} focused subtopics** in Phase {phase['phase_number']} ({phase['phase_title']}). "
                    "Open the **Notes & Code** tab to step through every subtopic's 11-step interactive Jupyter notebook."
                ),
                "code_snippets": [
                    {"title": f"{ch_title} — Core Example", "language": meta["lang"], "code": meta["code"]},
                ],
                "common_mistakes": [
                    f"Skipping hands-on exercises before advancing past {ch_title}.",
                    "Reading notes passively without predicting code outputs.",
                ],
                "real_world_applications": [
                    f"Production backend systems rely on {ch_title} for reliability, speed, and maintainability.",
                ],
                "youtube_tutorials": [
                    {
                        "title": f"{meta['channel']} — {ch_title}",
                        "channel": meta["channel"],
                        "url": yt_search(meta["channel"], ch_title),
                    }
                ],
                "official_docs": [
                    {"title": meta["doc"][0], "url": meta["doc"][1]},
                    {"title": meta["doc2"][0], "url": meta["doc2"][1]},
                ],
                "practice_exercises": [
                    {"title": f"{ch_title} Check", "prompt": f"Complete the subtopic exercises inside the Exercises tab for {ch_title}."},
                ],
                "completion_criteria": [
                    f"Work through all {len(subs)} subtopic notebooks in {ch_title}.",
                    "Pass exercises and log at least one active-recall revision review.",
                ],
                "revision_questions": [
                    {"q": f"Why does {ch_title} matter in production backend engineering?", "a": f"It ensures systems built in {phase['phase_title']} stay reliable, maintainable, and debuggable under real traffic."},
                ],
            }
            order_counter += 1
            chapters_out.append(chapter_obj)
            all_chapter_refs.append(chapter_obj)

        phase_payloads.append((
            phase["file"],
            {
                "phase_number": phase["phase_number"],
                "phase_title": phase["phase_title"],
                "chapters": chapters_out,
            },
        ))

    compute_vertical_layout(all_chapter_refs)

    total_subs = 0
    for fname, payload in phase_payloads:
        out_path = OUT_DIR / fname
        out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        cnt = sum(len(c["subtopics"]) for c in payload["chapters"])
        total_subs += cnt
        print(f"Wrote {fname}: {len(payload['chapters'])} chapter(s), {cnt} subtopic(s)")

    print(f"\nTOTAL: {len(phase_payloads)} phases | {len(all_chapter_refs)} chapters | {total_subs} subtopics")


if __name__ == "__main__":
    main()
