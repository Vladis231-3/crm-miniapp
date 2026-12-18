"""Очередь сообщений Telegram и заданий Google Calendar.

- create/update/delete брони кладут задания в той же транзакции;
- повторные правки коалесцируются в одну pending-строку;
- откат бизнес-транзакции убивает и задание (атомарность);
- воркер доставляет (fake), считает попытки, backoff, dead-letter;
- пропавшая бронь (purge) → gone без сети;
- сообщения отправляются сразу после коммита, независимо от Google.
"""

from __future__ import annotations

import json
import os
import sys
import unittest
import urllib.parse
from datetime import UTC, datetime, timedelta
from io import BytesIO
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError
from uuid import uuid4

from fastapi.testclient import TestClient


def reset_app_modules() -> None:
    for name in list(sys.modules):
        if name in {"app", "backend.app", "bot"} or name.startswith(("app.", "backend.app.")):
            del sys.modules[name]


def build_init_data(telegram_id: str) -> str:
    return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})


CONFIGURED = mock.patch(
    "app.google_calendar.is_configured", return_value=True
)


class OutboxDeliveryTests(unittest.TestCase):
    ADMIN_TG_ID = "777071"

    def setUp(self) -> None:
        data_dir = Path(__file__).resolve().parents[1] / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = data_dir / f"test_suite_{uuid4().hex}.sqlite3"
        os.environ["DATABASE_URL"] = f"sqlite:///{self.db_path.as_posix()}"
        os.environ["APP_ENV"] = "development"
        os.environ["APP_SECRET"] = "test-secret"
        os.environ["CRON_SECRET"] = "test-cron-secret"
        os.environ["ALLOW_DEMO_SEED_DATA"] = "true"
        os.environ["RUN_EMBEDDED_BOT"] = "false"
        os.environ["ALLOW_INSECURE_CLIENT_AUTH"] = "true"
        os.environ["TELEGRAM_BOT_TOKEN"] = "123456:test-bot-token"
        os.environ["TELEGRAM_DELIVERY_MODE"] = "polling"
        os.environ["SYNC_TELEGRAM_WEBHOOK"] = "false"
        os.environ["TELEGRAM_WEBHOOK_PATH"] = "/api/telegram/webhook"
        os.environ.pop("WEBAPP_URL", None)
        os.environ.pop("VERCEL", None)
        os.environ.pop("PERMANENT_TELEGRAM_OWNERS", None)
        # T4: drop leaked GOOGLE_* env.
        for _key in ("GOOGLE_CALENDAR_CLIENT_ID", "GOOGLE_CALENDAR_CLIENT_SECRET", "GOOGLE_CALENDAR_REDIRECT_URI", "GOOGLE_CALENDAR_TIMEZONE"):
            os.environ.pop(_key, None)

        self.telegram = self.enterContext(mock.patch("urllib.request.urlopen"))
        self.telegram.return_value.__enter__.return_value.read.return_value = b'{"ok":true,"result":{}}'
        self.restart_app()
        self._set_staff_telegram_ids()
        self.admin_token = build_init_data(self.ADMIN_TG_ID)

    def tearDown(self) -> None:
        self.shutdown_app()
        reset_app_modules()
        if self.db_path.exists():
            try:
                self.db_path.unlink()
            except OSError:
                # Windows/daemon может держать файл (см. Google-тесты) — мусор gitignored.
                pass

    def shutdown_app(self) -> None:
        if hasattr(self, "client_manager"):
            self.client_manager.__exit__(None, None, None)
        try:
            from app.database import engine
        except ModuleNotFoundError:
            return
        engine.dispose()

    def restart_app(self) -> None:
        if hasattr(self, "client_manager"):
            self.shutdown_app()
        reset_app_modules()
        from app.main import app

        self.client_manager = TestClient(app)
        with mock.patch("app.main.start_outbox_worker_if_configured"):
            self.client = self.client_manager.__enter__()

    def _set_staff_telegram_ids(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import StaffUser

        with SessionLocal() as db:
            staff = db.scalars(select(StaffUser)).all()
            for item in staff:
                if item.login == "admin":
                    item.telegram_chat_id = self.ADMIN_TG_ID
            db.commit()

    @staticmethod
    def next_active_date() -> str:
        candidate = datetime.now().astimezone().date()
        for offset in range(1, 8):
            next_date = candidate + timedelta(days=offset)
            if next_date.weekday() != 6:
                return next_date.strftime("%d.%m.%Y")
        raise AssertionError("Unable to find active schedule day")

    def make_booking(self, time: str = "10:00") -> dict:
        response = self.client.post(
            "/api/bookings",
            headers={"Authorization": self.admin_token},
            json={
                "clientId": "",
                "clientName": "Outbox Client",
                "clientPhone": "+7 (999) 333-44-55",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": self.next_active_date(),
                "time": time,
                "duration": 30,
                "price": 1500,
                "status": "scheduled",
                "workers": [],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def outbox_rows(self):
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import Outbox

        with SessionLocal() as db:
            return db.scalars(select(Outbox).order_by(Outbox.created_at)).all()

    def test_create_enqueues_upsert(self) -> None:
        booking = self.make_booking()
        rows = [
            row for row in self.outbox_rows() if row.kind == "google_upsert"
        ]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].status, "pending")
        self.assertEqual(rows[0].booking_id, booking["id"])
        self.assertEqual(rows[0].op_key, f"google:{booking['id']}:upsert")

    def test_delete_enqueues_delete(self) -> None:
        booking = self.make_booking()
        response = self.client.delete(
            f"/api/bookings/{booking['id']}",
            headers={"Authorization": self.admin_token},
        )
        self.assertEqual(response.status_code, 200, response.text)
        kinds = sorted(
            row.kind for row in self.outbox_rows() if row.kind.startswith("google_")
        )
        self.assertEqual(kinds, ["google_delete", "google_upsert"])

    def test_update_coalesces_single_row(self) -> None:
        booking = self.make_booking()
        for note in ("правка 1", "правка 2"):
            response = self.client.patch(
                f"/api/bookings/{booking['id']}",
                headers={"Authorization": self.admin_token},
                json={"notes": note},
            )
            self.assertEqual(response.status_code, 200, response.text)
        rows = [
            row for row in self.outbox_rows() if row.kind == "google_upsert"
        ]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].status, "pending")

    def test_rollback_kills_outbox_row(self) -> None:
        # Атомарность: задание живёт и умирает вместе с бизнес-транзакцией.
        from sqlalchemy import func, select

        from app.database import SessionLocal
        from app.models import Outbox
        from app.outbox import enqueue_google_sync

        booking = self.make_booking()
        with SessionLocal() as db:
            before = (
                db.scalar(select(func.count()).select_from(Outbox)) or 0
            )
            enqueue_google_sync(db, booking["id"], "upsert")
            db.rollback()
            after = db.scalar(select(func.count()).select_from(Outbox)) or 0
        self.assertEqual(before, after)

    def test_delivery_marks_sent(self) -> None:
        from app.outbox import process_outbox_batch

        booking = self.make_booking()
        seen: list[str] = []

        def fake_deliver(db, settings, row) -> bool:
            if row.kind == "google_upsert":
                seen.append(row.booking_id or "")
            return True

        with CONFIGURED:
            stats = process_outbox_batch(deliver=fake_deliver)
        self.assertEqual(seen, [booking["id"]])
        rows = self.outbox_rows()
        google = [row for row in rows if row.kind == "google_upsert"]
        self.assertEqual(len(google), 1)
        self.assertEqual(google[0].status, "sent")
        self.assertEqual(google[0].attempts, 1)
        self.assertGreaterEqual(stats["sent"], 1)

    def test_retry_then_sent(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import Outbox
        from app.outbox import process_outbox_batch

        self.make_booking()
        calls: list[int] = []

        def flaky(db, settings, row) -> bool:
            if row.kind != "google_upsert":
                return True
            calls.append(1)
            return len(calls) >= 3

        def reset_retry() -> None:
            from app.models import utc_now

            with SessionLocal() as db:
                row = db.scalar(
                    select(Outbox).where(Outbox.kind == "google_upsert").limit(1)
                )
                assert row is not None
                row.next_retry_at = utc_now()
                db.commit()

        with CONFIGURED:
            first = process_outbox_batch(deliver=flaky)
            self.assertEqual(first["retried"], 1)
            reset_retry()
            second = process_outbox_batch(deliver=flaky)
            self.assertEqual(second["retried"], 1)
            reset_retry()
            third = process_outbox_batch(deliver=flaky)
            self.assertGreaterEqual(third["sent"], 1)
        rows = [
            row for row in self.outbox_rows() if row.kind == "google_upsert"
        ]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].status, "sent")
        self.assertEqual(rows[0].attempts, 3)

    def test_missing_booking_goes_gone_without_network(self) -> None:
        # Реальный deliver-путь: booking нет → gone до какого-либо Google-вызова.
        from app.database import SessionLocal
        from app.models import Outbox, utc_now
        from app.outbox import process_outbox_batch

        with SessionLocal() as db:
            db.add(
                Outbox(
                    id=f"ob-{uuid4()}",
                    op_key="google:no-such-booking:upsert",
                    kind="google_upsert",
                    booking_id="no-such-booking",
                    payload={"action": "upsert"},
                    status="pending",
                    attempts=0,
                    next_retry_at=utc_now(),
                    created_at=utc_now(),
                )
            )
            db.commit()
        with CONFIGURED:
            stats = process_outbox_batch()
        self.assertEqual(
            stats, {"claimed": 1, "sent": 0, "retried": 0, "gone": 1, "failed": 0}
        )
        rows = self.outbox_rows()
        self.assertEqual(rows[0].status, "gone")

    def test_dead_letter_after_max_attempts(self) -> None:
        from app.database import SessionLocal
        from app.models import Outbox, utc_now
        from app.outbox import MAX_ATTEMPTS, process_outbox_batch

        self.make_booking()

        def always_fail(db, settings, row) -> bool:
            raise RuntimeError("google down")

        with SessionLocal() as db:
            from sqlalchemy import select

            row = db.scalar(
                select(Outbox).where(Outbox.kind == "google_upsert").limit(1)
            )
            assert row is not None
            row.attempts = MAX_ATTEMPTS - 1
            row.next_retry_at = utc_now()
            db.commit()
        with CONFIGURED:
            stats = process_outbox_batch(deliver=always_fail)
        self.assertGreaterEqual(stats["failed"], 1)
        rows = [
            row for row in self.outbox_rows() if row.kind == "google_upsert"
        ]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].status, "failed")
        self.assertEqual(rows[0].attempts, MAX_ATTEMPTS)

    def test_worker_thread_not_started_when_unconfigured(self) -> None:
        from app.outbox import start_outbox_worker_if_configured

        with mock.patch.dict(os.environ, TELEGRAM_BOT_TOKEN=""):
            self.assertFalse(start_outbox_worker_if_configured())

    def test_worker_starts_for_telegram_alone_except_on_vercel(self) -> None:
        from app.outbox import start_outbox_worker_if_configured, stop_outbox_worker

        with mock.patch.dict(os.environ, VERCEL="1"):
            self.assertFalse(start_outbox_worker_if_configured())
        try:
            self.assertTrue(start_outbox_worker_if_configured())
            self.assertFalse(start_outbox_worker_if_configured())
        finally:
            stop_outbox_worker()

    def test_booking_create_enqueues_tg_messages(self) -> None:
        # персоналу с chat_id — строки, остальным — пропуск как раньше.
        # admin уже привязан setUp'ом (777071), owner привязываем здесь.
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import Outbox, StaffUser

        with SessionLocal() as db:
            owner = db.scalar(select(StaffUser).where(StaffUser.login == "owner"))
            if owner is not None:
                owner.telegram_chat_id = "555124"
            db.commit()
        with mock.patch("app.main._deliver_booking_messages"):
            self.make_booking()
        with SessionLocal() as db:
            rows = db.scalars(select(Outbox).where(Outbox.kind == "tg_message")).all()
            chats = sorted((row.payload or {}).get("chat_id", "") for row in rows)
            pending = [row for row in rows if row.status == "pending"]
        self.assertGreaterEqual(len(rows), 2)
        self.assertIn(self.ADMIN_TG_ID, chats)
        self.assertIn("555124", chats)
        self.assertEqual(len(pending), len(rows))

    def test_tg_delivery_sends_text(self) -> None:
        from app.outbox import KIND_TG_MESSAGE, process_outbox_batch

        self.test_booking_create_enqueues_tg_messages()
        sent: list[tuple[str, str]] = []

        def fake_deliver(db, settings, row) -> bool:
            if getattr(row, "kind", "") == KIND_TG_MESSAGE:
                payload = row.payload or {}
                sent.append((payload.get("chat_id", ""), payload.get("text", "")))
            return True

        stats = process_outbox_batch(deliver=fake_deliver)
        self.assertGreaterEqual(stats["sent"], 2)
        self.assertTrue(all(chat and text for chat, text in sent))
        self.assertTrue(any("Новая запись" in text for _, text in sent))

    def test_immediate_delivery_only_after_commit_and_only_for_this_booking(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import Booking
        from app.outbox import enqueue_tg_message, process_outbox_batch

        with SessionLocal() as db:
            older = enqueue_tg_message(db, "555123", "Ранее созданное сообщение")
            db.commit()

        def verify_committed(request, **kwargs):
            with SessionLocal() as db:
                self.assertIsNotNone(db.scalar(select(Booking).where(Booking.client_name == "Outbox Client")))
            return self.telegram.return_value

        self.telegram.side_effect = verify_committed
        with mock.patch("app.google_calendar.is_configured", side_effect=AssertionError):
            self.make_booking()
        self.telegram.assert_called_once()
        request = self.telegram.call_args.args[0]
        self.assertTrue(request.full_url.endswith("/sendMessage"))
        payload = json.loads(request.data)
        self.assertEqual(payload["chat_id"], int(self.ADMIN_TG_ID))
        self.assertTrue(payload["text"].startswith("Новая запись\n"))
        rows = [r for r in self.outbox_rows() if r.kind == "tg_message"]
        self.assertEqual([(r.status, r.attempts) for r in rows], [("pending", 0), ("sent", 1)])
        self.assertEqual(rows[0].id, older.id)
        self.assertEqual(process_outbox_batch(tg_ids=(rows[1].id,))["claimed"], 0)
        self.telegram.assert_called_once()

    def test_rollback_does_not_schedule_delivery(self) -> None:
        from fastapi import BackgroundTasks

        from app.database import SessionLocal
        from app.main import _commit_booking_notifications, tg_notify

        tasks = BackgroundTasks()
        with SessionLocal() as db:
            tg_notify(db, self.ADMIN_TG_ID, "Новая запись")
            with (
                mock.patch.object(db, "commit", side_effect=RuntimeError("rollback")),
                self.assertRaises(RuntimeError),
            ):
                _commit_booking_notifications(db, tasks)
            db.rollback()
        self.assertEqual(tasks.tasks, [])
        self.telegram.assert_not_called()
        self.assertEqual(self.outbox_rows(), [])

    def test_fresh_message_ahead_of_calendar_backlog_and_telegram_retries(self) -> None:
        from app.database import SessionLocal
        from app.outbox import (
            enqueue_google_sync,
            enqueue_tg_message,
            process_outbox_batch,
        )

        with SessionLocal() as db:
            enqueue_google_sync(db, "old", "upsert")
            retry = enqueue_tg_message(db, "555123", "Повтор")
            retry.attempts = 1
            enqueue_tg_message(db, self.ADMIN_TG_ID, "Новая запись")
            db.commit()
        with CONFIGURED:
            self.assertEqual(process_outbox_batch(limit=1)["sent"], 1)
        self.assertEqual(json.loads(self.telegram.call_args.args[0].data)["text"], "Новая запись")
        self.assertEqual(process_outbox_batch(limit=1)["sent"], 1)
        self.assertEqual(process_outbox_batch(limit=1)["claimed"], 0)
        self.assertEqual(self.telegram.call_count, 2)

    def test_delayed_message_has_original_creation_time_in_moscow(self) -> None:
        from app.database import SessionLocal
        from app.outbox import enqueue_tg_message, process_outbox_batch

        original = "Новая запись\nДата: 01.02.2027 в 10:00"
        with SessionLocal() as db:
            row = enqueue_tg_message(db, self.ADMIN_TG_ID, original)
            row.created_at = datetime(2025, 1, 1, 22, 30, tzinfo=UTC)
            db.commit()
        self.assertEqual(process_outbox_batch()["sent"], 1)
        text = json.loads(self.telegram.call_args.args[0].data)["text"]
        self.assertIn("с задержкой", text)
        self.assertIn("02.01.2025 в 01:30 МСК", text)
        self.assertTrue(text.endswith(original))
        self.assertEqual(self.outbox_rows()[0].payload["text"], original)

    def test_serverless_sends_current_first_then_only_due_backlog(self) -> None:
        from app.database import SessionLocal
        from app.models import utc_now
        from app.outbox import enqueue_tg_message

        with SessionLocal() as db:
            for index in range(5):
                row = enqueue_tg_message(db, self.ADMIN_TG_ID, f"Повтор {index}")
                row.attempts = 1
                row.created_at = utc_now() - timedelta(days=2)
            later = enqueue_tg_message(db, self.ADMIN_TG_ID, "Отложено")
            later.created_at = utc_now() - timedelta(days=4)
            later.next_retry_at = utc_now() + timedelta(hours=1)
            enqueue_tg_message(db, self.ADMIN_TG_ID, "Параллельная запись")
            db.commit()
        with mock.patch("app.main.IS_SERVERLESS", True), mock.patch("app.main._google_sync_booking"):
            self.make_booking()
        texts = [json.loads(c.args[0].data)["text"] for c in self.telegram.call_args_list]
        self.assertEqual(len(texts), 4)
        self.assertTrue(texts[0].startswith("Новая запись"))
        self.assertTrue(all("с задержкой" in t and "Повтор" in t for t in texts[1:]))

    def test_missing_token_and_active_lease_do_not_spend_attempts(self) -> None:
        from app.database import SessionLocal
        from app.models import utc_now
        from app.outbox import enqueue_tg_message, process_outbox_batch

        with SessionLocal() as db:
            ready = enqueue_tg_message(db, self.ADMIN_TG_ID, "Сообщение")
            busy = enqueue_tg_message(db, self.ADMIN_TG_ID, "Уже отправляется")
            busy.locked_by = "another worker"
            busy.locked_until = utc_now() + timedelta(minutes=5)
            db.commit()
        with mock.patch.dict(os.environ, TELEGRAM_BOT_TOKEN=""):
            self.assertEqual(process_outbox_batch()["claimed"], 0)
        self.assertEqual(process_outbox_batch(tg_ids=(busy.id,))["claimed"], 0)
        self.telegram.assert_not_called()
        self.assertEqual(process_outbox_batch(tg_ids=(ready.id,))["sent"], 1)
        self.assertEqual({r.id: r.attempts for r in self.outbox_rows()}, {ready.id: 1, busy.id: 0})

    def test_telegram_failure_retries_without_duplicate_or_losing_booking(self) -> None:
        from app.database import SessionLocal
        from app.models import Booking, Outbox, utc_now
        from app.outbox import process_outbox_batch

        self.telegram.side_effect = HTTPError(
            "https://example.test", 429, "Busy", {}, BytesIO(b'{"parameters":{"retry_after":90}}')
        )
        before = utc_now()
        booking = self.make_booking()
        self.telegram.assert_called_once()
        self.telegram.side_effect = None
        row = next(r for r in self.outbox_rows() if r.kind == "tg_message")
        self.assertEqual((row.status, row.attempts), ("pending", 1))
        self.assertGreaterEqual(row.next_retry_at.replace(tzinfo=UTC), before + timedelta(seconds=90))
        self.assertEqual(process_outbox_batch()["claimed"], 0)
        with SessionLocal() as db:
            self.assertIsNotNone(db.get(Booking, booking["id"]))
            db.get(Outbox, row.id).next_retry_at = utc_now()
            db.commit()
        self.assertEqual(process_outbox_batch()["sent"], 1)
        self.assertEqual(process_outbox_batch()["claimed"], 0)
        self.assertEqual(self.telegram.call_count, 2)

    def test_unknown_chat_does_not_use_up_the_retry_queue(self) -> None:
        self.telegram.side_effect = HTTPError(
            "https://example.test", 400, "Bad Request", {}, BytesIO(b'{"description":"chat not found"}')
        )
        self.make_booking()
        row = next(r for r in self.outbox_rows() if r.kind == "tg_message")
        self.assertEqual((row.status, row.attempts), ("failed", 1))

    def test_assign_only_patch_saves_and_sends_worker_notification(self) -> None:
        from app.database import SessionLocal
        from app.models import StaffUser

        with SessionLocal() as db:
            db.get(StaffUser, "w1").telegram_chat_id = "555123"
            db.commit()
        booking = self.make_booking()
        self.telegram.reset_mock()
        response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers={"Authorization": self.admin_token},
            json={"workers": [{"workerId": "w1", "workerName": "Иван", "percent": 35}], "notifyWorkers": True},
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.telegram.assert_called_once()
        payload = json.loads(self.telegram.call_args.args[0].data)
        self.assertEqual(payload["chat_id"], 555123)
        self.assertIn("Вам назначена запись", payload["text"])

    def test_tg_disabled_sends_directly(self) -> None:
        import os
        from unittest.mock import patch

        from sqlalchemy import func, select

        from app.database import SessionLocal
        from app.models import Outbox, StaffUser

        with SessionLocal() as db:
            owner = db.scalar(select(StaffUser).where(StaffUser.login == "owner"))
            if owner is not None:
                owner.telegram_chat_id = "555124"
            db.commit()
        self.shutdown_app()
        os.environ["OUTBOX_TG_ENABLED"] = "false"
        try:
            self.restart_app()
            self._set_staff_telegram_ids()
            with SessionLocal() as db:
                owner = db.scalar(select(StaffUser).where(StaffUser.login == "owner"))
                if owner is not None:
                    owner.telegram_chat_id = "555124"
                db.commit()
            with patch("app.main._send_telegram_safe") as direct:
                self.make_booking()
                self.assertTrue(direct.called)
            with SessionLocal() as db:
                count = (
                    db.scalar(
                        select(func.count())
                        .select_from(Outbox)
                        .where(Outbox.kind == "tg_message")
                    )
                    or 0
                )
            self.assertEqual(count, 0)
        finally:
            os.environ.pop("OUTBOX_TG_ENABLED", None)

    def test_cron_outbox_guards(self) -> None:
        self.shutdown_app()
        os.environ.pop("CRON_SECRET", None)
        self.restart_app()
        try:
            denied = self.client.get("/api/cron/outbox")
            self.assertEqual(denied.status_code, 503, denied.text)
        finally:
            os.environ["CRON_SECRET"] = "test-cron-secret"
            self.restart_app()
            self._set_staff_telegram_ids()
            self.admin_token = build_init_data(self.ADMIN_TG_ID)

        wrong = self.client.get(
            "/api/cron/outbox", headers={"Authorization": "Bearer wrong"}
        )
        self.assertEqual(wrong.status_code, 401, wrong.text)

        with mock.patch("app.main._deliver_booking_messages"):
            self.make_booking()
        pumped = self.client.get(
            "/api/cron/outbox", headers={"Authorization": "Bearer test-cron-secret"}
        )
        self.assertEqual(pumped.status_code, 200, pumped.text)
        body = pumped.json()
        # Google не настроен. Резервный cron забирает только сообщение.
        self.assertEqual(body["claimed"], 1)
        self.assertEqual(body["sent"], 1)

    def test_serverless_dual_write(self) -> None:
        # T4/Vercel: daemon мёртв — после коммита и строка outbox, и прямой
        # best-effort вызов (мгновенная доставка как раньше).
        from unittest.mock import patch

        self.shutdown_app()
        os.environ["VERCEL"] = "1"
        try:
            self.restart_app()
            self._set_staff_telegram_ids()
            admin_token = build_init_data(self.ADMIN_TG_ID)
            # Мокаем уровень выше: без настроенного Google внутренний sync
            # вышел бы раньше; проверяем сам факт dual-write ветки.
            with patch(
                "app.main._google_sync_booking", return_value=None
            ) as mock_sync:
                booking = self.client.post(
                    "/api/bookings",
                    headers={"Authorization": admin_token},
                    json={
                        "clientId": "",
                        "clientName": "Serverless Client",
                        "clientPhone": "+7 (999) 444-55-66",
                        "service": "Мойка базовая",
                        "serviceId": "s1",
                        "date": self.next_active_date(),
                        "time": "12:00",
                        "duration": 30,
                        "price": 1500,
                        "status": "scheduled",
                        "workers": [],
                        "box": "Бокс 1",
                        "paymentType": "cash",
                        "car": "Lada",
                        "plate": "B222BB",
                    },
                )
                self.assertEqual(booking.status_code, 200, booking.text)
                mock_sync.assert_called_once()
            self.telegram.assert_called_once()
            tg = [r for r in self.outbox_rows() if r.kind == "tg_message"]
            self.assertEqual([r.status for r in tg], ["sent"])
            rows = [
                row for row in self.outbox_rows() if row.kind == "google_upsert"
            ]
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0].status, "pending")
        finally:
            os.environ.pop("VERCEL", None)


if __name__ == "__main__":
    unittest.main()
