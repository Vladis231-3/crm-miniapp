from __future__ import annotations

import asyncio
import gzip

from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount
from starlette.testclient import TestClient

import bot
from app import main
from app.frontend_assets import FrontendAssets


def test_bot_db_content_is_html_escaped(monkeypatch) -> None:
    sent = {}
    monkeypatch.setattr(bot, "session_scope", lambda: _SessionContext({"works": [{"title": "<b>x</b>", "description": "a&b"}]}))
    monkeypatch.setattr(bot, "_send_text_message", lambda runtime, chat_id, text, **kwargs: sent.update(text=text, **kwargs))

    bot._send_works_message(object(), 1)

    assert "&lt;b&gt;x&lt;/b&gt;" in sent["text"]
    assert "a&amp;b" in sent["text"]
    assert sent["parse_mode"] == "HTML"


class _SessionContext:
    def __init__(self, value) -> None:
        self.value = value

    def __enter__(self):
        return _Db(self.value)

    def __exit__(self, *args):
        return False


class _Db:
    def __init__(self, value) -> None:
        self.value = value

    def get(self, model, key):
        return type("Row", (), {"value": self.value})()


def request(path: str = "/api/test", scheme: str = "http") -> Request:
    return Request({"type": "http", "method": "GET", "path": path, "headers": [], "scheme": scheme, "server": ("test", 80), "query_string": b""})


def test_global_security_headers_and_sensitive_no_store() -> None:
    response = asyncio.run(main.add_security_headers(request(), lambda req: _response()))

    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-XSS-Protection"] == "0"
    assert "telegram.org" in response.headers["Content-Security-Policy"]
    assert response.headers["Cache-Control"] == "no-store"
    assert "Strict-Transport-Security" not in response.headers


async def _response():
    return JSONResponse({"ok": True})


def asset_client(directory) -> TestClient:
    return TestClient(Starlette(routes=[Mount("/", app=FrontendAssets(directory=directory))]))


def test_frontend_asset_gzip_and_cache_validators(tmp_path) -> None:
    asset = tmp_path / "client-A1b2C3d4.js"
    source = b"export const items = [];" * 100
    compressed = gzip.compress(source)
    asset.write_bytes(source)
    (tmp_path / (asset.name + ".gz")).write_bytes(compressed)
    with asset_client(tmp_path) as client:
        url = "/" + asset.name
        response = client.get(url, headers={"Accept-Encoding": "br, gzip"})
        assert response.content == source
        assert response.headers["Content-Length"] == str(len(compressed))
        assert response.headers["Content-Type"] == "application/javascript; charset=utf-8"
        assert response.headers["Content-Encoding"] == "gzip"
        assert response.headers["Vary"] == "Accept-Encoding"
        assert "immutable" in response.headers["Cache-Control"]

        head = client.head(url, headers={"Accept-Encoding": "gzip"})
        assert head.headers["Content-Length"] == str(len(compressed))
        etag = response.headers["ETag"]
        assert client.get(url, headers={"Accept-Encoding": "gzip", "If-None-Match": etag}).status_code == 304
        for encoding in ["identity", "gzip;q=0, *;q=1", "identity;q=1, gzip;q=0.5"]:
            plain = client.get(url, headers={"Accept-Encoding": encoding, "If-None-Match": etag})
            assert plain.status_code == 200
            assert plain.content == source
            assert "Content-Encoding" not in plain.headers
        part = client.get(url, headers={"Range": "bytes=1-5", "Accept-Encoding": "gzip"})
        assert part.status_code == 206
        assert part.content == source[1:6]


def test_frontend_assets_support_builds_without_gzip(tmp_path) -> None:
    (tmp_path / "preview.css").write_text("body {}", encoding="ascii")
    with asset_client(tmp_path) as client:
        plain = client.get("/preview.css", headers={"Accept-Encoding": "gzip"})
        assert plain.text == "body {}"
        assert "Content-Encoding" not in plain.headers
        assert "immutable" not in plain.headers.get("Cache-Control", "")


def test_upload_cache_policy_is_not_overwritten() -> None:
    async def immutable():
        return JSONResponse({"ok": True}, headers={"Cache-Control": "public, max-age=31536000, immutable"})

    response = asyncio.run(main.add_security_headers(request("/api/uploads/file.png"), lambda req: immutable()))
    assert response.headers["Cache-Control"] == "public, max-age=31536000, immutable"


def test_ascii_json_response_keeps_cyrillic_ascii_only() -> None:
    # Регресс против кракозябр: все JSON API (включая 422) обязаны быть чистым ASCII (\uXXXX).
    response = main.AsciiJSONResponse(status_code=422, content={"detail": "Ошибка: неверное значение ₽"})
    raw = response.render({"detail": "Ошибка: неверное значение ₽"})
    assert all(b < 0x80 for b in raw), "JSON body must be pure ASCII"
    import json as _json

    assert _json.loads(raw.decode("ascii"))["detail"] == "Ошибка: неверное значение ₽"


def test_validation_error_handler_returns_ascii_json() -> None:
    from fastapi.exceptions import RequestValidationError

    errors = [
        {
            "loc": ("body", "name"),
            "msg": "String should have at least 2 characters",
            "type": "string_too_short",
            "input": "Я",
        }
    ]
    response = asyncio.run(main._validation_error_handler(request("/api/test"), RequestValidationError(errors)))
    assert isinstance(response, main.AsciiJSONResponse)
