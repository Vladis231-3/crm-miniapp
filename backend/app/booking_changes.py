"""State and invariants shared by booking PATCH and service changes.

All functions work in the caller's transaction. No commits and no external sends.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select, update
from sqlalchemy.orm import Session, joinedload, selectinload

from .models import (
    Booking,
    BookingAdditionalService,
    Client,
    OwnerProfitShare,
    PiggyBankTransaction,
)
from .piggy_window import BOOKING_BOUND_PIGGY_TX_TYPES
from .record_integrity import check_deposit_booking_edit, lock_money_record
from .schemas import BookingUpdateRequest


def lock_booking(db: Session, booking_id: str, *, editing_services: bool = False) -> Booking:
    # Блокируем только редактируемую запись до проверки статуса и списаний.
    lock_money_record(db, Booking, booking_id)
    row = db.scalar(
        select(Booking)
        .options(
            joinedload(Booking.worker_links),
            selectinload(Booking.additional_services).selectinload(BookingAdditionalService.worker_links),
        )
        .where(Booking.id == booking_id, Booking.deleted_at.is_(None))
        .execution_options(populate_existing=True)
    )
    if row is None:
        raise HTTPException(404, "Запись не найдена")
    if editing_services:
        check_deposit_booking_edit(db, row, {}, changes_lines=True)
    return row


def _outsource(booking: Booking):
    return bool(booking.is_outsource), booking.outsource_amount, booking.outsourcer_id


@dataclass(frozen=True)
class BookingBefore:
    date: str
    time: str
    box: str
    status: str
    paid: bool
    payment_type: str
    price: int
    service_id: str
    service: str
    notes: str
    outsource: tuple
    workers: tuple
    materials: tuple
    worker_ids: frozenset[str]

    @classmethod
    def capture(cls, booking: Booking, worker_ids: set[str]) -> BookingBefore:
        return cls(
            booking.date, booking.time, booking.box, booking.status, booking.payment_settled,
            booking.payment_type, booking.price, booking.service_id, booking.service,
            (booking.notes or "").strip(), _outsource(booking), _booking_workers_money_fp(booking),
            _booking_materials_money_fp(booking), frozenset(worker_ids),
        )

    def money_changed(self, booking: Booking) -> bool:
        return (
            self.outsource != _outsource(booking) or self.price != booking.price
            or self.service_id != booking.service_id or self.payment_type != booking.payment_type
            or self.workers != _booking_workers_money_fp(booking)
            or self.materials != _booking_materials_money_fp(booking)
        )

    def rescheduled(self, booking: Booking) -> bool:
        return (self.date, self.time, self.box) != (booking.date, booking.time, booking.box)


def validate_worker(booking: Booking, payload: BookingUpdateRequest, updates: dict, actor_id: str) -> None:
    if actor_id not in {link.worker_id for link in booking.worker_links}:
        raise HTTPException(403, "Forbidden")
    allowed = {"status", "notes", "paymentType", "paymentSettled", "cancelReason", "cancelComment"}
    if set(updates) - allowed or payload.workers is not None:
        raise HTTPException(403, "Worker can update only own task status")
    order = ("new", "confirmed", "scheduled", "in_progress", "completed", "no_show", "admin_review", "cancelled")
    target = updates.get("status", booking.status)
    if booking.status in order and target in order and order.index(target) < order.index(booking.status):
        raise HTTPException(400, "Нельзя вернуть статус на предыдущий этап")
    if target == "completed" and booking.status != target:
        if payload.paymentSettled is None:
            raise HTTPException(400, "Укажите, оплатил ли клиент заказ")
        if payload.paymentSettled and payload.paymentType is None:
            raise HTTPException(400, "Укажите способ оплаты")


def update_client_card(db: Session, booking: Booking, updates: dict[str, Any], now: datetime) -> None:
    mapping = {
        "clientName": "name", "clientPhone": "phone", "car": "car", "plate": "plate",
        "plateType": "plate_type", "referralSource": "referral_source",
    }
    changed = mapping.keys() & updates.keys()
    if not booking.client_id or not changed:
        return
    client = db.get(Client, booking.client_id)
    if client:
        for name in changed:
            value = updates[name]
            setattr(client, mapping[name], (value or "") if name in {"car", "plate", "referralSource"} else value)
        client.registered = True
        client.updated_at = now


def move_accruals(db: Session, booking: Booking) -> None:
    # При переносе меняется дата начисления, но не дата фактической выплаты.
    db.execute(update(PiggyBankTransaction).where(
        PiggyBankTransaction.booking_id == booking.id,
        PiggyBankTransaction.transaction_type.in_(BOOKING_BOUND_PIGGY_TX_TYPES),
        PiggyBankTransaction.deleted_at.is_(None),
    ).values(date=booking.date))
    db.execute(update(OwnerProfitShare).where(
        OwnerProfitShare.booking_id == booking.id,
    ).values(date=booking.date))


def cancel_unpaid_shares(db: Session, booking: Booking) -> None:
    # Ранее оплаченные доли сохраняются и вычитаются при повторной оплате.
    for share in db.scalars(select(OwnerProfitShare).where(
        OwnerProfitShare.booking_id == booking.id, OwnerProfitShare.status == "pending",
        OwnerProfitShare.paid_at.is_(None),
    ).with_for_update()):
        db.delete(share)


def apply_cancellation(booking: Booking, updates: dict, session_data: dict, now: datetime) -> None:
    previous_status = booking.status
    next_status = updates.get("status", booking.status)
    # Причина отмены/неявки. Обязательность выбора — на фронте: старые клиенты
    # (кэш мини-аппа) шлют отмену без причины, и она не должна падать.
    cancel_reason_in = updates.pop("cancelReason", None)
    cancel_comment_in = updates.pop("cancelComment", None)
    _closed_statuses = {"cancelled", "no_show"}
    if next_status in _closed_statuses:
        _entering = previous_status not in _closed_statuses
        _reason = (
            cancel_reason_in
            if cancel_reason_in is not None
            else ("" if _entering else (booking.cancel_reason or ""))
        ).strip()
        _comment = (
            cancel_comment_in
            if cancel_comment_in is not None
            else ("" if _entering else (booking.cancel_comment or ""))
        ).strip()
        if not _reason and next_status == "no_show":
            _reason = "no_show"
        if _reason == "other" and not _comment:
            raise HTTPException(
                status_code=400,
                detail="Укажите комментарий к причине отмены",
            )
        booking.cancel_reason = _reason
        booking.cancel_comment = _comment
        if _entering or booking.cancelled_at is None:
            booking.cancelled_at = now
            booking.cancelled_by = (
                f'{session_data["role"]}:{session_data.get("actorId") or ""}'[:64]
            )
    elif previous_status in _closed_statuses:
        # Вернули в работу — причина больше не актуальна.
        booking.cancel_reason = ""
        booking.cancel_comment = ""
        booking.cancelled_at = None
        booking.cancelled_by = ""


def _booking_workers_money_fp(booking: Booking) -> tuple:
    """Всё в мастерах записи, что влияет на сплит денег."""
    return tuple(sorted(
        (
            (
                str(getattr(link, "worker_id", "")),
                getattr(link, "percent", None),
                getattr(link, "pay_type", None),
                getattr(link, "fixed_amount", None),
                getattr(link, "override_earned", None),
            )
            for link in (booking.worker_links or [])
        ),
        key=repr,
    ))


def _booking_materials_money_fp(booking: Booking) -> tuple:
    """Всё в материалах записи, что влияет на сплит денег."""
    return tuple(sorted(
        (
            (
                getattr(mat, "stock_item_id", None),
                getattr(mat, "name", None),
                getattr(mat, "qty", None),
                getattr(mat, "unit_price", None),
            )
            for mat in (booking.materials or [])
        ),
        key=repr,
    ))
