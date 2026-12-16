import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_index(client):
    res = client.get("/")
    assert res.status_code == 200
    assert res.get_json() == {"service": "devsecops-pipeline", "status": "ok"}


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_not_found_returns_json(client):
    res = client.get("/does-not-exist")
    assert res.status_code == 404
    assert res.get_json() == {"error": "not found"}


def test_security_headers(client):
    res = client.get("/health")
    assert res.headers.get("X-Content-Type-Options") == "nosniff"
    assert res.headers.get("X-Frame-Options") == "DENY"
    assert res.headers.get("Referrer-Policy") == "no-referrer"
    csp = res.headers.get("Content-Security-Policy", "")
    assert "default-src 'none'" in csp
    assert "frame-ancestors 'none'" in csp
    assert "form-action 'none'" in csp
    assert "base-uri 'none'" in csp
    assert res.headers.get("Cross-Origin-Resource-Policy") == "same-origin"
    assert res.headers.get("Cross-Origin-Opener-Policy") == "same-origin"
    assert res.headers.get("Cross-Origin-Embedder-Policy") == "require-corp"
    assert res.headers.get("Cache-Control") == "no-store"


def test_get_users(client):
    res = client.get("/users")
    assert res.status_code == 200
    assert res.get_json() == [
        {"id": 1, "name": "Alice"},
        {"id": 2, "name": "Bob"},
    ]


def test_login(client):
    res = client.post("/login", json={"username": "Alice"})
    assert res.status_code == 200
    assert res.get_json() == {"message": "Welcome Alice"}


def test_login_trims_whitespace(client):
    res = client.post("/login", json={"username": "  Alice  "})
    assert res.status_code == 200
    assert res.get_json() == {"message": "Welcome Alice"}


def test_login_no_username(client):
    res = client.post("/login", json={})
    assert res.status_code == 400
    assert res.get_json() == {"error": "username required"}


@pytest.mark.parametrize("username", ["", "   ", None, 123, ["Alice"]])
def test_login_invalid_username_values(client, username):
    res = client.post("/login", json={"username": username})
    assert res.status_code == 400
    assert res.get_json() == {"error": "username required"}


def test_login_invalid_json_bodies(client):
    for kwargs in (
        {"data": "null", "content_type": "application/json"},
        {"json": []},
        {"data": "{bad json", "content_type": "application/json"},
        {"data": "username=Alice"},
    ):
        res = client.post("/login", **kwargs)
        assert res.status_code == 400
        assert res.get_json() == {"error": "JSON object required"}
