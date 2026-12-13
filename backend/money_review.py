"""Сверка денежных движений. Запуск из backend — python money_review.py путь_к_отчёту.md"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select, text
from sqlalchemy.orm import Session, selectinload

from app.database import engine
from app.date_utils import parse_date_param
from app.finance import money
from app.main import (
    BOOKING_BOUND_PIGGY_TX_TYPES,
    _booking_deposits,
    _booking_main_price,
    _booking_outsource_total,
    _business_tz,
    _piggy_ledger,
)
from app.models import (
    Booking,
    Expense,
    Income,
    OwnerProfitShare,
    PayrollEntry,
    PiggyBankTransaction,
    PiggyCashCount,
)


def review(db: Session) -> str:
    """Сравниваем с сохранёнными суммами, без применения сегодняшних ставок к истории."""
    bookings = {b.id: b for b in db.scalars(select(Booking).where(
        Booking.deleted_at.is_(None), Booking.status == "completed",
    ).options(selectinload(Booking.additional_services)))}
    ledger = _piggy_ledger(db)
    totals = Counter()
    deposits = defaultdict(Counter)
    shares = defaultdict(Counter)
    dated = defaultdict(Counter)
    moved = Counter()
    issues = defaultdict(list)

    def flag(kind, key, detail):
        issues[kind].append(f"- `{key}` {detail}")

    for tx in ledger:
        group = tx.resource_group
        totals[group] += tx.amount
        try:
            dated[group][parse_date_param(tx.date)] += tx.amount
        except (ValueError, TypeError):
            flag("Движение без корректной даты", tx.id, f"{group} · {tx.amount} ₽")
        if tx.transaction_type == "deposit_24percent" and tx.booking_id in bookings:
            deposits[tx.booking_id][group] += tx.amount
            booking = bookings[tx.booking_id]
            if tx.date != booking.date:
                moved[booking.id] += tx.amount
                flag("Дата вклада отличается от даты заказа", tx.booking_id,
                     f"{group} · {tx.amount} ₽ · вклад {tx.date} · заказ {booking.date}")

    for share in db.scalars(select(OwnerProfitShare)):
        if share.booking_id not in bookings:
            continue
        booking = bookings[share.booking_id]
        shares[share.booking_id][share.owner_id] += share.amount
        if share.date != booking.date:
            flag("Дата доли отличается от даты заказа", booking.id,
                 f"{share.status} · {share.amount} ₽ · доля {share.date} · заказ {booking.date}")
        if not booking.payment_settled and booking.payment_type != "credit":
            flag("Доля по заказу без отметки оплаты", booking.id,
                 f"{booking.date} · {share.status} · {share.amount} ₽")

    checked = missing = 0
    for bid, booking in bookings.items():
        snap = booking.money_split_snapshot
        if not snap:
            missing += 1
            continue
        if not booking.payment_settled or booking.payment_type == "credit":
            continue
        try:
            expected = Counter()
            for amount, group, _ in _booking_deposits(booking, snap):
                expected[group] += amount
            master_total = int(snap["master_total"])
            workers = sum(snap["master_by_worker"].values())
            owners = Counter(snap["owner_by_owner"])
            saved_main = int(snap["main_price"])
        except (KeyError, AttributeError, TypeError, ValueError):
            flag("Неполный сохранённый расчёт", bid, booking.date)
            continue
        checked += 1
        if deposits[bid] != expected:
            flag("Вклад отличается от сохранённой формулы", bid,
                 f"{booking.date} · по формуле {dict(expected)} · по проводкам {dict(deposits[bid])}")
        if shares[bid] != owners:
            flag("Доли отличаются от сохранённой формулы", bid,
                 f"{booking.date} · по формуле {owners.total()} ₽ · по долям {shares[bid].total()} ₽")
        if workers != master_total:
            flag("Сумма по мастерам отличается от итога", bid, f"{booking.date} · {workers} / {master_total} ₽")
        if saved_main != _booking_main_price(booking):
            flag("Изменилась цена основной услуги", bid,
                 f"{booking.date} · в расчёте {saved_main} ₽ · в заказе {_booking_main_price(booking)} ₽")
        allocated = workers + shares[bid].total() + deposits[bid].total() + _booking_outsource_total(booking)
        if allocated > booking.price:
            flag("Мастера, владельцы, копилки и аутсорс превышают чек", bid,
                 f"{booking.date} · распределено {allocated} ₽ · чек {booking.price} ₽")

    expenses = dict(db.execute(select(Expense.id, Expense.amount).where(Expense.deleted_at.is_(None))).all())
    incomes = dict(db.execute(select(Income.id, Income.amount).where(Income.deleted_at.is_(None))).all())
    payroll = db.scalars(select(PayrollEntry).where(PayrollEntry.deleted_at.is_(None))).all()
    for entry in payroll:
        for key, amounts in [(entry.expense_id, expenses), (entry.income_id, incomes)]:
            if key and amounts.get(key) != abs(entry.amount):
                flag("Связь ведомости с бюджетом требует проверки", entry.id,
                     f"{entry.entry_date or entry.created_at.date()} · {entry.kind} · {entry.amount} ₽ · "
                     f"бюджет {amounts.get(key, 'нет действующей строки')}")
    raw = db.scalars(select(PiggyBankTransaction).where(PiggyBankTransaction.deleted_at.is_(None))).all()
    stale_ids = {t.booking_id for t in raw if t.transaction_type in BOOKING_BOUND_PIGGY_TX_TYPES
                 and t.booking_id and t.booking_id not in bookings}
    reasons = {
        bid: "заказ удалён" if deleted else {"cancelled": "отмена", "no_show": "неявка"}.get(state, state)
        for bid, state, deleted in db.execute(
            select(Booking.id, Booking.status, Booking.deleted_at).where(Booking.id.in_(stale_ids))
        )
    }
    excluded = Counter()
    by_reason = Counter()
    for tx in raw:
        if tx.transaction_type in BOOKING_BOUND_PIGGY_TX_TYPES and tx.booking_id in stale_ids:
            reason = reasons.get(tx.booking_id, "нет заказа")
            by_reason[reason] += tx.amount
            excluded[tx.resource_group] += tx.amount
            flag("Проводки по заказам вне списка завершённых", tx.booking_id,
                 f"{tx.date} · {reason} · {tx.resource_group} · {tx.amount} ₽ · {tx.transaction_type}")
        if tx.expense_id and expenses.get(tx.expense_id) != abs(tx.amount):
            flag("Связь копилки с расходом требует проверки", tx.id, f"{tx.date} · {tx.amount} ₽")
    now = datetime.now(_business_tz()).strftime("%d.%m.%Y %H:%M")
    labels = {"wash": "Мойка", "detailing": "Детейлинг", "general": "Общая"}
    old_balance = sum(t.amount for t in raw)
    lines = [
        f"# Сверка CRM на {now}", "",
        "Только чтение. Остатки рассчитаны по проводкам, факт взят из сохранённых сверок кассы.",
        "Строки ниже могут относиться к одному заказу. Их нельзя суммировать как недостачу.",
        "Ручное распределение, архивирование или изменение ставки могут объяснять расхождение.", "",
        f"Завершённых заказов — {len(bookings)}. Из них без сохранённого расчёта — {missing}.",
        f"Сверены оплаченные заказы с сохранённым расчётом, кроме кредитных — {checked}.",
        f"Проверено строк ведомости — {len(payroll)}, расходов — {len(expenses)}, доходов — {len(incomes)}.",
        ("Расхождений по сумме или направлению вклада у проверенных заказов — "
         f"{len(issues.get('Вклад отличается от сохранённой формулы', []))}."), "",
        "## Остатки", "",
        *(f"- {label} · {money(totals[group])} ₽" for group, label in labels.items()),
        f"- Итого · {money(totals.total())} ₽",
        f"- Старая формула кошелька, сумма всех неудалённых строк · {money(old_balance)} ₽",
        f"- Разница старой и новой формул · {money(old_balance - totals.total())} ₽",
        f"- Из неё проводки по заказам вне списка завершённых · {money(excluded.total())} ₽",
        *(f"  - {labels.get(g, g)} · {money(v)} ₽" for g, v in sorted(excluded.items())),
        "", f"## Причины исключения проводок по заказам ({len(stale_ids)} заказов)", "",
        *(f"- {reason.capitalize()} · {money(v)} ₽" for reason, v in sorted(by_reason.items())),
        "", "## Распределение по дням", "",
        (f"Заказов с несовпадающей датой вклада — {len(moved)}. Сумма таких вкладов — {money(moved.total())} ₽. "
         "Эти деньги уже включены в общий остаток. Разница дат влияет на итоги отдельных периодов."),
        "", "## Фактические сверки", "",
    ]
    for count in db.scalars(select(PiggyCashCount).order_by(PiggyCashCount.date)):
        day = parse_date_param(count.date)
        closing = sum((v for d, v in dated[count.resource_group].items() if d <= day), Decimal(0))
        lines.append(f"- {count.date} · {labels.get(count.resource_group, count.resource_group)} · факт {count.amount} ₽ · "
                     f"расчёт {money(closing)} ₽ · разница {count.amount - closing:+.2f} ₽")
    for kind, details in sorted(issues.items()):
        lines.extend(["", f"## {kind} ({len(details)})", "", *sorted(details)])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with Session(engine, autoflush=False) as session:
        if engine.dialect.name == "postgresql":
            session.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        elif engine.dialect.name == "sqlite":
            session.execute(text("PRAGMA query_only=ON"))
            session.execute(text("BEGIN"))
        else:
            raise RuntimeError("Только PostgreSQL или SQLite")
        report = review(session)
    args.output.write_text(report, encoding="utf-8-sig")
