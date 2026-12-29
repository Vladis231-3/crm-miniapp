"""Run built forms against FastAPI and a disposable SQLite database, with no external requests.

After npm ci and npm run build in frontend, training/frontend, carwash and Showcase:
python audit/scripts/check_contact_flows.py [--engine chromium|firefox|webkit]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

from fastapi.testclient import TestClient
from playwright.sync_api import Browser, Page, Route, expect, sync_playwright
from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[2]
SITES = {
    "crm": ("frontend", "/about"),
    "training": ("training/frontend", "/about"),
    "carwash": ("carwash", "/"),
    "showcase": ("Showcase", "/"),
}
HOST = "https://crm.invalid"
PHONE = "+79990000001"


def fill_contact(page: Page, source: str) -> None:
    form = page.locator("form").filter(has=page.locator('input[type="tel"]'))
    form.locator('input[type="text"]').first.fill(f"Тест {source}")
    form.locator('input[type="tel"]').fill(PHONE)
    if source == "carwash":
        form.locator('input[type="email"]').fill("test@example.invalid")
        form.locator("select").select_option(index=1)
    if source == "showcase":
        form.locator('select[name="vehicle"]').select_option(index=1)
        form.get_by_placeholder("Select a Service", exact=False).click()
        form.locator('button[type="button"]').first.click()
        form.locator('input[type="date"]').fill("2030-01-15")
    if source in {"carwash", "showcase"}:
        form.locator("textarea").fill("Тестовая заявка")


def check_form(browser: Browser, client: TestClient, source: str) -> str:
    directory, initial_url = SITES[source]
    assets = (ROOT / directory / "dist").resolve()
    assert (assets / "index.html").is_file(), f"Build {directory} first"
    page = browser.new_page(viewport={"width": 390, "height": 844}, service_workers="block")
    page.set_default_timeout(12000)
    errors, requests, receipts, api_requests = [], [], [], []
    obsolete_background = "/static/uploads/old-background.jpg"
    attempted_background = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))

    def handle(route: Route) -> None:
        request = route.request
        url = urlsplit(request.url)
        path = unquote(url.path)
        if path.startswith("/api/"):
            api_requests.append(path)
            if (source == "training" or path == "/api/contact") and (
                "authorization" in request.headers or request.header_value("cookie")
            ):
                errors.append("Unexpected credentials on public form")
        if path == "/api/contact" and request.method == "OPTIONS":
            route.fulfill(status=204, headers={
                "access-control-allow-origin": HOST, "access-control-allow-methods": "POST",
                "access-control-allow-headers": request.headers.get("access-control-request-headers", "*"),
            })
        elif path == "/api/contact" and request.method == "POST":
            wire = request.post_data_buffer
            requests.append(json.loads(wire))
            response = client.post(path, content=wire, headers={"content-type": request.headers["content-type"]})
            assert response.status_code == 200, (source, response.status_code, response.text)
            receipts.append(response.json()["id"])
            # The first response is lost AFTER commit. A retry must reuse the receipt.
            route.fulfill(status=503 if len(receipts) == 1 else 200,
                          headers={"access-control-allow-origin": HOST},
                          json={"detail": "Temporary error"} if len(receipts) == 1 else response.json())
        elif source == "crm" and path == "/api/content" and request.method == "GET":
            content = client.get(path).json()
            content["hero"]["backgroundImage"] = obsolete_background
            content["hero"]["badgeText"] = "Проверка фотографии"
            content["works"] = []
            route.fulfill(json=content)
        elif source == "crm" and path == obsolete_background:
            # A missing legacy path may return the SPA document with HTTP 200.
            attempted_background.append(path)
            route.fulfill(status=200, content_type="text/html", body="<!doctype html>")
        elif path.startswith("/api/"):
            if request.method != "GET":
                errors.append(f"Unexpected write {path}")
            route.fulfill(status=404, json={})
        elif url.netloc == "crm.invalid":
            candidate = (assets / path.lstrip("/")).resolve()
            if path in {"/", "/about", "/help", "/works"}:
                candidate = assets / "index.html"
            if candidate.is_relative_to(assets) and candidate.is_file():
                route.fulfill(path=candidate)
            else:
                route.fulfill(status=404)
        else:
            route.abort()

    try:
        page.route("**/*", handle)
        page.context.add_cookies([{"name": "fixture", "value": "test", "url": HOST}])
        if source in {"crm", "training"}:
            page.add_init_script("window.Telegram = {WebApp: {initData: 'fixture-only'}}")
        page.goto(HOST + initial_url)
        fill_contact(page, source)
        button = page.locator('form button[type="submit"]').first
        ok = page.get_by_text("Заявка принята!" if source in {"crm", "training"} else "Request Received!", exact=True)
        button.click()
        expect(page.get_by_role("alert").filter(has_text="заявку" if source in {"crm", "training"} else "confirm")).to_be_visible()
        expect(ok).to_have_count(0)
        expect(page.locator('form input[type="tel"]').first).to_have_value(PHONE)
        button.click()
        expect(ok).to_be_visible()
        assert len(requests) == len(receipts) == 2 and requests[0] == requests[1]
        assert isinstance(requests[0], dict) and requests[0]["source"] == source
        assert requests[0]["clientRequestId"] and receipts[0] == receipts[1]
        if source == "crm":
            expect(page.get_by_text("Проверка фотографии", exact=True)).to_be_visible()
            page.wait_for_function("""() => {
                const img = document.querySelector('main picture img')
                return img?.complete && img.naturalWidth > 0 && img.src.endsWith('/hero-bg.jpg')
            }""")
            assert attempted_background, "The original studio photo was never requested"
            page.goto(HOST + "/works")
            page.locator("#gallery .group").first.click()
            page.wait_for_function("""() => {
                const images = document.querySelectorAll('#gallery img')
                const full = images[images.length - 1]
                return images.length === 7 && images[0].naturalWidth > 0 &&
                    full.naturalWidth > 0 && full.src === images[0].src &&
                    full.src.startsWith(location.origin + '/assets/')
            }""")
        if source == "training":
            api_requests.clear()
            for path in ("/help", "/about?help=1", "/"):
                page.goto(HOST + path)
                expect(page.get_by_text("ДЕМО без БД", exact=True)).to_be_visible()
            for role in ("Админ", "Мастер", "Владелец", "Клиент"):
                tab = page.locator("button[aria-pressed]").filter(has_text=role).first
                tab.click()
                expect(tab).to_have_attribute("aria-pressed", "true")
            assert not api_requests, f"Unexpected network requests in training mode: {api_requests}"
        assert not errors, (source, errors)
        print(f"{source} passed, same receipt after lost reply")
        return receipts[0]
    finally:
        page.close()


def run(engine_name: str, data: Path) -> None:
    for key in list(os.environ):
        if key.startswith(("TELEGRAM_", "GOOGLE_", "VERCEL", "WEBAPP_", "POSTGRES_", "PERMANENT_", "CREATOR_")):
            del os.environ[key]
    db_file = data / "contact.sqlite3"
    url = f"sqlite:///{db_file.as_posix()}"
    os.environ.update(
        PYTHON_DOTENV_DISABLED="1", BACKEND_DATABASE_URL=url, DATABASE_URL=url, APP_ENV="test",
        PERSISTENT_DATA_DIR=str(data), ALLOW_DEMO_SEED_DATA="false", SYNC_TELEGRAM_WEBHOOK="false",
        RUN_EMBEDDED_BOT="false", CRM_DELAYED_JOBS="false",
    )
    sys.path.insert(0, str(ROOT / "backend"))
    from app.database import SessionLocal, engine

    from app import main, models

    assert engine.dialect.name == "sqlite" and engine.url.database == db_file.as_posix()
    assert not main.settings.telegram_bot_token
    try:
        with TestClient(main.app) as client, sync_playwright() as pw:
            browser = getattr(pw, engine_name).launch(headless=True)
            try:
                receipts = {key: check_form(browser, client, key) for key in SITES}
            finally:
                browser.close()
        with SessionLocal() as db:
            rows = db.scalars(select(models.ContactRequest)).all()
            assert len(rows) == len(SITES) and {row.source: row.id for row in rows} == receipts
            for row in rows:
                assert row.name == f"Тест {row.source}" and row.phone == PHONE
                if row.source in {"carwash", "showcase"}:
                    assert row.service and "Тестовая заявка" in row.message
                if row.source == "carwash":
                    assert "test@example.invalid" in row.message
                if row.source == "showcase":
                    assert "2030-01-15" in row.message and "Vehicle: " in row.message
            notices = db.scalars(select(models.Notification).where(
                models.Notification.recipient_role == "owner",
                models.Notification.message.like("Новая заявка с сайта%"),
            )).all()
            assert len(notices) == len(rows)
        print(f"{engine_name} passed, {len(rows)} contacts and {len(notices)} notifications")
    finally:
        engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["chromium", "firefox", "webkit"], default="chromium")
    with tempfile.TemporaryDirectory(prefix="crm-contact-") as directory, patch.dict(os.environ):
        run(parser.parse_args().engine, Path(directory))
