"""Выборка видимого месяца до загрузки записей и связей в ORM."""
from datetime import UTC, datetime

import pytest
from fastapi import HTTPException

from . import test_worker_search_queries as fixtures

db = fixtures.db


def test_calendar_month_filters_before_loading_and_preserves_assignments(db):
    from app.main import get_worker_calendar_bookings
    from app.models import AdditionalServiceWorker, BookingAdditionalService

    extra = fixtures._visit(2, worker="w2", day="29.02.2024")
    extra.additional_services.append(BookingAdditionalService(
        id="additional", name="Воск", price=100, duration=5,
        worker_links=[AdditionalServiceWorker(worker_id="w1", worker_name="Иван", percent=10)],
    ))
    db.add_all([
        fixtures._visit(1, day="01.02.2024"), extra,
        fixtures._visit(3, day="2024-02-19"),
        fixtures._visit(4, day="31.01.2024"),
        fixtures._visit(5, day="01.03.2024"),
        fixtures._visit(6, day="20.02.2024", status="cancelled"),
        fixtures._visit(7, day="20.02.2024", worker="w2"),
        fixtures._visit(8, day="20.02.2024", deleted_at=datetime.now(UTC)),
        fixtures._visit(9, day="01.02.2025"),
    ])
    db.commit()
    db.expunge_all()
    queries, loaded = fixtures._record_queries(db)
    rows = get_worker_calendar_bookings(fixtures.WORKER, db, month="2024-02")
    assert sorted(loaded) == ["b1", "b2", "b3"]
    assert len(queries) <= 5
    assert all("bookings.client_phone" not in sql for sql in queries)
    full = get_worker_calendar_bookings(fixtures.WORKER, db)
    assert rows == [item for item in full if item.id in {"b1", "b2", "b3"}]
    assert {item.id for item in full} == {"b1", "b2", "b3", "b4", "b5", "b9"}
    assert get_worker_calendar_bookings(fixtures.WORKER, db, month="2024-12") == []


@pytest.mark.parametrize("month", ["", "2024-1", "2024-13", "2024-00", "01.2024", "2024-01-01"])
def test_calendar_rejects_invalid_month(db, month):
    from app.main import get_worker_calendar_bookings

    with pytest.raises(HTTPException) as exc:
        get_worker_calendar_bookings(fixtures.WORKER, db, month=month)
    assert exc.value.status_code == 422


def test_calendar_month_still_requires_worker(db):
    from app.main import get_worker_calendar_bookings

    with pytest.raises(HTTPException) as exc:
        get_worker_calendar_bookings({"role": "owner", "actorId": "w1"}, db, month="2026-01")
    assert exc.value.status_code == 403
