"""Поиск и календарь мастера на отдельной SQLite в памяти, без запуска приложения."""
from __future__ import annotations

from datetime import UTC, datetime

import dotenv
import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session

WORKER = {"role": "worker", "actorId": "w1"}
DAY = "02.02.2026"


@pytest.fixture
def db(monkeypatch, tmp_path):
    monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    monkeypatch.setenv("SYNC_TELEGRAM_WEBHOOK", "false")
    from app.main import Base
    from app.models import Client, StaffUser

    engine = create_engine("sqlite:///:memory:")
    try:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add(Client(id="c", name="Клиент", phone="+79990001122"))
            for worker in ("w1", "w2"):
                session.add(StaffUser(id=worker, name=worker, role="worker", login=worker, password_hash="test"))
            session.commit()
            yield session
    finally:
        engine.dispose()


def _visit(i, *, worker="w1", car="Волга", day=DAY, **values):
    from app.models import Booking, BookingWorker

    return Booking(
        id=f"b{i}", client_id="c", client_name="Алёна", client_phone="+7 (999) 000-11-22",
        service="Мойка", service_id="s", services=[{"name": "Полировка"}],
        date=day, time=f"{i // 60:02}:{i % 60:02}", duration=30, price=800,
        status=values.pop("status", "completed"), box="Бокс 1", payment_type="cash",
        car=car, plate="М-001 АА",
        worker_links=[BookingWorker(worker_id=worker, worker_name=worker, percent=10)],
        **values,
    )


def _record_queries(db):
    from app.models import Booking

    queries, loaded = [], []

    @event.listens_for(db.get_bind(), "before_cursor_execute")
    def statement(conn, cursor, sql, parameters, context, executemany):
        if sql.lstrip().upper().startswith("SELECT"):
            queries.append(sql)

    @event.listens_for(db, "loaded_as_persistent")
    def track(session, instance):
        if isinstance(instance, Booking):
            loaded.append(instance.id)

    return queries, loaded


def test_search_loads_only_first_50_matches_after_nonmatching_batch(db):
    from app.main import search_worker_cars

    # При сортировке по убыванию первые 520 визитов не подходят.
    db.add_all(_visit(i, car="Шкода" if i < 60 else "Волга") for i in range(580))
    db.commit()
    db.expunge_all()
    queries, loaded = _record_queries(db)
    results = search_worker_cars(q="шкода", session_data=WORKER, db=db)
    expected = [f"b{i}" for i in range(59, 9, -1)]
    assert [row.id for row in results] == expected
    assert sorted(loaded) == sorted(expected)
    assert len(queries) <= 8
    assert all("money_split_snapshot" not in sql for sql in queries)

    loaded.clear()
    queries.clear()
    assert search_worker_cars(q="несуществующее", session_data=WORKER, db=db) == []
    assert not loaded
    assert len(queries) <= 4
    assert all("booking_workers.worker_name" not in sql for sql in queries)


def test_search_and_calendar_share_permissions_and_additional_services(db):
    from app.main import get_worker_calendar_bookings, search_worker_cars
    from app.models import AdditionalServiceWorker, BookingAdditionalService

    extra, both = _visit(1, worker="w2"), _visit(2)
    for booking, name in ((extra, "Уборка"), (both, "Сушка")):
        booking.additional_services.append(BookingAdditionalService(
            id=f"extra-{booking.id}", name=name, price=100, duration=5,
            worker_links=[AdditionalServiceWorker(worker_id="w1", worker_name="Иван", percent=10)],
        ))
    db.add_all([
        extra, both, _visit(3, worker="w2"), _visit(4, status="cancelled"),
        _visit(5, deleted_at=datetime.now(UTC)), _visit(6, day="03.02.2026"),
    ])
    db.commit()
    db.expunge_all()
    queries, _ = _record_queries(db)
    calendar = get_worker_calendar_bookings(session_data=WORKER, db=db)
    assert [row.id for row in calendar] == ["b1", "b2", "b6"]
    assert len(queries) <= 5
    assert all("bookings.client_phone" not in sql and "money_split_snapshot" not in sql for sql in queries)

    for q in ("алена полировка уборка", "M001AA уборка"):
        matches = search_worker_cars(q=q, session_data=WORKER, db=db)
        assert matches == [calendar[0]]
    for q in ("", " м001aa ", "8 999 000 11 22"):
        matches = search_worker_cars(q=q, date=DAY, session_data=WORKER, db=db)
        assert matches == [calendar[1], calendar[0]]

    for endpoint in (get_worker_calendar_bookings, search_worker_cars):
        with pytest.raises(HTTPException) as exc:
            endpoint(session_data={"role": "owner", "actorId": "w1"}, db=db)
        assert exc.value.status_code == 403
