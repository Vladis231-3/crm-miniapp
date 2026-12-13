"""Копилка: правка уже завершённой записи пересчитывает вклады.

Баг (прод, ноябрь 2026): у услуг «от N ₽» цену ставят после завершения, а
вклад в копилку оставался по цене на момент завершения (скол 3000 ₽ → 480 ₽,
т.е. 24% от прежних 2000). Ветка сверки в PATCH /api/bookings была
недостижима, эндпоинты допов копилку не сверяли вообще.

Проверяет:
- PATCH цены завершённой оплаченной записи → вклад и pending-доли по новой цене,
  один основной вклад, повтор тем же значением ничего не меняет;
- правка без денежных полей (заметка) вклад не пересчитывает, даже если
  настройки услуги сменились после завершения;
- доп к завершённой записи → вклад допа; удаление допа → вклад уходит;
- неоплаченная завершённая запись: правка цены вклада не создаёт;
- завершили → отменили: вклад не виден ни в отчётах, ни в списке операций;
  снова завершили → вклад снова считается;
- recalc-money?dateFrom= трогает только записи с этой даты; dryRun откатывает.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
import urllib.parse
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select


def reset_app_modules() -> None:
    for name in list(sys.modules):
        if (
            name == "app"
            or name.startswith(("app.", "backend.app."))
            or name == "backend.app"
            or name == "bot"
        ):
            del sys.modules[name]


def build_init_data(telegram_id: str) -> str:
    return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})


class PiggyCompletedEditResyncTests(unittest.TestCase):
    OWNER_TG_ID = "778101"
    ADMIN_TG_ID = "778102"

    def setUp(self) -> None:
        data_dir = Path(__file__).resolve().parents[1] / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        self.db_path = data_dir / f"test_suite_{uuid4().hex}.sqlite3"
        os.environ["DATABASE_URL"] = f"sqlite:///{self.db_path.as_posix()}"
        os.environ["APP_ENV"] = "development"
        os.environ["APP_SECRET"] = "test-secret"
        os.environ["CRON_SECRET"] = "test-cron-secret"
        os.environ["ALLOW_DEMO_SEED_DATA"] = "true"
        os.environ["RUN_EMBEDDED_BOT"] = "false"
        os.environ["ALLOW_INSECURE_CLIENT_AUTH"] = "true"
        os.environ["TELEGRAM_BOT_TOKEN"] = "123456:test-bot-token"
        os.environ["TELEGRAM_DELIVERY_MODE"] = "polling"
        os.environ["SYNC_TELEGRAM_WEBHOOK"] = "false"
        os.environ["TELEGRAM_WEBHOOK_PATH"] = "/api/telegram/webhook"
        os.environ.pop("WEBAPP_URL", None)

        reset_app_modules()
        from app.main import app

        self.client_manager = TestClient(app)
        self.client = self.client_manager.__enter__()
        self._set_staff_telegram_ids()
        self.owner = {"Authorization": build_init_data(self.OWNER_TG_ID)}
        self.admin = {"Authorization": build_init_data(self.ADMIN_TG_ID)}
        self.service_id = self._make_detailing_service()
        self._slot = 8

    def tearDown(self) -> None:
        if hasattr(self, "client_manager"):
            self.client_manager.__exit__(None, None, None)
        try:
            from app.database import engine
        except ModuleNotFoundError:
            pass
        else:
            engine.dispose()
        reset_app_modules()
        if self.db_path.exists():
            self.db_path.unlink()

    # ── helpers ──────────────────────────────────────────────────────────

    def _set_staff_telegram_ids(self) -> None:
        from app.database import SessionLocal
        from app.models import StaffUser

        with SessionLocal() as db:
            for item in db.scalars(select(StaffUser)).all():
                if item.login == "owner":
                    item.telegram_chat_id = self.OWNER_TG_ID
                elif item.login == "admin":
                    item.telegram_chat_id = self.ADMIN_TG_ID
            db.commit()

    @staticmethod
    def _today() -> str:
        # Локальный день, как у записей CRM (date.today() в бэкенде).
        return date.today().strftime("%d.%m.%Y")  # noqa: DTZ011

    def _make_detailing_service(self) -> str:
        from app.database import SessionLocal
        from app.models import Service

        sid = f"svc-det-{uuid4().hex[:8]}"
        with SessionLocal() as db:
            db.add(
                Service(
                    id=sid,
                    name="Ремонт скола (тест)",
                    category="Детейлинг",
                    price=1000,
                    duration=60,
                    resource_group="detailing",
                )
            )
            db.commit()
        return sid

    def _create_completed(self, *, price: int, settled: bool = True) -> str:
        self._slot += 1
        response = self.client.post(
            "/api/bookings",
            headers=self.owner,
            json={
                "clientId": "",
                "clientName": "Клиент Скол",
                "clientPhone": f"+7 (999) 555-{self._slot:02d}-{self._slot:02d}",
                "service": "Ремонт скола (тест)",
                "serviceId": self.service_id,
                "date": self._today(),
                "time": f"{self._slot:02d}:00",
                "duration": 60,
                "price": price,
                "status": "completed",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Детейлинг 1",
                "paymentType": "transfer",
                "paymentSettled": settled,
                "car": "Kia Rio",
                "plate": "A001AA",
                "notes": "",
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()["id"]

    def _patch(self, booking_id: str, body: dict) -> dict:
        response = self.client.patch(f"/api/bookings/{booking_id}", headers=self.owner, json=body)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _deposits(self, booking_id: str) -> list[tuple[str, str, int]]:
        """Живые вклады записи: (main|dop, банк, сумма)."""
        from app.database import SessionLocal
        from app.main import ASVC_PIGGY_PURPOSE_PREFIX
        from app.models import PiggyBankTransaction

        with SessionLocal() as db:
            rows = db.scalars(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id == booking_id,
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                    PiggyBankTransaction.deleted_at.is_(None),
                )
            ).all()
            return sorted(
                (
                    "dop" if (t.purpose or "").startswith(ASVC_PIGGY_PURPOSE_PREFIX) else "main",
                    t.resource_group,
                    int(t.amount),
                )
                for t in rows
            )

    def _owner_shares_total(self, booking_id: str) -> int:
        from app.database import SessionLocal
        from app.models import OwnerProfitShare

        with SessionLocal() as db:
            return sum(
                int(s.amount or 0)
                for s in db.scalars(
                    select(OwnerProfitShare).where(OwnerProfitShare.booking_id == booking_id)
                ).all()
            )

    def _piggy(self) -> dict:
        response = self.client.get("/api/owner/piggy-bank", headers=self.owner)
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _live_tx_ids(self) -> set[str]:
        from app.database import SessionLocal
        from app.main import _live_piggy_transactions

        with SessionLocal() as db:
            return {t.id for t in _live_piggy_transactions(db)}

    def _deposit_ids(self, booking_id: str) -> set[str]:
        from app.database import SessionLocal
        from app.models import PiggyBankTransaction

        with SessionLocal() as db:
            return set(
                db.scalars(
                    select(PiggyBankTransaction.id).where(
                        PiggyBankTransaction.booking_id == booking_id,
                        PiggyBankTransaction.transaction_type == "deposit_24percent",
                        PiggyBankTransaction.deleted_at.is_(None),
                    )
                ).all()
            )

    # ── tests ────────────────────────────────────────────────────────────

    def test_move_preserves_frozen_amounts_and_moves_accruals(self) -> None:
        from app.database import SessionLocal
        from app.date_utils import parse_dmy
        from app.models import Service

        bid = self._create_completed(price=2000)
        ids = self._deposit_ids(bid)
        with SessionLocal() as db:
            db.get(Service, self.service_id).piggy_pay_type = "none"
            db.commit()
        new_day = (parse_dmy(self._today()) + timedelta(days=1)).strftime("%d.%m.%Y")
        self._patch(bid, {"date": new_day})
        card = self._piggy()
        self.assertEqual(self._deposit_ids(bid), ids)
        self.assertEqual([(t["date"], t["amount"]) for t in card["transactions"]
                          if t["id"] in ids], [(new_day, 480)])
        self.assertEqual({s["date"] for s in card["ownerProfitShares"] if s["bookingId"] == bid}, {new_day})
        self.assertEqual(self._owner_shares_total(bid), 920)

    def test_cancelled_deposit_not_in_wallet(self) -> None:
        bid = self._create_completed(price=2000)
        self._patch(bid, {"status": "cancelled"})
        wallet = self.client.get("/api/owner/wallet", headers=self.owner).json()
        self.assertEqual(wallet["piggyBankBalance"], self._piggy()["balance"])

    def test_unsettle_then_reprice_then_pay_rebuilds_pending(self) -> None:
        bid = self._create_completed(price=2000)
        self._patch(bid, {"paymentSettled": False})
        self.assertEqual(self._owner_shares_total(bid), 0)
        self.assertEqual(self._deposits(bid), [])
        url = f"/api/owner/bookings/{bid}/money-split"
        detail = self.client.get(url, headers=self.owner).json()
        self.assertEqual(detail["ownersTotal"], 0)
        self.assertEqual(detail["ownersTotalAuto"], 920)
        self._patch(bid, {"price": 3000})
        self._patch(bid, {"paymentSettled": True})
        self.assertEqual(self._owner_shares_total(bid), 1380)
        self.assertEqual(self._deposits(bid), [("main", "detailing", 720)])

    def test_partial_payout_counted_once_and_protected_on_edit(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        oid = self.client.get(url, headers=self.owner).json()["ownerShares"][0]["ownerId"]
        response = self.client.post("/api/owner/owners/pay-salary", headers=self.owner,
                                    json={"ownerId": oid, "amount": 100.50})
        self.assertEqual(response.status_code, 200, response.text)
        p = self._piggy()
        self.assertEqual((p["ownerProfitTotal"], p["ownerProfitPaid"], p["ownerProfitBalance"]),
                         (920, 100.5, 819.5))
        edit = self.client.put(url, headers=self.owner, json={"owners": [{"ownerId": oid, "amount": 300}]})
        self.assertEqual(edit.status_code, 400, edit.text)
        self._patch(bid, {"paymentSettled": False})
        self.assertEqual(self._piggy()["ownerProfitBalance"], 0)
        self._patch(bid, {"paymentSettled": True})
        self.assertEqual(self._piggy()["ownerProfitBalance"], 819.5)

    def test_manual_split_reserves_outsource_payment(self) -> None:
        bid = self._create_completed(price=2000)
        extra = self.client.post(f"/api/bookings/{bid}/additional-services", headers=self.owner, json={
            "name": "Полировка", "price": 500, "duration": 30, "isOutsource": True,
            "outsourceAmount": 250, "workers": [],
        })
        self.assertEqual(extra.status_code, 200, extra.text)
        url = f"/api/owner/bookings/{bid}/money-split"
        detail = self.client.get(url, headers=self.owner).json()
        available = detail["price"] - detail["masterTotal"] - detail["ownersTotal"] - 250
        edit = self.client.put(url, headers=self.owner, json={"piggyDeposit": available + 1})
        self.assertEqual(edit.status_code, 400, edit.text)
        self.assertEqual(self.client.get(url, headers=self.owner).json()["piggyDeposit"], detail["piggyDeposit"])
        valid = self.client.put(url, headers=self.owner, json={"piggyDeposit": available})
        self.assertEqual(valid.status_code, 200, valid.text)
        self.assertEqual(valid.json()["piggyDeposit"], available)

    def test_manual_split_preserves_unrelated_expense(self) -> None:
        from app.database import SessionLocal
        from app.models import Expense

        bid = self._create_completed(price=2000)
        with SessionLocal.begin() as db:
            db.add(Expense(id="cleaning", title="Уборка", category="Уборка", date=self._today(),
                           booking_id=bid, resource_group="detailing", amount=123))
        edit = self.client.put(f"/api/owner/bookings/{bid}/money-split", headers=self.owner,
                               json={"materialsCost": 100})
        self.assertEqual(edit.status_code, 200, edit.text)
        with SessionLocal() as db:
            self.assertEqual(db.get(Expense, "cleaning").amount, 123)

    def test_manual_split_unpaid_booking_has_no_payable_shares(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        oid = self.client.get(url, headers=self.owner).json()["ownerShares"][0]["ownerId"]
        self._patch(bid, {"paymentSettled": False})
        edit = self.client.put(url, headers=self.owner, json={"owners": [{"ownerId": oid, "amount": 200}]})
        self.assertEqual(edit.status_code, 400, edit.text)
        self.assertEqual(self._owner_shares_total(bid), 0)
        self.assertEqual(self._deposits(bid), [])

    def test_manual_split_keeps_kopecks_in_owner_share(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        before = self.client.get(url, headers=self.owner).json()
        self.assertIs(type(before["ownersTotal"]), int)
        oid = before["ownerShares"][0]["ownerId"]
        edit = self.client.put(url, headers=self.owner, json={"owners": [{"ownerId": oid, "amount": 123.45}]})
        self.assertEqual(edit.status_code, 200, edit.text)
        after = self.client.get(url, headers=self.owner).json()
        self.assertEqual(after["ownerByOwner"][oid], 123.45)
        self.assertEqual(after["ownersTotal"], 583.45)
        self.assertEqual(self._piggy()["ownerProfitBalance"], 583.45)

    def test_partial_owner_edit_cannot_overallocate(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        shares = self.client.get(url, headers=self.owner).json()["ownerShares"]
        self.assertGreater(len(shares), 1)
        edit = self.client.put(url, headers=self.owner,
                               json={"owners": [{"ownerId": shares[0]["ownerId"], "amount": 920}]})
        self.assertEqual(edit.status_code, 400, edit.text)
        self.assertEqual(self._owner_shares_total(bid), 920)

    def test_same_worker_payload_preserves_manual_earnings(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        link = self.client.get(url, headers=self.owner).json()["workers"][0]["linkId"]
        response = self.client.put(f"/api/payroll/booking-workers/{link}/override-earned",
                                   headers=self.owner, json={"overrideEarned": 1700})
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._deposits(bid), [("main", "detailing", 300)])
        self._patch(bid, {"notes": "Текст", "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}]})
        self.assertEqual(self._deposits(bid), [("main", "detailing", 300)])
        self.assertEqual(self.client.get(url, headers=self.owner).json()["masterTotal"], 1700)

    def test_price_below_manual_earnings_is_rejected_atomically(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/owner/bookings/{bid}/money-split"
        link = self.client.get(url, headers=self.owner).json()["workers"][0]["linkId"]
        response = self.client.put(f"/api/payroll/booking-workers/{link}/override-earned",
                                   headers=self.owner, json={"overrideEarned": 1700})
        self.assertEqual(response.status_code, 200, response.text)
        patch = self.client.patch(f"/api/bookings/{bid}", headers=self.owner, json={"price": 1000})
        self.assertEqual(patch.status_code, 400)
        self.assertEqual(self.client.get(url, headers=self.owner).json()["price"], 2000)
        self.assertEqual(self._deposits(bid), [("main", "detailing", 300)])

    def test_price_below_added_services_cannot_overallocate(self) -> None:
        bid = self._create_completed(price=2000)
        extra = self.client.post(f"/api/bookings/{bid}/additional-services", headers=self.owner, json={
            "name": "Полировка", "price": 1500, "duration": 30,
            "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
        })
        self.assertEqual(extra.status_code, 200, extra.text)
        patch = self.client.patch(f"/api/bookings/{bid}", headers=self.owner, json={"price": 1000})
        self.assertEqual(patch.status_code, 400)
        self.assertEqual(self._deposits(bid), [("dop", "detailing", 360), ("main", "detailing", 480)])

    def test_outsourced_extra_checks_whole_line_on_create_and_patch(self) -> None:
        bid = self._create_completed(price=2000)
        url = f"/api/bookings/{bid}/additional-services"
        body = {"name": "Полировка", "price": 500, "duration": 30, "isOutsource": True,
                "outsourceAmount": 250, "workers": []}
        good = self.client.post(url, headers=self.owner, json=body)
        self.assertEqual(good.status_code, 200, good.text)
        extra_id = good.json()["additionalServices"][0]["id"]
        for change in ({"price": -100}, {"price": 100}, {"outsourceAmount": -1}):
            with self.subTest(change=change):
                create = self.client.post(url, headers=self.owner, json={**body, **change})
                edit = self.client.patch(f"{url}/{extra_id}", headers=self.owner, json=change)
                self.assertIn(create.status_code, (400, 422))
                self.assertIn(edit.status_code, (400, 422))

    def test_price_raised_after_completion_resyncs_deposit_and_owner_shares(self) -> None:
        booking_id = self._create_completed(price=2000)
        # База 2000, мастер 30% = 600, копилка 24% = 480, владельцам 920.
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 480)])
        self.assertEqual(self._owner_shares_total(booking_id), 920)

        self._patch(booking_id, {"price": 3000})
        # Мастер 900, копилка 720, владельцам 1380.
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 720)])
        self.assertEqual(self._owner_shares_total(booking_id), 1380)

        # Повтор тем же значением — без дублей и изменений.
        self._patch(booking_id, {"price": 3000})
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 720)])
        self.assertEqual(self._owner_shares_total(booking_id), 1380)

    def test_worker_percent_change_resyncs_owner_shares_same_workers_do_not(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        booking_id = self._create_completed(price=2000)
        self.assertEqual(self._owner_shares_total(booking_id), 920)
        # Настройки услуги сменились после завершения: лишний пересчёт сразу виден.
        with SessionLocal() as db:
            svc = db.get(Service, self.service_id)
            svc.piggy_pay_type = "fixed"
            svc.piggy_pay_value = 100
            db.commit()

        # Те же мастера (фронт шлёт их при каждой правке) — запись не пересчитывается.
        same = [{"workerId": "w1", "workerName": "Иван", "percent": 30}]
        self._patch(booking_id, {"workers": same, "notes": "без изменений"})
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 480)])
        self.assertEqual(self._owner_shares_total(booking_id), 920)

        # Мастер 50% = 1000, копилка — фикс 100 по текущим настройкам, владельцам 900.
        self._patch(booking_id, {"workers": [{"workerId": "w1", "workerName": "Иван", "percent": 50}]})
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 100)])
        self.assertEqual(self._owner_shares_total(booking_id), 900)

    def test_note_edit_keeps_frozen_deposit_after_service_settings_change(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        booking_id = self._create_completed(price=2000)
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 480)])

        with SessionLocal() as db:
            svc = db.get(Service, self.service_id)
            svc.piggy_pay_type = "fixed"
            svc.piggy_pay_value = 100
            db.commit()

        self._patch(booking_id, {"notes": "клиент доволен"})
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 480)])

    def test_additional_service_on_completed_booking_adds_and_removes_its_deposit(self) -> None:
        booking_id = self._create_completed(price=2000)
        response = self.client.post(
            f"/api/bookings/{booking_id}/additional-services",
            headers=self.owner,
            json={
                "name": "Полировка фары",
                "price": 1000,
                "duration": 30,
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        # Основная услуга не меняется. Стандартный вклад допуслуги 24% от 1000.
        self.assertEqual(
            self._deposits(booking_id),
            [("dop", "detailing", 240), ("main", "detailing", 480)],
        )

        asvc_id = response.json()["additionalServices"][0]["id"]
        response = self.client.patch(
            f"/api/bookings/{booking_id}/additional-services/{asvc_id}",
            headers=self.owner,
            json={"price": 2000},
        )
        self.assertEqual(response.status_code, 200, response.text)
        # При изменении цены допуслуги до 2000 вклад вырастает до 480.
        self.assertEqual(
            self._deposits(booking_id),
            [("dop", "detailing", 480), ("main", "detailing", 480)],
        )

        response = self.client.delete(
            f"/api/bookings/{booking_id}/additional-services/{asvc_id}", headers=self.owner
        )
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 480)])

    def test_two_same_name_additional_services_keep_both_deposits(self) -> None:
        # Прод 03.11: два допа «Мойка днища на подъемнике» — сверка склеивала
        # их по purpose и теряла один вклад.
        booking_id = self._create_completed(price=2000)
        for price in (1000, 500):
            response = self.client.post(
                f"/api/bookings/{booking_id}/additional-services",
                headers=self.owner,
                json={
                    "name": "Мойка днища",
                    "price": price,
                    "duration": 30,
                    "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                },
            )
            self.assertEqual(response.status_code, 200, response.text)
        # Две самостоятельные строки в группе детейлинга по 24% от цены каждой.
        expected_dops = [("dop", "detailing", 120), ("dop", "detailing", 240)]
        self.assertEqual(self._deposits(booking_id), expected_dops + [("main", "detailing", 480)])

        # Цена основной услуги 2000 → 3000 (итог записи 3500 → 4500).
        self._patch(booking_id, {"price": 4500})
        self.assertEqual(self._deposits(booking_id), expected_dops + [("main", "detailing", 720)])

    def test_unpaid_completed_booking_price_edit_creates_no_deposit(self) -> None:
        booking_id = self._create_completed(price=2000, settled=False)
        self.assertEqual(self._deposits(booking_id), [])
        self._patch(booking_id, {"price": 3000})
        self.assertEqual(self._deposits(booking_id), [])
        # Отметили оплату — вклад по актуальной цене.
        self._patch(booking_id, {"paymentSettled": True})
        self.assertEqual(self._deposits(booking_id), [("main", "detailing", 720)])

    def test_cancelled_after_completion_hidden_in_reports_and_list(self) -> None:
        booking_id = self._create_completed(price=2000)
        deposit_ids = self._deposit_ids(booking_id)
        self.assertEqual(len(deposit_ids), 1)
        net_before = float(self._piggy()["detailing"]["netPiggy"])

        self._patch(booking_id, {"status": "cancelled"})
        piggy = self._piggy()
        listed = {t["id"] for t in piggy["transactions"]}
        self.assertFalse(deposit_ids & listed, "вклад отменённой записи не в списке операций")
        self.assertFalse(deposit_ids & self._live_tx_ids(), "и не в отчётах")
        self.assertAlmostEqual(float(piggy["detailing"]["netPiggy"]), net_before - 480, places=2)

        self._patch(booking_id, {"status": "completed"})
        piggy = self._piggy()
        listed = {t["id"] for t in piggy["transactions"]}
        self.assertTrue(deposit_ids <= listed)
        self.assertTrue(deposit_ids <= self._live_tx_ids())
        self.assertAlmostEqual(float(piggy["detailing"]["netPiggy"]), net_before, places=2)

    def test_recalc_money_date_from_touches_only_newer_bookings(self) -> None:
        from app.database import SessionLocal
        from app.models import Booking, PiggyBankTransaction

        old_id = self._create_completed(price=2000)
        new_id = self._create_completed(price=2000)
        # Застрявшие вклады: портим суммы, старой записи ставим прошлую дату.
        with SessionLocal() as db:
            db.get(Booking, old_id).date = "01.01.2020"
            for tx in db.scalars(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id.in_([old_id, new_id]),
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                )
            ).all():
                tx.amount = 1
            db.commit()

        url = f"/api/admin/maintenance/recalc-money?dateFrom={self._today()}"
        dry = self.client.post(url + "&dryRun=true", headers=self.owner)
        self.assertEqual(dry.status_code, 200, dry.text)
        self.assertEqual(self._deposits(new_id), [("main", "detailing", 1)], "dryRun откатывает")

        applied = self.client.post(url + "&dryRun=false", headers=self.owner)
        self.assertEqual(applied.status_code, 200, applied.text)
        self.assertEqual(self._deposits(new_id), [("main", "detailing", 480)])
        self.assertEqual(self._deposits(old_id), [("main", "detailing", 1)], "раньше dateFrom не трогаем")

        bad = self.client.post(
            "/api/admin/maintenance/recalc-money?dateFrom=31/10/2026", headers=self.owner
        )
        self.assertEqual(bad.status_code, 422, bad.text)


if __name__ == "__main__":
    unittest.main()
