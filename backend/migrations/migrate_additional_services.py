"""Разовый перенос старого формата, только по явной команде на копии базы."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from uuid import uuid4

if __package__:
    from .legacy_sqlite import migration_database, selected_database
else:
    from legacy_sqlite import migration_database, selected_database


def _snapshot(path: Path) -> None:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    try:
        from audit.scripts.backup_sqlite import snapshot
    finally:
        sys.path.pop(0)
    target = path.with_name(f"{path.stem}.before-services-{uuid4().hex}.sqlite3")
    digest = snapshot(path, target)
    print(f"Копия до переноса — {target.name} (SHA-256 {digest})")


def _parse_service(item: dict) -> tuple[str, str, int, int]:
    if not isinstance(item, dict):
        raise TypeError("Ожидалась услуга")
    if item.keys() - {"name", "serviceId", "price", "duration"}:
        raise ValueError("Услуга содержит дополнительные поля, для которых нужен ручной перенос")
    name, key = item.get("name", "Доп. услуга"), item.get("serviceId", "")
    if not isinstance(name, str) or not isinstance(key, str):
        raise TypeError("Проверьте название и идентификатор услуги")
    price, duration = item.get("price", 0), item.get("duration", 30)
    for value in (price, duration):
        if isinstance(value, bool) or int(value) != value:
            raise ValueError("Цена и длительность должны быть целыми числами")
    return name, key, int(price), int(duration)


def migrate_additional_services(db_path: Path) -> None:
    migrated = 0
    with migration_database(db_path) as db:
        columns = {r[1] for r in db.execute("PRAGMA table_info(booking_additional_services)")}
        if not columns:
            raise ValueError("Сначала создайте таблицу booking_additional_services")
        # В старых схемах двух колонок ещё нет. В новых их значения по
        # умолчанию задаёт ORM, а не SQLite.
        defaults = {"price_mode": "add", "is_outsource": 0}
        extra = {key: value for key, value in defaults.items() if key in columns}
        names = "".join(f", {key}" for key in extra)
        bindings = ", ?" * len(extra)
        rows = db.execute(
            "SELECT id, services FROM bookings WHERE services IS NOT NULL AND services NOT IN ('[]', '')"
        ).fetchall()
        for booking_id, raw in rows:
            items = json.loads(raw)
            if not isinstance(items, list):
                raise TypeError("Поле services должно содержать список")
            if not items:
                continue
            services = [_parse_service(item) for item in items]
            existing = set(db.execute(
                "SELECT name, price, duration FROM booking_additional_services WHERE booking_id=?",
                (booking_id,),
            ))
            if any((name, price, duration) in existing for name, _, price, duration in services):
                raise ValueError("В заказе уже есть такая дополнительная услуга. Сверьте обе записи.")
            if not migrated:
                _snapshot(db_path.resolve(strict=True))
            # Две одинаковые позиции в исходном списке остаются двумя позициями.
            for name, key, price, duration in services:
                db.execute(
                    "INSERT INTO booking_additional_services "
                    f"(id, booking_id, service_id, name, price, duration, status, created_at{names}) "
                    f"VALUES (?, ?, ?, ?, ?, ?, 'pending', datetime('now'){bindings})",
                    (str(uuid4()), booking_id, key, name, price, duration, *extra.values()),
                )
                migrated += 1
            db.execute("UPDATE bookings SET services='[]' WHERE id=?", (booking_id,))
    print(f"Перенесено услуг — {migrated}")


def main() -> None:
    migrate_additional_services(selected_database())


if __name__ == "__main__":
    main()
