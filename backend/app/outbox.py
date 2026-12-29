"""Очередь доставки уведомлений в Telegram и синхронизации с Google Calendar.

Проблема: ``_google_sync_booking`` вызывался ПОСЛЕ commit (сеть после фиксации —
рассинхрон при отказе Google) и делал ``db.flush()`` без следующего commit
(``google_event_id`` терялся). Теперь:

- продюсеры (create/update/delete брони) кладут строку ``Outbox`` в ТУ ЖЕ
  транзакцию (коалесцирование по ``op_key = google:{booking_id}:{action}``);
- daemon-воркер ``outbox-worker`` забирает pending пачками (lease через
  ``locked_by/locked_until``), доставляет через ``sync_booking_to_calendar``
  и коммитит ``google_event_id`` вместе со статусом (баг потери закрыт);
- retry с backoff, dead-letter после ``MAX_ATTEMPTS`` (строка остаётся для
  ручного разбора, молчаливой потери нет);
- доставка at-least-once: Google upsert идемпотентен (события ищутся по
  stored ``google_event_ids``), дубли безвредны;
- флаг ``OUTBOX_GOOGLE_ENABLED=false`` возвращает старый прямой вызов
  (мгновенный откат без редеплоя логики);
- serverless обрабатывает первую попытку через ту же очередь после commit.
  Повторы подбирают Vercel Queues и ``GET /api/cron/outbox``.

После коммита брони сразу обрабатываем только её TG-сообщения. Воркер и
cron подбирают пропущенные задания и повторы через тот же механизм блокировки.
"""

from __future__ import annotations

import logging
import os
import time
from collections.abc import Callable
from datetime import UTC, timedelta, timezone
from typing import Any
from uuid import uuid4

logger = logging.getLogger(__name__)

outbox_thread = None

_outbox_stop_event = None


def _get_stop_event():
    import threading

    global _outbox_stop_event

    if _outbox_stop_event is None:
        _outbox_stop_event = threading.Event()
    return _outbox_stop_event


def stop_outbox_worker(*, timeout: float = 10.0) -> None:
    """Кооперативная остановка воркера (lifespan shutdown). No-op если не запущен."""
    global outbox_thread

    event = _outbox_stop_event
    if outbox_thread is None:
        return
    if event is not None:
        event.set()
    outbox_thread.join(timeout=timeout)
    if outbox_thread.is_alive():
        logger.warning("shutdown: outbox-worker не остановился за %ss", timeout)
    outbox_thread = None

KIND_GOOGLE_UPSERT = "google_upsert"
KIND_GOOGLE_DELETE = "google_delete"
KIND_TG_MESSAGE = "tg_message"

STATUS_PENDING = "pending"
STATUS_SENT = "sent"
STATUS_FAILED = "failed"
STATUS_GONE = "gone"

MAX_ATTEMPTS = 25
# Backoff по номеру попытки (индекс = attempts после инкремента).
BACKOFF_SECONDS = (30, 300, 1800, 7200)
CLAIM_TTL_SECONDS = 300
BATCH_LIMIT = 20
TG_DELAY_NOTICE_AFTER = timedelta(minutes=5)
MOSCOW = timezone(timedelta(hours=3))


def google_op_key(booking_id: str, action: str) -> str:
    return f"google:{booking_id}:{action}"


def enqueue_google_sync(db, booking_id: str, action: str):
    """Одно актуальное действие на запись, в транзакции изменения записи."""
    from sqlalchemy import select

    from .database import insert_once
    from .google_calendar import SYNCED_STATUSES
    from .models import Booking, Outbox, utc_now

    if action not in {"upsert", "delete"}:
        raise ValueError("Invalid calendar action")
    db.flush()
    booking = db.get(Booking, booking_id)
    if booking is not None and (booking.deleted_at is not None or booking.status not in SYNCED_STATUSES):
        # Завершение и отмена тоже снимают событие с календаря. Для них
        # нужны те же гарантии, что и при явном удалении заказа.
        action = "delete"
    now = utc_now()
    op_key = google_op_key(booking_id, action)
    kind = KIND_GOOGLE_DELETE if action == "delete" else KIND_GOOGLE_UPSERT
    insert_once(db, Outbox, "op_key",
        id=f"ob-{uuid4()}", op_key=op_key, kind=kind, booking_id=booking_id,
        payload={}, status=STATUS_PENDING, next_retry_at=now, created_at=now,
    )
    rows = db.scalars(select(Outbox).where(
        Outbox.op_key.in_([google_op_key(booking_id, k) for k in ("delete", "upsert")])
    ).order_by(Outbox.op_key).with_for_update().execution_options(populate_existing=True)).all()
    row = next(item for item in rows if item.op_key == op_key)
    other = next((item for item in rows if item.op_key != op_key), None)
    opposite = (other.payload or {}) if other is not None else {}
    opposite_status = other.status if other is not None else None
    if other is not None and opposite_status == STATUS_PENDING:
        # Не отбираем lease посреди запроса к Google. Следующий обработчик
        # дождётся результата и сможет убрать созданное событие.
        other.status = STATUS_GONE
        other.last_error = "superseded"
    previous = row.payload or {}
    cycle = previous.get("cycle", "")
    payload: dict[str, Any] = {"action": action, "version": uuid4().hex}
    if action == "delete":
        # Если подтверждение POST могло потеряться, найдём событие по
        # переданному при создании id и проверим crmBookingId до DELETE.
        cycle = opposite.get("cycle", cycle)
        payload["uncertain"] = bool(
            (previous.get("cycle") == cycle and previous.get("uncertain") and not previous.get("removed"))
            or (other is not None and opposite_status != STATUS_SENT
                and (other.locked_by or other.attempts or opposite.get("uncertain")))
        )
        if booking is not None:
            payload.update(events=booking.google_event_ids or {}, primary=booking.google_event_id)
        elif previous.get("cycle") == cycle:
            payload.update(events=previous.get("events", {}), primary=previous.get("primary"))
    elif previous.get("removed") or (
        other is not None and opposite.get("cycle", "") == cycle
        and (opposite_status == STATUS_SENT or other.locked_by or other.attempts)
    ):
        # Только после фактической попытки удаления. Если ожидающая отмена
        # так и не ушла, повторяем POST с прежним ключом на случай потери ответа.
        cycle = uuid4().hex
    elif row.status != STATUS_SENT and (row.attempts or row.locked_by or previous.get("uncertain")):
        payload["uncertain"] = True
    payload["cycle"] = cycle
    row.payload = payload
    row.kind = kind
    row.booking_id = booking_id
    row.status = STATUS_PENDING
    row.attempts = 0
    row.created_at = now
    row.last_error = ""
    row.next_retry_at = now
    db.flush()
    return row


def _backoff_seconds(attempts: int) -> int:
    if attempts <= 0:
        return 0
    if attempts <= len(BACKOFF_SECONDS):
        return BACKOFF_SECONDS[attempts - 1]
    return BACKOFF_SECONDS[-1]


def _claim_batch(
    db, settings, *, limit: int, worker_id: str, tg_ids: tuple[str, ...] | None,
    tg_backlog: bool, google_ids: tuple[str, ...] | None = None,
):
    """Забрать пачку due-строк под свой lease (at-least-once, без RETURNING)."""
    from sqlalchemy import ColumnElement, case, or_, select, update

    from .google_calendar import can_sync
    from .models import Outbox, utc_now

    now = utc_now()
    due = (
        Outbox.status == STATUS_PENDING,
        or_(Outbox.next_retry_at.is_(None), Outbox.next_retry_at <= now),
        or_(Outbox.locked_until.is_(None), Outbox.locked_until < now),
    )
    # Отключённые интеграции не должны занимать всю пачку или расходовать
    # попытки отправки на экземпляре без токена.
    filters: list[ColumnElement[bool]] = []
    if google_ids is not None:
        filters.extend((Outbox.kind.in_((KIND_GOOGLE_UPSERT, KIND_GOOGLE_DELETE)), Outbox.id.in_(google_ids)))
    if tg_ids is None and not tg_backlog:
        from sqlalchemy.orm import aliased
        other = aliased(Outbox)
        filters.append(or_(Outbox.kind == KIND_TG_MESSAGE, ~select(other.id).where(
            other.booking_id == Outbox.booking_id,
            other.id != Outbox.id, other.locked_until >= now,
        ).exists()))
    if not settings.telegram_bot_token:
        filters.append(Outbox.kind != KIND_TG_MESSAGE)
    if tg_ids is not None:
        filters.extend((Outbox.kind == KIND_TG_MESSAGE, Outbox.id.in_(tg_ids)))
    elif tg_backlog:
        # Не перехватываем первую отправку параллельного запроса.
        filters.extend((
            Outbox.kind == KIND_TG_MESSAGE,
            Outbox.created_at <= now - timedelta(seconds=BACKOFF_SECONDS[0]),
        ))
    elif not can_sync(settings, db):
        filters.append(Outbox.kind.not_in((KIND_GOOGLE_UPSERT, KIND_GOOGLE_DELETE)))
    priority = case(
        ((Outbox.kind == KIND_TG_MESSAGE) & (Outbox.attempts == 0), 0),
        (Outbox.kind == KIND_TG_MESSAGE, 1),
        else_=2,
    )
    # PostgreSQL пропускает занятые строки до LIMIT и удерживает выбранные
    # до commit ниже. В SQLite SQLAlchemy опускает FOR UPDATE.
    ids = db.scalars(
        select(Outbox.id)
        .where(*due, *filters)
        .order_by(priority, Outbox.created_at, Outbox.id)
        .limit(limit)
        .with_for_update(skip_locked=True)
    ).all()
    if not ids:
        return []
    db.execute(
        update(Outbox)
        .where(Outbox.id.in_(ids), *due)
        .values(
            locked_by=worker_id,
            locked_until=now + timedelta(seconds=CLAIM_TTL_SECONDS),
        )
    )
    db.commit()
    return db.scalars(
        select(Outbox)
        .where(Outbox.id.in_(ids), Outbox.locked_by == worker_id)
        .order_by(priority, Outbox.created_at, Outbox.id)
    ).all()


def deliver_google_row(db, settings, row) -> bool:
    """Результаты по календарям коммитятся вместе со статусом очереди."""
    from types import SimpleNamespace

    from .google_calendar import SYNCED_STATUSES, sync_booking_to_calendar
    from .models import Booking

    booking = db.get(Booking, row.booking_id) if row.booking_id else None
    data = dict(row.payload or {})
    action = data.get("action", "upsert")
    if booking is None:
        if action == "delete" and (data.get("events") or data.get("primary") or data.get("uncertain")):
            # После окончательной очистки в задании остаются только внешние ключи.
            booking = SimpleNamespace(
                id=row.booking_id, status="cancelled", google_event_ids=data.get("events"),
                google_event_id=data.get("primary"),
            )
        else:
            row.status = STATUS_GONE
            row.last_error = "booking row missing"
            return False
    active = getattr(booking, "deleted_at", None) is None and booking.status in SYNCED_STATUSES
    if (action == "delete" and active) or (action == "upsert" and getattr(booking, "deleted_at", None) is not None):
        row.status = STATUS_GONE
        row.last_error = "stale calendar action"
        return False
    if not active:
        action = "delete"
    _, ok = sync_booking_to_calendar(db, settings, booking, action=action, tracking=data)
    if action == "delete":
        data.update(events=booking.google_event_ids or {}, primary=booking.google_event_id, removed=ok)
    # Присваиваем после проверки версии. При параллельной правке нельзя
    # перетереть новый payload или погасить ещё не выполненное задание.
    row._delivery_result = data
    if not ok:
        row.last_error = "calendar delivery incomplete"
    return bool(ok)


def enqueue_tg_message(db, chat_id: str | None, text: str, *, reminder=None, html: bool = False):
    """TG-уведомление жизненного цикла брони — строкой в текущей транзакции.

    Каждое событие отдельно (коалесцирования нет — это разные события).
    Пустой получатель/текст пропускается как и раньше (guard _send_telegram_safe).
    """
    from .models import Outbox, utc_now

    chat_id = (chat_id or "").strip()
    text = text or ""
    if not chat_id or not text:
        logger.debug("outbox tg skipped: empty recipient/text")
        return None
    row = Outbox(
        id=f"ob-{uuid4()}",
        op_key=f"tg:{uuid4().hex}",
        kind=KIND_TG_MESSAGE,
        booking_id=None,
        payload={"chat_id": chat_id, "text": text, **({"reminder": reminder} if reminder else {}),
                 **({"html": True} if html else {})},
        status=STATUS_PENDING,
        attempts=0,
        next_retry_at=utc_now(),
        created_at=utc_now(),
    )
    db.add(row)
    if reminder is None:
        db.flush()
    return row


def deliver_tg_row(db, settings, row) -> bool | str:
    """Доставить TG-строку. Возвращает True / "gone" для отравленных."""
    from .models import utc_now

    try:
        from backend.bot import TelegramAPIError, send_outbox_message
    except ImportError:  # pragma: no cover - запуск из backend/
        from bot import TelegramAPIError, send_outbox_message

    payload = row.payload or {}
    chat_id = str(payload.get("chat_id") or "").strip()
    text = str(payload.get("text") or "")
    if not chat_id or not text:
        row.status = STATUS_GONE
        row.last_error = "empty recipient/text"
        return "gone"
    if reminder := payload.get("reminder"):
        from .reminder_jobs import current_text
        refreshed = current_text(db, reminder, chat_id, utc_now(), text)
        if not refreshed:
            row.status = STATUS_GONE
            row.last_error = "reminder expired, cancelled or recipient changed"
            return "gone"
        text = refreshed
    created = row.created_at
    if created.tzinfo is None:  # SQLite возвращает UTC без часового пояса.
        created = created.replace(tzinfo=UTC)
    if utc_now() - created >= TG_DELAY_NOTICE_AFTER:
        local = created.astimezone(MOSCOW)
        text = f"⚠️ Уведомление с задержкой\nСоздано {local:%d.%m.%Y в %H:%M} МСК\n\n{text}"
    try:
        if payload.get("html"):
            send_outbox_message(chat_id, text, parse_mode="HTML")
        else:
            send_outbox_message(chat_id, text)
    except TelegramAPIError as exc:
        if exc.permanent:
            row.status = STATUS_FAILED
        raise
    return True


def process_outbox_batch(
    *,
    limit: int = BATCH_LIMIT,
    worker_id: str | None = None,
    deliver: Callable | None = None,
    tg_ids: tuple[str, ...] | None = None,
    tg_backlog: bool = False,
    google_ids: tuple[str, ...] | None = None,
) -> dict:
    """Одна итерация воркера: claim + доставка + статусы. Возвращает статистику."""
    from .config import get_settings
    from .database import SessionLocal
    from .models import utc_now

    wid = worker_id or f"{os.getpid()}-{uuid4().hex[:8]}"
    settings = get_settings()
    stats = {"claimed": 0, "sent": 0, "retried": 0, "gone": 0, "failed": 0}
    db = SessionLocal()
    try:
        rows = _claim_batch(
            db, settings, limit=limit, worker_id=wid, tg_ids=tg_ids, tg_backlog=tg_backlog, google_ids=google_ids,
        )
    except Exception:
        logger.exception("outbox claim failed")
        return stats
    finally:
        db.close()
    stats["claimed"] = len(rows)

    for row in rows:
        db = SessionLocal()
        try:
            current = db.get(row.__class__, row.id)
            if current is None or current.status != STATUS_PENDING or current.locked_by != wid:
                continue
            initial_version = (current.payload or {}).get("version")
            if current.kind == KIND_TG_MESSAGE:
                dispatcher = deliver_tg_row
            elif current.kind in (KIND_GOOGLE_UPSERT, KIND_GOOGLE_DELETE):
                dispatcher = deliver_google_row
            else:
                current.status = STATUS_FAILED
                current.last_error = f"unknown kind: {current.kind}"[:500]
                current.locked_by = None
                current.locked_until = None
                db.commit()
                stats["failed"] += 1
                continue
            retry_after = 0
            try:
                ok = (
                    deliver(db, settings, current)
                    if deliver is not None
                    else dispatcher(db, settings, current)
                )
            except Exception as exc:  # noqa: BLE001
                ok = False
                retry_after = getattr(exc, "retry_after", None) or 0
                current.last_error = str(exc)[:500]
                logger.warning(
                    "outbox delivery raised (op=%s attempt=%s): %s",
                    current.op_key,
                    current.attempts + 1,
                    exc,
                )
            if current.kind in (KIND_GOOGLE_UPSERT, KIND_GOOGLE_DELETE):
                # Сначала записываем внешние ключи в заказ, затем проверяем,
                # что это всё ещё наша версия очереди. Единый порядок блокировок.
                from sqlalchemy import select

                from .models import Booking, Outbox
                changed_bookings = [obj for obj in db.dirty if isinstance(obj, Booking)]
                if changed_bookings:
                    db.flush(changed_bookings)
                with db.no_autoflush:
                    stored = db.execute(select(
                        Outbox.payload, Outbox.status, Outbox.locked_by,
                    ).where(Outbox.id == current.id).with_for_update()).one_or_none()
                if stored is None or stored.locked_by != wid:
                    db.rollback()
                    continue
                if stored.status != STATUS_PENDING or (stored.payload or {}).get("version") != initial_version:
                    db.expire(current)
                    current.locked_by = None
                    current.locked_until = None
                    db.commit()
                    continue
                if hasattr(current, "_delivery_result"):
                    current.payload = current._delivery_result
            current.attempts = (current.attempts or 0) + 1
            current.locked_by = None
            current.locked_until = None
            if current.status == STATUS_GONE:
                # deliver пометил строку терминальной (бронь вычищена purge).
                stats["gone"] += 1
            elif ok:
                current.status = STATUS_SENT
                current.last_error = ""
                stats["sent"] += 1
            elif current.status == STATUS_FAILED or current.attempts >= MAX_ATTEMPTS:
                current.status = STATUS_FAILED
                stats["failed"] += 1
            else:
                current.next_retry_at = utc_now() + timedelta(
                    seconds=max(retry_after, _backoff_seconds(current.attempts))
                )
                stats["retried"] += 1
            db.commit()
        except Exception:
            logger.exception("outbox item failed (op=%s)", getattr(row, "op_key", "?"))
            try:
                db.rollback()
            except Exception:
                logger.exception("outbox rollback failed")
        finally:
            db.close()
    return stats


def run_outbox_worker(
    stop_event=None,
    *,
    interval_s: float = 30,
) -> None:
    """Бесконечный цикл daemon-потока outbox-worker."""
    from .polling import retry_webhooks

    while stop_event is None or not stop_event.is_set():
        try:
            process_outbox_batch()
            retry_webhooks()
        except Exception:
            logger.exception("outbox worker iteration failed")
        if stop_event is not None and stop_event.is_set():
            break
        if stop_event is None:
            time.sleep(interval_s)
        else:
            stop_event.wait(interval_s)


def start_outbox_worker_if_configured() -> bool:
    """Запустить обработку очереди, если доступен хотя бы один канал."""
    from .config import get_settings
    from .database import SessionLocal
    from .google_calendar import is_configured

    global outbox_thread

    if os.getenv("VERCEL"):
        return False
    try:
        settings = get_settings()
        webhook = settings.telegram_delivery_mode == "webhook"
        if not ((settings.outbox_tg_enabled or webhook) and settings.telegram_bot_token):
            with SessionLocal() as db:
                if not is_configured(settings, db):
                    return False
    except Exception:
        logger.exception("outbox configuration check failed")
        return False
    import threading

    if outbox_thread is None:
        _get_stop_event().clear()
        outbox_thread = threading.Thread(
            target=run_outbox_worker,
            kwargs={"stop_event": _get_stop_event(), "interval_s": 30},
            name="outbox-worker",
            daemon=True,
        )
        outbox_thread.start()
        return True
    return False
