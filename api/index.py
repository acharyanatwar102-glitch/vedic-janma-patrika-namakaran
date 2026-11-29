"""Vercel serverless entry point: exposes the FastAPI app from /backend as one Python function."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.main import app  # noqa: E402,F401  (Vercel looks for the ASGI variable named `app`)
