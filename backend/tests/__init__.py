"""Отключаем боевую конфигурацию до импорта моделей при запуске unittest."""

from .isolation import TEST_DATA_DIR

__all__ = ["TEST_DATA_DIR"]
