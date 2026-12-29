"""Определение постоянного каталога до импорта app.config."""

from __future__ import annotations

import hashlib
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile

from dotenv import load_dotenv

MARKER = ".atmosfera-sqlite-ready"


def _sqlite_paths(target: Path) -> tuple[Path, Path] | None:
    raw = next((os.environ[k] for k in ("BACKEND_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL")
                if os.getenv(k)), "")
    if not raw:
        return target / "crm.sqlite3", target / MARKER
    if not raw.startswith("sqlite"):
        return None
    from sqlalchemy.engine import make_url

    url = make_url(raw)
    name = url.database or ""
    if not name or name == ":memory:" or name.startswith("file:"):
        return None
    path = Path(name).resolve()
    if path == target / "crm.sqlite3":
        return path, target / MARKER
    return path, path.with_name(f".{path.name}{MARKER}")


def _program_marker(root: Path, database: Path) -> Path:
    if database == root / "data" / "crm.sqlite3":
        return root / MARKER
    # Вторая отметка нужна, если внешний каталог исчезнет целиком.
    path = database.relative_to(root) if database.is_relative_to(root) else database
    key = hashlib.sha256(os.path.normcase(str(path)).encode()).hexdigest()[:16]
    return root / f"{MARKER}-{key}"


def _identity(database: Path) -> str:
    """Проверяем существующую SQLite до инициализации ORM, без записи в базу."""
    try:
        with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if not {"clients", "bookings"} <= tables:
                raise RuntimeError("В выбранном файле не найдены таблицы CRM. Проверьте прежнюю базу.")
            if "schema_migrations" not in tables:
                return ""
            row = db.execute(
                "SELECT applied_at FROM schema_migrations WHERE version=?",
                ("legacy-runtime-baseline-001",),
            ).fetchone()
    except sqlite3.Error as exc:
        raise RuntimeError("Не удалось прочитать прежнюю базу CRM. Проверьте файл и его резервную копию.") from exc
    # Первая отметка миграции сохраняется при штатных обновлениях и восстановлении.
    return hashlib.sha256(str(row[0]).encode()).hexdigest() if row and row[0] else ""


def _check_database(root: Path, db: Path, marker: Path) -> None:
    checkpoints = (marker, _program_marker(root, db))
    if not db.is_file() or db.stat().st_size == 0:
        sidecars = any(db.with_name(db.name + ending).exists() for ending in ("-wal", "-shm", "-journal"))
        if db.exists() or sidecars or any(p.exists() for p in checkpoints):
            raise RuntimeError("Не найдена прежняя база CRM. Проверьте путь и резервную копию до запуска.")
        return
    identity = _identity(db)
    for checkpoint in checkpoints:
        if checkpoint.is_file():
            known = checkpoint.read_text(encoding="ascii").strip()
            if known and known != identity:
                raise RuntimeError("Файл базы CRM заменён. Проверьте версию и данные перед запуском.")


def _mark(marker: Path, identity: str) -> None:
    if marker.is_file():
        return
    try:
        with marker.open("x", encoding="ascii") as output:
            output.write(identity)
    except FileExistsError:
        if not marker.is_file() or marker.read_text(encoding="ascii").strip() != identity:
            raise


def configure_storage(exe_dir: Path) -> Path:
    # Electron Portable каждый раз распаковывает resources/backend в новый
    # каталог. NSIS передаёт местоположение исходного файла в этих переменных.
    portable = os.environ.get("PORTABLE_EXECUTABLE_DIR")
    external = os.environ.get("PORTABLE_EXECUTABLE_FILE")
    explicit = os.environ.get("ATMOSFERA_DESKTOP_ROOT")
    root = Path(portable) if portable else Path(external).parent if external else Path(explicit or exe_dir)
    if not root.is_absolute() or not root.is_dir():
        raise RuntimeError("Не найден постоянный каталог программы. Проверьте путь к exe.")
    root = root.resolve()
    # Относительный SQLite URL и каталоги из .env также должны переживать
    # распаковку. Для обычной onedir-сборки сохраняем прежний каталог exe.
    os.chdir(root)
    if os.getenv("PYTHON_DOTENV_DISABLED", "").strip().lower() not in {"1", "true", "t", "yes", "y", "on"}:
        load_dotenv(root / ".env", override=False)
        if root != exe_dir and (exe_dir / ".env").is_file() and not (root / ".env").exists():
            load_dotenv(exe_dir / ".env", override=False)

    configured = os.environ.get("PERSISTENT_DATA_DIR", "").strip()
    target = (root / configured).resolve() if configured else root / "data"
    legacy = exe_dir / "data"
    if not configured and target != legacy and legacy.is_dir() and any(legacy.iterdir()):
        raise RuntimeError(
            "Найдены данные предыдущей версии в resources/backend/data. "
            "Сохраните копию вместе с загрузками и явно задайте PERSISTENT_DATA_DIR."
        )
    paths = _sqlite_paths(target)
    if paths:
        _check_database(root, *paths)
    target.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(prefix=".crm-write-", dir=target):
        pass
    os.environ["PERSISTENT_DATA_DIR"] = str(target)
    return target


def mark_storage_ready(target: Path) -> None:
    paths = _sqlite_paths(target)
    if not paths:
        return
    db, marker = paths
    if not db.is_file() or not db.stat().st_size:
        raise RuntimeError("База CRM не создана. Проверьте доступ к каталогу.")
    identity = _identity(db)
    if not identity:
        raise RuntimeError("Не найден журнал запуска CRM. Проверьте файл базы данных.")
    _mark(marker, identity)
    try:
        _mark(_program_marker(Path.cwd(), db), identity)
    except PermissionError:
        # В каталоге программы может быть запрещена запись. Обязательная
        # отметка уже создана рядом с выбранным файлом базы.
        return
