from __future__ import annotations

from pathlib import Path

if __package__:
    from .legacy_sqlite import migration_database, selected_database
else:
    from legacy_sqlite import migration_database, selected_database

MISSING_COLUMNS = {
    "notes": "TEXT NOT NULL DEFAULT ''",
    "debt_balance": "INTEGER NOT NULL DEFAULT 0",
    "admin_rating": "INTEGER NOT NULL DEFAULT 0",
    "admin_note": "TEXT NOT NULL DEFAULT ''",
    "referral_source": "VARCHAR(64) NOT NULL DEFAULT ''",
}


def sync_client_schema(db_path: Path) -> None:
    with migration_database(db_path) as db:
        columns = {row[1] for row in db.execute("PRAGMA table_info(clients)")}
        for col_name, col_type in MISSING_COLUMNS.items():
            if col_name not in columns:
                db.execute(f"ALTER TABLE clients ADD COLUMN {col_name} {col_type}")


def main() -> None:
    sync_client_schema(selected_database())
    print("Колонки клиентов проверены.")


if __name__ == "__main__":
    main()
