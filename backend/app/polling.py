"""Общий журнал Telegram для webhook и long polling. Ключ — бот и update_id."""

from __future__ import annotations

import logging
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from sqlalchemy import func, or_, select, update

from .client_archive import restore_telegram
from .database import SessionLocal, insert_once, session_scope
from .models import PollingUpdate, utc_now

log = logging.getLogger(__name__)
MAX_FAILURES = 5
LEASE = timedelta(minutes=5)
RETRY_AFTER = timedelta(seconds=45)


def process_once(bot_id: str, event: dict, handle: Callable[[dict], None]) -> bool:
    """True разрешает сдвинуть offset после commit результата или карантина."""
    # В ключе только числовой id бота, ни токен, ни идентификатор клиента.
    bot_id = bot_id if bot_id.isdecimal() else "local"
    key = f"{bot_id}:{int(event['update_id'])}"
    lease = uuid4().hex
    with session_scope() as db:
        insert_once(db, PollingUpdate, "id", id=key, status="pending")
        row = db.scalars(select(PollingUpdate).where(PollingUpdate.id == key).with_for_update()).one()
        if row.status in {"done", "failed"}:
            return True
        now = utc_now()
        updated = row.updated_at if row.updated_at.tzinfo else row.updated_at.replace(tzinfo=UTC)
        if row.lease and updated + LEASE > now:
            return False
        # До начала обработки сохраняем оригинал. Холодное завершение функции
        # между запросом к Telegram и фиксацией результата не потеряет событие.
        if row.payload is not None:
            event = row.payload
        else:
            row.payload = event
            restore_telegram(db, event)
        row.updated_at = now
        row.lease = lease
        attempts = row.attempts + 1

    # Во время обращения к Telegram не удерживаем транзакцию базы.
    error_type = None
    try:
        handle(event)
    except Exception as exc:  # noqa: BLE001 — ошибка любого обработчика не даёт подтвердить update
        error_type = type(exc).__name__[:120]
        log.warning("Ошибка обработки Telegram update_id=%s, попытка %s (%s)", key, attempts, error_type)
    state = "done" if error_type is None else "failed" if attempts >= MAX_FAILURES else "pending"
    with session_scope() as db:
        result = db.execute(update(PollingUpdate).where(
            PollingUpdate.id == key, PollingUpdate.lease == lease,
        ).values(
            status=state, lease=None, updated_at=utc_now(), attempts=attempts,
            error_type=error_type, payload=None if state == "done" else event,
        ))
        if result.rowcount != 1:
            return False
    if state == "failed":
        log.error("Обновление Telegram %s сохранено для разбора в polling_updates", key)
    return state != "pending"


def _webhook_bot(settings) -> str | None:
    if not settings.telegram_bot_token or settings.telegram_delivery_mode != "webhook":
        return None
    bot_id = settings.telegram_bot_token.partition(":")[0]
    return bot_id if bot_id.isdecimal() else "local"


def _pending(bot_id: str):
    return PollingUpdate.status == "pending", PollingUpdate.id.startswith(bot_id + ":")


def next_webhook_retry(db, settings) -> datetime | None:
    bot_id = _webhook_bot(settings)
    if not bot_id:
        return None
    deadlines = []
    for idle, changed in db.execute(
        select(PollingUpdate.lease.is_(None), func.min(PollingUpdate.updated_at))
        .where(*_pending(bot_id)).group_by(PollingUpdate.lease.is_(None))
    ):
        stamp = changed if changed.tzinfo else changed.replace(tzinfo=UTC)
        deadlines.append(stamp + (RETRY_AFTER if idle else LEASE))
    return min(deadlines) if deadlines else None


def retry_webhooks() -> int:
    """Повторы только для текущего бота. При polling обновления повторит сам Telegram."""
    from .main import process_telegram_update, settings

    bot_id = _webhook_bot(settings)
    if not bot_id:
        return 0
    now = utc_now()
    with SessionLocal() as db:
        events = db.scalars(
            select(PollingUpdate.payload)
            .where(
                *_pending(bot_id),
                or_(
                    PollingUpdate.lease.is_(None) & (PollingUpdate.updated_at <= now - RETRY_AFTER),
                    PollingUpdate.updated_at <= now - LEASE,
                ),
            ).order_by(PollingUpdate.updated_at, PollingUpdate.id).limit(3)
        ).all()
    for event in events:
        if isinstance(event, dict):
            process_once(bot_id, event, process_telegram_update)
    return len(events)
