"""Чтение сессии из SQLite и конкурентные входы сотрудников."""

import asyncio
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session
from starlette.requests import Request


@pytest.fixture
def database(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.delenv("BACKEND_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main
    from app.database import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for role in ("owner", "accountant", "admin", "worker"):
            db.add(main.StaffUser(
                id=role, login=role, name=role, role=role,
                password_hash="test", is_primary_owner=role == "owner",
            ))
        db.add(main.Client(id="client", name="Клиент", phone="+79990001122", telegram_id="12345"))
        db.add(main.Booking(
            id="visit", client_id="client", client_name="Клиент", client_phone="+79990001122",
            service_id="wash", service="Мойка", date="01.01.2099", time="12:00",
            duration=30, price=1000, status="scheduled", payment_type="cash", box="1",
            worker_links=[main.BookingWorker(worker_id="worker", worker_name="worker", percent=30)],
        ))
        db.commit()
    try:
        yield main, engine
    finally:
        engine.dispose()


@pytest.fixture
def read_db(database):
    main, engine = database

    # Сравнение строк до и после GET не поймает INSERT, отменённый при close().
    @event.listens_for(engine, "before_cursor_execute")
    def forbid_write(conn, cursor, statement, params, context, many):
        assert statement.lstrip().split()[0].upper() not in {"INSERT", "UPDATE", "DELETE", "REPLACE"}, statement

    with Session(engine) as db:
        yield main, db


def session_for(role):
    return {"role": role, "actorId": role, "displayName": role}


def test_staff_queue_releases_connection_and_does_not_delay_clients(database):
    main, _ = database

    async def check():
        db = Mock(spec=Session)
        loop = asyncio.get_running_loop()
        returned = asyncio.Event()
        db.rollback.side_effect = lambda: loop.call_soon_threadsafe(returned.set)
        state = SimpleNamespace(staff_bootstraps=asyncio.Semaphore(2))
        request = Request({"type": "http", "app": SimpleNamespace(state=state)})
        enter = asynccontextmanager(main._bootstrap_session)

        async def open_session(role):
            async with enter(request, session_for(role), db) as session:
                return session["role"]

        async with enter(request, session_for("admin"), db):
            with pytest.raises(RuntimeError, match="interrupted"):
                async with enter(request, session_for("owner"), db):
                    pending = asyncio.create_task(open_session("worker"))
                    await asyncio.wait_for(returned.wait(), timeout=3)
                    assert not pending.done()
                    assert await asyncio.wait_for(open_session("client"), timeout=3) == "client"
                    raise RuntimeError("interrupted")
            assert await asyncio.wait_for(pending, timeout=3) == "worker"
        db.rollback.assert_called_once_with()
        # PostgreSQL и режим без lifespan работают без очереди.
        del state.staff_bootstraps
        assert await open_session("accountant") == "accountant"

    asyncio.run(check())


@pytest.mark.parametrize("role", ["client", "worker", "admin", "owner", "accountant"])
@pytest.mark.parametrize(
    "options", [{}, {"compact": True}, {"compact": True, "defer_history": True}],
    ids=["full", "compact", "dashboard"],
)
def test_missing_settings_are_read_without_writes(read_db, role, options):
    main, db = read_db
    request = Request({"type": "http", "headers": []})
    payload = main.get_session_bootstrap(request, session_data=session_for(role), db=db, **options)
    assert payload.session.role == role
    assert [b.id for b in payload.bookings] == ["visit"]
    if role == "client":
        assert payload.clientProfile.phoneVerified is False
    if role == "owner":
        assert payload.settings.ownerCompany.name == "ATMOSFERA"


def test_shift_and_content_defaults_do_not_require_writes(read_db):
    main, db = read_db
    assert main.list_shift_checklists(session_data=session_for("worker"), db=db) == []
    assert main.list_admin_shift_inspections(session_data=session_for("admin"), db=db) == []
    assert main.get_public_content(db=db) == main._default_content()


def test_explicit_worker_settings_and_vehicle_updates_persist(database):
    main, engine = database
    account = session_for("worker")
    with Session(engine, expire_on_commit=False) as db:
        initial = main.WorkerNotificationSettings.model_validate(main._WORKER_NOTIFICATION_DEFAULTS)
        main.save_worker_notifications("worker", initial, session_data=account, db=db)
        # Удерживаем загруженную строку в identity map, пока обновляется её JSON.
        row = db.get(main.AppSetting, "worker_notification_settings")
        changed = initial.model_copy(update={"payment": not initial.payment})
        main.save_worker_notifications("worker", changed, session_data=account, db=db)
        assert row.value["worker"]["payment"] == changed.payment
        main._save_client_vehicles(db, "client", [main.ClientVehiclePayload(car="Лада")])
        db.commit()
    with Session(engine) as db:
        assert main._scoped_settings_payload(db, "worker", "worker").workerNotificationSettings["worker"] == changed
        assert main._client_payload(db, "client").vehicles[0].car == "Лада"


def test_overdue_bookings_are_still_marked_in_the_database(database):
    main, engine = database
    with Session(engine) as db:
        db.get(main.Booking, "visit").date = "01.01.2000"
        db.commit()
        main._build_bootstrap(db, session_for("admin"), compact=True)
    with Session(engine) as db:
        assert db.get(main.Booking, "visit").status == "admin_review"
