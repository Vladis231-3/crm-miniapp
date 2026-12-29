"""Общие проверки перед изменением записей и очисткой связанных данных."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from fastapi import HTTPException
from sqlalchemy import func, or_, select, update
from sqlalchemy.orm import Session

from .booking_materials import allocated_materials
from .finance import money
from .models import (
    Booking,
    Client,
    DepositMonth,
    DepositTransaction,
    OwnerProfitShare,
    PayrollEntry,
    PiggyBankTransaction,
)
from .report_queries import id_batches


def lock_money_record(db: Session, model: Any, key: str, *, allow_references: bool = False) -> None:
    """Блокируем ДО чтения состояния. В SQLite SELECT FOR UPDATE не работает."""
    if db.get_bind().dialect.name == "sqlite":
        values = {"id": model.id}
        if hasattr(model, "updated_at"):
            values["updated_at"] = model.updated_at
        db.execute(update(model).where(model.id == key).values(**values).execution_options(
            synchronize_session=False
        ))
    else:
        # Для выплаты достаточно FOR NO KEY UPDATE. Внешние ключи новых
        # начислений по другим заказам не должны ждать освобождения владельца.
        db.execute(select(model.id).where(model.id == key).with_for_update(key_share=allow_references))


def lock_payable_shares(db: Session, owner_id: str) -> list[OwnerProfitShare]:
    """Блокируем основания в том же порядке, что при правке и удалении.

    Между выбором заказов и чтением долей пересчитываем доступную сумму.
    При ожидании чужой отмены PostgreSQL проверяет условие по новой версии
    строки. Новые начисления других заказов останутся для следующей выплаты.
    """
    pending = (
        OwnerProfitShare.owner_id == owner_id,
        OwnerProfitShare.status == "pending",
    )
    active = select(Booking.id).where(
        Booking.deleted_at.is_(None), Booking.status == "completed",
        Booking.id.in_(select(OwnerProfitShare.booking_id).where(*pending)),
    )
    if db.get_bind().dialect.name == "postgresql":
        from sqlalchemy import String, any_, bindparam
        from sqlalchemy.dialects.postgresql import ARRAY

        locked = db.scalars(active.order_by(Booking.id).with_for_update(key_share=True)).all()
        # Один параметр массива в том числе для длинной истории.
        payable = OwnerProfitShare.booking_id == any_(bindparam("locked_ids", locked, type_=ARRAY(String)))
    else:
        # В SQLite резервирование записи уже взято на владельце.
        payable = OwnerProfitShare.booking_id.in_(active)
    return list(db.scalars(
        select(OwnerProfitShare)
        .where(*pending, or_(OwnerProfitShare.booking_id.is_(None), payable))
        .order_by(OwnerProfitShare.created_at, OwnerProfitShare.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    ))


def protect_clients(db: Session, ids: Iterable[str], *, lock: bool = True) -> None:
    for keys in id_batches(sorted(set(ids))):
        if lock:
            _lock_batch(db, Client, keys)
        if db.scalar(select(Client.id).where(Client.id.in_(keys), Client.archived_at.is_not(None)).limit(1)):
            raise HTTPException(409, "Карточка находится в архиве. Сначала верните её в список.")
        has_history = db.scalar(select(Client.id).where(
            Client.id.in_(keys),
            or_(
                Client.deposit_active.is_(True),
                Client.debt_balance != 0,
                select(Booking.id).where(Booking.client_id == Client.id).exists(),
                select(DepositTransaction.id).where(DepositTransaction.client_id == Client.id).exists(),
                select(DepositMonth.id).where(DepositMonth.client_id == Client.id).exists(),
            ),
        ).limit(1))
        if has_history:
            raise HTTPException(409, "Нельзя удалить клиента с записями, долгом или депозитом. История сохранена.")


def _lock_batch(db: Session, model: Any, keys: list[str]) -> None:
    if db.get_bind().dialect.name == "sqlite":
        # SQLite держит резервирование записи на уровне файла до конца транзакции.
        lock_money_record(db, model, keys[0])
    else:
        db.execute(select(model.id).where(model.id.in_(keys)).order_by(model.id).with_for_update()).all()


def protect_bookings(db: Session, ids: Iterable[str], *, lock: bool = True) -> None:
    for keys in id_batches(sorted(set(ids))):
        if lock:
            _lock_batch(db, Booking, keys)
        if db.scalar(select(DepositTransaction.id).where(
            DepositTransaction.booking_id.in_(keys)
        ).limit(1)):
            raise HTTPException(409, "Запись связана с депозитом. Удаление исказит баланс и закрытие месяца.")
        # Ждём и повторно проверяем даже pending. Параллельная выплата может
        # превратить ожидающую долю в оплаченную, в том числе частично.
        query = select(OwnerProfitShare.status, OwnerProfitShare.paid_at).where(
            OwnerProfitShare.booking_id.in_(keys)
        ).order_by(OwnerProfitShare.created_at, OwnerProfitShare.id)
        if lock:
            query = query.with_for_update()
        if any(status == "paid" or paid_at is not None for status, paid_at in db.execute(query)):
            raise HTTPException(409, "По записи уже была выплата владельцу. Удалить её нельзя.")


def protect_cleanup(db: Session, rows: dict[str, list[Any]], *, lock: bool) -> None:
    protect_clients(db, (r.id for r in rows.get("clients", [])), lock=lock)
    ids = {r.id for r in rows.get("bookings", [])}
    for group in ("piggy", "expenses", "writeoffs"):
        ids.update(r.booking_id for r in rows.get(group, []) if r.booking_id)
    protect_bookings(db, ids, lock=lock)
    if any(p.is_owner_distribution for p in rows.get("payroll", [])):
        raise HTTPException(409, "Нельзя удалить проведённые выплаты владельцам через очистку.")
    for keys in id_batches([e.id for e in rows.get("expenses", [])]):
        if db.scalar(select(PayrollEntry.id).where(
            PayrollEntry.expense_id.in_(keys), PayrollEntry.is_owner_distribution.is_(True)
        ).limit(1)):
            raise HTTPException(409, "Расход связан с выплатой владельцу. Удаление запрещено.")


def check_deposit_booking_edit(db: Session, booking: Booking, updates: dict, *, changes_lines: bool) -> None:
    fields = {
        "date": booking.date, "price": booking.price, "paymentType": booking.payment_type,
        "paymentSettled": booking.payment_settled, "status": booking.status,
        "serviceId": booking.service_id, "service": booking.service, "services": booking.services,
        "isOutsource": booking.is_outsource, "outsourceAmount": booking.outsource_amount,
        "outsourcerId": booking.outsourcer_id,
    }
    if not changes_lines and not any(k in updates and updates[k] != v for k, v in fields.items()):
        return
    if db.scalar(select(DepositTransaction.id).where(
        DepositTransaction.booking_id == booking.id
    ).limit(1)):
        raise HTTPException(409, "Услуги, стоимость и статус депозитной мойки связаны с проведённым списанием.")


def validate_deposit_restore(db: Session, booking: Booking) -> None:
    """Старый пакет мог скрыть мойку ещё до закрытия месяца без её возврата."""
    charges = db.scalars(select(DepositTransaction).where(
        DepositTransaction.booking_id == booking.id,
        DepositTransaction.transaction_type == "wash_deduction",
    )).all()
    if not charges:
        return
    if (booking.status != "completed" or booking.payment_type != "credit"
            or any(t.client_id != booking.client_id or t.date != booking.date for t in charges)):
        raise HTTPException(409, "Сверьте дату, клиента и статус мойки с журналом депозита перед восстановлением.")
    month = booking.date[3:]
    closed = db.scalar(select(DepositMonth).where(
        DepositMonth.client_id == booking.client_id, DepositMonth.month == month,
    ))
    if closed is None:
        return
    # Для старых корректных закрытий разрешаем вернуть видимость записи.
    # Возврат и начисления уже проведены. Не повторяем их и не меняем историю.
    tx = DepositTransaction
    total, count = db.execute(select(-func.sum(tx.amount), func.count(tx.booking_id.distinct())).where(
        tx.client_id == booking.client_id, tx.transaction_type == "wash_deduction",
        tx.amount < 0, func.substr(tx.date, 4) == month,
    )).one()
    if money(total) != money(closed.wash_total) or (closed.wash_count is not None and closed.wash_count != count):
        raise HTTPException(
            409, f"Списания за {month} не совпадают с закрытием депозита. Сначала сверьте журнал и возврат.",
        )


def check_posted_split(db: Session, booking: Booking, split: dict[str, Any], outsource: int) -> None:
    """При ручной правке зарезервированы и старые доли, и уже проведённые вклады."""
    db.flush()
    share, tx = OwnerProfitShare, PiggyBankTransaction
    owners, piggy = db.execute(select(
        select(func.sum(share.amount)).where(share.booking_id == booking.id).scalar_subquery(),
        select(func.sum(tx.amount)).where(
            tx.booking_id == booking.id, tx.deleted_at.is_(None), tx.transaction_type == "deposit_24percent",
        ).scalar_subquery(),
    )).one()
    allocated = money(owners) + money(piggy) + outsource + allocated_materials(split) + split["master_total"]
    if allocated > booking.price:
        raise HTTPException(
            400, f"Распределение превышает чек на {allocated - booking.price} ₽ с учётом всех проведённых долей и копилки.",
        )
