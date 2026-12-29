"""Сверка финансовой истории без загрузки конфигурации приложения или изменения данных."""

from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import date
from decimal import Decimal

# Исходная схема должна содержать эти таблицы. Для сверки дополнительно
# читаем все остальные известные таблицы CRM, если они уже существуют.
REQUIRED_HISTORY = (
    "staff_users", "clients", "bookings", "booking_workers", "booking_materials",
    "booking_additional_services", "additional_service_workers", "deposit_transactions",
    "deposit_months", "expenses", "incomes", "stock_items", "stock_write_offs",
    "payroll_entries", "piggy_bank_transactions", "owner_profit_shares", "uploaded_files",
    "outbox", "data_consent",
)

# В новых полях у исторических строк ожидается NULL. Подставляем его в старой
# схеме, чтобы выявить в том числе ошибочную привязку прошлых выплат.
NULLABLE_ADDITIONS = {
    "clients": {"archived_at"},
    "owner_profit_shares": {"payout_entry_id"},
    "stock_items": {"op_key", "op_fingerprint"},
    "bookings": {"op_fingerprint"},
    "deposit_transactions": {"op_fingerprint"},
    "expenses": {"op_fingerprint"},
    "incomes": {"op_fingerprint"},
}


def fingerprint(connection, table: str, columns: set[str]) -> str:
    """Все поля в порядке первичного ключа. В отчёт попадает один хеш на таблицу."""
    key = {"app_settings": "key", "piggy_deletions": "audit_id"}.get(table, "id")
    if key not in columns:
        raise ValueError("Не найден ключ для сверки")
    quote = connection.dialect.identifier_preparer.quote_identifier
    fields = sorted(columns | NULLABLE_ADDITIONS.get(table, set()))
    expressions = ", ".join(quote(field) if field in columns else "NULL" for field in fields)
    digest = hashlib.sha256(json.dumps(fields).encode("utf-8"))
    result = connection.exec_driver_sql(
        f"SELECT {expressions} FROM {quote(table)} ORDER BY {quote(key)}",
        execution_options={"yield_per": 100},
    )

    def encode(value):
        if isinstance(value, (bytes, bytearray, memoryview)):
            return hashlib.sha256(value).hexdigest()
        if isinstance(value, Decimal):
            # В старой PostgreSQL поле процента могло быть INTEGER. Переход на
            # NUMERIC меняет тип ответа драйвера, хотя 19 и 19.00000 равны.
            if not value.is_finite():
                raise ValueError("Нечисловое значение в финансовой истории")
            if value == value.to_integral_value():
                return int(value)
            return format(value, "f").rstrip("0")
        return str(value)

    for row in result:
        digest.update(json.dumps(tuple(row), ensure_ascii=False, sort_keys=True, allow_nan=False, default=encode).encode("utf-8"))
        digest.update(b"\n")
    return digest.hexdigest()


# Каждый запрос возвращает ровно одно число. Остальные проверки используют Decimal и дату.
QUERIES = {
    "missing_client": (
        "Операции депозита без клиента",
        """
        SELECT COUNT(*) FROM deposit_transactions d
        LEFT JOIN clients c ON c.id=d.client_id WHERE c.id IS NULL
    """,
    ),
    "missing_month_client": (
        "Месячные итоги депозита без клиента",
        """
        SELECT COUNT(*) FROM deposit_months m
        LEFT JOIN clients c ON c.id=m.client_id WHERE c.id IS NULL
    """,
    ),
    "wash_link": (
        "Списания за мойку без подходящего активного завершённого заказа",
        """
        SELECT COUNT(*) FROM deposit_transactions d
        LEFT JOIN bookings b ON b.id=d.booking_id AND b.client_id=d.client_id
            AND b.status='completed' AND b.payment_type='credit' AND b.deleted_at IS NULL
        WHERE d.transaction_type='wash_deduction' AND d.amount<0 AND b.id IS NULL
    """,
    ),
    "missing_piggy_order": (
        "Начисления deposit_24percent без существующего заказа",
        """
        SELECT COUNT(*) FROM piggy_bank_transactions p
        LEFT JOIN bookings b ON b.id=p.booking_id
        WHERE p.deleted_at IS NULL AND p.transaction_type='deposit_24percent' AND b.id IS NULL
    """,
    ),
    "stock_orphan": (
        "Строки расхода по заказам без существующего заказа",
        """
        SELECT COUNT(*) FROM stock_write_offs w
        LEFT JOIN bookings b ON b.id=w.booking_id
        WHERE w.source='booking' AND w.deleted_at IS NULL AND b.id IS NULL
    """,
    ),
    "stock_qty": (
        "Пары заказ и позиция с расхождением количества",
        """
        WITH movements AS (
            SELECT booking_id, stock_item_id, qty AS delta FROM booking_materials
            WHERE stock_item_id IS NOT NULL AND stock_item_id!=''
            UNION ALL
            SELECT booking_id, stock_item_id, -qty AS delta FROM stock_write_offs
            WHERE source='booking' AND deleted_at IS NULL AND stock_item_id IS NOT NULL AND stock_item_id!=''
        )
        SELECT COUNT(*) FROM (
            SELECT m.booking_id, m.stock_item_id FROM movements m JOIN bookings b ON b.id=m.booking_id
            WHERE b.deleted_at IS NULL AND b.status='completed' AND b.materials_written_off IS TRUE
            GROUP BY m.booking_id, m.stock_item_id HAVING ABS(SUM(m.delta))>0.000001
        ) totals
    """,
    ),
    "owner_expense": (
        "Выплаты владельцу без активного расхода той же суммы",
        """
        SELECT COUNT(*) FROM payroll_entries p
        LEFT JOIN expenses e ON e.id=p.expense_id AND e.deleted_at IS NULL
        WHERE p.deleted_at IS NULL AND p.kind='payout' AND p.is_owner_distribution IS TRUE
          AND (e.id IS NULL OR ROUND(e.amount*100)!=ROUND(p.amount*100))
    """,
    ),
}


def cents(value):
    scaled = Decimal(str(value)) * 100
    if not scaled.is_finite() or scaled != scaled.to_integral_value():
        raise ValueError("Нестандартная точность")
    return int(scaled)


def dates_and_balances(db):
    total = defaultdict(int)
    balances = defaultdict(set)
    invalid = 0
    for client, day, value, after in db.exec_driver_sql(
        "SELECT client_id, date, amount, balance_after FROM deposit_transactions"
    ):
        total[client] += cents(value)
        balances[client].add(cents(after))
        try:
            if not isinstance(day, str):
                invalid += 1
                continue
            d, m, y = map(int, day.split("."))
            if date(y, m, d).strftime("%d.%m.%Y") != day:
                invalid += 1
        except (ValueError, OverflowError):
            invalid += 1
    return invalid, sum(value not in balances[client] for client, value in total.items())


def periods(db):
    # Логика текущего _deposit_month_bookings_for. Суммы списаний положительны после смены знака.
    totals = defaultdict(int)
    linked = defaultdict(set)
    for client, month, bid, amount in db.exec_driver_sql("""
        SELECT d.client_id, SUBSTR(d.date,4), b.id, d.amount
        FROM deposit_transactions d JOIN bookings b ON d.booking_id=b.id AND b.client_id=d.client_id
        WHERE d.transaction_type='wash_deduction' AND d.amount<0 AND b.deleted_at IS NULL
          AND b.status='completed' AND b.payment_type='credit'
    """):
        totals[client, month] -= cents(amount)
        linked[client, month].add(bid)
    count = 0
    for client, month, value, n in db.exec_driver_sql("""
        SELECT client_id,month,wash_total,wash_count FROM deposit_months
        WHERE closed_at IS NOT NULL
    """):
        if cents(value) != totals[client, month] or (
            n is not None and n != len(linked[client, month])
        ):
            count += 1
    return count


def payouts(db):
    diff = defaultdict(int)
    for owner, value in db.exec_driver_sql(
        "SELECT owner_id, amount FROM owner_profit_shares WHERE status='paid'"
    ):
        diff[owner] += cents(value)
    for owner, value in db.exec_driver_sql("""
        SELECT worker_id, amount FROM payroll_entries
        WHERE kind='payout' AND is_owner_distribution IS TRUE AND deleted_at IS NULL
    """):
        diff[owner] -= cents(value)
    return sum(value != 0 for value in diff.values())


def reconcile(connection, columns):
    checks = {
        key: connection.exec_driver_sql(query).scalar_one() for key, (_, query) in QUERIES.items()
    }
    checks["deposit_date"], checks["deposit_balance"] = dates_and_balances(connection)
    checks["period_washes"] = periods(connection)
    checks["paid_shares"] = payouts(connection)
    if "payout_entry_id" in columns["owner_profit_shares"]:
        checks["payout_basis"] = connection.exec_driver_sql("""
            SELECT COUNT(*) FROM (
                SELECT s.payout_entry_id FROM owner_profit_shares s
                LEFT JOIN payroll_entries p ON p.id=s.payout_entry_id
                  AND p.is_owner_distribution IS TRUE AND p.deleted_at IS NULL
                  AND p.worker_id=s.owner_id AND p.kind='payout'
                WHERE s.payout_entry_id IS NOT NULL
                GROUP BY s.payout_entry_id
                HAVING COUNT(*) != COUNT(p.id)
                   OR COUNT(*) != SUM(CASE WHEN s.status='paid' THEN 1 ELSE 0 END)
                   OR ROUND(SUM(s.amount)*100) != ROUND(MAX(p.amount)*100)
            ) totals
        """).scalar_one()
    return checks
