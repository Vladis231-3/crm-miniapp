"""Переносы старых настроек и разовые команды проверяются на отдельных файлах."""
from __future__ import annotations

import json
import os
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[1]


def environment():
    return {key: os.environ[key] for key in ("SystemRoot", "SYSTEMROOT", "PATH", "TEMP", "TMP", "WINDIR")
            if key in os.environ}


def settings(tmp_path, dotenv, *, cwd=None, expected=0, **extra):
    backend = tmp_path / "backend"
    app = backend / "app"
    app.mkdir(exist_ok=True, parents=True)
    (app / "__init__.py").touch()
    shutil.copyfile(BACKEND / "app" / "config.py", app / "config.py")
    (backend / ".env").write_text(dotenv, encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-X", "utf8", "-c", """
import json, os, sys
sys.path.insert(0, sys.argv[1])
from app.config import get_settings, PERSISTENT_DATA_DIR
print(json.dumps([str(PERSISTENT_DATA_DIR), get_settings().database_url, os.getenv('PERSISTENT_DATA_DIR')]))
""", str(backend)],
        cwd=cwd or tmp_path, env=environment() | extra, capture_output=True,
        encoding="utf-8", timeout=30, check=False,
    )
    assert result.returncode == expected, result.stderr
    if expected:
        return result.stderr
    folder, url, child = json.loads(result.stdout)
    return Path(folder), url, child, result.stderr


def make_db(path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE clients(id TEXT PRIMARY KEY, name TEXT)")
        db.execute("INSERT INTO clients VALUES ('example', 'История')")
    return path.read_bytes()


def test_storage_dotenv_uses_same_location_from_root_and_backend(tmp_path):
    target = tmp_path / "backend" / "данные"
    config = "PERSISTENT_DATA_DIR=данные\n"
    expected = (target, f"sqlite:///{target.as_posix()}/crm.sqlite3", str(target), "")
    assert settings(tmp_path, config) == expected
    assert settings(tmp_path, config, cwd=tmp_path / "backend") == expected
    assert not (tmp_path / "данные").exists()
    assert not (tmp_path / "backend" / "data").exists()


def test_storage_keeps_old_installation_and_refuses_ambiguous_choice(tmp_path):
    old = tmp_path / "backend" / "data"
    target = tmp_path / "новый каталог"
    original = make_db(old / "crm.sqlite3")
    config = f'PERSISTENT_DATA_DIR="{target.as_posix()}"\n'
    folder, url, child, warning = settings(tmp_path, config)
    assert (folder, child) == (old, str(old))
    assert "прежний каталог" in warning
    assert url == f"sqlite:///{old.as_posix()}/crm.sqlite3"
    assert not target.exists()
    other = make_db(target / "crm.sqlite3")
    assert "Сверьте копии" in settings(tmp_path, config, expected=1)
    assert settings(tmp_path, config, PERSISTENT_DATA_DIR=str(target))[0] == target
    assert (old / "crm.sqlite3").read_bytes() == original
    assert (target / "crm.sqlite3").read_bytes() == other


def test_storage_priority_for_explicit_database_and_uploads(tmp_path):
    old = tmp_path / "backend" / "data"
    target = tmp_path / "backend" / "configured"
    original = make_db(old / "crm.sqlite3")
    config = "PERSISTENT_DATA_DIR=configured\nDATABASE_URL=sqlite:///external.sqlite3\n"
    assert settings(tmp_path, config)[:2] == (target, "sqlite:///external.sqlite3")
    assert settings(tmp_path, config, BACKEND_DATABASE_URL="sqlite:///explicit.db")[1] == "sqlite:///explicit.db"
    uploads = old / "uploads"
    uploads.mkdir()
    (uploads / "test.bin").write_bytes(b"sample")
    assert settings(tmp_path, config)[:2] == (old, "sqlite:///external.sqlite3")
    assert (uploads / "test.bin").read_bytes() == b"sample"
    assert (old / "crm.sqlite3").read_bytes() == original
    assert not (tmp_path / "external.sqlite3").exists()


def legacy_command(folder, name, database=None):
    cmd = [sys.executable, "-B", "-X", "utf8", str(folder / "backend" / "migrations" / f"{name}.py")]
    env = environment() | {"PYTHON_DOTENV_DISABLED": "1"}
    if database:
        env["MIGRATION_DB"] = str(database)
    return subprocess.run(
        cmd, cwd=folder, env=env, encoding="utf-8", capture_output=True, timeout=30, check=False,
    )


@pytest.fixture
def legacy_commands(tmp_path):
    backend = tmp_path / "backend"
    shutil.copytree(BACKEND / "migrations", backend / "migrations", ignore=shutil.ignore_patterns("__pycache__"))
    audit = tmp_path / "audit" / "scripts"
    audit.mkdir(parents=True)
    shutil.copyfile(BACKEND.parent / "audit/scripts/backup_sqlite.py", audit / "backup_sqlite.py")
    source = backend / "data" / "копия для переноса.sqlite3"
    make_db(source)
    with closing(sqlite3.connect(source)) as db, db:
        db.execute("CREATE TABLE staff_users(id TEXT PRIMARY KEY)")
        db.execute("CREATE TABLE bookings(id TEXT PRIMARY KEY, services TEXT)")
        db.execute("""CREATE TABLE booking_additional_services(
            id TEXT PRIMARY KEY, booking_id TEXT REFERENCES bookings(id), service_id TEXT, name TEXT, price INTEGER,
            duration INTEGER, status TEXT, created_at TEXT, price_mode TEXT NOT NULL, is_outsource INTEGER NOT NULL
        )""")
        item = {"serviceId": "s1", "name": "Коврик", "price": 105, "duration": 30}
        db.execute("INSERT INTO bookings VALUES ('1',?)", (json.dumps([item, item]),))
    return source


@pytest.mark.parametrize("name", ["sync_client_schema", "add_referral_source", "migrate_additional_services"])
def test_old_commands_only_open_explicit_existing_file(tmp_path, name, legacy_commands):
    source = legacy_commands
    other = source.with_name("other.sqlite3")
    untouched = make_db(other)
    before = source.read_bytes()
    no_path = legacy_command(tmp_path, name)
    assert no_path.returncode != 0 and "MIGRATION_DB" in no_path.stderr
    missing = source.with_name("missing.sqlite3")
    assert legacy_command(tmp_path, name, missing).returncode != 0
    assert not missing.exists() and source.read_bytes() == before
    for _ in range(2):
        result = legacy_command(tmp_path, name, source)
        assert result.returncode == 0, result.stderr
    assert other.read_bytes() == untouched
    with closing(sqlite3.connect(source)) as db:
        assert db.execute("SELECT id, name FROM clients").fetchall() == [("example", "История")]
        if name != "migrate_additional_services":
            assert db.execute("SELECT referral_source FROM clients").fetchone() == ("",)
            return
        assert db.execute("SELECT services FROM bookings").fetchone() == ("[]",)
        current = db.execute(
            "SELECT service_id, name, price, duration, price_mode, is_outsource FROM booking_additional_services"
        ).fetchall()
        assert current == [("s1", "Коврик", 105, 30, "add", 0)] * 2
    copies = list(source.parent.glob("*.before-services-*.sqlite3"))
    assert len(copies) == 1
    with closing(sqlite3.connect(copies[0])) as db:
        assert len(json.loads(db.execute("SELECT services FROM bookings").fetchone()[0])) == 2
        assert not db.execute("SELECT * FROM booking_additional_services").fetchall()


def test_old_command_rolls_back_first_booking_if_second_fails(tmp_path, legacy_commands):
    source = legacy_commands
    with closing(sqlite3.connect(source)) as db, db:
        db.execute("INSERT INTO bookings VALUES ('2',?)", (json.dumps([{"name": "Салон", "price": 14.5}]),))
        before = db.execute("SELECT id, services FROM bookings ORDER BY id").fetchall()
    result = legacy_command(tmp_path, "migrate_additional_services", source)
    assert result.returncode and "целыми" in result.stderr
    with closing(sqlite3.connect(source)) as db:
        assert db.execute("SELECT id, services FROM bookings ORDER BY id").fetchall() == before
        assert not db.execute("SELECT * FROM booking_additional_services").fetchall()
        assert db.execute("PRAGMA quick_check").fetchone() == ("ok",)
