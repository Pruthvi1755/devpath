from fastapi.testclient import TestClient


def test_full_12_phase_academy_roadmap_seeded(client: TestClient, auth_headers: dict[str, str]):
    resp = client.get("/api/v1/curriculum/roadmap", headers=auth_headers)
    assert resp.status_code == 200
    nodes = resp.json()
    assert len(nodes) == 44
    assert nodes[0]["slug"] == "terminal-shell"
    assert nodes[0]["status"] == "available"
    assert nodes[0]["phase_number"] == 1
    assert nodes[-1]["slug"] == "career-readiness"
    assert nodes[-1]["is_parallel"] is True

    by_slug = {n["slug"]: n for n in nodes}
    assert by_slug["dsa"]["is_parallel"] is True
    assert by_slug["advanced-infra"]["is_optional"] is True
    # Strict top-to-bottom vertical coordinates
    for n in nodes:
        for p in n["prerequisites"]:
            assert by_slug[p]["pos_y"] < n["pos_y"], f"{p} -> {n['slug']} not downward"


def test_topic_detail_checklist_notes_and_revision(client: TestClient, auth_headers: dict[str, str]):
    detail_resp = client.get("/api/v1/curriculum/topics/terminal-shell", headers=auth_headers)
    assert detail_resp.status_code == 200
    detail = detail_resp.json()
    assert len(detail["subtopics"]) == 9
    assert len(detail["code_snippets"]) >= 1
    assert len(detail["common_mistakes"]) >= 2
    assert len(detail["youtube_tutorials"]) >= 1
    assert len(detail["official_docs"]) >= 1
    assert len(detail["revision_questions"]) >= 1
    assert detail["recommended_next_slug"] is not None

    first_key = detail["subtopics"][0]["key"]
    tog = client.put(
        f"/api/v1/curriculum/topics/terminal-shell/subtopics/{first_key}",
        json={"completed": True},
        headers=auth_headers,
    )
    assert tog.status_code == 200
    assert tog.json()["xp"] >= 20
    assert tog.json()["status"] == "in_progress"

    note = client.put(
        "/api/v1/curriculum/topics/terminal-shell/notes",
        json={"content": "Remember set -euo pipefail in every script."},
        headers=auth_headers,
    )
    assert note.status_code == 200

    rev = client.post(
        "/api/v1/curriculum/topics/terminal-shell/review",
        json={"confidence": 4, "quiz_score_pct": 85},
        headers=auth_headers,
    )
    assert rev.status_code == 200
    assert rev.json()["interval_days"] == 1

    # Verify progression dashboard reflects real work
    dash = client.get("/api/v1/progression/dashboard", headers=auth_headers)
    assert dash.status_code == 200
    d = dash.json()
    assert d["xp"] >= 35
    assert d["streak_days"] == 1
    assert d["topics_total"] == 44
    assert d["assignments_total"] == 15
    assert len(d["heatmap"]) == 140
    assert len(d["achievements"]) == 12
    assert any(a["slug"] == "first-subtopic" and a["unlocked"] for a in d["achievements"])
