"""Offline check of the deployment contract, including the actual Vercel Queue SDK."""

from __future__ import annotations

import asyncio
import json
import os
import sys
import tempfile
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import httpx2
from vercel.queue import sync

ROOT = Path(__file__).resolve().parents[2]


def dependencies(path: Path) -> set[str]:
    return {
        line.strip() for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip() and not line.startswith("#")
    }


def check_config() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    deployed = dependencies(ROOT / "requirements.txt")
    assert set(project["project"]["dependencies"]) == deployed
    extras = deployed - dependencies(ROOT / "backend/requirements.txt")
    assert len(extras) == 1 and next(iter(extras)).startswith("vercel-queue==")
    assert deployed - extras == dependencies(ROOT / "backend/requirements.txt")
    vercel = project["tool"]["vercel"]
    assert vercel["entrypoint"] == "api.index:app"
    assert {"entrypoint": "crm_queue"} in vercel["subscribers"]
    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    assert config["framework"] == "fastapi" and "npm ci" in config["buildCommand"]
    assert {job["path"] for job in config["crons"]} == {
        f"/api/cron/{name}" for name in ("reminders", "reports", "google-sync", "outbox")
    }
    for job in config["crons"]:
        minute, hour, *rest = job["schedule"].split()
        assert 0 <= int(minute) < 60 and 0 <= int(hour) < 24 and rest == ["*"] * 3


def check_queue(directory: Path) -> None:
    sys.path.insert(0, str(ROOT))
    path = directory / "check.sqlite3"
    os.environ.update(
        PYTHON_DOTENV_DISABLED="1", BACKEND_DATABASE_URL=f"sqlite:///{path.as_posix()}",
        APP_ENV="test", PERSISTENT_DATA_DIR=str(directory), RUN_EMBEDDED_BOT="false",
        SYNC_TELEGRAM_WEBHOOK="false", TELEGRAM_BOT_TOKEN="", VERCEL="", VERCEL_ENV="",
        CRM_DELAYED_JOBS="1", VERCEL_DEPLOYMENT_ID="dpl_local_ci",
    )
    import crm_queue
    from backend.app import vercel_jobs as jobs

    config = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    schedule, = [job["schedule"] for job in config["crons"] if job["path"] == "/api/cron/reminders"]
    assert schedule == f"0 {jobs.REMINDERS_CRON_HOUR_UTC} * * *"
    assert jobs.HORIZON >= 25 * 3600
    subscription, = [entry for entry in sync.get_subscriptions() if entry.func is crm_queue.dispatch]
    assert subscription.topic == jobs.TOPIC == "crm-dispatch"
    assert subscription.consumer_group == "crm-dispatch-v1" and subscription.max_concurrency == 1
    assert subscription.max_attempts == 6 and subscription.retry_after_seconds == 60
    sent = []
    seen = set()

    def accept(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        key = request.headers["Vqs-Idempotency-Key"]
        status = 409 if key in seen else 201
        seen.add(key)
        return httpx2.Response(status, json={"messageId": "local-check"})

    def client_factory(**options) -> httpx2.Client:
        return httpx2.Client(transport=httpx2.MockTransport(accept), **options)

    local = sync.QueueClient(
        token="offline", region="iad1", base_url="https://queue.invalid", http_client_factory=client_factory,
    )
    now = int(datetime.now(UTC).timestamp())
    until = now + jobs.HORIZON
    with patch.object(sync, "QueueClient", return_value=local):
        jobs.wake_after_write()
        assert not sent
        os.environ.update(VERCEL="1", VERCEL_ENV="preview")
        jobs.wake_after_write()
        assert not sent
        os.environ["VERCEL_ENV"] = "production"
        assert jobs.enabled()
        for _ in range(2):
            jobs.publish(now + 7200, until)
        # Одинаковая запланированная минута на границе смены суточного cron.
        # Повтор из нового окна должен продлить цепочку и получить свой ключ.
        anchor = jobs.REMINDERS_CRON_HOUR_UTC * 3600
        start = ((now - anchor) // 86400) * 86400 + anchor
        for offset in (-60, 0, 60):
            jobs.publish(now + 600, start + offset + jobs.HORIZON)
        os.environ["CRM_DELAYED_JOBS"] = "off"
        jobs.wake_after_write()
    assert len(sent) == 5 and len(seen) == 3
    before, initial, repeated = (s.headers["Vqs-Idempotency-Key"] for s in sent[-3:])
    assert before != initial == repeated
    request = sent[0]
    assert request.headers["Vqs-Deployment-Id"] == "dpl_local_ci"
    assert request.method == "POST" and request.url.path.endswith("/crm-dispatch")
    delay = int(request.headers["Vqs-Delay-Seconds"])
    assert 7195 <= delay <= 7260 and int(request.headers["Vqs-Retention-Seconds"]) == delay + 3600
    assert request.headers["Vqs-Idempotency-Key"] == sent[1].headers["Vqs-Idempotency-Key"]
    payload = json.loads(request.content)
    assert set(payload) == {"at", "until"} and payload["until"] == until and payload["at"] % 60 == 0
    with patch.object(jobs, "handle_wakeup") as dispatch:
        asyncio.run(crm_queue.dispatch(SimpleNamespace(payload=payload)))
        dispatch.assert_called_once_with(payload)
    assert not path.exists(), "Importing the subscriber must not open the database"


if __name__ == "__main__":
    check_config()
    with tempfile.TemporaryDirectory(prefix="crm-deploy-check-") as directory, patch.dict(os.environ):
        check_queue(Path(directory))
    print("Deployment settings, Hobby schedules, SDK delivery and duplicate handling passed")
