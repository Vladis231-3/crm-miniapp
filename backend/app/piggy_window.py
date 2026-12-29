"""Short period reports with daily, sign-separated history for weekly balances."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, and_, cast, func, or_, select
from sqlalchemy.orm import Session

from .date_utils import parse_date_param
from .finance_sync import is_salary_category
from .models import Booking, Expense, Income, PayrollEntry
from .models import PiggyBankTransaction as Tx
from .piggy_reporting import DailyAmount, in_piggy_period

BOOKING_BOUND_PIGGY_TX_TYPES = ("deposit_24percent", "material_repayment")
PIGGY_BUCKET_TX_TYPES = frozenset({
    "deposit_24percent", "deposit_return", "month_return", "material_repayment",
    "adjust", "material_withdrawal", "other_withdrawal", "debt_repayment", "manual_deposit",
})


def live_condition():
    # Отменённые и удалённые визиты не приносят денег. Снятие на материалы
    # остаётся реальной тратой и в этом списке исключений не участвует.
    return or_(
        Tx.transaction_type.not_in(BOOKING_BOUND_PIGGY_TX_TYPES),
        Tx.booking_id.is_(None),
        Tx.booking_id == "",
        select(Booking.id).where(
            Booking.id == Tx.booking_id, Booking.status == "completed", Booking.deleted_at.is_(None)
        ).exists(),
    )


def live_piggy_query():
    return select(Tx).where(Tx.deleted_at.is_(None), live_condition())


def _budget_query(model):
    # Зеркала зарплаты и пары со снятием уже учтены в других движениях.
    linked = PayrollEntry.expense_id if model is Expense else PayrollEntry.income_id
    query = select(model).where(
        model.deleted_at.is_(None),
        model.id.not_in(select(linked).where(PayrollEntry.deleted_at.is_(None), linked.is_not(None), linked != "")),
    )
    if model is Expense:
        paired = live_piggy_query().with_only_columns(Tx.expense_id).where(
            Tx.transaction_type != "expense", Tx.expense_id.is_not(None), Tx.expense_id != "",
        )
        query = query.where(or_(Expense.booking_id.is_(None), Expense.booking_id == ""),
                            Expense.id.not_in(paired))
    return query


@dataclass
class PiggyWindow:
    raw: list[Tx]
    detail_dates: set[str]
    expenses: list[Expense]
    incomes: list[Income]
    history: list[DailyAmount]


def _daily_amounts(db, query, model):
    # SQLite не суммирует NUMERIC как Decimal. Сначала округляем каждое
    # движение до целых копеек. Расход и приход одного дня храним раздельно.
    columns = [model.date, model.resource_group, model.amount < 0]
    if model is Expense:
        columns.append(Expense.category)
    cents = cast(func.round(model.amount * 100), BigInteger)
    sql = query.with_only_columns(*columns, func.sum(cents)).group_by(*columns)
    for row in db.execute(sql):
        if model is Expense and is_salary_category(row.category):
            continue
        amount = Decimal(row[-1]) / 100
        yield DailyAmount(row.date, row.resource_group, -amount if model is Expense else amount)


def _reconciliation_filters(db: Session):
    # Даже вне периода показываем отмены и поздние проводки, внесённые
    # задним числом после последней сверки в соответствующей копилке.
    yield ~live_condition()
    yield Tx.transaction_type == "adjust"
    latest = db.execute(select(Tx.resource_group, func.max(Tx.created_at)).where(
        Tx.transaction_type == "adjust", Tx.deleted_at.is_(None),
    ).group_by(Tx.resource_group))
    for group, stamp in latest:
        if stamp is not None:
            yield and_(Tx.resource_group == group, Tx.created_at >= stamp,
                       Tx.transaction_type.in_(PIGGY_BUCKET_TX_TYPES))


def load_window(db: Session, start: date | None, end: date | None, groups: tuple[str, ...]) -> PiggyWindow | None:
    if start is None and end is None:
        return None
    live = live_piggy_query().where(Tx.transaction_type.in_(PIGGY_BUCKET_TX_TYPES))
    expenses = _budget_query(Expense)
    incomes = _budget_query(Income)
    history = []
    dates: dict[type, set[str]] = {Tx: set(), Expense: set(), Income: set()}
    for model, query in ((Tx, live), (Expense, expenses), (Income, incomes)):
        for row in _daily_amounts(db, query.where(model.resource_group.in_(groups)), model):
            needs_fallback = False
            if model is Expense:
                try:
                    parse_date_param(row.date)
                except (ValueError, TypeError):
                    needs_fallback = True
            if in_piggy_period(row.date, start, end) or needs_fallback:
                # Старая дата расхода может требовать пересчёта по created_at.
                dates[model].add(row.date)
            else:
                history.append(row)
    if sum(map(len, dates.values())) > 800:
        # Большие интервалы выгоднее читать целиком. Ограничиваем число параметров IN.
        return None

    period_expenses = expenses.where(Expense.date.in_(dates[Expense]))
    raw = db.scalars(select(Tx).where(
        Tx.deleted_at.is_(None),
        or_(
            Tx.date.in_(dates[Tx]),
            # Дата зеркала может отличаться от даты самого расхода.
            Tx.expense_id.in_(period_expenses.with_only_columns(Expense.id)),
            *_reconciliation_filters(db),
        ),
    ).order_by(Tx.created_at.desc())).all()
    return PiggyWindow(
        list(raw), dates[Tx], list(db.scalars(period_expenses)),
        list(db.scalars(incomes.where(Income.date.in_(dates[Income])))), history,
    )
