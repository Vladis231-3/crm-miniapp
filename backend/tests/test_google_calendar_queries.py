"""Проверки запросов при постраничном импорте событий Google Calendar."""

from datetime import UTC, datetime
from unittest.mock import patch

import pytest
from sqlalchemy import event, select

from tests.test_booking_logic import reset_app_modules


@pytest.fixture
def store(monkeypatch, tmp_path):
    reset_app_modules()
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("GOOGLE_CALENDAR_TIMEZONE", "UTC")
    from app import google_calendar, models
    from app.database import Base, SessionLocal, engine, settings

    Base.metadata.create_all(engine)
    queries = []

    @event.listens_for(engine, "before_cursor_execute")
    def capture(conn, cursor, statement, params, context, many):
        if statement.startswith("SELECT"):
            queries.append(" ".join(statement.split()))

    try:
        with SessionLocal() as db:
            db.add(models.Client(id="client", name="Иван", phone=""))
            db.flush()
            yield db, google_calendar, settings, models, queries
    finally:
        engine.dispose()
        reset_app_modules()


def _booking(models, key, year):
    return models.Booking(
        id=key, client_id="client", client_name="Иван", client_phone="",
        service="Мойка", service_id="", date="01.01.2030", time="09:00", duration=30,
        price=100, status="confirmed", box=key, payment_type="cash",
        created_at=datetime(year, 1, 1, tzinfo=UTC),
        google_event_id=key, google_event_ids={"extra": "shared"},
    )


def _event(key):
    return {
        "id": key, "summary": "Полировка стекла",
        "start": {"dateTime": "2030-01-02T10:00:00Z"},
    }


def test_catalog_and_secondary_ids_loaded_once_and_refreshed_per_page(store):
    db, gc, settings, models, queries = store
    service = models.Service(
        id="s", name="Полировка стекла (от 1000)", category="wash", duration=30, price=1000,
    )
    old, recent = _booking(models, "old", 2024), _booking(models, "recent", 2025)
    db.add_all([service, old, recent])
    db.flush()

    def fetch(*args, params, **kwargs):
        if "pageToken" not in params:
            return {
                "items": [_event("shared"), _event("shared"), _event("new"), _event("new")],
                "nextPageToken": "second",
            }
        assert params["pageToken"] == "second"
        assert old.service == "Мойка"
        assert recent.service == service.name
        service.name = "Полировка стекла (от 1500)"
        old.google_event_ids = {"extra": "moved"}
        return {"items": [_event("moved"), _event("moved")], "nextSyncToken": "done"}

    conn = {}
    with patch.object(gc, "_calendar_request", side_effect=fetch):
        result = gc._pull_one_calendar(db, settings, conn)

    assert result == {**gc._empty_pull_result(), "created": 1, "updated": 5}
    assert conn["sync_token"] == "done"
    assert old.service == "Полировка стекла (от 1500)"
    assert recent.service == "Полировка стекла (от 1000)"
    assert db.scalars(select(models.Booking.id).where(models.Booking.google_event_id == "new")).one()
    catalogs = [q for q in queries if "FROM services " in q]
    candidates = [q for q in queries if "WHERE bookings.google_event_ids IS NOT NULL" in q]
    assert len(catalogs) == len(candidates) == 2
    assert all("services.description" not in q for q in catalogs)
    assert all("bookings.client_name" not in q for q in candidates)


def test_primary_events_skip_unneeded_queries_for_cancel_and_stale_update(store):
    db, gc, settings, models, queries = store
    first, second = _booking(models, "first", 2024), _booking(models, "second", 2025)
    first.google_updated_at = datetime(2026, 1, 1, tzinfo=UTC)
    first.google_event_ids = {"extra": "second"}
    db.add_all([first, second])
    db.flush()
    page = {"items": [
        {**_event("first"), "updated": "2025-01-01T10:00:00Z"},
        {"id": "second", "status": "cancelled"},
    ]}
    with patch.object(gc, "_calendar_request", return_value=page):
        result = gc._pull_one_calendar(db, settings, {})

    assert result["cancelled"] == 1
    assert first.service == "Мойка"
    assert first.status == "confirmed"
    assert second.status == "cancelled"
    assert not any("FROM services " in q or "google_event_ids IS NOT NULL" in q for q in queries)
