from __future__ import annotations

from pathlib import Path

if __package__:
    from .legacy_sqlite import migration_database, selected_database
else:
    from legacy_sqlite import migration_database, selected_database


def add_referral_source_column(db_path: Path) -> None:
    with migration_database(db_path) as db:
        columns = {row[1] for row in db.execute("PRAGMA table_info(clients)")}
        if "referral_source" not in columns:
            db.execute("ALTER TABLE clients ADD COLUMN referral_source VARCHAR(64) NOT NULL DEFAULT ''")


def main() -> None:
    add_referral_source_column(selected_database())
    print("Колонка referral_source проверена.")


if __name__ == "__main__":
    main()
