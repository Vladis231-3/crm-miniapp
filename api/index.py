"""Vercel FastAPI entrypoint. The framework forwards the original request path.
Static files are copied to .vercel/output/static/ by the build. Unknown frontend paths
fall back to the bundled SPA through the FastAPI middleware.
Booking notifications get a first attempt after commit, before the response.
VERCEL disables the outbox thread. RUN_EMBEDDED_BOT=false disables polling.
"""
from backend.app.main import app
