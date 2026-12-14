"""Поиск по истории владельца на отдельной SQLite в памяти."""
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session


@pytest.fixture
def history_db(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main
    from app.database import Base

    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as db:
            db.add(main.Client(id="c", name="Алёна", phone="79990001122"))
            db.add(main.StaffUser(id="w", name="Иван", role="worker", login="w", password_hash="test"))
            db.commit()
            yield db
    finally:
        engine.dispose()


def _visit(i, *, day="01.02.2026", status="completed", extra=False, deleted=False):
    from app.models import Booking, BookingAdditionalService, BookingWorker

    created = datetime(2026, 2, 1, tzinfo=UTC) + timedelta(seconds=i)
    return Booking(
        id=f"b{i}", client_id="c", client_name="Алёна", client_phone="+7 (999) 000-11-22",
        service="Мойка", service_id="wash", services=[{"name": "Полировка"}],
        date=day, time="12:00", created_at=created, deleted_at=created if deleted else None,
        status=status, duration=30, price=800, payment_type="cash", box="1",
        car="Киа Рио", plate="М-001 АА", cancel_comment="Причина" if status == "cancelled" else "",
        worker_links=[BookingWorker(worker_id="w", worker_name="Иван", percent=15)],
        additional_services=[BookingAdditionalService(
            id=f"extra-{i}", name="Сушка", price=100, duration=5,
        )] if extra else [],
    )


def _history(db, q=None, *, offset=0, limit=500, **filters):
    from app.main import get_owner_bookings_history

    return get_owner_bookings_history(
        db=db, session_data={"actorId": "owner", "role": "owner"}, q=q,
        limit=limit, offset=offset, **filters,
    )


def test_search_fetches_worker_links_only_for_requested_matches(history_db):
    from app.models import Booking, BookingAdditionalService

    db = history_db
    db.add_all(_visit(i, extra=i in {2, 7, 18, 42, 49}) for i in range(580))
    db.commit()
    db.expunge_all()
    queries, loaded = [], []

    @event.listens_for(db.get_bind(), "before_cursor_execute")
    def capture(conn, cursor, statement, params, context, many):
        queries.append(statement)

    @event.listens_for(db, "loaded_as_persistent")
    def track(session, item):
        if isinstance(item, Booking):
            loaded.append(item.id)
        assert not isinstance(item, BookingAdditionalService)

    results = _history(db, "алена полировка сушка", offset=1, limit=2)
    assert [row.id for row in results] == ["b42", "b18"]
    assert sorted(loaded) == ["b18", "b42"]
    assert all(row.workers[0].percent == 15 for row in results)
    assert len(queries) <= 5
    assert not any("money_split_snapshot" in sql for sql in queries)
    queries.clear()
    loaded.clear()
    assert not _history(db, "нет совпадений")
    assert not loaded and len(queries) <= 3
    assert not any("booking_workers" in sql for sql in queries)


def test_search_keeps_order_across_multiple_batches(history_db):
    db = history_db
    db.add_all(_visit(i) for i in range(1010))
    db.commit()
    expected = [f"b{i}" for i in range(1002, 1, -1)]
    results = _history(db, "Мойка", limit=1001, offset=7)
    assert [row.id for row in results] == expected
    assert all(row.workers[0].workerId == "w" for row in results)


def test_search_matches_page_filters_and_preserves_role_checks(history_db):
    from app import main

    db = history_db
    db.add_all([
        _visit(1), _visit(2, status="cancelled"), _visit(3, day="02.02.2026"),
        _visit(4, deleted=True), _visit(5, extra=True),
    ])
    db.commit()
    all_visits = _history(db)
    assert [row.id for row in all_visits] == ["b3", "b5", "b2", "b1"]
    assert all_visits[2].cancelComment == "Причина"
    for query in (" ", "M001AA", "киарио", "8 999 000 11 22"):
        assert _history(db, query) == all_visits
    assert _history(db, "М001AA сушка") == [all_visits[1]]
    filtered = _history(
        db, "Алёна", date_from="2026-02-01", date_to="01.02.2026", status="completed", offset=1,
    )
    assert filtered == [all_visits[3]]
    assert not _history(db, "Киа", offset=4)
    with pytest.raises(main.HTTPException) as exc:
        main.get_owner_bookings_history(db=db, session_data={"role": "admin"}, q="Киа", offset=0, limit=1)
    assert exc.value.status_code == 403
