from __future__ import annotations

import json
import os
import unittest
import urllib.parse
from datetime import UTC, datetime, timedelta
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select

if __package__:
    from .isolation import branch_now, new_database_path, reset_app_modules
else:
    from isolation import branch_now, new_database_path, reset_app_modules


def build_init_data(telegram_id: str) -> str:
    """Build Telegram init data that passes insecure validation (no HMAC)."""
    return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})


class BookingMoneySplitTests(unittest.TestCase):
    ADMIN_TG_ID = "777011"
    WORKER_TG_ID = "777012"
    OWNER_TG_ID = "777013"

    def setUp(self) -> None:
        self.db_path = new_database_path(self)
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
        os.environ["PERMANENT_TELEGRAM_OWNERS"] = json.dumps(
            [
                {"id": "owner-tg-1", "login": "owner-tg-1", "telegram_id": "77701301", "name": "Владелец ТГ 1"},
                {"id": "owner-tg-2", "login": "owner-tg-2", "telegram_id": "77701302", "name": "Владелец ТГ 2"},
            ]
        )

        self.restart_app()
        self._set_staff_telegram_ids()
        self.admin_token = build_init_data(self.ADMIN_TG_ID)
        self.worker_token = build_init_data(self.WORKER_TG_ID)
        self.owner_token = build_init_data(self.OWNER_TG_ID)

    def tearDown(self) -> None:
        self.shutdown_app()
        reset_app_modules()
        if self.db_path.exists():
            self.db_path.unlink()

    def shutdown_app(self) -> None:
        if hasattr(self, "client_manager"):
            self.client_manager.__exit__(None, None, None)
        try:
            from app.database import engine
        except ModuleNotFoundError:
            return
        engine.dispose()

    def restart_app(self) -> None:
        if hasattr(self, "client_manager"):
            self.shutdown_app()
        reset_app_modules()
        from app.main import app

        self.client_manager = TestClient(app)
        self.client = self.client_manager.__enter__()

    def _set_staff_telegram_ids(self) -> None:
        from app.database import SessionLocal
        from app.models import StaffUser

        mapping = {
            "admin": self.ADMIN_TG_ID,
            "ivan": self.WORKER_TG_ID,
            "owner": self.OWNER_TG_ID,
        }
        with SessionLocal() as db:
            staff = db.scalars(select(StaffUser)).all()
            for item in staff:
                if item.login in mapping:
                    item.telegram_chat_id = mapping[item.login]
            db.commit()

    @staticmethod
    def auth_headers(token: str) -> dict[str, str]:
        return {"Authorization": token}

    @staticmethod
    def next_active_date() -> str:
        candidate = branch_now().replace(hour=0, minute=0, second=0, microsecond=0)
        for offset in range(1, 8):
            next_date = candidate + timedelta(days=offset)
            if next_date.weekday() != 6:
                return next_date.strftime("%d.%m.%Y")
        raise AssertionError("Unable to find active schedule day")

    def create_booking(self, *, status: str = "scheduled") -> dict:
        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Split Client",
                "clientPhone": "+7 (999) 333-44-55",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "10:00",
                "duration": 30,
                "price": 1200,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()
        if status == "completed":
            complete_response = self.client.patch(
                f"/api/bookings/{booking['id']}",
                headers=self.auth_headers(self.admin_token),
                json={"status": "completed", "paymentSettled": True},
            )
            self.assertEqual(complete_response.status_code, 200, complete_response.text)
            booking = complete_response.json()
        return booking

    def get_split(self, booking_id: str, token: str) -> dict:
        response = self.client.get(
            f"/api/owner/bookings/{booking_id}/money-split",
            headers=self.auth_headers(token),
        )
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def test_bookings_history_lists_and_filters(self) -> None:
        booking = self.create_booking(status="completed")

        response = self.client.get(
            "/api/owner/bookings-history",
            headers=self.auth_headers(self.owner_token),
        )
        self.assertEqual(response.status_code, 200, response.text)
        items = response.json()
        self.assertTrue(any(item["id"] == booking["id"] for item in items))

        filtered = self.client.get(
            f"/api/owner/bookings-history?status=completed&q={booking['clientName']}",
            headers=self.auth_headers(self.owner_token),
        ).json()
        self.assertTrue(any(item["id"] == booking["id"] for item in filtered))

        for search in ("МОЙКА", "8 (999) 333-44-55", "a-123 bc", "split vesta"):
            with self.subTest(search=search):
                matched = self.client.get(
                    "/api/owner/bookings-history",
                    headers=self.auth_headers(self.owner_token),
                    params={"q": search, "status": "completed", "limit": 1},
                )
                self.assertEqual(matched.status_code, 200, matched.text)
                self.assertEqual([item["id"] for item in matched.json()], [booking["id"]])

        missed = self.client.get(
            "/api/owner/bookings-history?status=cancelled",
            headers=self.auth_headers(self.owner_token),
        ).json()
        self.assertFalse(any(item["id"] == booking["id"] for item in missed))

        date_from = booking["date"]
        dated = self.client.get(
            f"/api/owner/bookings-history?date_from={date_from}&date_to={date_from}",
            headers=self.auth_headers(self.owner_token),
        ).json()
        self.assertTrue(any(item["id"] == booking["id"] for item in dated))

        invalid = self.client.get(
            "/api/owner/bookings-history?date_from=not-a-date",
            headers=self.auth_headers(self.owner_token),
        )
        self.assertEqual(invalid.status_code, 422, invalid.text)

        forbidden = self.client.get(
            "/api/owner/bookings-history",
            headers=self.auth_headers(self.worker_token),
        )
        self.assertEqual(forbidden.status_code, 403, forbidden.text)

    def test_bookings_history_totals_accepts_dd_mm_yyyy_dates(self) -> None:
        booking = self.create_booking(status="completed")
        booking_date = booking["date"]

        dated = self.client.get(
            f"/api/owner/bookings-history/totals?date_from={booking_date}&date_to={booking_date}",
            headers=self.auth_headers(self.owner_token),
        )
        self.assertEqual(dated.status_code, 200, dated.text)
        payload = dated.json()
        self.assertIn("workers", payload)
        self.assertIn("owners", payload)

        invalid = self.client.get(
            "/api/owner/bookings-history/totals?date_from=not-a-date&date_to=not-a-date",
            headers=self.auth_headers(self.owner_token),
        )
        self.assertEqual(invalid.status_code, 422, invalid.text)

    def test_money_split_get_returns_full_distribution(self) -> None:
        booking = self.create_booking(status="completed")

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["id"], booking["id"])
        self.assertTrue(split["canEdit"])
        self.assertEqual(split["price"], 1200)
        self.assertIn("materialsCost", split)
        self.assertIn("materialsCostAuto", split)
        self.assertEqual(split["resourceGroup"], "wash")
        self.assertTrue(split["piggyDeposit"] > 0, "депозит в копилку должен быть создан при завершении")
        self.assertTrue(len(split["workers"]) == 1)
        self.assertIsNotNone(split["workers"][0]["linkId"])
        self.assertIn("earned", split["workers"][0])
        self.assertTrue(any(tx["transactionType"] == "deposit_24percent" for tx in split["piggyTransactions"]))
        self.assertTrue(len(split["ownerShares"]) >= 1)

    def test_money_split_update_changes_all_parts(self) -> None:
        from app.database import SessionLocal
        from app.models import (
            BookingWorker,
            Expense,
            OwnerProfitShare,
            PiggyBankTransaction,
        )

        booking = self.create_booking(status="completed")
        split = self.get_split(booking["id"], self.owner_token)

        link_id = split["workers"][0]["linkId"]
        owner_ids = [share["ownerId"] for share in split["ownerShares"]]
        self.assertTrue(len(owner_ids) >= 2, "ожидается две доли владельцев 50/50")

        with SessionLocal() as db:
            db.add(
                Expense(
                    id=f"e-test-{uuid4().hex[:8]}",
                    title="Тест расход",
                    amount=0,
                    category="Расходные материалы",
                    date=booking["date"],
                    note="test",
                    resource_group="wash",
                    booking_id=booking["id"],
                    created_at=datetime.now(UTC),
                )
            )
            db.commit()

        over = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.owner_token),
            json={
                "workers": [{"linkId": link_id, "overrideEarned": 500}],
                "materialsCost": 100, "piggyDeposit": 200,
                "owners": [{"ownerId": owner_ids[0], "amount": 300}, {"ownerId": owner_ids[1], "amount": 200}],
            },
        )
        self.assertEqual(over.status_code, 400, over.text)
        self.assertIn("материалы", over.json()["detail"])
        self.assertEqual(self.get_split(booking["id"], self.owner_token), split)

        response = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.owner_token),
            json={
                "workers": [{"linkId": link_id, "overrideEarned": 500}],
                "materialsCost": 100,
                # 100 материалов + 500 мастеру + 100 в копилку + 500 владельцам.
                "piggyDeposit": 100,
                "owners": [{"ownerId": owner_ids[0], "amount": 300}, {"ownerId": owner_ids[1], "amount": 200}],
            },
        )
        self.assertEqual(response.status_code, 200, response.text)
        updated = response.json()

        self.assertEqual(updated["workers"][0]["overrideEarned"], 500)
        self.assertEqual(updated["workers"][0]["earned"], 500)
        self.assertEqual(updated["materialsCost"], 100)
        self.assertEqual(updated["materialsCostOverride"], 100)
        self.assertEqual(updated["piggyDeposit"], 100)
        self.assertEqual(updated["ownersTotal"], 500)
        by_owner = {share["ownerId"]: share["amount"] for share in updated["ownerShares"]}
        self.assertEqual(by_owner.get(owner_ids[0]), 300)
        self.assertEqual(by_owner.get(owner_ids[1]), 200)

        with SessionLocal() as db:
            link = db.get(BookingWorker, link_id)
            self.assertIsNotNone(link)
            assert link is not None
            self.assertEqual(link.override_earned, 500)

            expense = db.scalar(select(Expense).where(Expense.booking_id == booking["id"]))
            self.assertIsNotNone(expense)
            assert expense is not None
            self.assertEqual(expense.amount, 100)

            deposit = db.scalar(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id == booking["id"],
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                )
            )
            self.assertIsNotNone(deposit)
            assert deposit is not None
            self.assertEqual(deposit.amount, 100)

            shares = db.scalars(select(OwnerProfitShare).where(OwnerProfitShare.booking_id == booking["id"])).all()
            by_owner_db = {share.owner_id: share.amount for share in shares}
            self.assertEqual(by_owner_db.get(owner_ids[0]), 300)
            self.assertEqual(by_owner_db.get(owner_ids[1]), 200)

    def test_money_split_reset_restores_auto_values(self) -> None:
        booking = self.create_booking(status="completed")
        split = self.get_split(booking["id"], self.owner_token)

        response = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.owner_token),
            json={"workers": [], "materialsCost": None, "piggyDeposit": None, "owners": []},
        )
        self.assertEqual(response.status_code, 200, response.text)
        updated = response.json()

        self.assertIsNone(updated["materialsCostOverride"])
        self.assertEqual(updated["piggyDeposit"], split["piggyDepositAuto"])
        self.assertEqual(updated["piggyDeposit"], updated["piggyDepositAuto"])
        self.assertEqual(updated["ownersTotal"], updated["ownersTotalAuto"])
        self.assertEqual(updated["masterTotal"], updated["masterTotalAuto"])

    def test_money_split_rejects_paid_owner_share(self) -> None:
        from app.database import SessionLocal
        from app.models import OwnerProfitShare

        booking = self.create_booking(status="completed")
        split = self.get_split(booking["id"], self.owner_token)
        owner_id = split["ownerShares"][0]["ownerId"]

        with SessionLocal() as db:
            share = db.scalar(
                select(OwnerProfitShare).where(
                    OwnerProfitShare.booking_id == booking["id"],
                    OwnerProfitShare.owner_id == owner_id,
                )
            )
            self.assertIsNotNone(share)
            assert share is not None
            share.status = "paid"
            db.commit()

        response = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.owner_token),
            json={"owners": [{"ownerId": owner_id, "amount": 999}]},
        )
        self.assertEqual(response.status_code, 400, response.text)

    def test_money_split_rejects_unfinished_booking(self) -> None:
        booking = self.create_booking(status="scheduled")

        response = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.owner_token),
            json={"workers": [], "materialsCost": None, "piggyDeposit": None, "owners": []},
        )
        self.assertEqual(response.status_code, 400, response.text)

    def test_money_split_requires_owner_role(self) -> None:
        booking = self.create_booking(status="completed")

        get_response = self.client.get(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.worker_token),
        )
        self.assertEqual(get_response.status_code, 403, get_response.text)

        put_response = self.client.put(
            f"/api/owner/bookings/{booking['id']}/money-split",
            headers=self.auth_headers(self.worker_token),
            json={"workers": [], "materialsCost": None, "piggyDeposit": None, "owners": []},
        )
        self.assertEqual(put_response.status_code, 403, put_response.text)

    def test_money_split_missing_booking_returns_404(self) -> None:
        response = self.client.get(
            f"/api/owner/bookings/{uuid4().hex}/money-split",
            headers=self.auth_headers(self.owner_token),
        )
        self.assertEqual(response.status_code, 404, response.text)

    def test_credit_booking_skips_piggy_deposit_and_owner_share(self) -> None:
        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Credit Client",
                "clientPhone": "+7 (999) 777-88-99",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "16:00",
                "duration": 30,
                "price": 1000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "credit",
                "car": "Lada Vesta",
                "plate": "A321BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking_id = create_response.json()["id"]

        complete_response = self.client.patch(
            f"/api/bookings/{booking_id}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        from app.database import SessionLocal
        from app.models import OwnerProfitShare, PiggyBankTransaction

        with SessionLocal() as db:
            deposit_txns = db.scalars(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id == booking_id,
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                )
            ).all()
            owner_shares = db.scalars(
                select(OwnerProfitShare).where(
                    OwnerProfitShare.booking_id == booking_id,
                )
            ).all()

        self.assertEqual(
            len(deposit_txns), 0,
            "credit booking должен пропустить вклад 24% в копилку",
        )
        self.assertEqual(
            len(owner_shares), 0,
            "credit booking должен пропустить начисление долей владельца",
        )

        # Мастеру проценты всё равно начисляются
        split = self.get_split(booking_id, self.owner_token)
        self.assertGreater(split["masterTotalAuto"], 0)

    def test_money_split_subtract_additional_service_pipeline(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s2")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = ["master", "piggy", "owners"]
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Pipeline Client",
                "clientPhone": "+7 (999) 111-22-33",
                "service": "Полировка стекла",
                "serviceId": "s2",
                "date": booking_date,
                "time": "11:00",
                "duration": 90,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Детейлинг зона",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Подготовка к полировке",
                "price": 5000,
                "duration": 30,
                "priceMode": "subtract",
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["price"], 25000)
        self.assertEqual(split["mainPrice"], 25000)
        self.assertEqual(split["subtractTotal"], 5000)
        self.assertEqual(split["splitBase"], 20000)
        self.assertEqual(split["masterTotalAuto"], 9200, "40% от 20 000 + фикс 1 200 за подготовку")
        self.assertEqual(split["masterTotal"], 9200)
        self.assertEqual(split["asvcMasterPayTotal"], 1200)
        self.assertEqual(split["piggyDepositAuto"], 3792, "2 880 детейлинг + 24% от 3 800 мойка")
        self.assertEqual(split["piggyDeposit"], 3792)
        self.assertEqual(split["ownersTotalAuto"], 12008)
        self.assertEqual(split["ownersTotal"], 12008)

        deposits = [d for d in split["asvcPiggyDeposits"] if d["amount"] == 912]
        self.assertEqual(len(deposits), 1)
        self.assertEqual(deposits[0]["name"], "Подготовка к полировке")
        self.assertEqual(deposits[0]["resourceGroup"], "wash")

        wash_tx = [
            t
            for t in split["piggyTransactions"]
            if t["transactionType"] == "deposit_24percent" and t["amount"] == 912
        ]
        self.assertEqual(len(wash_tx), 1, "депозит 912 должен уйти в копилку мойки")

        asvc_worker = [w for w in split["asvcWorkers"] if w["earned"] == 1200]
        self.assertEqual(len(asvc_worker), 1)
        self.assertEqual(asvc_worker[0]["additionalServiceName"], "Подготовка к полировке")
        self.assertEqual(asvc_worker[0]["payType"], "fixed")

        by_owner = {share["ownerId"]: share["amount"] for share in split["ownerShares"]}
        self.assertEqual(len(by_owner), 2)
        self.assertTrue(all(abs(v - 6004) < 1 for v in by_owner.values()), by_owner)

    def test_money_split_subtract_other_master_paid_included_in_total(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s2")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = ["master", "piggy", "owners"]
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "OtherMaster Client",
                "clientPhone": "+7 (999) 555-66-77",
                "service": "Полировка стекла",
                "serviceId": "s2",
                "date": booking_date,
                "time": "15:00",
                "duration": 90,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Детейлинг зона",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Подготовка к полировке",
                "price": 5000,
                "duration": 30,
                "priceMode": "subtract",
                "workers": [{"workerId": "w2", "workerName": "Пётр", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["masterTotal"], 9200, "мастер доп. услуги (другой человек) входит в итог мастерам")
        self.assertEqual(split["asvcMasterPayTotal"], 1200)
        by_worker = {w["workerId"]: w["earned"] for w in split["workers"]}
        self.assertEqual(by_worker, {"w1": 8000})

        asvc_by_worker = {w["workerId"]: w["earned"] for w in split["asvcWorkers"]}
        self.assertEqual(asvc_by_worker, {"w2": 1200})

    def test_money_split_pipeline_with_materials_not_in_order(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s2")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = ["master", "piggy", "owners"]
            svc.material_consumption = 2400
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Materials Client",
                "clientPhone": "+7 (999) 222-33-44",
                "service": "Полировка стекла",
                "serviceId": "s2",
                "date": booking_date,
                "time": "12:00",
                "duration": 90,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Детейлинг зона",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Подготовка к полировке",
                "price": 5000,
                "duration": 30,
                "priceMode": "subtract",
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["materialsCost"], 2400)
        self.assertEqual(split["splitBase"], 20000, "шаг materials не в конвейере — база без вычета материалов")
        self.assertEqual(split["masterTotal"], 9200)
        self.assertEqual(split["piggyDeposit"], 3792)
        self.assertEqual(split["ownersTotal"], 12008)

        asvcPiggyTotal = sum(d["amount"] for d in split["asvcPiggyDeposits"])
        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        expectedTotal = split["splitBase"] + split["asvcMasterPayTotal"] + asvcPiggyTotal + split["asvcOwnerExtra"]
        self.assertEqual(totalDistributed, expectedTotal, "сверка должна сходиться при материалах вне конвейера")

    def test_money_split_pipeline_materials_step_last(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s2")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = ["master", "piggy", "materials", "owners"]
            svc.material_consumption = 2400
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "MaterialsLast Client",
                "clientPhone": "+7 (999) 444-55-66",
                "service": "Полировка стекла",
                "serviceId": "s2",
                "date": booking_date,
                "time": "14:00",
                "duration": 90,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Детейлинг зона",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Подготовка к полировке",
                "price": 5000,
                "duration": 30,
                "priceMode": "subtract",
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["splitBase"], 17600, "материалы до владельцев — база с вычетом")
        self.assertEqual(split["masterTotal"], 9200)
        self.assertEqual(split["piggyDeposit"], 3792)
        self.assertEqual(split["ownersTotal"], 9608)

        asvcPiggyTotal = sum(d["amount"] for d in split["asvcPiggyDeposits"])
        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        expectedTotal = split["splitBase"] + split["asvcMasterPayTotal"] + asvcPiggyTotal + split["asvcOwnerExtra"]
        self.assertEqual(totalDistributed, expectedTotal, "сверка сходится при материалах до владельцев")

    def test_money_split_classic_with_subtract_additional_service(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = []
            svc.material_consumption = 2400
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Classic Client",
                "clientPhone": "+7 (999) 333-44-55",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "13:00",
                "duration": 30,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Подготовка к полировке",
                "price": 5000,
                "duration": 30,
                "priceMode": "subtract",
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["materialsCost"], 2400)
        self.assertEqual(split["splitBase"], 17600, "классика: 25 000 − 2 400 материалы − 5 000 вычет")
        self.assertEqual(split["masterTotal"], 8240, "40% от 17 600 + фикс 1 200")
        self.assertEqual(split["piggyDeposit"], 5136, "24% от 17 600 + 24% от 3 800")
        self.assertEqual(split["ownersTotal"], 9224, "остаток без вычета carve-out доп услуги")

        asvcPiggyTotal = sum(d["amount"] for d in split["asvcPiggyDeposits"])
        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        expectedTotal = split["splitBase"] + split["asvcMasterPayTotal"] + asvcPiggyTotal + split["asvcOwnerExtra"]
        self.assertEqual(totalDistributed, expectedTotal, "сверка классики с доп услугой сходится")

    def test_toggling_payment_settled_does_not_duplicate_piggy_deposits(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import PiggyBankTransaction

        def deposit_count(booking_id: str) -> int:
            with SessionLocal() as db:
                return len(
                    db.scalars(
                        select(PiggyBankTransaction).where(
                            PiggyBankTransaction.booking_id == booking_id,
                            PiggyBankTransaction.transaction_type == "deposit_24percent",
                        )
                    ).all()
                )

        booking = self.create_booking(status="completed")
        first_count = deposit_count(booking["id"])
        self.assertGreater(first_count, 0, "при завершении создаются вклады в копилку")

        # Toggle paymentSettled false → true повторно вызывает триггер payment_just_settled
        toggle_off = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"paymentSettled": False},
        )
        self.assertEqual(toggle_off.status_code, 200, toggle_off.text)
        self.assertEqual(deposit_count(booking["id"]), 0)

        toggle_on = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"paymentSettled": True},
        )
        self.assertEqual(toggle_on.status_code, 200, toggle_on.text)

        second_count = deposit_count(booking["id"])
        self.assertEqual(
            second_count,
            first_count,
            "повторный триггер paymentSettled не должен дублировать вклады в копилку",
        )

    def test_money_split_add_service_remainder_to_piggy_and_owners(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import PiggyBankTransaction, Service

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = []
            svc.material_consumption = 0
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Add Svc Client",
                "clientPhone": "+7 (999) 333-44-55",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "14:00",
                "duration": 30,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Защита кузова",
                "price": 5000,
                "duration": 30,
                "priceMode": "add",
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        # POST /additional-services прибавляет цену add-услуги к booking.price
        # (25000 + 5000 = 30000), а main_price = 30000 − 5000 = 25000
        self.assertEqual(split["price"], 30000)
        self.assertEqual(split["mainPrice"], 25000, "add-услуга вычитается из цены")
        self.assertEqual(split["splitBase"], 25000)
        self.assertEqual(split["masterTotal"], 11200, "40% от 25 000 + фикс 1 200")
        # Остаток add-услуги: 5000 − 1200 = 3800 → 24% = 912 в копилку, 2888 владельцам
        self.assertEqual(split["asvcOwnerExtra"], 2888)
        asvc_deposits = split["asvcPiggyDeposits"]
        self.assertEqual(len(asvc_deposits), 1)
        self.assertEqual(asvc_deposits[0]["amount"], 912)
        self.assertEqual(asvc_deposits[0]["resourceGroup"], "wash")
        self.assertEqual(split["piggyDeposit"], 6912, "24% от 25 000 + 912 за add-услугу")
        self.assertEqual(split["ownersTotal"], 11888, "9000 остаток + 2888 доп. доля")
        self.assertTrue(all(share["amount"] >= 5944 for share in split["ownerShares"]))

        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        self.assertEqual(totalDistributed, 30000, "вся цена записи распределена")

        with SessionLocal() as db:
            deposits = db.scalars(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id == booking["id"],
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                )
            ).all()
        self.assertEqual(sum(t.amount for t in deposits), 6912, "вклады в копилку = 24% основной + 24% остатка")
        self.assertTrue(
            any("Защита кузова" in (t.purpose or "") and t.amount == 912 for t in deposits),
            "вклад по add-услуге создан с пометкой услуги",
        )

    def test_money_split_outsource_additional_service(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = []
            svc.material_consumption = 0
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Outsource Add Client",
                "clientPhone": "+7 (999) 555-66-77",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "15:00",
                "duration": 30,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Полировка фар",
                "price": 5000,
                "duration": 30,
                "priceMode": "add",
                "isOutsource": True,
                "outsourceAmount": 2000,
                "workers": [],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)
        created_asvc = add_response.json()["additionalServices"][0]
        self.assertTrue(created_asvc["isOutsource"], "флаг аутсорс сохраняется в ответе")
        self.assertEqual(created_asvc["outsourceAmount"], 2000, "сумма аутсорсеру сохраняется в ответе")
        self.assertEqual(created_asvc["workers"], [], "аутсорс не назначает мастеров")

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["price"], 30000, "add-услуга прибавляется к цене клиента")
        self.assertEqual(split["mainPrice"], 25000)
        self.assertEqual(split["splitBase"], 25000)
        self.assertEqual(split["masterTotal"], 10000, "40% от 25 000 — аутсорсер не внутренний мастер")
        self.assertEqual(split["asvcMasterPayTotal"], 0)
        # Остаток add-услуги после выплаты аутсорсеру: 5000 − 2000 = 3000 → 24% = 720, владельцам 2280
        self.assertEqual(split["asvcOwnerExtra"], 2280)
        asvc_deposits = split["asvcPiggyDeposits"]
        self.assertEqual(len(asvc_deposits), 1)
        self.assertEqual(asvc_deposits[0]["amount"], 720)
        self.assertEqual(split["piggyDeposit"], 6720, "24% от 25 000 + 720 за add-услугу")
        self.assertEqual(split["ownersTotal"], 11280, "9000 остаток + 2280 доп. доля")
        # Аутсорс-выплата не распределяется внутри: сумма = цена − сумма аутсорсеру
        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        self.assertEqual(totalDistributed, 28000, "распределено = цена (30000) − аутсорс (2000)")

    def test_toggle_outsource_additional_service_via_patch(self) -> None:
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = []
            svc.material_consumption = 0
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Toggle Outsource Client",
                "clientPhone": "+7 (999) 666-77-88",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "16:00",
                "duration": 30,
                "price": 25000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        add_response = self.client.post(
            f"/api/bookings/{booking['id']}/additional-services",
            headers=self.auth_headers(self.admin_token),
            json={
                "serviceId": "s1",
                "name": "Полировка фар",
                "price": 5000,
                "duration": 30,
                "priceMode": "add",
                "isOutsource": True,
                "outsourceAmount": 2000,
                "workers": [],
            },
        )
        self.assertEqual(add_response.status_code, 200, add_response.text)
        asvc_id = add_response.json()["additionalServices"][0]["id"]

        # Снять аутсорс и назначить мастера — мастера должны примениться
        unset_response = self.client.patch(
            f"/api/bookings/{booking['id']}/additional-services/{asvc_id}",
            headers=self.auth_headers(self.admin_token),
            json={
                "isOutsource": False,
                "outsourceAmount": 0,
                "workers": [{"workerId": "w1", "workerName": "Иван", "payType": "fixed", "fixedAmount": 1200}],
            },
        )
        self.assertEqual(unset_response.status_code, 200, unset_response.text)
        patched = unset_response.json()["additionalServices"][0]
        self.assertFalse(patched["isOutsource"])
        self.assertEqual(len(patched["workers"]), 1, "при снятии аутсорса мастера назначаются")
        self.assertEqual(patched["workers"][0]["fixedAmount"], 1200)

        # Снова включить аутсорс — мастера очищаются
        reoutsource_response = self.client.patch(
            f"/api/bookings/{booking['id']}/additional-services/{asvc_id}",
            headers=self.auth_headers(self.admin_token),
            json={"isOutsource": True, "outsourceAmount": 2500},
        )
        self.assertEqual(reoutsource_response.status_code, 200, reoutsource_response.text)
        reoutsourced = reoutsource_response.json()["additionalServices"][0]
        self.assertTrue(reoutsourced["isOutsource"])
        self.assertEqual(reoutsourced["outsourceAmount"], 2500)
        self.assertEqual(reoutsourced["workers"], [], "аутсорс очищает назначенных мастеров")

    def test_service_mode_weights_respect_complaints(self) -> None:
        from datetime import timedelta

        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import Penalty, Service, StaffUser

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "percent"
            svc.master_pay_value = 40
            svc.piggy_pay_type = "percent"
            svc.piggy_pay_value = 24
            svc.split_order = []
            owner = db.scalars(select(StaffUser).where(StaffUser.role == "owner")).first()
            self.assertIsNotNone(owner)
            assert owner is not None
            # 3 активные жалобы на w1 → снижение процента на 10 п.п.
            for i in range(3):
                db.add(
                    Penalty(
                        id=f"p-m1-{i}",
                        worker_id="w1",
                        owner_id=owner.id,
                        title="Жалоба",
                        reason="тест",
                        amount=0,
                        score=5,
                        active_until=datetime.now(UTC) + timedelta(days=7),
                        created_at=datetime.now(UTC) - timedelta(hours=1),
                    )
                )
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Complaint Client",
                "clientPhone": "+7 (999) 555-66-77",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "15:00",
                "duration": 30,
                "price": 10000,
                "status": "scheduled",
                "workers": [
                    {"workerId": "w1", "workerName": "Иван", "percent": 30},
                    {"workerId": "w2", "workerName": "Олег", "percent": 20},
                ],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        self.assertEqual(split["masterTotal"], 4000, "40% от 10 000")
        by_worker = {w["workerId"]: w["earned"] for w in split["workers"]}
        # Веса: w1 30−10=20, w2 20 → 4000 * 20/40 = 2000 каждому
        self.assertEqual(by_worker.get("w1"), 2000, "жалобы снизили вес w1")
        self.assertEqual(by_worker.get("w2"), 2000)

    def test_single_active_owner_gets_full_share(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import OwnerProfitShare, StaffUser

        with SessionLocal() as db:
            owners = db.scalars(
                select(StaffUser).where(StaffUser.role == "owner")
            ).all()
            permanent = [o for o in owners if o.id.startswith("owner-tg-")]
            self.assertGreaterEqual(len(permanent), 2, "ожидается два постоянных владельца")
            surviving = permanent[0]
            for o in permanent[1:]:
                o.active = False
            db.commit()

        booking = self.create_booking(status="completed")

        split = self.get_split(booking["id"], self.owner_token)
        self.assertEqual(split["ownersTotal"], 552, "1200 − 360 мастера − 288 копилка")
        shares = split["ownerShares"]
        self.assertEqual(len(shares), 1, "доля должна достаться одному активному владельцу")
        self.assertEqual(shares[0]["ownerId"], surviving.id)
        self.assertEqual(shares[0]["amount"], 552)

        from app.database import SessionLocal as _S
        with _S() as db:
            rows = db.scalars(
                select(OwnerProfitShare).where(OwnerProfitShare.booking_id == booking["id"])
            ).all()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0].amount, 552)

    def test_money_split_rest_piggy_mode(self) -> None:
        from sqlalchemy import select

        from app.database import SessionLocal
        from app.models import PiggyBankTransaction, Service

        with SessionLocal() as db:
            svc = db.get(Service, "s1")
            self.assertIsNotNone(svc)
            assert svc is not None
            svc.master_pay_type = "fixed"
            svc.master_pay_value = 100
            svc.piggy_pay_type = "rest"
            svc.piggy_pay_value = 0
            svc.split_order = []
            svc.material_consumption = 0
            db.commit()

        booking_date = self.next_active_date()
        create_response = self.client.post(
            "/api/bookings",
            headers=self.auth_headers(self.admin_token),
            json={
                "clientId": "",
                "clientName": "Rest Piggy Client",
                "clientPhone": "+7 (999) 777-88-99",
                "service": "Мойка базовая",
                "serviceId": "s1",
                "date": booking_date,
                "time": "16:00",
                "duration": 30,
                "price": 1000,
                "status": "scheduled",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
                "box": "Бокс 1",
                "paymentType": "cash",
                "car": "Lada Vesta",
                "plate": "A123BC",
            },
        )
        self.assertEqual(create_response.status_code, 200, create_response.text)
        booking = create_response.json()

        complete_response = self.client.patch(
            f"/api/bookings/{booking['id']}",
            headers=self.auth_headers(self.admin_token),
            json={"status": "completed", "paymentSettled": True},
        )
        self.assertEqual(complete_response.status_code, 200, complete_response.text)

        split = self.get_split(booking["id"], self.owner_token)

        # Услуга 1000₽, мастер фикс 100₽ → весь остаток 900₽ в копилку
        self.assertEqual(split["piggyPayType"], "rest")
        self.assertEqual(split["splitBase"], 1000)
        self.assertEqual(split["masterTotal"], 100, "мастер получает фикс 100")
        self.assertEqual(split["piggyDeposit"], 900, "весь остаток уходит в копилку")
        self.assertEqual(split["ownersTotal"], 0, "владельцам ничего не остаётся")

        totalDistributed = split["masterTotal"] + split["piggyDeposit"] + split["ownersTotal"]
        self.assertEqual(totalDistributed, 1000, "вся цена записи распределена")

        with SessionLocal() as db:
            deposits = db.scalars(
                select(PiggyBankTransaction).where(
                    PiggyBankTransaction.booking_id == booking["id"],
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                )
            ).all()
        self.assertEqual(sum(t.amount for t in deposits), 900, "вклад в копилку = весь остаток")
        self.assertTrue(
            any(t.amount == 900 and "Остаток" in (t.purpose or "") for t in deposits),
            "вклад в копилку создан с пометкой «Остаток»",
        )


if __name__ == "__main__":
    unittest.main()
