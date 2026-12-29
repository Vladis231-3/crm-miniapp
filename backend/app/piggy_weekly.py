"""Недельные остатки копилки по журналу текущего запроса."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable
from datetime import date, datetime, timedelta
from decimal import Decimal
from itertools import groupby
from typing import TYPE_CHECKING

from .finance import money

if TYPE_CHECKING:
    from .models import PiggyBankTransaction
    from .piggy_reporting import DailyAmount
    from .schemas import PiggyBankTransactionPayload


def saturday_of(day: date) -> date:
    return day - timedelta(days=(day.weekday() - 5) % 7)


def _created_at(tx: PiggyBankTransaction | DailyAmount) -> datetime:
    # В журнале встречаются и aware, и naive значения.
    return tx.created_at.replace(tzinfo=None) if isinstance(tx.created_at, datetime) else datetime.min  # noqa: DTZ901


def weekly_balances(
    transactions: Iterable[PiggyBankTransaction | DailyAmount],
    visible: list[PiggyBankTransactionPayload],
    groups: tuple[str, ...],
    today: date,
    parse_day: Callable[[str], date | None],
) -> dict[str, tuple[float, float]]:
    """Заполнить строки журнала и вернуть остаток на субботу и расход до сегодня.

    Все поступления меняют остаток следующей недели. Внутри текущей недели
    на показываемую сумму влияют только снятия, включая расходы вне фильтра.
    """
    current = saturday_of(today)
    by_id = {row.id: row for row in visible}
    totals: dict[tuple[str, date], Decimal] = defaultdict(Decimal)
    entries: dict[tuple[str, date], list[tuple[date, datetime, PiggyBankTransaction | DailyAmount]]] = defaultdict(list)
    withdrawals = dict.fromkeys(groups, 0.0)
    needed: set[tuple[str, date]] = set()
    for row in visible:
        day = parse_day(row.date) if row.date else None
        if day is not None:
            needed.add((row.resourceGroup, saturday_of(day)))

    for tx in transactions:
        day = parse_day(tx.date) if tx.date else None
        if day is None:
            continue
        group = tx.resource_group
        week = saturday_of(day)
        key = (group, week)
        totals[key] += tx.amount
        if week == current and day <= today and tx.amount < 0:
            withdrawals[group] += float(-tx.amount)
        if key in needed and (tx.amount < 0 or tx.id in by_id):
            entries[key].append((day, _created_at(tx), tx))

    result = {}
    for group in groups:
        totals.setdefault((group, current), Decimal(0))
        balance = Decimal(0)
        for week in sorted(day for name, day in totals if name == group):
            key = (group, week)
            opening = float(money(balance))
            balance += totals[key]
            if week == current:
                result[group] = opening, round(withdrawals[group], 2)
            if key not in entries:
                continue
            start_label = week.strftime("%d.%m.%Y")
            spent = 0.0
            rows = sorted(entries[key], key=lambda item: item[:2])
            # Проводки с одинаковым временем видят все одновременные снятия.
            for _, same_timestamp in groupby(rows, key=lambda item: item[:2]):
                batch = list(same_timestamp)
                for _, _, tx in batch:
                    if tx.amount < 0:
                        spent += float(-tx.amount)
                for _, _, tx in batch:
                    payload = by_id.get(tx.id) if tx.id is not None else None
                    if payload is not None:
                        payload.weekStart = start_label
                        payload.weekStartBalance = opening
                        payload.weeklyWithdrawn = round(spent, 2)
                        payload.weeklyBalance = round(opening - payload.weeklyWithdrawn, 2)
    return result
