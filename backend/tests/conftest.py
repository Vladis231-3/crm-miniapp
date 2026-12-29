"""Настройки pytest. Изоляцию каталогов и подключений разделяем с unittest."""
from pathlib import Path

import pytest

from .isolation import TEST_DATA_DIR, isolated_test_environment


@pytest.fixture(scope="session")
def isolated_data_dir() -> Path:
    return TEST_DATA_DIR


@pytest.fixture(autouse=True)
def isolate_test():
    with isolated_test_environment():
        yield
