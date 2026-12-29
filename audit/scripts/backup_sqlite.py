"""Согласованный снимок CRM через SQLite Online Backup API, без загрузки .env."""

from __future__ import annotations

import argparse
import hashlib
import os
import sqlite3
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path


def snapshot(source: Path, target: Path) -> str:
    source = source.resolve(strict=True)
    target = target.parent.resolve(strict=True) / target.name
    if not source.is_file() or target.suffix.lower() not in {".sqlite3", ".sqlite", ".db"}:
        raise ValueError("Нужен файл базы SQLite")
    if any(p.as_posix().startswith("//") for p in (source, target)) or ":" in target.name:
        raise ValueError("Используйте локальный каталог")

    def require_empty_path():
        if any(os.path.lexists(f"{target}{ext}") for ext in ("", "-wal", "-shm", "-journal")):
            raise FileExistsError

    require_empty_path()
    with tempfile.TemporaryDirectory(prefix=".crm-backup-", dir=target.parent) as temp:
        path = Path(temp) / "snapshot.sqlite3"
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro", uri=True)) as src:
            src.execute("PRAGMA query_only=ON")
            src.execute("PRAGMA trusted_schema=OFF")
            src.execute("BEGIN")
            tables = {row[0] for row in src.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"clients", "bookings", "staff_users"} <= tables:
                raise ValueError("Не найдены таблицы CRM")
            deadline = time.monotonic() + 600

            def check_timeout(status, remaining, total):
                if time.monotonic() > deadline:
                    raise TimeoutError

            with closing(sqlite3.connect(path)) as dest:
                dest.execute("PRAGMA trusted_schema=OFF")
                src.backup(dest, pages=512, progress=check_timeout)
        # Для переноса достаточно одного файла. Журнал источника не трогаем.
        with closing(sqlite3.connect(path)) as dest:
            dest.execute("PRAGMA trusted_schema=OFF")
            if dest.execute("PRAGMA journal_mode=DELETE").fetchone() != ("delete",):
                raise ValueError("Не удалось собрать автономный файл")
            if dest.execute("PRAGMA integrity_check(1)").fetchone() != ("ok",):
                raise ValueError("Нарушена целостность SQLite")
        path.chmod(0o600)
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        require_empty_path()
        # Эксклюзивное создание имени в пределах того же тома.
        if os.name == "nt":
            path.rename(target)
        else:
            os.link(path, target)
        return digest


def main() -> int:
    parser = argparse.ArgumentParser(description="Снимок SQLite из указанного файла CRM")
    parser.add_argument("--source", type=Path, required=True, help="Существующий файл CRM")
    parser.add_argument("--out", type=Path, required=True, help="Новый локальный файл .sqlite3")
    args = parser.parse_args()
    try:
        print("SHA256", snapshot(args.source, args.out))
    except FileExistsError:
        print("Файл назначения или его журнал уже существует. Выберите новое имя.", file=sys.stderr)
        return 2
    except (OSError, sqlite3.Error, ValueError, RuntimeError) as exc:
        print(f"Копирование не завершено ({type(exc).__name__}). Проверьте путь, место и целостность источника.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
