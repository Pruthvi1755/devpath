"""Topics 12-22: Testing, Concurrency, Redis, Queues, Security, DevOps, Cloud, Observability, System Design, Production & Interviews."""

TOPICS_PART_2 = [
    {
        "slug": "testing-debugging",
        "title": "Testing & Debugging",
        "category": "Quality",
        "tier": 6,
        "order_index": 12,
        "difficulty": "Intermediate",
        "estimated_hours": 18,
        "xp_reward": 210,
        "pos_x": 0,
        "pos_y": 1480,
        "prerequisites": ["architecture-clean-code"],
        "summary": "Build confidence with pytest fixtures, parametrization, mocking boundaries, FastAPI integration tests, property-based testing, and systematic debugging.",
        "subtopics": [
            {"key": "test-pyramid", "title": "Unit, Integration & End-to-End Test Strategy", "minutes": 45},
            {"key": "pytest-core", "title": "pytest Fixtures, Parametrize, Marks & Conftest Scopes", "minutes": 90},
            {"key": "api-testing", "title": "Testing FastAPI with TestClient/AsyncClient & Isolated Test DBs", "minutes": 75},
            {"key": "mocking", "title": "Fakes, Stubs & Mocks (unittest.mock / monkeypatch)", "minutes": 60},
            {"key": "debugging", "title": "Systematic Debugging, pdb/breakpoint(), Tracebacks & Bisect", "minutes": 60},
        ],
        "detailed_notes": """### Test Behavior, Not Implementation Details
Good tests survive refactoring. Assert observable outputs, DB state changes, and HTTP status codes rather than asserting private helper call counts.

### The Testing Pyramid for Backends
- **Unit tests (many, fast)**: pure business rules, parsers, pricing math, edge cases.
- **Integration tests (focused)**: FastAPI routes + real test database + migrations verifying SQL queries, constraints, and serialization.
- **E2E tests (few)**: critical user journeys (signup → booking → confirmation).

### Arrange–Act–Assert (AAA)
Keep every test clean with three phases: set up preconditions, invoke one action, verify the expected outcome. Test boundary values (`0`, `-1`, empty list, duplicate key, unauthorized user).""",
        "code_snippets": [
            {
                "title": "Parametrized pytest covering boundary cases cleanly",
                "language": "python",
                "code": """import pytest

@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("200", True),
        ("404", False),
        ("500", False),
        ("299", True),
    ],
)
def test_is_success_status(raw: str, expected: bool) -> None:
    assert is_success_status(int(raw)) is expected
""",
            },
        ],
        "common_mistakes": [
            "Mocking the database session internals so tests pass even when the SQL query is completely broken.",
            "Writing flaky tests dependent on `time.sleep()`, real wall-clock dates, or live third-party HTTP APIs.",
            "Sharing mutable global state between tests so execution order affects results.",
            "Only testing the 'happy path' and ignoring 401/403/404/409/422 edge cases.",
        ],
        "real_world_applications": [
            "Gating every pull request in GitHub Actions with `ruff` + `alembic upgrade head` + `pytest`.",
            "Writing a failing reproduction test *first* before fixing a production bug so it never regresses.",
        ],
        "youtube_tutorials": [
            {"title": "Pixegami — PyTest REST API Integration Testing", "channel": "Pixegami", "url": "https://www.youtube.com/results?search_query=Pixegami+PyTest+REST+API+integration+testing"},
            {"title": "Pytest Full Course — Fixtures & Parametrization", "channel": "Automation Step by Step", "url": "https://www.youtube.com/results?search_query=pytest+tutorial+beginners+fixtures+parametrize"},
        ],
        "official_docs": [
            {"title": "pytest Official Documentation", "url": "https://docs.pytest.org/en/stable/"},
            {"title": "FastAPI Testing Guide", "url": "https://fastapi.tiangolo.com/tutorial/testing/"},
        ],
        "practice_exercises": [
            {"title": "Edge Case Suite", "prompt": "Write parametrized tests covering empty input, negative amounts, unicode text, and duplicate inserts."},
            {"title": "Dependency Override", "prompt": "Use `app.dependency_overrides[get_db]` to isolate FastAPI tests against a fresh database per test."},
        ],
        "completion_criteria": [
            "Write isolated pytest fixtures with teardown cleanup.",
            "Test happy path plus auth, validation, and conflict error paths for an API endpoint.",
        ],
        "revision_questions": [
            {"q": "What is the risk of mocking too much in unit tests?", "a": "Tests verify your mocks rather than real integration behavior, letting broken SQL queries or contract mismatches slip to production."},
            {"q": "How do you prevent order-dependent tests?", "a": "Use isolated function-scoped fixtures that roll back transactions or create fresh DB state per test."},
        ],
    },
    {
        "slug": "async-concurrency",
        "title": "Asynchronous Programming & Concurrency",
        "category": "Systems",
        "tier": 6,
        "order_index": 13,
        "difficulty": "Advanced",
        "estimated_hours": 22,
        "xp_reward": 260,
        "pos_x": 620,
        "pos_y": 1298,
        "prerequisites": ["os-networking", "fastapi-stack"],
        "summary": "Choose accurately between asyncio, threading, and multiprocessing; understand the Python GIL, event loops, backpressure, semaphores, and graceful cancellation.",
        "subtopics": [
            {"key": "gil-models", "title": "Concurrency vs Parallelism & the Python GIL", "minutes": 60},
            {"key": "asyncio-loop", "title": "Event Loop, Coroutines, Tasks, gather & TaskGroup (3.11+)", "minutes": 90},
            {"key": "sync-primitives", "title": "Locks, Semaphores, Queues, Timeouts & Cancellation", "minutes": 90},
            {"key": "threads-procs", "title": "ThreadPoolExecutor vs ProcessPoolExecutor", "minutes": 75},
            {"key": "backpressure", "title": "Bounded Concurrency, Rate Limits & Graceful Shutdown", "minutes": 60},
        ],
        "detailed_notes": """### Choosing the Right Python Concurrency Model
| Workload | Best Tool | Why |
|---|---|---|
| High-concurrency network I/O (1,000+ sockets) | `asyncio` | Tiny coroutine overhead; single-threaded event loop |
| Blocking C/sync I/O libraries | `ThreadPoolExecutor` | Releases GIL while waiting on OS I/O |
| CPU-bound computation (image/crypto/ML) | `ProcessPoolExecutor` | Separate interpreter processes bypass the GIL |

### Bounded Concurrency
Never launch `asyncio.gather(*(fetch(u) for u in ten_thousand_urls))` without a `Semaphore`. Unlimited fan-out exhausts file descriptors and DDoSes your own downstream database or external API.""",
        "code_snippets": [
            {
                "title": "Bounded async fan-out with Semaphore and timeout",
                "language": "python",
                "code": """import asyncio

async def fetch_all(urls: list[str], max_concurrent: int = 10) -> list[str]:
    sem = asyncio.Semaphore(max_concurrent)

    async def worker(url: str) -> str:
        async with sem:
            async with asyncio.timeout(5.0):
                await asyncio.sleep(0.05)  # Replace with httpx.AsyncClient.get
                return f"ok:{url}"

    async with asyncio.TaskGroup() as tg:
        tasks = [tg.create_task(worker(u)) for u in urls]
    return [t.result() for t in tasks]
""",
            },
        ],
        "common_mistakes": [
            "Creating coroutines and forgetting `await` (nothing executes, only emits a RuntimeWarning).",
            "Calling `asyncio.run()` inside an already-running event loop (e.g., inside FastAPI or pytest-asyncio).",
            "Swallowing `asyncio.CancelledError` in a bare `except Exception` or `BaseException` block, breaking shutdown.",
            "Using `asyncio` to speed up CPU-heavy Python loops (it actually runs sequentially on one core).",
        ],
        "real_world_applications": [
            "Parallelizing microservice API fan-out calls to cut p99 latency from 900ms to 200ms.",
            "Building cron/interval job schedulers with priority queues and concurrency caps.",
        ],
        "youtube_tutorials": [
            {"title": "Corey Schafer — Python AsyncIO Complete Guide", "channel": "Corey Schafer", "url": "https://www.youtube.com/results?search_query=Corey+Schafer+Python+AsyncIO+complete+guide"},
            {"title": "Complete Async Python Course — TaskGroups & Semaphores", "channel": "Coding-Crashkurse", "url": "https://www.youtube.com/results?search_query=Complete+Async+Python+Course+TaskGroup+Semaphore"},
        ],
        "official_docs": [
            {"title": "Python asyncio Official Docs", "url": "https://docs.python.org/3/library/asyncio.html"},
            {"title": "Python concurrent.futures Docs", "url": "https://docs.python.org/3/library/concurrent.futures.html"},
        ],
        "practice_exercises": [
            {"title": "Bounded Worker Pool", "prompt": "Implement an `asyncio.Queue` producer/consumer pipeline with 3 workers and graceful sentinel shutdown."},
        ],
        "completion_criteria": [
            "Explain when to pick `asyncio` vs `threading` vs `multiprocessing`.",
            "Complete the Job Scheduling System assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "Why doesn't multithreading speed up pure-Python CPU-bound math?", "a": "The Global Interpreter Lock (GIL) allows only one thread to execute Python bytecode at a time in standard CPython."},
            {"q": "How does `asyncio.Semaphore` protect downstream APIs?", "a": "It bounds the maximum number of coroutines inside a critical section simultaneously, applying backpressure."},
        ],
    },
    {
        "slug": "redis-caching",
        "title": "Redis & Caching Strategies",
        "category": "Data Layer",
        "tier": 6,
        "order_index": 14,
        "difficulty": "Intermediate",
        "estimated_hours": 16,
        "xp_reward": 220,
        "pos_x": 930,
        "pos_y": 1298,
        "prerequisites": ["sql-postgresql", "fastapi-stack"],
        "summary": "Cut database load and p99 latency using Redis data structures, cache-aside patterns, TTL jitter, invalidation strategies, and atomic Lua rate limiters.",
        "subtopics": [
            {"key": "data-structures", "title": "Strings, Hashes, Lists, Sets, Sorted Sets & Streams", "minutes": 75},
            {"key": "patterns", "title": "Cache-Aside, Read-Through, Write-Through & Write-Behind", "minutes": 60},
            {"key": "failure-modes", "title": "Thundering Herd (Stampede), Cache Penetration & Avalanche", "minutes": 75},
            {"key": "eviction-persistence", "title": "TTL, Eviction Policies (LRU/LFU), RDB vs AOF", "minutes": 60},
            {"key": "rate-limiting", "title": "Rate Limiting: Fixed Window, Sliding Window & Token Bucket", "minutes": 75},
        ],
        "detailed_notes": """### Cache-Aside Pattern
1. Check Redis for `user:{id}`.
2. On **cache hit**, return immediately (sub-millisecond).
3. On **cache miss**, query PostgreSQL, write to Redis with a TTL (`EX 300 + random jitter`), and return.
4. On **write/update**, update PostgreSQL first, then **delete** (invalidate) the cache key rather than overwriting it to avoid stale race overwrites.

### Three Classic Cache Failure Modes
- **Avalanche**: thousands of keys expire at the exact same second → add random TTL jitter (`ttl * random(0.85, 1.15)`).
- **Stampede (Hot Key)**: one viral key expires and 5,000 requests hit Postgres simultaneously → singleflight lock or stale-while-revalidate.
- **Penetration**: attackers query nonexistent IDs (`id=-999`) bypassing cache → cache negative sentinel values with a short TTL.""",
        "code_snippets": [
            {
                "title": "Atomic token/fixed-window rate limit check in Redis",
                "language": "python",
                "code": """def is_allowed(redis_client, key: str, limit: int, window_seconds: int) -> bool:
    pipe = redis_client.pipeline()
    pipe.incr(key)
    pipe.expire(key, window_seconds, nx=True)
    count, _ = pipe.execute()
    return count <= limit
""",
            },
        ],
        "common_mistakes": [
            "Running `KEYS *` in production Redis (blocks the single-threaded event loop!). Use `SCAN` instead.",
            "Setting no TTL on cached keys, silently filling RAM until Redis hits `OOM` or evicts critical session keys.",
            "Sharing the same Redis instance for both evictable cache and durable queue/lock data.",
            "Treating Redis rate-limit counters as non-atomic `GET` then `SET` (race condition under concurrency).",
        ],
        "real_world_applications": [
            "Distributed API rate limiting protecting endpoints from abuse and noisy neighbors.",
            "Leaderboards (`ZADD`/`ZREVRANGE`), session stores, and hot roadmap/catalog response caching.",
        ],
        "youtube_tutorials": [
            {"title": "Redis Crash Course — Data Structures & Caching", "channel": "freeCodeCamp / Traversy", "url": "https://www.youtube.com/results?search_query=Redis+crash+course+data+structures+caching"},
            {"title": "ByteByteGo — Rate Limiter Design", "channel": "ByteByteGo", "url": "https://www.youtube.com/results?search_query=ByteByteGo+rate+limiter+token+bucket+sliding+window"},
        ],
        "official_docs": [
            {"title": "Redis Official Documentation", "url": "https://redis.io/docs/latest/"},
            {"title": "Redis Commands Reference", "url": "https://redis.io/docs/latest/commands/"},
        ],
        "practice_exercises": [
            {"title": "Sliding Window Log", "prompt": "Design a sliding-window rate limiter using Redis Sorted Sets (`ZREMRANGEBYSCORE`, `ZADD`, `ZCARD`)."},
        ],
        "completion_criteria": [
            "Explain cache avalanche, stampede, and penetration and mitigate each.",
            "Complete the Redis-Backed Rate Limiter assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "Why delete the cache key on update instead of updating it?", "a": "Concurrent writers can interleave DB writes and cache overwrites, leaving stale data cached until TTL. Deleting ensures the next reader fetches fresh DB state."},
            {"q": "Why is `KEYS *` forbidden in production Redis?", "a": "Redis executes commands on a single main thread; `KEYS *` is `O(n)` and blocks all clients while scanning the entire keyspace."},
        ],
    },
    {
        "slug": "message-queues",
        "title": "Message Queues & Background Workers",
        "category": "Distributed Systems",
        "tier": 7,
        "order_index": 15,
        "difficulty": "Advanced",
        "estimated_hours": 20,
        "xp_reward": 260,
        "pos_x": 775,
        "pos_y": 1480,
        "prerequisites": ["async-concurrency", "redis-caching"],
        "summary": "Decouple slow or unreliable work off the HTTP request path using Redis/RabbitMQ/Kafka, Celery/workers, retries with backoff, DLQs, and idempotent consumers.",
        "subtopics": [
            {"key": "sync-vs-async", "title": "When to Offload Work: Request Path vs Async Jobs", "minutes": 45},
            {"key": "broker-models", "title": "Work Queues (Celery/RabbitMQ/Redis) vs Event Logs (Kafka)", "minutes": 90},
            {"key": "delivery-semantics", "title": "At-Most-Once, At-Least-Once & Idempotent Consumers", "minutes": 75},
            {"key": "retries-dlq", "title": "Exponential Backoff + Jitter, Poison Pills & Dead-Letter Queues", "minutes": 75},
            {"key": "outbox", "title": "Transactional Outbox Pattern (Avoiding Dual-Write Bugs)", "minutes": 60},
        ],
        "detailed_notes": """### Assume At-Least-Once Delivery
Networks drop ACKs. Brokers redeliver messages when workers crash right after processing. Therefore, **every background consumer MUST be idempotent**—running the same `job_id` twice must produce the same result without double-charging a card or sending two identical receipts.

### The Dual-Write Bug & Outbox Pattern
Writing to PostgreSQL *and* publishing to Redis/Kafka in the same request handler can partially fail (DB commits, broker unreachable). Fix it with the **Transactional Outbox Pattern**: insert the event into an `outbox` table inside the *same* DB transaction; a separate relay publishes pending outbox rows to the broker and marks them sent.""",
        "code_snippets": [
            {
                "title": "Exponential backoff with full jitter (prevents retry storms)",
                "language": "python",
                "code": """import random

def compute_backoff(attempt: int, base: float = 0.5, cap: float = 60.0) -> float:
    exp_delay = min(cap, base * (2 ** attempt))
    return random.uniform(0.0, exp_delay)
""",
            },
        ],
        "common_mistakes": [
            "Passing giant binary payloads directly through the queue instead of storing in object storage and sending a reference key.",
            "Retrying non-transient errors (invalid email format, 400 Bad Request) forever instead of routing directly to a Dead-Letter Queue (DLQ).",
            "Acknowledging (`ACK`) a message *before* processing finishes, silently dropping work on worker crash.",
            "Forgetting to handle duplicate deliveries (non-idempotent consumers).",
        ],
        "real_world_applications": [
            "Sending confirmation emails, generating PDF invoices, transcoding media, and dispatching webhooks.",
            "Event-driven architectures decoupling order placement from inventory, billing, and notifications.",
        ],
        "youtube_tutorials": [
            {"title": "Celery & Redis Background Tasks with FastAPI", "channel": "Various", "url": "https://www.youtube.com/results?search_query=FastAPI+Celery+Redis+background+tasks+tutorial"},
            {"title": "Kafka vs RabbitMQ vs Redis Streams", "channel": "ByteByteGo", "url": "https://www.youtube.com/results?search_query=ByteByteGo+message+queues+Kafka+RabbitMQ"},
        ],
        "official_docs": [
            {"title": "Celery Documentation", "url": "https://docs.celeryq.dev/en/stable/"},
            {"title": "RabbitMQ Tutorials", "url": "https://www.rabbitmq.com/tutorials"},
        ],
        "practice_exercises": [
            {"title": "DLQ Flow", "prompt": "Implement a task worker that retries transient failures up to `max_retries` and moves poisoned jobs to a dead-letter queue."},
        ],
        "completion_criteria": [
            "Explain the transactional outbox pattern and why dual writes fail.",
            "Complete the Background Task Processing System assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "What is a Dead-Letter Queue (DLQ)?", "a": "A quarantine queue for messages that repeatedly fail processing so engineers can inspect, fix, and replay them without blocking healthy jobs."},
            {"q": "Why add jitter to exponential backoff?", "a": "Without jitter, thousands of clients retrying after an outage wake up in synchronized waves and knock the recovering service down again."},
        ],
    },
    {
        "slug": "app-security",
        "title": "Application Security",
        "category": "Security & Identity",
        "tier": 7,
        "order_index": 16,
        "difficulty": "Advanced",
        "estimated_hours": 18,
        "xp_reward": 240,
        "pos_x": 310,
        "pos_y": 1480,
        "prerequisites": ["auth-authz", "sql-postgresql"],
        "summary": "Harden APIs against OWASP Top 10 & API Top 10: SQLi, XSS, CSRF, SSRF, command injection, unsafe code execution, secrets management, and security headers.",
        "subtopics": [
            {"key": "owasp-api", "title": "OWASP Top 10 & API Security Top 10 (BOLA/IDOR, Injection, SSRF)", "minutes": 90},
            {"key": "input-output", "title": "Parameterized SQL, Output Encoding & Preventing Command Injection", "minutes": 75},
            {"key": "sandboxing", "title": "Container Isolation & Never Running Arbitrary Code on the Host", "minutes": 60},
            {"key": "secrets-deps", "title": "Secrets Hygiene, Encryption at Rest (Fernet/KMS) & Dependency Audits", "minutes": 60},
            {"key": "headers-rate", "title": "CSP, HSTS, X-Content-Type-Options, Rate Limiting & Audit Logs", "minutes": 45},
        ],
        "detailed_notes": """### Defense in Depth
Never rely on a single check. Combine strict input validation (Pydantic), parameterized queries (SQLAlchemy bound params), server-side ownership checks, rate limits, encrypted tokens at rest, and container sandboxing.

### Never Run Untrusted Code on the Host
Using `eval()`, `exec()`, or `subprocess.run(["python", user_file])` on the application host allows trivial Remote Code Execution (reading `.env`, pivoting into internal databases, wiping disk). Always execute user code inside ephemeral, **non-root**, **network-disabled**, **read-only**, **CPU/memory/PID-limited** containers (or gVisor/Firecracker microVMs in multi-tenant production).

### Preventing Command Injection & SSRF
- Never pass `shell=True` with user input in `subprocess`. Pass an argument list (`["git", "status"]`).
- When fetching user-supplied URLs, validate scheme (`https` only), resolve DNS, and block private/loopback/metadata IP ranges (`127.0.0.0/8`, `10.0.0.0/8`, `169.254.169.254`).""",
        "code_snippets": [
            {
                "title": "Safe parameterized SQL vs vulnerable string interpolation",
                "language": "python",
                "code": """from sqlalchemy import text

# SAFE — bound parameter prevents SQL injection
row = db.execute(text("SELECT id, username FROM users WHERE email = :email"), {"email": user_email}).first()

# NEVER DO THIS: f"SELECT id FROM users WHERE email = '{user_email}'"
""",
            },
        ],
        "common_mistakes": [
            "Using string formatting/f-strings to build SQL queries or shell commands.",
            "Returning full Python stack traces in production HTTP 500 responses.",
            "Logging passwords, `Authorization` headers, or OAuth tokens in plain text.",
            "Running Docker containers as `root` with unnecessary capabilities.",
        ],
        "real_world_applications": [
            "Hardening DevPath's own sandbox runner with `--network none --read-only --cap-drop ALL --pids-limit 64`.",
            "Running automated dependency vulnerability scanning (`pip-audit`, `npm audit`, Dependabot) in CI.",
        ],
        "youtube_tutorials": [
            {"title": "OWASP Top 10 & API Security Explained", "channel": "Various", "url": "https://www.youtube.com/results?search_query=OWASP+Top+10+API+security+backend+engineers"},
            {"title": "Docker Security Hardening Basics", "channel": "Various", "url": "https://www.youtube.com/results?search_query=Docker+container+security+non-root+seccomp+cap-drop"},
        ],
        "official_docs": [
            {"title": "OWASP API Security Top 10", "url": "https://owasp.org/API-Security/"},
            {"title": "OWASP Cheat Sheet Series", "url": "https://cheatsheetseries.owasp.org/"},
        ],
        "practice_exercises": [
            {"title": "Security Audit", "prompt": "Review an endpoint accepting a filename and webhook URL; fix path traversal (`../`) and SSRF risks."},
        ],
        "completion_criteria": [
            "Explain how parameterized queries stop SQL injection at the protocol level.",
            "List 5 Linux/Docker hardening flags used when isolating untrusted code.",
        ],
        "revision_questions": [
            {"q": "Why doesn't escaping quotes manually match parameterized queries for SQL safety?", "a": "Parameterized queries send SQL structure and data values separately at the driver/protocol level so data can never be parsed as SQL syntax."},
            {"q": "What is SSRF and why is `169.254.169.254` dangerous on cloud VMs?", "a": "Server-Side Request Forgery tricks the server into fetching internal URLs; `169.254.169.254` is the cloud instance metadata endpoint that can expose IAM credentials."},
        ],
    },
    {
        "slug": "docker-cicd",
        "title": "Docker & CI/CD Pipelines",
        "category": "Infrastructure",
        "tier": 7,
        "order_index": 17,
        "difficulty": "Intermediate",
        "estimated_hours": 18,
        "xp_reward": 230,
        "pos_x": 465,
        "pos_y": 1662,
        "prerequisites": ["linux-terminal", "testing-debugging"],
        "summary": "Containerize multi-service stacks cleanly with multi-stage Dockerfiles, Compose healthchecks, layer caching, and automated GitHub Actions CI/CD workflows.",
        "subtopics": [
            {"key": "docker-core", "title": "Images, Layers, Build Caching, Volumes & Bridge Networks", "minutes": 75},
            {"key": "multistage", "title": "Multi-Stage Dockerfiles, Slim/Alpine Bases & Non-Root Users", "minutes": 60},
            {"key": "compose", "title": "Docker Compose Orchestration, Healthchecks & Env Config", "minutes": 75},
            {"key": "github-actions", "title": "GitHub Actions: Lint, Migrate, Test, Build & Security Scan", "minutes": 90},
            {"key": "deploy-strategies", "title": "Rolling, Blue-Green & Canary Deployments + Rollbacks", "minutes": 45},
        ],
        "detailed_notes": """### Optimize Docker Layer Caching
Docker caches each instruction layer. Copy `requirements.txt` (or `package-lock.json`) and install dependencies *before* `COPY . .` so everyday source edits don't trigger full dependency reinstalls.

### Multi-Stage Builds
Compile frontend bundles or Python wheels in a builder stage, then copy *only* runtime artifacts into a minimal image (`nginx:alpine` or `python:3.12-slim`). Smaller images pull faster and drastically reduce attack surface.

### CI Must Be Fast & Deterministic
Every push to `main` and every pull request should run: lint (`ruff`), typecheck (`tsc --noEmit`), database migrations (`alembic upgrade head`), automated tests (`pytest`), and production image/bundle build.""",
        "code_snippets": [
            {
                "title": "Multi-stage Vite + Nginx production Dockerfile",
                "language": "bash",
                "code": """FROM node:20-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:1.27-alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
""",
            },
        ],
        "common_mistakes": [
            "Forgetting `.dockerignore`, copying gigabytes of `node_modules/` or `.git/` or `.env` secrets into the image.",
            "Using `:latest` tags in production deployments instead of immutable SHA/semver tags.",
            "Using `depends_on:` in Compose without `condition: service_healthy`, causing API boot races against Postgres.",
            "Passing secret values via Docker `ENV` or `ARG` (baked permanently into image layers).",
        ],
        "real_world_applications": [
            "Reproducible local environments matching CI/production (`docker compose up`).",
            "DevPath's own `.github/workflows/ci.yml` automating backend pytest, ruff, migrations, and frontend build.",
        ],
        "youtube_tutorials": [
            {"title": "Docker Full Course for Beginners", "channel": "freeCodeCamp / TechWorld with Nana", "url": "https://www.youtube.com/results?search_query=Docker+tutorial+multi-stage+Docker+Compose+CI+CD"},
            {"title": "FastAPI GitHub Actions Docker CI/CD", "channel": "Various", "url": "https://www.youtube.com/results?search_query=FastAPI+GitHub+Actions+Docker+CI+CD"},
        ],
        "official_docs": [
            {"title": "Docker Official Docs", "url": "https://docs.docker.com/"},
            {"title": "GitHub Actions Documentation", "url": "https://docs.github.com/en/actions"},
        ],
        "practice_exercises": [
            {"title": "Shrink an Image", "prompt": "Convert a single-stage Python Dockerfile to a multi-stage non-root build and compare image sizes."},
        ],
        "completion_criteria": [
            "Write a cached multi-stage Dockerfile with a `.dockerignore` and non-root user.",
            "Read and modify a GitHub Actions CI workflow that gates merges on tests.",
        ],
        "revision_questions": [
            {"q": "Why copy `requirements.txt` before `COPY . .`?", "a": "To keep the expensive dependency installation layer cached across builds when only application source code changes."},
            {"q": "Difference between `depends_on: [postgres]` and `condition: service_healthy`?", "a": "Plain `depends_on` only waits for container start, not for PostgreSQL to finish initialization and accept connections."},
        ],
    },
    {
        "slug": "cloud-deployment",
        "title": "Cloud Computing & Deployment",
        "category": "Infrastructure",
        "tier": 8,
        "order_index": 18,
        "difficulty": "Advanced",
        "estimated_hours": 18,
        "xp_reward": 230,
        "pos_x": 310,
        "pos_y": 1844,
        "prerequisites": ["docker-cicd", "app-security"],
        "summary": "Deploy resilient backend services across reverse proxies, TLS, managed databases, object storage, IAM least-privilege, auto-scaling, and backups.",
        "subtopics": [
            {"key": "cloud-primitives", "title": "Compute (Containers/VMs/Serverless), Managed DBs & Object Storage (S3)", "minutes": 75},
            {"key": "vpc-iam", "title": "VPCs, Public vs Private Subnets, Security Groups & Least-Privilege IAM", "minutes": 75},
            {"key": "tls-lb", "title": "Load Balancers, Reverse Proxies (Nginx/Caddy), DNS & Automated TLS", "minutes": 60},
            {"key": "backups-secrets", "title": "Secrets Manager, Point-in-Time Recovery (PITR) & Disaster Recovery", "minutes": 60},
            {"key": "cost-scaling", "title": "Horizontal Autoscaling, Stateless Apps & Cloud Cost Guardrails", "minutes": 45},
        ],
        "detailed_notes": """### Keep Application Servers Stateless
Store uploaded files in S3-compatible object storage, sessions in Redis, and persistent state in PostgreSQL. Stateless containers can restart, scale horizontally from 2 to 20 replicas, and survive instance failures without losing user data.

### Network Segmentation
Only load balancers/reverse proxies sit in public subnets accepting ports 80/443. Application containers, PostgreSQL, and Redis live in **private subnets** unreachable from the public internet.

### Backups You Never Test Are Wishes
Automate daily backups + WAL archiving for Point-in-Time Recovery, and regularly test restoring into a staging database to verify integrity and measure Recovery Time Objective (RTO).""",
        "code_snippets": [
            {
                "title": "Hardened Nginx reverse proxy headers for FastAPI",
                "language": "bash",
                "code": """location /api/ {
    proxy_pass http://backend:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 30s;
}
""",
            },
        ],
        "common_mistakes": [
            "Exposing PostgreSQL (`5432`) or Redis (`6379`) directly to `0.0.0.0/0`.",
            "Saving user uploads to the container's ephemeral filesystem (wiped on every redeploy).",
            "Using root cloud credentials instead of scoped IAM roles.",
            "Deploying without readiness/liveness health check endpoints.",
        ],
        "real_world_applications": [
            "Hosting production APIs behind Cloudflare/ALB + HTTPS + managed Postgres + Redis + S3.",
            "Implementing zero-downtime backward-compatible database migrations (expand-and-contract pattern).",
        ],
        "youtube_tutorials": [
            {"title": "Cloud Architecture & Deployment Fundamentals", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=AWS+cloud+fundamentals+VPC+IAM+RDS+S3+backend"},
            {"title": "Nginx Reverse Proxy & HTTPS Deployment", "channel": "Various", "url": "https://www.youtube.com/results?search_query=Nginx+reverse+proxy+FastAPI+Docker+HTTPS"},
        ],
        "official_docs": [
            {"title": "AWS Architecture Center", "url": "https://aws.amazon.com/architecture/"},
            {"title": "MDN — Deploying Web Apps & HTTPS", "url": "https://developer.mozilla.org/en-US/docs/Learn_web_development"},
        ],
        "practice_exercises": [
            {"title": "Expand-Contract Migration", "prompt": "Plan the zero-downtime 3-step deployment to rename a non-null column on a live 50M-row table."},
        ],
        "completion_criteria": [
            "Draw a public/private subnet diagram for a FastAPI + Postgres + Redis production deployment.",
            "Explain liveness vs readiness probes and expand-and-contract schema migrations.",
        ],
        "revision_questions": [
            {"q": "Difference between a liveness probe and a readiness probe?", "a": "Liveness checks if the process is hung and should be restarted; readiness checks if dependencies are ready so the load balancer routes traffic to it."},
            {"q": "Why should uploaded files go to S3 instead of local disk?", "a": "Container disks are ephemeral and unshared across replicas, so local uploads disappear on restart and break horizontal scaling."},
        ],
    },
    {
        "slug": "observability",
        "title": "Logging, Monitoring & Observability",
        "category": "Reliability",
        "tier": 8,
        "order_index": 19,
        "difficulty": "Advanced",
        "estimated_hours": 14,
        "xp_reward": 210,
        "pos_x": 620,
        "pos_y": 1844,
        "prerequisites": ["docker-cicd", "message-queues"],
        "summary": "Diagnose production failures rapidly using structured JSON logs, correlation IDs, Prometheus metrics (RED/USE), p95/p99 latency, OpenTelemetry traces, and SLO alerts.",
        "subtopics": [
            {"key": "three-pillars", "title": "Logs, Metrics & Distributed Traces (The Three Pillars)", "minutes": 60},
            {"key": "structured-logs", "title": "Structured JSON Logging, Request IDs & Redacting Secrets", "minutes": 60},
            {"key": "metrics-red", "title": "Prometheus RED Metrics (Rate, Errors, Duration) & Percentiles", "minutes": 75},
            {"key": "tracing-otel", "title": "OpenTelemetry Context Propagation Across HTTP & Workers", "minutes": 60},
            {"key": "slos-alerts", "title": "SLIs, SLOs, Error Budgets & Actionable Alerting", "minutes": 60},
        ],
        "detailed_notes": """### Averages Lie — Always Track p95 / p99
If 99 requests take 10ms and 1 request takes 10,000ms, the average looks okay (~110ms) while your most active users wait 10 seconds. Use histograms to measure **p50, p95, and p99** latency.

### Correlation IDs Save Hours
Assign a `X-Request-ID` UUID at the API edge, emit it in every structured JSON log line, and forward it into downstream HTTP calls and background job payloads. One grep reconstructs the entire story of a failed request.

### Alert on Symptoms, Not Noise
Page humans when user-facing **SLOs** burn fast (high error rate or latency), not because CPU briefly hit 80% during a healthy batch job.""",
        "code_snippets": [
            {
                "title": "Structured JSON log event with request context",
                "language": "python",
                "code": """import json, logging, time

logger = logging.getLogger("devpath")

def log_request(request_id: str, method: str, path: str, status: int, start: float) -> None:
    payload = {
        "event": "http_request",
        "request_id": request_id,
        "method": method,
        "path": path,
        "status": status,
        "duration_ms": round((time.perf_counter() - start) * 1000, 2),
    }
    logger.info(json.dumps(payload))
""",
            },
        ],
        "common_mistakes": [
            "Using high-cardinality labels (like `user_id` or raw URL paths with UUIDs) in Prometheus metrics, exploding memory.",
            "Logging raw request bodies containing passwords, tokens, or credit card numbers.",
            "Alerting on noisy transient blips until engineers mute alerts completely (alert fatigue).",
        ],
        "real_world_applications": [
            "Grafana dashboards monitoring FastAPI request throughput, error budget burn, DB pool saturation, and Redis hit rate.",
            "Distributed tracing pinpointing a single slow SQL query inside a multi-service checkout flow.",
        ],
        "youtube_tutorials": [
            {"title": "Prometheus, Grafana & OpenTelemetry Crash Course", "channel": "Various", "url": "https://www.youtube.com/results?search_query=Prometheus+Grafana+OpenTelemetry+FastAPI+observability"},
        ],
        "official_docs": [
            {"title": "OpenTelemetry Documentation", "url": "https://opentelemetry.io/docs/"},
            {"title": "Prometheus Documentation", "url": "https://prometheus.io/docs/introduction/overview/"},
            {"title": "Google SRE Book — Monitoring & SLOs", "url": "https://sre.google/sre-book/table-of-contents/"},
        ],
        "practice_exercises": [
            {"title": "Correlation Middleware", "prompt": "Write FastAPI middleware that reads/generates `X-Request-ID`, attaches it to response headers, and logs latency in JSON."},
        ],
        "completion_criteria": [
            "Explain why `user_id` should live in logs/traces rather than Prometheus metric labels.",
            "Define an SLI, SLO, and alert threshold for a REST API.",
        ],
        "revision_questions": [
            {"q": "What are the RED metrics?", "a": "Rate (requests/sec), Errors (failed requests/sec), and Duration (latency distribution/percentiles)."},
            {"q": "Why is high cardinality dangerous in time-series metrics?", "a": "Every unique label combination creates a separate time series in memory, causing OOM crashes in Prometheus."},
        ],
    },
    {
        "slug": "system-design",
        "title": "System Design & Distributed Systems",
        "category": "Distributed Systems",
        "tier": 8,
        "order_index": 20,
        "difficulty": "Advanced",
        "estimated_hours": 30,
        "xp_reward": 320,
        "pos_x": 465,
        "pos_y": 2026,
        "prerequisites": ["redis-caching", "message-queues", "cloud-deployment"],
        "summary": "Reason through scale, trade-offs, consistency models, sharding, replication, consistent hashing, circuit breakers, and end-to-end architecture blueprints.",
        "subtopics": [
            {"key": "estimation-framework", "title": "System Design Framework & Back-of-the-Envelope Estimates", "minutes": 60},
            {"key": "replication-sharding", "title": "Read Replicas, Replication Lag, Partitioning & Sharding", "minutes": 90},
            {"key": "consistency-cap", "title": "CAP Theorem, PACELC, Eventual Consistency & Quorum Reads", "minutes": 90},
            {"key": "resilience", "title": "Timeouts, Retries, Circuit Breakers, Bulkheads & Load Shedding", "minutes": 75},
            {"key": "blueprints", "title": "Case Studies: URL Shortener, Rate Limiter, Feed, Chat & Booking System", "minutes": 150},
        ],
        "detailed_notes": """### Every Design Decision Is a Trade-Off
Senior backend engineers never say "always use microservices" or "always use NoSQL." Frame choices around requirements: QPS, read/write ratio, p99 target, consistency needs, failure tolerance, and team size.

### A Reliable 4-Step System Design Process
1. **Clarify functional & non-functional requirements** (scale, consistency, latency, availability).
2. **Rough capacity estimation** (RPS, storage over 3 years, bandwidth, peak multiplier).
3. **High-level architecture** (clients → LB → stateless APIs → cache → DB → async workers → object store).
4. **Deep dive into bottlenecks & failures** (hot partitions, race conditions, double bookings, retries, observability).

### Essential Resilience Patterns
- **Hard timeouts** on every remote call.
- **Circuit breakers** to fail fast when a downstream dependency is down.
- **Bulkheads** to isolate thread/connection pools so one slow feature can't starve the entire API.""",
        "code_snippets": [
            {
                "title": "Simple Circuit Breaker state machine sketch",
                "language": "python",
                "code": """import time

class CircuitBreaker:
    def __init__(self, failure_threshold: int = 5, reset_timeout: float = 30.0) -> None:
        self.failure_threshold = failure_threshold
        self.reset_timeout = reset_timeout
        self.failures = 0
        self.opened_at: float | None = None

    def allow_request(self) -> bool:
        if self.opened_at is None:
            return True
        if time.monotonic() - self.opened_at >= self.reset_timeout:
            return True  # Half-open probe
        return False

    def record_success(self) -> None:
        self.failures = 0
        self.opened_at = None

    def record_failure(self) -> None:
        self.failures += 1
        if self.failures >= self.failure_threshold:
            self.opened_at = time.monotonic()
""",
            },
        ],
        "common_mistakes": [
            "Jumping straight into drawing Kafka and Kubernetes before clarifying QPS or consistency requirements.",
            "Ignoring single points of failure (SPOF) or hot shard keys (e.g., celebrity user ID).",
            "Forgetting concurrency bugs in booking/inventory designs (two users booking the exact same seat).",
        ],
        "real_world_applications": [
            "Designing multi-region payment, ticketing, and notification pipelines.",
            "Leading technical design reviews and RFC discussions on engineering teams.",
        ],
        "youtube_tutorials": [
            {"title": "ByteByteGo — System Design Fundamentals", "channel": "ByteByteGo", "url": "https://www.youtube.com/results?search_query=ByteByteGo+system+design+fundamentals"},
            {"title": "System Design Primer Walkthroughs", "channel": "Jordan has no life / NeetCode", "url": "https://www.youtube.com/results?search_query=system+design+URL+shortener+booking+system+distributed+systems"},
        ],
        "official_docs": [
            {"title": "The System Design Primer (GitHub)", "url": "https://github.com/donnemartin/system-design-primer"},
            {"title": "AWS Builders' Library (Distributed Systems)", "url": "https://aws.amazon.com/builders-library/"},
        ],
        "practice_exercises": [
            {"title": "Design Ticketmaster", "prompt": "Write a concise design preventing seat double-booking under 10,000 concurrent requests with 10-minute reservation holds."},
        ],
        "completion_criteria": [
            "Estimate QPS, storage, and cache RAM for a URL shortener from scratch.",
            "Explain CAP/PACELC trade-offs and design a circuit breaker.",
        ],
        "revision_questions": [
            {"q": "What is consistent hashing and where is it used?", "a": "A hashing ring scheme that minimizes key remapping (`K/n` keys) when cache/shard nodes join or leave. Used in distributed caches and Dynamo-style stores."},
            {"q": "How do you prevent double-booking a seat across concurrent API servers?", "a": "Enforce uniqueness in the DB via a unique/exclusion constraint or `SELECT ... FOR UPDATE` inside an ACID transaction, combined with short-lived reservation TTLs."},
        ],
    },
    {
        "slug": "production-projects",
        "title": "Production-Grade Projects & Capstone",
        "category": "Capstone",
        "tier": 9,
        "order_index": 21,
        "difficulty": "Advanced",
        "estimated_hours": 40,
        "xp_reward": 400,
        "pos_x": 465,
        "pos_y": 2208,
        "prerequisites": ["system-design", "observability", "cloud-deployment"],
        "summary": "Integrate every skill into an end-to-end portfolio capstone: concurrency-safe booking platform with Auth, RBAC, PostgreSQL constraints, Redis holds, async notifications, tests, Docker, and CI.",
        "subtopics": [
            {"key": "spec-schema", "title": "Domain Spec, ERD, Conflict Constraints & API Contract", "minutes": 90},
            {"key": "core-service", "title": "Concurrency-Safe Booking Engine & Idempotent Confirmations", "minutes": 180},
            {"key": "holds-jobs", "title": "TTL Reservation Holds & Async Expiration/Notification Workers", "minutes": 150},
            {"key": "hardening", "title": "Rate Limiting, Auth/RBAC, Structured Logs & Integration Tests", "minutes": 150},
            {"key": "ship-portfolio", "title": "Docker Compose, GitHub Actions CI, README & Architecture Diagram", "minutes": 120},
        ],
        "detailed_notes": """### What Makes a Project 'Production-Grade'
Employers immediately distinguish tutorial clones from real engineering projects by looking for:
1. **Correctness under concurrency** (no double bookings, atomic updates, idempotency keys).
2. **Real automated tests** covering happy paths, edge cases, and authorization failures.
3. **Zero committed secrets** + `.env.example` + reproducible `docker-compose.yml` + green CI badge.
4. **Honest documentation**: architecture diagram, trade-offs made, how to run, and known limitations.

### Capstone Goal
Build the **Production-Grade Booking Platform** enforcing non-overlapping time slots, state-machine transitions (`held` → `confirmed` | `expired` | `cancelled`), idempotent booking keys, cancellation policies, and automated verification.""",
        "code_snippets": [
            {
                "title": "PostgreSQL exclusion constraint preventing overlapping bookings",
                "language": "sql",
                "code": """CREATE EXTENSION IF NOT EXISTS btree_gist;

ALTER TABLE bookings
ADD CONSTRAINT no_overlapping_active_bookings
EXCLUDE USING gist (
    resource_id WITH =,
    tstzrange(start_time, end_time, '[)') WITH &&
)
WHERE (status IN ('held', 'confirmed'));
""",
            },
        ],
        "common_mistakes": [
            "Checking slot overlap only in Python without a database lock/constraint (guaranteed race condition under load).",
            "Allowing arbitrary status jumps (e.g., transitioning `cancelled` back to `confirmed`).",
            "Skipping README architecture notes, tests, or clean Git history.",
        ],
        "real_world_applications": [
            "Flagship portfolio project you can walk through deeply in backend system design and hiring-manager interviews.",
        ],
        "youtube_tutorials": [
            {"title": "Build Production-Ready FastAPI Backend Architecture", "channel": "Various", "url": "https://www.youtube.com/results?search_query=production+ready+FastAPI+PostgreSQL+Redis+Docker+Compose+project"},
        ],
        "official_docs": [
            {"title": "PostgreSQL Range Types & Exclusion Constraints", "url": "https://www.postgresql.org/docs/current/rangetypes.html"},
        ],
        "practice_exercises": [
            {"title": "State Machine Guard", "prompt": "Define `ALLOWED_TRANSITIONS` dict enforcing valid booking lifecycle moves and rejecting illegal jumps."},
        ],
        "completion_criteria": [
            "Complete the Production-Grade Booking Platform capstone with ALL automated tests passing.",
            "Push the clean project commit to your connected GitHub repository.",
        ],
        "revision_questions": [
            {"q": "Why use half-open intervals `[start, end)` for bookings?", "a": "So a booking from 10:00–11:00 and another from 11:00–12:00 do NOT falsely overlap at 11:00."},
            {"q": "Why enforce booking overlap prevention inside PostgreSQL as well as Python?", "a": "Application checks across multiple server replicas race under concurrency; DB constraints guarantee correctness atomically."},
        ],
    },
    {
        "slug": "interview-prep",
        "title": "Technical Interview Preparation",
        "category": "Career",
        "tier": 9,
        "order_index": 22,
        "difficulty": "Advanced",
        "estimated_hours": 24,
        "xp_reward": 280,
        "pos_x": 465,
        "pos_y": 2390,
        "prerequisites": ["dsa", "production-projects"],
        "summary": "Synthesize DSA problem solving, backend deep dives, SQL tuning, API design, system design storytelling, and behavioral STAR stories to land backend roles.",
        "subtopics": [
            {"key": "coding-strategy", "title": "Structured Coding Interviews: Clarify, Brute Force, Optimize, Test", "minutes": 90},
            {"key": "sql-api-drills", "title": "Live SQL Query Tuning, Schema Design & REST API Debugging Drills", "minutes": 90},
            {"key": "sysdesign-mock", "title": "Timed 45-Min System Design Mock Interviews", "minutes": 120},
            {"key": "backend-trivia", "title": "Deep Internals Q&A: Python, HTTP, Postgres, Redis & Security", "minutes": 90},
            {"key": "behavioral-star", "title": "Behavioral STAR Stories, Project Deep Dives & Offer Negotiation", "minutes": 60},
        ],
        "detailed_notes": """### How Strong Candidates Communicate
1. **Before coding**: restate the problem, clarify constraints (input size, duplicates, negatives, memory limits), and trace a small example.
2. **While coding**: narrate key decisions, name variables cleanly, and avoid silent 10-minute freezes.
3. **After coding**: dry-run line-by-line on edge cases (empty input, single item, duplicates) and state time & space complexity.

### Preparing Your Project Narrative
Use the **STAR + Trade-offs** format for every project on your resume: Situation, Task, Action, measurable Result, and *what you would redesign at 10× scale*.""",
        "code_snippets": [
            {
                "title": "Interview checklist template for any coding problem",
                "language": "python",
                "code": """# 1. Clarify: types, constraints, empty/null inputs, expected output order
# 2. Approach: state brute force O(...), then optimal O(...) data structure
# 3. Code: clean helper names, early returns, guard clauses
# 4. Verify: trace 1 normal + 2 edge cases manually before claiming done
# 5. Complexity: explicit Time O(...) and Space O(...)
""",
            },
        ],
        "common_mistakes": [
            "Jumping into coding within 15 seconds without asking clarifying questions.",
            "Memorizing solutions verbatim instead of recognizing underlying patterns.",
            "Giving vague behavioral answers ('we built an app') instead of specifying *your* technical decisions and measurable impact.",
        ],
        "real_world_applications": [
            "Passing backend SWE technical screens, live pairing rounds, system design loops, and hiring manager chats.",
        ],
        "youtube_tutorials": [
            {"title": "NeetCode — Coding Interview Roadmap & Strategy", "channel": "NeetCode", "url": "https://www.youtube.com/results?search_query=NeetCode+coding+interview+strategy+roadmap"},
            {"title": "Mock Backend System Design Interviews", "channel": "ByteByteGo / Exponent", "url": "https://www.youtube.com/results?search_query=backend+system+design+mock+interview"},
        ],
        "official_docs": [
            {"title": "Tech Interview Handbook", "url": "https://www.techinterviewhandbook.org/"},
            {"title": "System Design Primer", "url": "https://github.com/donnemartin/system-design-primer"},
        ],
        "practice_exercises": [
            {"title": "3 Mock Prompts", "prompt": "Use the AI Mentor in `Interview me` mode to complete 1 DSA drill, 1 SQL debugging drill, and 1 system design session."},
        ],
        "completion_criteria": [
            "Complete at least 3 mock interviews in the AI Mentor `interview` mode.",
            "Prepare 5 crisp STAR stories tied directly to projects you built on DevPath.",
        ],
        "revision_questions": [
            {"q": "How should you handle getting stuck in a live interview?", "a": "State the bottleneck clearly, revisit constraints for unused hints (sorted? bounded range? graph?), simplify to a brute-force baseline, and optimize step by step."},
        ],
    },
]
