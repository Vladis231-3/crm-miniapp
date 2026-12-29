import importlib.util
import os
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path

import pytest


def test_build_cli_redirects_russian_output_as_utf8(tmp_path):
    script = Path(__file__).resolve().parents[2] / "desktop" / "build.py"
    result = subprocess.run(
        [sys.executable, str(script), "--help"],
        cwd=tmp_path,
        env={**os.environ, "PYTHONIOENCODING": "cp1252:strict"},
        capture_output=True,
        check=False,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8", errors="replace")
    assert "Собрать сервер" in result.stdout.decode("utf-8")


@pytest.fixture
def storage(tmp_path, monkeypatch):
    path = Path(__file__).resolve().parents[2] / "desktop" / "storage.py"
    spec = importlib.util.spec_from_file_location("desktop_storage", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    monkeypatch.chdir(tmp_path)
    for name in (
        "PERSISTENT_DATA_DIR", "PORTABLE_EXECUTABLE_DIR", "PORTABLE_EXECUTABLE_FILE",
        "ATMOSFERA_DESKTOP_ROOT", "DATABASE_URL", "BACKEND_DATABASE_URL", "POSTGRES_URL",
        "PYTHON_DOTENV_DISABLED",
    ):
        monkeypatch.delenv(name, raising=False)
    return module


def make_crm(db_file, initial_start="2030-01-03T08:00:00"):
    with closing(sqlite3.connect(db_file)) as db, db:
        db.execute("CREATE TABLE clients(id INTEGER, name TEXT)")
        db.execute("CREATE TABLE bookings(id INTEGER, client_id INTEGER)")
        db.execute("CREATE TABLE schema_migrations(version TEXT, applied_at TEXT)")
        db.execute("INSERT INTO schema_migrations VALUES('legacy-runtime-baseline-001', ?)", (initial_start,))
        db.execute("INSERT INTO clients VALUES(1, 'Тест')")
        db.execute("INSERT INTO bookings VALUES(2, 1)")
    return db_file.read_bytes()


def test_separate_unpackings_resolve_to_one_database_and_uploads(storage, tmp_path, monkeypatch):
    outer = tmp_path / "Программа CRM"
    outer.mkdir()
    with monkeypatch.context() as first:
        first.setenv("PORTABLE_EXECUTABLE_DIR", str(outer))
        path = storage.configure_storage(tmp_path / "extract-1")
        assert path == outer / "data"
        first_db = make_crm(path / "crm.sqlite3")
        (path / "uploads").mkdir()
        (path / "uploads" / "photo.jpg").write_bytes(b"photo")
        storage.mark_storage_ready(path)
    monkeypatch.delenv("PERSISTENT_DATA_DIR")
    monkeypatch.setenv("PORTABLE_EXECUTABLE_FILE", str(outer / "CRM.exe"))
    again = storage.configure_storage(tmp_path / "extract-2")
    assert again == path and Path.cwd() == outer
    assert (again / "crm.sqlite3").read_bytes() == first_db
    assert (again / "uploads" / "photo.jpg").read_bytes() == b"photo"


def test_rejects_missing_database_after_successful_install(storage, tmp_path):
    path = storage.configure_storage(tmp_path)
    (path / storage.MARKER).touch()
    with pytest.raises(RuntimeError, match="прежняя база"):
        storage.configure_storage(tmp_path)
    assert not (path / "crm.sqlite3").exists()


def test_explicit_folder_and_external_database_take_precedence(storage, tmp_path, monkeypatch):
    root = tmp_path / "root"
    root.mkdir()
    (root / ".env").write_text("PERSISTENT_DATA_DIR=local\n", encoding="utf-8")
    monkeypatch.setenv("ATMOSFERA_DESKTOP_ROOT", str(root))
    monkeypatch.setenv("DATABASE_URL", "sqlite:///nonstandard.sqlite3")
    path = storage.configure_storage(tmp_path / "app")
    assert path == root / "local"
    assert os.getenv("DATABASE_URL") == "sqlite:///nonstandard.sqlite3"
    assert not (path / "crm.sqlite3").exists()
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path / "external"))
    assert storage.configure_storage(tmp_path / "other") == tmp_path / "external"


def test_legacy_or_unwritable_paths_never_start_with_empty_database(storage, tmp_path, monkeypatch):
    root = tmp_path / "portable"
    root.mkdir()
    old = tmp_path / "old"
    (old / "data").mkdir(parents=True)
    (old / "data" / "crm.sqlite3").write_bytes(b"old")
    monkeypatch.setenv("PORTABLE_EXECUTABLE_DIR", str(root))
    with pytest.raises(RuntimeError, match="предыдущей версии"):
        storage.configure_storage(old)
    assert (old / "data" / "crm.sqlite3").read_bytes() == b"old"
    assert not (root / "data").exists()

    def denied(**_kwargs):
        raise PermissionError("test")

    monkeypatch.setattr(storage, "NamedTemporaryFile", denied)
    with pytest.raises(PermissionError):
        storage.configure_storage(tmp_path / "clean")
    assert not (root / "data" / "crm.sqlite3").exists()


@pytest.mark.parametrize("placeholder", [False, True])
def test_explicit_sqlite_missing_or_truncated_never_reinitialized(storage, tmp_path, monkeypatch, placeholder):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///private.sqlite3")
    path = storage.configure_storage(tmp_path)
    db = tmp_path / "private.sqlite3"
    original = make_crm(db)
    storage.mark_storage_ready(path)
    db.rename(tmp_path / "saved.sqlite3")
    if placeholder:
        db.touch()
    with pytest.raises(RuntimeError, match="прежняя база"):
        storage.configure_storage(tmp_path)
    assert db.exists() is placeholder
    assert (tmp_path / "saved.sqlite3").read_bytes() == original


def test_whole_database_directory_missing_after_first_run(storage, tmp_path, monkeypatch):
    folder = storage.configure_storage(tmp_path)
    original = make_crm(folder / "crm.sqlite3")
    storage.mark_storage_ready(folder)
    folder.rename(tmp_path / "saved")
    monkeypatch.delenv("PERSISTENT_DATA_DIR")
    with pytest.raises(RuntimeError, match="прежняя база"):
        storage.configure_storage(tmp_path)
    assert not folder.exists()
    assert (tmp_path / "saved" / "crm.sqlite3").read_bytes() == original


@pytest.mark.parametrize("suffix", ["-wal", "-shm", "-journal"])
def test_unpaired_sqlite_files_prevent_silent_recreation(storage, tmp_path, suffix):
    folder = tmp_path / "data"
    folder.mkdir()
    sidecar = folder / ("crm.sqlite3" + suffix)
    sidecar.write_bytes(b"uncommitted")
    with pytest.raises(RuntimeError, match="прежняя база"):
        storage.configure_storage(tmp_path)
    assert sidecar.read_bytes() == b"uncommitted"
    assert not (folder / "crm.sqlite3").exists()


def test_server_database_does_not_require_local_sqlite(storage, tmp_path, monkeypatch):
    monkeypatch.setenv("BACKEND_DATABASE_URL", "postgresql://test.invalid/crm")
    monkeypatch.setenv("DATABASE_URL", "sqlite:///private.sqlite3")
    folder = storage.configure_storage(tmp_path)
    storage.mark_storage_ready(folder)
    assert not (folder / storage.MARKER).exists()
    assert not (folder / "crm.sqlite3").exists()


@pytest.mark.parametrize("replacement", ["other", "empty", "wrong", "damaged"])
def test_different_nonempty_database_never_reinitialized(storage, tmp_path, replacement):
    folder = storage.configure_storage(tmp_path)
    db_file = folder / "crm.sqlite3"
    baseline = make_crm(db_file)
    storage.mark_storage_ready(folder)
    saved = folder / "safe.sqlite3"
    db_file.rename(saved)
    if replacement == "other":
        make_crm(db_file, "2031-02-03T01:02:03")
    elif replacement == "empty":
        with closing(sqlite3.connect(db_file)) as db:
            db.execute("VACUUM")
    elif replacement == "wrong":
        with closing(sqlite3.connect(db_file)) as db:
            db.execute("CREATE TABLE something_else(id INTEGER)")
    else:
        db_file.write_bytes(b"damaged")
    unrelated = db_file.read_bytes()
    assert unrelated
    with pytest.raises(RuntimeError, match="CRM"):
        storage.configure_storage(tmp_path)
    assert db_file.read_bytes() == unrelated and saved.read_bytes() == baseline
    db_file.rename(folder / "other.sqlite3")
    saved.rename(db_file)
    assert storage.configure_storage(tmp_path) == folder
    assert db_file.read_bytes() == baseline


def test_disappearing_external_directory_uses_program_marker(storage, tmp_path, monkeypatch):
    folder = tmp_path / "external"
    monkeypatch.setenv("PERSISTENT_DATA_DIR", str(folder))
    assert storage.configure_storage(tmp_path) == folder
    original = make_crm(folder / "crm.sqlite3")
    storage.mark_storage_ready(folder)
    folder.rename(tmp_path / "backup")
    with pytest.raises(RuntimeError, match="прежняя база"):
        storage.configure_storage(tmp_path)
    assert not folder.exists()
    assert (tmp_path / "backup" / "crm.sqlite3").read_bytes() == original
