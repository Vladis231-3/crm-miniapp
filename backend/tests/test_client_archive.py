"""Архив только для справочника. На вход, визиты и расчёты он не влияет."""
from __future__ import annotations

from datetime import UTC, datetime

import pytest
from sqlalchemy import select

from .integrity_fixtures import (
    BASE,
    BOOKING,
    WASH,
    concurrent,
    crm_fixture,
    post,
    template_fixture,
)

__all__ = ["crm_fixture", "template_fixture"]

URL = "/api/clients/one/archive"
PHONE = "8 (999) 000-00-01"


def toggle(crm, archived=True):
    result = crm.api.patch(URL, json={"archived": archived})
    assert result.status_code == 200, result.text
    data = result.json()
    assert data["id"] == "one" and bool(data["archivedAt"]) is archived
    return data


def is_archived(crm):
    with crm.db() as db:
        return bool(db.get(crm.m.Client, "one").archived_at)


def test_archive_is_only_a_list_filter(crm, monkeypatch):
    txn = post(crm, BASE + "/topup", {"clientId": "one", "amount": 930})
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    with crm.db.begin() as db:
        row = db.get(crm.m.Client, "one")
        row.telegram_id = "1234"
        row.debt_balance = 250
        crm.main._upsert_setting(db, "owner_notification_settings", {
            "telegramBot": True, "bookingReminders": True, "bookingReminderHours": 2,
        })
    before = crm.api.get(BASE).json()
    with crm.db() as db:
        at = db.get(crm.m.Client, "one").updated_at
        original_phone = db.get(crm.m.Client, "one").phone

    first, second = concurrent(lambda name: toggle(crm), 1, 2)
    assert first == second and first["debtBalance"] == 250
    directory = crm.api.get("/api/auth/session/clients").json()
    assert [c for c in directory["clients"] if c["id"] == "one"] == [first]
    assert crm.api.delete("/api/clients/one").status_code == 409
    assert crm.api.get(BASE).json() == before
    assert before["balance"] == 930 and before["transactions"][0]["id"] == txn["id"]
    with crm.db() as db:
        client = db.get(crm.m.Client, "one")
        assert client.deleted_at is None and client.updated_at == at
        assert client.telegram_id == "1234" and client.debt_balance == 250
        assert db.get(crm.m.Booking, bid).client_id == client.id
    crm.actor.update(role="client", actorId="one")
    for _ in range(2):
        payload = crm.api.get("/api/auth/session").json()
        assert payload["clientProfile"]["phone"] == original_phone
        assert not payload["clients"] and bid in {b["id"] for b in payload["bookings"]}
    when = datetime(2030, 1, 14, 8, 15, tzinfo=UTC)
    monkeypatch.setattr(crm.main, "_business_now", lambda: when.astimezone(crm.main._business_tz()))
    monkeypatch.setattr(crm.main, "_now", lambda: when)
    with crm.db() as db:
        result = crm.main._run_reminders(db, automatic=True, deliver_now=False)
        assert result.clientReminders == 1
        assert any(r.payload.get("reminder") for r in db.scalars(select(crm.m.Outbox)))
    assert is_archived(crm)
    crm.actor.update(role="admin", actorId="admin-1")
    assert toggle(crm, False) == {**first, "archivedAt": None}
    toggle(crm, False)
    with crm.db() as db:
        log = crm.m.AuditLog
        events = db.execute(select(log.action, log.actor_id).where(log.object_id == "one")).all()
        assert sorted(events) == [("client.archive", "owner-1"), ("client.restore", "admin-1")]


def test_archive_permissions_and_deleted_clients(crm):
    assert crm.api.patch(URL, json={"archived": "yes"}).status_code == 422
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").deleted_at = crm.main._now()
    assert crm.api.patch(URL, json={"archived": True}).status_code == 404
    assert crm.api.patch(URL.replace("one", "unknown"), json={"archived": True}).status_code == 404
    for role in ("client", "worker", "accountant"):
        crm.actor.update(role=role)
        response = crm.api.patch(URL.replace("one", "two"), json={"archived": True})
        assert response.status_code == 403
    with crm.db() as db:
        assert db.get(crm.m.Client, "two").archived_at is None


def test_create_existing_phone_restores_without_overwriting(crm):
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    with crm.db.begin() as db:
        client = db.get(crm.m.Client, "one")
        client.telegram_id = "1234"
        client.notes = "История"
    old = toggle(crm)
    body = {"phone": PHONE, "name": "Другое имя", "car": "Новая", "notes": "Другая"}
    assert post(crm, "/api/clients", body) == {**old, "archivedAt": None}
    assert crm.api.post("/api/clients", json=body).status_code == 409
    with crm.db() as db:
        assert db.get(crm.m.Booking, bid).client_id == "one"
        assert db.get(crm.m.Client, "one").telegram_id == "1234"


@pytest.mark.parametrize(("path", "body"), [
    ("/api/bookings", BOOKING),
    (BASE + "/washes", WASH),
    (BASE + "/topup", {"clientId": "one", "amount": 800}),
    ("/api/contact", {"phone": PHONE, "name": "Новый визит"}),
])
def test_new_interaction_restores_once_but_replay_does_not(crm, path, body):
    toggle(crm)
    request = body | {"clientRequestId": "same"}
    saved = post(crm, path, request)
    assert not is_archived(crm)
    if path == "/api/contact":
        assert set(saved) == {"id", "message"}
    toggle(crm)
    assert post(crm, path, request) == saved
    assert is_archived(crm)


def test_no_restore_for_unrelated_or_ambiguous_request(crm):
    toggle(crm)
    post(crm, BASE + "/adjust", {"clientId": "one", "amount": 720})
    post(crm, "/api/contact", {"name": "Клиент", "message": "Добрый день"})
    post(crm, "/api/contact", {"name": "Клиент", "phone": "123"})
    post(crm, "/api/contact", {"name": "Клиент", "phone": "заявка №79990000001"})
    assert crm.api.post("/api/bookings", json=BOOKING | {"clientPhone": "+79990000002"}).status_code == 409
    assert is_archived(crm)
    with crm.db.begin() as db:
        db.get(crm.m.Client, "two").phone = "79990000001"
    post(crm, "/api/contact", {"name": "Запрос", "phone": PHONE})
    assert crm.api.post("/api/clients", json={"name": "Имя", "phone": PHONE}).status_code == 409
    assert is_archived(crm)


def test_private_incoming_telegram_only_once(crm):
    from app.polling import process_once

    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").telegram_id = "1234"
    toggle(crm)
    message = dict(chat={"type": "private", "id": 1234}, text="/start", **{"from": {"id": 1234}})
    def receive(number, fields):
        return process_once("123", {"update_id": number, "message": message | fields}, lambda event: None)

    assert receive(1, {"chat": {"type": "group", "id": 1234}})
    assert receive(2, {"from": {"id": 2222}})
    assert receive(3, {"date": 123})
    assert receive(5, {"date": "invalid"})
    assert receive(6, {"chat": "unexpected"})
    assert receive(7, {"from": 1234})
    assert process_once("123", {"update_id": 8, "message": "unexpected"}, lambda event: None)
    assert is_archived(crm)
    assert receive(4, {})
    assert not is_archived(crm)
    toggle(crm)
    assert receive(4, {})
    assert is_archived(crm)


def test_verified_login_and_profile_activity(crm, monkeypatch):
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").telegram_id = "1234"
    toggle(crm)
    monkeypatch.setattr(crm.main, "_extract_telegram_id_from_init_data", lambda auth: "987")
    body = {"initData": "sample", "phone": PHONE}
    assert crm.api.post("/api/auth/client", json=body).status_code == 409
    assert is_archived(crm)
    monkeypatch.setattr(crm.main, "_extract_telegram_id_from_init_data", lambda auth: "1234")
    assert post(crm, "/api/auth/client", body)["session"]["actorId"] == "one"
    assert not is_archived(crm)
    toggle(crm)
    crm.actor.update(role="client", actorId="one")
    assert crm.api.patch("/api/clients/me", json={"name": "Новый клиент"}).status_code == 200
    assert not is_archived(crm)


def test_new_calendar_booking_restores_same_client(crm):
    from app.google_calendar import _CalendarPage, _create_booking_from_event

    toggle(crm)
    event = {
        "id": "test-incoming", "description": "Телефон: " + PHONE, "summary": "Мойка",
        "start": {"dateTime": "2030-01-19T13:00:00+03:00"},
        "end": {"dateTime": "2030-01-19T14:00:00+03:00"},
    }
    with crm.db.begin() as db:
        assert _create_booking_from_event(_CalendarPage(db), event, crm.main.settings)
    assert not is_archived(crm)
    toggle(crm)
    with crm.db.begin() as db:
        assert not _create_booking_from_event(_CalendarPage(db), event, crm.main.settings)
        assert db.scalars(select(crm.m.Booking.client_id).where(crm.m.Booking.google_event_id == event["id"])).one() == "one"
    assert is_archived(crm)


def test_calendar_different_phone_does_not_merge_history_by_name(crm):
    from app.google_calendar import _CalendarPage, _create_booking_from_event

    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").name = "Александр"
    toggle(crm)
    event = {
        "id": "test-distinct", "description": "Клиент: Александр\nТелефон: 79990000003",
        "summary": "Мойка", "start": {"dateTime": "2030-01-19T13:00:00+03:00"},
        "end": {"dateTime": "2030-01-19T14:00:00+03:00"},
    }
    with crm.db.begin() as db:
        assert _create_booking_from_event(_CalendarPage(db), event, crm.main.settings)
    assert is_archived(crm)
    with crm.db() as db:
        visit = db.scalars(select(crm.m.Booking).where(crm.m.Booking.google_event_id == event["id"])).one()
        assert visit.client_id != "one"
        assert db.get(crm.m.Client, visit.client_id).phone == "79990000003"
        assert db.get(crm.m.Client, "one").phone == BOOKING["clientPhone"]


def test_archived_client_keeps_paid_share_and_salary_report(crm):
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    result = crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True})
    assert result.status_code == 200
    split_url = f"/api/owner/bookings/{bid}/money-split"
    report_url = "/api/owner/owners/salary-detail?period=all"
    share = crm.api.get(split_url).json()["ownerShares"][0]
    payment = post(crm, "/api/owner/owners/pay-salary", {
        "ownerId": share["ownerId"], "amount": 100.50, "clientRequestId": "before-archive",
    })
    split = crm.api.get(split_url).json()
    report = crm.api.get(report_url).json()
    assert any(part["bookingId"] == bid and part["amount"] == 100.50
               and part["payoutId"] == payment["payoutId"]
               for owner in report["owners"] for part in owner["shares"])
    for archived in (True, False):
        toggle(crm, archived)
        assert crm.api.get(report_url).json() == report
        assert crm.api.get(split_url).json() == split
        assert crm.api.delete("/api/clients/one").status_code == 409
        with crm.db() as db:
            assert db.get(crm.m.Booking, bid).client_id == "one"
            assert db.get(crm.m.Expense, payment["expenseId"]).amount == 100.50
            assert db.get(crm.m.PayrollEntry, payment["payoutId"]).amount == 100.50


def test_new_client_restores_only_if_number_still_matches(crm, monkeypatch):
    toggle(crm)
    original_lock = crm.main._lock_money_record

    def change_number(db, model, key):
        original_lock(db, model, key)
        db.get(model, key).phone = "+79999999999"
        db.flush()

    monkeypatch.setattr(crm.main, "_lock_money_record", change_number)
    assert crm.api.post("/api/clients", json={"name": "Клиент", "phone": PHONE}).status_code == 409
    assert is_archived(crm)


def test_ambiguous_booking_needs_an_explicit_card_and_refuses_deleted_client(crm):
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").phone = "+7 (999) 000-00-01"
        db.get(crm.m.Client, "two").phone = "89990000001"
    toggle(crm)
    body = BOOKING | {"clientId": "", "clientPhone": PHONE}
    assert crm.api.post("/api/bookings", json=body).status_code == 409
    assert is_archived(crm)
    with crm.db() as db:
        assert not db.scalars(select(crm.m.Booking)).first()
    assert post(crm, "/api/bookings", body | {"clientId": "two"})["clientId"] == "two"
    assert is_archived(crm)
    assert post(crm, "/api/bookings", BOOKING | {"time": "17:45"})["clientId"] == "one"
    assert not is_archived(crm)
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").deleted_at = datetime.now(UTC)
    assert crm.api.post("/api/bookings", json=BOOKING | {"clientPhone": "", "time": "19:30"}).status_code == 409


def test_ambiguous_phone_cannot_choose_an_archive_for_telegram_login(crm, monkeypatch):
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").phone = "+7 (999) 000-00-01"
        db.get(crm.m.Client, "two").phone = "89990000001"
        db.get(crm.m.Client, "two").telegram_id = "1234"
    toggle(crm)
    body = {"initData": "sample", "phone": PHONE}
    monkeypatch.setattr(crm.main, "_extract_telegram_id_from_init_data", lambda auth: "987")
    monkeypatch.setattr(crm.main, "_require_client_phone_verification", lambda *args: None)
    assert crm.api.post("/api/auth/client", json=body).status_code == 409
    assert is_archived(crm)
    with crm.db() as db:
        assert db.get(crm.m.Client, "one").telegram_id is None
    monkeypatch.setattr(crm.main, "_extract_telegram_id_from_init_data", lambda auth: "1234")
    assert post(crm, "/api/auth/client", body)["session"]["actorId"] == "two"
    assert is_archived(crm)


@pytest.mark.parametrize("with_phone", [True, False])
def test_calendar_does_not_restore_archive_by_name_or_ambiguous_phone(crm, with_phone):
    from app.google_calendar import (
        _apply_calendar_event,
        _CalendarPage,
        _empty_pull_result,
    )

    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").name = "Александр"
        db.get(crm.m.Client, "one").phone = "79990000001"
        db.get(crm.m.Client, "two").phone = "89990000001"
    toggle(crm)
    event = {
        "id": "test-incoming", "description": "Клиент: Александр" + ("\nТелефон: " + PHONE if with_phone else ""),
        "summary": "Мойка", "start": {"dateTime": "2030-01-19T13:00:00+03:00"},
        "end": {"dateTime": "2030-01-19T14:00:00+03:00"},
    }
    for _ in range(2):
        with crm.db.begin() as db:
            _apply_calendar_event(_CalendarPage(db), crm.main.settings, event, _empty_pull_result())
    assert is_archived(crm)
    with crm.db() as db:
        visit = db.scalars(select(crm.m.Booking).where(crm.m.Booking.google_event_id == event["id"])).one()
        assert visit.client_id not in {"one", "two"}
        assert visit.client_phone == ("79990000001" if with_phone else "")
        assert db.get(crm.m.Client, visit.client_id).phone == ""


@pytest.mark.parametrize("source", ["booking", "login", "contact", "calendar"])
def test_corrected_phone_is_rechecked_before_linking_history(crm, monkeypatch, source):
    """Имитируем изменение номера между чтением списка и открытием карточки."""
    from app import client_archive
    from app.google_calendar import _CalendarPage, _create_booking_from_event

    toggle(crm)
    lookup = client_archive.phone_candidates

    def stale_candidate(db, phone, **opts):
        ids = lookup(db, phone, **opts)
        assert ids == ["one"]
        db.get(crm.m.Client, "one").phone = "+79999999999"
        db.flush()
        return ids

    monkeypatch.setattr(crm.main, "phone_candidates", stale_candidate)
    monkeypatch.setattr(client_archive, "phone_candidates", stale_candidate)
    if source == "booking":
        response = crm.api.post("/api/bookings", json=BOOKING | {"clientId": ""})
        assert response.status_code == 409
    elif source == "login":
        monkeypatch.setattr(crm.main, "_extract_telegram_id_from_init_data", lambda auth: "987")
        monkeypatch.setattr(crm.main, "_require_client_phone_verification", lambda *args: None)
        response = crm.api.post("/api/auth/client", json={"initData": "sample", "phone": PHONE})
        assert response.status_code == 409
    elif source == "contact":
        post(crm, "/api/contact", {"name": "Клиент", "phone": PHONE})
        with crm.db() as db:
            assert db.scalars(select(crm.m.ContactRequest.id)).one()
    else:
        event = {
            "id": "test-incoming", "description": "Телефон: " + PHONE, "summary": "Мойка",
            "start": {"dateTime": "2030-01-19T13:00:00+03:00"},
            "end": {"dateTime": "2030-01-19T14:00:00+03:00"},
        }
        with crm.db.begin() as db:
            assert _create_booking_from_event(_CalendarPage(db), event, crm.main.settings)
        with crm.db() as db:
            assert db.scalars(select(crm.m.Booking.client_id)).one() != "one"
    assert is_archived(crm)
    with crm.db() as db:
        assert db.get(crm.m.Client, "one").telegram_id is None
        assert not db.scalars(select(crm.m.Booking.id).where(crm.m.Booking.client_id == "one")).first()
