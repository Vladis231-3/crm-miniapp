"""
Unit tests for POST /api/owner/piggy-bank/repay — возврат долга копилки человеку.

Покрывает баг: кнопка «Погасить» начисляла bonus (рост «К выплате»), но не
создавала piggy-транзакцию и не уменьшала долг/баланс — деньги «выдавались»,
но внешне никуда не уходили.

Проверяет:
- долг появляется только после покупки за свои деньги;
- repay создаёт debt_repayment (− из копилки) + Expense + payout (выплата наружу);
- долг уменьшается, combinedBalance уменьшается (деньги ушли внешне);
- повтор с тем же clientRequestId идемпотентен (без дубля);
- переплата (больше долга) → 400.
"""
from __future__ import annotations

import json
import os
import sys
import unittest
import urllib.parse
from pathlib import Path
from uuid import uuid4

from fastapi.testclient import TestClient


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


class PiggyBankRepayTests(unittest.TestCase):
    OWNER_TG_ID = "777951"
    WORKER_TG_ID = "777953"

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
        self.owner_token = build_init_data(self.OWNER_TG_ID)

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

    def _set_staff_telegram_ids(self) -> None:
        from app.database import SessionLocal
        from app.models import StaffUser
        from sqlalchemy import select

        with SessionLocal() as db:
            owner = db.scalar(select(StaffUser).where(StaffUser.login == "owner"))
            worker = db.scalar(select(StaffUser).where(StaffUser.role == "worker"))
            if owner is not None:
                owner.telegram_chat_id = self.OWNER_TG_ID
                # В проде владелец из скриншота работает как мастер
                # (есть выручка/начисления за работу) — даём extra_roles.
                try:
                    owner.extra_roles = ["worker"]
                except Exception:
                    pass
            if worker is not None:
                worker.telegram_chat_id = self.WORKER_TG_ID
            db.commit()
            self.owner_id = owner.id if owner is not None else ""
            self.worker_id = worker.id if worker is not None else ""

    @staticmethod
    def _auth(token: str) -> dict[str, str]:
        return {"Authorization": token}

    def test_repay_reduces_debt_and_balance_with_payout(self) -> None:
        from app.database import SessionLocal
        from app.models import PayrollEntry
        from sqlalchemy import select

        # 1. Покупка за свои деньги (долг 5000 перед владельцем, detailing)
        r = self.client.post(
            "/api/owner/piggy-bank/withdraw",
            headers=self._auth(self.owner_token),
            json={
                "resourceGroup": "detailing",
                "materialName": "Товар на свои",
                "materialCost": 5000,
                "purpose": "Купил на свои",
                "date": "10.09.2026",
                "source": "own",
                "spentById": self.owner_id,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        before = self.client.get("/api/owner/piggy-bank", headers=self._auth(self.owner_token))
        self.assertEqual(before.status_code, 200, before.text)
        debts = [d for d in before.json().get("spenderDebts", []) if d.get("spentById") == self.owner_id]
        self.assertTrue(debts, "долг не появился после списания")
        self.assertEqual(debts[0]["totalSpent"], 5000)
        self.assertEqual(debts[0]["count"], 1)
        self.assertEqual(debts[0]["purchases"][0]["amount"], 5000)
        combined_before = before.json()["combinedBalance"]

        # 2. Возврат 2000 — деньги уходят внешне (payout + debt_repayment)
        key = f"repay-{uuid4().hex}"
        r2 = self.client.post(
            "/api/owner/piggy-bank/repay",
            headers=self._auth(self.owner_token),
            json={"workerId": self.owner_id, "amount": 2000, "clientRequestId": key},
        )
        self.assertEqual(r2.status_code, 200, r2.text)
        body = r2.json()
        self.assertEqual(body["transactionType"], "debt_repayment")
        self.assertEqual(body["amount"], -2000)
        self.assertIsNotNone(body.get("payrollEntryId"), "выплата в ЗП не создана")

        after = self.client.get("/api/owner/piggy-bank", headers=self._auth(self.owner_token))
        debts2 = [d for d in after.json().get("spenderDebts", []) if d.get("spentById") == self.owner_id]
        self.assertTrue(debts2, "долг пропал полностью вместо уменьшения")
        self.assertEqual(int(debts2[0]["totalSpent"]), 3000, "долг не уменьшился на 2000")
        self.assertEqual(after.json()["combinedBalance"], combined_before - 2000, "баланс копилки не уменьшился — деньги не ушли внешне")

        with SessionLocal() as db:
            pay = db.get(PayrollEntry, body["payrollEntryId"])
            self.assertIsNotNone(pay)
            assert pay is not None
            self.assertEqual(pay.kind, "payout", "возврат должен быть выплатой (payout), а не начислением (bonus)")
            self.assertEqual(float(pay.amount), 2000)

        # 3. Идемпотентность: повтор с тем же ключом — без дубля
        r3 = self.client.post(
            "/api/owner/piggy-bank/repay",
            headers=self._auth(self.owner_token),
            json={"workerId": self.owner_id, "amount": 2000, "clientRequestId": key},
        )
        self.assertEqual(r3.status_code, 200, r3.text)
        self.assertEqual(r3.json()["id"], body["id"], "повтор создал дубликат")
        after2 = self.client.get("/api/owner/piggy-bank", headers=self._auth(self.owner_token))
        debts3 = [d for d in after2.json().get("spenderDebts", []) if d.get("spentById") == self.owner_id]
        self.assertEqual(int(debts3[0]["totalSpent"]), 3000, "повтор уменьшил долг дважды")

        headers = self._auth(self.owner_token)
        deleted = self.client.delete(f"/api/owner/piggy-bank/transactions/{body['id']}", headers=headers)
        self.assertEqual(deleted.status_code, 200, deleted.text)
        history = self.client.get("/api/owner/audit-log?action=piggy.transaction.delete", headers=headers)
        deletion_id = history.json()["items"][0]["id"]
        restored = self.client.post(f"/api/owner/piggy-bank/deletions/{deletion_id}/restore", headers=headers)
        self.assertEqual(restored.status_code, 200, restored.text)
        restored_piggy = self.client.get("/api/owner/piggy-bank", headers=headers).json()
        self.assertEqual(restored_piggy["combinedBalance"], after.json()["combinedBalance"])
        self.assertEqual(restored_piggy["spenderDebts"], debts2)
        with SessionLocal() as db:
            from app.models import Expense, PiggyBankTransaction

            pay = db.get(PayrollEntry, body["payrollEntryId"])
            tx = db.get(PiggyBankTransaction, body["id"])
            assert pay is not None and tx is not None
            self.assertEqual(pay.expense_id, tx.expense_id)
            self.assertIsNotNone(db.get(Expense, tx.expense_id))

    def test_fractional_debt_repayment_does_not_reduce_salary(self) -> None:
        headers = self._auth(self.owner_token)
        worker_headers = self._auth(build_init_data(self.WORKER_TG_ID))
        day = "10.09.2026"
        period = {"period": "custom", "date_from": day, "date_to": day}
        request = {"workerId": self.worker_id, "date": day}
        withdrawal = self.client.post("/api/owner/piggy-bank/withdraw", headers=headers, json={
            "resourceGroup": "detailing", "materialName": "Материал", "materialCost": 100.49,
            "date": day, "source": "own", "spentById": self.worker_id,
        })
        self.assertEqual(withdrawal.status_code, 200, withdrawal.text)
        personal_salary = self.client.get("/api/worker/salary-detail", headers=worker_headers, params=period)
        self.assertEqual(personal_salary.status_code, 200, personal_salary.text)
        self.assertEqual(personal_salary.json()["piggyDebt"], 100.49)
        self.assertEqual(personal_salary.json()["balanceToPay"], 0)
        owner_salary = self.client.get(
            f"/api/owner/workers/{self.owner_id}/salary-detail", headers=headers, params=period
        )
        self.assertEqual(owner_salary.status_code, 200, owner_salary.text)
        self.assertEqual(owner_salary.json()["piggyDebt"], 0)
        for amount, expected_debts in [(100, [0.49]), (0.49, [])]:
            replay = self.client.post("/api/owner/piggy-bank/repay", headers=headers, json={**request, "amount": amount})
            self.assertEqual(replay.status_code, 200, replay.text)
            self.assertEqual(replay.json()["amount"], -amount)
            piggy = self.client.get("/api/owner/piggy-bank", headers=headers).json()
            self.assertEqual([d["totalSpent"] for d in piggy["spenderDebts"] if d["spentById"] == self.worker_id], expected_debts)
            personal_salary = self.client.get("/api/worker/salary-detail", headers=worker_headers, params=period)
            self.assertEqual(personal_salary.status_code, 200, personal_salary.text)
            self.assertEqual(personal_salary.json()["piggyDebt"], sum(expected_debts))
        salary = self.client.get(f"/api/owner/workers/{self.worker_id}/salary-detail", headers=headers, params=period)
        self.assertEqual(salary.status_code, 200, salary.text)
        self.assertEqual(salary.json()["totalPaid"], 0)
        self.assertEqual(salary.json()["balanceToPay"], 0)
        flow = self.client.get("/api/owner/money-flow", headers=headers, params={"date_from": day, "date_to": day}).json()
        self.assertEqual(sorted(e["amount"] for e in flow["entries"] if e["type"] == "piggy_debt_repayment"), [0.49, 100])
        self.assertEqual(flow["summary"]["workerPayouts"], 0)
        self.assertEqual(flow["summary"]["totalOut"], 100.49)

    def test_legacy_own_purchase_has_piggy_debt_label(self) -> None:
        from app.database import SessionLocal
        from app.models import PayrollEntry

        day = "10.09.2026"
        headers = self._auth(self.owner_token)
        purchase = self.client.post("/api/owner/piggy-bank/withdraw", headers=headers, json={
            "resourceGroup": "wash", "materialName": "Материал", "materialCost": 100,
            "date": day, "source": "own", "spentById": self.worker_id,
        })
        self.assertEqual(purchase.status_code, 200, purchase.text)
        entry_id = purchase.json()["payrollEntryId"]
        with SessionLocal() as db:
            entry = db.get(PayrollEntry, entry_id)
            assert entry is not None
            entry.kind = "bonus"
            entry.note = "Компенсация расхода из своих денег (wash): Материал"
            db.commit()

        salary = self.client.get(
            "/api/worker/salary-detail",
            headers=self._auth(build_init_data(self.WORKER_TG_ID)),
            params={"period": "custom", "date_from": day, "date_to": day},
        )
        self.assertEqual(salary.status_code, 200, salary.text)
        operation = next(e for e in salary.json()["entries"] if e["id"] == entry_id)
        self.assertEqual(operation["kindLabel"], "Долг копилки")
        self.assertEqual(salary.json()["balanceToPay"], 100)
        self.assertEqual(salary.json()["piggyDebt"], 0)

    def test_withdraw_from_piggy_never_creates_debt(self) -> None:
        headers = self._auth(self.owner_token)
        withdrawal = self.client.post("/api/owner/piggy-bank/withdraw", headers=headers, json={
            "resourceGroup": "wash", "materialName": "Аренда", "materialCost": 50000,
            "date": "11.09.2026", "source": "piggy", "spentById": self.owner_id,
        })
        self.assertEqual(withdrawal.status_code, 200, withdrawal.text)
        self.assertEqual(withdrawal.json()["amount"], -50000)
        piggy = self.client.get("/api/owner/piggy-bank", headers=headers).json()
        self.assertEqual(piggy["spenderDebts"], [])
        repay = self.client.post("/api/owner/piggy-bank/repay", headers=headers, json={
            "workerId": self.owner_id, "amount": 1,
        })
        self.assertEqual(repay.status_code, 400, repay.text)

        own_purchase = self.client.post("/api/owner/piggy-bank/withdraw", headers=headers, json={
            "resourceGroup": "wash", "materialName": "Расходники", "materialCost": 500,
            "date": "11.09.2026", "source": "own", "spentById": self.owner_id,
        })
        self.assertEqual(own_purchase.status_code, 200, own_purchase.text)
        piggy_after = self.client.get("/api/owner/piggy-bank", headers=headers).json()
        self.assertEqual(piggy_after["combinedBalance"], piggy["combinedBalance"])
        self.assertEqual(piggy_after["spenderDebts"][0]["totalSpent"], 500)
        self.assertEqual(piggy_after["spenderDebts"][0]["count"], 1)

    def test_repay_over_debt_rejected(self) -> None:
        r = self.client.post(
            "/api/owner/piggy-bank/withdraw",
            headers=self._auth(self.owner_token),
            json={
                "resourceGroup": "wash",
                "materialName": "Мелочь",
                "materialCost": 1000,
                "date": "11.09.2026",
                "source": "own",
                "spentById": self.owner_id,
            },
        )
        self.assertEqual(r.status_code, 200, r.text)
        r2 = self.client.post(
            "/api/owner/piggy-bank/repay",
            headers=self._auth(self.owner_token),
            json={"workerId": self.owner_id, "amount": 999999, "clientRequestId": f"over-{uuid4().hex}"},
        )
        self.assertEqual(r2.status_code, 400, r2.text)


if __name__ == "__main__":
    unittest.main()
