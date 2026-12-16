"""Check the production entry point independently of local app imports."""

import os
import subprocess
import sys
from pathlib import Path


def test_public_bundle():
    env = os.environ.copy()
    env.pop("DATABASE_URL", None)
    subprocess.run(
        [
            sys.executable,
            "-c",
            """
from main import app
from fastapi.testclient import TestClient
from backend import history

with TestClient(app) as client:
    assert history.engine is None
    assert client.get('/thapar/api/graph').json()['hosted']
    assert client.get('/thapar/api/graph').json()['browser_history']
    for path in ['/', '/src/main.js', '/src/style.css', '/api/health']:
        assert client.get(path).status_code == 200
    for path in ['/src/thapar.png', '/smoke.html', '/dist/src/thapar.png']:
        assert client.get(path).status_code == 404
    assert client.get('/api/history').status_code == 503
""",
        ],
        cwd=Path(__file__).parents[2],
        env=env,
        check=True,
    )
