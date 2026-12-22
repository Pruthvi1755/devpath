"""10 progressive hands-on engineering projects with real starter code & automated tests."""

ASSIGNMENTS = [
    {
        "slug": "cli-file-organizer",
        "topic_slug": "python-core",
        "title": "01. CLI File Organizer",
        "difficulty": "Beginner",
        "order_index": 1,
        "is_capstone": False,
        "xp_reward": 200,
        "language": "python",
        "github_dir": "projects/01-cli-file-organizer",
        "description": "Build a deterministic file categorization module that classifies filenames by extension into clean folders (`images`, `docs`, `code`, `archives`, `others`), handles duplicate filenames safely, and generates a dry-run move plan without touching files unexpectedly.",
        "requirements": [
            "Implement `classify_file(filename: str) -> str` mapping extensions case-insensitively.",
            "Implement `plan_organization(filenames: list[str]) -> dict[str, str]` returning `{original: 'category/safe_name'}`.",
            "Resolve filename collisions deterministically by appending `_1`, `_2`, etc. before the extension.",
            "Ignore hidden dotfiles (starting with `.`) from categorization or place them in `others` consistently.",
        ],
        "constraints": [
            "Use Python standard library only (`pathlib`).",
            "Pure functions — do not perform destructive disk operations inside `plan_organization`.",
            "Time complexity must be `O(n)` for `n` filenames.",
        ],
        "acceptance_criteria": [
            "Case-insensitive extensions (`.JPG`, `.Py`, `.PDF`) classify accurately.",
            "Duplicate filenames never overwrite each other in the planned destination map.",
            "All automated test cases pass inside the isolated sandbox.",
        ],
        "starter_files": {
            "organizer.py": """from pathlib import Path

CATEGORY_MAP = {
    ".jpg": "images",
    ".jpeg": "images",
    ".png": "images",
    ".gif": "images",
    ".pdf": "docs",
    ".md": "docs",
    ".txt": "docs",
    ".py": "code",
    ".js": "code",
    ".ts": "code",
    ".sql": "code",
    ".zip": "archives",
    ".tar": "archives",
    ".gz": "archives",
}


def classify_file(filename: str) -> str:
    \"\"\"Return category folder name for a given filename.\"\"\"
    ext = Path(filename).suffix.lower()
    # TODO: return mapped category or "others"
    raise NotImplementedError


def plan_organization(filenames: list[str]) -> dict[str, str]:
    \"\"\"Return {original_name: 'category/unique_name'} preventing collisions.\"\"\"
    # TODO: track used destination paths and suffix _1, _2 on collisions
    raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Classifies extensions case-insensitively",
                "code": "assert classify_file('photo.JPG') == 'images'\nassert classify_file('notes.MD') == 'docs'\nassert classify_file('app.py') == 'code'\nassert classify_file('backup.ZIP') == 'archives'\nassert classify_file('mystery.xyz') == 'others'",
            },
            {
                "name": "Plans destinations without overwriting duplicates",
                "code": "plan = plan_organization(['a.txt', 'b.png', 'a.txt', 'a.txt'])\nassert len(set(plan.values())) >= 2\nassert plan['b.png'] == 'images/b.png'\nsingle = plan_organization(['report.pdf', 'report_1.pdf'])\nassert len(set(single.values())) == 2",
            },
            {
                "name": "Handles empty input and no-extension files",
                "code": "assert plan_organization([]) == {}\nassert plan_organization(['README']) == {'README': 'others/README'}",
            },
        ],
        "code_review_rubric": [
            "Uses `pathlib.Path` rather than manual string slicing on dots.",
            "Handles uppercase extensions and files without extensions cleanly.",
            "Preserves deterministic ordering and avoids mutating input lists.",
        ],
    },
    {
        "slug": "expense-tracker",
        "topic_slug": "oop-patterns",
        "title": "02. Expense Tracker (OOP Ledger)",
        "difficulty": "Beginner",
        "order_index": 2,
        "is_capstone": False,
        "xp_reward": 240,
        "language": "python",
        "github_dir": "projects/02-expense-tracker",
        "description": "Design an object-oriented expense ledger using `Decimal` arithmetic (never binary floats), immutable expense records, category totals, and budget alert checks.",
        "requirements": [
            "Define an immutable `Expense` dataclass with `amount: Decimal`, `category: str`, `description: str`, `currency: str = 'USD'`.",
            "Validate positive amounts and non-empty categories (raise `ValueError`).",
            "Implement `ExpenseLedger` with `add(expense)`, `total_by_category()`, `grand_total()`, and `is_over_budget(category, limit)`.",
        ],
        "constraints": [
            "Use `decimal.Decimal` for all money calculations — `float` arithmetic loses precision.",
            "Normalize categories to lowercase trimmed strings.",
        ],
        "acceptance_criteria": [
            "`Decimal('0.10') + Decimal('0.20') == Decimal('0.30')` exactly.",
            "Invalid negative or zero expenses raise `ValueError`.",
            "Category budget check works accurately including missing categories.",
        ],
        "starter_files": {
            "ledger.py": """from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Expense:
    amount: Decimal
    category: str
    description: str = ""
    currency: str = "USD"

    def __post_init__(self) -> None:
        # TODO: validate amount > 0 and non-empty category
        raise NotImplementedError


class ExpenseLedger:
    def __init__(self) -> None:
        self._expenses: list[Expense] = []

    def add(self, expense: Expense) -> None:
        # TODO: store expense
        raise NotImplementedError

    def total_by_category(self) -> dict[str, Decimal]:
        # TODO: aggregate totals per normalized category
        raise NotImplementedError

    def grand_total(self) -> Decimal:
        # TODO: sum all expenses using Decimal('0') start
        raise NotImplementedError

    def is_over_budget(self, category: str, limit: Decimal) -> bool:
        # TODO: return True strictly when total > limit
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Exact Decimal arithmetic with no float drift",
                "code": "from decimal import Decimal\nl = ExpenseLedger()\nl.add(Expense(Decimal('0.10'), 'Food', 'snack'))\nl.add(Expense(Decimal('0.20'), ' food ', 'coffee'))\nassert l.grand_total() == Decimal('0.30')\nassert l.total_by_category() == {'food': Decimal('0.30')}",
            },
            {
                "name": "Rejects non-positive amounts and blank categories",
                "code": "from decimal import Decimal\ntry:\n    Expense(Decimal('-5.00'), 'food')\n    raise AssertionError('Expected ValueError')\nexcept ValueError:\n    pass\ntry:\n    Expense(Decimal('10.00'), '   ')\n    raise AssertionError('Expected ValueError')\nexcept ValueError:\n    pass",
            },
            {
                "name": "Budget checks handle missing categories",
                "code": "from decimal import Decimal\nl = ExpenseLedger()\nl.add(Expense(Decimal('45.00'), 'cloud', 'vps'))\nassert l.is_over_budget('cloud', Decimal('40.00')) is True\nassert l.is_over_budget('cloud', Decimal('45.00')) is False\nassert l.is_over_budget('travel', Decimal('10.00')) is False",
            },
        ],
        "code_review_rubric": [
            "No binary `float` used for monetary sums.",
            "Internal list `_expenses` is encapsulated and not mutated by callers.",
            "Clean validation inside `__post_init__`.",
        ],
    },
    {
        "slug": "log-analyzer",
        "topic_slug": "dsa",
        "title": "03. Streaming Log Analyzer",
        "difficulty": "Intermediate",
        "order_index": 3,
        "is_capstone": False,
        "xp_reward": 280,
        "language": "python",
        "github_dir": "projects/03-log-analyzer",
        "description": "Parse structured HTTP access log lines lazily in `O(1)` extra line buffer, compute status code histograms, error rates, and Top-K hottest endpoints using efficient data structures.",
        "requirements": [
            "Implement `parse_line(line: str) -> dict | None` for format: `2026-12-22T10:00:00Z GET /api/users 200 42ms`.",
            "Skip malformed or empty lines safely returning `None`.",
            "Implement `analyze_logs(lines: Iterable[str], top_k: int = 3) -> dict` returning `total`, `status_counts`, `error_rate`, `top_paths`, and `p95_latency_ms`.",
        ],
        "constraints": [
            "Handle iterators/generators (single pass over `lines`).",
            "Error rate = fraction of responses with status >= 500.",
            "Use `collections.Counter` / `heapq.nlargest` for Top-K paths.",
        ],
        "acceptance_criteria": [
            "Malformed lines do not crash analysis.",
            "Single-pass generator input works correctly.",
            "All metrics (`total`, `error_rate`, `top_paths`, `p95_latency_ms`) match expected values.",
        ],
        "starter_files": {
            "analyzer.py": """from collections import Counter
from collections.abc import Iterable
import math


def parse_line(line: str) -> dict | None:
    \"\"\"Parse '<ts> <method> <path> <status> <latency>ms' into a dict or None.\"\"\"
    # TODO: validate parts, convert status to int and latency_ms to int
    raise NotImplementedError


def analyze_logs(lines: Iterable[str], top_k: int = 3) -> dict:
    # TODO: single-pass aggregation
    raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Parses valid log lines and ignores malformed ones",
                "code": "r = parse_line('2026-12-22T10:00:00Z GET /api/users 200 42ms')\nassert r['method'] == 'GET' and r['path'] == '/api/users' and r['status'] == 200 and r['latency_ms'] == 42\nassert parse_line('corrupt line here') is None\nassert parse_line('') is None",
            },
            {
                "name": "Aggregates single-pass generator accurately",
                "code": "sample = (\n    l for l in [\n        '2026-12-22T10:00:00Z GET /a 200 10ms',\n        '2026-12-22T10:00:01Z GET /a 200 20ms',\n        '2026-12-22T10:00:02Z POST /b 500 100ms',\n        '2026-12-22T10:00:03Z GET /a 404 30ms',\n        'bad line',\n    ]\n)\nres = analyze_logs(sample, top_k=2)\nassert res['total'] == 4\nassert res['status_counts'][200] == 2\nassert res['status_counts'][500] == 1\nassert abs(res['error_rate'] - 0.25) < 1e-6\nassert res['top_paths'][0][0] == '/a' and res['top_paths'][0][1] == 3\nassert res['p95_latency_ms'] == 100",
            },
        ],
        "code_review_rubric": [
            "Consumes iterable in a single pass without calling `list(lines)` unnecessarily.",
            "Computes percentile cleanly without index errors on empty inputs.",
        ],
    },
    {
        "slug": "rest-api-tasks",
        "topic_slug": "fastapi-stack",
        "title": "04. REST API Service Layer",
        "difficulty": "Intermediate",
        "order_index": 4,
        "is_capstone": False,
        "xp_reward": 300,
        "language": "python",
        "github_dir": "projects/04-rest-api-tasks",
        "description": "Implement the clean repository + service layer for a RESTful Tasks API with validation, cursor-style filtering, pagination, status transitions, and proper domain exceptions mapped to HTTP codes.",
        "requirements": [
            "Support `create_task(title, priority='medium')`, `get_task(task_id)`, `list_tasks(done=None, limit=20, after_id=0)`, `update_task(task_id, ...)`, and `delete_task(task_id)`.",
            "Raise `TaskNotFoundError` for missing IDs and `ValueError` for blank titles or invalid priorities (`low`, `medium`, `high`).",
            "Return deterministic ascending-ID cursor pagination slices.",
        ],
        "constraints": [
            "Keep service independent of HTTP framework for clean unit testing.",
            "Validate `1 <= limit <= 100`.",
        ],
        "acceptance_criteria": [
            "Invalid inputs raise domain errors cleanly.",
            "Cursor pagination never duplicates or skips items across pages.",
        ],
        "starter_files": {
            "task_service.py": """class TaskNotFoundError(Exception):
    pass


VALID_PRIORITIES = {"low", "medium", "high"}


class TaskService:
    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def create_task(self, title: str, priority: str = "medium") -> dict:
        raise NotImplementedError

    def get_task(self, task_id: int) -> dict:
        raise NotImplementedError

    def list_tasks(self, done: bool | None = None, limit: int = 20, after_id: int = 0) -> list[dict]:
        raise NotImplementedError

    def update_task(self, task_id: int, title: str | None = None, done: bool | None = None) -> dict:
        raise NotImplementedError

    def delete_task(self, task_id: int) -> None:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "CRUD lifecycle works end-to-end",
                "code": "svc = TaskService()\nt = svc.create_task('Build API', 'high')\nassert t['id'] == 1 and t['done'] is False\nupd = svc.update_task(1, done=True)\nassert upd['done'] is True\nsvc.delete_task(1)\ntry:\n    svc.get_task(1)\n    raise AssertionError('Expected TaskNotFoundError')\nexcept TaskNotFoundError:\n    pass",
            },
            {
                "name": "Cursor pagination and validation behave properly",
                "code": "svc = TaskService()\nfor i in range(5):\n    svc.create_task(f'Task {i}')\np1 = svc.list_tasks(limit=2, after_id=0)\np2 = svc.list_tasks(limit=2, after_id=p1[-1]['id'])\nassert [t['id'] for t in p1] == [1, 2]\nassert [t['id'] for t in p2] == [3, 4]\ntry:\n    svc.create_task('   ')\n    raise AssertionError('Expected ValueError')\nexcept ValueError:\n    pass",
            },
        ],
        "code_review_rubric": [
            "Returns copies so callers cannot mutate internal service state silently.",
            "Validates priority, title length, and pagination bounds.",
        ],
    },
    {
        "slug": "auth-service",
        "topic_slug": "auth-authz",
        "title": "05. Authentication & RBAC Service",
        "difficulty": "Intermediate",
        "order_index": 5,
        "is_capstone": False,
        "xp_reward": 320,
        "language": "python",
        "github_dir": "projects/05-auth-service",
        "description": "Implement a secure authentication service using memory-hard `scrypt` password hashing, constant-time comparisons, signed expiring session tokens (HMAC-SHA256), token revocation, and RBAC permission checks.",
        "requirements": [
            "Hash passwords with per-user random salt using `hashlib.scrypt`.",
            "Verify passwords and token signatures using `hmac.compare_digest`.",
            "Support `register`, `login`, `verify_token`, `revoke_token`, and `require_role(token, allowed_roles)`.",
        ],
        "constraints": [
            "Never store plaintext passwords.",
            "Raise identical error messages for unknown users and wrong passwords (no enumeration).",
            "Use stdlib `hashlib`, `hmac`, `secrets`, `base64`, `json`, `time`.",
        ],
        "acceptance_criteria": [
            "Hashing the same password twice yields different salted hashes.",
            "Tampered or revoked tokens are strictly rejected.",
            "RBAC blocks insufficient roles.",
        ],
        "starter_files": {
            "auth_svc.py": """import base64
import hashlib
import hmac
import json
import secrets
import time


class AuthError(Exception):
    pass


class ForbiddenError(Exception):
    pass


class AuthService:
    def __init__(self, secret: str) -> None:
        self._secret = secret.encode("utf-8")
        self._users: dict[str, dict] = {}
        self._revoked_jtis: set[str] = set()

    def hash_password(self, password: str) -> str:
        raise NotImplementedError

    def verify_password(self, password: str, stored: str) -> bool:
        raise NotImplementedError

    def register(self, username: str, password: str, role: str = "viewer") -> None:
        raise NotImplementedError

    def login(self, username: str, password: str, ttl_seconds: int = 3600) -> str:
        raise NotImplementedError

    def verify_token(self, token: str) -> dict:
        raise NotImplementedError

    def revoke_token(self, token: str) -> None:
        raise NotImplementedError

    def require_role(self, token: str, allowed_roles: set[str]) -> dict:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Salted scrypt hashing prevents identical hashes",
                "code": "svc = AuthService('super-secret-key')\nh1 = svc.hash_password('correct horse battery staple')\nh2 = svc.hash_password('correct horse battery staple')\nassert h1 != h2\nassert svc.verify_password('correct horse battery staple', h1) is True\nassert svc.verify_password('wrong-password', h1) is False",
            },
            {
                "name": "Token signature tampering and revocation rejected",
                "code": "svc = AuthService('super-secret-key')\nsvc.register('alice', 'Str0ngPass!', role='admin')\ntok = svc.login('alice', 'Str0ngPass!')\nassert svc.verify_token(tok)['sub'] == 'alice'\nassert svc.require_role(tok, {'admin'})['role'] == 'admin'\ntry:\n    svc.verify_token(tok + 'x')\n    raise AssertionError('Expected AuthError')\nexcept AuthError:\n    pass\nsvc.revoke_token(tok)\ntry:\n    svc.verify_token(tok)\n    raise AssertionError('Expected AuthError')\nexcept AuthError:\n    pass",
            },
            {
                "name": "RBAC rejects unauthorized role",
                "code": "svc = AuthService('super-secret-key')\nsvc.register('bob', 'Str0ngPass!', role='viewer')\ntok = svc.login('bob', 'Str0ngPass!')\ntry:\n    svc.require_role(tok, {'admin'})\n    raise AssertionError('Expected ForbiddenError')\nexcept ForbiddenError:\n    pass",
            },
        ],
        "code_review_rubric": [
            "Uses `hmac.compare_digest` for both password hash and signature checks.",
            "Does not reveal whether username exists during failed login.",
        ],
    },
    {
        "slug": "url-shortener",
        "topic_slug": "sql-postgresql",
        "title": "06. URL Shortener Engine",
        "difficulty": "Intermediate",
        "order_index": 6,
        "is_capstone": False,
        "xp_reward": 300,
        "language": "python",
        "github_dir": "projects/06-url-shortener",
        "description": "Build the core encoding, validation, expiration, and analytics engine for a production URL shortener using Base62 ID encoding and strict URL scheme sanitization.",
        "requirements": [
            "Implement `encode_base62(num: int) -> str` and `decode_base62(code: str) -> int`.",
            "Validate target URLs: allow only `http` or `https` schemes (block `javascript:` and `data:` XSS vectors!).",
            "Support `shorten(url, custom_alias=None, expires_at=None)`, `resolve(code, now=None)` incrementing clicks, and rejecting expired codes.",
        ],
        "constraints": [
            "Bijective Base62 encoding (`encode(decode(s)) == s` and `decode(encode(n)) == n`).",
            "Reject duplicate custom aliases with `ValueError`.",
        ],
        "acceptance_criteria": [
            "Base62 round-trips accurately including `0` and large IDs.",
            "Dangerous URL schemes (`javascript:alert(1)`) are rejected.",
            "Click counts increment on valid resolves and fail after expiration.",
        ],
        "starter_files": {
            "shortener.py": """from urllib.parse import urlparse

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(num: int) -> str:
    raise NotImplementedError


def decode_base62(code: str) -> int:
    raise NotImplementedError


class URLShortener:
    def __init__(self) -> None:
        self._by_code: dict[str, dict] = {}
        self._counter = 10000

    def shorten(self, url: str, custom_alias: str | None = None, expires_at: float | None = None) -> str:
        raise NotImplementedError

    def resolve(self, code: str, now: float | None = None) -> str:
        raise NotImplementedError

    def stats(self, code: str) -> dict:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Base62 round-trips cleanly",
                "code": "for n in [0, 1, 61, 62, 12345, 987654321]:\n    assert decode_base62(encode_base62(n)) == n",
            },
            {
                "name": "Blocks unsafe URL schemes and tracks clicks/expiration",
                "code": "s = URLShortener()\ntry:\n    s.shorten('javascript:alert(1)')\n    raise AssertionError('Expected ValueError')\nexcept ValueError:\n    pass\ncode = s.shorten('https://example.com/docs', custom_alias='docs1', expires_at=100.0)\nassert s.resolve(code, now=50.0) == 'https://example.com/docs'\nassert s.stats(code)['clicks'] == 1\ntry:\n    s.resolve(code, now=101.0)\n    raise AssertionError('Expected KeyError or ValueError')\nexcept (KeyError, ValueError):\n    pass",
            },
        ],
        "code_review_rubric": [
            "Validates both `parsed.scheme` in `{'http', 'https'}` and non-empty `parsed.netloc`.",
            "Handles duplicate custom aliases cleanly.",
        ],
    },
    {
        "slug": "job-scheduler",
        "topic_slug": "async-concurrency",
        "title": "07. Priority Job Scheduling System",
        "difficulty": "Advanced",
        "order_index": 7,
        "is_capstone": False,
        "xp_reward": 340,
        "language": "python",
        "github_dir": "projects/07-job-scheduler",
        "description": "Implement a min-heap priority job scheduler supporting delayed execution (`run_at`), priority tie-breaking, cancellation, and due-job dispatching in `O(log n)` enqueue/pop.",
        "requirements": [
            "Implement `schedule(job_id, run_at, priority=0, payload=None)`.",
            "Implement `cancel(job_id) -> bool` using lazy deletion.",
            "Implement `pop_due(now: float) -> list[dict]` returning all non-cancelled jobs with `run_at <= now` ordered by `(run_at, priority, seq)`.",
        ],
        "constraints": [
            "Use `heapq` (no full sorting of all jobs on every pop).",
            "Handle cancelled jobs without breaking heap invariants.",
        ],
        "acceptance_criteria": [
            "Future jobs remain queued until `now >= run_at`.",
            "Cancelled jobs are never returned by `pop_due`.",
            "Priority breaks ties when `run_at` matches.",
        ],
        "starter_files": {
            "scheduler.py": """import heapq


class JobScheduler:
    def __init__(self) -> None:
        self._heap: list[tuple[float, int, int, str, dict | None]] = []
        self._active: set[str] = set()
        self._seq = 0

    def schedule(self, job_id: str, run_at: float, priority: int = 0, payload: dict | None = None) -> None:
        raise NotImplementedError

    def cancel(self, job_id: str) -> bool:
        raise NotImplementedError

    def pop_due(self, now: float) -> list[dict]:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Dispatches due jobs in (run_at, priority) order",
                "code": "sch = JobScheduler()\nsch.schedule('later', run_at=20.0, priority=1)\nsch.schedule('low', run_at=10.0, priority=5)\nsch.schedule('high', run_at=10.0, priority=1)\ndue = sch.pop_due(15.0)\nassert [j['job_id'] for j in due] == ['high', 'low']\nassert [j['job_id'] for j in sch.pop_due(25.0)] == ['later']",
            },
            {
                "name": "Lazy cancellation skips removed jobs",
                "code": "sch = JobScheduler()\nsch.schedule('a', run_at=5.0)\nsch.schedule('b', run_at=5.0)\nassert sch.cancel('a') is True\nassert sch.cancel('a') is False\nassert [j['job_id'] for j in sch.pop_due(10.0)] == ['b']",
            },
        ],
        "code_review_rubric": [
            "Uses monotonic sequence counter so Python never compares payload dicts inside the heap.",
            "Handles duplicate `job_id` or missing cancellation cleanly.",
        ],
    },
    {
        "slug": "redis-rate-limiter",
        "topic_slug": "redis-caching",
        "title": "08. Redis-Backed Rate Limiter (Algorithms)",
        "difficulty": "Advanced",
        "order_index": 8,
        "is_capstone": False,
        "xp_reward": 350,
        "language": "python",
        "github_dir": "projects/08-redis-rate-limiter",
        "description": "Implement both a **Sliding Window Log** and a **Token Bucket** rate limiter with injectable clock & clean Redis-compatible store semantics so every burst/refill boundary is provably correct.",
        "requirements": [
            "Implement `SlidingWindowLimiter(limit, window_seconds)` with `allow(client_id, now) -> bool`.",
            "Implement `TokenBucketLimiter(capacity, refill_rate_per_sec)` with `allow(client_id, now, tokens=1) -> bool`.",
            "Evict expired timestamps from each client's sliding window to prevent unbounded memory growth.",
        ],
        "constraints": [
            "Accept explicit `now: float` parameter (no flaky `time.sleep` in core logic).",
            "Isolate quotas strictly per `client_id`.",
        ],
        "acceptance_criteria": [
            "Sliding window blocks the `(limit + 1)`th request within window and allows once oldest expires.",
            "Token bucket allows bursts up to `capacity` and refills smoothly at `refill_rate_per_sec`.",
        ],
        "starter_files": {
            "rate_limiter.py": """from collections import deque


class SlidingWindowLimiter:
    def __init__(self, limit: int, window_seconds: float) -> None:
        self.limit = limit
        self.window_seconds = window_seconds
        self._events: dict[str, deque[float]] = {}

    def allow(self, client_id: str, now: float) -> bool:
        raise NotImplementedError


class TokenBucketLimiter:
    def __init__(self, capacity: float, refill_rate_per_sec: float) -> None:
        self.capacity = capacity
        self.refill_rate = refill_rate_per_sec
        self._buckets: dict[str, tuple[float, float]] = {}  # client_id -> (tokens, last_ts)

    def allow(self, client_id: str, now: float, tokens: float = 1.0) -> bool:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Sliding window enforces limit and expires cleanly",
                "code": "lim = SlidingWindowLimiter(limit=3, window_seconds=10.0)\nassert lim.allow('u1', 0.0) is True\nassert lim.allow('u1', 2.0) is True\nassert lim.allow('u1', 5.0) is True\nassert lim.allow('u1', 9.0) is False\nassert lim.allow('u2', 9.0) is True  # separate client\nassert lim.allow('u1', 10.1) is True  # event at 0.0 expired",
            },
            {
                "name": "Token bucket bursts and refills properly",
                "code": "tb = TokenBucketLimiter(capacity=2, refill_rate_per_sec=1.0)\nassert tb.allow('ip1', 0.0) is True\nassert tb.allow('ip1', 0.0) is True\nassert tb.allow('ip1', 0.0) is False\nassert tb.allow('ip1', 0.5) is False\nassert tb.allow('ip1', 1.1) is True",
            },
        ],
        "code_review_rubric": [
            "Caps refilled tokens at `self.capacity`.",
            "Uses `deque.popleft()` in `O(1)` amortized time to expire old window entries.",
        ],
    },
    {
        "slug": "bg-task-processor",
        "topic_slug": "message-queues",
        "title": "09. Background Task Processing System",
        "difficulty": "Advanced",
        "order_index": 9,
        "is_capstone": False,
        "xp_reward": 360,
        "language": "python",
        "github_dir": "projects/09-bg-task-processor",
        "description": "Build a resilient task queue processor supporting idempotency keys, configurable max retries, Dead-Letter Queue (DLQ) routing for poisoned jobs, and observable execution counts.",
        "requirements": [
            "Implement `enqueue(job_id, handler_name, payload)` ignoring duplicate `job_id`s already completed (idempotency).",
            "Implement `register_handler(name, fn)` and `process_next() -> str` returning `'completed'`, `'retried'`, `'dead_lettered'`, `'duplicate'`, or `'empty'`.",
            "After `max_retries` failures, move the job into `self.dlq` with its error message.",
        ],
        "constraints": [
            "Do not drop failing jobs before retries are exhausted.",
            "Record completed `job_id`s to prevent duplicate side effects.",
        ],
        "acceptance_criteria": [
            "Transient failures succeed on retry.",
            "Permanent failures land in `dlq` with error context after `max_retries`.",
            "Re-enqueueing a completed `job_id` does not re-execute the handler.",
        ],
        "starter_files": {
            "worker.py": """from collections import deque
from collections.abc import Callable


class TaskProcessor:
    def __init__(self, max_retries: int = 2) -> None:
        self.max_retries = max_retries
        self.queue: deque[dict] = deque()
        self.dlq: list[dict] = []
        self.completed: set[str] = set()
        self._handlers: dict[str, Callable[[dict], None]] = {}

    def register_handler(self, name: str, fn: Callable[[dict], None]) -> None:
        self._handlers[name] = fn

    def enqueue(self, job_id: str, handler_name: str, payload: dict) -> bool:
        raise NotImplementedError

    def process_next(self) -> str:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Retries transient failure then succeeds idempotently",
                "code": "calls = {'n': 0}\ndef flaky(p):\n    calls['n'] += 1\n    if calls['n'] == 1:\n        raise RuntimeError('temp timeout')\ntp = TaskProcessor(max_retries=2)\ntp.register_handler('email', flaky)\ntp.enqueue('j1', 'email', {'to': 'a@b.com'})\nassert tp.process_next() == 'retried'\nassert tp.process_next() == 'completed'\nassert tp.enqueue('j1', 'email', {'to': 'a@b.com'}) is False\nassert calls['n'] == 2",
            },
            {
                "name": "Routes poisoned job to DLQ after max retries",
                "code": "def always_bad(p):\n    raise ValueError('bad payload')\ntp = TaskProcessor(max_retries=1)\ntp.register_handler('bad', always_bad)\ntp.enqueue('j2', 'bad', {})\nassert tp.process_next() == 'retried'\nassert tp.process_next() == 'dead_lettered'\nassert len(tp.dlq) == 1 and 'bad payload' in tp.dlq[0]['last_error']",
            },
        ],
        "code_review_rubric": [
            "Tracks retry attempts accurately (`attempts <= max_retries`).",
            "Handles unknown `handler_name` cleanly without crashing the worker loop.",
        ],
    },
    {
        "slug": "booking-platform",
        "topic_slug": "production-projects",
        "title": "10. Production-Grade Booking Platform (Capstone)",
        "difficulty": "Advanced",
        "order_index": 10,
        "is_capstone": True,
        "xp_reward": 600,
        "language": "python",
        "github_dir": "projects/10-booking-platform",
        "description": "Build the concurrency-safe core booking engine of a production reservation platform: half-open interval overlap checks `[start, end)`, idempotency keys, strict lifecycle state transitions (`held` → `confirmed` | `cancelled` | `expired`), hold expiration sweeping, and ownership authorization.",
        "requirements": [
            "Implement `create_hold(user_id, resource_id, start, end, idempotency_key, hold_ttl=600, now=0)` rejecting overlapping active holds/confirmations.",
            "Support half-open intervals `[start, end)` so adjacent bookings (`[10, 12)` and `[12, 14)`) do NOT conflict.",
            "Guarantee idempotency: repeating the same `idempotency_key` returns the existing booking without creating duplicates.",
            "Enforce ownership & valid transitions in `confirm(booking_id, user_id, now)` and `cancel(booking_id, user_id)`.",
            "Implement `expire_stale_holds(now) -> int` freeing expired `held` slots.",
        ],
        "constraints": [
            "Validate `start < end`.",
            "Never allow cancelling or confirming another user's booking (raise `PermissionError`).",
            "Never allow confirming an expired or cancelled booking (raise `ConflictError`).",
        ],
        "acceptance_criteria": [
            "Adjacent bookings succeed; overlapping bookings raise `ConflictError`.",
            "Idempotent retries return the exact same booking ID.",
            "Expired holds release capacity immediately after `expire_stale_holds(now)`.",
        ],
        "starter_files": {
            "booking_engine.py": """class ConflictError(Exception):
    pass


class BookingEngine:
    def __init__(self) -> None:
        self._bookings: dict[int, dict] = {}
        self._by_idem_key: dict[str, int] = {}
        self._next_id = 1

    def create_hold(
        self,
        user_id: str,
        resource_id: str,
        start: float,
        end: float,
        idempotency_key: str,
        hold_ttl: float = 600.0,
        now: float = 0.0,
    ) -> dict:
        raise NotImplementedError

    def confirm(self, booking_id: int, user_id: str, now: float = 0.0) -> dict:
        raise NotImplementedError

    def cancel(self, booking_id: int, user_id: str) -> dict:
        raise NotImplementedError

    def expire_stale_holds(self, now: float) -> int:
        raise NotImplementedError
""",
        },
        "test_cases": [
            {
                "name": "Half-open intervals allow adjacent and block overlapping bookings",
                "code": "eng = BookingEngine()\nb1 = eng.create_hold('u1', 'room-a', 10, 12, 'k1', now=0)\nb2 = eng.create_hold('u2', 'room-a', 12, 14, 'k2', now=0)\nassert b1['id'] != b2['id']\ntry:\n    eng.create_hold('u3', 'room-a', 11, 13, 'k3', now=0)\n    raise AssertionError('Expected ConflictError')\nexcept ConflictError:\n    pass",
            },
            {
                "name": "Idempotency key returns existing booking",
                "code": "eng = BookingEngine()\nb1 = eng.create_hold('u1', 'room-a', 10, 12, 'idem-abc', now=0)\nb2 = eng.create_hold('u1', 'room-a', 10, 12, 'idem-abc', now=5)\nassert b1['id'] == b2['id']",
            },
            {
                "name": "Ownership checks and hold expiration free slots properly",
                "code": "eng = BookingEngine()\nb1 = eng.create_hold('u1', 'room-a', 10, 12, 'k1', hold_ttl=60, now=0)\ntry:\n    eng.confirm(b1['id'], 'u2', now=10)\n    raise AssertionError('Expected PermissionError')\nexcept PermissionError:\n    pass\nassert eng.expire_stale_holds(now=61) == 1\nb2 = eng.create_hold('u2', 'room-a', 10, 12, 'k2', now=61)\nassert eng.confirm(b2['id'], 'u2', now=65)['status'] == 'confirmed'",
            },
        ],
        "code_review_rubric": [
            "Checks half-open overlap condition cleanly: `existing['start'] < end and start < existing['end']`.",
            "Separates conflict, validation, and authorization errors distinctly.",
            "Handles expired-at-confirm-time even if sweep hasn't run yet.",
        ],
    },
]
