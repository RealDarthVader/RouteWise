from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health():
    assert client.get("/api/health").json() == {
        "status": "ok",
        "application": "RouteWise",
    }
