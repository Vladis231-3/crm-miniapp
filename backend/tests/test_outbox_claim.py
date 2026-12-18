"""Выбор заданий при конкурирующих транзакциях в outbox."""

import os
from datetime import timedelta
from unittest.mock import Mock, patch
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, make_url, update
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool
from sqlalchemy.schema import CreateSchema, DropSchema


def test_outbox_claim_skips_locked_rows_on_postgres() -> None:
    """Проверяем SQL обоих диалектов и в CI без сервера PostgreSQL."""
    from app.outbox import process_outbox_batch

    db = Mock(spec=Session)
    db.get_bind.return_value.dialect = postgresql.dialect()
    db.scalars.return_value.all.return_value = []
    with (
        patch("app.database.SessionLocal", return_value=db),
        patch("app.google_calendar.is_configured", return_value=False),
    ):
        process_outbox_batch(limit=1)
    db.scalars.assert_called_once()
    query = db.scalars.call_args.args[0]
    assert "FOR UPDATE SKIP LOCKED" in str(query.compile(dialect=postgresql.dialect()))
    assert "FOR UPDATE" not in str(query.compile(dialect=sqlite.dialect()))


@pytest.fixture
def postgres_sessions():
    url = os.getenv("TEST_POSTGRES_URL")
    if not url:
        pytest.skip("Для проверки параллельных транзакций нужен TEST_POSTGRES_URL")

    from app.models import Outbox

    db_url = make_url(url)
    if db_url.get_backend_name() not in {"postgres", "postgresql"}:
        pytest.fail("TEST_POSTGRES_URL должен указывать на тестовую базу PostgreSQL")
    schema = f"test_outbox_{uuid4().hex}"
    engine = create_engine(
        db_url.set(drivername="postgresql+psycopg"),
        execution_options={"schema_translate_map": {None: schema}},
        connect_args={"options": "-c statement_timeout=2000"},
        poolclass=NullPool,
    )
    with engine.begin() as conn:
        conn.execute(CreateSchema(schema))
        Outbox.__table__.create(conn)
    try:
        yield sessionmaker(engine, expire_on_commit=False)
    finally:
        with engine.begin() as conn:
            conn.execute(DropSchema(schema, cascade=True))


def test_postgres_claim_processes_free_row_then_unlocked_row(
    postgres_sessions, monkeypatch
) -> None:
    from app.models import Outbox, utc_now
    from app.outbox import process_outbox_batch

    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setattr("app.database.SessionLocal", postgres_sessions)
    monkeypatch.setattr("app.google_calendar.is_configured", lambda settings, db: False)
    with postgres_sessions.begin() as db:
        earlier = utc_now() - timedelta(seconds=1)
        db.add(Outbox(id="busy", op_key="busy", kind="tg_message", created_at=earlier))
        db.add(Outbox(id="free", op_key="free", kind="tg_message"))
    delivered = []

    def deliver(db, settings, row):
        delivered.append(row.id)
        return True

    with postgres_sessions() as holder:
        holder.execute(
            update(Outbox).where(Outbox.id == "busy").values(last_error="edit")
        )
        assert process_outbox_batch(limit=1, deliver=deliver)["sent"] == 1
        assert delivered == ["free"]

    assert process_outbox_batch(limit=1, deliver=deliver)["sent"] == 1
    assert delivered == ["free", "busy"]
