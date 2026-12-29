"""T3: пост-baseline миграции — слот-бэкстоп и ключи идемпотентности.

Реестр ``EXTRA_MIGRATIONS`` подключается в ``app.main.on_startup`` через
``run_startup_migrations(..., extra_migrations=EXTRA_MIGRATIONS)``.
Каждая upgrade_fn возвращает "applied" (или None) либо "deferred".

- 2026-09-23-slot-unique-001: частичный UNIQUE(box, date, time) как DB-бэкстоп
  гонки check-then-act в _ensure_booking_has_no_conflicts (двойной клик шлёт
  идентичный payload → идентичный старт слота). Предикат повторяет семантику
  app-проверки (только BOOKING_ACTIVE_STATUSES): история (completed/cancelled/
  no_show/admin_review), удалённые, пустой бокс и бокс «По согласованию»
  (не резервирует место) не конфликтуют.
  Грязные данные (существующие дубли) → "deferred" + ERROR-лог со списком,
  стартап НЕ падает, retry на следующем старте.
- 2026-09-23-op-key-001: колонки op_key + UNIQUE-индексы для replay-повторов
  (bookings/expenses/incomes). NULL не конфликтуют.
"""

from __future__ import annotations

import logging
from collections.abc import Callable

logger = logging.getLogger(__name__)

SLOT_UNIQUE_ID = "2026-09-23-slot-unique-001"
SLOT_UNIQUE_INDEX = "ux_bookings_slot_active"
SLOT_FREE_STATUSES = ("cancelled", "no_show")

OPKEY_ID = "2026-09-23-op-key-001"
OPKEY_TABLES = (
    ("bookings", "ux_bookings_op_key"),
    ("expenses", "ux_expenses_op_key"),
    ("incomes", "ux_incomes_op_key"),
)


def _detailing_box() -> str:
    from .main import DETAILING_REQUEST_BOX  # lazy: нет цикла на импорте

    return DETAILING_REQUEST_BOX


def _quote_literal(value: str) -> str:
    """Безопасный SQL-литерал: значение только из внутренних констант."""
    if "\x00" in value:
        raise ValueError("NUL byte in SQL literal")
    return "'" + value.replace("'", "''") + "'"


def _slot_active_predicate_sql() -> str:
    """Предикат слота = семантика app-проверки (BOOKING_ACTIVE_STATUSES).

    Completed/cancelled/no_show/admin_review слот не блокируют: так требуют
    и _ensure_booking_has_no_conflicts, и денежные тесты (история переиспользует
    слоты). Гонка двух АКТИВНЫХ записей закрывается индексом.
    """
    from .main import BOOKING_ACTIVE_STATUSES  # lazy: нет цикла на импорте

    statuses = ", ".join(_quote_literal(s) for s in sorted(BOOKING_ACTIVE_STATUSES))
    return f"deleted_at IS NULL AND status IN ({statuses})"


def upgrade_slot_unique_index() -> str:
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text
    from sqlalchemy.exc import OperationalError

    from .database import engine

    detail = _detailing_box()
    predicate = _slot_active_predicate_sql()
    insp = sa_inspect(engine)
    if "bookings" not in insp.get_table_names():
        return "applied"
    with engine.connect() as connection:
        dups = connection.execute(
            # predicate собран только из внутренних констант через _quote_literal - инъекции нет
            text(
                "SELECT box, date, time, COUNT(*) AS n FROM bookings "
                f"WHERE {predicate} "  # nosec: B608
                "AND box <> '' AND box <> :detail "
                "GROUP BY box, date, time HAVING COUNT(*) > 1 LIMIT 20"
            ),
            {"detail": detail},
        ).all()
    if dups:
        logger.error(
            "SECURITY-MIGRATION %s deferred: %s активных дублей слота "
            "(box/date/time): %s. Разберите вручную (отмена/перенос лишнего), "
            "индекс создастся на следующем старте.",
            SLOT_UNIQUE_ID,
            len(dups),
            [(row[0], row[1], row[2], row[3]) for row in dups],
        )
        return "deferred"
    statement = (
        f"CREATE UNIQUE INDEX IF NOT EXISTS {SLOT_UNIQUE_INDEX} "
        "ON bookings (box, date, time) "
        f"WHERE {_slot_active_predicate_sql()} "
        f"AND box <> '' AND box <> {_quote_literal(detail)}"
    )
    with engine.begin() as connection:
        try:
            # Литерал инлайнится осознанно: SQLite и Postgres запрещают
            # bound-параметры в WHERE частичного индекса.
            connection.execute(text(statement))
        except OperationalError as exc:
            if "already exists" not in str(exc).lower():
                raise
            logger.debug("slot index create raced, ignoring: %s", exc)
    return "applied"


def upgrade_op_keys() -> str:
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text
    from sqlalchemy.exc import OperationalError

    from .database import engine

    insp = sa_inspect(engine)
    present = set(insp.get_table_names())
    for table, _index in OPKEY_TABLES:
        if table not in present:
            continue
        columns = {col["name"] for col in insp.get_columns(table)}
        if "op_key" in columns:
            continue
        with engine.begin() as connection:
            connection.execute(text(f"ALTER TABLE {table} ADD COLUMN op_key VARCHAR(64)"))
    for table, index in OPKEY_TABLES:
        if table not in present:
            continue
        with engine.begin() as connection:
            try:
                connection.execute(
                    text(f"CREATE UNIQUE INDEX IF NOT EXISTS {index} ON {table} (op_key)")
                )
            except OperationalError as exc:
                if "already exists" not in str(exc).lower():
                    raise
                logger.debug("op_key index create raced, ignoring: %s", exc)
    return "applied"


def upgrade_deposit_op_key() -> str:
    """003: DepositTransaction.op_key + UNIQUE (replay пополнений/корректировок)."""
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text
    from sqlalchemy.exc import OperationalError

    from .database import engine

    insp = sa_inspect(engine)
    if "deposit_transactions" not in insp.get_table_names():
        return "applied"
    columns = {col["name"] for col in insp.get_columns("deposit_transactions")}
    if "op_key" not in columns:
        with engine.begin() as connection:
            connection.execute(
                text("ALTER TABLE deposit_transactions ADD COLUMN op_key VARCHAR(64)")
            )
    with engine.begin() as connection:
        try:
            connection.execute(
                text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS ux_deposit_tx_op_key "
                    "ON deposit_transactions (op_key)"
                )
            )
        except OperationalError as exc:
            if "already exists" not in str(exc).lower():
                raise
            logger.debug("deposit op_key index create raced, ignoring: %s", exc)
    return "applied"


_NUMERIC_MONEY_COLUMNS = ("subscription", "wash_total", "balance_after")


def _deposit_month_rows(engine):
    from sqlalchemy import text

    with engine.connect() as connection:
        return connection.execute(
            text(
                "SELECT id, subscription, wash_total, balance_after "
                "FROM deposit_months"
            )
        ).all()


def upgrade_deposit_month_numeric() -> str:
    """004: DepositMonth Float -> NUMERIC(18,2) + UNIQUE(client_id, month).

    - Preflight: все значения обязаны быть конечными (NaN/Inf -> deferred
      с перечнем id, стартап НЕ падает).
    - Postgres: ALTER COLUMN TYPE ... USING ROUND(col::numeric, 2) в одной
      транзакции + сверка сумм (расхождение > копейки на строку -> raise,
      транзакция откатывается).
    - SQLite: rebuild не даёт выигрыша (NUMERIC-affinity хранит REAL так же),
      поэтому меняем только схему для новых БД через create_all, а значения
      доводит приложение (money() на записи). Индекс month-unique создаём
      на обеих СУБД.
    """
    import math
    from decimal import Decimal

    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text
    from sqlalchemy.exc import OperationalError

    from .database import engine

    insp = sa_inspect(engine)
    if "deposit_months" not in insp.get_table_names():
        return "applied"
    rows = _deposit_month_rows(engine)
    bad = [
        row[0]
        for row in rows
        if not all(math.isfinite(float(value or 0)) for value in row[1:])
    ]
    if bad:
        logger.error(
            "SECURITY-MIGRATION deposit-month-numeric deferred: неконечные "
            "значения в строках %s. Исправьте вручную, retry на следующем старте.",
            bad[:20],
        )
        return "deferred"
    pre_sums = [
        sum(float(row[index] or 0) for row in rows) for index in (1, 2, 3)
    ]
    dialect = engine.dialect.name
    # Всё ниже — одна транзакция: breach сверки откатывает и конвертацию.
    with engine.begin() as connection:
        if dialect == "postgresql":
            for column in _NUMERIC_MONEY_COLUMNS:
                connection.execute(
                    text(
                        "ALTER TABLE deposit_months ALTER COLUMN "
                        f"{column} TYPE NUMERIC(18,2) "
                        f"USING ROUND({column}::numeric, 2)"
                    )
                )
        try:
            connection.execute(
                text(
                    "CREATE UNIQUE INDEX IF NOT EXISTS ux_deposit_month_client_month "
                    "ON deposit_months (client_id, month)"
                )
            )
        except OperationalError as exc:
            if "already exists" not in str(exc).lower():
                raise
            logger.debug("deposit month index create raced, ignoring: %s", exc)
        # Пост-сверка тем же соединением: суммарное расхождение — не больше
        # копейки на строку, иначе raise (откат конвертации).
        post = connection.execute(
            text("SELECT id, subscription, wash_total, balance_after FROM deposit_months")
        ).all()
        tolerance = 0.01 * max(1, len(post)) + 0.001
        for index in (1, 2, 3):
            post_sum = sum(float(Decimal(str(row[index] or 0))) for row in post)
            if abs(post_sum - pre_sums[index - 1]) > tolerance:
                raise RuntimeError(
                    "deposit-month-numeric: сверка сумм не сошлась "
                    f"(колонка {index}: было {pre_sums[index - 1]!r}, "
                    f"стало {post_sum!r})"
                )
    return "applied"


def upgrade_booking_money_split_snapshot() -> str:
    """005: Booking.money_split_snapshot (заморозка авто-сплита).

    Урок прод-инцидента 27.09.2026: колонка была добавлена только в тело
    baseline (_apply_runtime_migrations), а версионный раннер выполняет
    baseline ОДИН раз и дальше возвращает skipped. На проде baseline уже был
    записан старым деплоем → колонка не появилась → старт упал с
    UndefinedColumn в _repair_text_data. Новую DDL — только версионным
    extra-путем (блок в baseline оставлен для первичных БД).
    """
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text

    from .database import engine

    insp = sa_inspect(engine)
    if "bookings" not in insp.get_table_names():
        return "applied"
    columns = {col["name"] for col in insp.get_columns("bookings")}
    if "money_split_snapshot" in columns:
        return "applied"
    dialect = engine.dialect.name
    with engine.begin() as connection:
        connection.execute(
            text(
                "ALTER TABLE bookings ADD COLUMN money_split_snapshot "
                + ("JSONB DEFAULT NULL" if dialect == "postgresql" else "TEXT DEFAULT NULL")
            )
        )
    return "applied"


def upgrade_booking_main_outsource() -> str:
    """006: аутсорс основной услуги и ссылка на исполнителя.

    Таблицу outsourcers создаёт create_all. Колонки — только версионным путём
    (см. урок в 005): baseline на проде повторно не выполняется.
    """
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text

    from .database import engine

    insp = sa_inspect(engine)
    tables = set(insp.get_table_names())
    false_default = "FALSE" if engine.dialect.name == "postgresql" else "0"
    wanted = {
        "bookings": {
            "is_outsource": f"BOOLEAN NOT NULL DEFAULT {false_default}",
            "outsource_amount": "INTEGER DEFAULT NULL",
            "outsourcer_id": "VARCHAR(64) DEFAULT NULL",
        },
        "booking_additional_services": {
            "outsourcer_id": "VARCHAR(64) DEFAULT NULL",
        },
    }
    with engine.begin() as connection:
        for table, columns in wanted.items():
            if table not in tables:
                continue
            existing = {col["name"] for col in insp.get_columns(table)}
            for name, ddl in columns.items():
                if name not in existing:
                    connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {ddl}"))
    return "applied"


def upgrade_booking_cancel_reason() -> str:
    """007: причина отмены/неявки записи (cancel_reason, cancel_comment,
    cancelled_at, cancelled_by). Только версионным путём (см. урок в 005).
    """
    from sqlalchemy import inspect as sa_inspect
    from sqlalchemy import text

    from .database import engine

    insp = sa_inspect(engine)
    if "bookings" not in insp.get_table_names():
        return "applied"
    existing = {col["name"] for col in insp.get_columns("bookings")}
    wanted = {
        "cancel_reason": "VARCHAR(32) DEFAULT ''",
        "cancel_comment": "TEXT DEFAULT ''",
        "cancelled_at": "TIMESTAMP",
        "cancelled_by": "VARCHAR(64) DEFAULT ''",
    }
    with engine.begin() as connection:
        for name, ddl in wanted.items():
            if name not in existing:
                connection.execute(text(f"ALTER TABLE bookings ADD COLUMN {name} {ddl}"))
    return "applied"


def upgrade_deposit_month_wash_snapshot() -> str:
    """Add nullable counts to closed months without guessing the historical plan."""
    from sqlalchemy import inspect

    from .database import engine

    inspector = inspect(engine)
    if not inspector.has_table("deposit_months"):
        return "applied"
    columns = {column["name"] for column in inspector.get_columns("deposit_months")}
    with engine.begin() as connection:
        for column in ("wash_limit", "wash_count"):
            if column not in columns:
                connection.exec_driver_sql(f"ALTER TABLE deposit_months ADD COLUMN {column} INTEGER")
    return "applied"


def upgrade_payment_accounting() -> str:
    """Identify historical owner-share payouts and normalize deposit booking dates."""
    from sqlalchemy import inspect, text

    from .database import engine
    from .date_utils import parse_date_param

    inspector = inspect(engine)
    with engine.begin() as connection:
        if inspector.has_table("payroll_entries"):
            columns = {c["name"] for c in inspector.get_columns("payroll_entries")}
            if "is_owner_distribution" not in columns:
                connection.exec_driver_sql(
                    "ALTER TABLE payroll_entries ADD COLUMN is_owner_distribution BOOLEAN NOT NULL DEFAULT FALSE"
                )
            if inspector.has_table("expenses"):
                connection.execute(text(
                    "UPDATE payroll_entries SET is_owner_distribution = TRUE WHERE kind = 'payout' "
                    "AND expense_id IN (SELECT id FROM expenses WHERE title LIKE 'ЗП владельца: %')"
                ))
        if inspector.has_table("deposit_transactions"):
            rows = connection.execute(text(
                "SELECT id, booking_id, date FROM deposit_transactions "
                "WHERE transaction_type = 'wash_deduction' AND date LIKE '____-__-__'"
            )).all()
            for txn_id, booking_id, old_date in rows:
                try:
                    normalized = parse_date_param(old_date).strftime("%d.%m.%Y")
                except ValueError:
                    continue
                connection.execute(text("UPDATE deposit_transactions SET date=:day WHERE id=:id"),
                                   {"day": normalized, "id": txn_id})
                connection.execute(text("UPDATE bookings SET date=:day WHERE id=:id AND date=:old"),
                                   {"day": normalized, "id": booking_id, "old": old_date})
    return "applied"


def upgrade_additional_worker_index() -> str:
    """Поиск назначений мастера на допуслуги в календаре и зарплатах."""
    from .database import engine

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE INDEX IF NOT EXISTS ix_asvc_workers_worker_id "
            "ON additional_service_workers (worker_id, additional_service_id)"
        )
    return "applied"


def upgrade_request_fingerprints() -> str:
    """Только добавляем nullable-колонки. Не перезаписываем прежние ключи."""
    from sqlalchemy import inspect

    from .database import engine

    with engine.begin() as connection:
        inspector = inspect(connection)
        if "op_key" not in {col["name"] for col in inspector.get_columns("stock_items")}:
            connection.exec_driver_sql("ALTER TABLE stock_items ADD COLUMN op_key VARCHAR(64)")
        connection.exec_driver_sql("CREATE UNIQUE INDEX IF NOT EXISTS ux_stock_items_op_key ON stock_items (op_key)")
        for table in ("bookings", "expenses", "incomes", "deposit_transactions", "stock_items"):
            if "op_fingerprint" not in {col["name"] for col in inspector.get_columns(table)}:
                connection.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN op_fingerprint VARCHAR(64)")
    return "applied"


def upgrade_contact_requests() -> str:
    from .database import engine
    from .models import ContactRequest

    ContactRequest.metadata.tables[ContactRequest.__tablename__].create(bind=engine, checkfirst=True)
    return "applied"


def upgrade_polling_updates() -> str:
    from .database import engine
    from .models import PollingUpdate

    PollingUpdate.metadata.tables[PollingUpdate.__tablename__].create(bind=engine, checkfirst=True)
    return "applied"


def upgrade_directory_indexes() -> str:
    from .database import engine

    with engine.begin() as connection:
        connection.exec_driver_sql(
            "CREATE INDEX IF NOT EXISTS ix_clients_directory "
            "ON clients (deleted_at, updated_at, created_at, id)"
        )
        connection.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_outbox_booking_id ON outbox (booking_id)")
    return "applied"


TEXT_REPAIR_ID = "2026-12-29-text-repair-015"
REFERENCE_DATA_ID = "2026-12-29-reference-data-016"


def upgrade_text_repair() -> str:
    """Сканировать старые данные один раз на базу, включая serverless."""
    from .database import session_scope
    from .main import _repair_text_data

    with session_scope() as db:
        _repair_text_data(db)
    return "applied"


def upgrade_reference_data() -> str:
    """Первый запуск без lifespan должен повториться при сбое после DDL.

    Маркер появится только после commit справочников и владельцев. Холодный
    старт другого процесса проверяет этот же маркер под общим локом.
    """
    from .main import _initialize_reference_data

    _initialize_reference_data()
    return "applied"


def upgrade_payout_basis() -> str:
    """Прямая связь новой оплаченной доли с проводкой выплаты. Старые суммы не меняются."""
    from sqlalchemy import inspect

    from .database import engine

    with engine.begin() as connection:
        columns = inspect(connection).get_columns("owner_profit_shares")
        if "payout_entry_id" not in {col["name"] for col in columns}:
            connection.exec_driver_sql(
                "ALTER TABLE owner_profit_shares ADD COLUMN payout_entry_id "
                "VARCHAR(64) REFERENCES payroll_entries (id)"
            )
        connection.exec_driver_sql(
            "CREATE INDEX IF NOT EXISTS ix_owner_profit_shares_payout_entry_id "
            "ON owner_profit_shares (payout_entry_id)"
        )
    return "applied"


def upgrade_client_archive() -> str:
    """Старые карточки остаются активными."""
    from sqlalchemy import inspect

    from .database import engine

    with engine.begin() as connection:
        if "archived_at" not in {col["name"] for col in inspect(connection).get_columns("clients")}:
            kind = "TIMESTAMP WITH TIME ZONE" if connection.dialect.name == "postgresql" else "DATETIME"
            connection.exec_driver_sql(f"ALTER TABLE clients ADD COLUMN archived_at {kind}")
    return "applied"


def upgrade_percent_precision() -> str:
    """NUMERIC(7,5) хранит 99.99999, но не 100. Прошлые начисления не пересчитываем."""
    from sqlalchemy import Integer, Numeric, inspect

    from .database import engine

    if engine.dialect.name == "postgresql":
        with engine.begin() as conn:
            inspector = inspect(conn)
            for table, field in (("booking_workers", "percent"), ("staff_users", "default_percent")):
                kind = next(c["type"] for c in inspector.get_columns(table) if c["name"] == field)
                if isinstance(kind, Integer):
                    # Для старых INTEGER сохраняем и значения за пределами 0..100.
                    target = "NUMERIC"
                elif isinstance(kind, Numeric) and kind.precision == 7 and kind.scale == 5:
                    target = "NUMERIC(8,5)"
                else:
                    continue
                conn.exec_driver_sql(
                    f"ALTER TABLE {table} ALTER COLUMN {field} TYPE {target} USING {field}::numeric"
                )
    return "applied"


EXTRA_MIGRATIONS: list[tuple[str, Callable[[], str | None]]] = [
    (SLOT_UNIQUE_ID, upgrade_slot_unique_index),
    (OPKEY_ID, upgrade_op_keys),
    ("2026-10-01-deposit-op-key-003", upgrade_deposit_op_key),
    ("2026-10-01-deposit-month-numeric-004", upgrade_deposit_month_numeric),
    ("2026-09-27-booking-split-snapshot-005", upgrade_booking_money_split_snapshot),
    ("2026-11-04-booking-main-outsource-006", upgrade_booking_main_outsource),
    ("2026-11-11-booking-cancel-reason-007", upgrade_booking_cancel_reason),
    ("2026-11-29-deposit-month-wash-snapshot-008", upgrade_deposit_month_wash_snapshot),
    ("2026-11-29-payment-accounting-009", upgrade_payment_accounting),
    ("2026-12-14-additional-worker-index-010", upgrade_additional_worker_index),
    ("2026-12-29-request-fingerprints-011", upgrade_request_fingerprints),
    ("2026-12-29-contact-requests-012", upgrade_contact_requests),
    ("2026-12-29-polling-updates-013", upgrade_polling_updates),
    ("2026-12-29-directory-indexes-014", upgrade_directory_indexes),
    # Исправление текста и инициализация справочников читают ORM-модель Client.
    ("2026-12-29-client-archive-018", upgrade_client_archive),
    ("2026-12-29-worker-percent-019", upgrade_percent_precision),
    (TEXT_REPAIR_ID, upgrade_text_repair),
    (REFERENCE_DATA_ID, upgrade_reference_data),
    ("2026-12-29-payout-basis-017", upgrade_payout_basis),
]
