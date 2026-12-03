from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)  # no "with": skips DB startup, so no database needed


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_public_pages_load():
    for path in ("/", "/login", "/register"):
        assert client.get(path).status_code == 200


def test_dashboard_redirects_when_logged_out():
    r = client.get("/dashboard", follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/login"


def test_verify_without_phone_goes_to_login():
    r = client.get("/verify", follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/login"
