"""Явный выбор файла и единая транзакция для разовых старых миграций."""
from __future__ import annotations

import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path


def selected_database() -> Path:
    raw = os.getenv("MIGRATION_DB", "").strip()
    if not raw:
        raise SystemExit("Укажите в MIGRATION_DB путь к одной существующей копии SQLite.")
    return Path(raw)


@contextmanager
def migration_database(path: Path) -> Iterator[sqlite3.Connection]:
    path = path.resolve(strict=True)
    if not path.is_file() or not path.stat().st_size:
        raise ValueError("Ожидался существующий непустой файл базы")
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN IMMEDIATE")
        yield db
        # При исключении закрытие соединения откатывает и DDL, и данные.
        db.commit()
