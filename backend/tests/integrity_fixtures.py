"""Общие фикстуры для настоящих HTTP-маршрутов с изолированной SQLite и PostgreSQL."""

from __future__ import annotations

import os
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
from threading import Barrier
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url
from sqlalchemy.schema import CreateSchema, DropSchema


def clear_modules():
    for name in list(sys.modules):
        if name in {"app", "bot", "backend.app"} or name.startswith(("app.", "backend.app.")):
            del sys.modules[name]


def _setup_crm(main, models, sessions):
    main.on_startup()
    with sessions.begin() as db:
        for i, name in enumerate(("one", "two")):
            db.add(models.Client(
                id=name, name="Клиент", phone="+7999000000" + str(i + 1),
                car="Audi", deposit_active=True, deposit_monthly=4000,
            ))


def _template(isolated_data_dir, *, postgres=False):
    """База SQLite в тестовом каталоге или уникальная схема без public в search_path."""
    folder = isolated_data_dir / uuid4().hex
    folder.mkdir()
    path = folder / "test.sqlite3"
    schema = None
    dsn = f"sqlite:///{path.as_posix()}"
    if postgres:
        url = make_url(os.environ["TEST_POSTGRES_URL"])
        if url.get_backend_name() not in ("postgres", "postgresql"):
            pytest.fail("Нужен TEST_POSTGRES_URL тестового сервера PostgreSQL")
        schema = "test_crm_" + uuid4().hex
        url = url.set(drivername="postgresql+psycopg")
        dsn = url.update_query_dict({
            "options": f"-csearch_path={schema} -cstatement_timeout=20000 -clock_timeout=8000"
        }).render_as_string(hide_password=False)
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("DATABASE_URL", dsn)
        mp.delenv("BACKEND_DATABASE_URL", raising=False)
        mp.setenv("PERSISTENT_DATA_DIR", str(folder))
        mp.setenv("APP_ENV", "test")
        mp.setenv("ALLOW_DEMO_SEED_DATA", "true")
        mp.setenv("OUTBOX_GOOGLE_ENABLED", "false")
        mp.setenv("RUN_EMBEDDED_BOT", "false")
        mp.delenv("TELEGRAM_BOT_TOKEN", raising=False)
        clear_modules()
        from app import main, models
        from app.database import SessionLocal, engine

        template = SimpleNamespace(
            path=path, db=SessionLocal, engine=engine, main=main, m=models, schema=schema,
        )
        try:
            if postgres:
                assert engine.dialect.name == "postgresql"
                template.manager = create_engine(url)
                try:
                    yield template
                finally:
                    template.manager.dispose()
            else:
                assert engine.dialect.name == "sqlite" and engine.url.database == path.as_posix()
                _setup_crm(main, models, SessionLocal)
                engine.dispose()
                with closing(sqlite3.connect(path)) as src, closing(sqlite3.connect(":memory:")) as backup:
                    src.backup(backup)
                    template.backup = backup
                    yield template
        finally:
            engine.dispose()
            clear_modules()


@pytest.fixture(scope="module", name="template")
def sqlite_template_fixture(isolated_data_dir):
    yield from _template(isolated_data_dir)


DIALECTS = ["sqlite", "postgresql"] if os.getenv("TEST_POSTGRES_URL") else ["sqlite"]


@pytest.fixture(scope="module", name="template", params=DIALECTS)
def template_fixture(isolated_data_dir, request):
    yield from _template(isolated_data_dir, postgres=request.param == "postgresql")


@contextmanager
def _fresh_database(template):
    template.engine.dispose()
    schema = template.schema
    if schema is None:
        with closing(sqlite3.connect(template.path)) as dest:
            template.backup.backup(dest)
        yield
        return

    # Тесты разделяют транзакции между потоками, поэтому отдельная схема
    # нужна и на соединениях, которые открывает FastAPI самостоятельно.
    with template.manager.begin() as connection:
        connection.execute(CreateSchema(schema))
    try:
        with template.engine.connect() as connection:
            if connection.exec_driver_sql("SELECT current_schemas(false)").scalar_one() != [schema]:
                pytest.fail("Тестовая схема PostgreSQL не изолирована")
        _setup_crm(template.main, template.m, template.db)
        yield
    finally:
        template.engine.dispose()
        with template.manager.begin() as connection:
            connection.execute(DropSchema(schema, cascade=True))


@pytest.fixture(name="crm")
def crm_fixture(template, monkeypatch):
    with _fresh_database(template):
        actor = {"role": "owner", "actorId": "owner-1", "displayName": "Владелец"}
        monkeypatch.setitem(template.main.app.dependency_overrides, template.main._require_session, lambda: actor)
        monkeypatch.setattr(template.main, "_google_sync_booking", lambda *a, **kw: None)
        # База восстановлена, счётчик попыток входа также начинается с нуля.
        monkeypatch.setattr(template.main, "_login_attempts", {})
        monkeypatch.setattr(template.main, "_last_rate_limit_cleanup", 0.0)
        template.actor = actor
        template.api = TestClient(template.main.app)
        try:
            yield template
        finally:
            template.api.close()
            template.engine.dispose()


def concurrent(action, *args):
    gate = Barrier(len(args))

    def submit(arg):
        gate.wait(timeout=10)
        return action(arg)

    with ThreadPoolExecutor(len(args)) as pool:
        return list(pool.map(submit, args))


BASE = "/api/owner/deposits/one"
WASH = {"clientId": "one", "price": 1000, "car": "Audi", "serviceId": "s1"}
BOOKING = {
    "clientId": "one", "clientName": "Клиент", "clientPhone": "+79990000001",
    "service": "Мойка базовая", "serviceId": "s1", "date": "14.01.2030",
    "time": "12:00", "duration": 60, "price": 1000, "status": "scheduled",
    "box": "Бокс 1", "paymentType": "cash", "car": "Audi",
}


def post(crm, url, data):
    response = crm.api.post(url, json=data)
    assert response.status_code == 200, response.text
    return response.json()


def make_material_booking(crm, count=1):
    lines = []
    for n in range(count):
        fields = {"name": f"Шампунь {n}", "qty": 10, "unit": "шт", "unitPrice": 100}
        item = post(crm, "/api/stock-items", fields | {"category": "Химия"})
        lines.append(fields | {"id": f"bm-{n}", "stockItemId": item["id"], "qty": 2})
    return post(crm, "/api/bookings", BOOKING | {"materials": lines})["id"], lines
