"""Проверка старых миграций. Запуск без параметров использует одноразовую SQLite.

--prepare создаёт исключительно новый файл *scratch*.sqlite3 по DATABASE_URL.
--verify читает уже созданный снимок, --indexes проверяет индексы на его копии.
До импорта приложения изолируем все пути. Рабочий .env не используется.
"""

from __future__ import annotations

import argparse
import os
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path

from sqlalchemy.engine import make_url

REPO_DIR = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_DIR))


def scratch_path() -> Path:
    raw = os.getenv("DATABASE_URL")
    if not raw:
        raise SystemExit("Для этого режима задайте DATABASE_URL с путём к *scratch*.sqlite3")
    try:
        url = make_url(raw)
    except Exception as exc:
        raise SystemExit("Неверный формат DATABASE_URL") from exc
    if url.drivername != "sqlite" or not url.database or url.query or url.host:
        raise SystemExit("Для ручного режима нужен локальный путь SQLite")
    path = Path(url.database).resolve()
    if "scratch" not in path.name or path.suffix != ".sqlite3" or path.as_posix().startswith("//"):
        raise SystemExit("Ожидается имя *scratch*.sqlite3 в локальном каталоге")
    return path


def verify_engine(scratch: Path) -> None:
    from backend.app.database import engine

    if engine.dialect.name != "sqlite" or Path(engine.url.database or "").resolve() != scratch:
        raise RuntimeError("Проверка миграций остановлена. Подключение не совпадает с тестовым путём")


def configure(scratch: Path, folder: Path) -> None:
    for key in ("BACKEND_DATABASE_URL", "POSTGRES_URL", "VERCEL", "AMVERA", "TELEGRAM_BOT_TOKEN"):
        os.environ.pop(key, None)
    os.environ.update(
        DATABASE_URL=f"sqlite:///{scratch.as_posix()}", PYTHON_DOTENV_DISABLED="1",
        APP_ENV="test", PERSISTENT_DATA_DIR=str(folder),
        RUN_EMBEDDED_BOT="false", SYNC_TELEGRAM_WEBHOOK="false",
    )
    verify_engine(scratch)


STRIP_STATEMENTS = [
    "ALTER TABLE bookings DROP COLUMN plate_type",
    "ALTER TABLE clients DROP COLUMN plate_type",
    "ALTER TABLE bookings DROP COLUMN started_at",
    "ALTER TABLE bookings DROP COLUMN completed_at",
    "ALTER TABLE bookings DROP COLUMN materials_written_off",
    "DROP TABLE IF EXISTS stock_write_offs",
]

EXPECTED_AFTER_UPGRADE = {
    "bookings": {"plate_type", "started_at", "completed_at", "materials_written_off"},
    "clients": {"plate_type"},
    "stock_write_offs": {
        "booking_id",
        "booking_service",
        "note",
        "booking_client_name",
        "booking_date",
        "booking_worker_names",
    },
}


def prepare(scratch: Path) -> None:
    # Исключительное создание исключает перезапись существовавшей БД.
    if any(Path(str(scratch) + suffix).exists() for suffix in ("-wal", "-shm", "-journal")):
        raise SystemExit("Обнаружены служебные файлы прежней БД. Выберите новое имя")
    try:
        with scratch.open("xb"):
            pass
    except FileExistsError:
        raise SystemExit("Файл уже существует. Выберите новое имя") from None
    from backend.app import models as _models  # noqa: F401
    from backend.app.database import Base, engine

    verify_engine(scratch)
    Base.metadata.create_all(bind=engine)
    with closing(sqlite3.connect(str(scratch))) as conn, conn:
        for stmt in STRIP_STATEMENTS:
            conn.execute(stmt)
    print(f"prepared: {scratch}")


def verify(scratch: Path) -> bool:
    with closing(sqlite3.connect(scratch.as_uri() + "?mode=ro", uri=True)) as conn:
        for table, columns in EXPECTED_AFTER_UPGRADE.items():
            present = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
            if columns - present:
                print(f"MISSING COLUMNS {table}: {sorted(columns - present)}")
                return False
    print("VERIFY PASS")
    return True


def _index_names() -> set[str]:
    from sqlalchemy import inspect as sa_inspect

    from backend.app.database import engine

    names: set[str] = set()
    for table in sa_inspect(engine).get_table_names():
        names.update(idx["name"] for idx in sa_inspect(engine).get_indexes(table))
    return names


def indexes_roundtrip(scratch: Path) -> bool:
    """Сброс ix_-индексов Волны 3 -> upgrade() x2 -> сверка."""
    from backend.migrations import add_performance_indexes as mig

    verify_engine(scratch)
    present = _index_names()
    dropped = [name for name, _, _ in mig.INDEXES if name in present]
    with closing(sqlite3.connect(str(scratch))) as conn, conn:
        for index in dropped:
            conn.execute(f'DROP INDEX "{index}"')
    print(f"dropped indexes: {len(dropped)}")
    first = mig.upgrade()
    print(f"run1: {sum(1 for line in first if line.startswith('ok:'))} ok")
    second = mig.upgrade()
    idle = all(line.startswith(("ok:", "skip:")) for line in second)
    print(f"run2 clean-rerun: {idle}")
    remaining = _index_names()
    expected = {name for name, _, _ in mig.INDEXES}
    missing = expected - remaining
    print(f"missing after upgrade: {sorted(missing) or 'none'}")
    drift = mig.check_models_in_sync()
    # чужие (pre-existing) индексы — не наша зона: фильтруем только наши 19
    drift = [d for d in drift if not d.startswith("model-only")]
    if drift:
        print("MODEL DRIFT:", drift)
    ok = not missing and idle and not drift
    print("INDEXES:", "PASS" if ok else "FAIL")
    return ok


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    for flag in ("prepare", "verify", "indexes", "check"):
        modes.add_argument("--" + flag, action="store_true")
    args = parser.parse_args()
    if args.verify:
        return int(not verify(scratch_path()))
    with tempfile.TemporaryDirectory(prefix="crm-legacy-tests-") as directory:
        root = Path(directory)
        scratch = scratch_path() if args.prepare else root / "scratch.sqlite3"
        if args.indexes:
            with closing(sqlite3.connect(scratch_path().as_uri() + "?mode=ro", uri=True)) as source, \
                    closing(sqlite3.connect(scratch)) as target:
                source.backup(target)
        configure(scratch, root)
        from backend.app.database import engine

        try:
            if args.indexes:
                return int(not indexes_roundtrip(scratch))
            prepare(scratch)
            if args.prepare:
                return 0
            from backend.migrations import (
                add_materials_written_off,
                add_plate_type,
                add_service_times,
                add_stock_write_offs,
                add_write_off_booking_fields,
            )

            for _ in range(2):
                for migration in (
                    add_materials_written_off, add_plate_type, add_service_times,
                    add_stock_write_offs, add_write_off_booking_fields,
                ):
                    migration.upgrade()
                if not verify(scratch):
                    return 1
            return int(not indexes_roundtrip(scratch))
        finally:
            engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
