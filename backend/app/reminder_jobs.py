"""Планирование напоминаний и проверка актуальности перед отправкой."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import insert_once
from .models import AppSetting, Booking, BookingWorker, Client, StaffUser

ELIGIBLE = {"new", "confirmed", "scheduled"}


def locked_state(db: Session, key: str) -> AppSetting:
    # Несколько процессов cron могут прийти в одну секунду, в том числе
    # до первого создания настройки. INSERT сериализует и писателей SQLite.
    insert_once(db, AppSetting, "key", key=key, value={})
    return db.scalars(
        select(AppSetting).where(AppSetting.key == key).with_for_update().execution_options(populate_existing=True)
    ).one()


def reminder_timing(
    visit: datetime, now: datetime, hours: int,
) -> tuple[datetime, datetime]:
    # Дата и время записи заданы в зоне филиала. Реальное число часов
    # считаем по UTC, в том числе на переходах летнего времени.
    start = visit.replace(tzinfo=now.tzinfo).astimezone(UTC)
    return start - timedelta(hours=hours), start


def current_text(
    db: Session, meta: dict[str, Any], chat: str, now: datetime, original: str,
) -> str | None:
    """Сверяем получателя и время. При обновлении заказа перечитываем текст."""
    from .main import _booking_client_reminder_message, _booking_worker_reminder_message

    owner = db.get(AppSetting, "owner_notification_settings")
    prefs = owner.mapping if owner else {}
    if not prefs.get("telegramBot", True) or not prefs.get("bookingReminders", True):
        return None
    if meta.get("expires") and now >= datetime.fromisoformat(meta["expires"]):
        return None
    booking = db.get(Booking, meta["booking"])
    if booking is None or booking.deleted_at is not None:
        return None
    actor = meta["actor"]
    kind = meta["kind"]
    if kind == "return":
        if booking.status != "completed" or db.scalar(select(Booking.id).where(
            Booking.client_id == actor, Booking.status == "completed",
            Booking.deleted_at.is_(None), Booking.created_at > booking.created_at,
        ).limit(1)):
            return None
    elif (booking.status not in ELIGIBLE or booking.date != meta["date"]
          or booking.time != meta["time"]):
        # Для нового времени будет создано собственное напоминание.
        return None
    if kind == "worker":
        setting = db.get(AppSetting, "worker_notification_settings")
        worker = db.get(StaffUser, actor)
        if not (worker and worker.active and (worker.telegram_chat_id or "").strip() == chat
                and setting and setting.mapping.get(actor, {}).get("reminders", False)):
            return None
        link = db.scalar(select(BookingWorker).where(
            BookingWorker.booking_id == booking.id, BookingWorker.worker_id == actor,
        ))
        return _booking_worker_reminder_message(booking, link.worker_name) if link else None
    client = db.get(Client, actor)
    if not (client and client.deleted_at is None and booking.client_id == actor
            and (client.telegram_id or "").strip() == chat):
        return None
    return original if kind == "return" else _booking_client_reminder_message(booking)
