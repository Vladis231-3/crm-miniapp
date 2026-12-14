"""Проверки SQL при сборке сессий на отдельной SQLite в памяти."""

from datetime import UTC, date, datetime, timedelta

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


def bootstrap(database, role, actor=None, **options):
    app, engine = database
    reads = []
    with Session(engine) as db:
        @event.listens_for(db.connection(), "before_cursor_execute")
        def capture(conn, cursor, statement, params, context, many):
            if statement.startswith("SELECT"):
                reads.append((" ".join(statement.split()), params))

        payload = app._build_bootstrap(
            db, {"actorId": actor or role, "role": role, "displayName": role}, **options,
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


@pytest.mark.parametrize("role", ["owner", "accountant"])
def test_compact_dashboard_keeps_recent_future_and_unresolved_visits(database, monkeypatch, role):
    app, engine = database
    monkeypatch.setattr(app, "_local_today", lambda: date(2026, 2, 9))
    monkeypatch.setattr(app, "_mark_overdue_bookings_for_admin_review", lambda db: None)
    add_bookings(database, 0, 10)
    with Session(engine) as db:
        for i, status in enumerate(("completed", "no_show", "cancelled", "admin_review", "scheduled")):
            db.get(app.Booking, f"b-{i}").status = status
        db.get(app.Booking, "b-4").date = "31.12.2025"
        db.get(app.Booking, "b-5").date = "06.01.2026"
        db.get(app.Booking, "b-6").date = "01.03.2026"
        db.get(app.Booking, "b-7").date = ""
        db.get(app.Booking, "b-8").date = "2026-02-01"
        db.get(app.Booking, "b-9").deleted_at = datetime(2026, 1, 25, tzinfo=UTC)
        db.commit()

    full, _ = bootstrap(database, role)
    initial, reads = bootstrap(database, role, compact=True)
    expanded, _ = bootstrap(database, role, compact=True, include_history=True)
    assert full.bookingHistoryFrom is None and expanded.bookingHistoryFrom is None
    assert initial.bookingHistoryFrom == "06.01.2026"
    assert {row.id for row in full.bookings} == {f"b-{i}" for i in range(9)}
    assert initial.bookings == [row for row in full.bookings if row.id not in {"b-0", "b-1", "b-2"}]
    assert expanded.bookings == full.bookings
    assert initial.clients == full.clients
    assert initial.penalties == full.penalties
    assert not any("FROM payroll_entries " in sql for sql, _ in reads)
    assert not any("bookings.money_split_" in sql or "bookings.google_event_ids" in sql for sql, _ in reads)
    assert all(w.payrollSummary is None for w in [initial.staffProfile, *initial.workers])
    assert next(w for w in full.workers if w.id == "worker").payrollSummary is not None


def test_booking_percent_skips_dates_only_below_threshold(database, monkeypatch):
    from app import complaints

    calls = []
    now = datetime(2026, 3, 5, tzinfo=UTC)
    monkeypatch.setattr(complaints, "parse_booking_datetime", lambda *args: calls.append(args) or now)
    app, _ = database
    active = [app.Penalty(created_at=now - timedelta(days=1), active_until=now + timedelta(days=1))
              for _ in range(complaints.COMPLAINT_THRESHOLD)]

    def adjusted(assigned, rows):
        return complaints.adjusted_booking_percent(assigned, rows, date_value="05.03.2026", time_value="12:00")

    assert adjusted(150, active[:-1]) == 100
    assert adjusted(-20, []) == 0
    assert not calls
    assert adjusted(35, active) == 25
    assert adjusted(35, iter(active)) == 25
    assert len(calls) == 2


@pytest.mark.parametrize("role", ["owner", "accountant"])
def test_booking_history_pages_complete_compact_session(database, monkeypatch, role):
    app, engine = database
    monkeypatch.setattr(app, "_local_today", lambda: date(2026, 2, 20))
    monkeypatch.setattr(app, "_mark_overdue_bookings_for_admin_review", lambda db: None)
    add_bookings(database, 0, 17)
    with Session(engine) as db:
        db.get(app.Booking, "b-1").status = "no_show"
        db.get(app.Booking, "b-2").status = "cancelled"
        db.get(app.Booking, "b-3").status = "admin_review"
        db.get(app.Booking, "b-4").date = "2026-01-01"
        db.get(app.Booking, "b-5").deleted_at = datetime(2026, 1, 25, tzinfo=UTC)
        db.commit()

    full, _ = bootstrap(database, role)
    compact, _ = bootstrap(database, role, compact=True)
    assert compact.bookingHistoryFrom == "17.01.2026"
    assert {row.id for row in compact.bookings} == {"b-3", "b-4", "b-15", "b-16"}
    # Старые страницы должны дополнять исходную сессию даже после полуночи.
    monkeypatch.setattr(app, "_local_today", lambda: date(2026, 2, 21))
    session = {"actorId": role, "role": role, "displayName": role}
    expected = sorted((row for row in full.bookings if row not in compact.bookings), key=lambda row: row.id)
    assert len(expected) == 12
    assert expected[0].workers[0].percent == 20
    after_id = None
    with Session(engine) as db:
        for start in range(0, len(expected), 5):
            page = app.get_session_booking_history(
                before=compact.bookingHistoryFrom, after_id=after_id, limit=5, session_data=session, db=db,
            )
            assert page.session == compact.session
            assert page.bookings == expected[start:start + 5]
            after_id = page.nextAfterId
            assert after_id == (page.bookings[-1].id if start + 5 < len(expected) else None)
        empty = app.get_session_booking_history(
            before=compact.bookingHistoryFrom, after_id=expected[-1].id, session_data=session, db=db,
        )
        assert not empty.bookings and empty.nextAfterId is None


@pytest.mark.parametrize("role", ["client", "worker", "admin"])
def test_booking_history_forbids_other_roles(database, role):
    app, engine = database
    with Session(engine) as db, pytest.raises(app.HTTPException) as exc:
        app.get_session_booking_history(
            before="17.01.2026", session_data={"actorId": role, "role": role, "displayName": role}, db=db,
        )
    assert exc.value.status_code == 403


@pytest.mark.parametrize("before", ["2026-02-01", "31.02.2026", ""])
def test_booking_history_rejects_invalid_boundary(database, before):
    app, engine = database
    with Session(engine) as db, pytest.raises(app.HTTPException) as exc:
        app.get_session_booking_history(before=before, session_data={"role": "owner"}, db=db)
    assert exc.value.status_code == 422


@pytest.mark.parametrize("role", ["client", "worker", "admin"])
def test_compact_other_roles_keep_visits_and_payroll_totals(database, role):
    app, engine = database
    add_bookings(database, 0, 6)
    with Session(engine) as db:
        db.add(app.StockCategory(id="cat", name="Wash"))
        db.add(app.Expense(id="e", title="Soap", category="wash", date="01.01.2026", amount=10))
        for i in range(5):
            db.add(app.PayrollEntry(id=f"bonus-{i}", worker_id="worker", actor_id="admin",
                                    actor_role="admin", kind="bonus", amount=10))
        db.commit()
    full, _ = bootstrap(database, role)
    initial, reads = bootstrap(database, role, compact=True)
    assert initial.bookingHistoryFrom is None and initial.bookings == full.bookings
    if role == "admin":
        assert initial.stockCategories == full.stockCategories
        assert full.expenses and not initial.expenses
        assert not any("FROM expenses " in sql for sql, _ in reads)
    else:
        assert full.stockCategories and not initial.stockCategories
        assert not any("FROM stock_categories " in sql for sql, _ in reads)
    if role == "client":
        assert not initial.staffProfile and not initial.workers
        return

    def payroll(data):
        worker = data.staffProfile if role == "worker" else next(w for w in data.workers if w.id == "worker")
        return worker.payrollSummary

    before, after = payroll(full), payroll(initial)
    details = {"bookingItems", "entries"}
    assert after.model_dump(exclude=details) == before.model_dump(exclude=details)
    limit = 4 if role == "admin" else 0
    assert len(before.bookingItems) == len(before.entries) == 6
    assert after.bookingItems == before.bookingItems[:limit]
    assert after.entries == before.entries[:limit]
