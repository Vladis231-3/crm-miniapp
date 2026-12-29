"""Изоляция до импорта app.config. Поддерживает pytest и отдельные unittest."""
from __future__ import annotations

import os
import re
import socket
import sys
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
from unittest import TestCase
from unittest.mock import patch
from urllib import request
from urllib.parse import urlsplit
from uuid import uuid4

from sqlalchemy import event, make_url
from sqlalchemy.engine import Engine

# Параметры СУБД из окружения и backend/.env не должны участвовать даже в
# первом импорте app.config. TEST_POSTGRES_URL задаётся отдельно только для
# интеграционного теста, работающего в собственной схеме.
_test_data = TemporaryDirectory(prefix="atmosfera-tests-", ignore_cleanup_errors=True)
TEST_DATA_DIR = Path(_test_data.name).resolve()
for _name in (
    "BACKEND_DATABASE_URL", "DATABASE_URL", "POSTGRES_URL", "DATABASE_SSLMODE", "MIGRATION_DB",
    "VERCEL", "AMVERA", "TELEGRAM_BOT_TOKEN", "WEBAPP_URL", "CRON_SECRET",
    "GOOGLE_CALENDAR_CLIENT_SECRET", "GOOGLE_CALENDAR_CLIENT_ID",
    "PERMANENT_TELEGRAM_OWNERS", "CREATOR_TELEGRAM_IDS", "APP_SECRET",
    "GOOGLE_CALENDAR_TIMEZONE", "GOOGLE_CALENDAR_REDIRECT_URI", "APP_TIMEZONE",
    "VERCEL_ENV", "ENVIRONMENT", "CRM_DELAYED_JOBS", "TRAINING_WEBAPP_URL",
    "CRM_POLLING_HEARTBEAT", "CRM_POLLING_INSTANCE", "OWNER_EXPORT_FONT_PATH",
    "ALLOW_DATABASE_RESET", "ALLOW_INSECURE_CLIENT_AUTH", "ALLOW_DEMO_SEED_DATA",
    "TELEGRAM_DELIVERY_MODE", "TELEGRAM_INIT_DATA_FUTURE_SKEW_SECONDS",
    "TELEGRAM_INIT_DATA_MAX_AGE_SECONDS", "TELEGRAM_WEBHOOK_PATH",
    "AUTHZ_ENFORCE", "OUTBOX_GOOGLE_ENABLED", "OUTBOX_TG_ENABLED", "API_PORT",
    "API_HOST", "CORS_ORIGINS", "UPLOAD_MAX_BYTES", "UPLOADS_ENABLED",
):
    os.environ.pop(_name, None)
os.environ.update(
    APP_ENV="test",
    PERSISTENT_DATA_DIR=str(TEST_DATA_DIR),
    PYTHON_DOTENV_DISABLED="1",
    RUN_EMBEDDED_BOT="false",
    SYNC_TELEGRAM_WEBHOOK="false",
    ERROR_NOTIFY_ENABLED="false",
    DATABASE_URL=f"sqlite:///{TEST_DATA_DIR.as_posix()}/test.sqlite3",
)


@event.listens_for(Engine, "do_connect")
def restrict_test_databases(dialect, conn_rec, cargs, cparams):
    """Блокируем неожиданное подключение до первого обращения к драйверу."""
    if dialect.name == "sqlite":
        if cargs[0] == ":memory:":
            return
        path = Path(cargs[0]).resolve()
        if path.is_relative_to(TEST_DATA_DIR):
            return
        if path.parent.parent == Path(gettempdir()).resolve():
            if path.parent.name.startswith("mgr_") and re.fullmatch(r"m_[0-9a-f]{32}\.sqlite3", path.name):
                return
            if path.parent.name.startswith("seed_") and path.name == "seed.sqlite3":
                return
    elif dialect.name == "postgresql" and os.getenv("TEST_POSTGRES_URL"):
        expected = make_url(os.environ["TEST_POSTGRES_URL"]).set(drivername="postgresql+psycopg")
        args, params = dialect.create_connect_args(expected)
        if cargs == args and all(cparams.get(k) == v for k, v in params.items()):
            return
    raise RuntimeError("Тестам запрещено подключение к посторонней базе данных")


def _release_case_models() -> None:
    # Старые unittest загружают приложение заново для каждой временной базы.
    # Модели при сборе тестов и в общих фикстурах продолжают использоваться.
    database = sys.modules.get("app.database")
    if database is None or database.engine.dialect.name != "sqlite":
        return
    path = Path(database.engine.url.database or "")
    if path.parent != TEST_DATA_DIR or not re.fullmatch(r"test_suite_[0-9a-f]{32}\.sqlite3", path.name):
        return

    # engine.dispose() в tearDown закрывает соединения, но оставляет привязки ORM.
    database.engine.clear_compiled_cache()
    database.Base.registry.dispose()

    # Кеши FastAPI сохраняют обработчики вместе с модулями одноразовых приложений.
    # Сбрасываем только функции самого модуля проверки зависимостей, если они кешируются.
    dependencies = sys.modules.get("fastapi.dependencies.models")
    if dependencies:
        for predicate in vars(dependencies).values():
            clear = getattr(predicate, "cache_clear", None)
            if callable(clear) and getattr(predicate, "__module__", "") == dependencies.__name__:
                clear()


def reset_app_modules() -> None:
    _release_case_models()
    for name in list(sys.modules):
        if name in {"app", "backend.app", "bot"} or name.startswith(("app.", "backend.app.")):
            del sys.modules[name]


def branch_now() -> datetime:
    """Локальный день тестовой CRM (Europe/Moscow) при любом TZ машины."""
    return datetime.now(timezone(timedelta(hours=3)))


@contextmanager
def isolated_test_environment():
    """Возвращаем настройки перед следующим тестом даже при исключении в setUp."""
    original = request.urlopen

    def offline_telegram(url, *args, **kwargs):
        if urlsplit(getattr(url, "full_url", url)).hostname == "api.telegram.org":
            raise OSError("Mock Telegram before sending in tests")
        return original(url, *args, **kwargs)

    connect = socket.socket.connect

    def local_connect(sock, address):
        if isinstance(address, tuple) and address[0] not in {"localhost", "127.0.0.1", "::1"}:
            raise OSError("Mock external requests before sending in tests")
        return connect(sock, address)

    # unittest меняет словарь напрямую, вне контроля monkeypatch. Не оставляем
    # следующему приложению владельцев, токен бота и путь к уже удалённой базе.
    with (
        patch.dict(os.environ),
        patch.object(socket.socket, "connect", local_connect),
        patch.object(request, "urlopen", offline_telegram),
    ):
        yield


def new_database_path(case: TestCase) -> Path:
    if "PYTEST_CURRENT_TEST" not in os.environ:
        case.enterContext(isolated_test_environment())
    return TEST_DATA_DIR / f"test_suite_{uuid4().hex}.sqlite3"
