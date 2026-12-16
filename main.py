"""Vercel imports this entrypoint. Use backend.main:app for local SQLite."""

import os

os.environ["ROUTEWISE_HOSTED"] = "1"

from backend.main import app as app  # noqa: E402
