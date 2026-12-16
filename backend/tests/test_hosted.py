"""Exercise the same SQL statements on SQLite locally and PostgreSQL in CI."""

import os

from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from backend import history
from backend.main import app, data

payload = dict(
    route_name="Campus",
    dataset_id=data["id"],
    request=dict(start="main_gate", stops=["south_gate"]),
)
path = "/api/history"


def test_visitor_isolation(monkeypatch, tmp_path):
    monkeypatch.setattr(history, "hosted", True)
    url = os.getenv("ROUTEWISE_TEST_POSTGRES")
    if url:
        monkeypatch.setenv("DATABASE_URL", url)
        history.cloud_engine.cache_clear()
        db = history.cloud_engine()
    else:
        db = create_engine("sqlite:///" + str(tmp_path / "hosted.db"))
        history.visitors.metadata.create_all(db)
        monkeypatch.setattr(history, "cloud_engine", lambda: db)
    with (
        TestClient(app, base_url="https://testserver") as alice,
        TestClient(app, base_url="https://testserver") as bob,
    ):
        saved = alice.post(path, json=payload)
        assert saved.status_code == 201
        assert (
            "HttpOnly" in saved.headers["set-cookie"]
            and "Secure" in saved.headers["set-cookie"]
        )
        item = path + "/" + str(saved.json()["id"])
        assert alice.get(path).json() == [saved.json()]
        assert "owner_hash" not in alice.get(item).json()
        assert "no-store" in alice.get(item + "/export").headers["cache-control"]
        assert bob.get(path).json() == []
        for prefix in ["", "/thapar"]:
            assert bob.get(prefix + item).status_code == 404
            assert bob.get(prefix + item + "/export").status_code == 404
            assert bob.delete(prefix + item).status_code == 404
        assert alice.get(item).is_success
        assert alice.delete(item).is_success
    db.dispose()
    if url:
        history.cloud_engine.cache_clear()


def test_missing_cloud_db(monkeypatch):
    monkeypatch.setattr(history, "hosted", True)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    history.cloud_engine.cache_clear()
    with TestClient(app) as client:
        assert client.get(path).status_code == 503
        assert client.post(path + "/export", json=payload).is_success
        assert client.post("/api/routes/optimize", json=payload["request"]).is_success


def test_driver_and_ssl_options():
    url = history.postgres_url("postgresql://example.invalid/app?sslmode=require")
    assert url.drivername == "postgresql+psycopg"
    assert url.query["sslmode"] == "require"
