"""Isolated code execution service.

SECURITY INVARIANT:
Arbitrary user code (Python, JavaScript, Bash) is NEVER executed directly on the
application host. It runs strictly inside ephemeral, resource-limited, network-disabled
Docker containers. When Docker is unavailable, execution fails closed with a clear
`sandbox_unavailable` response.
"""
from __future__ import annotations

import json
import shutil
import sqlite3
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

from app.config import get_settings

SQL_SAMPLE_SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL,
    role TEXT NOT NULL,
    country TEXT NOT NULL,
    created_at TEXT NOT NULL
);
INSERT INTO users VALUES
    (1, 'ada', 'engineer', 'UK', '2026-01-10'),
    (2, 'linus', 'admin', 'FI', '2026-01-15'),
    (3, 'grace', 'engineer', 'US', '2026-02-01'),
    (4, 'ken', 'developer', 'US', '2026-03-12'),
    (5, 'barbara', 'architect', 'US', '2026-04-05');

CREATE TABLE expenses (
    id INTEGER PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    category TEXT NOT NULL,
    description TEXT NOT NULL,
    amount_cents INTEGER NOT NULL,
    spent_at TEXT NOT NULL
);
INSERT INTO expenses VALUES
    (1, 1, 'cloud', 'PostgreSQL Managed DB', 4900, '2026-11-01'),
    (2, 1, 'cloud', 'Redis Cache Cluster', 2500, '2026-11-04'),
    (3, 2, 'books', 'Designing Data-Intensive Apps', 4200, '2026-11-06'),
    (4, 3, 'cloud', 'Object Storage S3', 1800, '2026-11-10'),
    (5, 3, 'hardware', 'Mechanical Keyboard', 16500, '2026-11-12'),
    (6, 4, 'books', 'Database Internals', 5100, '2026-11-15'),
    (7, 5, 'cloud', 'Kubernetes Nodes', 12000, '2026-11-20');

CREATE TABLE api_logs (
    id INTEGER PRIMARY KEY,
    method TEXT NOT NULL,
    path TEXT NOT NULL,
    status INTEGER NOT NULL,
    latency_ms INTEGER NOT NULL,
    created_at TEXT NOT NULL
);
INSERT INTO api_logs VALUES
    (1, 'GET', '/api/v1/roadmap', 200, 18, '2026-12-20T10:00:00Z'),
    (2, 'POST', '/api/v1/auth/login', 200, 94, '2026-12-20T10:01:00Z'),
    (3, 'POST', '/api/v1/bookings', 201, 46, '2026-12-20T10:02:00Z'),
    (4, 'POST', '/api/v1/bookings', 409, 22, '2026-12-20T10:02:01Z'),
    (5, 'GET', '/api/v1/users/999', 404, 12, '2026-12-20T10:03:00Z'),
    (6, 'GET', '/api/v1/reports', 500, 412, '2026-12-20T10:04:00Z');
"""

_ALLOWED_SQLITE_ACTIONS = {
    sqlite3.SQLITE_SELECT,
    sqlite3.SQLITE_READ,
    sqlite3.SQLITE_FUNCTION,
    sqlite3.SQLITE_CREATE_TABLE,
    sqlite3.SQLITE_CREATE_TEMP_TABLE,
    sqlite3.SQLITE_CREATE_INDEX,
    sqlite3.SQLITE_INSERT,
    sqlite3.SQLITE_UPDATE,
    sqlite3.SQLITE_DELETE,
    sqlite3.SQLITE_TRANSACTION,
    sqlite3.SQLITE_DROP_TABLE,
    sqlite3.SQLITE_DROP_INDEX,
    sqlite3.SQLITE_ANALYZE,
}


def docker_status() -> dict[str, Any]:
    settings = get_settings()
    docker_bin = shutil.which("docker")
    if not docker_bin or not settings.sandbox_enabled:
        return {
            "available": False,
            "reason": "Docker CLI not found or sandbox disabled. Arbitrary Python/JS/Bash execution is disabled on the host for security.",
            "python_image": settings.sandbox_python_image,
            "node_image": settings.sandbox_node_image,
        }
    try:
        proc = subprocess.run(
            [docker_bin, "info", "--format", "{{.ServerVersion}}"],
            capture_output=True,
            text=True,
            timeout=2.5,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return {
                "available": True,
                "docker_version": proc.stdout.strip(),
                "python_image": settings.sandbox_python_image,
                "node_image": settings.sandbox_node_image,
            }
        return {
            "available": False,
            "reason": "Docker daemon is not running or inaccessible.",
            "python_image": settings.sandbox_python_image,
            "node_image": settings.sandbox_node_image,
        }
    except Exception as exc:
        return {
            "available": False,
            "reason": f"Docker check failed: {exc}",
            "python_image": settings.sandbox_python_image,
            "node_image": settings.sandbox_node_image,
        }


def _safe_filename(name: str) -> str:
    clean = Path(name).name
    if not clean or clean in {".", ".."}:
        raise ValueError(f"Invalid filename: {name}")
    return clean


def run_in_docker_sandbox(
    language: str,
    code: str,
    stdin: str = "",
    files: dict[str, str] | None = None,
) -> dict[str, Any]:
    settings = get_settings()
    status = docker_status()
    if not status["available"]:
        return {
            "executed": False,
            "status": "sandbox_unavailable",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "duration_ms": 0,
            "isolation": "blocked-fail-closed",
            "message": (
                f"{status['reason']} DevPath never executes untrusted code on the host. "
                "Start Docker and build sandbox images (`docker compose --profile sandbox-build build`) to enable live execution."
            ),
        }

    docker_bin = shutil.which("docker")
    assert docker_bin is not None

    start = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="devpath_sbx_") as tmp_dir:
        tmp_path = Path(tmp_dir)
        if files:
            for fname, fcontent in files.items():
                target = tmp_path / _safe_filename(fname)
                target.write_text(fcontent, encoding="utf-8")

        if language == "python":
            entry = tmp_path / "_entry.py"
            entry.write_text(code, encoding="utf-8")
            image = settings.sandbox_python_image
            inner_cmd = ["python3", "-I", "-u", "/workspace/_entry.py"]
        elif language == "javascript":
            entry = tmp_path / "_entry.js"
            entry.write_text(code, encoding="utf-8")
            image = settings.sandbox_node_image
            inner_cmd = ["node", "/workspace/_entry.js"]
        elif language == "bash":
            entry = tmp_path / "_entry.sh"
            entry.write_text(code, encoding="utf-8")
            image = settings.sandbox_python_image
            inner_cmd = ["sh", "/workspace/_entry.sh"]
        else:
            return {
                "executed": False,
                "status": "error",
                "stderr": f"Unsupported Docker sandbox language: {language}",
                "isolation": "none",
            }

        cmd = [
            docker_bin,
            "run",
            "--rm",
            "-i",
            "--network",
            "none",
            "--read-only",
            "--tmpfs",
            "/tmp:rw,noexec,nosuid,size=16m",
            "--memory",
            settings.sandbox_memory_limit,
            "--memory-swap",
            settings.sandbox_memory_limit,
            "--cpus",
            settings.sandbox_cpu_limit,
            "--pids-limit",
            str(settings.sandbox_pids_limit),
            "--cap-drop",
            "ALL",
            "--security-opt",
            "no-new-privileges",
            "--user",
            "10001:10001",
            "-v",
            f"{tmp_path}:/workspace:ro",
            "-w",
            "/workspace",
            image,
            *inner_cmd,
        ]

        try:
            proc = subprocess.run(
                cmd,
                input=stdin,
                capture_output=True,
                text=True,
                timeout=settings.sandbox_timeout_seconds,
                check=False,
            )
            duration_ms = round((time.perf_counter() - start) * 1000)
            stdout = proc.stdout[:32000]
            stderr = proc.stderr[:32000]
            return {
                "executed": True,
                "status": "ok" if proc.returncode == 0 else "error",
                "stdout": stdout,
                "stderr": stderr,
                "exit_code": proc.returncode,
                "duration_ms": duration_ms,
                "isolation": f"docker({image}, net=none, ro, mem={settings.sandbox_memory_limit}, cpu={settings.sandbox_cpu_limit})",
                "message": "Executed inside isolated Docker sandbox.",
            }
        except subprocess.TimeoutExpired:
            return {
                "executed": True,
                "status": "timeout",
                "stdout": "",
                "stderr": f"Execution killed after exceeding {settings.sandbox_timeout_seconds}s timeout.",
                "exit_code": 124,
                "duration_ms": settings.sandbox_timeout_seconds * 1000,
                "isolation": f"docker({image})",
                "message": "Sandbox timeout exceeded.",
            }


def run_sql_sandbox(query: str) -> dict[str, Any]:
    """Execute SQL safely inside an ephemeral in-memory SQLite DB with strict authorizer."""
    start = time.perf_counter()
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    try:
        conn.executescript(SQL_SAMPLE_SCHEMA)

        def _authorizer(action: int, *_args: Any) -> int:
            return sqlite3.SQLITE_OK if action in _ALLOWED_SQLITE_ACTIONS else sqlite3.SQLITE_DENY

        conn.set_authorizer(_authorizer)
        cur = conn.cursor()
        statements = [s.strip() for s in query.split(";") if s.strip()]
        if not statements:
            return {
                "executed": False,
                "status": "error",
                "stderr": "Enter a SQL query to run.",
                "isolation": "ephemeral-sqlite-memory",
            }
        last_rows: list[dict[str, Any]] = []
        last_cols: list[str] = []
        affected = 0
        for stmt in statements:
            cur.execute(stmt)
            if cur.description:
                last_cols = [d[0] for d in cur.description]
                last_rows = [dict(r) for r in cur.fetchmany(200)]
            else:
                affected += max(0, cur.rowcount)
        conn.commit()
        duration_ms = round((time.perf_counter() - start) * 1000)
        summary = (
            f"Returned {len(last_rows)} row(s)." if last_cols else f"Statement OK ({affected} row(s) affected)."
        )
        return {
            "executed": True,
            "status": "ok",
            "stdout": summary,
            "stderr": "",
            "exit_code": 0,
            "duration_ms": duration_ms,
            "columns": last_cols,
            "rows": last_rows,
            "isolation": "ephemeral-sqlite-memory (PostgreSQL syntax mode available via Docker Compose)",
            "message": "Executed against sample schema: users, expenses, api_logs.",
        }
    except sqlite3.Error as exc:
        return {
            "executed": True,
            "status": "error",
            "stdout": "",
            "stderr": f"SQL Error: {exc}",
            "exit_code": 1,
            "duration_ms": round((time.perf_counter() - start) * 1000),
            "isolation": "ephemeral-sqlite-memory",
            "message": "SQL query failed.",
        }
    finally:
        conn.close()


def execute_code(
    language: str,
    code: str,
    stdin: str = "",
    files: dict[str, str] | None = None,
) -> dict[str, Any]:
    if language == "sql":
        return run_sql_sandbox(code)
    if language in {"html", "css"}:
        return {
            "executed": False,
            "status": "preview_only",
            "stdout": "HTML/CSS renders directly in the sandboxed Project Preview pane.",
            "isolation": "sandboxed-iframe",
            "message": "Switch to the Preview tab to view rendered output.",
        }
    if language == "json":
        try:
            parsed = json.loads(code)
            formatted = json.dumps(parsed, indent=2)
            return {
                "executed": True,
                "status": "ok",
                "stdout": f"Valid JSON.\n{formatted[:4000]}",
                "exit_code": 0,
                "duration_ms": 1,
                "isolation": "pure-parser",
                "message": "JSON syntax validated.",
            }
        except json.JSONDecodeError as exc:
            return {
                "executed": True,
                "status": "error",
                "stderr": f"JSONDecodeError at line {exc.lineno}, col {exc.colno}: {exc.msg}",
                "exit_code": 1,
                "duration_ms": 1,
                "isolation": "pure-parser",
                "message": "Invalid JSON syntax.",
            }
    if language == "yaml":
        # Safe structural indentation check without external dependency or eval
        lines = code.splitlines()
        for idx, line in enumerate(lines, start=1):
            if "\t" in line[: len(line) - len(line.lstrip())]:
                return {
                    "executed": True,
                    "status": "error",
                    "stderr": f"YAML syntax error on line {idx}: tabs are not permitted for indentation.",
                    "exit_code": 1,
                    "isolation": "pure-parser",
                    "message": "Invalid YAML indentation.",
                }
        return {
            "executed": True,
            "status": "ok",
            "stdout": f"YAML basic syntax check passed ({len(lines)} lines).",
            "exit_code": 0,
            "duration_ms": 1,
            "isolation": "pure-parser",
            "message": "YAML validated (basic check).",
        }
    return run_in_docker_sandbox(language, code, stdin=stdin, files=files)
