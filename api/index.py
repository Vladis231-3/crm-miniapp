"""Vercel serverless entrypoint: all /api/* rewrites land here.

Vercel forwards the original request path to this single ASGI app,
so `destination: /api/index` (without $1) is intentional: FastAPI
routes by the original URL, not by the rewritten file path.
Booking notifications get a first attempt after commit, before the response.
VERCEL disables the outbox thread. RUN_EMBEDDED_BOT=false disables polling.
"""
from backend.app.main import app
