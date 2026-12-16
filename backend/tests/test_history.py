import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from backend import history
from backend.main import app, data


@pytest.fixture
def db(tmp_path, monkeypatch):
    engine = create_engine("sqlite:///" + str(tmp_path / "test.db"))
    monkeypatch.setattr(history, "engine", engine)
    with TestClient(app) as client:
        yield client
    engine.dispose()


url = "/api/history"
body = dict(
    route_name="Trip",
    dataset_id=data["id"],
    request=dict(start="main_gate", stops=["south_gate"]),
)


def test_save(db):
    r = db.post(url, json=body)
    assert r.status_code == 201
    assert db.get(url).json() == [r.json()]
    assert db.get(url + "/1").json() == r.json()
    assert "main_gate" in db.get(url + "/1/export").text
    assert db.delete(url + "/1").is_success
    assert not db.get(url).json()


def test_unknown(db):
    assert db.get(url + "/77").status_code == 404


def test_network(db):
    assert db.post(url, json={**body, "dataset_id": "other"}).status_code == 409


def test_export(db):
    assert "'=3" in db.post(url + "/export", json={**body, "route_name": "=3"}).text
    assert db.get(url).json() == []
