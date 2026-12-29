"""Настоящие маршруты и очередь. Подменены только часы и сетевые адаптеры."""

from __future__ import annotations

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from sqlalchemy import func, select

from .integrity_fixtures import BOOKING, concurrent, crm_fixture, post, template_fixture

__all__ = ["crm_fixture", "template_fixture"]


def transport(monkeypatch, crm, send):
    from app import config

    try:
        from backend import bot
    except ImportError:
        import bot

    settings = replace(crm.main.settings, telegram_bot_token="123:test")
    monkeypatch.setattr(crm.main, "settings", settings)
    monkeypatch.setattr(config, "get_settings", lambda: settings)
    monkeypatch.setattr(bot, "send_outbox_message", send)


def test_contact_replay_queue_and_owner_receipt(crm, monkeypatch):
    from app import outbox

    m = crm.m
    recipients = [SimpleNamespace(telegram_chat_id="100")] * 2
    monkeypatch.setattr(crm.main, "_all_owner_telegram_recipients", lambda _: recipients)
    body = {"name": "Аня", "phone": "+70000000000", "message": "<b>&" * 500, "clientRequestId": "lead1"}
    replies = concurrent(lambda data: post(crm, "/api/contact", data), body, body)
    assert replies[0] == replies[1]
    assert crm.api.post("/api/contact", json=body | {"name": "Другое"}).status_code == 409
    assert crm.api.post("/api/contact", json="{}").status_code == 422
    with crm.db() as db:
        item = db.scalars(select(m.ContactRequest)).one()
        assert item.message == body["message"]
        job = db.scalars(select(m.Outbox)).one()
        assert len(job.payload["text"]) < 3500 and "&lt;b&gt;&amp;" in job.payload["text"]
        assert item.delivery_ids == [job.id]
        assert db.scalar(select(func.count()).select_from(m.Notification).where(
            m.Notification.message.like("Новая заявка с сайта%"))) == 1

    def inbox():
        return crm.api.get("/api/owner/contact-requests").json()["items"][0]

    assert inbox()["delivery"] == "pending"
    sender = Mock(side_effect=[OSError("offline"), None])
    transport(monkeypatch, crm, sender)
    assert outbox.process_outbox_batch()["retried"] == 1
    assert inbox()["delivery"] == "pending"
    with crm.db.begin() as db:
        db.get(m.Outbox, job.id).next_retry_at = m.utc_now() - timedelta(seconds=1)
    assert outbox.process_outbox_batch()["sent"] == 1
    assert inbox()["delivery"] == "sent"
    recipients.clear()
    response = post(crm, "/api/contact", body | {"clientRequestId": "lead2"})
    assert inbox()["delivery"] == "none"
    assert inbox()["id"] == response["id"]
    crm.actor["role"] = "worker"
    assert crm.api.get("/api/owner/contact-requests").status_code == 403
    assert crm.api.get("/api/owner/delivery-status").status_code == 403


def _reminder(crm):
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").telegram_id = "1234"
        crm.main._upsert_setting(db, "owner_notification_settings", {
            "telegramBot": True, "bookingReminders": True, "bookingReminderHours": 2,
        })
    return bid


def _clock(crm, monkeypatch, stamp):
    monkeypatch.setattr(crm.main, "_business_now", lambda: stamp.astimezone(crm.main._business_tz()))
    monkeypatch.setattr(crm.main, "_now", lambda: stamp)
    monkeypatch.setattr(crm.m, "utc_now", lambda: stamp)


@pytest.mark.parametrize("move", [False, True])
def test_reminders_late_delivery_or_move(crm, monkeypatch, move):
    from app import outbox

    bid = _reminder(crm)
    # Сервер в UTC, визит в 12:00 по Москве. После планового времени
    # прошёл 1 час 15 минут. Прежнее окно 40 минут уже закрыто.
    when = datetime(2030, 1, 14, 8, 15, tzinfo=UTC)
    _clock(crm, monkeypatch, when)
    send = Mock(side_effect=[OSError("offline"), None])
    transport(monkeypatch, crm, send)
    with crm.db() as db:
        result = crm.main._run_reminders(db, automatic=True)
        assert result.clientReminders == 1
        assert (result.telegramDelivered, result.telegramQueued) == (0, 1)
        assert send.call_count == 1
        assert crm.main._run_reminders(db, automatic=True).clientReminders == 0
    status = crm.api.get("/api/owner/delivery-status").json()
    assert status["lastReminderDelaySeconds"] == 4500
    with crm.db.begin() as db:
        rows = db.scalars(select(crm.m.Outbox)).all()
        reminders = [r for r in rows if r.payload.get("reminder")]
        assert len(reminders) == 1 and reminders[0].attempts == 1
        assert reminders[0].payload["reminder"]["planned"] == "2030-01-14T07:00:00+00:00"
        if move:
            db.get(crm.m.Booking, bid).time = "17:00"
    _clock(crm, monkeypatch, when + timedelta(minutes=1))
    stats = outbox.process_outbox_batch(tg_ids=(reminders[0].id,))
    assert (stats["sent"], stats["gone"]) == ((0, 1) if move else (1, 0))
    assert send.call_count == (1 if move else 2)
    assert outbox.process_outbox_batch(tg_ids=(reminders[0].id,))["claimed"] == 0


def test_hobby_cron_follow_up_without_crm_traffic(crm, monkeypatch):
    from app import vercel_jobs as jobs
    from app.routers import cron

    _reminder(crm)
    monkeypatch.setattr(cron, "settings", replace(cron.settings, cron_secret="local"))
    monkeypatch.setattr(jobs, "enabled", lambda: True)
    tasks = []
    monkeypatch.setattr(jobs, "publish", lambda at, until: tasks.append({"at": at, "until": until}))
    first = datetime(2030, 1, 13, 17, tzinfo=UTC)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return first.astimezone(tz)

    monkeypatch.setattr(jobs, "datetime", Clock)
    _clock(crm, monkeypatch, first)
    with crm.db() as db:
        initial = cron.run_reminders_cron(authorization="Bearer local", db=db)
        assert initial.clientReminders == 0
    assert len(tasks) == 1
    jobs.handle_wakeup(tasks.pop())
    expected = datetime(2030, 1, 14, 7, tzinfo=UTC)
    assert [task["at"] for task in tasks] == [int(expected.timestamp())]
    _clock(crm, monkeypatch, expected)
    task = tasks.pop()
    jobs.handle_wakeup(task)
    jobs.handle_wakeup(task)
    with crm.db() as db:
        notices = db.scalars(select(crm.m.Notification).where(
            crm.m.Notification.message.like("Напоминание о записи%"))).all()
        assert len(notices) == 1


def test_concurrent_reminder_runners_and_midnight(crm, monkeypatch):
    _reminder(crm)
    _clock(crm, monkeypatch, datetime(2030, 1, 14, 7, tzinfo=UTC))

    def run(_):
        with crm.db() as db:
            return crm.main._run_reminders(db, automatic=True).clientReminders

    assert sorted(concurrent(run, 1, 2)) == [0, 1]
    for moment, expected in [
        (datetime(2030, 12, 31, 20, 59, tzinfo=UTC), "31.12.2030"),
        (datetime(2030, 12, 31, 21, 1, tzinfo=UTC), "01.01.2031"),
    ]:
        _clock(crm, monkeypatch, moment)
        assert crm.main._local_today().strftime("%d.%m.%Y") == expected


def test_polling_retries_before_ack_and_preserves_failed_event(crm):
    from app.polling import MAX_FAILURES, process_once

    first = {"update_id": 42, "message": {"text": "test"}}
    handler = Mock(side_effect=[OSError("offline"), None])
    assert not process_once("123", first, handler)
    assert process_once("123", first, handler)
    assert process_once("123", first, handler)
    assert handler.call_count == 2

    bad = first | {"update_id": 43}
    broken = Mock(side_effect=RuntimeError("test"))
    assert [process_once("123", bad, broken) for _ in range(MAX_FAILURES)] == [False] * (MAX_FAILURES - 1) + [True]
    assert process_once("123", bad, broken)
    assert broken.call_count == MAX_FAILURES
    with crm.db() as db:
        assert db.get(crm.m.PollingUpdate, "123:42").payload is None
        row = db.get(crm.m.PollingUpdate, "123:43")
        assert row.payload == bad and row.status == "failed"


def configured_calendars(crm, monkeypatch, *ids):
    from app import google_calendar as cal

    monkeypatch.setattr(crm.main, "settings", replace(crm.main.settings, outbox_google_enabled=True))
    monkeypatch.setattr(cal, "is_configured", lambda *_: True)
    monkeypatch.setattr(cal, "_usable_connections", lambda _: [{"id": key} for key in ids])
    return cal


def test_calendar_partial_success_and_lost_post_response(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch, "primary", "second")
    events, calls = {}, []

    def external(db, settings, method, path, *, conn, body=None, **kw):
        cid = conn["id"]
        calls.append((cid, method))
        if method == "POST":
            key = body["id"]
            if key in events:
                raise cal._GoogleApiError(409)
            events[key] = body
            if cid == "second":
                raise OSError("response lost")
            return body
        event_id = path.rsplit("/", 1)[1]
        if method == "GET":
            return events[event_id]
        if method == "PATCH":
            events[event_id].update(body)
            return events[event_id]
        if method == "DELETE":
            events.pop(event_id)
            if cid == "second":
                raise cal._GoogleApiError(410)
            return {}
        raise AssertionError(method)

    monkeypatch.setattr(cal, "_calendar_request", external)
    m = crm.m
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    assert outbox.process_outbox_batch()["retried"] == 1
    with crm.db.begin() as db:
        item = db.scalar(select(m.Outbox).where(m.Outbox.booking_id == bid))
        assert set(db.get(m.Booking, bid).google_event_ids) == {"primary"}
        assert item.payload["calendars"]["primary"]["state"] == "sent"
        item.next_retry_at = m.utc_now() - timedelta(seconds=1)
    assert outbox.process_outbox_batch()["sent"] == 1
    assert len(events) == 2 and calls == [
        ("primary", "POST"), ("second", "POST"), ("second", "POST"), ("second", "GET"), ("second", "PATCH"),
    ]
    assert crm.api.delete("/api/bookings/" + bid).status_code == 200
    assert outbox.process_outbox_batch()["sent"] == 1
    assert not events
    with crm.db() as db:
        assert not db.get(m.Booking, bid).google_event_ids


def test_calendar_edit_mid_delivery_keeps_new_version(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch, "primary")
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    m = crm.m
    calls = []

    def update(db, settings, method, path, **kwargs):
        calls.append(method)
        if method == "POST":
            with crm.db.begin() as other:
                other.get(m.Booking, bid).notes = "Изменено во время отправки"
                outbox.enqueue_google_sync(other, bid, "upsert")
            return {"id": "test-key"}
        assert method == "PATCH" and path.endswith("/test-key")
        return {"id": "test-key"}

    monkeypatch.setattr(cal, "_calendar_request", update)
    assert outbox.process_outbox_batch()["sent"] == 0
    with crm.db() as db:
        item = db.scalar(select(m.Outbox).where(m.Outbox.booking_id == bid))
        assert item.status == "pending" and not item.locked_by
        assert db.get(m.Booking, bid).google_event_id == "test-key"
    assert outbox.process_outbox_batch()["sent"] == 1
    assert calls == ["POST", "PATCH"]


def test_calendar_delete_mid_delivery_waits_then_removes_event(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch, "primary")
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    calls = []

    def remove(db, settings, method, path, **kwargs):
        calls.append(method)
        if method == "POST":
            assert crm.api.delete("/api/bookings/" + bid).status_code == 200
            assert outbox.process_outbox_batch()["claimed"] == 0
            return {"id": "remove-me"}
        assert method == "DELETE" and path.endswith("/remove-me")
        return {}

    monkeypatch.setattr(cal, "_calendar_request", remove)
    assert outbox.process_outbox_batch()["sent"] == 0
    assert outbox.process_outbox_batch()["sent"] == 1
    assert calls == ["POST", "DELETE"]
    with crm.db() as db:
        row = db.get(crm.m.Booking, bid)
        assert row.deleted_at and row.google_event_id is None


@pytest.mark.parametrize("channel,report", [(True, False), (False, True), (False, False)])
def test_reporting_checks_channel_and_event_before_build(crm, monkeypatch, channel, report):
    from app.routers import cron

    monkeypatch.setattr(cron, "settings", replace(cron.settings, cron_secret="test-flag"))
    monkeypatch.setattr(cron, "_all_active_owners", lambda _: [SimpleNamespace(telegram_chat_id="101")])
    prepare = Mock()
    monkeypatch.setattr(cron, "_load_owner_summary_batch", prepare)
    with crm.db.begin() as db:
        crm.main._upsert_setting(db, "owner_notification_settings", {"telegramBot": channel, "dailyReport": report})
        result = cron.run_reports_cron(authorization="Bearer test-flag", db=db)
    assert result["reportsSent"] == 0
    prepare.assert_not_called()


def test_calendar_restore_after_confirmed_delete_uses_new_key_only_once(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch, "primary")
    created, deleted = [], []

    def external(db, settings, method, path, *, conn, body=None, **kw):
        if method == "POST":
            assert body["id"] not in deleted
            created.append(body["id"])
            return body
        if method == "DELETE":
            deleted.append(path.rsplit("/", 1)[1])
            return {}
        assert method == "PATCH" and path.endswith(created[-1])
        return body

    monkeypatch.setattr(cal, "_calendar_request", external)
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    assert outbox.process_outbox_batch()["sent"] == 1
    assert crm.api.delete("/api/bookings/" + bid).status_code == 200
    assert outbox.process_outbox_batch()["sent"] == 1 and deleted == created
    with crm.db.begin() as db:
        booking = db.get(crm.m.Booking, bid)
        booking.deleted_at = None
        booking.status = "scheduled"
        first = outbox.enqueue_google_sync(db, bid, "upsert").payload["cycle"]
        assert first
        assert outbox.enqueue_google_sync(db, bid, "upsert").payload["cycle"] == first
    assert outbox.process_outbox_batch()["sent"] == 1
    assert len(set(created)) == 2 and created[-1] not in deleted
    assert crm.api.patch("/api/bookings/" + bid, json={"notes": "Уточнение"}).status_code == 200
    assert outbox.process_outbox_batch()["sent"] == 1 and len(created) == 2


def test_calendar_lost_post_then_edit_and_completion_does_not_leave_event(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch, "primary")
    events = {}

    def external(db, settings, method, path, *, conn, body=None, **kw):
        if method == "POST":
            events[body["id"]] = body
            raise OSError("response lost")
        event_id = path.rsplit("/", 1)[1]
        if method == "GET":
            return events[event_id]
        assert method == "DELETE"
        events.pop(event_id)
        return {}

    monkeypatch.setattr(cal, "_calendar_request", external)
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    assert outbox.process_outbox_batch()["retried"] == 1 and len(events) == 1
    url = "/api/bookings/" + bid
    for patch in ({"notes": "Уточнение"}, {"status": "completed"}, {"notes": "Оплачено"}):
        assert crm.api.patch(url, json=patch).status_code == 200
    assert outbox.process_outbox_batch()["sent"] == 1
    assert not events


def test_calendar_extras_only_edit_the_original_event(crm, monkeypatch):
    from app import outbox

    cal = configured_calendars(crm, monkeypatch)
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    assert outbox.process_outbox_batch()["claimed"] == 0
    with crm.db() as db:
        item = db.scalar(select(crm.m.Outbox).where(crm.m.Outbox.booking_id == bid))
        assert not item.attempts and item.status == "pending"
    configured_calendars(crm, monkeypatch, "primary")
    edits = []

    def external(db, settings, method, path, *, conn, body=None, **kw):
        if edits:
            assert method == "PATCH" and path.endswith("/calendar-item")
        else:
            assert method == "POST"
        edits.append(datetime.fromisoformat(body["end"]["dateTime"]).strftime("%H:%M"))
        return {"id": "calendar-item"}

    monkeypatch.setattr(cal, "_calendar_request", external)
    assert outbox.process_outbox_batch()["sent"] == 1
    url = f"/api/bookings/{bid}/additional-services"
    data = post(crm, url, {
        "name": "Уборка", "duration": 30, "price": 300,
        "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
    })
    assert outbox.process_outbox_batch()["sent"] == 1
    extra = f"{url}/{data['additionalServices'][0]['id']}"
    updated = crm.api.patch(extra, json={"duration": 15})
    assert updated.status_code == 200 and updated.json()["duration"] == 75
    assert outbox.process_outbox_batch()["sent"] == 1
    assert crm.api.delete(extra).status_code == 200
    assert outbox.process_outbox_batch()["sent"] == 1
    assert edits == ["13:00", "13:30", "13:15", "13:00"]


def test_google_timeout_cannot_stop_next_wakeup(crm, monkeypatch):
    from app import vercel_jobs as jobs

    cal = configured_calendars(crm, monkeypatch, "primary")
    planned = []
    stamp = datetime(2030, 1, 13, 17, tzinfo=UTC)
    _clock(crm, monkeypatch, stamp)
    monkeypatch.setattr(jobs, "enabled", lambda: True)
    monkeypatch.setattr(jobs, "publish", lambda at, until: planned.append(at))
    monkeypatch.setattr(cal, "pull_calendar_changes", Mock(side_effect=TimeoutError("timeout")))
    with pytest.raises(TimeoutError):
        jobs.handle_wakeup({"at": int(stamp.timestamp()), "until": int(stamp.timestamp()) + 600})
    assert planned == [int(stamp.timestamp()) + 300]


def test_hobby_coalesces_google_pulls_and_reports_publish_failure(crm, monkeypatch):
    from app import vercel_jobs as jobs

    cal = configured_calendars(crm, monkeypatch, "primary")
    stamp = datetime(2030, 1, 13, 17, tzinfo=UTC)
    _clock(crm, monkeypatch, stamp)
    monkeypatch.setattr(crm.main, "IS_SERVERLESS", True)
    monkeypatch.setattr(crm.main, "settings", replace(crm.main.settings, cron_secret="test"))
    monkeypatch.setattr(jobs, "enabled", lambda: True)
    publish = Mock()
    pull = Mock()
    monkeypatch.setattr(jobs, "publish", publish)
    monkeypatch.setattr(cal, "pull_calendar_changes", pull)
    payload = {"at": int(stamp.timestamp()), "until": int(stamp.timestamp()) + 3600}

    jobs.handle_wakeup(payload)
    _clock(crm, monkeypatch, stamp + timedelta(seconds=42))
    jobs.handle_wakeup(payload)
    assert pull.call_count == 1
    assert [call.args[0] for call in publish.call_args_list] == [payload["at"] + 300] * 2
    _clock(crm, monkeypatch, stamp + timedelta(minutes=5))
    jobs.handle_wakeup(payload)
    assert pull.call_count == 2

    publish.side_effect = TimeoutError("sensitive exception text")
    jobs.wake_after_write()
    response = crm.api.get("/api/owner/delivery-status")
    assert response.status_code == 200 and "sensitive" not in response.text
    data = response.json()
    assert data["scheduledJobsConfigured"] and data["delayedJobsEnabled"]
    assert data["lastQueueCheck"].startswith("2030-01-13T17:05") and data["lastQueueError"]


def test_webhook_acknowledges_only_persisted_updates_and_retries_original(crm, monkeypatch):
    from app import polling, vercel_jobs

    settings = replace(crm.main.settings, telegram_bot_token="123:test", telegram_delivery_mode="webhook")
    monkeypatch.setattr(crm.main, "settings", settings)
    monkeypatch.setattr(crm.main, "telegram_webhook_secret", lambda: "secret")
    handler = Mock(side_effect=[OSError("interrupted"), None])
    monkeypatch.setattr(crm.main, "process_telegram_update", handler)
    wake = Mock()
    monkeypatch.setattr(crm.main, "wake_after_write", wake)
    now = datetime(2030, 1, 15, 11, tzinfo=UTC)
    monkeypatch.setattr(polling, "utc_now", lambda: now)
    payload = {"update_id": 901, "message": {"text": "first"}}
    headers = {"X-Telegram-Bot-Api-Secret-Token": "secret"}
    path = settings.telegram_webhook_path
    assert crm.api.post(path, headers=headers, json={"update_id": False}).status_code == 422
    assert crm.api.post(path, headers=headers, json=payload).status_code == 200
    wake.assert_called_once()
    assert crm.api.get("/api/owner/delivery-status").json()["telegramUpdatesPending"] == 1
    with crm.db() as db:
        row = db.get(crm.m.PollingUpdate, "123:901")
        assert row.status == "pending" and row.payload == payload
        assert polling.next_webhook_retry(db, settings) == now + polling.RETRY_AFTER
        assert polling.next_webhook_retry(db, replace(settings, telegram_bot_token="999:other")) is None
        check = vercel_jobs.next_wakeup(db, now, google=False, telegram=True)
        assert check == int((now + polling.RETRY_AFTER).timestamp())
    assert polling.retry_webhooks() == 0

    now += polling.RETRY_AFTER
    assert polling.retry_webhooks() == 1
    handler.assert_called_with(payload)
    assert crm.api.post(path, headers=headers, json=payload).status_code == 200
    assert handler.call_count == 2
    with crm.db() as db:
        row = db.get(crm.m.PollingUpdate, "123:901")
        assert row.status == "done" and row.attempts == 2 and row.payload is None
        assert polling.next_webhook_retry(db, settings) is None
    assert crm.api.get("/api/owner/delivery-status").json()["telegramUpdatesPending"] == 0


def test_incoming_lease_protects_reset_and_recovers_after_interruption(crm, monkeypatch):
    from app import polling

    settings = replace(crm.main.settings, telegram_bot_token="123:test", telegram_delivery_mode="webhook")
    monkeypatch.setattr(crm.main, "settings", settings)
    event = {"update_id": 902, "message": {"text": "test"}}
    now = datetime(2030, 1, 15, 11, tzinfo=UTC)
    monkeypatch.setattr(polling, "utc_now", lambda: now)
    monkeypatch.setattr(crm.m, "utc_now", lambda: now)
    handler = Mock()
    monkeypatch.setattr(crm.main, "process_telegram_update", handler)
    with crm.db.begin() as db:
        db.add(crm.m.PollingUpdate(id="123:902", lease="interrupted", status="pending", updated_at=now, payload=event))
    with crm.db() as db:
        with pytest.raises(crm.main.HTTPException) as exc:
            crm.main._perform_owner_database_reset(db)
        assert exc.value.status_code == 409
        db.rollback()
        assert polling.next_webhook_retry(db, settings) == now + polling.LEASE
    assert not polling.process_once("123", event, handler)
    assert polling.retry_webhooks() == 0
    now += polling.LEASE
    assert polling.retry_webhooks() == 1
    handler.assert_called_once_with(event)
    assert polling.retry_webhooks() == 0


@pytest.mark.parametrize("change", ["details", "cancel", "chat", "optout", "worker_removed"])
def test_queued_reminder_checks_latest_visit_and_recipient(crm, monkeypatch, change):
    from app import outbox

    bid = _reminder(crm)
    worker = {"workerId": "w1", "workerName": "Иван", "percent": 30}
    assert crm.api.patch(f"/api/bookings/{bid}", json={"workers": [worker]}).status_code == 200
    with crm.db.begin() as db:
        db.get(crm.m.StaffUser, "w1").telegram_chat_id = "4567"
        crm.main._upsert_setting(db, "worker_notification_settings", {"w1": {"reminders": True}})
    when = datetime(2030, 1, 14, 7, tzinfo=UTC)
    _clock(crm, monkeypatch, when)
    send = Mock()
    transport(monkeypatch, crm, send)
    with crm.db() as db:
        result = crm.main._run_reminders(db, automatic=True, deliver_now=False)
        assert result.telegramQueued == 2
    with crm.db.begin() as db:
        jobs = tuple(r.id for r in db.scalars(select(crm.m.Outbox)) if r.payload.get("reminder"))
        booking = db.get(crm.m.Booking, bid)
        if change == "details":
            booking.box = "Бокс 2"
            booking.service = "Уточнённая услуга"
        elif change == "cancel":
            booking.status = "cancelled"
        elif change == "chat":
            db.get(crm.m.Client, "one").telegram_id = "000"
        elif change == "optout":
            crm.main._upsert_setting(db, "owner_notification_settings", {"telegramBot": False})
        else:
            db.delete(booking.worker_links[0])
    stats = outbox.process_outbox_batch(tg_ids=jobs)
    recipients = {call.args[0] for call in send.call_args_list}
    assert recipients == {
        "details": {"1234", "4567"}, "cancel": set(), "chat": {"4567"},
        "optout": set(), "worker_removed": {"1234"},
    }[change]
    assert stats["sent"] == len(recipients) == send.call_count
    assert stats["gone"] == 2 - len(recipients)
    if change == "details":
        assert all("Бокс 2" in c.args[1] and "Уточнённая услуга" in c.args[1] for c in send.call_args_list)
        with crm.db() as db:
            assert crm.main._run_reminders(db, automatic=True, deliver_now=False).telegramQueued == 0


def test_polling_entrypoint_prepares_database_without_web_server(crm, monkeypatch):
    import bot

    # Бот может запуститься первым после обновления существующей базы.
    table = crm.m.PollingUpdate.__tablename__
    with crm.engine.begin() as conn:
        conn.exec_driver_sql(f"DROP TABLE {table}")
        conn.execute(crm.m.SchemaMigration.__table__.delete().where(
            crm.m.SchemaMigration.version == "2026-12-29-polling-updates-013"
        ))
    monkeypatch.setattr(crm.main, "_database_ready", False)
    monkeypatch.delenv("CRM_POLLING_INSTANCE", raising=False)
    seen = []

    def offline():
        from app.polling import process_once
        assert process_once("9", {"update_id": 88}, seen.append)

    monkeypatch.setattr(bot, "run_polling", offline)
    bot._run_as_script()
    assert seen == [{"update_id": 88}]
    with crm.db() as db:
        assert db.get(crm.m.PollingUpdate, "9:88").status == "done"
        assert db.get(crm.m.Client, "one").phone == "+79990000001"


def _calendar_item(key, hour="13"):
    return {
        "id": key, "summary": "Мойка из календаря", "description": "Телефон: 79990000001",
        "start": {"dateTime": f"2030-01-19T{hour}:00:00+03:00"},
        "end": {"dateTime": f"2030-01-19T{hour}:30:00+03:00"},
    }


def _pull_incoming(crm, monkeypatch, cal, **pages):
    def events(db, settings, method, path, *, conn, **kw):
        assert method == "GET" and path.endswith("/events")
        return {"items": pages.get(conn["id"], [])}

    monkeypatch.setattr(cal, "_calendar_request", events)
    with crm.db.begin() as db:
        stats = cal.pull_calendar_changes(db, crm.main.settings)
        assert stats["ok"], stats
        return stats


def test_second_calendar_import_updates_and_cancels_only_its_own_event(crm, monkeypatch):
    cal = configured_calendars(crm, monkeypatch, "primary", "second")
    m = crm.m
    # Идентификаторы событий уникальны внутри календаря, не между календарями.
    first, second = _calendar_item("same", "10"), _calendar_item("same", "14")
    stats = _pull_incoming(crm, monkeypatch, cal, primary=[first], second=[second, second])
    assert stats["created"] == 2
    with crm.db() as db:
        rows = list(db.scalars(select(m.Booking).order_by(m.Booking.time)))
        assert [r.time for r in rows] == ["10:00", "14:00"]
        a, b = rows
        assert a.google_event_id == "same" and a.google_event_ids == {"primary": "same"}
        assert b.google_event_id is None and b.google_event_ids == {"second": "same"}
        ids = a.id, b.id
    stats = _pull_incoming(crm, monkeypatch, cal, second=[_calendar_item("same", "16")])
    assert stats["created"] == 0 and stats["updated"] == 1
    stats = _pull_incoming(crm, monkeypatch, cal, second=[{"id": "same", "status": "cancelled"}])
    assert stats["cancelled"] == 1
    with crm.db() as db:
        a, b = [db.get(m.Booking, key) for key in ids]
        assert a.status == "scheduled" and a.time == "10:00"
        assert b.status == "cancelled" and b.time == "16:00"


def test_second_calendar_finds_old_booking_and_accepts_only_matching_link(crm, monkeypatch):
    m = crm.m
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    cal = configured_calendars(crm, monkeypatch, "primary", "second")
    with crm.db.begin() as db:
        row = db.get(m.Booking, bid)
        row.google_event_id = "one"
        row.google_event_ids = {"primary": "one", "second": "two"}
        row.created_at = datetime(2010, 1, 1, tzinfo=UTC)
        db.add_all(m.Booking(
            id=f"newer-{i}", client_id="two", client_name="Другой", client_phone="",
            service="Мойка", service_id="", date="01.01.2030", time="09:00", duration=30,
            price=100, status="completed", box="", payment_type="cash",
            google_event_id=f"a{i}", google_event_ids={"primary": f"a{i}", "second": f"b{i}"},
        ) for i in range(510))
    linked = {"extendedProperties": {"private": {"crmBookingId": bid}}}
    stats = _pull_incoming(crm, monkeypatch, cal, second=[
        _calendar_item("two", "15") | linked,
        _calendar_item("one", "16") | linked,
    ])
    assert stats["created"] == 0 and stats["updated"] == 1
    with crm.db() as db:
        assert db.get(m.Booking, bid).time == "15:00"
    stats = _pull_incoming(crm, monkeypatch, cal, second=[{"id": "two", "status": "cancelled"}])
    assert stats["cancelled"] == 1
    with crm.db() as db:
        assert db.get(m.Booking, bid).status == "cancelled"
        assert db.scalar(select(func.count()).select_from(m.Booking)) == 511


def test_calendar_manual_and_scheduled_pull_share_one_import(crm, monkeypatch):
    from threading import Barrier

    cal = configured_calendars(crm, monkeypatch, "primary")
    event = _calendar_item("manual-and-cron") | {"description": "Телефон: 79990000003"}
    response = Barrier(2)

    def external(*args, **kwargs):
        response.wait(timeout=10)
        return {"items": [event]}

    def pull(_):
        with crm.db.begin() as db:
            stats = cal.pull_calendar_changes(db, crm.main.settings)
            assert stats["ok"], stats
            return stats["created"]

    monkeypatch.setattr(cal, "_calendar_request", external)
    assert sorted(concurrent(pull, 1, 2)) == [0, 1]
    with crm.db() as db:
        row = db.scalars(select(crm.m.Booking)).one()
        assert row.google_event_ids == {"primary": event["id"]}
        assert db.scalars(select(crm.m.Client.id).where(crm.m.Client.phone == "79990000003")).one() == row.client_id


def test_daily_cron_extends_earlier_wakeup_with_two_visits(crm, monkeypatch):
    """Задание от ночного обращения не должно поглотить продление от вечернего cron."""
    import sys

    from app import vercel_jobs as jobs
    from app.routers import cron

    _reminder(crm)
    post(crm, "/api/bookings", {**BOOKING, "time": "09:00"})
    monkeypatch.setattr(cron, "settings", replace(cron.settings, cron_secret="local"))
    monkeypatch.setattr(jobs, "enabled", lambda: True)
    tasks = []
    accepted = set()

    class Duplicate(Exception):
        pass

    class Queue:
        def send(self, topic, payload, *, idempotency_key, delay, retention):
            assert topic == jobs.TOPIC and 0 <= delay < retention
            if idempotency_key in accepted:
                raise Duplicate
            accepted.add(idempotency_key)
            tasks.append(payload)

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return stamp.astimezone(tz)

    monkeypatch.setitem(sys.modules, "vercel.queue.sync", SimpleNamespace(
        QueueClient=lambda **kwargs: Queue(), DuplicateIdempotencyKeyError=Duplicate,
    ))
    monkeypatch.setattr(jobs, "datetime", Clock)
    start = datetime(2030, 1, 13, tzinfo=UTC)
    for hour, minute in [(2, 30), (7, 45), (8, 59), (17, 58)]:
        stamp = start + timedelta(hours=hour, minutes=minute)
        _clock(crm, monkeypatch, stamp)
        if hour == 17:
            with crm.db() as db:
                cron.run_reminders_cron(authorization="Bearer local", db=db)
        else:
            jobs.wake_after_write()
        checks = [task for task in tasks if task["at"] < (stamp + timedelta(minutes=2)).timestamp()]
        assert len(checks) == 1
        check = checks[0]
        tasks.remove(check)
        stamp = datetime.fromtimestamp(check["at"], UTC)
        _clock(crm, monkeypatch, stamp)
        jobs.handle_wakeup(check)

    # Первая проверка в 04:00 UTC покрывается даже старым заданием до 04:30.
    # Вторая в 07:00 должна пройти без трафика до следующего cron в 07:45.
    for hour in (4, 7):
        stamp = start + timedelta(days=1, hours=hour)
        _clock(crm, monkeypatch, stamp)
        due = [task for task in tasks if task["at"] == stamp.timestamp()]
        assert due, f"Нет продолжения цепочки к {hour:02d}:00 UTC"
        for task in due:
            tasks.remove(task)
            jobs.handle_wakeup(task)
        with crm.db() as db:
            assert db.scalar(select(func.count(crm.m.Notification.id)).where(
                crm.m.Notification.message.like("Напоминание о записи%"),
            )) == (1 if hour == 4 else 2)
