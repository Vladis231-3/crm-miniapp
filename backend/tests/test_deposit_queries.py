"""Контроль запросов и точности чтения абонементов на SQLite в памяти."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session


@pytest.fixture
def deposits(monkeypatch, tmp_path):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main as app
    from app.database import Base

    monkeypatch.setattr(app, "_deposit_month_label", lambda: "01.2027")
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    reads = []
    start = datetime(2026, 12, 1, tzinfo=UTC)
    try:
        with Session(engine, expire_on_commit=False) as db:
            client = app.Client(
                id="sub", name="Anna", phone="123", deposit_active=True,
                deposit_plan="washes", deposit_washes_included=2,
                deposit_washes_carryover=True, deposit_monthly=900, deposit_min_balance=100,
            )
            db.add_all([
                client,
                app.Client(id="inactive", name="Other", phone="234"),
                app.Client(id="deleted", name="Deleted", phone="345", deposit_active=True, deleted_at=start),
                app.DepositMonth(id="dec", client_id=client.id, month="12.2026", carryover_washes=1,
                                 subscription=800, wash_total=77, wash_count=None, wash_limit=None),
            ])
            for key, fields in [
                ("paid", {}), ("cash", {"payment_type": "cash"}), ("deleted", {"deleted_at": start}),
                ("wrong", {"client_id": "inactive"}), ("cancelled", {"status": "cancelled"}),
            ]:
                details = {"client_id": client.id, "status": "completed", "payment_type": "credit", **fields}
                db.add(app.Booking(
                    id=key, date="31.12.2026", time="09:00", service="Wash", service_id="wash",
                    client_name="Anna", client_phone="123", car="Kia", plate="A123BC77",
                    duration=45, box="1", price=999, **details,
                ))
            for index, (day, kind, value, booking) in enumerate([
                ("01.12.2026", "topup", "100.10", None),
                ("02.12.2026", "wash_deduction", "-30.05", "paid"),
                ("01.01.2027", "adjust", "-1.01", None),
                ("02.01.2027", "wash_deduction", "-50.10", "paid"),
                ("02.01.2027", "wash_deduction", "-15.25", "paid"),
                ("02.01.2027", "wash_deduction", "1.00", "paid"),
                ("02.01.2027", "wash_deduction", "-1", "cash"),
                ("02.01.2027", "wash_deduction", "-1", "deleted"),
                ("02.01.2027", "wash_deduction", "-1", "wrong"),
                ("02.01.2027", "wash_deduction", "-1", "cancelled"),
                ("02.01.2027", "wash_deduction", "-1", "missing"),
            ]):
                db.add(app.DepositTransaction(
                    id=str(index), client_id=client.id, date=day, transaction_type=kind,
                    amount=Decimal(value), balance_after=0, booking_id=booking,
                    created_at=start + timedelta(minutes=index),
                ))
            db.commit()

            @event.listens_for(engine, "before_cursor_execute")
            def capture(conn, cursor, statement, params, context, many):
                if statement.startswith("SELECT"):
                    reads.append(statement)

            yield app, db, client, reads
    finally:
        engine.dispose()


def test_list_does_not_query_per_client_and_keeps_cents(deposits):
    app, db, client, reads = deposits

    def summary():
        db.expunge_all()
        reads.clear()
        result = app.list_deposit_clients(db=db, session_data={"role": "admin"})
        assert len(reads) == 4
        assert "deposit_transactions.description" not in " ".join(reads)
        return result

    first, = summary()
    assert first.clientId == client.id and first.monthPending and first.needsTopUp
    assert (first.monthWashCount, first.planWashLimit, first.washesLeft) == (1, 3, 2)
    for i in range(12):
        db.add(app.Client(
            id=f"new{i}", name=f"New {i:02}", phone=f"555{i}", deposit_active=True, deposit_min_balance=10,
        ))
        for n in range(100):
            db.add(app.DepositTransaction(
                id=f"top-{i}-{n}", client_id=f"new{i}", date="05.01.2027", transaction_type="topup",
                amount=Decimal("0.10"), balance_after=0,
            ))
    db.add(app.DepositMonth(id="closed", client_id="new0", month="01.2027"))
    db.commit()
    items = summary()
    assert len(items) == 13 and items[0] == first
    assert all(item.balance == 10 and not item.needsTopUp for item in items[1:])
    assert items[1].clientId == "new0" and not items[1].monthPending


@pytest.mark.parametrize(("plan", "payable"), [
    ("washes", 600), ("fee", 834.65), ("per_wash", 65.35), ("unlimited", 834.65),
])
def test_overview_groups_charges_and_respects_closed_months(deposits, plan, payable):
    app, db, client, reads = deposits
    client.deposit_plan = plan
    db.commit()
    result = app._deposit_overview(db, client.id, client)
    assert len(reads) == 3
    assert result.monthWashCount == 1 and result.monthWashTotal == 65.35
    assert result.monthPayable == payable
    assert result.carriedWashes == 1 and result.planWashLimit == (3 if plan == "washes" else 0)
    assert [txn.id for txn in result.transactions] == [str(i) for i in reversed(range(11))]
    assert result.transactions[0].car == result.transactions[0].plate == ""
    assert result.transactions[7].car == "Kia" and result.transactions[7].plate == "A123BC77"
    january, december = result.monthRows
    assert january.month == "01.2027" and january.carriedWashes == 1 and not january.closed
    assert december.closed and december.washTotal == 77 and december.washCount == 1
    assert december.washLimit is None and december.subscription == 800
    assert december.balanceStart == 0 and december.balanceAfter == january.balanceStart == 70.05
    assert january.adjust == -1.01 and january.balanceAfter == result.balance == -0.31


def test_overview_closed_month_without_operations_uses_snapshot(deposits):
    app, db, client, reads = deposits
    db.add(app.DepositMonth(
        id="feb", client_id=client.id, month="02.2027", wash_total=99, wash_count=6, wash_limit=4,
    ))
    db.commit()
    result = app._deposit_overview(db, client.id, client)
    assert len(reads) == 3
    february = result.monthRows[0]
    assert (february.washTotal, february.washCount, february.washLimit) == (99, 6, 4)
    assert february.balanceStart == february.balanceAfter == result.balance
