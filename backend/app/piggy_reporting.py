"""Остатки за период для карточки копилки и сводок владельца."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from functools import lru_cache
from typing import TYPE_CHECKING

from .finance import money

if TYPE_CHECKING:
    from .models import PiggyBankTransaction


@dataclass(frozen=True, slots=True)
class DailyAmount:
    """Сводное движение вне периода детализации."""
    date: str
    resource_group: str
    amount: Decimal
    id: None = None
    created_at: None = None


@lru_cache(maxsize=4096)
def piggy_day(value: str | None) -> date | None:
    if not value:
        return None
    try:
        if "." in value:
            day, month, year = value.split(".")
            return date(int(year), int(month), int(day))
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def in_piggy_period(value: str | None, start: date | None, end: date | None) -> bool:
    if start is None and end is None:
        return True
    day = piggy_day(value)
    return day is not None and (start is None or day >= start) and (end is None or day <= end)


@dataclass
class PiggyPeriod:
    opening: Decimal = Decimal(0)
    by_type: dict[str, Decimal] = field(default_factory=dict)
    current: Decimal = Decimal(0)

    @property
    def net(self) -> Decimal:
        return sum(self.by_type.values(), Decimal(0))

    @property
    def closing(self) -> Decimal:
        return self.opening + self.net


def period_balances(
    ledger: Iterable[PiggyBankTransaction | DailyAmount], groups: Iterable[str], start: date | None, end: date | None,
) -> dict[str, PiggyPeriod]:
    """Границы включительные. Правка прошлой даты меняет входящий остаток один раз."""
    totals = {group: PiggyPeriod() for group in groups}
    for tx in ledger:
        period = totals.get(tx.resource_group)
        if period is None:
            continue
        amount = money(tx.amount)
        period.current += amount
        if start or end:
            day = piggy_day(tx.date)
            if day is None or (end and day > end):
                continue
            if start and day < start:
                period.opening += amount
                continue
        if isinstance(tx, DailyAmount):
            raise TypeError("Для периода отчёта нужны отдельные проводки")
        kind = tx.transaction_type
        period.by_type[kind] = period.by_type.get(kind, Decimal(0)) + amount
    return totals
