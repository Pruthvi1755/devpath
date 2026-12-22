from fastapi.testclient import TestClient


def test_subtopic_notebook_5state_exercise_lock_and_quiz(client: TestClient, auth_headers: dict[str, str]):
    # Fetch first subtopic of python-fundamentals
    topic = client.get("/api/v1/curriculum/topics/python-fundamentals", headers=auth_headers).json()
    sub_key = topic["subtopics"][0]["key"]

    lesson_resp = client.get(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}",
        headers=auth_headers,
    )
    assert lesson_resp.status_code == 200
    lesson = lesson_resp.json()
    assert len(lesson["lesson_cells"]) == 11
    assert lesson["exercises"][0]["solution"] is None  # Strictly hidden before attempt!
    assert lesson["exercises"][0]["hidden_test_count"] >= 1
    assert len(lesson["resources"]) >= 3

    # Self-reported 5-state status must NOT set verified=True
    st = client.put(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/status",
        json={"status": "practicing"},
        headers=auth_headers,
    )
    assert st.status_code == 200
    assert st.json()["status"] == "practicing"
    assert st.json()["verified"] is False

    # Unlock progressive hint
    ex_id = lesson["exercises"][0]["id"]
    hint_resp = client.post(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/exercises/{ex_id}/hint",
        headers=auth_headers,
    )
    assert hint_resp.status_code == 200
    assert hint_resp.json()["hints_unlocked"] == 1

    # Submit exercise (fail-closed when Docker unavailable -> pending_verification, never fake-passed!)
    sub_resp = client.post(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/exercises/{ex_id}/submit",
        json={"code": "def solve(value):\n    return value.strip().lower()\n"},
        headers=auth_headers,
    )
    assert sub_resp.status_code == 200
    assert sub_resp.json()["status"] in ("pending_verification", "attempted")
    assert sub_resp.json()["solution"] is not None  # Now unlocked after attempt

    # Mark resource watched/read
    res_id = lesson["resources"][0]["id"]
    r_tog = client.put(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/resources/{res_id}",
        json={"completed": True},
        headers=auth_headers,
    )
    assert r_tog.status_code == 200
    assert r_tog.json()["completed"] is True

    # Save notebook annotation
    ann = client.put(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/annotation",
        json={"content": "Strings are immutable in Python."},
        headers=auth_headers,
    )
    assert ann.status_code == 200

    # Grade MCQ + code prediction quiz
    answers = {
        q["id"]: q["correct_index"]
        for q in [*lesson["revision_data"]["mcqs"], *lesson["revision_data"]["code_predictions"]]
    }
    quiz = client.post(
        f"/api/v1/academy/topics/python-fundamentals/subtopics/{sub_key}/quiz",
        json={"answers": answers},
        headers=auth_headers,
    )
    assert quiz.status_code == 200
    assert quiz.json()["score_pct"] == 100.0
    assert quiz.json()["interval_days"] == 1


def test_sticky_notes_crud_search_and_markdown_export(client: TestClient, auth_headers: dict[str, str]):
    created = client.post(
        "/api/v1/notes/sticky",
        json={
            "topic_slug": "terminal-shell",
            "title": "Grep Flag",
            "content": "grep -rn 'pattern' .",
            "color": "neon",
            "pinned": True,
            "pos_x": 120,
            "pos_y": 60,
        },
        headers=auth_headers,
    )
    assert created.status_code == 201
    note_id = created.json()["id"]

    # Search
    found = client.get("/api/v1/notes/sticky?q=grep", headers=auth_headers)
    assert found.status_code == 200
    assert len(found.json()) == 1

    # Drag position update
    moved = client.put(
        f"/api/v1/notes/sticky/{note_id}",
        json={"pos_x": 240, "pos_y": 140, "color": "cyan"},
        headers=auth_headers,
    )
    assert moved.status_code == 200
    assert moved.json()["pos_x"] == 240
    assert moved.json()["color"] == "cyan"

    # Markdown export
    export = client.get("/api/v1/notes/export/terminal-shell", headers=auth_headers)
    assert export.status_code == 200
    assert "Grep Flag" in export.text
    assert "text/markdown" in export.headers["content-type"]

    # Delete
    deleted = client.delete(f"/api/v1/notes/sticky/{note_id}", headers=auth_headers)
    assert deleted.status_code == 200


def test_cms_coverage_validation_and_draft_toggle(client: TestClient, auth_headers: dict[str, str]):
    cov = client.get("/api/v1/cms/coverage", headers=auth_headers)
    assert cov.status_code == 200
    summary = cov.json()["summary"]
    assert summary["phases_total"] == 12
    assert summary["chapters_total"] == 44
    assert summary["subtopics_total"] == 402
    assert summary["notes_coverage_pct"] == 100.0
    assert summary["exercises_coverage_pct"] == 100.0
    assert summary["videos_coverage_pct"] == 100.0
    assert summary["docs_coverage_pct"] == 100.0
    assert summary["revision_coverage_pct"] == 100.0
    assert summary["warnings_count"] == 0

    val = client.post("/api/v1/cms/validate", headers=auth_headers)
    assert val.status_code == 200
    assert val.json()["valid"] is True

    ch = client.get("/api/v1/cms/chapters/terminal-shell", headers=auth_headers)
    assert ch.status_code == 200
    first_sub_key = ch.json()["subtopics"][0]["key"]

    patch = client.put(
        f"/api/v1/cms/subtopics/terminal-shell/{first_sub_key}",
        json={"publication_status": "draft"},
        headers=auth_headers,
    )
    assert patch.status_code == 200
    assert patch.json()["publication_status"] == "draft"
