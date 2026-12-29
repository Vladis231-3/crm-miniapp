"""Единый план полного сброса. Транзакцией управляет вызывающая сторона."""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from . import models as m
from .schemas import OwnerDatabaseResetPreviewPayload

# Сначала зависимые таблицы, включая прежние установки без ON DELETE.
CLEAR = (
    m.Outbox, m.PollingUpdate, m.ContactRequest, m.TelegramLinkCode, m.Notification, m.TrashItem, m.DataCleanupBatch,
    m.PiggyDeletion, m.PiggyCashCount, m.WeeklyArchive, m.PiggyBankTransaction,
    m.DepositTransaction, m.DepositMonth, m.OwnerProfitShare, m.AdditionalServiceWorker,
    m.BookingAdditionalService, m.BookingWorker, m.BookingMaterial, m.StockWriteOff,
    m.PayrollEntry, m.Penalty, m.Income, m.Expense, m.Booking, m.Client,
    m.StockItem, m.Outsourcer,
)
RESEED = (m.StockCategory, m.Service, m.Box, m.ScheduleEntry, m.AppSetting)
RETAIN = (m.AuditLog, m.DataConsent, m.UploadedFile, m.SchemaMigration)
EMPLOYEES = m.StaffUser.role.in_(("admin", "worker", "accountant"))


def reset_preview(db: Session) -> OwnerDatabaseResetPreviewPayload:
    counts = {
        model.__tablename__: db.scalar(select(func.count()).select_from(model)) or 0
        for model in (*CLEAR, *RESEED)
    }
    staff = m.StaffUser
    counts[staff.__tablename__] = db.scalar(select(func.count()).select_from(staff).where(EMPLOYEES)) or 0
    return OwnerDatabaseResetPreviewPayload(
        ownersPreserved=db.scalar(select(func.count()).select_from(staff).where(staff.role == "owner")) or 0,
        employeesDeleted=counts["staff_users"],
        clientsDeleted=counts["clients"], bookingsDeleted=counts["bookings"],
        notificationsDeleted=counts["notifications"], stockItemsDeleted=counts["stock_items"],
        expensesDeleted=counts["expenses"], penaltiesDeleted=counts["penalties"],
        servicesReset=counts["services"], boxesReset=counts["boxes"],
        scheduleReset=counts["schedule_entries"], settingsReset=counts["app_settings"],
        tableCounts=counts,
    )


def clear_operational_data(db: Session) -> None:
    from .polling import LEASE

    if db.scalar(select(m.PollingUpdate.id).where(
        m.PollingUpdate.lease.is_not(None), m.PollingUpdate.updated_at > m.utc_now() - LEASE,
    ).limit(1).with_for_update()):
        raise HTTPException(409, "Дождитесь обработки входящих событий Telegram перед сбросом.")
    if db.scalar(select(m.Outbox.id).where(m.Outbox.locked_until > m.utc_now()).limit(1).with_for_update()):
        raise HTTPException(409, "Дождитесь завершения отправки сообщений перед сбросом.")
    for model in (*CLEAR, *RESEED):
        db.execute(delete(model))
    db.execute(delete(m.StaffUser).where(EMPLOYEES))
