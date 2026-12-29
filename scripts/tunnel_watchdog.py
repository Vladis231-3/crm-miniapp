"""Supervise the local bot and tunnel using only child process handles."""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from contextlib import contextmanager
from logging.handlers import RotatingFileHandler
from pathlib import Path
from urllib.request import urlopen
from uuid import uuid4

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
BACKEND = ROOT / "backend"
RUNTIME = ROOT / "runtime"
PORT = 8765
LOCAL = f"http://127.0.0.1:{PORT}"
PATTERN = re.compile(r"https://[A-Za-z0-9.-]+\.tunnelmole\.net(?=\s|$)")
log = logging.getLogger("watchdog")


@contextmanager
def exclusive(directory: Path):
    # Не восстанавливаем владение процессом из PID-файла после перезагрузки.
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / "watchdog.lock").open("a+b") as owner:
        if os.name == "nt":
            import msvcrt

            owner.seek(0)
            msvcrt.locking(owner.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def safe_config():
    settings = {**dotenv_values(BACKEND / ".env"), **os.environ}
    return (
        (settings.get("ALLOW_INSECURE_CLIENT_AUTH") or "").strip().lower() in {"false", "0", "no", "off"}
        and (settings.get("TELEGRAM_DELIVERY_MODE") or "polling").strip().lower() == "polling"
    )


def healthy(url: str) -> bool:
    try:
        with urlopen(f"{url}/api/health", timeout=8) as response:
            return (response.status == 200 and response.headers.get("X-Atmosfera-Ready") == "crm"
                    and json.loads(response.read(4096)).get("message") == "ok")
    except (OSError, ValueError, AttributeError):
        return False


def logger_for(name: str, directory: Path) -> logging.Logger:
    logger = logging.getLogger("watchdog." + name)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    if not logger.handlers:
        handler = RotatingFileHandler(directory / (name + ".log"), maxBytes=2_000_000, backupCount=5, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(message)s"))
        logger.addHandler(handler)
    return logger


class Child:
    def __init__(self, name: str, args: list[str], cwd: Path, *, runtime: Path, extra=None):
        self.instance = uuid4().hex
        self.name = name
        self.started = time.monotonic()
        self.url = None
        self.heartbeat = runtime / "bot-polling.json"
        env = dict(os.environ, PYTHONUTF8="1", PYTHONUNBUFFERED="1")
        if name == "bot":
            env.update(CRM_POLLING_HEARTBEAT=str(self.heartbeat), CRM_POLLING_INSTANCE=self.instance)
        env.update(extra or {})
        self.child = subprocess.Popen(
            args, cwd=cwd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            encoding="utf-8", errors="replace", env=env, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        self.logger = logger_for(name, runtime)
        self.logger.info("started pid=%s instance=%s path=%s", self.child.pid, self.instance, args[1])
        self.reader = threading.Thread(target=self._read_output, daemon=True)
        self.reader.start()

    def _read_output(self):
        for line in self.child.stdout:
            self.logger.info("%s", line.rstrip())
            if self.name == "tunnel":
                found = PATTERN.search(line)
                if found:
                    self.url = found[0]

    def alive(self):
        return self.child.poll() is None

    def polling_ok(self):
        if not self.alive():
            return False
        if time.monotonic() - self.started < 120:
            return True
        try:
            state = json.loads(self.heartbeat.read_text(encoding="utf-8"))
            return (state["instance"] == self.instance and state["pid"] == self.child.pid
                    and time.time() - self.heartbeat.stat().st_mtime < 120)
        except (OSError, ValueError, TypeError, KeyError):
            return False

    def stop(self, grace=50):
        # Popen сохраняет исходный дескриптор Windows. Повторное использование
        # номера PID или другой bot.py не может перенаправить остановку.
        if self.alive():
            try:
                self.child.stdin.close()
            except OSError:
                pass
            try:
                self.child.wait(timeout=grace)
            except subprocess.TimeoutExpired:
                self.logger.warning("timeout while stopping pid=%s", self.child.pid)
                self.child.terminate()
                self.child.wait(timeout=10)
        self.reader.join(timeout=3)
        self.child.stdout.close()
        self.child.stdin.close()


class Watchdog:
    def __init__(self, node: str):
        self.node = node
        self.tunnel: Child | None = None
        self.bot: Child | None = None
        self.current_url: str | None = None

    def close(self):
        if self.tunnel:
            self.tunnel.stop(grace=5)
            self.tunnel = None
        if self.bot:
            self.bot.stop()
            self.bot = None
        self.current_url = None

    def check(self):
        if not safe_config() or not healthy(LOCAL):
            self.close()
            log.warning("Tunnel disabled. Check local CRM on port %d, polling mode and secure auth.", PORT)
            return
        if self.tunnel and self.tunnel.alive():
            url = self.tunnel.url
            if (url and not healthy(url)) or (not url and time.monotonic() - self.tunnel.started > 60):
                self.close()
        if not self.tunnel or not self.tunnel.alive():
            self.close()
            folder = ROOT / "scripts" / "tunnel"
            self.tunnel = Child("tunnel", [self.node, str(folder / "client.mjs"), str(PORT)], folder,
                                runtime=RUNTIME, extra={"NO_COLOR": "1"})
            return
        url = self.tunnel.url
        if not url:
            return
        if self.current_url != url or not self.bot or not self.bot.polling_ok():
            if self.bot:
                self.bot.stop()
            # Передаём URL только своему процессу, не перезаписываем секреты в .env.
            self.bot = Child("bot", [sys.executable, str(BACKEND / "bot.py")], BACKEND,
                             runtime=RUNTIME, extra={"WEBAPP_URL": url})
            self.current_url = url
            log.info("Started bot for %s", url)


def main():
    global log

    with exclusive(RUNTIME):
        log = logger_for("tunnel_watchdog", RUNTIME)
        if not safe_config():
            raise SystemExit("Set ALLOW_INSECURE_CLIENT_AUTH=false and TELEGRAM_DELIVERY_MODE=polling.")
        node = shutil.which("node")
        if not node:
            raise SystemExit("Install Node.js first.")
        watchdog = Watchdog(node)
        try:
            while True:
                try:
                    watchdog.check()
                except Exception:
                    log.exception("Watchdog failed")
                time.sleep(15)
        finally:
            watchdog.close()


if __name__ == "__main__":
    main()
