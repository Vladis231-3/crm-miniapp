"""Локальный сервер Windows. Порт резервируется до любых изменений в базе."""

from __future__ import annotations

import json
import os
import socket
import sys
import threading
import time
from contextlib import asynccontextmanager
from pathlib import Path


def main() -> None:
    from desktop.storage import configure_storage, mark_storage_ready

    frozen = getattr(sys, "frozen", False)
    controlled = os.getenv("ATMOSFERA_CHILD") == "1"
    if frozen:
        try:
            data = configure_storage(Path(sys.executable).resolve().parent)
        except (OSError, RuntimeError, ValueError):
            if controlled:
                print("ATMOSFERA_ERROR=storage", flush=True)
            raise
        os.environ.setdefault("ALLOW_DEMO_SEED_DATA", "false")
        os.environ["ALLOW_INSECURE_CLIENT_AUTH"] = "false"

    import uvicorn
    from app.config import get_settings

    settings = get_settings()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            listener.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        listener.bind(("127.0.0.1", settings.api_port))
        port = listener.getsockname()[1]
        print(f"ATMOSFERA_PORT={port}", flush=True)

        from app.main import app

        if frozen:
            original_lifespan = app.router.lifespan_context

            @asynccontextmanager
            async def desktop_lifespan(application):
                async with original_lifespan(application) as state:
                    mark_storage_ready(data)
                    yield state

            app.router.lifespan_context = desktop_lifespan

        manifest = Path(getattr(sys, "_MEIPASS", ".")) / "desktop-build.json"
        build = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
        instance = os.environ.pop("ATMOSFERA_INSTANCE", "")

        @app.get("/api/desktop/health", include_in_schema=False)
        def desktop_health():
            return {"message": "ok", **build, "instance": instance, "port": port}

        server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, reload=False))

        def on_ready():
            while not server.started and not server.should_exit:
                time.sleep(0.1)
            if server.started and not server.should_exit and "--open-browser" in sys.argv and not controlled:
                import webbrowser
                webbrowser.open(f"http://127.0.0.1:{port}/")

        def wait_for_parent():
            # Electron завершает поток при выходе. При аварии родителя получаем EOF.
            try:
                sys.stdin.buffer.readline()
            finally:
                server.should_exit = True

        threading.Thread(target=on_ready, daemon=True).start()
        if controlled:
            threading.Thread(target=wait_for_parent, daemon=True).start()
        server.run(sockets=[listener])
        if not server.started:
            raise SystemExit(1)


if __name__ == "__main__":
    if getattr(sys, "frozen", False) and os.getenv("ATMOSFERA_CHILD") != "1":
        original_stdin = sys.stdin
        with open(os.devnull, encoding="utf-8") as empty:
            sys.stdin = empty
            try:
                main()
            finally:
                sys.stdin = original_stdin
    else:
        main()
