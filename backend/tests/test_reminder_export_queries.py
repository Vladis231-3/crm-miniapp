"""Контроль числа SELECT для рассылок и общей выгрузки абонементов."""

from datetime import UTC, datetime, timedelta
from decimal import Decimal
from io import BytesIO
from types import SimpleNamespace

import pytest
from openpyxl import load_workbook
from sqlalchemy import event, select

from .isolation import reset_app_modules


@pytest.fixture
def store(monkeypatch, tmp_path):
    reset_app_modules()
    monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False)
    monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("APP_ENV", "development")
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("RUN_EMBEDDED_BOT", "false")
    from app import main, models
    from app.database import Base, SessionLocal, engine

    monkeypatch.setattr(main, "send_telegram_message", lambda *_: None)
    Base.metadata.create_all(engine)
    queries = []

    @event.listens_for(engine, "before_cursor_execute")
    def capture(conn, cursor, statement, params, context, many):
        if statement.startswith("SELECT"):
            queries.append(statement)

    try:
        with SessionLocal() as db:
            yield db, main, models, queries
    finally:
        engine.dispose()
        reset_app_modules()


def _booking(models, client_id, key, day, status="completed", **kwargs):
    return models.Booking(
        id=key, client_id=client_id, client_name=client_id, client_phone="",
        service="Мойка", service_id="s1", date=day, time="12:00", duration=30,
        price=100, status=status, box=key, payment_type="cash", **kwargs,
    )


def test_daily_cron_prepares_each_segment_once_and_personalizes_delivery(store, monkeypatch):
    db, main, models, queries = store
    from app import exports
    from app.routers import cron

    monkeypatch.setattr(cron, "settings", SimpleNamespace(cron_secret="local-test"))
    for key, chat in (("Anna", "101"), ("Boris", "102"), ("Offline", ""), ("Disabled", "103")):
        db.add(models.StaffUser(
            id=key, login=key, name=key, role="owner", password_hash="",
            telegram_chat_id=chat, active=key != "Disabled",
        ))
    db.commit()
    queries.clear()
    prepared = []
    prepare = exports.prepare_owner_summary_export

    def counted(**kwargs):
        prepared.append((kwargs["segment"], kwargs["now"]))
        return prepare(**kwargs)

    deliveries = []

    def send(chat, *, file_name, content, **kwargs):
        workbook = load_workbook(BytesIO(content), read_only=True)
        try:
            owner = workbook.active["A3"].value
        finally:
            workbook.close()
        deliveries.append((chat, file_name.split("-")[3], owner))
        if chat == "101" and "wash" in file_name:
            raise RuntimeError("offline")

    monkeypatch.setattr(exports, "prepare_owner_summary_export", counted)
    monkeypatch.setattr(main, "send_telegram_document", send)
    result = cron.run_reports_cron(authorization="Bearer local-test", db=db)
    assert result == {"owners": 2, "reportsSent": 3, "reportsFailed": 1}
    assert sorted(deliveries) == sorted(
        (chat, segment, f"Владелец: {name}")
        for chat, name in (("101", "Anna"), ("102", "Boris"))
        for segment in ("wash", "detailing")
    )
    assert [segment for segment, _ in prepared] == ["wash", "detailing"]
    assert prepared[0][1] == prepared[1][1]
    for table in ("expenses", "incomes", "penalties", "services"):
        assert sum(sql.startswith(f"SELECT {table}.") for sql in queries) == 1
    notifications = db.scalars(select(models.Notification)).all()
    assert sorted(n.recipient_id for n in notifications) == [
        "Anna", "Anna", "Boris", "Boris", "Offline", "Offline",
    ]


def test_daily_cron_skips_report_queries_without_recipients(store, monkeypatch):
    db, _, _, queries = store
    from app.routers import cron

    monkeypatch.setattr(cron, "settings", SimpleNamespace(cron_secret="local-test"))
    queries.clear()
    result = cron.run_reports_cron(authorization="Bearer local-test", db=db)
    assert result == {"owners": 0, "reportsSent": 0, "reportsFailed": 0}
    assert len(queries) == 1


def test_telegram_caption_uses_same_piggy_closing_as_owner_notification(store, monkeypatch):
    db, main, models, _ = store
    from app.routers import cron

    monkeypatch.setattr(cron, "settings", SimpleNamespace(cron_secret="local-test"))
    db.add(models.StaffUser(
        id="owner", login="owner", name="Owner", role="owner", password_hash="", telegram_chat_id="101",
    ))
    now = datetime.fromisoformat("2026-03-14T00:15:00+03:00")
    monkeypatch.setattr(main, "_business_now", lambda: now)
    friday = now.date() - timedelta(days=1)
    for offset, value, kind in [
        (-1, 21299.57, "manual_deposit"), (0, -1250, "adjust"), (1, 3000, "deposit_24percent"),
    ]:
        db.add(models.PiggyBankTransaction(
            id=f"day-{offset}", resource_group="wash", transaction_type=kind, purpose="Тест",
            amount=value, date=(friday + timedelta(days=offset)).strftime("%d.%m.%Y"),
        ))
    db.commit()
    captions = {}

    def send(chat, *, file_name, caption, content, **kwargs):
        workbook = load_workbook(BytesIO(content), read_only=True)
        try:
            assert workbook.active["A4"].value == "Период: 13.03.2026"
            assert workbook.active["A6"].value == "Сформирован: 14.03.2026 00:15"
        finally:
            workbook.close()
        captions[file_name.split("-")[3]] = caption

    monkeypatch.setattr(main, "send_telegram_document", send)
    result = cron.run_reports_cron(authorization="Bearer local-test", db=db)
    assert result == {"owners": 1, "reportsSent": 2, "reportsFailed": 0}
    assert "Копилка" not in captions["detailing"]
    notice = db.scalar(select(models.Notification.message).where(models.Notification.message.contains("Мойка")))
    for text in (notice, captions["wash"]):
        assert "Период: 13.03.2026" in text
        assert "Без корректировок периода: 21 299.57 руб." in text
        assert "Корректировки: -1 250 руб." in text
        assert "Баланс: 20 049.57 руб." in text
        assert "23 049.57" not in text

    for period in ("daily", "weekly"):
        manual = main._load_owner_summary_batch(db, period).report("wash").message
        assert "Период: 14.03.2026" in manual
        assert "Баланс: 23 049.57 руб." in manual


def test_daily_cron_counts_failed_segments_on_shared_read_error(store, monkeypatch):
    db, _, models, _ = store
    from app.routers import cron

    def failed_read(*args, **kwargs):
        raise RuntimeError("unavailable")

    db.add(models.StaffUser(
        id="owner", login="owner", name="Owner", role="owner", password_hash="", telegram_chat_id="101",
    ))
    db.commit()
    monkeypatch.setattr(cron, "settings", SimpleNamespace(cron_secret="local-test"))
    monkeypatch.setattr(cron, "_load_owner_summary_batch", failed_read)
    result = cron.run_reports_cron(authorization="Bearer local-test", db=db)
    assert result == {"owners": 1, "reportsSent": 0, "reportsFailed": 2}


def test_upcoming_reminders_load_clients_workers_and_services_in_batches(store):
    db, main, models, queries = store
    day = "10.10.2030"
    db.add(models.StaffUser(
        id="w", name="Иван", login="w", role="worker", password_hash="", telegram_chat_id="101",
    ))
    db.add(models.AppSetting(key="worker_notification_settings", value={"w": {"reminders": True}}))
    for i in range(20):
        key = str(i)
        db.add(models.Client(id=key, name=key, phone="", telegram_id=key))
        db.add(_booking(
            models, key, key, day, "confirmed",
            worker_links=[models.BookingWorker(worker_id="w", worker_name="Иван", percent=30)],
            additional_services=[models.BookingAdditionalService(
                id=key, name="Полировка", price=100, duration=10,
            )],
        ))
    db.commit()
    db.expunge_all()
    queries.clear()
    sent = main._dispatch_booking_reminders(db, target_date=day)
    assert (sent.clientReminders, sent.workerReminders, sent.telegramQueued, sent.telegramDelivered) == (20, 20, 40, 0)
    assert len(queries) <= 6
    assert all("Полировка" in msg for msg in db.scalars(select(models.Notification.message)))
    jobs = db.scalars(select(models.Outbox)).all()
    assert len(jobs) == 40 and all(job.status == "pending" for job in jobs)
    assert main._dispatch_booking_reminders(db, target_date=day).clientReminders == 0


def test_hourly_window_includes_midnight_and_legacy_dates(store, monkeypatch):
    db, main, models, queries = store

    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2030, 1, 1, 23, 0, tzinfo=tz)

    monkeypatch.setattr(main, "datetime", Clock)
    db.add(models.AppSetting(key="owner_notification_settings", value={"bookingReminderHours": 1}))
    db.add(models.Client(id="c", name="Имя", phone=""))
    for day, time in [
        ("1.1.2030", "23:20"), ("2030-01-02", "00:00"), ("02.01.2030", "00:01"), ("02.01.2030", "00:40"),
        ("03.01.2030", "00:00"), ("invalid", "00:01"),
    ]:
        booking = _booking(models, "c", f"{day}-{time}", day, "scheduled")
        booking.time = time
        db.add(booking)
    db.commit()
    db.expunge_all()
    queries.clear()
    assert main._dispatch_booking_reminders(db).clientReminders == 2
    assert len(queries) <= 7
    messages = db.scalars(select(models.Notification.message)).all()
    assert {time for time in ("23:20", "00:00") if any(time in msg for msg in messages)} == {"23:20", "00:00"}


def test_last_completed_visit_is_unique_and_filtered_before_ranking(store):
    db, main, models, queries = store
    now = datetime.now(UTC)
    old = now - timedelta(days=20)
    day = old.strftime("%d.%m.%Y")
    db.add(models.StaffUser(id="a", name="Админ", login="a", role="admin", password_hash=""))
    for i in range(20):
        key = str(i)
        db.add(models.Client(id=key, name=f"Клиент-{key}", phone="", car="Авто"))
        db.add(_booking(models, key, key, day, created_at=old))
    db.add_all([
        _booking(models, "0", "latest", now.strftime("%d.%m.%Y"), created_at=now),
        _booking(models, "1", "tie", day, created_at=old),
        _booking(models, "2", "deleted", "01.01.2099", created_at=now, deleted_at=now),
        _booking(models, "3", "cancelled", "01.01.2099", "cancelled", created_at=now),
    ])
    db.commit()
    db.expunge_all()
    queries.clear()
    assert main._dispatch_return_visit_reminders(db) == 19
    assert len(queries) <= 3
    assert main._dispatch_return_visit_reminders(db) == 0
    notices = db.scalars(select(models.Notification)).all()
    assert {n.recipient_id for n in notices} == {str(i) for i in range(1, 20)}
    assert all(n.message.startswith("Авто") for n in notices)
    queries.clear()
    main.remind_admin_about_inactive_clients(session_data={"role": "owner"}, db=db)
    assert len(queries) <= 2
    message = db.scalar(select(models.Notification.message).where(models.Notification.recipient_role == "admin"))
    assert message.count("Клиент-") == 10
    assert "Клиент-0" not in message


def test_deposit_export_includes_all_balances_and_only_selected_movements(store):
    db, _, models, queries = store
    from app.exports import build_deposit_export_all

    now = datetime.now(UTC)
    for i in range(12):
        key = f"{i:02}"
        db.add(models.Client(
            id=key, name=key, phone="", deposit_active=i != 10, deleted_at=now if i == 11 else None,
        ))
        if i == 9:
            continue
        for j, amount in enumerate(["5.10", "-2.31", "1.25", "0.01"]):
            db.add(models.DepositTransaction(
                id=f"{key}-{j}", client_id=key, date=f"2026-01-0{j + 1}",
                transaction_type="topup", amount=Decimal(amount), balance_after=0,
                created_at=now + timedelta(seconds=j),
            ))
    db.commit()
    db.expunge_all()
    queries.clear()
    export = build_deposit_export_all(db, date_from="2026-01-02", date_to="2026-01-03")
    assert len(queries) <= 2
    workbook = load_workbook(BytesIO(export.content))
    clients = list(workbook["Клиенты"].values)[1:]
    assert [(row[0], row[-1]) for row in clients] == [(f"{i:02}", 4.05) for i in range(9)] + [("09", 0)]
    movements = list(workbook["Движения"].values)[1:]
    assert [(row[1], row[4]) for row in movements] == [
        (f"{i:02}", amount) for i in range(9) for amount in (-2.31, 1.25)
    ]
