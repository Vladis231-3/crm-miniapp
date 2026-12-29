"""Доставка по сроку на Vercel Hobby. Внешняя очередь получает только метки UTC.

Суточные cron служат страховкой. После записи будим обработчик один раз,
далее планируем только ближайший срок. Источник данных и повторов — SQL.
"""

from __future__ import annotations

import logging
import math
import os
from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError

from .models import Booking, Outbox
from .outbox import (
    KIND_GOOGLE_DELETE,
    KIND_GOOGLE_UPSERT,
    KIND_TG_MESSAGE,
    STATUS_PENDING,
)
from .reminder_jobs import ELIGIBLE, locked_state, reminder_timing

logger = logging.getLogger(__name__)
HORIZON = 26 * 3600
# Начало суток для объединения задач совпадает с часовым окном cron/reminders.
# Даже если первая цепочка началась ровно в 17:00, она перекроет следующее окно.
REMINDERS_CRON_HOUR_UTC = 17
TOPIC = "crm-dispatch"
STATUS_KEY = "vercel_dispatch_status"
CALENDAR_INTERVAL = timedelta(minutes=5)


def enabled() -> bool:
    return (
        os.getenv("VERCEL") == "1"
        and os.getenv("VERCEL_ENV") == "production"
        and os.getenv("CRM_DELAYED_JOBS", "1").lower() not in {"0", "false", "off"}
    )


def publish(at: int, until: int) -> None:
    from vercel.queue.sync import DuplicateIdempotencyKeyError, QueueClient

    # Одна проверка обрабатывает сразу все подошедшие задания этой минуты.
    due = math.ceil(at / 60) * 60
    delay = max(0, math.ceil(due - datetime.now(UTC).timestamp()))
    # По дате окончания две цепочки с разным сроком могли получить общий
    # ключ. Тогда ранняя проверка подавляла продление от вечернего cron и
    # оставляла утренние визиты без задания. Новое окно продлевает очередь.
    window = (until - HORIZON - REMINDERS_CRON_HOUR_UTC * 3600) // 86400
    try:
        QueueClient(timeout=3).send(
            TOPIC, {"at": due, "until": until},
            delay=delay, retention=delay + 3600, idempotency_key=f"crm-{due}-{window}",
        )
    except DuplicateIdempotencyKeyError:
        pass


def _record_publish_error() -> None:
    try:
        from .database import SessionLocal

        with SessionLocal.begin() as db:
            state = locked_state(db, STATUS_KEY)
            state.value = {**state.mapping, "lastError": datetime.now(UTC).isoformat()}
    except (SQLAlchemyError, TypeError, ValueError):
        logger.warning("Не удалось записать время сбоя планировщика")


def wake_after_write() -> None:
    """Вызывается только после commit. Сбой платформы не отменяет запись."""
    if not enabled():
        return
    now = int(datetime.now(UTC).timestamp())
    try:
        publish(now + 15, now + HORIZON)
    except Exception as exc:  # noqa: BLE001 — сбои SDK после commit не должны вызывать повторную запись
        logger.warning("Не удалось запланировать проверку Vercel Queues (%s)", type(exc).__name__)
        _record_publish_error()


def next_wakeup(
    db, now: datetime, *, google: bool, telegram: bool, next_google: datetime | None = None,
) -> int | None:
    from .main import _get_booking_reminder_hours, _parse_booking_datetime, _setting

    current = now.astimezone(UTC)
    candidates: list[datetime] = []
    kinds = []
    if google:
        candidates.append(next_google or current + CALENDAR_INTERVAL)
        kinds.extend([KIND_GOOGLE_UPSERT, KIND_GOOGLE_DELETE])
    if telegram:
        from .main import settings
        from .polling import next_webhook_retry

        kinds.append(KIND_TG_MESSAGE)
        retry = next_webhook_retry(db, settings)
        if retry:
            candidates.append(max(current + timedelta(seconds=20), retry))
    if kinds:
        upcoming = db.scalar(select(func.min(func.coalesce(Outbox.next_retry_at, Outbox.created_at))).where(
            Outbox.status == STATUS_PENDING, Outbox.kind.in_(kinds),
        ))
        if upcoming:
            stamp = upcoming if upcoming.tzinfo else upcoming.replace(tzinfo=UTC)
            candidates.append(max(current + timedelta(seconds=20), stamp))
    prefs = _setting(db, "owner_notification_settings", {})
    if prefs.get("bookingReminders", True):
        hours = _get_booking_reminder_hours(prefs)
        for day, slot in db.execute(
            select(Booking.date, Booking.time).where(
                Booking.status.in_(ELIGIBLE), Booking.deleted_at.is_(None),
            ).distinct()
        ):
            visit = _parse_booking_datetime(day, slot)
            if visit:
                planned, _ = reminder_timing(visit, now, hours)
                if planned > current:
                    candidates.append(planned)
    return int(min(candidates).timestamp()) if candidates else None


def handle_wakeup(payload: dict[str, int]) -> None:
    if not enabled():
        return
    from . import main
    from .database import SessionLocal
    from .google_calendar import can_sync, pull_calendar_changes
    from .outbox import process_outbox_batch
    from .polling import retry_webhooks

    # Задача получает новое состояние из БД. Никаких телефонов, chat_id,
    # внешних ключей или текста сообщений во внешней очереди.
    main.ensure_database_ready()
    checked = main._business_now()
    with SessionLocal() as db:
        main._run_reminders(db, automatic=True, deliver_now=False)
    process_outbox_batch(limit=5)
    retry_webhooks()
    # При нескольких записях и повторах очереди может прийти несколько
    # пробуждений подряд. Они делят одну отметку последнего запроса к Google.
    current = checked.astimezone(UTC)
    with SessionLocal.begin() as db:
        state = locked_state(db, STATUS_KEY)
        google = can_sync(main.settings, db)
        last = main._parse_state_datetime(state.mapping.get("lastGoogleAttempt"))
        pull_now = google and (not last or last + CALENDAR_INTERVAL <= current)
        if pull_now:
            last = current
        state.value = {
            **state.mapping, "lastCheck": current.isoformat(),
            "lastGoogleAttempt": last.isoformat() if last else None,
        }
        check = next_wakeup(
            db, checked, google=google, telegram=bool(main.settings.telegram_bot_token),
            next_google=last + CALENDAR_INTERVAL if last else None,
        )
    # Ограничиваем срок жизни цепочки от старого деплоя. Дневной cron
    # подхватит следующие сроки, в том числе при длительном простое.
    if check and check <= payload["until"]:
        try:
            publish(check, payload["until"])
        except Exception:
            _record_publish_error()
            raise
    if pull_now:
        # Планируем до обращения к внешнему календарю. Его недоступность
        # не должна прерывать напоминания и повторную доставку Telegram.
        with SessionLocal() as db:
            pull_calendar_changes(db, main.settings)
            db.commit()
