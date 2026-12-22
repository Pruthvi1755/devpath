from fastapi.testclient import TestClient


def test_health_endpoint(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["openai_configured"] is False


def test_register_login_refresh_and_me(client: TestClient):
    reg = client.post(
        "/api/v1/auth/register",
        json={"username": "ada_lovelace", "email": "ada@example.com", "password": "StrongPassword!99"},
    )
    assert reg.status_code == 201
    tokens = reg.json()
    assert tokens["user"]["rank"] == "Novice"
    assert "hashed_password" not in tokens["user"]

    # Duplicate rejected
    dup = client.post(
        "/api/v1/auth/register",
        json={"username": "ada_lovelace", "email": "other@example.com", "password": "StrongPassword!99"},
    )
    assert dup.status_code == 409

    # Wrong password returns generic error (no enumeration)
    bad = client.post("/api/v1/auth/login", json={"identifier": "ada@example.com", "password": "wrong"})
    assert bad.status_code == 401
    missing = client.post("/api/v1/auth/login", json={"identifier": "nobody@example.com", "password": "wrong"})
    assert missing.status_code == 401
    assert bad.json()["detail"] == missing.json()["detail"]

    # Login by username succeeds
    ok = client.post("/api/v1/auth/login", json={"identifier": "ada_lovelace", "password": "StrongPassword!99"})
    assert ok.status_code == 200

    # Refresh succeeds
    ref = client.post("/api/v1/auth/refresh", json={"refresh_token": ok.json()["refresh_token"]})
    assert ref.status_code == 200

    # /me requires auth
    assert client.get("/api/v1/auth/me").status_code == 401
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {ref.json()['access_token']}"})
    assert me.status_code == 200
    assert me.json()["username"] == "ada_lovelace"
