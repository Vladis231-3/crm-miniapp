"""Сверка начислений за услуги без изменения рабочей базы."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session, selectinload

from app.database import engine
from app.main import _booking_deposits, _booking_money_split, _complaints_by_worker
from app.models import (
    Booking,
    BookingAdditionalService,
    DepositMonth,
    DepositTransaction,
    OwnerProfitShare,
    Penalty,
    PiggyBankTransaction,
    Service,
    StockItem,
)


def review(db: Session):
    services = {s.id: s for s in db.scalars(select(Service))}
    _stock = list(db.scalars(select(StockItem)))  # keep catalog in the session identity map
    complaints = _complaints_by_worker(list(db.scalars(select(Penalty))))
    actual = defaultdict(Counter)
    for bid, group, amount in db.execute(select(
        PiggyBankTransaction.booking_id, PiggyBankTransaction.resource_group, PiggyBankTransaction.amount
    ).where(PiggyBankTransaction.transaction_type == "deposit_24percent",
            PiggyBankTransaction.deleted_at.is_(None))):
        actual[bid][group or "general"] += amount
    paid_credit = set(db.scalars(select(OwnerProfitShare.booking_id)))
    paid_credit.update(db.scalars(select(DepositTransaction.booking_id).join(
        DepositMonth, (DepositMonth.client_id == DepositTransaction.client_id) &
                      (DepositMonth.month == func.substr(DepositTransaction.date, 4))
    ).where(DepositTransaction.transaction_type == "wash_deduction", DepositTransaction.amount < 0)))
    bookings = db.scalars(select(Booking).where(
        Booking.status == "completed", Booking.deleted_at.is_(None)
    ).options(selectinload(Booking.worker_links), selectinload(Booking.materials),
              selectinload(Booking.additional_services).selectinload(BookingAdditionalService.worker_links)))
    before, after = Counter(), Counter()
    changes, missing = [], []
    monthly = defaultdict(Counter)
    checked = deferred = without_posting = 0
    for booking in bookings:
        old = actual[booking.id]
        expected = Counter()
        eligible = (booking.payment_settled if booking.payment_type != "credit" else
                    bool(old) or booking.id in paid_credit)
        if eligible:
            ids = [booking.service_id, *(a.service_id for a in booking.additional_services if a.service_id)]
            ids.extend(item.get("serviceId") for item in booking.services or [] if isinstance(item, dict))
            if any(i not in services for i in ids):
                missing.append(f"{booking.date}  {booking.id}  {booking.service}")
                continue
            split = _booking_money_split(db, booking, complaints, allocate_owner_ids=False)
            for amount, group, _ in _booking_deposits(booking, split):
                expected[group] += amount
        else:
            deferred += 1
        checked += 1
        if not old and any(expected.values()):
            without_posting += 1
        before.update(old)
        after.update(expected)
        for group in sorted(set(old) | set(expected)):
            monthly[booking.date[3:]][group] += expected[group] - old[group]
            if old[group] != expected[group]:
                changes.append((booking.date, booking.id, booking.service, group, old[group], expected[group]))
    lines = [
        "Сверка начислений за услуги · " + datetime.now(ZoneInfo("Europe/Moscow")).strftime("%d.%m.%Y %H:%M МСК"),
        f"Проверено завершённых заказов: {checked}. Без основания для начисления: {deferred}.",
        f"Отдельно требуют проверки (услуга отсутствует в справочнике): {len(missing)}.",
        f"Заказов с расхождениями: {len({row[1] for row in changes})}.",
        f"Из них заказов с расчётным вкладом и без действующего начисления: {without_posting}.",
        "Факт — действующие проводки за услуги. Расчёт — по действующим настройкам. Суммы в рублях.",
        "Ручные внесения, расходы, сверки и возвраты за материалы в сравнении не участвуют.",
        "", "Копилка | Факт | Расчёт | Разница",
    ]
    for group in sorted(set(before) | set(after)):
        lines.append(f"{group} | {before[group]:.2f} | {after[group]:.2f} | {after[group]-before[group]:+.2f}")
    lines += ["", "Разница по месяцам, ₽", "Месяц | Мойка | Детейлинг | Общая"]
    for month, totals in sorted(monthly.items(), key=lambda pair: pair[0][3:] + pair[0][:2]):
        lines.append(f"{month or 'Без даты'} | {totals['wash']:+.2f} | {totals['detailing']:+.2f} | {totals['general']:+.2f}")
    lines += ["", "Дата | Заказ | Услуга | Копилка | Факт | Расчёт | Разница"]
    for day, bid, service, group, old, new in sorted(changes, key=lambda r: (r[0][6:], r[0][3:5], r[0][:2], r[1], r[3])):
        lines.append(f"{day} | {bid} | {service} | {group} | {old:.2f} | {new:.2f} | {new-old:+.2f}")
    return "\n".join(lines + ["", "Отсутствующие услуги", *missing]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with Session(engine, autoflush=False) as session:
        if engine.dialect.name == "postgresql":
            session.execute(text("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"))
        else:
            session.execute(text("PRAGMA query_only=ON"))
        report = review(session)
    args.output.write_text(report, encoding="utf-8-sig")
