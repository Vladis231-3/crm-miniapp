"""Проверки SQL при сборке сессий на отдельной SQLite в памяти."""

from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session


@pytest.fixture
def database(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1")
    monkeypatch.delenv("BACKEND_DATABASE_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main as app
    from app.database import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for role in ("owner", "admin", "accountant", "worker", "other", "unassigned"):
            db.add(app.StaffUser(
                id=role, login=role, name=role, password_hash="test",
                role="worker" if role in {"other", "unassigned"} else role,
                is_primary_owner=role == "owner", telegram_chat_id=role,
            ))
        db.add_all([
            app.Client(id="client", name="Client", phone="123"),
            app.Client(id="empty", name="Empty", phone="456"),
            app.StockItem(id="soap", name="Soap", unit="l", qty=10, unit_price=50, category="Wash"),
            app.Service(id="wash", name="Wash", category="wash", price=1000, duration=30,
                        materials=[{"stockItemId": "soap", "qty": 2}]),
            app.PayrollEntry(id="bonus", worker_id="worker", actor_id="admin",
                             actor_role="admin", kind="bonus", amount=10),
            app.AppSetting(key="worker_notification_settings", value={
                "worker": {"payment": False}, "other": {"reminders": False},
            }),
            app.AppSetting(key="owner_security", value={"twoFactor": True}),
            app.AppSetting(key="admin_notification_settings", value={"newBooking": False}),
        ])
        start = datetime(2026, 1, 1, tzinfo=UTC)
        for worker in ("worker", "unassigned"):
            for idx in range(3):
                db.add(app.Penalty(
                    id=f"{worker}-{idx}", worker_id=worker, owner_id="owner", title="Late",
                    reason="Test", created_at=start, active_until=start + timedelta(days=7),
                ))
        db.commit()
    try:
        yield app, engine
    finally:
        engine.dispose()


def add_bookings(database, first, count):
    app, engine = database
    with Session(engine) as db:
        for index in range(first, first + count):
            db.add(app.Booking(
                id=f"b-{index}", client_id="client", client_name="Client", client_phone="123",
                date=f"{2 + index:02}.01.2026", time="12:00", service_id="wash", service="Wash",
                duration=40, price=1200, box="1", status="completed", payment_type="cash",
                worker_links=[app.BookingWorker(worker_id="worker", worker_name="worker", percent=30)],
                additional_services=[app.BookingAdditionalService(
                    id=f"extra-{index}", name="Extra", price=200, duration=10,
                    worker_links=[app.AdditionalServiceWorker(
                        worker_id="other", worker_name="other", percent=50,
                    )],
                )],
            ))
        db.commit()


def bootstrap(database, role, actor=None):
    app, engine = database
    reads = []
    with Session(engine) as db:
        @event.listens_for(db.connection(), "before_cursor_execute")
        def capture(conn, cursor, statement, params, context, many):
            if statement.startswith("SELECT"):
                reads.append((" ".join(statement.split()), params))

        payload = app._build_bootstrap(
            db, {"actorId": actor or role, "role": role, "displayName": role},
        )
    return payload, reads


@pytest.mark.parametrize("role", ["owner", "admin", "accountant", "worker"])
def test_session_queries_do_not_grow_per_completed_booking(database, role):
    add_bookings(database, 0, 1)
    first, single = bootstrap(database, role)
    add_bookings(database, 1, 4)
    many, reads = bootstrap(database, role)
    assert len(single) == len(reads)
    for table in ("services", "stock_items", "booking_materials", "booking_additional_services"):
        assert sum(sql.startswith(f"SELECT {table}.") for sql, _ in reads) == 1
    assert not any("JOIN booking_workers" in sql and "JOIN booking_additional_services" in sql
                   for sql, _ in reads)
    assert not any("SELECT bookings.id FROM bookings " in sql for sql, _ in reads)
    workers = [many.staffProfile] if role == "worker" else many.workers
    payroll = next(w for w in workers if w.id == "worker").payrollSummary
    assert payroll.completedBookings == 5
    assert [item.bookingId for item in payroll.bookingItems] == [f"b-{i}" for i in reversed(range(5))]
    assert payroll.accruedMain == 5 * 180  # (1000 − 100 за материалы) × (30% − 10% за жалобы)
    assert payroll.entries[0].createdByName == "admin"
    if role == "worker":
        assert not first.stockItems
        assert {p.workerId for p in many.penalties} == {"worker"}
        assert set(many.settings.workerNotificationSettings) == {"worker"}
        assert not many.settings.workerNotificationSettings["worker"].payment
    else:
        extra = next(w for w in workers if w.id == "other").payrollSummary
        assert extra.completedBookings == 5
        assert extra.accruedAsvc == 5 * 100
    if role in {"admin", "accountant"}:
        assert not many.penalties
        assert many.settings.adminProfile.name == role
        assert not many.settings.adminNotificationSettings.newBooking
    assert many.settings.ownerSecurity.twoFactor == (role == "owner")
    assert sum("owner_security" in params for _, params in reads) == (role == "owner")
    if role == "owner":
        assert any("owner_security" in params and "admin_profile" in params for _, params in reads)


def test_client_reads_complaints_only_for_visible_assignments(database):
    add_bookings(database, 0, 1)
    empty, no_bookings = bootstrap(database, "client", "empty")
    assert not empty.bookings
    assert not any("FROM penalties " in sql for sql, _ in no_bookings)
    client, reads = bootstrap(database, "client")
    assert client.bookings[0].workers[0].percent == 20
    assert not client.penalties and not client.workers
    assert [params for sql, params in reads if "FROM penalties " in sql] == [("worker",)]
    assert not any("FROM payroll_entries " in sql for sql, _ in reads)


def test_extra_worker_sees_adjusted_percent_but_only_own_complaints(database):
    add_bookings(database, 0, 1)
    extra_worker, _ = bootstrap(database, "worker", "other")
    assert extra_worker.bookings[0].workers[0].percent == 20
    assert not extra_worker.penalties
    assert extra_worker.staffProfile.payrollSummary.accruedAsvc == 100
    unassigned, _ = bootstrap(database, "worker", "unassigned")
    assert not unassigned.bookings
    assert len(unassigned.penalties) == 3
    assert {item.workerId for item in unassigned.penalties} == {"unassigned"}
