"""Тестовые сообщения не должны покидать процесс даже без WEBAPP_URL."""

from urllib import request
from urllib.parse import urlsplit

import pytest


@pytest.fixture(autouse=True)
def block_live_telegram(monkeypatch):
    original = request.urlopen

    def offline_telegram(url, *args, **kwargs):
        if urlsplit(getattr(url, "full_url", url)).hostname == "api.telegram.org":
            raise OSError("Mock Telegram before sending in tests")
        return original(url, *args, **kwargs)

    monkeypatch.setattr(request, "urlopen", offline_telegram)
