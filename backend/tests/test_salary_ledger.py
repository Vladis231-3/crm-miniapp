"""Сверка карточек зарплат, ведомости, долей, архива и связанных проводок."""

from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Barrier

from sqlalchemy import select

from tests.test_money_fixes import MoneyFixTestBase, build_init_data


class SalaryLedgerTests(MoneyFixTestBase):
    def api(self, path, body=None, *, method=None, worker=False, status=200):
        response = self.client.request(
            method or ("GET" if body is None else "POST"),
            "/api/" + path,
            json=body,
            headers=self._auth_headers(
                build_init_data(self.WORKER_TG_ID) if worker else self.owner_token
            ),
        )
        self.assertEqual(response.status_code, status, response.text)
        return response.json()

    def booking(self, worker="w1"):
        return self._create_completed_booking(
            price=10000,
            workers=[{"workerId": worker, "workerName": "Мастер", "percent": 30}],
        )

    def test_owner_partial_and_full_payouts_are_subtracted_once(self):
        self.booking()
        url = "owner/owners/salary-detail?period=all"
        before = self.api(url)
        row = next(o for o in before["owners"] if o["totalAccrued"] > 0)
        owner_id = row["ownerId"]
        accrued = row["totalAccrued"]
        paid = 0
        for amount in (100.25, accrued - 100.25):
            payment = self.api(
                "owner/owners/pay-salary", {"ownerId": owner_id, "amount": amount}
            )
            paid += amount
            after = self.api(url)
            archive = self.api("owner/archive")
            history = self.api("owner/bookings-history/totals")
            self.assertEqual(payment["newBalance"], accrued - paid)
            self.assertEqual(after["totalBalanceToPay"], before["totalAccrued"] - paid)
            self.assertEqual(after["totalAccrued"], before["totalAccrued"])
            self.assertEqual(after["totalPaid"], paid)
            self.assertEqual(archive["summary"]["ownersAccrued"], after["totalAccrued"])
            self.assertEqual(archive["summary"]["ownersPaid"], paid)
            for report in (after, archive, history):
                item = next(o for o in report["owners"] if o["ownerId"] == owner_id)
                self.assertEqual(item["totalPaid"], paid)
                # В истории отдельно показана ещё не выданная сумма.
                if report is history:
                    self.assertEqual(item["totalAccrued"], accrued - paid)
                else:
                    self.assertEqual(item["totalAccrued"], accrued)
                if report is after:
                    self.assertEqual(item["balanceToPay"], payment["newBalance"])
                else:
                    self.assertEqual(item["bookingCount"], 1)

    def test_owner_period_uses_booking_day_even_after_later_payout(self):
        from app.database import SessionLocal
        from app.main import _local_today
        from app.models import Booking, OwnerProfitShare

        booking_id = self.booking()
        previous = (_local_today() - timedelta(days=2)).strftime("%d.%m.%Y")
        with SessionLocal() as db:
            db.get(Booking, booking_id).date = previous
            for share in db.scalars(select(OwnerProfitShare)):
                share.date = previous
            db.commit()
        url = "owner/owners/salary-detail?period="
        custom = f"custom&date_from={previous}&date_to={previous}"
        old = self.api(url + custom)
        owner = next(o for o in old["owners"] if o["totalAccrued"] > 0)
        self.api(
            "owner/owners/pay-salary", {"ownerId": owner["ownerId"], "amount": 123}
        )
        self.assertEqual(self.api(url + "day")["totalAccrued"], 0)
        self.assertEqual(
            self.api(url + custom)["totalBalanceToPay"], old["totalAccrued"] - 123
        )

    def test_owner_payout_does_not_consume_an_older_period(self):
        from app.database import SessionLocal
        from app.main import _local_today
        from app.models import Booking, OwnerProfitShare

        old_id = self.booking()
        previous = (_local_today() - timedelta(days=2)).strftime("%d.%m.%Y")
        with SessionLocal() as db:
            db.get(Booking, old_id).date = previous
            for share in db.scalars(select(OwnerProfitShare)):
                share.date = previous
            db.commit()
        self.booking()
        day = self._today()
        url = f"owner/owners/salary-detail?period=custom&date_from={day}&date_to={day}"
        owner = next(o for o in self.api(url)["owners"] if o["balanceToPay"] > 0)
        amount = owner["balanceToPay"]
        body = {
            "ownerId": owner["ownerId"],
            "amount": amount,
            "period": "custom",
            "dateFrom": day,
            "dateTo": day,
            "clientRequestId": "owner-custom-period",
        }
        for _ in range(2):
            payment = self.api("owner/owners/pay-salary", body)
            self.assertEqual(payment["newBalance"], 0)
        after = self.api(url)
        self.assertEqual(after["totalPaid"], amount)
        self.assertEqual(self.api(url.replace(day, previous))["totalPaid"], 0)
        self.api(
            "owner/owners/pay-salary", {**body, "clientRequestId": "new"}, status=400
        )
        path = f"payroll/entries/{payment['payoutId']}"
        self.api(path, {"amount": 100}, method="PUT", status=400)
        self.api(path, method="DELETE", status=400)

    def test_parallel_owner_payments_cannot_spend_the_same_balance_twice(self):
        from app.database import SessionLocal
        from app.models import Expense, PayrollEntry

        self.booking()
        data = self.api("owner/owners/salary-detail?period=all")
        owner = next(o for o in data["owners"] if o["balanceToPay"] > 0)
        amount = owner["balanceToPay"]
        count = 6
        barrier = Barrier(count, timeout=15)

        def pay(index):
            barrier.wait()
            return self.client.post(
                "/api/owner/owners/pay-salary",
                headers=self._auth_headers(self.owner_token),
                json={
                    "ownerId": owner["ownerId"],
                    "amount": amount,
                    "clientRequestId": f"parallel-owner-{index}",
                },
            ).status_code

        with ThreadPoolExecutor(max_workers=count) as pool:
            results = list(pool.map(pay, range(count)))
        self.assertEqual(sorted(results), [200] + [400] * (count - 1))
        with SessionLocal() as db:
            self.assertEqual(list(db.scalars(select(PayrollEntry.amount))), [amount])
            self.assertEqual(list(db.scalars(select(Expense.amount))), [amount])

    def test_detail_separates_main_and_extra_before_and_after_override(self):
        booking = self.booking()
        self.api(
            f"bookings/{booking}/additional-services",
            {
                "name": "Полировка",
                "price": 2000,
                "duration": 30,
                "priceMode": "add",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 50}],
            },
        )
        for main in (3000, 1300):
            for worker in (False, True):
                path = "worker" if worker else "owner/workers/w1"
                detail = self.api(path + "/salary-detail?period=all", worker=worker)
                row = detail["bookings"][0]
                self.assertEqual(row["earned"], main + 1000)
                self.assertEqual((row["mainEarned"], row["asvcEarned"]), (main, 1000))
                self.assertEqual(
                    (detail["totalMainEarned"], detail["totalAsvcEarned"]), (main, 1000)
                )
            workers = self.api("admin/workers/payroll?period=all")
            summary = next(w for w in workers if w["id"] == "w1")["payrollSummary"]
            self.assertEqual(
                (summary["accruedMain"], summary["accruedAsvc"]), (main, 1000)
            )
            self.assertEqual(summary["accruedFromBookings"], main + 1000)
            if main == 3000:
                self.api(
                    f"payroll/booking-workers/{row['linkId']}/override-earned",
                    {"overrideEarned": 1300},
                    method="PUT",
                )

    def test_extra_only_worker_sees_agreed_percentage_and_earnings(self):
        booking = self.booking(worker="w2")
        self.api(
            f"bookings/{booking}/additional-services",
            {
                "name": "Полировка",
                "price": 2000,
                "duration": 30,
                "priceMode": "add",
                "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 55}],
            },
        )
        for worker in (True, False):
            path = "worker" if worker else "owner/workers/w1"
            row = self.api(path + "/salary-detail?period=all", worker=worker)[
                "bookings"
            ][0]
            self.assertEqual(row["percent"], 55)
            self.assertEqual((row["mainEarned"], row["asvcEarned"]), (0, 1100))

    def test_duplicate_guard_distinguishes_operation_day_and_segment(self):
        for url in ("owner/workers/w1/pay-salary", "payroll/entries"):
            amount = 500 if url.startswith("owner") else 510
            for segment, day in (
                ("wash", "01.01.2026"),
                ("detailing", "01.01.2026"),
                ("detailing", "02.01.2026"),
            ):
                body = {
                    "amount": amount,
                    "period": "custom",
                    "dateFrom": day,
                    "dateTo": day,
                    "segment": segment,
                }
                if url == "payroll/entries":
                    body.update(kind="payout", workerId="w1")
                self.api(url, body)
                self.api(url, body)
            detail = self.api("owner/workers/w1/salary-detail?period=all")
            self.assertEqual(sum(p["amount"] == amount for p in detail["payouts"]), 3)

    def test_adjustment_preserves_date_and_segment_when_sign_changes(self):
        from app.database import SessionLocal
        from app.models import Expense, Income, PayrollEntry

        day = "09.02.2026"
        self.api(
            "payroll/entries",
            {
                "workerId": "w1",
                "kind": "adjustment",
                "amount": 850,
                "segment": "detailing",
                "period": "custom",
                "dateFrom": day,
                "dateTo": day,
            },
        )
        with SessionLocal() as db:
            entry_id = db.scalar(select(PayrollEntry.id))
        for amount in (850, -175, 300):
            if amount != 850:
                self.api(
                    f"payroll/entries/{entry_id}", {"amount": amount}, method="PUT"
                )
            with SessionLocal() as db:
                entry = db.get(PayrollEntry, entry_id)
                linked = (
                    db.get(Expense, entry.expense_id)
                    if amount > 0
                    else db.get(Income, entry.income_id)
                )
                self.assertEqual(
                    (linked.resource_group, linked.amount, linked.date),
                    ("detailing", abs(amount), day),
                )
            detail = self.api(
                "owner/workers/w1/salary-detail?period=all&segment=detailing"
            )
            self.assertEqual(detail["balanceToPay"], amount)
            self.assertEqual([e["id"] for e in detail["entries"]], [entry_id])

    def test_invalid_payroll_period_cannot_commit_a_payment(self):
        from app.database import SessionLocal
        from app.models import Expense, PayrollEntry

        for url in ("owner/workers/w1/pay-salary", "payroll/entries"):
            for start in ("11.09.2026", "31.09.2026"):
                body = {
                    "period": "custom",
                    "amount": 100,
                    "dateFrom": start,
                    "dateTo": "10.09.2026",
                }
                if url == "payroll/entries":
                    body.update(workerId="w1", kind="payout")
                self.api(url, body, status=422)
        with SessionLocal() as db:
            self.assertIsNone(db.scalar(select(PayrollEntry)))
            self.assertIsNone(db.scalar(select(Expense)))

    def test_debt_repayment_cannot_be_changed_as_salary(self):
        self.api(
            "owner/piggy-bank/withdraw",
            {
                "resourceGroup": "wash",
                "materialName": "Материалы",
                "materialCost": 5000,
                "purpose": "Закупка",
                "date": self._today(),
                "source": "own",
                "spentById": "w1",
            },
        )
        payment = self.api("owner/piggy-bank/repay", {"workerId": "w1", "amount": 1000})
        url = f"payroll/entries/{payment['payrollEntryId']}"
        self.api(url, {"amount": 500}, method="PUT", status=400)
        self.api(url, method="DELETE", status=400)
        piggy = self.api("owner/piggy-bank")
        self.assertEqual(piggy["spenderDebts"][0]["totalSpent"], 4000)

    def test_last_fraction_of_local_day_is_included_exactly_once(self):
        from app.database import SessionLocal
        from app.main import _business_tz
        from app.models import PayrollEntry

        stamp = datetime(2026, 1, 1, 23, 59, 59, 123456, tzinfo=_business_tz())
        with SessionLocal() as db:
            db.add(
                PayrollEntry(
                    id="old-bonus",
                    worker_id="w1",
                    actor_role="owner",
                    actor_id="owner-1",
                    kind="bonus",
                    amount=100,
                    created_at=stamp.astimezone(UTC),
                )
            )
            db.commit()
        for day, expected in (("01.01.2026", 100), ("02.01.2026", 0)):
            detail = self.api(
                f"owner/workers/w1/salary-detail?period=custom&date_from={day}&date_to={day}"
            )
            self.assertEqual(detail["balanceToPay"], expected)

    def test_legacy_payroll_rounds_each_line_like_the_register(self):
        from app.database import SessionLocal
        from app.models import PayrollEntry

        with SessionLocal() as db:
            for kind, amount in (("bonus", 100.50), ("payout", 50.75)):
                db.add(
                    PayrollEntry(
                        id=f"old-{kind}",
                        worker_id="w1",
                        actor_role="owner",
                        actor_id="owner-1",
                        kind=kind,
                        amount=amount,
                    )
                )
            db.commit()
        workers = self.api("admin/workers/payroll?period=all")
        summary = next(w for w in workers if w["id"] == "w1")["payrollSummary"]
        self.assertEqual(summary["balance"], 50)
        for worker in (True, False):
            path = "worker" if worker else "owner/workers/w1"
            detail = self.api(path + "/salary-detail?period=all", worker=worker)
            self.assertEqual(detail["balanceToPay"], summary["balance"])
            self.assertEqual(detail["totalPaid"], 51)
        payment = self.api(
            "owner/workers/w1/pay-salary", {"amount": 50, "period": "all"}
        )
        self.assertEqual(payment["newBalance"], 0)

    def test_admin_can_retry_confirmed_payout_after_exhausting_balance(self):
        from app.database import SessionLocal
        from app.models import Expense, PayrollEntry, StaffUser

        self.booking()
        with SessionLocal() as db:
            admin = db.scalar(select(StaffUser).where(StaffUser.login == "admin"))
            admin.telegram_chat_id = "48481400"
            db.commit()
        for amount, expected in ((3000, 200), (3000, 200), (100, 409)):
            response = self.client.post(
                "/api/payroll/entries",
                headers=self._auth_headers(build_init_data("48481400")),
                json={
                    "workerId": "w1",
                    "kind": "payout",
                    "amount": amount,
                    "clientRequestId": "admin-payout",
                },
            )
            self.assertEqual(response.status_code, expected, response.text)
        with SessionLocal() as db:
            self.assertEqual(list(db.scalars(select(PayrollEntry.amount))), [3000])
            self.assertEqual(list(db.scalars(select(Expense.amount))), [3000])
