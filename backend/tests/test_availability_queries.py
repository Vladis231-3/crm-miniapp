"""Выбор и проверка бокса на отдельной SQLite в памяти."""

from datetime import UTC, datetime

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

DAY = "15.03.2099"


@pytest.fixture
def slots(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main as app
    from app.database import Base

    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reads = []
    try:
        with Session(engine) as db:
            db.add_all([
                app.Client(id="cl", name="Client", phone="123"),
                app.Box(id="A", name="A", price_per_hour=300),
                app.Box(id="B", name="B", price_per_hour=0),
                app.Box(id="C", name="C", price_per_hour=100, active=False),
                app.Box(id="D", name="D", resource_group="detailing", price_per_hour=100),
                app.Service(id="rent", name="Rent", category="Аренда бокса", duration=60, price=500),
                app.ScheduleEntry(day_index=app._py_weekday_to_schedule_index(app.parse_dmy(DAY).weekday()),
                                  day_label="Day", open_time="08:00", close_time="13:00"),
            ])
            for worker_id in ("w1", "w2"):
                db.add(app.StaffUser(id=worker_id, login=worker_id, role="worker", name=worker_id, password_hash=""))
            db.commit()

            @event.listens_for(engine, "before_cursor_execute")
            def capture(conn, cursor, statement, params, context, many):
                if statement.startswith("SELECT"):
                    reads.append(statement)

            def book(key, box, time, duration, *, day=DAY, status="confirmed", **fields):
                db.add(app.Booking(
                    id=key, client_id="cl", client_name="Client", client_phone="123",
                    service="Rent", service_id="rent", date=day, time=time, duration=duration,
                    price=100, box=box, status=status, payment_type="cash", **fields,
                ))

            yield app, db, book, reads
    finally:
        engine.dispose()


def test_picker_reads_all_boxes_once_and_keeps_priority_and_boundaries(slots):
    app, db, book, reads = slots
    book("night", "A", "23:30", 600, day="14.03.2099")
    book("current", "B", "09:00", 30)
    book("cancelled", "B", "09:30", 90, status="cancelled")
    book("deleted", "A", "09:30", 90, deleted_at=datetime.now(UTC))
    book("invalid", "B", "bad", 60)
    db.commit()

    def pick(at, booking_id=None, **kwargs):
        return app._pick_available_box(
            db, booking_id=booking_id, date_value=DAY, time_value=at, duration=30, **kwargs,
        )

    assert pick("09:00") is None
    assert len(reads) == 2
    assert sum("FROM bookings" in sql for sql in reads) == 1
    assert all("booking_workers" not in sql and "bookings.client_name" not in sql for sql in reads)
    assert pick("09:00", booking_id="current") == "B"
    assert pick("09:30", preferred_box="B") == "B"
    assert pick("09:30", preferred_box="C") == "A"
    assert pick("09:00", resource_group="detailing") == "D"


def test_rental_slots_share_catalog_and_handle_nested_intervals(slots):
    app, db, book, reads = slots
    book("late", "A", "10:00", 60)
    book("early", "B", "08:00", 120)
    book("nested", "B", "08:30", 30)
    db.commit()
    result = app._booking_slot_availability(db, date_value=DAY, service_id="rent", duration=61)
    assert result.duration == 120
    assert len(reads) == 4
    assert sum("FROM boxes" in sql for sql in reads) == 1
    by_time = {slot.time: slot for slot in result.slots}
    assert (by_time["08:00"].rentalBox, by_time["08:00"].rentalPrice) == ("A", 600)
    assert not by_time["09:00"].available
    assert (by_time["10:00"].rentalBox, by_time["10:00"].rentalPrice) == ("B", 1000)
    assert by_time["11:00"].freeBoxes == 2
    assert not by_time["11:30"].available


def test_worker_conflict_in_another_box_and_box_without_workers(slots):
    app, db, book, reads = slots
    book("crew", "D", "09:00", 60, worker_links=[
        app.BookingWorker(worker_id="w1", worker_name="Ivan", percent=25),
        app.BookingWorker(worker_id="w2", worker_name="Alex", percent=25),
    ])
    book("unassigned", "A", "09:00", 60)
    db.commit()

    def check(box, booking_id=None):
        app._ensure_booking_has_no_conflicts(
            db, booking_id=booking_id, date_value=DAY, time_value="09:30", duration=30,
            box=box, worker_ids={"w1", "w2"}, status_value="scheduled",
        )

    with pytest.raises(app.HTTPException) as exc:
        check("B")
    assert exc.value.status_code == 409 and exc.value.detail.endswith("Alex, Ivan")
    assert len(reads) == 1
    with pytest.raises(app.HTTPException) as exc:
        check("A")
    assert exc.value.status_code == 409 and "«A»" in exc.value.detail
    with pytest.raises(app.HTTPException) as exc:
        check(app.DETAILING_REQUEST_BOX)
    assert exc.value.status_code == 409 and exc.value.detail.endswith("Alex, Ivan")
    check("B", booking_id="crew")
