"""Прибыль в архиве и обеих выгрузках на одинаковых границах периода."""

import re
from decimal import Decimal
from io import BytesIO

import pytest
from openpyxl import load_workbook
from sqlalchemy import select

from .integrity_fixtures import (
    BOOKING,
    crm_fixture,
    make_material_booking,
    post,
    template_fixture,
)

__all__ = ["crm_fixture", "template_fixture"]


def parse_money(value):
    text = re.sub(r"[^\d,.-]+", "", str(value).replace("руб.", ""))
    return Decimal(text.replace(",", "."))


@pytest.fixture
def check_period(crm, monkeypatch):
    from app import exports

    rendered = []
    original = exports._render_pdf_report

    def render(data):
        rendered.append({row.label: row.value for row in data.metrics})
        return original(data)

    monkeypatch.setattr(exports, "_render_pdf_report", render)

    def verify(start, end, profit, materials):
        params = {"date_from": start, "date_to": end}
        archive = crm.api.get("/api/owner/archive", params=params)
        report = crm.api.get("/api/owner/exports/report", params=params)
        pdf = crm.api.get("/api/owner/exports/pdf", params=params)
        assert archive.status_code == report.status_code == pdf.status_code == 200
        assert pdf.content.startswith(b"%PDF-") and pdf.content.rstrip().endswith(b"%%EOF")
        assert len(rendered) == 1
        wb = load_workbook(BytesIO(report.content), read_only=True, data_only=True)
        try:
            rows = {r[0]: r[1] for r in wb["Сводка"].iter_rows(values_only=True) if len(r) >= 2 and r[0]}
        finally:
            wb.close()
        assert archive.json()["summary"]["profit"] == profit
        for metrics in (rows, rendered.pop()):
            assert parse_money(metrics["Прибыль"]) == profit
            assert parse_money(metrics["Материалы по заказам"]) == materials

    return verify


def test_reports_follow_booking_after_override_move_and_delete(crm, check_period):
    bid, lines = make_material_booking(crm)
    url = f"/api/bookings/{bid}"
    first, next_day = BOOKING["date"], "15.01.2030"
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    check_period(first, first, 800, 200)
    assert crm.api.patch(url, json={"materials": [{**lines[0], "qty": 4}]}).status_code == 409
    check_period(first, first, 800, 200)

    split = f"/api/owner/bookings/{bid}/money-split"
    assert crm.api.put(split, json={"materialsCost": 325}).status_code == 200
    check_period(first, first, 675, 325)
    assert crm.api.put(split, json={}).status_code == 200
    assert crm.api.patch(url, json={"date": next_day}).status_code == 200
    check_period(first, first, 0, 0)
    check_period(next_day, next_day, 800, 200)
    check_period(first, next_day, 800, 200)
    assert crm.api.delete(url).status_code == 200
    check_period(first, first, 0, 0)
    check_period(next_day, next_day, 0, 0)
    check_period(first, next_day, 0, 0)


def test_reports_keep_historical_norm_without_stock_write_off(crm, check_period):
    with crm.db.begin() as db:
        db.get(crm.m.Service, "s1").material_consumption = 200
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    response = crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True})
    assert response.status_code == 200
    with crm.db.begin() as db:
        db.get(crm.m.Service, "s1").material_consumption = 475
    check_period(BOOKING["date"], BOOKING["date"], 800, 200)


def test_deposit_export_filters_calendar_dates_but_keeps_all_time_balance(crm):
    from .integrity_fixtures import BASE

    with crm.db.begin() as db:
        db.get(crm.m.Client, "one").name = "Абонент"
    for day, amount in (
        ("29.12.2029", 10.01), ("31.12.2029", 20.02), ("01.01.2030", 30.03), ("02.02.2030", 40.04),
    ):
        post(crm, BASE + "/topup", {"clientId": "one", "date": day, "amount": amount})
    assert crm.api.patch("/api/clients/one/archive", json={"archived": True}).status_code == 200
    url = "/api/owner/deposits/export-all.xlsx"
    for params, expected in (
        ({"date_from": "31.12.2029", "date_to": "01.01.2030"}, [20.02, 30.03]),
        ({"date_from": "2029-12-31", "date_to": "2030-01-01"}, [20.02, 30.03]),
        ({"date_from": "2030-01-01"}, [30.03, 40.04]),
        ({"date_to": "31.12.2029"}, [10.01, 20.02]),
        ({}, [10.01, 20.02, 30.03, 40.04]),
    ):
        response = crm.api.get(url, params=params)
        assert response.status_code == 200
        wb = load_workbook(BytesIO(response.content), read_only=True, data_only=True)
        try:
            assert [r[-1] for r in wb["Клиенты"].values if r[0] == "Абонент"] == [100.1]
            assert [r[4] for r in wb["Движения"].values if r[1] == "Абонент"] == expected
        finally:
            wb.close()
    response = crm.api.get(BASE + "/export.xlsx")
    assert response.status_code == 200
    wb = load_workbook(BytesIO(response.content), read_only=True, data_only=True)
    try:
        summary = dict(wb["Сводка"].values)
        assert parse_money(summary["Баланс депозита"]) == Decimal("100.10")
    finally:
        wb.close()
    for params in ({"date_to": "31.02.2030"}, {"date_from": "01.02.2030", "date_to": "2029-12-31"}):
        assert crm.api.get(url, params=params).status_code == 422


@pytest.mark.parametrize(("zone", "expected"), [("Europe/Moscow", 20), ("UTC", 30)])
def test_earnings_and_exports_use_same_branch_clock(crm, monkeypatch, zone, expected):
    from dataclasses import replace
    from datetime import UTC, date, datetime
    from types import SimpleNamespace

    from app import complaints, exports

    monkeypatch.setenv("APP_TIMEZONE", zone)
    monkeypatch.setattr(crm.main, "settings", replace(crm.main.settings, app_timezone=zone))
    start = datetime(2029, 12, 31, 21, tzinfo=UTC)
    finish = datetime(2029, 12, 31, 22, tzinfo=UTC)
    items = [SimpleNamespace(created_at=start, active_until=finish) for _ in range(3)]
    for day in ("01.01.2030", "2030-01-01"):
        assert complaints.adjusted_booking_percent(
            30, items, date_value=day, time_value="00:15",
        ) == expected
        assert complaints.adjusted_booking_percent(
            30, items, date_value=day, time_value="01:00",
        ) == 30
    wall = exports._booking_datetime(SimpleNamespace(date="01.01.2030", time="00:15"))
    assert exports._format_datetime(wall) == "01.01.2030 00:15"
    local = date(2030, 1, 1) if zone == "Europe/Moscow" else date(2029, 12, 31)
    for stamp in (start, start.replace(tzinfo=None)):
        assert crm.main._piggy_tx_local_date(stamp) == local
        assert exports._format_timestamp(stamp) == crm.main._format_local_datetime(stamp)
        assert exports._format_timestamp(stamp).startswith(local.strftime("%d.%m.%Y"))


@pytest.mark.parametrize("kind", ["report", "pdf", "piggy-bank"])
def test_dynamic_export_routes_and_telegram_status(crm, monkeypatch, kind):
    """Формируем настоящие файлы, только внешняя отправка заменена перехватчиком."""
    with crm.db.begin() as db:
        owners = crm.main._all_active_owners(db)
        assert len(owners) == 2
        for n, owner in enumerate(owners):
            owner.telegram_chat_id = str(10001 + n)
        addresses = {owner.id: owner.telegram_chat_id for owner in owners}
    deliveries = []
    failing = set()

    def send(chat, *, file_name, content, mime_type, caption):
        deliveries.append((chat, file_name, content, mime_type))
        if chat in failing:
            raise OSError("external error not for the response")

    monkeypatch.setattr(crm.main, "send_telegram_document", send)
    url = f"/api/owner/exports/{kind}"
    params = {"date_from": "01.01.2030", "date_to": "14.01.2030"}
    direct = crm.api.get(url, params=params)
    assert direct.status_code == 200 and not deliveries
    signature = b"%PDF-" if kind == "pdf" else b"PK"
    assert direct.content.startswith(signature)
    for count in (0, 1, 2):
        failing = {"10001", "10002"} if count == 2 else ({"10001"} if count else set())
        deliveries.clear()
        result = crm.api.post(url + "/telegram", params=params)
        assert result.status_code == (207 if count == 1 else 200)
        assert all(value not in result.text for value in ("external error", "OSError:"))
        assert sorted(row[0] for row in deliveries) == ["10001", "10002"]
        for _, name, content, mime in deliveries:
            assert name.endswith(".pdf" if kind == "pdf" else ".xlsx")
            assert content.startswith(signature) and mime == direct.headers["content-type"].split(";")[0]
        with crm.db() as db:
            notice = crm.m.Notification
            for key, chat in addresses.items():
                current = db.scalar(select(notice.message).where(
                    notice.recipient_role == "owner", notice.recipient_id == key,
                ).order_by(notice.created_at.desc()).limit(1))
                if chat in failing:
                    assert current.endswith("Telegram не подтвердил отправку файла.")
                else:
                    assert current.endswith("Файл отправлен в Telegram.")
        body = result.json()
        if count == 1:
            assert body["delivered"] == body["failed"] == 1
        else:
            assert body["telegramSent"] == (count == 0)
            if count == 2:
                assert "не отправлен" in body["message"] and "нет получателей" not in body["message"]
    crm.actor.update(role="worker", actorId="w1")
    deliveries.clear()
    assert crm.api.get(url, params=params).status_code == 403
    assert crm.api.post(url + "/telegram", params=params).status_code == 403
    assert not deliveries


def test_manual_summary_reports_real_transport_error(crm, monkeypatch):
    with crm.db.begin() as db:
        for n, owner in enumerate(crm.main._all_active_owners(db)):
            owner.telegram_chat_id = str(10001 + n)

    def send(*args, **kwargs):
        raise OSError("external error not for the response")

    monkeypatch.setattr(crm.main, "send_telegram_document", send)
    response = crm.api.post("/api/owner/reports/daily/wash/telegram")
    assert response.status_code == 200, response.text
    message = response.json()["message"]
    assert "нет получателей" not in message and "external error" not in message
    assert "не отправлен" in message and "уведомлен" in message
