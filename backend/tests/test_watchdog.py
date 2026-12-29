"""Run disposable local children. Never start the Telegram bot or a tunnel."""

import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import pytest


@pytest.fixture
def watchdog(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parents[2] / "scripts" / "tunnel_watchdog.py"
    spec = importlib.util.spec_from_file_location("test_supervisor", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.setattr(module, "RUNTIME", tmp_path)
    monkeypatch.setattr(module, "BACKEND", tmp_path)
    monkeypatch.delenv("TELEGRAM_DELIVERY_MODE", raising=False)
    monkeypatch.delenv("ALLOW_INSECURE_CLIENT_AUTH", raising=False)
    return module


def test_stop_only_the_owned_child_keep_other_bot_and_existing_log(watchdog, tmp_path):
    first = tmp_path / "CRM first" / "backend"
    other = tmp_path / "CRM second" / "backend"
    for folder in (first, other):
        folder.mkdir(parents=True)
        (folder / "bot.py").write_text(
            "import sys\nprint('ready', flush=True)\nsys.stdin.readline()\nprint('closed', flush=True)\n",
            encoding="utf-8",
        )
    log = tmp_path / "bot.log"
    log.write_text("first log\n", encoding="utf-8")
    a = watchdog.Child("bot", [sys.executable, str(first / "bot.py")], first, runtime=tmp_path)
    b = watchdog.Child("other", [sys.executable, str(other / "bot.py")], other, runtime=tmp_path)
    try:
        assert a.alive() and b.alive()
        a.started -= 125
        assert not a.polling_ok()
        a.heartbeat.write_text(json.dumps({"instance": a.instance, "pid": b.child.pid}), encoding="utf-8")
        assert not a.polling_ok()
        a.heartbeat.write_text(json.dumps({"instance": a.instance, "pid": a.child.pid}), encoding="utf-8")
        assert a.polling_ok()
        old = time.time() - 150
        os.utime(a.heartbeat, (old, old))
        assert not a.polling_ok()
        a.stop(grace=5)
        assert not a.alive() and b.alive()
        assert a.child.returncode == 0
        text = log.read_text(encoding="utf-8")
        assert "first log" in text and "ready" in text and "closed" in text
    finally:
        a.stop(grace=5)
        b.stop(grace=5)
        for instance in (a, b):
            for handler in list(instance.logger.handlers):
                handler.close()
                instance.logger.removeHandler(handler)


def test_tunnel_must_be_explicitly_safe_and_use_polling(watchdog, monkeypatch, tmp_path):
    assert not watchdog.safe_config()
    (tmp_path / ".env").write_text("ALLOW_INSECURE_CLIENT_AUTH=false\n", encoding="utf-8")
    assert watchdog.safe_config()
    monkeypatch.setenv("ALLOW_INSECURE_CLIENT_AUTH", "yes")
    assert not watchdog.safe_config()
    monkeypatch.setenv("ALLOW_INSECURE_CLIENT_AUTH", "false")
    monkeypatch.setenv("TELEGRAM_DELIVERY_MODE", "webhook")
    assert not watchdog.safe_config()
    assert not watchdog.PATTERN.search("https://myapp.tunnelmole.net.example.com")


def test_only_one_watchdog_per_directory(watchdog, tmp_path):
    with watchdog.exclusive(tmp_path):
        with pytest.raises(OSError), watchdog.exclusive(tmp_path):
            pytest.fail("Duplicate observer")
        with watchdog.exclusive(tmp_path / "other"):
            pass
    with watchdog.exclusive(tmp_path):
        pass
