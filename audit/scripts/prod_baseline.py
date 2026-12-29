"""Прод-базис перед денежными миграциями (хвост T1.2 / вход Фазы 5).

Строго read-only: только SELECT (плюс служебный SELECT sqlite_master /
information_schema). Ничего не создаёт, не меняет, не требует app-зависимостей —
только sqlalchemy (уже в backend/requirements.txt).

Использование:
    python audit/scripts/prod_baseline.py [--db URL] [--out baseline.json]

    URL по умолчанию: $DATABASE_URL, иначе backend/data/crm.sqlite3.
    Для прод-копии:  python audit/scripts/prod_baseline.py --db "postgresql://..." --out baseline-prod.json
    (пароль лучше передавать через $DATABASE_URL, а не в истории shell).

Для проверки до и после обновления укажите CRM_AUDIT_SNAPSHOT_URL отдельной копии.
    python audit/scripts/prod_baseline.py --check-copy --out before.json
    python audit/scripts/prod_baseline.py --compare before.json --out after.json
Код 1 означает расхождения, 2 — ошибка проверки. Отчёт не перезаписывается.

Что снимает:
- counts по денежным/крупным таблицам;
- SUM(amount) по expenses/piggy/payroll/income (сверка копеек до/после миграции);
- объём uploaded_files (байты) и counts notifications (решение S3/TTL);
- orphans deposit_transactions/deposit_months без клиента (вход FK-миграции);
- schema_hash (sha256 по DDL) + строки schema_migrations/audit_log (если есть).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sqlite3
import sys
from pathlib import Path

from sqlalchemy import create_engine, make_url, text
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.exc import SQLAlchemyError

if __package__:
    from .finance_checks import REQUIRED_HISTORY, fingerprint, reconcile
else:
    from finance_checks import REQUIRED_HISTORY, fingerprint, reconcile

REPO = Path(__file__).resolve().parents[2]
DEFAULT_DB = REPO / "backend" / "data" / "crm.sqlite3"

COUNT_TABLES = [
    "bookings",
    "clients",
    "staff_users",
    "expenses",
    "incomes",
    "payroll_entries",
    "piggy_bank_transactions",
    "deposit_transactions",
    "deposit_months",
    "owner_profit_shares",
    "notifications",
    "uploaded_files",
    "trash_items",
    "data_cleanup_batches",
    "audit_log",
    "schema_migrations",
    "services", "boxes", "stock_categories", "schedule_entries", "outsourcers",
    "penalties", "app_settings", "telegram_link_codes", "weekly_archives",
    "piggy_cash_counts", "piggy_deletions", "contact_requests", "polling_updates",
]
COUNT_TABLES.extend(key for key in REQUIRED_HISTORY if key not in COUNT_TABLES)
SUM_QUERIES = {
    "expenses": "SELECT SUM(amount) FROM expenses",
    "piggy_bank_transactions": "SELECT SUM(amount) FROM piggy_bank_transactions",
    "payroll_entries": "SELECT SUM(amount) FROM payroll_entries",
    "incomes": "SELECT SUM(amount) FROM incomes",
    "deposit_transactions": "SELECT SUM(amount) FROM deposit_transactions",
    "owner_profit_shares": "SELECT SUM(amount) FROM owner_profit_shares",
}


def _tables(connection, dialect: str) -> list[str]:
    if dialect == "sqlite":
        rows = connection.execute(
            text("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        ).all()
        return [row[0] for row in rows]
    rows = connection.execute(
        text("SELECT tablename FROM pg_tables WHERE schemaname='public' ORDER BY 1")
    ).all()
    return [row[0] for row in rows]


def read_engine(url: str):
    parsed = make_url(url)
    if parsed.get_backend_name() == "sqlite":
        if not parsed.database or parsed.query or parsed.host:
            raise ValueError("Ожидается путь к локальному SQLite")
        path = Path(parsed.database).resolve(strict=True)
        if not path.is_file() or path.as_posix().startswith("//"):
            raise ValueError("Для сверки необходим локальный файл SQLite")
        return create_engine("sqlite://", creator=lambda: sqlite3.connect(path.as_uri() + "?mode=ro", uri=True))
    if parsed.get_backend_name() not in ("postgres", "postgresql"):
        raise ValueError("Поддерживаются только SQLite и PostgreSQL")
    params = {k: v for k, v in parsed.query.items() if k not in ("pgbouncer", "supavisor")}
    if parsed.host not in ("localhost", "127.0.0.1", "::1", None):
        params.setdefault("sslmode", "require")
    return create_engine(
        parsed.set(drivername="postgresql+psycopg", query=params),
        isolation_level="REPEATABLE READ", connect_args={"connect_timeout": 10},
    )


def collect(url: str, *, verify_data: bool = False) -> dict:
    engine = read_engine(url)
    try:
        with engine.connect() as connection:
            dialect = engine.dialect.name
            if dialect == "postgresql":
                connection.exec_driver_sql("SET TRANSACTION READ ONLY")
                connection.exec_driver_sql("SET LOCAL TIME ZONE 'UTC'")
                connection.exec_driver_sql("SET LOCAL lock_timeout = '4s'")
                connection.exec_driver_sql("SET LOCAL statement_timeout = '120s'")
                if connection.exec_driver_sql("SHOW transaction_read_only").scalar_one() != "on":
                    raise RuntimeError("Нужна транзакция PostgreSQL только для чтения")
            else:
                connection.exec_driver_sql("PRAGMA query_only = ON")
                connection.exec_driver_sql("PRAGMA trusted_schema = OFF")
                connection.exec_driver_sql("BEGIN")
            tables = _tables(connection, dialect)
            present = set(tables)
            out: dict = {
                "dialect": dialect,
                "tables_total": len(tables),
                "counts": {},
                "sums": {},
            }
            for table in COUNT_TABLES:
                if table not in present:
                    out["counts"][table] = None  # таблицы нет в этой БД
                    continue
                out["counts"][table] = connection.execute(
                    text(f"SELECT COUNT(*) FROM {table}")
                ).scalar()
            for key, query in SUM_QUERIES.items():
                if key not in present:
                    out["sums"][key] = None
                    continue
                value = connection.execute(text(query)).scalar()
                out["sums"][key] = str(value) if value is not None else None
            if "uploaded_files" in present:
                cols = [c["name"] for c in sa_inspect(connection).get_columns("uploaded_files")]
                if "data" in cols:
                    out["uploaded_files_bytes"] = connection.execute(
                        text("SELECT SUM(LENGTH(data)) FROM uploaded_files")
                    ).scalar()
            if {"deposit_transactions", "clients"} <= present:
                out["deposit_tx_orphans"] = connection.execute(
                    text(
                        "SELECT COUNT(*) FROM deposit_transactions d "
                        "WHERE NOT EXISTS (SELECT 1 FROM clients c WHERE c.id = d.client_id)"
                    )
                ).scalar()
            if {"deposit_months", "clients"} <= present:
                out["deposit_month_orphans"] = connection.execute(
                    text(
                        "SELECT COUNT(*) FROM deposit_months d "
                        "WHERE NOT EXISTS (SELECT 1 FROM clients c WHERE c.id = d.client_id)"
                    )
                ).scalar()
            if "schema_migrations" in present:
                out["schema_migrations"] = [
                    row[0]
                    for row in connection.execute(
                        text("SELECT version FROM schema_migrations ORDER BY 1")
                    ).all()
                ]
            if "bookings" in present:
                # T3-миграция отложится при активных дублях — чинить ДО деплоя.
                booking_cols = {
                    c["name"]
                    for c in sa_inspect(connection).get_columns("bookings")
                }
                if {"deleted_at", "status", "box", "date", "time"} <= booking_cols:
                    out["slot_dup_groups"] = [
                        list(row)
                        for row in connection.execute(
                            text(
                                "SELECT box, date, time, COUNT(*) AS n FROM bookings "
                                "WHERE deleted_at IS NULL "
                                "AND status IN ('new', 'confirmed', 'scheduled', 'in_progress') "
                                "AND box <> '' AND box <> 'По согласованию' "
                                "GROUP BY box, date, time HAVING COUNT(*) > 1 LIMIT 20"
                            )
                        ).all()
                    ]
                else:
                    out["slot_dup_groups"] = "skipped: legacy bookings schema"
            # schema_hash: стабильный слепок DDL (таблица:колонки:типы)
            inspector = sa_inspect(connection)
            parts = []
            column_names = {}
            for table in sorted(present):
                try:
                    cols = inspector.get_columns(table)
                except SQLAlchemyError:
                    if verify_data:
                        raise
                    continue
                column_names[table] = {c["name"] for c in cols}
                parts.append(
                    table
                    + ":"
                    + ",".join(f"{c['name']}:{c['type']}" for c in cols)
                )
            out["schema_hash"] = hashlib.sha256(
                "\n".join(parts).encode("utf-8")
            ).hexdigest()
            if verify_data:
                if not set(REQUIRED_HISTORY) <= present:
                    raise ValueError("Нужна полная копия CRM")
                if dialect == "sqlite":
                    if connection.exec_driver_sql("PRAGMA quick_check(1)").scalar_one() != "ok":
                        raise ValueError("Повреждён файл SQLite")
                    out["broken_foreign_keys"] = sum(1 for _ in connection.exec_driver_sql("PRAGMA foreign_key_check"))
                out["fingerprints"] = {
                    table: fingerprint(connection, table, column_names[table])
                    for table in sorted((set(COUNT_TABLES) & present) - {"schema_migrations"})
                }
                out["checks"] = reconcile(connection, column_names)
            return out
    finally:
        engine.dispose()


def compare(before: dict, result: dict) -> list[str]:
    """Допустимы новые таблицы и отметки миграций. Историю не меняем."""
    if not before.get("fingerprints") or before.get("dialect") != result["dialect"]:
        raise ValueError("Ожидается исходная сверка той же СУБД")
    differences = []
    for field in ("counts", "sums", "fingerprints", "checks"):
        for key, expected in before[field].items():
            if field == "counts" and (key == "schema_migrations" or expected is None):
                continue
            if expected != result[field].get(key):
                differences.append(f"{field}.{key}")
    for key in ("uploaded_files_bytes", "broken_foreign_keys"):
        if before.get(key) != result.get(key):
            differences.append(key)
    return differences


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Сверка БД без изменения данных")
    parser.add_argument("--db")
    parser.add_argument("--out", type=Path)
    parser.add_argument("--check-copy", action="store_true", help="Проверить копию с CRM_AUDIT_SNAPSHOT_URL")
    parser.add_argument("--compare", type=Path, help="Сравнить копию с результатом --check-copy")
    args = parser.parse_args(argv)
    verify = args.check_copy or args.compare is not None
    if verify and args.db is not None:
        parser.error("--db нельзя совмещать с проверкой копии")
    if verify and not os.getenv("CRM_AUDIT_SNAPSHOT_URL"):
        parser.error("Укажите отдельную проверяемую копию через CRM_AUDIT_SNAPSHOT_URL")
    try:
        url = os.environ["CRM_AUDIT_SNAPSHOT_URL"] if verify else (
            args.db or os.getenv("DATABASE_URL") or f"sqlite:///{DEFAULT_DB.as_posix()}"
        )
        result = collect(url, verify_data=verify)
        if args.compare:
            before = json.loads(args.compare.read_text(encoding="utf-8"))
            result["differences"] = compare(before, result)
        report = json.dumps(result, indent=2, ensure_ascii=False, default=str)
        if args.out:
            with args.out.open("x", encoding="utf-8") as output:
                output.write(report + "\n")
            print(f"Создан отчёт {args.out}")
        else:
            print(report)
    except FileExistsError:
        print("Отчёт уже существует. Выберите новое имя.", file=sys.stderr)
        return 2
    except (OSError, SQLAlchemyError, sqlite3.Error, ValueError, KeyError, TypeError, ArithmeticError, RuntimeError) as exc:
        # Сообщения драйверов могут содержать имя пользователя и адрес БД.
        print(f"Сверка прервана ({type(exc).__name__}). Проверьте копию, схему и доступ.", file=sys.stderr)
        return 2
    if result.get("differences") or any(result.get("checks", {}).values()) or result.get("broken_foreign_keys"):
        print("Есть расхождения. Сверьте отчёт до продолжения.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
