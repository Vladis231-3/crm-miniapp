"""Проверки на стыке бюджета, копилок и ведомости."""

import pytest
from pydantic import ValidationError
from sqlalchemy import select

from . import test_piggy_repay as _repay
from .test_money_fixes import MoneyFixTestBase

PIGGY = "/api/owner/piggy-bank"
DAY = "02.01.2026"
NEXT = "03.01.2026"


@pytest.fixture
def owner():
    case = _repay.PiggyBankRepayTests()
    case.setUp()
    try:
        case.client.headers.update(case._auth(case.owner_token))
        yield case.client, case.worker_id
    finally:
        case.tearDown()


def _buy(client, worker, amount=100, **extra):
    response = client.post(f"{PIGGY}/withdraw", json={
        "source": "own", "spentById": worker, "resourceGroup": "wash",
        "materialName": "Шампунь", "materialCost": amount, "date": DAY, **extra,
    })
    assert response.status_code == 200, response.text
    return response.json()


def _repayment(client, worker, amount=80):
    response = client.post(f"{PIGGY}/repay", json={"workerId": worker, "amount": amount, "date": DAY})
    assert response.status_code == 200, response.text
    return response.json()


def _expense_id(operation):
    from app.database import SessionLocal
    from app.models import PayrollEntry

    with SessionLocal() as db:
        return db.get(PayrollEntry, operation["payrollEntryId"]).expense_id


def test_repayment_is_cash_out_but_does_not_duplicate_the_cost_of_purchase(owner):
    client, worker = owner
    _buy(client, worker, 100)
    payment = _repayment(client, worker, 80)
    period = {"date_from": DAY, "date_to": DAY}
    wallet = client.get("/api/owner/wallet", params=period).json()
    archive = client.get("/api/owner/archive", params=period).json()
    cash = client.get("/api/owner/money-flow", params=period).json()["summary"]
    assert cash["totalOut"] == 80
    assert wallet["totalExpense"] == archive["summary"]["totalExpense"] == 100
    assert wallet["profit"] == archive["summary"]["profit"] == -100
    for data in (wallet, archive, client.get("/api/auth/session").json()):
        assert [e["id"] for e in data["expenses"] if e["isDebtRepayment"]] == [_expense_id(payment)]


def test_edits_cannot_create_negative_debt_and_hide_later_purchases(owner):
    client, worker = owner
    purchase = _buy(client, worker)
    repayment = _repayment(client, worker)
    for operation, amount in [(repayment, 150), (purchase, 65)]:
        r = client.patch(f"/api/expenses/{_expense_id(operation)}", json={"amount": amount})
        assert r.status_code == 409, r.text
    _buy(client, worker, 25)
    state = client.get(PIGGY).json()
    assert state["combinedBalance"] == -80
    assert state["spenderDebts"][0]["totalSpent"] == 45


def test_repayment_edit_updates_cost_date_and_remains_outside_salary(owner):
    from app.database import SessionLocal
    from app.models import PayrollEntry

    client, worker = owner
    _buy(client, worker)
    payment = _repayment(client, worker)
    patch = {"amount": 90.75, "date": NEXT, "resourceGroup": "detailing"}
    r = client.patch(f"/api/expenses/{_expense_id(payment)}", json=patch)
    assert r.status_code == 200, r.text
    state = client.get(PIGGY).json()
    tx = next(t for t in state["transactions"] if t["id"] == payment["id"])
    assert (tx["amount"], tx["materialCost"], tx["date"]) == (-90.75, 90.75, NEXT)
    assert state["spenderDebts"][0]["totalSpent"] == 9.25
    assert state["detailing"]["netPiggy"] == state["combinedBalance"] == -90.75
    with SessionLocal() as db:
        row = db.get(PayrollEntry, payment["payrollEntryId"])
        assert (row.amount, row.entry_date) == (90.75, NEXT)
    assert client.get(f"/api/owner/workers/{worker}/salary-detail?period=all").json()["totalPaid"] == 0


def test_repayment_restore_checks_remaining_debt(owner):
    client, worker = owner
    _buy(client, worker)
    payment = _repayment(client, worker)
    assert client.delete(f"{PIGGY}/transactions/{payment['id']}").status_code == 200
    history = client.get("/api/owner/audit-log?action=piggy.transaction.delete").json()
    restore = f"{PIGGY}/deletions/{history['items'][0]['id']}/restore"
    replacement = _repayment(client, worker, 100)
    assert client.post(restore).status_code == 409
    assert client.get(PIGGY).json()["combinedBalance"] == -100
    assert client.delete(f"{PIGGY}/transactions/{replacement['id']}").status_code == 200
    assert client.post(restore).status_code == 200
    assert client.post(restore).status_code == 200
    assert client.get(PIGGY).json()["combinedBalance"] == -80


def test_automatic_repayment_uses_outstanding_group_not_lifetime_purchases(owner):
    client, worker = owner
    _buy(client, worker, 1000, resourceGroup="wash")
    assert _repayment(client, worker, 1000)["resourceGroup"] == "wash"
    _buy(client, worker, 250, resourceGroup="detailing")
    assert _repayment(client, worker, 200)["resourceGroup"] == "detailing"
    state = client.get(PIGGY).json()
    assert state["detailing"]["netPiggy"] == -200
    assert state["spenderDebts"][0]["totalSpent"] == 50


def test_automatic_repayment_preserves_explicit_source_and_resets_after_payoff(owner):
    client, worker = owner
    _buy(client, worker, 500, resourceGroup="wash")
    forced = client.post(f"{PIGGY}/repay", json={"workerId": worker, "amount": 500, "resourceGroup": "general"})
    assert forced.status_code == 200 and forced.json()["resourceGroup"] == "general"
    _buy(client, worker, 90, resourceGroup="detailing")
    assert _repayment(client, worker, 90)["resourceGroup"] == "detailing"
    assert client.get(PIGGY).json()["combinedBalance"] == -590


def test_own_purchase_retry_returns_the_same_operation(owner):
    client, worker = owner
    first = _buy(client, worker, clientRequestId="purchase")
    retry = _buy(client, worker, clientRequestId="purchase")
    assert retry == first
    assert client.get(PIGGY).json()["spenderDebts"][0]["totalSpent"] == 100


def test_retry_key_cannot_report_success_for_a_different_operation(owner):
    client, worker = owner
    _buy(client, worker, clientRequestId="purchase")
    deposit = {"resourceGroup": "wash", "amount": 55, "clientRequestId": "deposit"}
    assert client.post(f"{PIGGY}/deposit", json=deposit).status_code == 200
    for key in ("purchase", "deposit"):
        repayment = {"workerId": worker, "amount": 100, "clientRequestId": key}
        assert client.post(f"{PIGGY}/repay", json=repayment).status_code == 409
        assert client.post(f"{PIGGY}/adjust", json={**deposit, "clientRequestId": key}).status_code == 409
    assert client.post(f"{PIGGY}/deposit", json={**deposit, "amount": 70}).status_code == 409
    state = client.get(PIGGY).json()
    assert state["spenderDebts"][0]["totalSpent"] == 100
    assert state["combinedBalance"] == 55


def test_empty_request_key_does_not_link_independent_deposits(owner):
    client, _ = owner
    for amount in (40, 50):
        response = client.post(f"{PIGGY}/deposit", json={
            "resourceGroup": "wash", "amount": amount, "clientRequestId": "",
        })
        assert response.status_code == 200, response.text
    assert client.get(PIGGY).json()["combinedBalance"] == 90


class OwnerDistributionTests(MoneyFixTestBase):
    def test_expense_edit_cannot_change_amount_of_paid_shares(self):
        self._create_completed_booking(price=10000, workers=[
            {"workerId": "w1", "workerName": "Мастер", "percent": 30}
        ])
        headers = self._auth_headers(self.owner_token)
        detail = self.client.get("/api/owner/owners/salary-detail?period=all", headers=headers).json()
        owner_id = next(o["ownerId"] for o in detail["owners"] if o["totalAccrued"] > 0)
        payment = self.client.post("/api/owner/owners/pay-salary", headers=headers,
                                   json={"ownerId": owner_id, "amount": 125.25})
        assert payment.status_code == 200, payment.text
        path = "/api/expenses/" + payment.json()["expenseId"]
        assert self.client.patch(path, headers=headers, json={"amount": 450}).status_code == 409
        note = self.client.patch(path, headers=headers, json={"amount": 125.25, "note": "Сверено"})
        assert note.status_code == 200, note.text


def test_salary_categories_have_no_mirror_but_real_withdrawal_counts(owner):
    client, worker = owner
    expense = {"title": "ЗП", "category": "Зарплаты", "date": DAY, "amount": 250, "resourceGroup": "wash"}
    created = client.post("/api/expenses", json=expense)
    assert created.status_code == 200, created.text
    path = "/api/expenses/" + created.json()["id"]
    state = client.get(PIGGY).json()
    assert state["combinedBalance"] == 0
    assert state["transactions"] == []
    assert client.patch(path, json={"category": "Материалы"}).status_code == 200
    assert client.get(PIGGY).json()["combinedBalance"] == -250
    assert client.patch(path, json={"category": "Зарплата"}).status_code == 200
    assert client.get(PIGGY).json()["transactions"] == []
    _buy(client, worker, 15, source="piggy", expenseCategory="Зарплаты")
    assert client.get(PIGGY).json()["combinedBalance"] == -15


def test_income_kopecks_roundtrip_between_budget_and_piggy(owner):
    client, _ = owner
    body = {"amount": 150.25, "source": "Аренда", "resourceGroup": "wash", "date": DAY}
    response = client.post("/api/owner/incomes", json=body)
    assert response.status_code == 201, response.text
    assert client.get(PIGGY).json()["combinedBalance"] == 150.25
    path = "/api/owner/incomes/" + response.json()["id"]
    assert client.patch(path, json={"amount": 140.16}).status_code == 200
    assert client.get(PIGGY).json()["combinedBalance"] == 140.16
    wallet = client.get("/api/owner/wallet", params={"date_from": DAY, "date_to": DAY}).json()
    assert wallet["totalIncome"] == 140.16
    assert client.patch(path, json={"resourceGroup": ""}).status_code == 200
    assert client.get(PIGGY).json()["combinedBalance"] == 0


@pytest.mark.parametrize(("kind", "url"), [("bonus", "/api/expenses"), ("deduction", "/api/owner/incomes")])
def test_budget_edit_respects_payroll_precision_and_date(owner, kind, url):
    from app.database import SessionLocal
    from app.models import PayrollEntry

    client, worker = owner
    response = client.post("/api/payroll/entries", json={
        "workerId": worker, "kind": kind, "amount": 125, "note": "Сверка",
    })
    assert response.status_code == 200, response.text
    with SessionLocal() as db:
        entry = db.scalar(select(PayrollEntry).where(PayrollEntry.kind == kind))
        path = f"{url}/{entry.expense_id or entry.income_id}"
    assert client.patch(path, json={"amount": 132.50}).status_code == 422
    assert client.patch(path, json={"amount": 133, "date": NEXT}).status_code == 200
    with SessionLocal() as db:
        edited = db.get(PayrollEntry, entry.id)
        assert (edited.amount, edited.entry_date) == (133, NEXT)
    assert client.get(PIGGY).json()["combinedBalance"] == 0


@pytest.mark.parametrize(("model", "extra"), [
    ("IncomeCreateRequest", {"source": "Аренда", "amount": 100}),
    ("IncomeUpdateRequest", {}),
    ("PiggyBankWithdrawRequest", {"materialName": "Воск", "materialCost": 100}),
    ("PiggyBankAdjustRequest", {"amount": 100}),
    ("PiggyBankDepositRequest", {"amount": 100}),
])
def test_invalid_calendar_date_rejected(model, extra):
    from app import schemas

    with pytest.raises(ValidationError):
        getattr(schemas, model)(resourceGroup="wash", date="31.02.2026", **extra)


def test_invalid_income_group_and_sub_kopeck_amounts_rejected():
    from app import schemas

    for model, extra in [
        (schemas.IncomeCreateRequest, {"source": "Аренда", "resourceGroup": "typo", "amount": 100}),
        (schemas.IncomeUpdateRequest, {"resourceGroup": "typo"}),
        (schemas.ExpenseCreateRequest, {"title": "Воск", "category": "Материалы", "amount": "1.005"}),
        (schemas.ExpenseUpdateRequest, {"amount": "1.005"}),
        (schemas.IncomeUpdateRequest, {"amount": "1.005"}),
        (schemas.PiggyBankWithdrawRequest, {"materialName": "Воск", "materialCost": "1.005"}),
        (schemas.PiggyBankAdjustRequest, {"amount": "1.005"}),
        (schemas.PiggyBankDepositRequest, {"amount": "0.001"}),
    ]:
        with pytest.raises(ValidationError):
            model(**{"date": DAY, "resourceGroup": "wash", **extra})
