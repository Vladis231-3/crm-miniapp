"""Сверка состава и стоимости проведённых материалов заказа."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .finance import money, money_int
from .models import Booking, Expense, StockWriteOff
from .schemas import BookingMaterialPayload

MATERIAL_CATEGORY = "Расходные материалы"


def is_material_expense(expense: Expense) -> bool:
    return bool(expense.booking_id and expense.category == MATERIAL_CATEGORY)


def report_material_cost(booking: Booking, services: dict) -> int:
    """Стоимость на дату визита для сводок, в том числе по старым данным."""
    snapshot = getattr(booking, "money_split_snapshot", None) or {}
    if snapshot.get("v") == 1 and snapshot.get("materials_cost") is not None:
        return int(snapshot["materials_cost"])
    override = (getattr(booking, "money_split_overrides", None) or {}).get("materialsCost")
    if override is not None:
        return int(override)
    if getattr(booking, "materials", None):
        return sum(money_int(Decimal(str(m.qty)) * m.unit_price) for m in booking.materials)
    service = services.get(booking.service_id)
    if getattr(booking, "materials_written_off", False) and getattr(service, "materials", None):
        return 0
    return int(getattr(service, "material_consumption", None) or 0)


def validate_posted_materials(booking: Booking, incoming: list[BookingMaterialPayload]) -> None:
    # Клиент может вернуть те же строки с временными ID и в другом порядке.
    # Не пересоздаём их по сегодняшним ценам склада.
    stored = Counter(
        (m.stock_item_id, m.name, m.qty, m.unit, money(m.unit_price)) for m in booking.materials
    )
    requested = Counter(
        (m.stockItemId, m.name, m.qty, m.unit, money(m.unitPrice)) for m in incoming
    )
    if stored != requested:
        raise HTTPException(409, "Материалы уже списаны. Нельзя изменить состав проведённого списания.")


def allocated_materials(split: dict[str, Any]) -> int:
    # У произвольной формулы вычет может отсутствовать или идти после выплат.
    # Считаем ровно фактический вычет из пула, как в автоматическом расчёте.
    return sum(int(line["amount"]) for line in split["trace"] if line["step"] == "materials")


def _portions(weights: list[Decimal], target: Decimal) -> list[Decimal]:
    """Распределение пропорционально исходным строкам с точным итогом до копейки."""
    if not weights:
        return []
    total = sum(weights, Decimal(0))
    if total <= 0:
        weights = [Decimal(1)] * len(weights)
        total = Decimal(len(weights))
    result = []
    running = allocated = Decimal(0)
    for weight in weights:
        running += weight
        subtotal = money(target * running / total)
        result.append(subtotal - allocated)
        allocated = subtotal
    return result


def sync_material_costs(db: Session, booking: Booking, target: int, *, manual: bool) -> None:
    lines = db.scalars(select(StockWriteOff).where(
        StockWriteOff.deleted_at.is_(None), StockWriteOff.booking_id == booking.id,
    ).order_by(StockWriteOff.id).with_for_update()).all()
    # Оригинальная цена единицы и количество неизменны. Повторная правка
    # строится от исходных значений и не накапливает погрешности округления.
    initial = [money(Decimal(str(row.qty)) * row.unit_price) for row in lines]
    amounts = _portions(initial, money(target)) if manual else initial
    for line, amount in zip(lines, amounts, strict=True):
        line.total_cost = amount
    expenses = db.scalars(select(Expense).where(
        Expense.deleted_at.is_(None), Expense.booking_id == booking.id,
    ).order_by(Expense.id).with_for_update()).all()
    materials = [e for e in expenses if e.category == MATERIAL_CATEGORY]
    if not materials and len(expenses) == 1 and not (expenses[0].category or "").strip():
        materials = list(expenses)
    if materials:
        total = sum(amounts, Decimal(0)) if lines else money(target)
        portions = _portions([max(Decimal(0), money(e.amount)) for e in materials], total)
        for expense, amount in zip(materials, portions, strict=True):
            expense.amount = amount
