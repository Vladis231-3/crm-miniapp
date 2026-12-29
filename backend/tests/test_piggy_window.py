"""Short windows must match the complete financial journal to the last kopeck."""

import os
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, make_url
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateSchema


@pytest.fixture(params=["sqlite", "postgresql"])
def journal(request, monkeypatch):
    from app import main as app
    from app.database import Base

    pg = request.param == "postgresql"
    if pg and not os.getenv("TEST_POSTGRES_URL"):
        pytest.skip("Для дополнительной проверки на PostgreSQL нужен TEST_POSTGRES_URL")
    url = make_url(os.environ["TEST_POSTGRES_URL"]).set(drivername="postgresql+psycopg") if pg else "sqlite:///:memory:"
    engine = create_engine(url)
    monkeypatch.setattr(app, "_local_today", lambda: date(2026, 1, 7))
    try:
        # Temporary schema lives inside a single transaction that always rolls back.
        with engine.connect() as conn:
            if pg:
                schema = f"test_journal_{uuid4().hex}"
                conn.execute(CreateSchema(schema))
                conn = conn.execution_options(schema_translate_map={None: schema})
            Base.metadata.create_all(conn)
            with Session(conn) as db:
                yield app, db
    finally:
        engine.dispose()


def test_filtered_ledger_matches_full_history(journal):
    app, db = journal
    start = datetime(2026, 1, 1, 12, tzinfo=UTC)
    db.add(app.StaffUser(id="owner", login="owner", name="Owner", password_hash="test",
                         role="owner", is_primary_owner=True))
    db.add(app.Client(id="client", name="Клиент", phone="123"))
    db.add(app.Service(id="s1", name="Мойка", category="wash", duration=45, price=800))
    db.flush()
    for status in ("completed", "cancelled"):
        db.add(app.Booking(id=status, client_id="client", client_name="Клиент", client_phone="123",
                           service_id="s1", service="Мойка", date="05.01.2026", time="09:00", price=800,
                           box="1", status=status, duration=45, payment_settled=True, payment_type="cash"))
    dates = ["02.01.2026", "03.01.2026", "04.01.2026", "07.01.2026", "2026-01-05",
             "09.01.2026", "13.12.2025", "bad", "1.1.2025"]
    for i, label in enumerate(dates):
        group = app.PIGGY_GROUPS[i % 3]
        stamp = start + timedelta(days=i)
        db.add(app.Income(id=f"i{i}", source="касса", date=label, created_by_id="owner", resource_group=group,
                          amount=Decimal("27.07"), created_at=stamp))
        db.add(app.Expense(id=f"e{i}", category="  ЗАРПЛАТА " if i == 4 else "химия", date=label, title="Расход",
                           amount=Decimal("17.05"), resource_group=group, created_at=stamp))
    db.flush()
    db.add(app.PayrollEntry(id="pay", worker_id="owner", actor_id="owner", actor_role="owner",
                            kind="payout", expense_id="e5", income_id="i3", amount=10))

    def movement(key, amount, day, kind="manual_deposit", **kwargs):
        db.add(app.PiggyBankTransaction(
            id=f"p{key}", transaction_type=kind, purpose="операция", amount=Decimal(str(amount)),
            date=day, created_at=start + timedelta(minutes=key), **kwargs,
        ))

    movement(0, "20.05", dates[0], "adjust")
    movement(1, "7.05", dates[0])
    movement(2, "-11.01", dates[1], "material_withdrawal", expense_id="e6")
    movement(3, "25.09", dates[1])
    movement(4, "91.34", dates[2], "deposit_24percent", booking_id="completed")
    movement(5, "17.55", dates[2], "deposit_24percent", booking_id="cancelled")
    movement(6, "-6.00", dates[4], "expense", expense_id="e0")
    movement(7, "-8.50", dates[1], "debt_repayment", resource_group="general")
    movement(8, "19.04", dates[5], "deposit_return")
    movement(9, "1000.00", dates[2], deleted_at=start)
    for i in range(120):
        movement(i + 10, "-0.01" if i % 2 else "0.03", dates[i % len(dates)],
                 resource_group=app.PIGGY_GROUPS[i % 3])
    db.flush()
    db.expire_all()
    owner = {"role": "owner", "actorId": "owner", "displayName": "Owner"}

    def report(left, right, booking_id):
        return app.get_piggy_bank(date_from=left, date_to=right, booking_id=booking_id,
                                  session_data=owner, db=db).model_dump(mode="json")

    for args in [
        ("03.01.2026", "07.01.2026", None), ("02.01.2026", "02.01.2026", None),
        ("06.01.2026", "06.01.2026", None), (None, dates[1], None), (dates[2], None, None),
        (dates[1], dates[4], "completed"), ("20.02.2028", "21.02.2028", None),
    ]:
        optimized = report(*args)
        with patch.object(app, "load_piggy_window", return_value=None):
            reference = report(*args)
        assert optimized == reference, args
        assert {"after_adjust", "cancelled"} <= {x["reason"] for x in optimized["notInPiggy"]} or args[2]

    data = app._build_bootstrap(db, owner, compact=True, defer_history=True, session_version=2)
    assert data.clientCount == 1
    assert {item.id for item in data.incomes} == {f"i{i}" for i in range(len(dates))}
