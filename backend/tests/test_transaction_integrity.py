"""Проверки инвариантов на настоящих HTTP-маршрутах и изолированных базах SQLite и PostgreSQL."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

import pytest
from sqlalchemy import func, select

from .integrity_fixtures import (
    BASE,
    BOOKING,
    WASH,
    concurrent,
    crm_fixture,
    make_material_booking,
    post,
    template_fixture,
)

__all__ = ["crm_fixture", "template_fixture"]


def test_concurrent_deposit_requests(crm):
    def topup(value):
        return post(crm, BASE + "/topup", {"clientId": "one", "amount": value, "clientRequestId": f"op-{value}"})

    rows = concurrent(topup, 1000, 1000, 2000)
    assert len({row["id"] for row in rows}) == 2
    data = crm.api.get(BASE).json()
    assert data["balance"] == 3000
    assert {row["balance_after"] for row in data["transactions"]} in ({1000, 3000}, {2000, 3000})
    concurrent(lambda body: post(crm, BASE + "/washes", body), *([WASH | {"clientRequestId": "wash"}] * 2))
    data = crm.api.get(BASE).json()
    assert data["balance"] == 2000 and data["monthWashCount"] == 1
    assert crm.api.post(BASE + "/washes", json=WASH | {"price": 2000, "clientRequestId": "wash"}).status_code == 409


def test_replay_is_bound_to_client_actor_operation_and_data(crm):
    original = {"clientId": "one", "amount": 500, "clientRequestId": "a"}
    tx = post(crm, BASE + "/topup", original)
    assert post(crm, BASE + "/topup", original)["id"] == tx["id"]
    for url, patch in [
        (BASE + "/topup", {"amount": 501}),
        (BASE + "/topup", {"note": "другая операция"}),
        (BASE + "/adjust", {}),
        (BASE.replace("one", "two") + "/topup", {"clientId": "two"}),
    ]:
        assert crm.api.post(url, json=original | patch).status_code == 409
    assert crm.api.post(BASE + "/topup", json=original | {"clientId": "two"}).status_code == 422
    crm.actor["actorId"] = "owner-2"
    assert crm.api.post(BASE + "/topup", json=original).status_code == 409
    assert crm.api.get(BASE).json()["balance"] == 500
    assert crm.api.get(BASE.replace("one", "two")).json()["balance"] == 0


@pytest.mark.parametrize("plan, expected", [("fee", 4000), ("unlimited", 4000), ("per_wash", 2000), ("washes", 3000)])
def test_protect_deposit_and_history(crm, plan, expected):
    patch = {"clientId": "one", "depositPlan": plan, "depositWashesIncluded": 1}
    assert crm.api.patch(BASE, json=patch).status_code == 200
    post(crm, BASE + "/topup", {"clientId": "one", "amount": 4000})
    for key in ("first", "second"):
        overview = post(crm, BASE + "/washes", WASH | {"clientRequestId": key})
    txn = next(t for t in overview["transactions"] if t["bookingId"])
    url = "/api/bookings/" + txn["bookingId"]
    assert crm.api.delete("/api/clients/one").status_code == 409
    assert crm.api.delete(url).status_code == 409
    assert crm.api.patch(url, json={"status": "cancelled"}).status_code == 409
    day = "-".join(reversed(txn["date"].split(".")))
    for entity in ("bookings", "piggy"):
        body = {"entities": [entity], "mode": "range", "dateFrom": day, "dateTo": day}
        for endpoint in ("preview", "execute"):
            assert crm.api.post("/api/owner/data-cleanup/" + endpoint, json=body).status_code == 409
    assert crm.api.get(BASE).json()["balance"] == 2000
    closed = post(crm, BASE + "/settle-month", {"clientId": "one", "month": overview["monthLabel"]})
    assert closed["balance"] == expected
    assert crm.api.delete(url).status_code == 409
    assert post(crm, BASE + "/washes", WASH | {"clientRequestId": "second"})["balance"] == expected


def test_legacy_orphan_blocks_settlement(crm):
    data = post(crm, BASE + "/washes", WASH)
    bid = data["transactions"][0]["bookingId"]
    with crm.db.begin() as db:
        db.get(crm.m.Booking, bid).deleted_at = crm.main._now()
    body = {"clientId": "one", "month": data["monthLabel"]}
    assert crm.api.post(BASE + "/settle-month", json=body).status_code == 409
    with crm.db() as db:
        assert db.scalar(select(func.count()).select_from(crm.m.DepositMonth)) == 0


def test_new_catalog_and_legacy_name_use_same_service(crm):
    data = post(crm, BASE + "/washes", WASH | {"serviceId": "", "service": "Мойка базовая"})
    with crm.db() as db:
        assert db.get(crm.m.Booking, data["transactions"][0]["bookingId"]).service_id == "s1"
    assert crm.api.post(BASE + "/washes", json=WASH | {"serviceId": "missing"}).status_code == 422
    for route in ("topup", "adjust"):
        invalid = {"clientId": "one", "amount": 500, "date": "31.02.2026"}
        assert crm.api.post(BASE + "/" + route, json=invalid).status_code == 422
    assert crm.api.post(BASE + "/settle-month", json={"clientId": "one", "month": "13.2026"}).status_code == 422


def test_multiple_masters_still_allowed_and_replay_cannot_change_time(crm):
    workers = [{"workerId": k, "workerName": name, "percent": 20} for k, name in (("w1", "Иван"), ("w2", "Олег"))]
    body = BOOKING | {"workers": workers, "clientRequestId": "booking-1"}
    first = post(crm, "/api/bookings", body)
    assert len(first["workers"]) == 2
    assert post(crm, "/api/bookings", body)["id"] == first["id"]
    assert crm.api.post("/api/bookings", json=body | {"time": "12:30"}).status_code == 409
    with crm.db() as db:
        assert db.get(crm.m.Booking, first["id"]).time == "12:00"



def test_parallel_completion_stock_and_resubmission(crm):
    bid, lines = make_material_booking(crm)
    url = f"/api/bookings/{bid}"
    body = {"status": "completed", "paymentSettled": True}
    responses = concurrent(lambda data: crm.api.patch(url, json=data), body, body)
    assert [r.status_code for r in responses] == [200, 200]
    assert crm.api.patch(url, json=body | {"materials": lines}).status_code == 200
    for new_lines in ([], [lines[0] | {"qty": 4}], [lines[0] | {"qty": 1}]):
        assert crm.api.patch(url, json={"materials": new_lines}).status_code == 409
    with crm.db() as db:
        m = crm.m
        assert db.get(m.StockItem, lines[0]["stockItemId"]).qty == 8
        assert db.scalars(select(m.StockWriteOff).where(m.StockWriteOff.booking_id == bid)).one().qty == 2
        assert db.scalars(select(m.Expense).where(m.Expense.booking_id == bid)).one().amount == 200
        assert db.get(m.Booking, bid).materials[0].qty == 2


@pytest.mark.parametrize("count", [1, 2])
def test_material_cap_and_automatic_reset(crm, count):
    bid, lines = make_material_booking(crm, count)
    assert crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True}).status_code == 200
    url = f"/api/owner/bookings/{bid}/money-split"
    original = crm.api.get(url).json()
    excess = 1000 - original["masterTotal"] - original["ownersTotal"]
    assert crm.api.put(url, json={"piggyDeposit": excess}).status_code == 400
    for data, target in [({"materialsCost": 325}, 325), ({}, 200 * count)]:
        response = crm.api.put(url, json=data)
        assert response.status_code == 200, response.text
        assert response.json()["materialsCost"] == target
        with crm.db() as db:
            m = crm.m
            assert db.scalar(select(func.sum(m.StockWriteOff.total_cost)).where(m.StockWriteOff.booking_id == bid)) == target
            assert db.scalar(select(func.sum(m.Expense.amount)).where(m.Expense.booking_id == bid)) == target
            assert all(db.get(m.StockItem, line["stockItemId"]).qty == 8 for line in lines)


@pytest.mark.parametrize("partial", [True, False])
def test_paid_owner_share_keeps_basis_and_expense(crm, partial):
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    url = f"/api/bookings/{bid}"
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    split = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()
    share = split["ownerShares"][0]
    amount = 100.50 if partial else share["amount"]
    payment = post(crm, "/api/owner/owners/pay-salary", {
        "ownerId": share["ownerId"], "amount": amount, "clientRequestId": "payout",
    })
    report = crm.api.get("/api/owner/owners/salary-detail?period=all").json()
    parts = [s for owner in report["owners"] for s in owner["shares"] if s["payoutId"] == payment["payoutId"]]
    assert len(parts) == 1 and parts[0]["bookingId"] == bid and parts[0]["paidAt"]
    assert parts[0]["amount"] == amount
    for _ in range(2):
        assert crm.api.delete(url).status_code == 409
    assert crm.api.patch(url, json={"paymentSettled": False}).status_code == 200
    assert crm.api.delete(url).status_code == 409
    with crm.db() as db:
        m = crm.m
        paid = db.scalar(select(func.sum(m.OwnerProfitShare.amount)).where(
            m.OwnerProfitShare.booking_id == bid, m.OwnerProfitShare.status == "paid"
        ))
        assert paid == db.get(m.Expense, payment["expenseId"]).amount == Decimal(str(amount))
        assert db.get(m.PayrollEntry, payment["payoutId"]).amount == paid
        assert db.scalar(select(m.OwnerProfitShare.amount).where(
            m.OwnerProfitShare.payout_entry_id == payment["payoutId"]
        )) == paid
        assert db.get(m.Booking, bid).deleted_at is None


def _populate_reset_history(crm):
    m = crm.m
    data = post(crm, BASE + "/washes", WASH)
    post(crm, BASE + "/settle-month", {"clientId": "one", "month": data["monthLabel"]})
    bid, _ = make_material_booking(crm)
    url = f"/api/bookings/{bid}"
    assigned = [{"workerId": "w1", "workerName": "Иван", "percent": 30}]
    assert crm.api.patch(url, json={"workers": assigned}).status_code == 200
    post(crm, url + "/additional-services", {
        "name": "Полировка", "priceMode": "subtract", "price": 200, "duration": 15,
        "workers": [{"workerId": "w2", "workerName": "Олег", "percent": 40}],
    })
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    share = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()["ownerShares"][0]
    post(crm, "/api/owner/owners/pay-salary", {
        "ownerId": share["ownerId"], "amount": "10.50", "clientRequestId": "payout-reset",
    })
    post(crm, "/api/contact", {
        "name": "Клиент", "phone": "+79990000013", "message": "Сохранить заявку", "source": "crm",
    })
    with crm.db.begin() as db:
        db.add_all([
            m.Income(id="inc", source="Доход", amount=700, date="10.01.2026", created_by_id="admin-1"),
            m.Outbox(id="pending", op_key="job", kind="tg_message"),
            m.PollingUpdate(id="update", status="failed", payload={"update_id": 41}),
            m.DataConsent(telegram_id="123"),
            m.DataCleanupBatch(id="batch", created_by_id="owner-1"),
            m.AuditLog(id="audit", action="piggy.delete", detail="история"),
            m.PiggyCashCount(id="count", date="01.01.2026", resource_group="wash", amount=20),
            m.WeeklyArchive(week_start="02.01.2026", week_end="08.01.2026"),
            m.Outsourcer(id="out", name="Подрядчик"),
            m.UploadedFile(id="image", filename="чек.jpg", mime_type="image/jpeg", data=b"receipt"*200),
            m.Penalty(id="pen", worker_id="w1", owner_id="owner-1", title="Тест", reason="Причина"),
            m.TelegramLinkCode(code="code", staff_id="admin-1", expires_at=crm.main._now()),
        ])
        db.flush()
        db.add(m.TrashItem(id="trash", batch_id="batch", entity_type="income", entity_id="old"))
        db.add(m.PiggyDeletion(audit_id="audit", snapshot={"amount": 11}))


def _reset_contents(db, m):
    return {
        name: db.execute(table.select().order_by(*table.primary_key.columns)).all()
        for name, table in m.Base.metadata.tables.items()
    }


def test_reset_plan_preview_rollback_and_second_reset(crm, monkeypatch):
    from app.reset_plan import CLEAR, RESEED, RETAIN

    m = crm.m
    assert {t.__tablename__ for t in (*CLEAR, *RESEED, *RETAIN, m.StaffUser)} == set(m.Base.metadata.tables)
    _populate_reset_history(crm)
    with crm.db() as db:
        preview = crm.main._owner_database_reset_preview(db)
        original = _reset_contents(db, m)
        assert [table for table, rows in original.items() if not rows] == []
        for table, count in preview.tableCounts.items():
            kept = preview.ownersPreserved if table == "staff_users" else 0
            assert len(original[table]) - kept == count, table
        with monkeypatch.context() as mp:
            def fault(*args, **kwargs):
                raise RuntimeError("seed failure")

            mp.setattr(crm.main, "seed_database", fault)
            with pytest.raises(RuntimeError, match="seed failure"):
                crm.main._perform_owner_database_reset(db)
            db.rollback()
        assert crm.main._owner_database_reset_preview(db) == preview
        assert _reset_contents(db, m) == original
        assert db.get(m.Income, "inc").amount == 700
        db.get(m.Outbox, "pending").locked_until = crm.main._now() + timedelta(minutes=5)
        db.commit()
        with pytest.raises(crm.main.HTTPException) as blocked:
            crm.main._perform_owner_database_reset(db)
        assert blocked.value.status_code == 409
        db.rollback()
        db.get(m.Outbox, "pending").locked_until = None
        db.get(m.PollingUpdate, "update").lease = "running"
        db.commit()
        with pytest.raises(crm.main.HTTPException) as blocked:
            crm.main._perform_owner_database_reset(db)
        assert blocked.value.status_code == 409
        db.rollback()
        db.get(m.PollingUpdate, "update").lease = None
        db.commit()
        for _ in range(2):
            crm.main._perform_owner_database_reset(db)
            db.commit()
            remaining = crm.main._owner_database_reset_preview(db)
            assert remaining.ownersPreserved == preview.ownersPreserved > 0
            assert remaining.employeesDeleted == 0
            assert remaining.servicesReset > 0
            assert all(remaining.tableCounts[t.__tablename__] == 0 for t in CLEAR)
            assert db.scalar(select(func.count()).select_from(m.DataConsent)) == 1
            result = _reset_contents(db, m)
            for table in RETAIN:
                assert result[table.__tablename__] == original[table.__tablename__]
            def owners(contents):
                return {
                    (r.id, r.login, r.password_hash, r.telegram_chat_id)
                    for r in contents["staff_users"] if r.role == "owner"
                }
            assert owners(original) == owners(result)


def test_expanded_reset_requires_new_consent_from_same_owner(crm):
    state = {
        "requestId": "before-upgrade", "approved": True,
        "finalizeAfter": (crm.main._now() - timedelta(days=1)).isoformat(),
    }
    for changes in ({}, {"requestedBy": "owner-1"}, {
        "planVersion": crm.main.OWNER_DATABASE_RESET_PLAN_VERSION, "requestedBy": "owner-2",
    }):
        with crm.db.begin() as db:
            crm.main._save_owner_database_reset_state(db, state | changes)
        response = crm.api.post("/api/owner/database-reset/execute", json={"requestId": state["requestId"]})
        assert response.status_code == 400
        with crm.db() as db:
            assert db.get(crm.m.Client, "one").phone == "+79990000001"


def test_failed_patch_rolls_back_money_stock_and_status_before_retry(crm, monkeypatch):
    bid, lines = make_material_booking(crm)
    m = crm.m
    item_id = lines[0]["stockItemId"]
    url = f"/api/bookings/{bid}"
    payload = {"status": "completed", "paymentSettled": True, "notes": "Проверка"}

    def fault(db, *args):
        db.flush()
        assert db.get(m.StockItem, item_id).qty == 8
        assert db.scalar(select(m.Expense.amount).where(m.Expense.booking_id == bid)) == 200
        raise crm.main.HTTPException(503, "notification fault")

    with monkeypatch.context() as mp:
        mp.setattr(crm.main, "_notify_workers_about_note", fault)
        response = crm.api.patch(url, json=payload)
        assert response.status_code == 503 and "notification fault" in response.text
    with crm.db() as db:
        booking = db.get(m.Booking, bid)
        assert booking.status == "scheduled" and not booking.payment_settled
        assert not booking.notes
        assert db.get(m.StockItem, item_id).qty == 10
        for model in (m.StockWriteOff, m.Expense, m.OwnerProfitShare, m.PiggyBankTransaction):
            assert db.scalar(select(model.id).where(model.booking_id == bid)) is None
    assert crm.api.patch(url, json=payload).status_code == 200
    with crm.db() as db:
        assert db.get(m.StockItem, item_id).qty == 8
        assert db.scalars(select(m.StockWriteOff).where(m.StockWriteOff.booking_id == bid)).one().qty == 2


def test_stock_receipt_replay_and_subtree_consistency(crm):
    items, cats = "/api/stock-items", "/api/stock-categories"
    root = post(crm, cats, {"name": "Корень"})["id"]
    leaf = post(crm, cats, {"name": "Вложенная", "parentId": root})["id"]
    receipt = {
        "clientRequestId": "receipt-1", "name": "Шампунь", "qty": 8, "unit": "шт",
        "unitPrice": 55.5, "categoryId": root, "category": "Старый текст",
    }
    first, second = concurrent(lambda data: post(crm, items, data), receipt, receipt)
    assert first["id"] == second["id"] and first["category"] == "Корень"
    assert crm.api.post(items, json=receipt | {"qty": 9}).status_code == 409
    url = f"{items}/{first['id']}"
    for key, name in [(leaf, "Вложенная"), (None, ""), (leaf, "Вложенная")]:
        result = crm.api.patch(url, json={"categoryId": key, "category": "Корень"})
        assert result.status_code == 200
        assert result.json().get("categoryId") == key and result.json()["category"] == name
    assert crm.api.patch(url, json={"categoryId": "absent"}).status_code == 422
    assert crm.api.patch(f"{cats}/{leaf}", json={"name": "Новая"}).status_code == 200
    with crm.db() as db:
        item = db.scalars(select(crm.m.StockItem).where(crm.m.StockItem.op_key == "receipt-1")).one()
        assert item.qty == 8 and item.category == "Новая" and item.category_id == leaf
    assert crm.api.delete(f"{cats}/{root}").status_code == 200
    with crm.db() as db:
        item = db.get(crm.m.StockItem, first["id"])
        assert item.qty == 8 and not item.category and item.category_id is None
        assert db.get(crm.m.StockCategory, leaf) is None


def test_earnings_match_completion_with_materials_and_additional_workers(crm):
    bid, _ = make_material_booking(crm)
    url = f"/api/bookings/{bid}"
    earnings = f"/api/worker/bookings/{bid}/earnings"
    workers = [{"workerId": "w1", "workerName": "Иван", "percent": 30}]
    assert crm.api.patch(url, json={"workers": workers}).status_code == 200
    assert crm.api.get(earnings).status_code == 403
    crm.actor.update(role="worker", actorId="w2")
    assert crm.api.get(earnings).status_code == 404
    crm.actor.update(actorId="w1")
    assert crm.api.get(earnings).json() == {
        "estimated": True, "base": 800, "materialsCost": 200, "subtractTotal": 0,
        "mainEarned": 240, "additionalEarned": 0, "total": 240,
    }
    crm.actor.update(role="owner", actorId="owner-1")
    post(crm, url + "/additional-services", {
        "name": "Полировка", "priceMode": "subtract", "price": 200, "duration": 15,
        "workers": [{"workerId": "w2", "workerName": "Олег", "percent": 40}],
    })
    before = {}
    for worker_id, total in (("w1", 180), ("w2", 80)):
        crm.actor.update(role="worker", actorId=worker_id)
        preview = crm.api.get(earnings)
        assert preview.status_code == 200 and preview.json()["estimated"]
        assert preview.json()["total"] == total
        assert preview.json()["additionalEarned"] == (80 if worker_id == "w2" else 0)
        before[worker_id] = preview.json()
    crm.actor.update(role="owner", actorId="owner-1")
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    for worker_id, preview in before.items():
        crm.actor.update(role="worker", actorId=worker_id)
        assert crm.api.get(earnings).json() == preview | {"estimated": False}


def test_migrate_copy_of_legacy_schema_without_losing_values(crm, isolated_data_dir, capsys):
    from app import runtime_migrations
    from app.migrations_extra import EXTRA_MIGRATIONS

    if crm.schema is None:
        assert crm.path.is_relative_to(isolated_data_dir) and crm.engine.url.database == crm.path.as_posix()
    else:
        with crm.engine.connect() as connection:
            assert connection.exec_driver_sql("SELECT current_schemas(false)").scalar_one() == [crm.schema]
    bid, lines = make_material_booking(crm)
    assert crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True}).status_code == 200
    share = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()["ownerShares"][0]
    payment = post(crm, "/api/owner/owners/pay-salary", {
        "ownerId": share["ownerId"], "amount": "40.50", "clientRequestId": "old-payout",
    })
    topup = {"clientId": "one", "amount": 800, "clientRequestId": "historical-op"}
    tx_id = post(crm, BASE + "/topup", topup)["id"]
    with crm.db.begin() as db:
        db.add(crm.m.Income(id="keep", amount=Decimal("101.53"), source="Тест",
                            created_by_id="admin-1", date="01.12.2026", op_key="old"))
    versions = [version for version, _ in EXTRA_MIGRATIONS if version.startswith("2026-12-29-")]
    # Все изменения выполняются в созданной тестом копии.
    with crm.engine.begin() as connection:
        connection.execute(crm.m.SchemaMigration.__table__.delete().where(crm.m.SchemaMigration.version.in_(versions)))
        for index in ("ux_stock_items_op_key", "ix_clients_directory", "ix_outbox_booking_id",
                      "ix_owner_profit_shares_payout_entry_id"):
            connection.exec_driver_sql(f"DROP INDEX {index}")
        for table in ("contact_requests", "polling_updates"):
            connection.exec_driver_sql(f"DROP TABLE {table}")
        connection.exec_driver_sql("ALTER TABLE stock_items DROP COLUMN op_key")
        connection.exec_driver_sql("ALTER TABLE clients DROP COLUMN archived_at")
        if crm.schema is None:
            # SQLite хранит FK как часть определения таблицы. В одноразовой
            # копии воспроизводим прежнюю схему до появления связи с выплатой.
            connection.exec_driver_sql("""
                CREATE TABLE old_shares (
                    id VARCHAR(64) PRIMARY KEY NOT NULL,
                    booking_id VARCHAR(64) NOT NULL REFERENCES bookings(id) ON DELETE CASCADE,
                    owner_id VARCHAR(64) NOT NULL REFERENCES staff_users(id) ON DELETE CASCADE,
                    amount NUMERIC(18,2) NOT NULL, status VARCHAR(16) NOT NULL,
                    date VARCHAR(16) NOT NULL, created_at DATETIME NOT NULL, paid_at DATETIME
                )
            """)
            connection.exec_driver_sql("""
                INSERT INTO old_shares
                SELECT id, booking_id, owner_id, amount, status, date, created_at, paid_at
                FROM owner_profit_shares
            """)
            connection.exec_driver_sql("DROP TABLE owner_profit_shares")
            connection.exec_driver_sql("ALTER TABLE old_shares RENAME TO owner_profit_shares")
            connection.exec_driver_sql("CREATE INDEX ix_owner_shares_booking_id ON owner_profit_shares (booking_id)")
        else:
            connection.exec_driver_sql("ALTER TABLE owner_profit_shares DROP COLUMN payout_entry_id")
        for table in ("bookings", "expenses", "incomes", "deposit_transactions", "stock_items"):
            connection.exec_driver_sql(f"ALTER TABLE {table} DROP COLUMN op_fingerprint")
    assert runtime_migrations.main(["cli", "pending"]) == 1
    pending = capsys.readouterr().out
    assert versions and all(version in pending for version in versions)
    crm.main.on_startup()
    crm.main.on_startup()
    assert runtime_migrations.main(["cli", "pending"]) == 0
    assert crm.api.post(BASE + "/topup", json=topup).status_code == 409
    assert crm.api.get(BASE).json()["balance"] == 800
    with crm.db() as db:
        m = crm.m
        assert db.get(m.Client, "one").archived_at is None
        assert db.get(m.DepositTransaction, tx_id).op_key == "historical-op"
        assert db.get(m.Income, "keep").amount == Decimal("101.53")
        assert db.get(m.Income, "keep").op_key == "old"
        assert db.get(m.Booking, bid).status == "completed"
        assert db.get(m.StockItem, lines[0]["stockItemId"]).qty == 8
        assert db.scalars(select(m.Expense).where(m.Expense.booking_id == bid)).one().amount == 200
        assert db.scalar(select(func.count()).select_from(m.ContactRequest)) == 0
        assert db.scalar(select(func.count()).select_from(m.PollingUpdate)) == 0
        parts = db.scalars(select(m.OwnerProfitShare).where(m.OwnerProfitShare.booking_id == bid)).all()
        assert parts and all(row.payout_entry_id is None for row in parts)
        assert sum(row.amount for row in parts if row.status == "paid") == Decimal("40.50")
        assert db.get(m.PayrollEntry, payment["payoutId"]).amount == Decimal("40.50")
        if crm.schema is None:
            assert db.connection().exec_driver_sql("PRAGMA foreign_key_check").all() == []
            assert db.connection().exec_driver_sql("PRAGMA quick_check").scalar_one() == "ok"


def test_cold_start_retries_reference_data_after_interruption(crm, monkeypatch):
    from app.migrations_extra import REFERENCE_DATA_ID
    from app.models import SchemaMigration

    main = crm.main
    with crm.db.begin() as db:
        db.delete(db.get(SchemaMigration, REFERENCE_DATA_ID))

    original = main._ensure_owner_accounts
    calls = []

    def interrupted(db):
        calls.append(True)
        if len(calls) == 1:
            raise RuntimeError("interrupted bootstrap")
        return original(db)

    monkeypatch.setattr(main, "_database_ready", False)
    monkeypatch.setattr(main, "_ensure_owner_accounts", interrupted)
    with pytest.raises(RuntimeError, match="interrupted bootstrap"):
        main.ensure_database_ready()
    assert not main._database_ready
    with crm.db() as db:
        assert db.get(SchemaMigration, REFERENCE_DATA_ID) is None
    main.ensure_database_ready()
    assert main._database_ready
    with crm.db() as db:
        assert db.get(SchemaMigration, REFERENCE_DATA_ID) is not None
    main._database_ready = False
    main.ensure_database_ready()
    assert len(calls) == 2


def test_payout_preserves_all_booking_links_and_rounding_after_cancellation(crm):
    bids = []
    m = crm.m
    for hour in ("12:00", "13:00"):
        bid = post(crm, "/api/bookings", {**BOOKING, "time": hour})["id"]
        assert crm.api.patch(f"/api/bookings/{bid}", json={
            "status": "completed", "paymentSettled": True,
        }).status_code == 200
        bids.append(bid)

    with crm.db() as db:
        part = db.scalars(select(m.OwnerProfitShare).where(m.OwnerProfitShare.booking_id == bids[0])).first()
        total = part.amount + Decimal("0.51")
        request = {"ownerId": part.owner_id, "amount": str(total), "clientRequestId": "payout-pair"}

    route = "/api/owner/owners/pay-salary"
    responses = concurrent(lambda data: post(crm, route, data), request, request)
    assert responses[0]["payoutId"] == responses[1]["payoutId"]
    assert crm.api.post(route, json={**request, "amount": "1.00"}).status_code == 409
    assert crm.api.patch(f"/api/bookings/{bids[1]}", json={"status": "cancelled"}).status_code == 200
    assert crm.api.delete(f"/api/bookings/{bids[1]}").status_code == 409

    with crm.db() as db:
        key = responses[0]["payoutId"]
        parts = db.scalars(select(m.OwnerProfitShare).where(m.OwnerProfitShare.payout_entry_id == key)).all()
        assert {p.booking_id for p in parts} == set(bids)
        assert all(p.status == "paid" and p.paid_at for p in parts)
        assert sum(p.amount for p in parts) == total
        assert db.scalar(select(func.count()).select_from(m.AuditLog).where(
            m.AuditLog.object_id == key, m.AuditLog.action == "owner.salary.paid"
        )) == 1
        assert db.get(m.PayrollEntry, key).amount == total
        assert db.get(m.Expense, responses[0]["expenseId"]).amount == total
        if crm.schema is None:
            assert not db.connection().exec_driver_sql("PRAGMA foreign_key_check").all()


def test_partial_payout_and_booking_deletion_never_lose_the_basis(crm):
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    url = f"/api/bookings/{bid}"
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    share = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()["ownerShares"][0]
    request = {"ownerId": share["ownerId"], "amount": "10.51", "clientRequestId": "withdraw-race"}

    def submit(action):
        if action == "pay":
            return crm.api.post("/api/owner/owners/pay-salary", json=request)
        return crm.api.delete(url)

    paid, deleted = concurrent(submit, "pay", "delete")
    assert (paid.status_code, deleted.status_code) in {(200, 409), (400, 200)}
    with crm.db() as db:
        m = crm.m
        entry = db.scalar(select(m.PayrollEntry).where(m.PayrollEntry.request_key == "withdraw-race"))
        booking = db.get(m.Booking, bid)
        if paid.status_code == 200:
            assert booking.deleted_at is None
            assert entry is not None
            assert db.get(m.Expense, entry.expense_id).amount == entry.amount == Decimal("10.51")
            parts = db.scalars(select(m.OwnerProfitShare).where(m.OwnerProfitShare.payout_entry_id == entry.id)).all()
            assert len(parts) == 1 and parts[0].amount == entry.amount and parts[0].booking_id == bid
        else:
            assert booking.deleted_at is not None
            assert entry is None
            assert not db.scalar(select(m.OwnerProfitShare.id).where(m.OwnerProfitShare.booking_id == bid))


def test_payout_sees_cancellation_from_concurrent_edit(crm):
    """Выплата после отмены должна видеть уже изменившееся основание."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    from sqlalchemy import event

    m = crm.m
    bid = post(crm, "/api/bookings", BOOKING)["id"]
    url = f"/api/bookings/{bid}"
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 200
    share = crm.api.get(f"/api/owner/bookings/{bid}/money-split").json()["ownerShares"][0]
    attempted = Event()

    def before_read(conn, cursor, statement, params, context, many):
        sql = statement.lower()
        if ("owner_profit_shares" in sql and "for " in sql and "update" in sql
                or sql.startswith("update staff_users")):
            attempted.set()

    def payout():
        return crm.api.post("/api/owner/owners/pay-salary", json={
            "ownerId": share["ownerId"], "amount": share["amount"], "clientRequestId": "cancel-first",
        })

    with ThreadPoolExecutor(1) as pool:
        event.listen(crm.engine, "before_cursor_execute", before_read)
        try:
            with crm.db.begin() as writer:
                booking = writer.get(m.Booking, bid, with_for_update=True)
                booking.status = "cancelled"
                writer.flush()
                task = pool.submit(payout)
                assert attempted.wait(timeout=8)
                # Операция ждёт первую транзакцию даже при выплате всей доли,
                # когда для записи остатка не нужен новый внешний ключ.
                assert not task.done()
                if crm.schema is not None:
                    from concurrent.futures import TimeoutError

                    with pytest.raises(TimeoutError):
                        task.result(timeout=0.4)
            assert task.result(timeout=10).status_code == 400
        finally:
            event.remove(crm.engine, "before_cursor_execute", before_read)
    with crm.db() as db:
        assert not db.scalar(select(m.PayrollEntry).where(m.PayrollEntry.request_key == "cancel-first"))


@pytest.mark.parametrize(("path", "fields", "changed"), [
    (BASE + "/topup", {"clientId": "one", "amount": 800}, {"amount": 810}),
    (BASE + "/adjust", {"clientId": "one", "amount": -51}, {"amount": -52}),
    (BASE + "/washes", WASH, {"price": 1234}),
    ("/api/stock-items", {"name": "Пена", "qty": 5, "unit": "л", "unitPrice": 130, "category": "Мойка"}, {"qty": 6}),
    ("/api/bookings", BOOKING, {"time": "17:00"}),
])
def test_lookup_after_lost_reply_is_read_only_and_bound_to_the_same_request(crm, path, fields, changed):
    lookup = path + "/lookup"
    key = "lost-response"
    request = fields | {"clientRequestId": key}
    assert crm.api.post(lookup, json=fields).status_code == 422
    assert crm.api.post(lookup, json=request).status_code == 404
    saved = post(crm, path, request)
    with crm.db() as db:
        before = _reset_contents(db, crm.m)
    assert post(crm, lookup, request) == saved
    assert crm.api.post(lookup, json=request | changed).status_code == 409
    if path.startswith(BASE + "/"):
        assert crm.api.post(lookup.replace("/one/", "/two/"), json=request).status_code == 422
    crm.actor["actorId"] = "owner-2"
    assert crm.api.post(lookup, json=request).status_code == 409
    crm.actor.update(role="worker", actorId="w1")
    assert crm.api.post(lookup, json=request).status_code == 403
    with crm.db() as db:
        assert _reset_contents(db, crm.m) == before


@pytest.mark.parametrize(("percent", "payment"), [(100, 1000), (17.51234, 175)])
def test_worker_percent_survives_reload_and_matches_payroll(crm, percent, payment):
    # Контракт допускает 100% и пять знаков после запятой у долей основной услуги.
    payload = BOOKING | {"workers": [{"workerId": "w1", "workerName": "Иван", "percent": percent}]}
    booking = post(crm, "/api/bookings", payload)
    with crm.db() as db:
        link = db.get(crm.m.Booking, booking["id"]).worker_links[0]
        assert float(link.percent) == percent
    crm.actor.update(role="worker", actorId="w1")
    url = f"/api/worker/bookings/{booking['id']}/earnings"
    first = crm.api.get(url)
    assert first.status_code == 200 and first.json()["total"] == payment
    crm.actor.update(role="owner", actorId="owner-1")
    response = crm.api.patch("/api/bookings/" + booking["id"], json={"status": "completed", "paymentSettled": True})
    assert response.status_code == 200, response.text
    crm.actor.update(role="worker", actorId="w1")
    assert crm.api.get(url).json() == first.json() | {"estimated": False}


@pytest.mark.parametrize("legacy_int", [False, True])
def test_upgrade_historical_postgres_worker_percent_preserves_values(crm, monkeypatch, legacy_int):
    from pathlib import Path

    from app.migrations_extra import upgrade_percent_precision

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[2] / "audit/scripts"))
    from finance_checks import fingerprint

    def snapshot():
        with crm.engine.connect() as conn:
            return tuple(
                fingerprint(conn, table, set(crm.m.Base.metadata.tables[table].c.keys()))
                for table in ("booking_workers", "staff_users")
            )

    # Эмуляция прежней базы только внутри отдельной схемы теста.
    expected = 19 if legacy_int else 17.51234
    bid = post(crm, "/api/bookings", BOOKING | {"workers": [
        {"workerId": "w1", "workerName": "Мастер", "percent": expected},
    ]})["id"]
    if crm.schema is not None:
        with crm.engine.begin() as conn:
            assert conn.exec_driver_sql("SELECT current_schemas(false)").scalar_one() == [crm.schema]
            kind = "INTEGER" if legacy_int else "NUMERIC(7,5)"
            conn.exec_driver_sql(f"ALTER TABLE booking_workers ALTER COLUMN percent TYPE {kind}")
            conn.exec_driver_sql("ALTER TABLE staff_users ALTER COLUMN default_percent TYPE INTEGER")
            conn.exec_driver_sql("UPDATE staff_users SET default_percent=100 WHERE id='w1'")
    else:
        with crm.db.begin() as db:
            db.get(crm.m.StaffUser, "w1").default_percent = 100

    baseline = snapshot()
    for _ in range(2):
        assert upgrade_percent_precision() == "applied"
        assert snapshot() == baseline
        with crm.db() as db:
            link = db.get(crm.m.Booking, bid).worker_links[0]
            assert float(link.percent) == expected
            assert db.get(crm.m.StaffUser, "w1").default_percent == 100
    with crm.db.begin() as db:
        db.get(crm.m.StaffUser, "w1").default_percent = 29.14007
        db.get(crm.m.Booking, bid).worker_links[0].percent = 100
    assert all(a != b for a, b in zip(snapshot(), baseline, strict=True))
    with crm.db() as db:
        assert float(db.get(crm.m.StaffUser, "w1").default_percent) == 29.14007
        assert db.get(crm.m.Booking, bid).worker_links[0].percent == 100


@pytest.mark.parametrize("concurrent_change", ["remove", "replace", "cancel"])
def test_worker_override_rechecks_assignment_after_lock(crm, monkeypatch, concurrent_change):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event

    assigned = [{"workerId": "w1", "workerName": "Иван", "percent": 30}]
    bid = post(crm, "/api/bookings", BOOKING | {"workers": assigned, "status": "confirmed"})["id"]
    m = crm.m
    with crm.db() as db:
        link_id = db.get(m.Booking, bid).worker_links[0].id
    url = f"/api/payroll/booking-workers/{link_id}/override-earned"
    original_lock = crm.main._lock_money_record
    reading = Event()

    def before_lock(db, model, key, **options):
        if model is m.Booking and key == bid:
            reading.set()
        original_lock(db, model, key, **options)

    monkeypatch.setattr(crm.main, "_lock_money_record", before_lock)
    with ThreadPoolExecutor(1) as pool:
        with crm.db.begin() as writer:
            booking = writer.get(m.Booking, bid, with_for_update=True)
            if concurrent_change == "remove":
                booking.worker_links.clear()
            elif concurrent_change == "replace":
                booking.worker_links[0].worker_id = "w2"
            else:
                booking.status = "cancelled"
            writer.flush()
            task = pool.submit(crm.api.put, url, json={"overrideEarned": 100})
            assert reading.wait(timeout=8) and not task.done()
        response = task.result(timeout=10)
        assert response.status_code == (400 if concurrent_change == "cancel" else 404), response.text
    with crm.db() as db:
        booking = db.get(m.Booking, bid)
        assert all(w.override_earned is None for w in booking.worker_links)
        assert not db.scalar(select(m.OwnerProfitShare.id).where(m.OwnerProfitShare.booking_id == bid))


def test_money_flow_uses_branch_day_for_night_payout(crm, monkeypatch):
    from datetime import UTC, datetime, timezone

    monkeypatch.setattr(crm.main, "_business_tz", lambda: timezone(timedelta(hours=3)))
    with crm.db.begin() as db:
        for actor, amount, owner in (("owner-1", "100.50", True), ("w1", "20.25", False)):
            db.add(crm.m.PayrollEntry(
                id=f"midnight-{actor}", worker_id=actor, actor_id="owner-1", actor_role="owner",
                kind="payout", amount=Decimal(amount), is_owner_distribution=owner,
                created_at=datetime(2029, 12, 31, 21, 15, tzinfo=UTC),
            ))
        db.add(crm.m.PayrollEntry(
            id="backdated", worker_id="owner-1", actor_id="owner-1", actor_role="owner",
            kind="payout", amount=Decimal("3.01"), is_owner_distribution=True,
            created_at=datetime(2029, 12, 31, 21, 15, tzinfo=UTC), entry_date="31.12.2029",
        ))

    def report(day):
        response = crm.api.get("/api/owner/money-flow", params={"date_from": day, "date_to": day})
        assert response.status_code == 200, response.text
        return response.json()

    jan, dec = report("01.01.2030"), report("31.12.2029")
    assert jan["summary"]["ownerPayouts"] == 100.50
    assert jan["summary"]["workerPayouts"] == 20.25
    assert jan["summary"]["totalOut"] == 120.75
    assert dec["summary"]["totalOut"] == 3.01
    assert {r["date"] for r in jan["entries"] if r["type"].startswith("payout_")} == {"01.01.2030"}
    assert {r["personId"]: r["paid"] for r in jan["people"] if r["paid"]} == {"owner-1": 100.50, "w1": 20.25}
    dec_only = crm.api.get("/api/owner/money-flow", params={"date_to": "31.12.2029"}).json()
    assert {r["personId"]: r["paid"] for r in dec_only["people"] if r["paid"]} == {"owner-1": 3.01}


def test_invalid_nested_amount_returns_422_without_writing_or_echoing_payload(crm):
    path = BASE + "/topup"
    before = crm.api.get(BASE).json()
    for bad_amount in ('[NaN, "private"]', '{"probe":"private","value":1e400}'):
        response = crm.api.post(
            path,
            headers={"content-type": "application/json"},
            content='{"clientId":"one","amount":' + bad_amount + '}',
        )
        assert response.status_code == 422
        assert response.json()["detail"][0]["loc"][-1] == "amount"
        assert "private" not in response.text
    assert crm.api.get(BASE).json() == before


def test_settings_error_does_not_grant_extra_rights(crm, monkeypatch):
    from app import config
    from app.authz import authorize_role

    def broken_config():
        raise RuntimeError("config unavailable")

    monkeypatch.setattr(config, "get_settings", broken_config)
    with pytest.raises(RuntimeError, match="config unavailable"):
        authorize_role({"role": "accountant"}, {"owner"}, action="booking.delete")
    authorize_role({"role": "owner"}, {"owner"}, action="booking.delete")


def test_completed_booking_needs_a_calendar_day_and_can_omit_clock_time(crm):
    crm.actor.update(role="admin", actorId="admin-1")
    body = BOOKING | {
        "clientPhone": "", "status": "completed", "time": "", "paymentSettled": True,
        "workers": [{"workerId": "w1", "workerName": "Мастер", "percent": 30}],
    }
    with crm.db() as db:
        initial = _reset_contents(db, crm.m)
    for invalid in ("", "31.02.2030", "2030-02-29"):
        failed = crm.api.post("/api/bookings", json=body | {"date": invalid})
        assert failed.status_code == 422, (invalid, failed.status_code)
    with crm.db() as db:
        assert _reset_contents(db, crm.m) == initial

    # Для заявки на уточнение дата пока может быть неизвестна.
    draft = post(crm, "/api/bookings", body | {"date": "", "status": "admin_review", "paymentSettled": False})
    url = "/api/bookings/" + draft["id"]
    with crm.db() as db:
        before = _reset_contents(db, crm.m)
    assert crm.api.patch(url, json={"status": "completed", "paymentSettled": True}).status_code == 422
    with crm.db() as db:
        assert _reset_contents(db, crm.m) == before

    saved = post(crm, "/api/bookings", body | {"date": "2028-02-29"})
    assert saved["status"] == "completed" and saved["paymentSettled"] is True
    assert saved["date"] == "29.02.2028" and saved["time"] == ""
    assert crm.api.patch("/api/bookings/" + saved["id"], json={"date": ""}).status_code == 422
    history = crm.api.get("/api/auth/session").json()["bookings"]
    assert next(row for row in history if row["id"] == saved["id"])["date"] == "29.02.2028"
    with crm.db() as db:
        row = db.get(crm.m.Booking, saved["id"])
        assert (row.date, row.time, row.status, row.price) == ("29.02.2028", "", "completed", 1000)
    crm.actor.update(role="worker", actorId="w1")
    earnings = crm.api.get("/api/worker/bookings/" + saved["id"] + "/earnings").json()
    assert earnings["total"] == 300 and not earnings["estimated"]


@pytest.mark.parametrize("period", ["open", "closed_before_removal", "closed_without_booking"])
def test_restore_deposit_wash_from_previous_version(crm, period):
    """Старые пакеты из корзины могут предшествовать блокировке депозитных моек."""
    post(crm, BASE + "/topup", {"clientId": "one", "amount": 4000})
    overview = post(crm, BASE + "/washes", WASH)
    bid = next(tx["bookingId"] for tx in overview["transactions"] if tx["bookingId"])
    close = {"clientId": "one", "month": overview["monthLabel"]}
    if period == "closed_before_removal":
        post(crm, BASE + "/settle-month", close)
    m = crm.m
    with crm.db.begin() as db:
        now = crm.main._now()
        db.get(m.Booking, bid).deleted_at = now
        db.add(m.DataCleanupBatch(id="old", total=1, expires_at=now + timedelta(days=30)))
        db.flush()
        db.add(m.TrashItem(
            id="old-wash", batch_id="old", entity_type="bookings", entity_id=bid,
            deleted_at=now, expires_at=now + timedelta(days=30),
        ))
        if period == "closed_without_booking":
            db.add(m.DepositMonth(
                id="old-month", client_id="one", month=overview["monthLabel"], wash_total=0, wash_count=0,
                balance_after=3000, subscription=4000, closed_at=now,
            ))
    body = {"batchId": "old"}
    assert crm.api.post("/api/owner/trash/purge", json=body).status_code == 409
    if period == "open":
        assert crm.api.post(BASE + "/settle-month", json=close).status_code == 409
    result = crm.api.post("/api/owner/trash/restore", json=body)
    if period == "closed_without_booking":
        assert result.status_code == 409, result.text
        with crm.db() as db:
            assert db.get(m.TrashItem, "old-wash").restored_at is None
            assert db.get(m.Booking, bid).deleted_at
            assert db.get(m.DepositMonth, "old-month").wash_total == 0
            assert db.scalar(select(func.count()).select_from(m.DepositTransaction)) == 2
        assert crm.api.get(BASE).json()["balance"] == 3000
        return
    assert result.status_code == 200, result.text
    if period == "open":
        post(crm, BASE + "/settle-month", close)
    assert crm.api.get(BASE).json()["balance"] == 4000
    with crm.db() as db:
        assert db.get(m.Booking, bid).deleted_at is None
        assert db.get(m.TrashItem, "old-wash").restored_at
        assert db.get(m.DataCleanupBatch, "old").status == "restored"
        assert db.scalar(select(func.sum(m.PiggyBankTransaction.amount))) == 240


def test_stock_expense_cannot_be_desynchronized_in_budget(crm):
    bid, _ = make_material_booking(crm)
    assert crm.api.patch(f"/api/bookings/{bid}", json={"status": "completed", "paymentSettled": True}).status_code == 200
    m = crm.m
    with crm.db() as db:
        eid = db.scalar(select(m.Expense.id).where(m.Expense.booking_id == bid))
    path = "/api/expenses/" + eid
    assert crm.api.patch(path, json={"amount": 200, "note": "Сверено"}).status_code == 200
    for patch in ({"amount": 260}, {"category": "Прочее"}, {"date": "15.01.2030"}, {"resourceGroup": "detailing"}):
        assert crm.api.patch(path, json=patch | {"note": "Попытка"}).status_code == 409, patch
    with crm.db() as db:
        expense = db.get(m.Expense, eid)
        assert expense.note == "Сверено" and expense.amount == 200 and expense.date == BOOKING["date"]
        assert expense.category == "Расходные материалы" and expense.resource_group == "wash"
        assert db.scalar(select(m.StockWriteOff.total_cost).where(m.StockWriteOff.booking_id == bid)) == expense.amount


def test_credit_split_cannot_allocate_the_posted_piggy_twice(crm):
    overview = post(crm, BASE + "/washes", WASH)
    bid = overview["transactions"][0]["bookingId"]
    path = f"/api/owner/bookings/{bid}/money-split"
    post(crm, BASE + "/settle-month", {"clientId": "one", "month": overview["monthLabel"]})
    before = crm.api.get(path).json()
    assert before["piggyDeposit"] == 240 and before["ownersTotal"] == 760
    owner = before["ownerShares"][0]
    change = {"ownerId": owner["ownerId"], "amount": owner["amount"] + 240}
    response = crm.api.put(path, json={"piggyDeposit": 0, "owners": [change]})
    assert response.status_code in {400, 409}, response.text
    assert crm.api.get(path).json() == before
    assert crm.api.patch(f"/api/bookings/{bid}", json={"isOutsource": True, "outsourceAmount": 100}).status_code == 409


@pytest.mark.parametrize("paid", [True, False])
def test_split_retains_historical_owner_obligations(crm, paid):
    bid = post(crm, "/api/bookings", {**BOOKING, "status": "completed", "paymentSettled": True})["id"]
    path = f"/api/owner/bookings/{bid}/money-split"
    before = crm.api.get(path).json()
    hidden = next(row for row in before["ownerShares"] if row["ownerId"] != "owner-1")
    if paid:
        post(crm, "/api/owner/owners/pay-salary", {
            "ownerId": hidden["ownerId"], "amount": hidden["amount"], "clientRequestId": "departing",
        })
    m = crm.m
    with crm.db.begin() as db:
        db.get(m.StaffUser, hidden["ownerId"]).active = False
    response = crm.api.put(path, json={"piggyDeposit": before["piggyDeposit"] + hidden["amount"]})
    assert response.status_code == 400, response.text
    with crm.db() as db:
        row = db.get(m.OwnerProfitShare, hidden["shareId"])
        assert row.amount == hidden["amount"] and row.status == ("paid" if paid else "pending")
        assert db.scalar(select(func.sum(m.PiggyBankTransaction.amount))) == before["piggyDeposit"]
        assert db.scalar(select(func.sum(m.OwnerProfitShare.amount))) == before["ownersTotal"]


def test_worker_override_cannot_spend_paid_owner_share_again(crm):
    bid = post(crm, "/api/bookings", BOOKING | {
        "workers": [{"workerId": "w1", "workerName": "Иван", "percent": 30}],
        "status": "completed", "paymentSettled": True,
    })["id"]
    path = f"/api/owner/bookings/{bid}/money-split"
    original = crm.api.get(path).json()
    for share in original["ownerShares"]:
        post(crm, "/api/owner/owners/pay-salary", {
            "ownerId": share["ownerId"], "amount": share["amount"], "clientRequestId": share["ownerId"],
        })
    paid = crm.api.get(path).json()
    assert paid["ownersTotal"] > 0 and all(part["status"] == "paid" for part in paid["ownerShares"])
    link_id = paid["workers"][0]["linkId"]
    url = f"/api/payroll/booking-workers/{link_id}/override-earned"
    result = crm.api.put(url, json={"overrideEarned": 500})
    assert result.status_code == 400, result.text
    assert crm.api.get(path).json() == paid
    assert crm.api.put(url, json={"overrideEarned": 200}).status_code == 200
    updated = crm.api.get(path).json()
    assert updated["masterTotal"] == 200
    assert updated["masterTotal"] + updated["piggyDeposit"] + updated["ownersTotal"] == 1000


@pytest.mark.parametrize("stale", [False, True])
def test_trash_restore_and_removal_are_mutually_exclusive(crm, stale):
    expense = post(crm, "/api/expenses", {
        "title": "Проверка корзины", "amount": 500, "category": "Прочее", "date": "15.02.2020",
    })
    batch = post(crm, "/api/owner/data-cleanup/execute", {
        "entities": ["expenses"], "mode": "range", "dateFrom": "2020-02-15", "dateTo": "2020-02-15",
    })
    m = crm.m
    with crm.db.begin() as db:
        item = db.scalars(select(m.TrashItem).where(m.TrashItem.batch_id == batch["batchId"])).one()
        key = item.id
        if stale:
            item.deleted_at -= timedelta(minutes=5)

    def send(action):
        part = {"itemIds": [key]} if action == "restore" else {"batchId": batch["batchId"]}
        return crm.api.post("/api/owner/trash/" + action, json=part).status_code

    restore, purge = concurrent(send, "restore", "purge")
    with crm.db() as db:
        item = db.get(m.TrashItem, key)
        saved = db.get(m.Expense, expense["id"])
        if stale:
            assert (restore, purge) == (409, 409)
            assert not item.restored_at and not item.purged_at
            assert saved.deleted_at
            return
        assert sorted((restore, purge)) == [200, 404]
        assert bool(item.restored_at) == (restore == 200)
        assert bool(item.purged_at) == (purge == 200)
        if restore == 200:
            assert saved.amount == 500 and saved.deleted_at is None
        else:
            assert saved is None
