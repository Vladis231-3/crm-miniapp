"""Контроль полноты итогов при чтении расчётной ведомости по частям."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import event, insert
from sqlalchemy.orm import Session

from tests import test_session_queries as sessions

database = sessions.database
PERIOD = {"period": "custom", "date_from": "01.01.2026", "date_to": "31.01.2026"}


def test_payroll_counts_beyond_page_and_preview_limits(database, monkeypatch):
    app, engine = database
    start = datetime(2026, 1, 15, tzinfo=UTC)
    with Session(engine) as db:
        db.execute(insert(app.Booking), [
            {
                "id": f"b-{i}", "client_id": "client", "client_name": "Client", "client_phone": "123",
                "date": "15.01.2026", "time": "12:00", "service_id": "wash", "service": "Wash",
                "duration": 40, "price": 1000, "box": "1", "status": "completed", "payment_type": "cash",
                "created_at": start + timedelta(minutes=i),
            } for i in range(501)
        ])
        db.execute(insert(app.BookingWorker), [
            {"booking_id": f"b-{i}", "worker_id": "worker", "worker_name": "worker", "percent": 30}
            for i in range(501)
        ])
        db.execute(insert(app.PayrollEntry), [
            {
                "id": f"e-{i}", "worker_id": "worker", "actor_id": "admin", "actor_role": "admin",
                "amount": Decimal("10.50"), "kind": "bonus", "entry_date": "15.01.2026",
                "created_at": start + timedelta(minutes=i),
            } for i in range(501)
        ])
        db.get(app.PayrollEntry, "bonus").entry_date = "01.12.2025"
        db.commit()
    reads = []
    positions = []
    original = app.WorkerPayrollBookingPayload

    def booking_item(**kwargs):
        positions.append(kwargs["bookingId"])
        return original(**kwargs)

    monkeypatch.setattr(app, "WorkerPayrollBookingPayload", booking_item)
    with Session(engine) as db:
        @event.listens_for(db.connection(), "before_cursor_execute")
        def capture(conn, cursor, statement, params, context, many):
            if statement.startswith("SELECT"):
                reads.append(statement)

        payload = app.get_admin_workers_payroll(db=db, session_data={"role": "admin"}, **PERIOD)
    payroll = next(worker for worker in payload if worker.id == "worker").payrollSummary
    assert payroll.completedBookings == 501
    assert payroll.completedRevenue == 501 * 1000
    assert payroll.accruedMain == 501 * 270  # 30% после списания материалов
    assert payroll.bonusTotal == 501 * 11  # округление до суммирования
    assert payroll.balance == 501 * (270 + 11)
    assert positions == [item.bookingId for item in payroll.bookingItems] == [f"b-{i}" for i in range(500, 488, -1)]
    assert [entry.id for entry in payroll.entries] == [f"e-{i}" for i in range(500, 480, -1)]
    assert sum(sql.startswith("SELECT booking_workers.") for sql in reads) == 2
    assert sum(sql.startswith("SELECT bookings.") for sql in reads) == 1
    assert len(reads) < 20

    for role, limit in [("admin", 4), ("worker", 0)]:
        positions.clear()
        compact, _ = sessions.bootstrap(database, role, compact=True)
        worker = compact.staffProfile if role == "worker" else next(w for w in compact.workers if w.id == "worker")
        assert worker.payrollSummary.accruedMain == payroll.accruedMain
        assert len(positions) == len(worker.payrollSummary.bookingItems) == limit


@pytest.mark.parametrize("role", ["owner", "worker"])
def test_salary_detail_selects_segment_and_only_relevant_complaints(database, role):
    app, engine = database
    sessions.add_bookings(database, 0, 3)
    with Session(engine) as db:
        db.add(app.Service(id="detail", name="Detail", category="wash", resource_group="detailing",
                           price=1000, duration=30))
        db.get(app.Booking, "b-0").service_id = "detail"
        db.get(app.Booking, "b-1").service_id = "removed"
        db.get(app.PayrollEntry, "bonus").entry_date = "02.01.2026"
        db.add(app.Expense(id="e", title="Payout", category="payroll", amount=10, date="02.01.2026",
                           resource_group="detailing"))
        db.add(app.Income(id="inc", source="Test", created_by_id="owner", amount=10, date="02.01.2026",
                          resource_group="detailing"))
        for i, values in enumerate(({"expense_id": "e"}, {"income_id": "inc"})):
            db.add(app.PayrollEntry(id=f"p-{i}", worker_id="worker", actor_id="admin", actor_role="admin",
                                    amount=10, kind="payout", entry_date="02.01.2026", **values))
        db.commit()

    def detail(segment):
        with Session(engine) as db:
            loaded = []

            @event.listens_for(db, "loaded_as_persistent")
            def capture(session, row):
                loaded.append(row)

            params = dict(db=db, session_data={"role": role, "actorId": role}, segment=segment, **PERIOD)
            if role == "owner":
                data = app.owner_worker_salary_detail(worker_id="worker", **params)
            else:
                data = app.worker_my_salary_detail(**params)
            assert {row.id for row in loaded if isinstance(row, app.Booking)} == {b.id for b in data.bookings}
            assert {row.id for row in loaded if isinstance(row, app.PayrollEntry)} == {e.id for e in data.entries}
            assert {row.worker_id for row in loaded if isinstance(row, app.Penalty)} == {"worker"}
            return data

    wash = detail("wash")
    detailing = detail("detailing")
    whole = detail("all")
    assert {row.id for row in wash.bookings} == {"b-1", "b-2"}
    assert [row.id for row in detailing.bookings] == ["b-0"]
    assert [row.id for row in wash.entries] == ["bonus"]
    assert {row.id for row in detailing.entries} == {"p-0", "p-1"}
    assert all(row.createdByName == "admin" for row in whole.entries)
    assert whole.totalEarned == wash.totalEarned + detailing.totalEarned
    assert whole.balanceToPay == wash.balanceToPay + detailing.balanceToPay
    assert whole.totalPaid == detailing.totalPaid == 20
    assert all(row.percent == 20 for row in whole.bookings)
    assert bool(whole.bookings[0].clientPhone) == (role == "owner")
