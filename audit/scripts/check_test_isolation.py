"""Проверка изоляции до запуска набора. Все адреса и данные принадлежат пробной копии."""

from __future__ import annotations

import hashlib
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2] / "backend"
TEST = "test_topup_requires_active_deposit"

# Блок в дочернем процессе независим от проверяемых фикстур и действует
# даже при их поломке. Унаследованные URL в этом запуске всегда одноразовые.
DRIVER = f"""
from pathlib import Path
import os
import sys
def offline(event, args):
    if event == 'socket.connect' and isinstance(args[1], tuple) and args[1][0] not in ('127.0.0.1', '::1'):
        raise RuntimeError('No network during test isolation check')

sys.addaudithook(offline)
sys.path.insert(0, str(Path.cwd()))
from sqlalchemy import event, inspect
from sqlalchemy.orm import Mapper

clients = []

@event.listens_for(Mapper, 'mapper_configured')
def capture(mapper, model):
    if model.__module__ == 'app.models' and model.__name__ == 'Client':
        clients.append(model)

if sys.argv[1] == 'pytest':
    import pytest
    code = pytest.main(['tests/test_deposit.py::DepositTests::{TEST}', '-q', '--tb=short'])
    if code:
        sys.exit(code)
else:
    import unittest
    suite = unittest.defaultTestLoader.loadTestsFromName('tests.test_deposit.DepositTests.{TEST}')
    result = unittest.TextTestRunner().run(suite)
    if result.testsRun != 1 or result.skipped or not result.wasSuccessful():
        sys.exit(1)

if os.environ.get('APP_ENV') != 'test' or os.environ.get('TELEGRAM_BOT_TOKEN'):
    raise RuntimeError('Следующий тест унаследовал настройки предыдущего приложения')
if not clients:
    raise RuntimeError('Проверка изоляции не зарегистрировала модель клиента')
if any(inspect(model, raiseerr=False) is not None for model in clients):
    raise RuntimeError('После завершения теста остались активные ORM-модели его временной базы')
"""


def check(folder: Path) -> None:
    for source in (
        BACKEND / "bot.py", *(BACKEND / "app").rglob("*.py"),
        *(BACKEND / "tests" / name for name in ("__init__.py", "isolation.py", "test_deposit.py", "conftest.py")),
    ):
        dest = folder / source.relative_to(BACKEND)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, dest)
    data = folder / "data"
    data.mkdir()
    sentinel = data / "crm.sqlite3"
    other = data / "external.sqlite3"
    with closing(sqlite3.connect(sentinel)) as db, db:
        db.execute("CREATE TABLE history(note TEXT)")
        db.execute("INSERT INTO history VALUES ('Не изменять')")
    expected = hashlib.sha256(sentinel.read_bytes()).digest()
    (folder / ".env").write_text(
        f'BACKEND_DATABASE_URL="sqlite:///{sentinel.as_posix()}"\n'
        f'PERSISTENT_DATA_DIR="{data.as_posix()}"\n', encoding="utf-8",
    )
    env = {
        key: value for key, value in os.environ.items()
        if key.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "TMP", "TEMP", "LANG", "LD_LIBRARY_PATH"}
    }
    for runner in ("pytest", "unittest"):
        inherited = env.copy()
        if runner == "pytest":
            inherited.update(BACKEND_DATABASE_URL=f"sqlite:///{other.as_posix()}", PERSISTENT_DATA_DIR=str(data))
        subprocess.run(
            [sys.executable, "-B", "-I", "-X", "utf8", "-c", DRIVER, runner],
            cwd=folder, env=inherited, timeout=180, check=True,
        )
        if list(data.iterdir()) != [sentinel] or hashlib.sha256(sentinel.read_bytes()).digest() != expected:
            raise RuntimeError(f"{runner} коснулся посторонней базы или каталога данных")
        print(f"{runner} — рабочий каталог и контрольный файл не изменились, одноразовые модели освобождены", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="crm-test-isolation-") as work:
        check(Path(work).resolve())
