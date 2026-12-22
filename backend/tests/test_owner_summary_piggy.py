from __future__ import annotations

"""D1: строки копилки в Telegram-сводке не должны двоить прочие расходы.

Снято на материалы = только material_withdrawal,
Снято на прочие = только other_withdrawal (раньше прочие входили в обе строки).
"""

from datetime import datetime

from app.exports import build_owner_summary_report
from app.models import Booking, Expense, PiggyBankTransaction, Service


def test_weekly_report_starts_on_saturday_and_scopes_all_money_to_selected_group():
    day = datetime(2026, 12, 11, 18).astimezone()
    booking = _booking_today()
    booking.date = "11.12.2026"
    wash = _tx("wash", "other_withdrawal", -12.75)
    wash.date = booking.date
    other = _tx("det", "manual_deposit", 500)
    other.date, other.resource_group = booking.date, "detailing"
    report = build_owner_summary_report(
        company_name="CRM", bookings=[booking], services=[_service()],
        expenses=[Expense(date=booking.date, amount=400, resource_group="detailing")],
        piggy_transactions=[wash, other], period="weekly", segment="wash", now=day,
    )
    assert "05.12.2026 - 11.12.2026" in report.message
    assert "Расходы: 400" not in report.message
    assert "Баланс: -12.75 руб." in report.message


def test_cash_movement_without_bookings_is_visible_in_summary():
    report = build_owner_summary_report(
        company_name="CRM", bookings=[], services=[],
        piggy_transactions=[_tx("cash", "adjust", 250)], period="daily",
        segment="wash", now=datetime.now().astimezone(),
    )
    assert "Баланс: 250 руб." in report.message


def test_daily_report_reconciles_old_edits_and_stops_at_friday():
    rows = []
    for day, kind, value in [
        ("07.03.2026", "deposit_24percent", 27500.32),
        ("08.03.2026", "material_withdrawal", -1200),
        ("13.03.2026", "deposit_24percent", 5000),
        ("2026-03-13", "manual_deposit", 1000),
        ("13.03.2026", "material_withdrawal", -11000.75),
        ("13.03.2026", "adjust", -1250),
        ("14.03.2026", "deposit_24percent", 3000),
    ]:
        tx = _tx(str(len(rows)), kind, value)
        tx.date = day
        rows.append(tx)
    report = build_owner_summary_report(
        company_name="CRM", bookings=[], services=[], piggy_transactions=rows,
        period="daily", segment="wash", now=datetime(2026, 3, 13, 23).astimezone(),
    )
    assert "На начало периода: 26 300.32 руб." in report.message
    assert "Внесено в копилку: +1 000 руб." in report.message
    assert "Без корректировок периода: 21 299.57 руб." in report.message
    assert "Корректировки: -1 250 руб." in report.message
    assert "Баланс: 20 049.57 руб." in report.message
    assert "23 049.57" not in report.message


def _booking_today() -> Booking:
    today = datetime.now().astimezone().strftime("%d.%m.%Y")
    return Booking(
        id="b-tg-1",
        service_id="s1",
        service="Мойка базовая",
        date=today,
        time="11:00",
        price=10000,
        status="completed",
        client_name="Проверка",
    )


def _service() -> Service:
    return Service(id="s1", name="Мойка базовая", category="Мойка", price=10000)


def _tx(tx_id: str, kind: str, amount: float) -> PiggyBankTransaction:
    today = datetime.now().astimezone().strftime("%d.%m.%Y")
    return PiggyBankTransaction(
        id=tx_id,
        amount=amount,
        transaction_type=kind,
        purpose="Проверка",
        date=today,
        resource_group="wash",
    )


def test_other_withdrawal_not_doubled_in_materials_line() -> None:
    report = build_owner_summary_report(
        company_name="Тест",
        bookings=[_booking_today()],
        services=[_service()],
        piggy_transactions=[
            _tx("pb-1", "material_withdrawal", -1000),
            _tx("pb-2", "other_withdrawal", -500),
        ],
        period="daily",
        segment="wash",
        now=datetime.now().astimezone(),
    )
    lines = report.message.splitlines()
    materials = next(line for line in lines if "Снято на материалы" in line)
    other = next(line for line in lines if "Снято на прочие" in line)
    assert "1 000" in materials, materials
    assert "500" not in materials, materials
    assert "500" in other, other

def test_telegram_profit_excludes_outsource_without_other_movements() -> None:
    booking = _booking_today()
    booking.price = 1000
    booking.is_outsource = True
    booking.outsource_amount = 900
    report = build_owner_summary_report(
        company_name="Тест",
        bookings=[booking],
        services=[_service()],
        period="daily",
        segment="wash",
        now=datetime.now().astimezone(),
    )
    assert "Прибыль: 100 руб." in report.message.splitlines()
