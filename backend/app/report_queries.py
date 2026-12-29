"""Пакетное чтение данных для расчётов. Справочники живут только в рамках отчёта."""
from __future__ import annotations

from collections.abc import Iterable, Iterator, Sequence
from dataclasses import dataclass, field
from datetime import date
from itertools import islice

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session, joinedload, selectinload

from .models import (
    Booking,
    BookingAdditionalService,
    Outsourcer,
    OwnerProfitShare,
    PiggyBankTransaction,
    Service,
    StaffUser,
    StockItem,
)


def id_batches(ids: Iterable[str]) -> Iterator[list[str]]:
    """Ограничить число параметров IN, в том числе на старых SQLite."""
    remaining = iter(ids)
    while batch := list(islice(remaining, 500)):
        yield batch


def in_period(query, column, start: date | None, end: date | None):
    """Предварительный отбор DD.MM.YYYY. Точную валидацию даты оставляем вызывающему."""
    if not (start or end):
        return query
    raw = func.trim(column)
    key = func.substr(raw, 7, 4).concat(func.substr(raw, 4, 2)).concat(func.substr(raw, 1, 2))
    # Старые строки с нестандартными пробелами проверит parse_dmy в Python.
    return query.where(or_(
        func.length(raw) != 10,
        key.between((start or date.min).isoformat().replace("-", ""),
                    (end or date.max).isoformat().replace("-", "")),
    ))


def booking_split_options():
    # Не перемножаем мастеров, материалы и допуслуги в одном JOIN.
    return (
        joinedload(Booking.worker_links),
        selectinload(Booking.materials),
        selectinload(Booking.additional_services).joinedload(BookingAdditionalService.worker_links),
    )


@dataclass
class SplitCatalog:
    services: dict[str, Service]
    stock: dict[str, StockItem]


def load_split_catalog(db: Session, services: Iterable[Service] | None = None) -> SplitCatalog:
    if services is None:
        services = db.scalars(select(Service))
    by_id = {s.id: s for s in services}
    stock_ids = {
        mat["stockItemId"] for service in by_id.values()
        for mat in (service.materials or [])
        if isinstance(mat, dict) and isinstance(mat.get("stockItemId"), str) and mat["stockItemId"]
    }
    stock = {
        item.id: item for ids in id_batches(stock_ids)
        for item in db.scalars(select(StockItem).where(StockItem.id.in_(ids)))
    }
    return SplitCatalog(by_id, stock)


def split_service(db: Session, service_id: str | None, catalog: SplitCatalog | None):
    if not service_id:
        return None
    return catalog.services.get(service_id) if catalog is not None else db.get(Service, service_id)


@dataclass
class ReportSplits:
    catalog: SplitCatalog
    transactions: dict[str, list[PiggyBankTransaction]] = field(default_factory=dict)
    shares: dict[str, list[OwnerProfitShare]] = field(default_factory=dict)
    owner_names: dict[str, str] = field(default_factory=dict)
    outsourcers: dict[str, str] = field(default_factory=dict)


def load_report_splits(db: Session, bookings: Sequence[Booking]) -> ReportSplits:
    """Фактические проводки по дате заказа, включая выплаты за пределами периода."""
    result = ReportSplits(load_split_catalog(db) if bookings else SplitCatalog({}, {}))
    for ids in id_batches(b.id for b in bookings):
        for tx in db.scalars(
            select(PiggyBankTransaction)
            .where(PiggyBankTransaction.deleted_at.is_(None), PiggyBankTransaction.booking_id.in_(ids))
            .order_by(PiggyBankTransaction.created_at)
        ):
            if tx.booking_id is not None:
                result.transactions.setdefault(tx.booking_id, []).append(tx)
        for share, name in db.execute(
            select(OwnerProfitShare, StaffUser.name)
            .join(StaffUser, StaffUser.id == OwnerProfitShare.owner_id)
            .where(OwnerProfitShare.booking_id.in_(ids), StaffUser.role == "owner", StaffUser.active.is_(True))
            .order_by(OwnerProfitShare.created_at)
        ):
            result.shares.setdefault(share.booking_id, []).append(share)
            result.owner_names[share.owner_id] = name
    for ids in id_batches({b.outsourcer_id for b in bookings if b.is_outsource and b.outsourcer_id}):
        for key, name in db.execute(
            select(Outsourcer.id, Outsourcer.name).where(Outsourcer.id.in_(ids))
        ):
            result.outsourcers[key] = name
    return result
