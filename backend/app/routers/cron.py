"""T7: cron-роутер (Vercel crons + outbox-памп). Вынесен из app.main.

Контракты не меняются; гейт — route_matrix + api_drift.
Импорт снизу app.main (подключается в конце main.py): имена уже определены.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..google_calendar import pull_calendar_changes
from ..main import (
    _all_active_owners,
    _load_owner_summary_batch,
    _notify_owner_summary,
    _now,
    _run_reminders,
    _send_summary_document,
    _setting,
    _upsert_setting,
    settings,
)
from ..outbox import process_outbox_batch
from ..schemas import OwnerReminderDispatchPayload
from ..security import secure_equals
from ..vercel_jobs import wake_after_write

logger = logging.getLogger(__name__)
router: APIRouter = APIRouter()

@router.get("/api/cron/google-sync")
def run_google_calendar_sync_cron(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict:
    """Cron-эндпоинт Vercel: обратная синхронизация Google Calendar -> CRM.

    Суточный запуск дополняется Vercel Queues. Защищён CRON_SECRET:
    запрос без секрета получает 503/401, как и остальные cron-эндпоинты.
    """
    if not settings.cron_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRON_SECRET is not configured (set it in the hosting dashboard)",
        )
    if not secure_equals(authorization, f"Bearer {settings.cron_secret}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid cron secret",
        )
    result = pull_calendar_changes(db, settings)
    db.commit()
    wake_after_write()
    return result


@router.get("/api/cron/outbox")
def run_outbox_cron(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict:
    """Cron-памп outbox доставки (T4): для serverless, где daemon-воркер
    не переживает вызов. Ограничен лимитом пачки, чтобы уложиться в
    maxDuration функции. Тот же CRON_SECRET-гейт, что у остальных кронов.
    """
    if not settings.cron_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRON_SECRET is not configured (set it in the hosting dashboard)",
        )
    if not secure_equals(authorization, f"Bearer {settings.cron_secret}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid cron secret",
        )
    from ..polling import retry_webhooks

    wake_after_write()
    retry_webhooks()
    return process_outbox_batch(limit=20)


@router.get("/api/cron/reminders", response_model=OwnerReminderDispatchPayload)
def run_reminders_cron(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> OwnerReminderDispatchPayload:
    """Cron-роут Vercel: напоминания о ближайших записях и повторных визитах.

    Требует CRON_SECRET (см. vercel.json -> crons). Без настроенного секрета
    возвращает 503/401, чтобы не обрабатывать посторонние cron-запросы.
    """
    if not settings.cron_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRON_SECRET is not configured (set it in the hosting dashboard)",
        )
    if not secure_equals(authorization, f"Bearer {settings.cron_secret}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid cron secret",
        )
    return _run_reminders(db, automatic=True)


@router.get("/api/cron/reports")
def run_reports_cron(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict:
    """Cron-роут Vercel: ежедневные сводные отчёты владельцам с Telegram.

    Требует CRON_SECRET. Для каждого владельца с привязанным Telegram
    отправляет daily-отчёт по сегментам wash и detailing; сбой одного
    получателя не прерывает рассылку остальным.
    """
    if not settings.cron_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="CRON_SECRET is not configured (set it in the hosting dashboard)",
        )
    if not secure_equals(authorization, f"Bearer {settings.cron_secret}"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid cron secret",
        )
    owners = _all_active_owners(db)
    recipients = [owner for owner in owners if owner.telegram_chat_id]
    if not recipients:
        return {"owners": 0, "reportsSent": 0, "reportsFailed": 0}
    prefs = _setting(db, "owner_notification_settings", {})
    if not (prefs.get("telegramBot", True) and prefs.get("dailyReport", True)):
        return {"owners": 0, "reportsSent": 0, "reportsFailed": 0}
    try:
        batch = _load_owner_summary_batch(db, "daily", last_closed_day=True)
    except Exception:
        logger.exception("Daily report data loading failed")
        db.rollback()
        return {"owners": len(recipients), "reportsSent": 0, "reportsFailed": 2 * len(recipients)}
    reports = []
    sent = 0
    failed = 0
    for segment in ("wash", "detailing"):
        try:
            report = batch.report(segment)
        except Exception:
            logger.exception("Daily report preparation failed for segment %s", segment)
            failed += len(recipients)
            continue
        reports.append(report)
        # XLSX содержит имя получателя, его отправляем только в личный чат.
        for recipient in recipients:
            try:
                export_file = batch.export(db, recipient, segment)
                _send_summary_document(recipient, export_file, report)
                sent += 1
            except Exception:
                logger.exception(
                    "Daily report delivery failed for owner %s segment %s",
                    recipient.id,
                    segment,
                )
                failed += 1
    # Не держим блокировку SQLite на запись в ожидании ответов Telegram.
    for report in reports:
        _notify_owner_summary(db, owners, report)
    if sent and failed == 0:
        _upsert_setting(db, "daily_report_last_success", {"at": _now().isoformat()})
    db.commit()
    return {"owners": len(recipients), "reportsSent": sent, "reportsFailed": failed}
