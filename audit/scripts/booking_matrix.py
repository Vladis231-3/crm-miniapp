"""Варианты формы администратора. Используется из check_web_flows.py --booking-matrix."""

from __future__ import annotations

from datetime import date, timedelta
from itertools import product

LABELS = {
    "completed": "Завершено", "admin_review": "На уточнении",
    "confirmed": "Подтверждена", "scheduled": "Запланировано",
}


def cases():
    return dict(enumerate(product(LABELS, (False, True), (False, True), (False, True)), start=1))


def fill_booking(page, index, case):
    status, phone, clock, paid = case
    day = date(2030, 1, 14) + timedelta(weeks=index)
    name = f"Проверка {index}"
    actual = status if phone or status == "completed" else "admin_review"
    page.get_by_role("button", name="Новая запись", exact=True).first.click()
    page.get_by_placeholder("Введите имя клиента", exact=True).first.fill(name)
    if phone:
        page.get_by_placeholder("+7 (___) ___-__-__", exact=True).first.fill(f"+7999555{index:04d}")
    page.get_by_placeholder("Lada Vesta", exact=True).first.fill("Audi")
    page.get_by_placeholder("Выберите услугу", exact=True).first.click()
    page.get_by_text("Мойка базовая", exact=True).last.click()
    page.locator('input[type="number"]').first.fill("1000")
    page.locator("select").filter(has=page.locator('option[value="completed"]')).last.select_option(status)
    if actual != status:
        page.get_by_text("Без телефона запись сохранится", exact=False).wait_for()
    page.locator('input[type="date"]').last.fill(day.isoformat())
    page.locator("select").filter(has=page.locator('option[value="10:00"]')).last.select_option("10:00" if clock else "")
    page.get_by_role("button", name="Выбрать", exact=True).first.click()
    page.locator('input[type="number"][step="0.00001"]').first.fill("30")
    page.get_by_text("Оплачено", exact=True).last.locator("..").locator("input").set_checked(paid)
    page.get_by_role("button", name="Сохранить без уведомления", exact=True).last.click()
    expected = {
        "clientName": name, "date": day.strftime("%d.%m.%Y"), "time": "10:00" if clock else "",
        "status": actual, "price": 1000, "paymentSettled": paid,
    }
    if not clock and actual != "completed":
        page.get_by_text("Укажите время", exact=False).last.wait_for(timeout=4000)
        return expected, False
    page.get_by_text("Запись сохранена!", exact=True).last.wait_for(timeout=5000)
    text = " ".join(page.locator("body").inner_text().split())
    label = "Оплачено" if paid else "Оплата не отмечена"
    assert f"Запись сохранена! {LABELS[actual]} 1 000 ₽ · {label}" in text, text[-150:]
    return expected, True


def verify_booking(api, session, models, transactions, expected, accepted):
    from sqlalchemy import select

    with session() as db:
        rows = list(db.scalars(select(models.Booking).where(models.Booking.client_name == expected["clientName"])))
        if not accepted:
            assert not transactions and not rows
            return None
        assert len(rows) == len(transactions) == 1
        record, = rows
        sent, saved = transactions[0]
        assert saved["id"] == record.id
        assert all(saved[key] == sent[key] == value for key, value in expected.items()), expected
        assert record.date == expected["date"] and record.time == expected["time"]
        assert record.price == expected["price"] and record.payment_settled == expected["paymentSettled"]
        assert record.status == expected["status"]
        assert len(record.worker_links) == 1 and record.worker_links[0].percent == 30
        history = api.get("/api/auth/session").json()["bookings"]
        row = next(item for item in history if item["id"] == record.id)
        assert all(row[key] == value for key, value in expected.items())
        return record.id, record.worker_links[0].worker_id
