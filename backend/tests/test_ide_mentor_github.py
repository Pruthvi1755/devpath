from fastapi.testclient import TestClient


def test_workspace_autosave_crud_and_path_traversal_blocked(client: TestClient, auth_headers: dict[str, str]):
    files = client.get("/api/v1/workspace/files", headers=auth_headers)
    assert files.status_code == 200
    assert len(files.json()) >= 3

    saved = client.put(
        "/api/v1/workspace/files",
        json={"path": "notes/test.py", "language": "python", "content": "print('hi')"},
        headers=auth_headers,
    )
    assert saved.status_code == 200
    assert saved.json()["is_dirty_for_github"] is True

    bad = client.put(
        "/api/v1/workspace/files",
        json={"path": "../../etc/passwd", "language": "bash", "content": "nope"},
        headers=auth_headers,
    )
    assert bad.status_code == 400

    deleted = client.delete("/api/v1/workspace/files?path=notes/test.py", headers=auth_headers)
    assert deleted.status_code == 200


def test_sandbox_sql_json_yaml_and_host_execution_blocked(client: TestClient, auth_headers: dict[str, str]):
    # SQL runs safely in ephemeral in-memory SQLite
    sql = client.post(
        "/api/v1/sandbox/run",
        json={"language": "sql", "code": "SELECT category, COUNT(*) AS cnt FROM expenses GROUP BY category;"},
        headers=auth_headers,
    )
    assert sql.status_code == 200
    body = sql.json()
    assert body["status"] == "ok"
    assert len(body["rows"]) >= 2

    # ATTACH DATABASE blocked by SQLite authorizer
    evil_sql = client.post(
        "/api/v1/sandbox/run",
        json={"language": "sql", "code": "ATTACH DATABASE '/tmp/evil.db' AS evil;"},
        headers=auth_headers,
    )
    assert evil_sql.status_code == 200
    assert evil_sql.json()["status"] == "error"

    # JSON validation
    js = client.post(
        "/api/v1/sandbox/run",
        json={"language": "json", "code": '{"ok": true}'},
        headers=auth_headers,
    )
    assert js.status_code == 200
    assert js.json()["status"] == "ok"

    # Arbitrary Python must NOT run directly on host when Docker is absent
    py = client.post(
        "/api/v1/sandbox/run",
        json={"language": "python", "code": "import os; print(os.listdir('/'))"},
        headers=auth_headers,
    )
    assert py.status_code == 200
    assert py.json()["status"] in {"sandbox_unavailable", "ok"}
    if py.json()["status"] == "sandbox_unavailable":
        assert py.json()["executed"] is False
        assert "blocked-fail-closed" in py.json()["isolation"]


def test_assignments_never_marked_complete_without_sandbox_pass(client: TestClient, auth_headers: dict[str, str]):
    listing = client.get("/api/v1/assignments", headers=auth_headers)
    assert listing.status_code == 200
    items = listing.json()
    assert len(items) == 15
    assert any(a["is_capstone"] and a["slug"] == "booking-platform" for a in items)

    submit = client.post(
        "/api/v1/assignments/cli-file-organizer/submit",
        json={"files": {"organizer.py": "def classify_file(x): return 'others'\ndef plan_organization(x): return {}"}},
        headers=auth_headers,
    )
    assert submit.status_code == 200
    res = submit.json()
    assert res["status"] in {"pending_verification", "failed"}
    assert res["status"] != "passed"


def test_mentor_socratic_modes_and_persistence(client: TestClient, auth_headers: dict[str, str]):
    reply = client.post(
        "/api/v1/mentor/chat",
        json={
            "mode": "debug",
            "message": "Why does my loop fail?",
            "topic_slug": "python-core",
            "error_context": "KeyError: 'email'",
        },
        headers=auth_headers,
    )
    assert reply.status_code == 200
    body = reply.json()
    assert body["provider"] == "socratic-local"
    assert "KeyError" in body["assistant_message"]["content"]

    convos = client.get("/api/v1/mentor/conversations", headers=auth_headers)
    assert convos.status_code == 200
    assert len(convos.json()) == 1
    assert len(convos.json()[0]["messages"]) == 2


def test_github_status_and_unconfigured_oauth(client: TestClient, auth_headers: dict[str, str]):
    st = client.get("/api/v1/github/status", headers=auth_headers)
    assert st.status_code == 200
    assert st.json()["connected"] is False
    assert st.json()["oauth_configured"] is False

    url = client.get("/api/v1/github/authorize-url", headers=auth_headers)
    assert url.status_code == 503
