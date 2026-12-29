"""Вход владельца и копилка на временной SQLite с синтетической историей.

Из корня проекта запустите python audit/scripts/measure_crm.py --runs 20.
Для сопоставления с аудитом достаточно трёх вызовов после прогрева (по умолчанию).
Время включает SQL и формирование HTTP-ответа, без сети и отрисовки.
"""

from __future__ import annotations

import argparse
import gc
import gzip
import json
import logging
import math
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path


def run_isolated(runs: int) -> int:
    repo = Path(__file__).resolve().parents[2]
    backend = repo / "backend"
    with tempfile.TemporaryDirectory(prefix="crm-measure-") as work:
        root = Path(work).resolve()
        for src in [backend / "bot.py", *(backend / "app").rglob("*.py")]:
            dest = root / src.relative_to(backend)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper()
            in {"PATH", "SYSTEMROOT", "WINDIR", "TMP", "TEMP", "LANG", "LC_ALL"}
        }
        env.update(
            PYTHON_DOTENV_DISABLED="1",
            APP_ENV="test",
            PERSISTENT_DATA_DIR=str(root),
            BACKEND_DATABASE_URL=f"sqlite:///{(root / 'scratch.sqlite3').as_posix()}",
            APP_TIMEZONE="Europe/Moscow",
            ALLOW_DEMO_SEED_DATA="true",
            ERROR_NOTIFY_ENABLED="false",
            RUN_EMBEDDED_BOT="false",
            SYNC_TELEGRAM_WEBHOOK="false",
        )
        return subprocess.run(
            [
                sys.executable,
                "-u",
                "-I",
                "-B",
                "-X",
                "utf8",
                str(Path(__file__).resolve()),
                "--sandbox",
                "--runs",
                str(runs),
            ],
            cwd=root,
            env=env,
            check=False,
        ).returncode


def offline(event, args):
    # В Windows asyncio использует локальную пару сокетов для цикла событий.
    if event == "socket.connect" and isinstance(args[1], tuple) and args[1][0] not in {"127.0.0.1", "::1"}:
        raise OSError("Внешние подключения на время замера отключены")


def fill(db, models, first: int, end: int) -> None:
    from sqlalchemy import insert

    clock = datetime(2023, 5, 3, 12, 0, tzinfo=UTC)
    old = {"date": "03.05.2023", "created_at": clock}
    wash = dict(**old, resource_group="wash")
    for start in range(first, end, 500):
        ids = range(start, min(start + 500, end))
        db.execute(
            insert(models.Client),
            [
                {
                    "id": f"c{i}",
                    "name": f"Тестовый клиент {i}",
                    "phone": f"+7904{i:07}",
                    "car": "Audi",
                    "plate": "",
                    "created_at": clock,
                }
                for i in ids
            ],
        )
        db.execute(
            insert(models.Expense),
            [
                dict(id=f"e{i}", title="Материалы", amount=10, category="Учет", **wash)
                for i in ids
            ],
        )
        db.execute(
            insert(models.Income),
            [
                dict(
                    id=f"i{i}",
                    source="Тест",
                    amount=100,
                    created_by_id="owner-1",
                    **wash,
                )
                for i in ids
            ],
        )
        db.execute(
            insert(models.Booking),
            [
                dict(
                    id=f"b{i}",
                    client_id=f"c{i}",
                    client_name=f"Тестовый клиент {i}",
                    client_phone=f"+7904{i:07}",
                    service="Мойка базовая",
                    service_id="s1",
                    time="12:00",
                    duration=30,
                    price=1000,
                    status="completed",
                    box="",
                    payment_type="cash",
                    payment_settled=True,
                    completed_at=clock,
                    **old,
                )
                for i in ids
            ],
        )
        db.execute(
            insert(models.PiggyBankTransaction),
            [
                dict(
                    id=f"p{i}",
                    booking_id=f"b{i}",
                    amount=240,
                    transaction_type="deposit_24percent",
                    purpose="Тест",
                    **wash,
                )
                for i in ids
            ],
        )


def measure(api, counts: Counter, name: str, url: str, n: int, runs: int) -> None:
    timings = []
    queries = []
    response = api.get(url)
    response.raise_for_status()
    for _ in range(runs):
        gc.collect()
        counts.clear()
        begin = time.perf_counter()
        response = api.get(url)
        timings.append(round((time.perf_counter() - begin) * 1000, 1))
        response.raise_for_status()
        queries.append(counts["SELECT"])
    payload = response.json()
    sizes = {
        k: len(payload[k])
        for k in ("bookings", "clients", "expenses", "incomes", "transactions")
        if k in payload
    }
    if name == "owner":
        assert payload["clientsDeferred"] and payload["clientCount"] == n + 1
        assert sizes == {"bookings": 0, "clients": 0, "expenses": 10, "incomes": 10}
        assert len(response.content) < 50_000
    else:
        assert sizes["transactions"] == 0
    assert max(queries) <= 25
    print(
        json.dumps(
            {
                "name": name,
                "n": n,
                "runs": runs,
                "medianMs": statistics.median(timings),
                "p95Ms": sorted(timings)[math.ceil(runs * 0.95) - 1]
                if runs >= 20
                else None,
                "maxSelect": max(queries),
                "bytes": len(response.content),
                "gzip": len(gzip.compress(response.content, compresslevel=5)),
                "lists": sizes,
            }
        )
    )


def check(runs: int) -> int:
    root = Path.cwd().resolve()
    db_path = root / "scratch.sqlite3"
    if not (
        root.name.startswith("crm-measure-")
        and root.parent == Path(tempfile.gettempdir()).resolve()
        and os.environ.get("BACKEND_DATABASE_URL") == f"sqlite:///{db_path.as_posix()}"
        and not db_path.exists()
    ):
        raise SystemExit("Замер требует новой временной базы")
    sys.addaudithook(offline)
    sys.path.insert(0, str(root))
    from app.database import SessionLocal, engine
    from fastapi.testclient import TestClient
    from sqlalchemy import event

    from app import main, models

    if (
        engine.dialect.name != "sqlite"
        or Path(engine.url.database).resolve() != db_path
    ):
        raise SystemExit("Замер разрешён только во временной базе")
    logging.disable(logging.CRITICAL)
    main.on_startup()
    main.app.dependency_overrides[main._require_session] = lambda: {
        "role": "owner",
        "actorId": "owner-1",
        "displayName": "Проверка",
    }
    api = TestClient(main.app)
    counts: Counter = Counter()

    @event.listens_for(engine, "before_cursor_execute")
    def count(conn, cursor, statement, params, context, many):
        counts[statement.split()[0].upper()] += 1

    try:
        with SessionLocal.begin() as db:
            db.add(
                models.Client(
                    id="test",
                    name="Тест",
                    phone="+79990000001",
                    car="Audi",
                    plate="",
                    telegram_id="1001",
                    deposit_active=True,
                    deposit_monthly=4000,
                    deposit_plan="fee",
                )
            )
        n = 0
        for end in (100, 1000, 5000, 10000):
            with SessionLocal.begin() as db:
                fill(db, models, n, end)
            n = end
            measure(
                api,
                counts,
                "owner",
                "/api/auth/session?compact=true&defer_history=true&session_version=2",
                n,
                runs,
            )
            measure(
                api,
                counts,
                "piggy",
                "/api/owner/piggy-bank?date_from=10.02.2026&date_to=10.02.2026",
                n,
                runs,
            )
    finally:
        api.close()
        engine.dispose()
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sandbox", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument(
        "--runs",
        type=int,
        default=3,
        help="Сколько раз повторять каждый запрос после прогрева",
    )
    opts = parser.parse_args()
    if not 1 <= opts.runs <= 100:
        parser.error("Укажите число вызовов от 1 до 100")
    raise SystemExit(check(opts.runs) if opts.sandbox else run_isolated(opts.runs))
