"""Topics 1-11: Foundations through Auth & Software Architecture."""

TOPICS_PART_1 = [
    {
        "slug": "linux-terminal",
        "title": "Terminal, Shell Scripting & Linux",
        "category": "Foundations",
        "tier": 1,
        "order_index": 1,
        "difficulty": "Beginner",
        "estimated_hours": 14,
        "xp_reward": 180,
        "pos_x": 465,
        "pos_y": 24,
        "prerequisites": [],
        "summary": "Navigate Linux confidently, compose Unix pipelines, manage permissions/processes, and automate daily workflows with defensive Bash scripts.",
        "subtopics": [
            {"key": "fs-navigation", "title": "Filesystem Hierarchy & Navigation (FHS, pwd, cd, ls, find)", "minutes": 45},
            {"key": "pipes-streams", "title": "stdin/stdout/stderr, Redirection & Pipelines", "minutes": 60},
            {"key": "text-processing", "title": "Text Processing with grep, awk, sed, cut, sort, uniq", "minutes": 90},
            {"key": "permissions", "title": "Users, Groups, chmod, chown & umask", "minutes": 60},
            {"key": "processes-signals", "title": "Processes, Signals, ps, kill, top & systemd basics", "minutes": 60},
            {"key": "ssh-env", "title": "Environment Variables, PATH, SSH Keys & Networking CLI", "minutes": 60},
            {"key": "bash-scripting", "title": "Strict Bash Scripting (set -euo pipefail, traps, arrays)", "minutes": 120},
        ],
        "detailed_notes": """### Why Linux Mastery Matters
Every production backend runs on Linux containers or VMs. When latency spikes or a deploy fails at 2 AM, your shell is your primary diagnostic instrument.

### The Unix Philosophy
Write small tools that do one thing well, operate on text streams, and compose via pipes (`|`). Instead of opening a giant file in an editor, stream it through `grep`, `awk`, `sort`, and `uniq`.

### Standard Streams
- `0` (`stdin`): input stream
- `1` (`stdout`): normal output
- `2` (`stderr`): error/diagnostic output

Redirecting `command > out.log 2>&1` merges stderr into stdout so cron jobs and CI logs capture failures.

### Defensive Bash Scripts
Always begin automation scripts with:
```bash
#!/usr/bin/env bash
set -euo pipefail
```
- `-e`: exit immediately on non-zero command status
- `-u`: treat unset variables as errors
- `-o pipefail`: fail a pipeline if *any* command fails, not just the last one

Always double-quote variable expansions (`"$file"`) to prevent word splitting and globbing bugs on filenames containing spaces.

### File Permissions
Each file has owner (`u`), group (`g`), and other (`o`) bits: read (`4`), write (`2`), execute (`1`). `chmod 750 deploy.sh` grants `rwx` to owner, `r-x` to group, and nothing to others. Directories require `x` (execute/search) to traverse into them.""",
        "code_snippets": [
            {
                "title": "Top 10 IP addresses hitting a 500 error in Nginx logs",
                "language": "bash",
                "code": "awk '$9 == 500 {print $1}' access.log | sort | uniq -c | sort -rn | head -n 10",
            },
            {
                "title": "Safe Bash backup script with strict mode and trap cleanup",
                "language": "bash",
                "code": """#!/usr/bin/env bash
set -euo pipefail
IFS=$'\\n\\t'

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

SRC_DIR="${1:?Usage: backup.sh <source-dir> <dest-archive.tar.gz>}"
DEST_ARCHIVE="${2:?Missing destination archive path}"

tar -czf "$TMP_DIR/archive.tar.gz" -C "$SRC_DIR" .
mv "$TMP_DIR/archive.tar.gz" "$DEST_ARCHIVE"
echo "Backup written to $DEST_ARCHIVE"
""",
            },
            {
                "title": "Find listening TCP ports and owning processes",
                "language": "bash",
                "code": "ss -tulpn | grep -E 'LISTEN|Local' || lsof -iTCP -sTCP:LISTEN -n -P",
            },
        ],
        "common_mistakes": [
            "Using unquoted `$var` in Bash loops or `rm -rf $DIR/` when `$DIR` is empty.",
            "Omitting `set -o pipefail`, causing broken early commands in a pipe to look successful.",
            "Running `chmod 777` to 'fix' permission errors instead of fixing ownership or group permissions.",
            "Using `ls | grep` in scripts instead of globs (`for f in *.log`) or `find -print0`.",
            "Editing scripts with Windows CRLF (`\\r\\n`) line endings, producing `/usr/bin/env: 'bash\\r'` errors.",
        ],
        "real_world_applications": [
            "Writing Docker entrypoints, CI/CD deployment scripts, and cron maintenance jobs.",
            "Triaging production incidents over SSH with `journalctl`, `ss`, `free -h`, and `df -h`.",
            "Analyzing gigabytes of HTTP access logs or CSV exports directly on a remote host without loading them into RAM.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — Bash Scripting Tutorial for Beginners", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+Bash+Scripting+Tutorial+for+Beginners"},
            {"title": "The Missing Semester — The Shell & Shell Tools", "channel": "MIT Missing Semester", "url": "https://www.youtube.com/results?search_query=MIT+Missing+Semester+The+Shell"},
        ],
        "official_docs": [
            {"title": "GNU Bash Reference Manual", "url": "https://www.gnu.org/software/bash/manual/bash.html"},
            {"title": "MIT Missing Semester of Your CS Education", "url": "https://missing.csail.mit.edu/"},
            {"title": "Linux man-pages project", "url": "https://man7.org/linux/man-pages/"},
        ],
        "practice_exercises": [
            {"title": "Log Triage Pipeline", "prompt": "Write a one-line pipeline to count unique HTTP status codes in a log file, sorted descending."},
            {"title": "Safe Temp Cleanup Script", "prompt": "Write a Bash script that creates a temp file, writes a timestamp, and deletes it via `trap` even if the script fails midway."},
            {"title": "Disk Usage Alert", "prompt": "Use `df -P` and `awk` to print filesystems above 80% usage."},
        ],
        "completion_criteria": [
            "Explain the difference between `>`, `>>`, `2>&1`, and `|`.",
            "Write a strict-mode Bash script handling filenames with spaces safely.",
            "Diagnose a permission denied error and a port-already-in-use error using CLI tools.",
        ],
        "revision_questions": [
            {"q": "What does `set -euo pipefail` prevent in a Bash script?", "a": "`-e` exits on non-zero return codes, `-u` fails on undefined variables, and `-o pipefail` propagates failures from earlier commands in a pipeline."},
            {"q": "Why does a directory need execute (`x`) permission?", "a": "On directories, `x` controls traversal (cd/stat into files inside), whereas `r` only allows listing filenames."},
            {"q": "Difference between `SIGTERM` (15) and `SIGKILL` (9)?", "a": "`SIGTERM` can be caught so a server closes DB connections gracefully; `SIGKILL` is handled by the kernel and terminates immediately with no cleanup."},
        ],
    },
    {
        "slug": "git-github",
        "title": "Git & GitHub Workflows",
        "category": "Foundations",
        "tier": 1,
        "order_index": 2,
        "difficulty": "Beginner",
        "estimated_hours": 10,
        "xp_reward": 150,
        "pos_x": 465,
        "pos_y": 206,
        "prerequisites": ["linux-terminal"],
        "summary": "Master Git's content-addressable DAG, branching, rebasing, conflict resolution, Conventional Commits, pull requests, and safe collaboration.",
        "subtopics": [
            {"key": "object-model", "title": "Blobs, Trees, Commits, HEAD & the Three Trees", "minutes": 60},
            {"key": "branch-merge", "title": "Branching, Fast-Forward vs 3-Way Merge & Conflict Resolution", "minutes": 60},
            {"key": "rebase-cherry", "title": "Interactive Rebase, Squashing, Cherry-Pick & Stashing", "minutes": 75},
            {"key": "recovery", "title": "git restore, revert, reset (--soft/--mixed/--hard) & reflog", "minutes": 60},
            {"key": "github-prs", "title": "Remotes, Fetch vs Pull, Pull Requests & Code Review Etiquette", "minutes": 45},
            {"key": "secrets-ignore", "title": ".gitignore, Conventional Commits & Preventing Secret Leaks", "minutes": 45},
        ],
        "detailed_notes": """### Git Is a Snapshot Graph, Not a Diff Tool
Every commit stores a pointer to a root tree object (a snapshot of staged files), metadata, and parent commit SHA(s). Branches are simply movable 40-byte text pointers to a commit SHA.

### The Three Areas
1. **Working tree** — files on disk
2. **Index (staging area)** — exact snapshot queued for the next commit (`git add`)
3. **Repository (`.git/objects`)** — immutable commit history

### `revert` vs `reset` vs `rebase`
- **`git revert <sha>`**: creates a *new* commit that undoes changes. Safe for shared branches (`main`).
- **`git reset`**: moves the branch pointer backward. Only use on unpushed local branches.
- **`git rebase`**: replays commits on top of another base for linear history. Never rebase commits already pushed to a shared branch.

### `git reflog` — Your Safety Net
Even after a bad `git reset --hard`, commits remain reachable via `git reflog` until garbage collection runs (typically 30–90 days).""",
        "code_snippets": [
            {
                "title": "Inspect concise commit DAG across all branches",
                "language": "bash",
                "code": "git log --oneline --graph --decorate --all -n 20",
            },
            {
                "title": "Sync feature branch cleanly on top of latest main",
                "language": "bash",
                "code": "git fetch origin && git rebase origin/main",
            },
            {
                "title": "Recover a commit lost after accidental hard reset",
                "language": "bash",
                "code": "git reflog -n 10\ngit checkout -b rescue-branch HEAD@{2}",
            },
        ],
        "common_mistakes": [
            "Committing `.env`, API keys, or `node_modules/` — deleting a secret in a later commit does NOT remove it from Git history.",
            "Using `git push --force` instead of `--force-with-lease` on a personal feature branch (and never force-pushing `main`).",
            "Writing vague commit messages like `fix`, `update`, or `wip` that destroy `git bisect` and code review clarity.",
            "Running `git add -A` blindly without inspecting `git status` and `git diff --staged`.",
        ],
        "real_world_applications": [
            "Isolating production regressions quickly with `git bisect` across hundreds of commits.",
            "Opening small, atomic pull requests with passing CI checks and clear rollback paths via `git revert`.",
            "Maintaining a clean public engineering portfolio on GitHub demonstrating real incremental progress.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — Git and GitHub Crash Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+Git+and+GitHub+Crash+Course"},
            {"title": "MIT Missing Semester — Version Control (Git)", "channel": "MIT Missing Semester", "url": "https://www.youtube.com/results?search_query=MIT+Missing+Semester+Git"},
        ],
        "official_docs": [
            {"title": "Pro Git Book (Free Official)", "url": "https://git-scm.com/book/en/v2"},
            {"title": "Conventional Commits Specification", "url": "https://www.conventionalcommits.org/"},
            {"title": "GitHub Docs — Pull Requests", "url": "https://docs.github.com/en/pull-requests"},
        ],
        "practice_exercises": [
            {"title": "Resolve a Real Conflict", "prompt": "Create two branches modifying the same line, merge them, resolve conflict markers cleanly, and verify with `git log --graph`."},
            {"title": "Atomic Commit History", "prompt": "Use `git add -p` to split mixed edits in one file into two distinct Conventional Commits."},
        ],
        "completion_criteria": [
            "Resolve a merge conflict without losing intended edits from either side.",
            "Undo a pushed commit safely with `git revert`.",
            "Maintain a `.gitignore` that prevents secrets and build artifacts from being tracked.",
        ],
        "revision_questions": [
            {"q": "Why doesn't deleting `.env` in a new commit fix a leaked API key?", "a": "The secret still lives in the earlier commit's blob object inside Git history. You must rotate/revoke the key immediately and purge history if necessary."},
            {"q": "Difference between `git fetch` and `git pull`?", "a": "`fetch` downloads remote refs without touching your branch; `pull` runs `fetch` followed by `merge` (or `rebase`)."},
            {"q": "When should you prefer `git revert` over `git reset`?", "a": "Whenever the commits have already been pushed to a shared branch, because `revert` preserves history."},
        ],
    },
    {
        "slug": "python-core",
        "title": "Python Fundamentals & Advanced Python",
        "category": "Programming Core",
        "tier": 2,
        "order_index": 3,
        "difficulty": "Beginner",
        "estimated_hours": 32,
        "xp_reward": 260,
        "pos_x": 465,
        "pos_y": 388,
        "prerequisites": ["linux-terminal", "git-github"],
        "summary": "Go from Python syntax and collections to generators, decorators, context managers, type hints, packaging, and memory/execution internals.",
        "subtopics": [
            {"key": "types-collections", "title": "Core Types, Mutability, Hashing, Lists, Dicts, Sets & Tuples", "minutes": 90},
            {"key": "functions-closures", "title": "Functions, *args/**kwargs, Closures, LEGB Scope & Lambdas", "minutes": 90},
            {"key": "errors-files", "title": "Exceptions, Custom Errors, pathlib & File I/O", "minutes": 75},
            {"key": "iterators-generators", "title": "Iterators, Generators (yield) & Memory-Efficient Pipelines", "minutes": 90},
            {"key": "decorators-cm", "title": "Decorators (functools.wraps) & Context Managers (__enter__/__exit__)", "minutes": 90},
            {"key": "typing-dataclasses", "title": "Type Hints, Protocols, Dataclasses & Pattern Matching", "minutes": 90},
            {"key": "venv-packaging", "title": "Virtual Environments, pyproject.toml, Modules & Imports", "minutes": 60},
        ],
        "detailed_notes": """### Mutability & Identity
Variables in Python are **name bindings to objects**, not boxes containing values. Understanding `is` (identity) vs `==` (value equality) prevents subtle aliasing bugs. Immutable objects (`int`, `str`, `tuple`, `frozenset`) are hashable and safe as dictionary keys.

### Generators for Backend Scale
A list comprehension builds every element in memory immediately. A generator function using `yield` computes one item lazily per `next()` call, allowing you to process a 20 GB log file with constant memory.

### Decorators & Context Managers
Decorators wrap callables to add cross-cutting behavior (timing, retries, auth checks, caching). Always apply `@functools.wraps(func)` so the wrapped function keeps its `__name__` and `__doc__`.
Context managers (`with` statements) guarantee deterministic resource cleanup (closing DB connections, releasing locks, rolling back transactions) even when exceptions occur.

### Static Type Hints
Python remains dynamically typed at runtime, but modern backends enforce type hints with `mypy` or `pyright` (and FastAPI/Pydantic use them directly for validation and OpenAPI docs).""",
        "code_snippets": [
            {
                "title": "Streaming generator for large log files (O(1) memory)",
                "language": "python",
                "code": """from collections.abc import Iterator
from pathlib import Path

def iter_errors(path: Path) -> Iterator[str]:
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if "ERROR" in line:
                yield line.rstrip("\\n")
""",
            },
            {
                "title": "Retry decorator with exponential backoff",
                "language": "python",
                "code": """import functools
import time
from collections.abc import Callable
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")

def retry(attempts: int = 3, base_delay: float = 0.2):
    def decorator(fn: Callable[P, T]) -> Callable[P, T]:
        @functools.wraps(fn)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> T:
            for attempt in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except Exception:
                    if attempt == attempts - 1:
                        raise
                    time.sleep(base_delay * (2 ** attempt))
            raise RuntimeError("Unreachable")
        return wrapper
    return decorator
""",
            },
        ],
        "common_mistakes": [
            "Using mutable default arguments like `def add_item(item, items=[])` — the list is shared across every call. Use `items: list | None = None`.",
            "Catching bare `except:` or swallowing exceptions silently (`except Exception: pass`), hiding bugs and blocking `KeyboardInterrupt`.",
            "Modifying a list while iterating over it instead of iterating over a copy or building a new list.",
            "Using string concatenation in a loop instead of `\"\".join(parts)`.",
            "Installing packages globally instead of isolating dependencies inside a `.venv`.",
        ],
        "real_world_applications": [
            "Building CLI tools, ETL pipelines, and API backends with clean type-checked modules.",
            "Using context managers for SQLAlchemy sessions, temporary files, and HTTP client pools.",
            "Applying decorators for route registration, rate limiting, structured timing logs, and caching.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — Python for Everybody Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+Python+for+Everybody"},
            {"title": "Corey Schafer — Python Decorators & Generators", "channel": "Corey Schafer", "url": "https://www.youtube.com/results?search_query=Corey+Schafer+Python+decorators+generators"},
        ],
        "official_docs": [
            {"title": "Official Python 3.12 Tutorial", "url": "https://docs.python.org/3/tutorial/"},
            {"title": "Python typing module docs", "url": "https://docs.python.org/3/library/typing.html"},
            {"title": "Python Data Model", "url": "https://docs.python.org/3/reference/datamodel.html"},
        ],
        "practice_exercises": [
            {"title": "Chunked Iterator", "prompt": "Write a generator `chunked(iterable, size)` that yields lists of at most `size` items."},
            {"title": "Timing Context Manager", "prompt": "Write a `@contextmanager` using `time.perf_counter()` that logs elapsed milliseconds even if the body raises."},
        ],
        "completion_criteria": [
            "Explain mutable vs immutable objects and why dicts require hashable keys.",
            "Write a memory-efficient generator pipeline and a reusable decorator with `functools.wraps`.",
            "Complete the CLI File Organizer assignment with all automated tests passing.",
        ],
        "revision_questions": [
            {"q": "Why is `def f(x, acc=[]):` dangerous in Python?", "a": "Default argument expressions are evaluated once at function definition time, so all calls share and mutate the same list object."},
            {"q": "When should you use a generator instead of returning a list?", "a": "When data is large, unbounded, or consumed sequentially in a single pass, because generators keep memory O(1)."},
            {"q": "What does `@functools.wraps` preserve?", "a": "Metadata like `__name__`, `__doc__`, `__annotations__`, and `__wrapped__`, aiding debugging, introspection, and frameworks."},
        ],
    },
    {
        "slug": "oop-patterns",
        "title": "OOP & Design Patterns",
        "category": "Programming Core",
        "tier": 3,
        "order_index": 4,
        "difficulty": "Intermediate",
        "estimated_hours": 20,
        "xp_reward": 220,
        "pos_x": 310,
        "pos_y": 570,
        "prerequisites": ["python-core"],
        "summary": "Model real domains with classes, dataclasses, Protocols, SOLID principles, and practical Gang of Four patterns without over-engineering.",
        "subtopics": [
            {"key": "oop-pillars", "title": "Encapsulation, Properties, Inheritance vs Composition", "minutes": 60},
            {"key": "dunder-methods", "title": "Data Model Dunder Methods (__repr__, __eq__, __hash__, __lt__)", "minutes": 60},
            {"key": "abcs-protocols", "title": "Abstract Base Classes (ABC) vs Structural Typing (Protocol)", "minutes": 60},
            {"key": "solid", "title": "SOLID Principles Applied to Python Backends", "minutes": 90},
            {"key": "creational-structural", "title": "Factory, Builder, Adapter & Decorator Patterns", "minutes": 75},
            {"key": "behavioral", "title": "Strategy, Observer, Repository & Unit of Work Patterns", "minutes": 90},
        ],
        "detailed_notes": """### Favor Composition Over Inheritance
Deep inheritance hierarchies couple subclasses tightly to parent internals (the fragile base class problem). Inject collaborating objects via constructors instead.

### SOLID in Practical Backend Terms
- **S (Single Responsibility)**: Separate HTTP routing, business logic, and SQL queries.
- **O (Open/Closed)**: Add a new payment provider by implementing a `PaymentGateway` Protocol rather than editing a giant `if/elif` block.
- **L (Liskov Substitution)**: Any subclass/implementation must honor the caller's contract without surprising exceptions.
- **I (Interface Segregation)**: Prefer small focused Protocols (`Readable`, `Writable`) over bloated interfaces.
- **D (Dependency Inversion)**: High-level services depend on abstractions (`UserRepository`), enabling fast unit tests with in-memory fakes.

### Pythonic Patterns
In Python, first-class functions often replace heavy boilerplate patterns (e.g., passing a callable replaces a one-method Strategy class). Use patterns to solve *real* change axes—not speculatively.""",
        "code_snippets": [
            {
                "title": "Dependency Inversion with Protocol & Strategy pattern",
                "language": "python",
                "code": """from typing import Protocol

class Notifier(Protocol):
    def send(self, recipient: str, message: str) -> None: ...

class OrderService:
    def __init__(self, notifier: Notifier) -> None:
        self._notifier = notifier

    def confirm_order(self, email: str, order_id: str) -> None:
        self._notifier.send(email, f"Order {order_id} confirmed")
""",
            },
            {
                "title": "Immutable value object using frozen dataclass",
                "language": "python",
                "code": """from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class Money:
    amount: Decimal
    currency: str

    def __add__(self, other: "Money") -> "Money":
        if self.currency != other.currency:
            raise ValueError("Currency mismatch")
        return Money(self.amount + other.amount, self.currency)
""",
            },
        ],
        "common_mistakes": [
            "Using floating-point `float` for currency amounts instead of `Decimal` or integer minor units (cents).",
            "Over-abstracting a 30-line script into 6 factories and managers before a second implementation exists.",
            "Implementing `__eq__` without understanding that Python automatically sets `__hash__ = None`.",
            "Leaking mutable internal lists/dicts directly from class attributes without copying or immutability.",
        ],
        "real_world_applications": [
            "Repository & Unit of Work patterns isolating SQLAlchemy from domain rules.",
            "Strategy pattern for pluggable pricing rules, auth backends, or rate-limiter algorithms.",
            "Adapter pattern wrapping Stripe, S3, or SendGrid SDKs behind clean internal interfaces.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — Object Oriented Programming with Python", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+Object+Oriented+Programming+with+Python"},
            {"title": "ArjanCodes — Software Design Patterns in Python", "channel": "ArjanCodes", "url": "https://www.youtube.com/results?search_query=ArjanCodes+SOLID+design+patterns+Python"},
        ],
        "official_docs": [
            {"title": "Python dataclasses docs", "url": "https://docs.python.org/3/library/dataclasses.html"},
            {"title": "Python abc module docs", "url": "https://docs.python.org/3/library/abc.html"},
            {"title": "PEP 544 — Protocols (Structural Subtyping)", "url": "https://peps.python.org/pep-0544/"},
        ],
        "practice_exercises": [
            {"title": "Money Value Object", "prompt": "Build a frozen `Money` class supporting addition, subtraction, and currency validation with `Decimal`."},
            {"title": "Pluggable Discount Strategy", "prompt": "Refactor an `if/elif` discount calculator into clean Strategy callables/classes."},
        ],
        "completion_criteria": [
            "Explain when to choose composition over inheritance with a concrete example.",
            "Use a `Protocol` to decouple a service from external I/O so it can be unit-tested cleanly.",
            "Complete the Expense Tracker project with all automated tests passing.",
        ],
        "revision_questions": [
            {"q": "What is the key difference between `ABC` and `Protocol`?", "a": "`ABC` enforces nominal inheritance at subclass/instantiation time; `Protocol` uses structural subtyping (static duck typing) without requiring inheritance."},
            {"q": "Why represent money as `Decimal` or integer cents?", "a": "Binary floats cannot represent `0.1 + 0.2` exactly (`0.30000000000000004`), causing rounding bugs in ledgers and invoices."},
            {"q": "What problem does Dependency Inversion solve?", "a": "It decouples business logic from concrete infrastructure (DB, HTTP, SMTP), improving testability and swappability."},
        ],
    },
    {
        "slug": "dsa",
        "title": "Data Structures & Algorithms",
        "category": "Programming Core",
        "tier": 3,
        "order_index": 5,
        "difficulty": "Intermediate",
        "estimated_hours": 40,
        "xp_reward": 300,
        "pos_x": 620,
        "pos_y": 570,
        "prerequisites": ["python-core"],
        "summary": "Build algorithmic intuition: Big-O complexity, arrays, hash maps, stacks, queues, trees, heaps, graphs, recursion, and dynamic programming.",
        "subtopics": [
            {"key": "bigo", "title": "Time & Space Complexity (Big-O, Amortized Analysis)", "minutes": 60},
            {"key": "arrays-hashing", "title": "Arrays, Two Pointers, Sliding Window & Hash Maps", "minutes": 120},
            {"key": "stacks-queues-ll", "title": "Linked Lists, Stacks, Monotonic Stacks & Deques", "minutes": 100},
            {"key": "binary-search-sort", "title": "Binary Search (incl. on Answer) & Sorting Algorithms", "minutes": 90},
            {"key": "trees-heaps", "title": "Binary Trees, BSTs, Tries & Heaps (heapq)", "minutes": 120},
            {"key": "graphs", "title": "Graph Representations, BFS, DFS, Topological Sort & Dijkstra", "minutes": 150},
            {"key": "dp-greedy", "title": "Recursion, Backtracking, Memoization & Bottom-Up DP", "minutes": 150},
        ],
        "detailed_notes": """### Complexity Drives Architecture
An `O(n²)` loop works effortlessly on 100 rows in dev and completely freezes a service at 100,000 rows in production. Know Python built-in complexities:
- `list.append` / `list.pop()`: amortized `O(1)`; `list.pop(0)`: **`O(n)`**! Use `collections.deque` for queues.
- `dict` / `set` lookup: average `O(1)`.
- `in list`: `O(n)`. `in set`: `O(1)`.
- `heapq.heappush` / `heappop`: `O(log n)`.

### High-ROI Problem Patterns
1. **Hash Map** — trade space for `O(1)` complements/frequencies (Two Sum, Group Anagrams).
2. **Sliding Window** — contiguous subarrays/substrings with moving left/right bounds.
3. **Two Pointers** — sorted arrays, palindromes, partitioning in `O(1)` extra space.
4. **BFS vs DFS** — BFS finds shortest paths in unweighted graphs; DFS explores full branches, cycles, and topological ordering.
5. **Heap (Priority Queue)** — Top-K queries, merging K sorted streams, task scheduling.""",
        "code_snippets": [
            {
                "title": "O(n) Sliding Window: Longest substring without repeating characters",
                "language": "python",
                "code": """def length_of_longest_unique(s: str) -> int:
    last_seen: dict[str, int] = {}
    left = best = 0
    for right, ch in enumerate(s):
        if ch in last_seen and last_seen[ch] >= left:
            left = last_seen[ch] + 1
        last_seen[ch] = right
        best = max(best, right - left + 1)
    return best
""",
            },
            {
                "title": "Shortest path in unweighted graph using BFS",
                "language": "python",
                "code": """from collections import deque

def shortest_path(graph: dict[str, list[str]], start: str, goal: str) -> int:
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        node, dist = queue.popleft()
        if node == goal:
            return dist
        for nxt in graph.get(node, []):
            if nxt not in visited:
                visited.add(nxt)
                queue.append((nxt, dist + 1))
    return -1
""",
            },
        ],
        "common_mistakes": [
            "Calling `list.pop(0)` in a BFS queue (`O(n²)` total) instead of `deque.popleft()` (`O(1)`).",
            "Forgetting to mark nodes visited *when enqueueing* in BFS, causing duplicate queue entries and exponential blowup.",
            "Checking membership against a `list` inside a loop instead of converting it to a `set` first.",
            "Off-by-one bugs in binary search loop invariants (`low <= high` vs `low < high`).",
        ],
        "real_world_applications": [
            "Database B-Tree indexes (`O(log n)` lookups) and LSM-tree compaction.",
            "Topological sort resolving build dependencies, Airflow DAGs, and DB migration ordering.",
            "LRU caches (hash map + doubly linked list) and heapq-based job schedulers.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — Data Structures and Algorithms in Python", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+Data+Structures+and+Algorithms+in+Python"},
            {"title": "NeetCode — Blind 75 / Core DSA Patterns", "channel": "NeetCode", "url": "https://www.youtube.com/results?search_query=NeetCode+arrays+hashing+sliding+window+graphs"},
        ],
        "official_docs": [
            {"title": "Python TimeComplexity Wiki", "url": "https://wiki.python.org/moin/TimeComplexity"},
            {"title": "Python collections & heapq docs", "url": "https://docs.python.org/3/library/heapq.html"},
        ],
        "practice_exercises": [
            {"title": "LRU Cache", "prompt": "Implement an `LRUCache(capacity)` supporting `O(1)` `get` and `put` using `OrderedDict` or a doubly linked list + dict."},
            {"title": "Top-K Frequent Logs", "prompt": "Given a stream of endpoint paths, return the K most frequent paths in `O(n log k)` using a min-heap."},
        ],
        "completion_criteria": [
            "State time and space complexity accurately for every solution you write.",
            "Implement BFS, DFS, binary search, and heap-based Top-K from memory.",
            "Complete the Log Analyzer assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "Why is `deque.popleft()` O(1) while `list.pop(0)` is O(n)?", "a": "`list` is a contiguous array so removing index 0 shifts every remaining pointer left; `deque` is a doubly-linked block structure."},
            {"q": "When is BFS guaranteed to find the shortest path?", "a": "When all edges have equal weight (unweighted graphs). For positive variable weights, use Dijkstra's algorithm."},
            {"q": "What is the time complexity of building a heap from n items with `heapq.heapify`?", "a": "`O(n)` using Floyd's sift-down construction (tighter than inserting n times in `O(n log n)`)."},
        ],
    },
    {
        "slug": "os-networking",
        "title": "Operating Systems & Computer Networks",
        "category": "Systems",
        "tier": 4,
        "order_index": 6,
        "difficulty": "Intermediate",
        "estimated_hours": 24,
        "xp_reward": 240,
        "pos_x": 310,
        "pos_y": 752,
        "prerequisites": ["linux-terminal", "dsa"],
        "summary": "Understand processes, threads, virtual memory, syscalls, file descriptors, TCP/IP, UDP, DNS, TLS handshakes, and socket I/O.",
        "subtopics": [
            {"key": "processes-threads", "title": "Processes, Threads, Context Switching & Scheduling", "minutes": 75},
            {"key": "memory-io", "title": "Virtual Memory, Stack vs Heap, Page Cache & File Descriptors", "minutes": 90},
            {"key": "synchronization", "title": "Race Conditions, Mutexes, Semaphores & Deadlocks", "minutes": 90},
            {"key": "osi-tcpip", "title": "TCP/IP Stack, IP Addressing, Subnets, NAT & Ports", "minutes": 75},
            {"key": "tcp-udp", "title": "TCP 3-Way Handshake, Flow/Congestion Control vs UDP", "minutes": 90},
            {"key": "dns-tls", "title": "DNS Resolution, TLS Handshake, Certificates & Multiplexing (epoll)", "minutes": 75},
        ],
        "detailed_notes": """### Processes vs Threads
A **process** owns an isolated virtual address space, file descriptor table, and environment. A **thread** shares the process's heap and descriptors while keeping its own stack and registers. Creating processes costs more than threads; crashing a thread can bring down the entire process.

### File Descriptors & I/O Limits
In Linux, sockets, files, and pipes are all file descriptors (integers). A server handling 10,000 concurrent connections hits `ulimit -n` quickly if the descriptor limit is left at 1024. Event loops (`epoll` on Linux, `kqueue` on macOS) let one thread monitor thousands of non-blocking sockets efficiently.

### TCP vs UDP
- **TCP**: reliable, ordered byte stream, 3-way handshake (`SYN`, `SYN-ACK`, `ACK`), retransmissions, congestion control. Used by HTTP/1.1, HTTP/2, PostgreSQL, Redis.
- **UDP**: connectionless datagrams, minimal overhead, no ordering guarantee. Used by DNS, WebRTC, and QUIC/HTTP/3.

### TLS Handshake
TLS negotiates cipher suites, verifies the server's X.509 certificate chain against trusted CAs, performs ECDHE key exchange to derive symmetric session keys, and encrypts subsequent traffic.""",
        "code_snippets": [
            {
                "title": "Inspect DNS resolution path and TCP connect/TLS timing with curl",
                "language": "bash",
                "code": """dig +short api.github.com
curl -sS -o /dev/null -w "dns=%{time_namelookup}s connect=%{time_connect}s tls=%{time_appconnect}s ttfb=%{time_starttransfer}s total=%{time_total}s\\n" https://api.github.com
""",
            },
            {
                "title": "Minimal TCP echo server in Python (illustrative socket lifecycle)",
                "language": "python",
                "code": """import socket

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", 9000))
    srv.listen(16)
    conn, addr = srv.accept()
    with conn:
        while data := conn.recv(4096):
            conn.sendall(data)
""",
            },
        ],
        "common_mistakes": [
            "Assuming TCP `recv()` returns a full 'message' — TCP is a *byte stream*, not message-framed.",
            "Setting no timeouts on outbound sockets, causing worker threads to hang forever when a peer drops packets silently.",
            "Confusing concurrency (handling many tasks at once via interleaving) with parallelism (executing simultaneously on multiple CPU cores).",
            "Forgetting `SO_REUSEADDR` and hitting `Address already in use` during `TIME_WAIT` on rapid restarts.",
        ],
        "real_world_applications": [
            "Sizing Gunicorn/Uvicorn workers based on CPU cores and workload (CPU-bound vs I/O-bound).",
            "Debugging slow API calls by isolating DNS vs TCP handshake vs TLS vs TTFB latency.",
            "Understanding why connection pooling dramatically reduces DB latency by reusing TCP+TLS connections.",
        ],
        "youtube_tutorials": [
            {"title": "Computer Networking Full Course — OSI, TCP/IP, DNS, HTTP", "channel": "Cloud X Berry", "url": "https://www.youtube.com/results?search_query=Cloud+X+Berry+Networking+Full+Course"},
            {"title": "Operating Systems Full Course — Processes, Threads & Memory", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=Operating+Systems+full+course+processes+threads+virtual+memory"},
        ],
        "official_docs": [
            {"title": "Beej's Guide to Network Programming", "url": "https://beej.us/guide/bgnet/"},
            {"title": "Operating Systems: Three Easy Pieces (Free Book)", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/"},
            {"title": "MDN — How the Internet & TLS Work", "url": "https://developer.mozilla.org/en-US/docs/Web/Security/Transport_Layer_Security"},
        ],
        "practice_exercises": [
            {"title": "Latency Breakdown", "prompt": "Measure DNS, TCP, TLS, and TTFB timings for two endpoints and identify which phase dominates."},
            {"title": "Deadlock Diagram", "prompt": "List the four Coffman conditions for deadlock and design a lock-ordering rule that breaks circular wait."},
        ],
        "completion_criteria": [
            "Trace everything that happens from entering `https://example.com` to receiving the first byte.",
            "Explain the four conditions required for deadlock and how to prevent them.",
            "Explain why `epoll` outperforms thread-per-connection for high-concurrency I/O servers.",
        ],
        "revision_questions": [
            {"q": "What are the 3 packets in a TCP handshake?", "a": "Client sends `SYN`, server replies `SYN-ACK`, client completes with `ACK`."},
            {"q": "Why does a Python server leak memory or hit 'Too many open files'?", "a": "Unclosed sockets/files exhaust the process's file descriptor limit (`ulimit -n`)."},
            {"q": "What is the purpose of the OS page cache?", "a": "Caching frequently read disk blocks in RAM so reads avoid slow physical storage I/O."},
        ],
    },
    {
        "slug": "http-rest",
        "title": "HTTP, REST & Internet Fundamentals",
        "category": "Web & APIs",
        "tier": 4,
        "order_index": 7,
        "difficulty": "Intermediate",
        "estimated_hours": 14,
        "xp_reward": 180,
        "pos_x": 310,
        "pos_y": 934,
        "prerequisites": ["os-networking"],
        "summary": "Design predictable, resilient RESTful APIs using HTTP semantics, status codes, headers, pagination, idempotency, CORS, and OpenAPI.",
        "subtopics": [
            {"key": "http-anatomy", "title": "HTTP Methods, Headers, Cookies, Content Negotiation & HTTP/1.1 vs 2 vs 3", "minutes": 60},
            {"key": "status-codes", "title": "Status Codes (2xx, 3xx, 4xx, 5xx) & Error Envelopes", "minutes": 45},
            {"key": "rest-design", "title": "Resource Naming, Versioning, Filtering & Cursor Pagination", "minutes": 60},
            {"key": "idempotency-caching", "title": "Safe/Idempotent Methods, Idempotency Keys, ETag & Cache-Control", "minutes": 60},
            {"key": "cors-openapi", "title": "CORS Preflight, Reverse Proxies, Webhooks & OpenAPI 3.1", "minutes": 60},
        ],
        "detailed_notes": """### HTTP Method Semantics
| Method | Safe? | Idempotent? | Typical Use |
|---|---|---|---|
| GET | Yes | Yes | Fetch resource(s) |
| POST | No | No* | Create resource / trigger action |
| PUT | No | Yes | Full replacement |
| PATCH | No | Usually | Partial update |
| DELETE | No | Yes | Remove resource |

*Make money-moving `POST` endpoints safe against client retries by accepting an `Idempotency-Key` header stored with the result.

### Cursor vs Offset Pagination
`OFFSET 500000 LIMIT 20` forces PostgreSQL to scan and discard 500,000 rows. Cursor pagination (`WHERE created_at < :cursor ORDER BY created_at DESC LIMIT 20`) uses an index directly and stays fast at any depth without skipping or duplicating rows on concurrent inserts.

### CORS Is a Browser Policy
CORS headers (`Access-Control-Allow-Origin`) do *not* protect your API from `curl` or malicious servers—they tell browsers which JS origins may read responses. Use real authentication for security.""",
        "code_snippets": [
            {
                "title": "Consistent RFC 9457 (Problem Details) style JSON error payload",
                "language": "json",
                "code": """{
  "type": "https://api.example.com/errors/validation-error",
  "title": "Validation Failed",
  "status": 422,
  "detail": "Field 'email' must be a valid email address.",
  "instance": "/api/v1/users"
}
""",
            },
            {
                "title": "Conditional GET with ETag caching headers",
                "language": "bash",
                "code": """curl -i -H 'If-None-Match: "v3-9a8f1"' https://api.example.com/v1/roadmap
# Returns HTTP/1.1 304 Not Modified with empty body when unchanged
""",
            },
        ],
        "common_mistakes": [
            "Returning `200 OK` with `{\"error\": \"not found\"}` instead of `404 Not Found`.",
            "Using `GET` endpoints to mutate state (browsers/crawlers prefetch GET links).",
            "Mixing `Access-Control-Allow-Origin: *` with `Access-Control-Allow-Credentials: true` (rejected by browsers).",
            "Using deep `OFFSET` pagination on large tables instead of keyset/cursor pagination.",
        ],
        "real_world_applications": [
            "Public developer APIs (Stripe, GitHub) using idempotency keys, cursor pagination, and clear status codes.",
            "CDN & browser caching using `ETag` and `Cache-Control: public, max-age=60, stale-while-revalidate=30`.",
        ],
        "youtube_tutorials": [
            {"title": "REST APIs Full Course — HTTP Methods & Status Codes", "channel": "upGrad / freeCodeCamp", "url": "https://www.youtube.com/results?search_query=REST+API+full+course+HTTP+methods+status+codes"},
            {"title": "MDN / Fireship — HTTP/2, HTTP/3 & CORS Explained", "channel": "Various", "url": "https://www.youtube.com/results?search_query=HTTP+2+HTTP+3+CORS+preflight+explained"},
        ],
        "official_docs": [
            {"title": "MDN Web Docs — HTTP Guide", "url": "https://developer.mozilla.org/en-US/docs/Web/HTTP"},
            {"title": "RFC 9110 — HTTP Semantics", "url": "https://www.rfc-editor.org/rfc/rfc9110.html"},
            {"title": "OpenAPI Specification", "url": "https://spec.openapis.org/oas/latest.html"},
        ],
        "practice_exercises": [
            {"title": "API Contract Design", "prompt": "Design endpoints, request/response schemas, and status codes for a multi-tenant Booking API."},
            {"title": "Idempotency Header", "prompt": "Sketch the server table and flow ensuring duplicate `POST /payments` with the same `Idempotency-Key` only charges once."},
        ],
        "completion_criteria": [
            "Choose the right status code among 400, 401, 403, 404, 409, 422, 429, 502, and 503.",
            "Explain why cursor pagination beats offset pagination at scale.",
            "Explain how CORS preflight (`OPTIONS`) requests work.",
        ],
        "revision_questions": [
            {"q": "401 Unauthorized vs 403 Forbidden?", "a": "401 means unauthenticated (missing/invalid credentials); 403 means authenticated but lacking permission for the resource."},
            {"q": "Why is `PUT` idempotent while `POST` is not?", "a": "Sending the exact same `PUT` twice yields the same final resource state; repeating a `POST` typically creates duplicate records."},
            {"q": "What does `Cache-Control: no-store` guarantee?", "a": "Neither browsers nor intermediate proxies may store any part of the response (essential for tokens and sensitive PII)."},
        ],
    },
    {
        "slug": "sql-postgresql",
        "title": "SQL & PostgreSQL",
        "category": "Data Layer",
        "tier": 4,
        "order_index": 8,
        "difficulty": "Intermediate",
        "estimated_hours": 28,
        "xp_reward": 270,
        "pos_x": 620,
        "pos_y": 752,
        "prerequisites": ["dsa"],
        "summary": "Write expressive analytical & transactional SQL, design normalized schemas, tune B-Tree/GIN indexes with EXPLAIN ANALYZE, and master MVCC & ACID isolation.",
        "subtopics": [
            {"key": "modeling-constraints", "title": "Relational Modeling, Normalization (1NF–3NF), Keys & Constraints", "minutes": 75},
            {"key": "joins-agg", "title": "INNER/LEFT/FULL Joins, GROUP BY, HAVING & Subqueries", "minutes": 90},
            {"key": "ctes-windows", "title": "CTEs (incl. Recursive) & Window Functions (ROW_NUMBER, LAG, SUM OVER)", "minutes": 100},
            {"key": "indexes-explain", "title": "B-Tree, Composite, Partial & GIN Indexes + EXPLAIN ANALYZE", "minutes": 120},
            {"key": "acid-transactions", "title": "ACID, MVCC, Isolation Levels & SELECT ... FOR UPDATE", "minutes": 90},
            {"key": "postgres-features", "title": "JSONB, UPSERT (ON CONFLICT), Constraints & Connection Pooling", "minutes": 75},
        ],
        "detailed_notes": """### Indexes Are Trade-offs
A B-Tree index speeds up reads from `O(n)` seq scan to `O(log n)` index scan, but slows down writes because every `INSERT`/`UPDATE`/`DELETE` maintains the index.
For composite indexes `(a, b)`, the **leftmost prefix rule** applies: queries filtering on `a` or `(a, b)` use it; queries filtering *only* on `b` generally cannot.

### Transactions & Race Conditions
Checking `SELECT balance FROM accounts WHERE id = 1` in Python, checking `if balance >= 50`, and then running `UPDATE` creates a **TOCTOU race condition** under concurrent requests. Fix it with:
1. An atomic conditional update: `UPDATE accounts SET balance = balance - 50 WHERE id = 1 AND balance >= 50`, OR
2. Row-level locking: `SELECT ... FOR UPDATE` inside a transaction.

### Always Read `EXPLAIN ANALYZE`
Look for unexpected `Seq Scan` on large tables, huge row-estimate mismatches (stale stats → run `ANALYZE`), and `Sort` spilling to disk (`external merge`).""",
        "code_snippets": [
            {
                "title": "Window function: rank top 3 expenses per category",
                "language": "sql",
                "code": """WITH ranked AS (
    SELECT
        category,
        description,
        amount_cents,
        ROW_NUMBER() OVER (PARTITION BY category ORDER BY amount_cents DESC) AS rn
    FROM expenses
)
SELECT category, description, amount_cents
FROM ranked
WHERE rn <= 3;
""",
            },
            {
                "title": "Atomic conditional balance debit avoiding double-spend",
                "language": "sql",
                "code": """UPDATE accounts
SET balance_cents = balance_cents - :amount,
    updated_at = NOW()
WHERE id = :account_id
  AND balance_cents >= :amount
RETURNING balance_cents;
""",
            },
            {
                "title": "Partial index for active jobs only (smaller & faster)",
                "language": "sql",
                "code": """CREATE INDEX idx_jobs_pending_run_at
ON jobs (run_at)
WHERE status = 'pending';
""",
            },
        ],
        "common_mistakes": [
            "Using `OFFSET` for large pagination instead of keyset pagination.",
            "Putting functions on indexed columns (`WHERE LOWER(email) = ...`) without a matching expression index.",
            "Using `SELECT *` in production queries, preventing covering Index-Only Scans and wasting bandwidth.",
            "Forgetting indexes on foreign key columns, causing slow joins and table locks on parent deletes.",
            "Ignoring `N+1` query patterns triggered by ORMs.",
        ],
        "real_world_applications": [
            "Double-entry financial ledgers using `SERIALIZABLE` or atomic conditional updates.",
            "Preventing double-booking of hotel rooms/seats with PostgreSQL `EXCLUDE USING gist` range constraints.",
            "Analytics dashboards powered by CTEs and window functions.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — SQL & PostgreSQL Full Course", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+PostgreSQL+SQL+full+course"},
            {"title": "Hussein Nasser — PostgreSQL Indexing & MVCC Deep Dive", "channel": "Hussein Nasser", "url": "https://www.youtube.com/results?search_query=Hussein+Nasser+PostgreSQL+indexing+MVCC"},
        ],
        "official_docs": [
            {"title": "PostgreSQL 16 Documentation", "url": "https://www.postgresql.org/docs/16/"},
            {"title": "Use The Index, Luke! (Free SQL Indexing Guide)", "url": "https://use-the-index-luke.com/"},
        ],
        "practice_exercises": [
            {"title": "7-Day Rolling Sum", "prompt": "Write a SQL query calculating a 7-day rolling revenue total using a window frame (`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`)."},
            {"title": "URL Shortener Schema", "prompt": "Design normalized tables with unique slug index, expiration column, and click analytics counter."},
        ],
        "completion_criteria": [
            "Write CTEs, LEFT JOIN anti-joins (`WHERE b.id IS NULL`), and `ROW_NUMBER()` queries fluently.",
            "Read an `EXPLAIN ANALYZE` plan and justify adding a composite or partial index.",
            "Complete the URL Shortener assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "What is PostgreSQL's default transaction isolation level?", "a": "`READ COMMITTED` — each statement sees a snapshot of data committed before that statement began."},
            {"q": "Can an index on `(a, b)` efficiently answer `WHERE b = 10` alone?", "a": "Usually no, because B-Tree keys are sorted primarily by `a` (leftmost prefix rule)."},
            {"q": "What is the difference between `WHERE` and `HAVING`?", "a": "`WHERE` filters rows *before* grouping/aggregation; `HAVING` filters grouped rows *after* aggregation."},
        ],
    },
    {
        "slug": "fastapi-stack",
        "title": "FastAPI, Pydantic & SQLAlchemy",
        "category": "Web & APIs",
        "tier": 5,
        "order_index": 9,
        "difficulty": "Intermediate",
        "estimated_hours": 26,
        "xp_reward": 260,
        "pos_x": 465,
        "pos_y": 1116,
        "prerequisites": ["oop-patterns", "http-rest", "sql-postgresql"],
        "summary": "Build typed, documented, maintainable Python APIs with FastAPI dependency injection, Pydantic v2 validation, SQLAlchemy 2.0 ORM, and Alembic migrations.",
        "subtopics": [
            {"key": "routing-di", "title": "Path/Query Params, APIRouter & Dependency Injection (Depends)", "minutes": 75},
            {"key": "pydantic-v2", "title": "Pydantic v2 Schemas, Field Validators, model_config & Settings", "minutes": 75},
            {"key": "sqlalchemy-2", "title": "SQLAlchemy 2.0 Declarative Mapped Models, Relationships & Sessions", "minutes": 100},
            {"key": "eager-loading", "title": "Solving N+1 Queries (selectinload / joinedload)", "minutes": 60},
            {"key": "alembic", "title": "Alembic Schema Migrations, Autogenerate Review & Rollbacks", "minutes": 75},
            {"key": "errors-middleware", "title": "Global Exception Handlers, Lifespan Events & Middleware", "minutes": 60},
        ],
        "detailed_notes": """### Separate ORM Models from API Schemas
Never return raw SQLAlchemy ORM models directly or accept raw dicts for writes. Define explicit Pydantic schemas (`UserCreate`, `UserUpdate`, `UserOut`) to prevent **mass assignment vulnerabilities** (e.g. a user sending `{"is_admin": true}` on signup) and accidental password hash leaks.

### Dependency Injection Lifecycle
FastAPI's `Depends(get_db)` with `yield` creates one session per request, injects it into routes/services, and closes it deterministically in `finally` even when an HTTPException occurs.

### SQLAlchemy 2.0 Style
Prefer `select(User).where(User.email == email)` with `db.scalars(...).first()` over legacy 1.x `db.query(User)`. Use `Mapped[int]` / `mapped_column(...)` for full static type safety.

### Always Review Alembic Autogenerate
Alembic cannot always detect column renames (it emits drop + add, destroying data!) or every constraint change. Always inspect generated migration files and test `upgrade head` + `downgrade -1`.""",
        "code_snippets": [
            {
                "title": "FastAPI route with Pydantic v2 validation and injected DB session",
                "language": "python",
                "code": """from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

router = APIRouter(prefix="/tasks", tags=["tasks"])

class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    done: bool

@router.post("", response_model=TaskOut, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, db: Session = Depends(get_db)):
    task = Task(title=payload.title, done=False)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task
""",
            },
        ],
        "common_mistakes": [
            "Using blocking `time.sleep` or synchronous DB/HTTP calls inside an `async def` FastAPI route (freezes the entire event loop! Use regular `def` routes for sync I/O so FastAPI runs them in a threadpool).",
            "Forgetting `response_model=...`, accidentally leaking internal fields or `hashed_password`.",
            "Leaving `Base.metadata.create_all()` as the production migration strategy instead of Alembic.",
            "Triggering N+1 lazy loads inside list serialization loops instead of using `selectinload`.",
        ],
        "real_world_applications": [
            "High-throughput microservices with auto-generated OpenAPI/Swagger specs consumed by frontend and mobile clients.",
            "Strict runtime configuration loading via `pydantic-settings` failing fast at boot when required secrets are missing.",
        ],
        "youtube_tutorials": [
            {"title": "freeCodeCamp — FastAPI Course for Beginners", "channel": "freeCodeCamp", "url": "https://www.youtube.com/results?search_query=freeCodeCamp+FastAPI+Course"},
            {"title": "Coding for Entrepreneurs — FastAPI + SQLAlchemy + PostgreSQL", "channel": "Coding for Entrepreneurs", "url": "https://www.youtube.com/results?search_query=Coding+for+Entrepreneurs+FastAPI+PostgreSQL+SQLAlchemy"},
        ],
        "official_docs": [
            {"title": "FastAPI Official Documentation", "url": "https://fastapi.tiangolo.com/"},
            {"title": "Pydantic v2 Documentation", "url": "https://docs.pydantic.dev/latest/"},
            {"title": "SQLAlchemy 2.0 Documentation", "url": "https://docs.sqlalchemy.org/en/20/"},
            {"title": "Alembic Documentation", "url": "https://alembic.sqlalchemy.org/en/latest/"},
        ],
        "practice_exercises": [
            {"title": "CRUD + Pagination", "prompt": "Build a `/notes` APIRouter with cursor pagination, search filter, and Pydantic v2 validation."},
            {"title": "Safe Alembic Rename", "prompt": "Write an Alembic migration renaming a column using `op.alter_column(..., new_column_name=...)` without losing rows."},
        ],
        "completion_criteria": [
            "Explain when to use `def` vs `async def` in FastAPI route handlers.",
            "Separate SQLAlchemy models from Pydantic input/output schemas.",
            "Complete the REST API assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "What happens if you call blocking `requests.get()` inside an `async def` FastAPI endpoint?", "a": "It blocks the entire asyncio event loop, stalling every other concurrent request until it finishes. Use `httpx.AsyncClient` or a sync `def` endpoint."},
            {"q": "Why use `selectinload` for one-to-many relationships?", "a": "It fetches all child records in a single `WHERE parent_id IN (...)` query instead of firing one query per parent (N+1)."},
            {"q": "What security bug do separate input schemas prevent?", "a": "Mass assignment — callers cannot inject privileged columns like `role` or `is_verified`."},
        ],
    },
    {
        "slug": "auth-authz",
        "title": "Authentication & Authorization",
        "category": "Security & Identity",
        "tier": 5,
        "order_index": 10,
        "difficulty": "Intermediate",
        "estimated_hours": 18,
        "xp_reward": 230,
        "pos_x": 310,
        "pos_y": 1298,
        "prerequisites": ["http-rest", "fastapi-stack"],
        "summary": "Implement password hashing (Argon2/scrypt), JWT access/refresh flows, HTTP-only cookies vs tokens, OAuth2/OIDC, RBAC, and ownership checks.",
        "subtopics": [
            {"key": "passwords", "title": "Password Hashing (Argon2id / scrypt / bcrypt) & Constant-Time Compare", "minutes": 60},
            {"key": "sessions-vs-jwt", "title": "Server Sessions (Redis) vs Stateless JWTs + Refresh Rotation", "minutes": 75},
            {"key": "oauth2-oidc", "title": "OAuth 2.0 Authorization Code + PKCE & OpenID Connect", "minutes": 90},
            {"key": "rbac-abac", "title": "RBAC, ABAC & Object-Level Authorization (Preventing IDOR)", "minutes": 75},
            {"key": "revocation-csrf", "title": "Token Revocation, CSRF Protection & Cookie Flags (HttpOnly/SameSite/Secure)", "minutes": 60},
        ],
        "detailed_notes": """### Authentication vs Authorization
- **AuthN (Who are you?)**: password check, OAuth2, SSO, passkeys.
- **AuthZ (What can you do?)**: checking role (`admin`) AND object ownership (`resource.owner_id == current_user.id`).

### Password Storage Rules
Never encrypt passwords (reversible) or use fast hashes (`MD5`, `SHA-256`). Use a memory-hard KDF with a unique random salt per user: **Argon2id**, **scrypt**, or **bcrypt**. Compare secrets using `hmac.compare_digest` to resist timing attacks.

### JWT Best Practices
- Keep access tokens short-lived (5–60 min).
- Always specify allowed algorithms explicitly (`algorithms=["HS256"]`) to block algorithm-confusion attacks.
- Store **refresh tokens** with rotation and server-side revocation support so a stolen refresh token cannot live forever.
- Remember: JWT payloads are **Base64-encoded, NOT encrypted**—never put secrets inside claims!""",
        "code_snippets": [
            {
                "title": "Password hashing & constant-time verification with stdlib scrypt",
                "language": "python",
                "code": """import base64, hashlib, hmac, secrets

def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, n=16384, r=8, p=1, dklen=64)
    return f"{base64.b64encode(salt).decode()}${base64.b64encode(dk).decode()}"

def verify_password(password: str, stored: str) -> bool:
    salt_b64, dk_b64 = stored.split("$", 1)
    expected = base64.b64decode(dk_b64)
    actual = hashlib.scrypt(password.encode(), salt=base64.b64decode(salt_b64), n=16384, r=8, p=1, dklen=len(expected))
    return hmac.compare_digest(actual, expected)
""",
            },
        ],
        "common_mistakes": [
            "Using `SHA-256` without a memory-hard KDF for passwords.",
            "Checking only that a user is logged in without verifying `record.user_id == current_user.id` (IDOR vulnerability — OWASP API #1!).",
            "Passing `state`-less OAuth callbacks, leaving the flow vulnerable to login CSRF.",
            "Putting passwords, tokens, or PII inside JWT payloads.",
            "Returning different error messages for 'user not found' vs 'wrong password' (account enumeration).",
        ],
        "real_world_applications": [
            "GitHub OAuth2 Authorization Code flow connecting a user's repo with encrypted token storage (Fernet).",
            "Multi-tenant SaaS RBAC (`owner`, `editor`, `viewer`) enforced at service layer.",
        ],
        "youtube_tutorials": [
            {"title": "Web Authentication — Sessions, Cookies, JWT & OAuth2", "channel": "Various", "url": "https://www.youtube.com/results?search_query=JWT+vs+sessions+OAuth2+PKCE+explained"},
            {"title": "Authentication & Token Basics", "channel": "The Testing Academy", "url": "https://www.youtube.com/results?search_query=web+authentication+cookies+tokens+basics"},
        ],
        "official_docs": [
            {"title": "OWASP Authentication Cheat Sheet", "url": "https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html"},
            {"title": "OAuth 2.0 Simplified", "url": "https://www.oauth.com/"},
            {"title": "FastAPI Security Tutorial", "url": "https://fastapi.tiangolo.com/tutorial/security/"},
        ],
        "practice_exercises": [
            {"title": "Fix an IDOR", "prompt": "Audit a `/invoices/{id}` endpoint and add an object-level ownership check returning 403/404 when mismatched."},
            {"title": "Refresh Token Rotation", "prompt": "Design a table storing hashed refresh tokens with `revoked_at` and reuse detection."},
        ],
        "completion_criteria": [
            "Explain why JWTs are signed (integrity) rather than encrypted (confidentiality).",
            "Implement password hashing, JWT verification, and ownership enforcement.",
            "Complete the Authentication Service assignment passing all automated tests.",
        ],
        "revision_questions": [
            {"q": "How do you revoke a compromised stateless JWT before expiration?", "a": "Keep access token TTL short, maintain a Redis deny-list of revoked `jti` IDs (or bump a per-user `token_version`), and revoke the refresh token."},
            {"q": "Why does OAuth2 require a random `state` parameter?", "a": "To prevent CSRF attacks that bind an attacker's account to a victim's session."},
            {"q": "Why return identical messages for unknown email and wrong password?", "a": "To prevent attackers from enumerating which emails are registered."},
        ],
    },
    {
        "slug": "architecture-clean-code",
        "title": "Software Architecture & Clean Code",
        "category": "Architecture",
        "tier": 5,
        "order_index": 11,
        "difficulty": "Intermediate",
        "estimated_hours": 16,
        "xp_reward": 210,
        "pos_x": 0,
        "pos_y": 1298,
        "prerequisites": ["oop-patterns", "fastapi-stack"],
        "summary": "Structure maintainable backends with layered/hexagonal architecture, clear module boundaries, 12-factor config, clean naming, and pragmatic refactoring.",
        "subtopics": [
            {"key": "layered-hex", "title": "Layered vs Hexagonal (Ports & Adapters) Architecture", "minutes": 75},
            {"key": "clean-functions", "title": "Small Cohesive Functions, Guard Clauses & Explicit Errors", "minutes": 60},
            {"key": "twelve-factor", "title": "The Twelve-Factor App Methodology", "minutes": 60},
            {"key": "boundaries", "title": "Modularity, Coupling/Cohesion & Avoiding Distributed Monoliths", "minutes": 60},
            {"key": "docs-adrs", "title": "Architecture Decision Records (ADRs) & Refactoring Safely", "minutes": 45},
        ],
        "detailed_notes": """### Default to a Modular Monolith
Microservices multiply operational complexity (network failures, distributed transactions, version skew). Start with a **well-structured modular monolith**: clear domain packages (`auth/`, `billing/`, `bookings/`) communicating via explicit interfaces rather than reaching directly into each other's DB tables.

### Layered Backend Separation
1. **Routers / Controllers** — parse HTTP, call service, map domain errors to status codes.
2. **Services / Use Cases** — enforce business rules and coordinate transactions.
3. **Repositories / Gateways** — isolate SQLAlchemy queries and external HTTP SDKs.
4. **Domain Models / Schemas** — pure data structures and invariants.

### Guard Clauses Reduce Nesting
Return early on invalid states so the happy path stays flat and scannable.""",
        "code_snippets": [
            {
                "title": "Flat guard clauses vs deeply nested conditionals",
                "language": "python",
                "code": """def approve_booking(booking: Booking | None, actor: User) -> None:
    if booking is None:
        raise NotFoundError("Booking not found")
    if not actor.can_manage(booking.venue_id):
        raise ForbiddenError("Insufficient permissions")
    if booking.status != "pending":
        raise ConflictError(f"Cannot approve booking in status {booking.status}")

    booking.status = "confirmed"
""",
            },
        ],
        "common_mistakes": [
            "Putting SQL queries, validation, and SMTP calls directly inside FastAPI route handlers.",
            "Splitting into 8 microservices before having a second team or scaling bottleneck.",
            "Writing comments that restate *what* the code does instead of explaining *why* a trade-off was chosen.",
            "Refactoring code without automated regression tests in place first.",
        ],
        "real_world_applications": [
            "Swapping payment providers or cache layers without rewriting business services.",
            "Documenting key design decisions in versioned `docs/adr/*.md` files for future teammates.",
        ],
        "youtube_tutorials": [
            {"title": "Modular Monolith & Clean Architecture in Python", "channel": "ArjanCodes", "url": "https://www.youtube.com/results?search_query=ArjanCodes+clean+architecture+Python"},
            {"title": "Hexagonal Architecture Explained", "channel": "Various", "url": "https://www.youtube.com/results?search_query=hexagonal+architecture+ports+and+adapters+backend"},
        ],
        "official_docs": [
            {"title": "The Twelve-Factor App", "url": "https://12factor.net/"},
            {"title": "Architecture Patterns with Python (Cosmic Python)", "url": "https://www.cosmicpython.com/"},
        ],
        "practice_exercises": [
            {"title": "Service Extraction", "prompt": "Refactor a monolithic route function into router + service + repository layers."},
            {"title": "Write an ADR", "prompt": "Author a 1-page ADR comparing PostgreSQL vs MongoDB for a booking ledger."},
        ],
        "completion_criteria": [
            "Explain the dependency rule between routers, services, and repositories.",
            "Refactor nested conditionals into explicit guard clauses with domain exceptions.",
        ],
        "revision_questions": [
            {"q": "Why start with a modular monolith instead of microservices?", "a": "Lower latency, single-DB ACID transactions, simpler deployments/debugging, and easier refactoring while domain boundaries are still evolving."},
            {"q": "What is Factor III of the Twelve-Factor App?", "a": "Store config (credentials, URLs, feature flags) in environment variables, not hardcoded in source code."},
        ],
    },
]
