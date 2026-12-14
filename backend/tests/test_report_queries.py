"""Инварианты выборок отчётов на SQLite в памяти, без запуска бота или API."""
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, event, inspect
from sqlalchemy.orm import Session


@pytest.fixture
def reports(tmp_path, monkeypatch):
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("APP_ENV", "test")
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main as app

    engine = create_engine("sqlite:///:memory:")
    app.Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(app.Client(id="c", name="Client", phone="123"))
        for key in ("owner", "inactive", "worker", "extra"):
            db.add(app.StaffUser(
                id=key, login=key, name=key, password_hash="test",
                role="owner" if key in ("owner", "inactive") else "worker", active=key != "inactive",
            ))
        db.add(app.StockItem(id="soap", name="Soap", unit="l", qty=40, unit_price=50, category="Wash"))
        db.add(app.Service(id="wash", name="Wash", category="wash", duration=30, price=1000,
                           materials=[{"stockItemId": "soap", "qty": 2}]))
        db.add(app.Service(id="other", name="Other", category="wash", duration=20, price=200,
                           materials=[{"stockItemId": ["bad"]}]))
        db.commit()
    try:
        yield app, engine
    finally:
        engine.dispose()


DAY = "02.02.2026"
OWNER = {"actorId": "owner", "role": "owner"}


def add_visits(reports, start, stop, day=DAY):
    app, engine = reports
    with Session(engine) as db:
        for i in range(start, stop):
            bid = f"b-{i}"
            # В старой истории могут отсутствовать услуга и замороженный расчёт.
            b = app.Booking(
                id=bid, date=day, time="12:00", duration=30, status="completed", box="B",
                service_id="wash" if i % 2 == 0 else "removed", service="Wash", price=1200,
                client_id="c", client_name="Client", client_phone="123", payment_type="cash",
                payment_settled=True, worker_links=[
                    app.BookingWorker(worker_id="worker", worker_name="Master", percent=30),
                ], additional_services=[
                    app.BookingAdditionalService(
                        id=f"a{i}", name="Extra", price=200, duration=10, worker_links=[
                            app.AdditionalServiceWorker(worker_id="extra", worker_name="Other", percent=20)
                        ],
                    ),
                ],
            )
            db.add(b)
            for label, amount, oid in (("paid", "10.25", "owner"), ("pending", "20.50", "owner"),
                                       ("hidden", "75.00", "inactive")):
                db.add(app.OwnerProfitShare(
                    id=f"{label}-{i}", booking_id=bid, owner_id=oid, amount=Decimal(amount),
                    date=day, status="paid" if label == "paid" else "pending",
                ))
            for deleted in (True, False):
                db.add(app.PiggyBankTransaction(
                    id=f"p-{i}-{deleted}", booking_id=bid, date=day, purpose="test",
                    amount=42, transaction_type="deposit_24percent",
                    deleted_at=datetime(2026, 2, 4, tzinfo=UTC) if deleted else None,
                ))
        db.commit()


def read_report(reports, func, **kwargs):
    app, engine = reports
    queries = []

    def count(conn, cursor, statement, params, context, many):
        if statement.lstrip().startswith("SELECT"):
            queries.append(statement)

    event.listen(engine, "before_cursor_execute", count)
    try:
        with Session(engine) as db:
            data = getattr(app, func)(db=db, session_data=OWNER, date_from=DAY, date_to=DAY, **kwargs)
            return data, len(queries)
    finally:
        event.remove(engine, "before_cursor_execute", count)


def test_report_cost_does_not_scale_per_booking(reports):
    endpoints = {
        "get_owner_archive": {},
        "get_owner_money_flow": {},
        "get_owner_bookings_history_totals": {},
        "get_wallet": {},
        "owner_salary_detail": {"period": "all"},
        "owner_worker_salary_detail": {"worker_id": "extra", "period": "custom"},
    }
    add_visits(reports, 0, 2)
    small = {key: read_report(reports, key, **params)[1] for key, params in endpoints.items()}
    add_visits(reports, 2, 30)
    add_visits(reports, 30, 35, day="02.01.2026")
    results = {}
    for key, params in endpoints.items():
        results[key], count = read_report(reports, key, **params)
        assert count <= small[key] + 1, (key, small[key], count)
        assert count < 30

    archive = results["get_owner_archive"]
    flow = results["get_owner_money_flow"]
    history = results["get_owner_bookings_history_totals"]
    salary = results["owner_salary_detail"]
    assert archive.summary.bookingCount == flow.summary.bookingCount == 30
    assert archive.summary.ownersAccrued == flow.summary.allocatedOwners == salary.totalAccrued == 30 * 30.75
    assert archive.summary.ownersPaid == salary.totalPaid == 30 * 10.25
    assert len(history.owners) == len(archive.owners) == len(salary.owners) == 1
    assert archive.owners[0].bookingCount == history.owners[0].bookingCount == 30
    assert history.owners[0].totalAccrued == 30 * 20.50
    assert {s.workerName for s in salary.owners[0].shares} == {"Master"}
    assert archive.summary.piggyDeposit == flow.summary.allocatedPiggy == history.piggy[0].amount == 30 * 42
    assert flow.summary.allocatedMaterials == 15 * 100
    assert results["owner_worker_salary_detail"].totalEarned == 30 * 40
    assert results["get_wallet"].bookingCount == 30


def test_batch_boundary_and_postings_outside_booking_period(reports):
    app, engine = reports
    from app.report_queries import load_report_splits

    add_visits(reports, 0, 2)
    with Session(engine) as db:
        db.get(app.PiggyBankTransaction, "p-1-False").date = "03.02.2026"
        db.commit()
        # Два заказа в разных пакетах. Отсутствующие ID не создают пустых проводок.
        batch = [db.get(app.Booking, "b-0"), *(app.Booking(id=str(i)) for i in range(499)),
                 db.get(app.Booking, "b-1")]
        data = load_report_splits(db, batch)
        assert set(data.transactions) == set(data.shares) == {"b-0", "b-1"}
    archive, _ = read_report(reports, "get_owner_archive")
    assert archive.summary.piggyDeposit == 84
    assert archive.summary.piggyTxCount == 1


def test_worker_index_upgrades_existing_database(reports, monkeypatch):
    _, engine = reports
    from app import database, migrations_extra

    monkeypatch.setattr(database, "engine", engine)
    with engine.begin() as conn:
        conn.exec_driver_sql("DROP INDEX ix_asvc_workers_worker_id")
    for _ in range(2):
        migrations_extra.upgrade_additional_worker_index()
    indexes = inspect(engine).get_indexes("additional_service_workers")
    assert any(idx["column_names"] == ["worker_id", "additional_service_id"] for idx in indexes)


def test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates(reports):
    app, _ = reports
    from app.piggy_weekly import weekly_balances

    class CountedRows(list):
        scans = 0

        def __iter__(self):
            self.scans += 1
            return super().__iter__()

    saturday = date(2026, 1, 3)
    stamp = datetime(2026, 1, 5, 9, tzinfo=UTC)
    rows = CountedRows()
    visible = []

    def movement(key, delta, amount, group="wash", show=False):
        day = (saturday + timedelta(days=delta)).strftime("%d.%m.%Y")
        rows.append(app.PiggyBankTransaction(
            id=key, amount=Decimal(amount), transaction_type="adjust", purpose=key, date=day,
            created_at=stamp, resource_group=group,
        ))
        if show:
            visible.append(app.PiggyBankTransactionPayload(
                id=key, amount=float(amount), transactionType="adjust", purpose=key, date=day,
                createdAt=stamp, resourceGroup=group,
            ))

    for i in range(1, 101):
        movement(f"week-{i}", -7 * i, "2.50", show=True)
    movement("opening", -2, "50", group="general")
    movement("invisible", 0, "-1.33")
    movement("income", 1, "100.25")
    movement("first", 2, "-2.55", show=True)
    movement("second", 2, "-4.12", show=True)
    movement("later", 3, "-20")
    movement("next", 7, "30", show=True)
    # Не полагаемся на исходный порядок БД, включая совпадающие время и дату.
    rows.reverse()
    result = weekly_balances(rows, visible, app.PIGGY_GROUPS, saturday + timedelta(days=2), app.parse_dmy)
    assert rows.scans == 1
    assert result == {"wash": (250, 8), "general": (50, 0), "detailing": (0, 0)}
    for item in visible[-3:-1]:
        assert item.weekStart == "03.01.2026"
        assert item.weekStartBalance == 250
        assert item.weeklyWithdrawn == 8
        assert item.weeklyBalance == 242
    assert visible[-1].weekStartBalance == 322.25


def test_period_piggy_keeps_late_postings_unpaid_and_cancelled_visits(reports):
    app, engine = reports
    add_visits(reports, 0, 6, day="30.12.2025")
    with Session(engine) as db:
        db.get(app.Booking, "b-1").status = "cancelled"
        db.get(app.Booking, "b-2").payment_settled = False
        db.get(app.Booking, "b-3").deleted_at = datetime(2026, 1, 10, tzinfo=UTC)
        db.get(app.Booking, "b-4").date = "2026-02-02"
        db.get(app.PiggyBankTransaction, "p-0-False").date = DAY
        db.get(app.OwnerProfitShare, "paid-5").date = DAY
        db.commit()
    loaded = []
    with Session(engine) as db:
        @event.listens_for(db, "loaded_as_persistent")
        def capture(_, obj):
            if isinstance(obj, app.BookingAdditionalService):
                loaded.append(obj.id)

        data = app.get_piggy_bank(db=db, session_data=OWNER, date_from=DAY, date_to=DAY)
    assert sorted(loaded) == ["a2", "a4"]
    assert data.balance == 4 * 42
    assert [(t.bookingId, t.bookingDate) for t in data.transactions] == [("b-0", "30.12.2025")]
    assert [s.bookingId for s in data.ownerProfitShares] == ["b-5"]
    assert data.ownerProfitPaid == 10.25
    with Session(engine) as db:
        all_time = app.get_piggy_bank(db=db, session_data=OWNER)
    assert data.notInPiggy == all_time.notInPiggy
    assert ("cancelled", "b-1") in {(row.reason, row.bookingId) for row in data.notInPiggy}


def test_wallet_and_daily_use_exact_ledger_amounts_without_hydrating_all_rows(reports):
    app, engine = reports
    with Session(engine) as db:
        for key in ("regular", "repay", "payroll", "cash", "salary"):
            db.add(app.Expense(
                id=key, title=key, amount=Decimal("3.01"), date=DAY,
                category=" ЗАРПЛАТЫ " if key == "salary" else "other",
            ))
        for key in ("bonus", "ordinary"):
            db.add(app.Income(id=key, source=key, amount=Decimal("6.27"), created_by_id="owner", date=DAY))
        db.add(app.PayrollEntry(
            id="entry", actor_id="owner", actor_role="owner", worker_id="worker", amount=100,
            kind="bonus", expense_id="payroll", income_id="bonus",
        ))
        for kind, link, amount in (("expense", "regular", "-999"), ("debt_repayment", "repay", "-1.09"),
                                   ("manual_deposit", None, "8.00")):
            db.add(app.PiggyBankTransaction(
                id=kind, transaction_type=kind, expense_id=link, date=DAY, amount=Decimal(amount), purpose=kind,
            ))
        db.commit()
    with Session(engine) as db:
        expected = sum(t.amount for t in app._piggy_ledger(db))
        assert expected == Decimal("7.16")
    with Session(engine) as db:
        @event.listens_for(db, "loaded_as_persistent")
        def no_orm(_, obj):
            pytest.fail(f"unexpected ORM object: {type(obj)}")

        assert sum(row[2] for row in app._piggy_amounts(db)) == expected
        daily = app._piggy_daily_aggregates(db, ["wash"])
        assert app._piggy_day_net(daily["wash"][date(2026, 2, 2)]) == float(expected)
    wallet, _ = read_report(reports, "get_wallet")
    assert wallet.piggyBankBalance == float(expected)
