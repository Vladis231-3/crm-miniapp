"""Локальная проверка браузерных сценариев без подключения к реальным системам.

Запустить из корня проекта после npm run build в frontend.
Нужны зависимости backend, httpx2, Playwright и установленный браузер.
Доступны --engine=chromium (по умолчанию), --engine=webkit и --engine=firefox.
Применяется изолированная база. Авторизация и согласие подменены. Внешние
ресурсы и обращения к интеграциям блокируются. Время в браузере фиксировано.
Ключ --booking-matrix проверяет отдельно 32 варианта формы администратора.
Необязательный ключ --screenshots сохраняет снимки в новой папке рядом со скриптом.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def run_isolated(repo: Path) -> int:
    backend = repo / "backend"
    if not (backend / "app" / "main.py").is_file():
        raise SystemExit("Запустите из корня concept1.0")
    dist = (repo / "frontend" / "dist").resolve()
    if not (dist / "index.html").is_file():
        raise SystemExit("Сначала выполните npm run build из frontend")
    with tempfile.TemporaryDirectory(prefix="atmosfera-check-") as work:
        root = Path(work)
        for src in [backend / "bot.py", *(backend / "app").rglob("*.py")]:
            dest = root / src.relative_to(backend)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dest)
        shutil.copyfile(repo / "vercel.json", root / "vercel.json")
        # Никакие пользовательские пути к БД и настройки приложения не наследуются.
        env = {
            k: v
            for k, v in os.environ.items()
            if k.upper() in {"PATH", "SYSTEMROOT", "WINDIR", "TMP", "TEMP", "LANG", "LC_ALL"}
        }
        env.update(
            {
                "APP_ENV": "test",
                "APP_TIMEZONE": "Europe/Moscow",
                "PYTHON_DOTENV_DISABLED": "1",
                "PERSISTENT_DATA_DIR": str(root),
                "BACKEND_DATABASE_URL": "sqlite:///" + (root / "scratch.sqlite3").as_posix(),
                "ALLOW_DEMO_SEED_DATA": "true",
                "RUN_EMBEDDED_BOT": "false",
                "SYNC_TELEGRAM_WEBHOOK": "false",
            }
        )
        env["UI_PATH"] = str(dist)
        engine = next(
            (x.partition("=")[2] for x in sys.argv[1:] if x.startswith("--engine=")), "chromium"
        )
        if engine not in {"chromium", "webkit", "firefox"}:
            raise SystemExit("Выберите --engine=chromium, --engine=webkit или --engine=firefox")
        env["AUDIT_ENGINE"] = engine
        if "--booking-matrix" in sys.argv:
            env["CHECK_BOOKING_MATRIX"] = "1"
        for key in ["LOCALAPPDATA", "USERPROFILE", "APPDATA", "PLAYWRIGHT_BROWSERS_PATH", "HOME"]:
            if key in os.environ:
                env[key] = os.environ[key]
        if "--screenshots" in sys.argv:
            env["SHOTS"] = str(
                Path(tempfile.mkdtemp(prefix="screens-", dir=Path(__file__).resolve().parent))
            )
            print("Снимки", env["SHOTS"], flush=True)
        return subprocess.run(
            [
                sys.executable,
                "-u",
                "-I",
                "-B",
                "-X",
                "utf8",
                str(Path(__file__).resolve()),
                "--sandbox",
            ],
            cwd=work,
            env=env,
            check=False,
        ).returncode


def check() -> int:
    root = Path.cwd()
    db_path = root / "scratch.sqlite3"
    if not (
        root.name.startswith("atmosfera-check-")
        and root.parent == Path(tempfile.gettempdir()).resolve()
        and os.environ.get("BACKEND_DATABASE_URL") == "sqlite:///" + db_path.as_posix()
        and not db_path.exists()
    ):
        raise SystemExit("Нужен новый временный каталог")
    sys.path.insert(0, str(root))

    def offline(event, args):
        if (
            event == "socket.connect"
            and isinstance(args[1], tuple)
            and args[1][0] not in ("127.0.0.1", "::1")
        ):
            raise OSError("Внешние подключения выключены")

    sys.addaudithook(offline)
    import logging

    from app.database import SessionLocal, engine
    from fastapi.testclient import TestClient
    from sqlalchemy import select

    from app import main
    from app import models as m

    if engine.dialect.name != "sqlite" or Path(engine.url.database).resolve() != db_path:
        raise SystemExit("Отказ от работы вне тестовой базы")
    logging.disable(logging.CRITICAL)
    from datetime import UTC, datetime

    main._business_now = lambda: datetime(2030, 1, 14, 3, 0, tzinfo=UTC).astimezone(main._business_tz())
    main.on_startup()

    import mimetypes
    from urllib.parse import urlsplit

    from playwright.sync_api import sync_playwright

    static = Path(os.environ["UI_PATH"]).resolve()
    shots = os.environ.get("SHOTS")
    role = "owner"
    role_ids = {
        "owner": "owner-1",
        "admin": "admin-1",
        "client": "a",
        "worker": "w1",
        "accountant": "acc1",
    }
    api = TestClient(main.app, raise_server_exceptions=False)
    with SessionLocal() as db:
        for cid, name, phone in (
            ("a", "Абонент Первый", "+79990000001"),
            ("b", "Абонент Второй", "+79990000002"),
        ):
            db.add(
                m.Client(
                    id=cid,
                    name=name,
                    phone=phone,
                    car="Audi",
                    plate="",
                    deposit_active=True,
                    deposit_monthly=4000,
                    deposit_plan="fee",
                )
            )
        db.add(
            m.StaffUser(
                id="acc1", role="accountant", login="acc", name="Бухгалтер", password_hash="test"
            )
        )
        db.add(
            m.Income(
                id="inc10",
                source="Десятого",
                amount=505,
                date="10.01.2030",
                created_by_id="owner-1",
            )
        )
        db.add(
            m.Income(
                id="inc14",
                source="Четырнадцатого",
                amount=700,
                date="14.01.2030",
                created_by_id="owner-1",
            )
        )
        db.commit()

    def identity():
        return {"role": role, "actorId": role_ids[role], "displayName": "Тест", "sessionId": ""}

    main.app.dependency_overrides[main._require_session] = identity
    for cid, amount in [("a", 4000), ("b", 7500)]:
        api.post(
            f"/api/owner/deposits/{cid}/topup", json={"clientId": cid, "amount": amount, "date": "20.12.2029"}
        ).raise_for_status()

    results = []
    observed: set[str] = set()
    required = {
        "contact_payload", "stock_503", "stock_retry", "stock_lost_reply", "late_archive", "late_flow",
        "deposit_export_all", "deposit_export_one",
        "late_history_totals", "late_history_booking", "history_edit_and_reset",
        "home_owner", "deposit_stale", "draft_after_503", "double_topup", "topup_lost_reply",
        "topup_two_tabs", "topup_new_intent", "unavailable_after_503", "home_client",
        "client_time_on_retry", "client_cancel", "home_admin", "admin_notification_retry", "completed_no_phone",
        "home_worker", "worker_preview", "home_accountant", "accountant_ledger", "deposit_boundary",
        "directory_paging", "archive_503_owner", "archive_history_owner", "archive_503_admin", "archive_history_admin",
    }

    matrix = {}
    if os.environ.get("CHECK_BOOKING_MATRIX"):
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import booking_matrix

        matrix = booking_matrix.cases()
        required = {f"booking_{index}" for index in range(1, 33)}

    def record(case, ok, **data):
        observed.add(case)
        results.append(bool(ok))
        print("PASS" if ok else "FAIL", case, json.dumps(data, ensure_ascii=False), flush=True)

    def visit(browser, tag, index=0):
        nonlocal role
        role = {
            "contact": "guest",
            "completed": "admin",
            "matrix": "admin",
            "history": "owner",
            "exports": "owner",
            "archive": "owner",
            "stock": "owner",
            "flow": "owner",
            "availability": "client",
            "boundary": "owner",
            "directory": "owner",
            "directory_admin": "admin",
        }.get(tag, tag)
        if role == "guest":
            main.app.dependency_overrides.pop(main._require_session, None)
        else:
            main.app.dependency_overrides[main._require_session] = identity
        if tag == "worker":
            role = "owner"
            # Для проверки карточки мастера отдельный заказ на заведомо известную сумму.
            stock = api.post(
                "/api/stock-items",
                json={
                    "name": "Материал заказа",
                    "qty": 10,
                    "unit": "шт",
                    "unitPrice": 100,
                    "category": "Химия",
                },
            )
            stock.raise_for_status()
            itemid = stock.json()["id"]
            work = api.post(
                "/api/bookings",
                json={
                    "clientId": "b",
                    "clientName": "Абонент Второй",
                    "clientPhone": "+79990000002",
                    "service": "Мойка базовая",
                    "serviceId": "s1",
                    "date": "14.01.2030",
                    "time": "17:00",
                    "duration": 30,
                    "price": 1000,
                    "status": "scheduled",
                    "box": "Бокс 1",
                    "paymentType": "cash",
                    "car": "Audi",
                    "workers": [{"workerId": "w1", "workerName": "Мастер", "percent": 30}],
                    "materials": [
                        {
                            "id": "bm-w1",
                            "stockItemId": itemid,
                            "name": "Материал заказа",
                            "qty": 2,
                            "unit": "шт",
                            "unitPrice": 100,
                        }
                    ],
                },
            )
            work.raise_for_status()
            worker_bid = work.json()["id"]
            role = "worker"
        if tag == "exports":
            with SessionLocal.begin() as db:
                for owner in main._all_active_owners(db):
                    owner.telegram_chat_id = "123456" if owner.id == "owner-1" else ""
            attempted = []

            def fail_delivery(chat, **fields):
                assert fields["content"].startswith(b"PK")
                attempted.append(chat)
                raise OSError("Искусственный сбой Telegram")

            main.send_telegram_document = fail_delivery
        if tag == "history":
            def make_split_record(name, day):
                result = api.post("/api/bookings", json={
                    "clientId": "", "clientPhone": "", "clientName": name, "service": "Мойка базовая", "serviceId": "s1",
                    "date": day, "time": "", "duration": 30, "price": 1000, "box": "",
                    "paymentType": "cash", "paymentSettled": True, "status": "completed", "car": "Audi",
                })
                assert result.status_code == 200, result.text
                return f"/api/owner/bookings/{result.json()['id']}/money-split"

            split_first = make_split_record("Первая сверка", "14.01.2030")
            split_second = make_split_record("Вторая сверка", "10.01.2030")
        if tag == "directory":
            with SessionLocal.begin() as db:
                for i in range(510):
                    db.add(m.Client(id=f"dir-{i}", name=f"Справочник {i}", phone=f"+7999001{i:04d}"))
        context = browser.new_context(
            viewport={"width": 375, "height": 812},
            locale="ru-RU",
            timezone_id=("UTC" if tag == "boundary" else "Europe/Moscow"),
            service_workers="block",
        )
        page = context.new_page()
        page.set_default_timeout(12000)
        trace = []
        special = {}
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:120]))

        def picture(label):
            if shots:
                page.screenshot(
                    path=str(Path(shots) / (label + ".png")), animations="disabled", timeout=6000
                )

        def body():
            return " ".join(page.locator("body").inner_text().split())

        def btn(label, index=0):
            page.get_by_role("button", name=label, exact=True).nth(index).click(timeout=4000)

        def reply(route, response):
            route.fulfill(
                status=response.status_code,
                content_type=response.headers.get("content-type", "application/json"),
                body=response.content,
            )

        def route(r):
            u = urlsplit(r.request.url)
            if u.hostname != "local.test":
                r.abort()
                return
            if u.path.startswith("/api/"):
                path = u.path + ("?" + u.query if u.query else "")
                req = r.request
                if u.path == "/api/auth/consent/check" and role in role_ids:
                    return r.fulfill(json={"consented": True})
                if special.get("force_fail") == u.path:
                    trace.append([req.method, u.path, 503, "forced"])
                    return r.fulfill(status=503, json={"detail": "Тестовый сбой"})
                response = api.request(
                    req.method,
                    path,
                    content=req.post_data_buffer,
                    headers={"Content-Type": req.headers.get("content-type", "application/json")},
                )
                fields = type(req.post_data_json).__name__ if req.post_data else ""
                trace.append([req.method, u.path, response.status_code, fields])
                if u.path == "/api/bookings" and req.method == "POST":
                    obj = req.post_data_json
                    ans = response.json()
                    if index:
                        special.setdefault("transactions", []).append((obj, ans))
                    saved = special.setdefault("saved", [])
                    if saved:
                        special["same_key"] = special["first_key"] == obj.get("clientRequestId")
                    else:
                        special["first_key"] = obj.get("clientRequestId")
                    saved.append(
                        {
                            "requested": obj.get("time"),
                            "sent_status": obj.get("status"),
                            "code": response.status_code,
                            "returned": ans.get("time"),
                            "status": ans.get("status"),
                        }
                    )
                    if special.pop("lose_first", False):
                        return r.fulfill(
                            status=503, json={"detail": "Тестовый сбой после сохранения"}
                        )
                if (
                    u.path in ("/api/owner/archive", "/api/owner/money-flow", "/api/owner/bookings-history/totals")
                    and "date_from=01.01.2030" in u.query
                    and not special.get("held_month")
                ):
                    special["held_month"] = True
                    special["waiting"] = (r, response)
                    return
                if special.get("lose_after_commit") == u.path and response.status_code == 200:
                    special.pop("lose_after_commit")
                    return r.fulfill(status=503, json={"detail": "Ответ после сохранения утрачен"})
                if special.get("hold_two") == u.path:
                    special.setdefault("pending", []).append((r, response))
                    return
                if special.get("hold") == u.path:
                    special["waiting"] = (r, response)
                    return
                reply(r, response)
                return
            resource = (static / u.path.lstrip("/")).resolve()
            if static not in resource.parents or not resource.is_file():
                resource = static / "index.html"
            r.fulfill(
                path=resource,
                content_type={
                    ".js": "application/javascript",
                    ".css": "text/css",
                    ".html": "text/html; charset=utf-8",
                }.get(resource.suffix, mimetypes.guess_type(str(resource))[0]),
            )

        page.route("**/*", route)
        try:
            page.clock.set_fixed_time(
                "2029-12-31T22:10:00Z" if tag == "boundary" else "2030-01-14T06:00:00Z"
            )
            page.goto(
                "https://local.test" + ("/about" if tag == "contact" else "/"),
                wait_until="domcontentloaded",
            )
            page.wait_for_selector("#root > *")
            page.wait_for_timeout(650)
            if index:
                expected, accepted = booking_matrix.fill_booking(page, index, matrix[index])
                result = booking_matrix.verify_booking(
                    api, SessionLocal, m, special.get("transactions", []), expected, accepted,
                )
                if result:
                    booking_id, worker_id = result
                    role = "worker"
                    role_ids["worker"] = worker_id
                    detail = api.get(f"/api/worker/bookings/{booking_id}/earnings").json()
                    assert detail["estimated"] == (expected["status"] != "completed")
                    assert detail["total"] == 300
                record(f"booking_{index}", not errors, draft=matrix[index], accepted=accepted)
                return
            if tag in role_ids:
                overflow = page.evaluate("document.documentElement.scrollWidth-window.innerWidth")
                record(
                    "home_" + tag,
                    bool(body())
                    and overflow <= 0
                    and not errors
                    and any(t[1] == "/api/auth/session" and t[2] == 200 for t in trace),
                    overflow=overflow,
                    errors=errors,
                )

            if tag == "stock":
                page.get_by_text("Склад", exact=True).first.click()
                page.wait_for_timeout(450)
                btn("Добавить товар")
                page.get_by_placeholder("Автошампунь...").fill("Шампунь-тест")
                page.locator('input[inputmode="decimal"]').nth(0).fill("5")
                page.locator('input[inputmode="decimal"]').nth(1).fill("130")
                special["force_fail"] = "/api/stock-items"
                btn("Добавить на склад")
                page.wait_for_timeout(520)
                picture("stock-error")
                success = "добавлен на склад" in body()
                form = page.get_by_placeholder("Автошампунь...")
                draft = (
                    form.count() > 0
                    and form.first.is_visible()
                    and form.first.input_value() == "Шампунь-тест"
                )
                attempts = [t for t in trace if t[1] == "/api/stock-items"]
                with SessionLocal() as db:
                    stored = (
                        db.scalar(select(m.StockItem).where(m.StockItem.name == "Шампунь-тест"))
                        is not None
                    )
                record(
                    "stock_503",
                    bool(attempts) and not success and draft and not stored,
                    attempts=attempts,
                    success=success,
                    kept_form=draft,
                    stored=stored,
                )

                special.clear()
                special["lose_after_commit"] = "/api/stock-items"
                btn("Добавить на склад")
                page.get_by_placeholder("Автошампунь...").first.wait_for(state="hidden")
                page.wait_for_timeout(500)
                with SessionLocal() as db:
                    items = db.scalars(select(m.StockItem).where(m.StockItem.name == "Шампунь-тест")).all()
                    record("stock_retry", len(items) == 1 and items[0].qty == 5
                           and items[0].unit_price == 130, count=len(items))
                lookups = [t for t in trace if t[:3] == ["POST", "/api/stock-items/lookup", 200]]
                writes = [t for t in trace if t[:3] == ["POST", "/api/stock-items", 200]]
                record("stock_lost_reply", len(writes) == len(lookups) == 1 and not errors,
                       lookups=len(lookups), writes=len(writes), errors=errors)

            if tag == "exports":
                page.locator("button[aria-label='Настройки']").first.click()
                page.get_by_text("Депозит", exact=True).first.click()
                for single in (False, True):
                    if single:
                        page.get_by_text("Абонент Второй", exact=True).first.click()
                    name = "Excel по выбранному депозиту" if single else "Excel по всем депозитам"
                    path = "/api/owner/deposits/" + ("b/export.xlsx" if single else "export-all.xlsx")
                    button = page.get_by_role("button", name=name, exact=True).first
                    attempted.clear()
                    special["hold"] = path + "/telegram"
                    with page.expect_request(lambda req, target=path: urlsplit(req.url).path == target + "/telegram"):
                        button.click()
                    for _ in range(50):
                        if special.get("waiting"):
                            break
                        page.wait_for_timeout(100)
                    assert button.is_disabled()
                    button.evaluate("button => button.click()")
                    special.pop("hold")
                    reply(*special.pop("waiting"))
                    alert = page.get_by_role("alert").filter(has_text="Файл не отправлен").first
                    alert.wait_for()
                    message = alert.inner_text()
                    writes = [code for method, url, code, _ in trace if method == "POST" and url == path + "/telegram"]
                    downloads = [code for method, url, code, _ in trace if method == "GET" and url == path]
                    record("deposit_export_one" if single else "deposit_export_all",
                           writes == downloads == [200] and attempted == ["123456"] and "скачан" in message
                           and "и отправлен" not in message and not errors, writes=writes, downloads=downloads,
                           message=message)
                return

            if tag == "history":
                page.locator("button[aria-label='Настройки']").first.click()
                page.get_by_text("История записей", exact=True).first.click()
                first = page.get_by_role("button").filter(has_text="Первая сверка").first
                second = page.get_by_role("button").filter(has_text="Вторая сверка").first
                first.wait_for()
                btn("День")
                first.wait_for()
                totals = page.get_by_text("Копилка · итог за период", exact=False).first.locator("..")
                totals.wait_for()
                old_totals = special.pop("waiting")
                before = totals.inner_text()
                reply(*old_totals)
                page.wait_for_timeout(450)
                record("late_history_totals", before == totals.inner_text() and "₽" in before,
                       day=before, after=totals.inner_text())
                special["hold"] = split_first
                first.click()
                page.get_by_text("История записей", exact=True).first.wait_for(state="hidden")
                page.wait_for_timeout(350)
                btn("Назад")
                special.pop("hold")
                assert special["waiting"][0].request.url.endswith(split_first)
                btn("Месяц")
                second.click()
                page.get_by_text("Вторая сверка", exact=True).first.wait_for()
                page.get_by_text("Распределение денег", exact=True).first.wait_for()
                reply(*special.pop("waiting"))
                page.wait_for_timeout(400)
                still_second = page.get_by_text("Вторая сверка", exact=True).first.is_visible()
                record("late_history_booking", still_second, shown=body()[:165])
                picture("history-detail")
                if not still_second:
                    return
                piggy = page.get_by_label("Вклад в копилку", exact=True).first
                initial = int(piggy.input_value())
                piggy.fill(str(initial + 1))
                btn("Сохранить изменения")
                page.get_by_text("Распределение превышает чек", exact=False).first.wait_for()
                assert int(piggy.input_value()) == initial + 1
                piggy.fill(str(initial - 1))
                btn("Сохранить изменения")
                page.get_by_text("Распределение сохранено", exact=True).first.wait_for()
                assert api.get(split_second).json()["piggyDeposit"] == initial - 1
                btn("Сбросить к автоматическому расчёту")
                page.get_by_text("Сброшено к автоматическому расчёту", exact=True).first.wait_for()
                restored = api.get(split_second).json()["piggyDeposit"]
                writes = [code for method, url, code, _ in trace if method == "PUT" and url == split_second]
                record("history_edit_and_reset",
                       writes == [400, 200, 200] and initial == restored and not errors, writes=writes, final=restored)
                return

            if tag == "accountant":
                page.get_by_role("button", name="Копилка", exact=True).last.click()
                page.wait_for_timeout(650)
                loaded = any(t[1:3] == ["/api/owner/piggy-bank", 200] for t in trace)
                record("accountant_ledger", loaded and not errors, loaded=loaded, errors=errors)

            if tag in {"directory", "directory_admin"}:
                page.get_by_role("button", name="Клиенты", exact=True).last.click()
                btn("По имени")
                field = page.get_by_placeholder("Иван" if role == "owner" else "Имя клиента", exact=True).first
                if role == "owner":
                    field.fill("Справочник 0")
                    page.get_by_text("Справочник 0", exact=True).first.wait_for()
                    pages = [t for t in trace if t[1:3] == ["/api/auth/session/clients", 200]]
                    record("directory_paging", len(pages) >= 2 and not errors, pages=len(pages), errors=errors)

                def history():
                    with SessionLocal() as db:
                        return (
                            db.execute(select(m.Booking.id, m.Booking.price).where(
                                m.Booking.client_id == "b").order_by(m.Booking.id)).all(),
                            db.execute(select(m.DepositTransaction.id, m.DepositTransaction.amount).where(
                                m.DepositTransaction.client_id == "b").order_by(m.DepositTransaction.id)).all(),
                        )

                name = "Абонент Второй"
                field.fill(name)
                card = page.get_by_text(name, exact=True).first
                card.wait_for()
                controls = page.get_by_role("group", name="Список клиентов")
                before = history()
                url = "/api/clients/b/archive"
                special["force_fail"] = url
                btn("В архив · " + name)
                page.get_by_text("Тестовый сбой", exact=False).first.wait_for(timeout=4000)
                with SessionLocal() as db:
                    record("archive_503_" + role, card.is_visible() and db.get(m.Client, "b").archived_at is None)
                special.pop("force_fail")
                btn("Закрыть уведомление")
                page.get_by_text("Тестовый сбой", exact=False).first.wait_for(state="hidden")
                btn("В архив · " + name)
                card.wait_for(state="hidden")
                controls.get_by_role("button", name="Архив").click()
                card.wait_for()
                with SessionLocal() as db:
                    archived = db.get(m.Client, "b").archived_at is not None
                page.get_by_text("Карточка в архиве. История сохранена").first.wait_for(state="hidden")
                picture("archive-clients-" + role)
                overflow = page.evaluate("document.documentElement.scrollWidth-window.innerWidth")
                card.click()
                page.get_by_role("button", name="Назад", exact=True).first.wait_for()
                btn("Вернуть из архива · " + name)
                page.get_by_role("button", name="В архив · " + name, exact=True).wait_for()
                btn("Назад")
                card.wait_for(state="hidden")
                controls.get_by_role("button", name="Активные").click()
                card.wait_for()
                with SessionLocal() as db:
                    restored = db.get(m.Client, "b").archived_at is None
                changes = [t[2] for t in trace if t[:2] == ["PATCH", url]]
                record("archive_history_" + role,
                       archived and restored and changes == [503, 200, 200] and all(before)
                       and before == history() and not errors and overflow <= 0,
                       changes=changes, archived=archived, restored=restored, overflow=overflow, errors=errors)

            if tag == "worker":
                page.get_by_text("Детали", exact=True).first.click()
                page.wait_for_timeout(650)
                shown = body()
                page.get_by_text("ВАШ ДОХОД", exact=True).first.evaluate(
                    "e=>e.scrollIntoView({block:'center',behavior:'instant'})"
                )
                page.wait_for_timeout(300)
                picture("worker-preview")

                role = "owner"
                completed = api.patch(
                    "/api/bookings/" + worker_bid,
                    json={"status": "completed", "paymentSettled": True},
                )
                completed.raise_for_status()
                detail = api.get("/api/owner/bookings/" + worker_bid + "/money-split").json()
                paid = detail["masterTotal"]
                record(
                    "worker_preview",
                    paid == 240 and f"+{paid} ₽" in shown,
                    display=shown.split("ВАШ ДОХОД")[-1][:98],
                    price=detail["price"],
                    materials=detail["materialsCost"],
                    payroll=paid,
                )

            if tag == "boundary":
                # В филиале 1 января, на смартфоне ещё 31 декабря.
                from datetime import UTC, datetime, timedelta, timezone
                from unittest.mock import patch

                instant = datetime(2029, 12, 31, 22, 10, tzinfo=UTC)

                with patch.object(
                    main,
                    "_business_now",
                    return_value=instant.astimezone(timezone(timedelta(hours=3))),
                ):
                    page.locator("button[aria-label='Настройки']").first.click()
                    page.get_by_text("Депозит", exact=True).first.click()
                    page.get_by_text("Абонент Первый", exact=True).first.click()
                    page.wait_for_timeout(500)
                    label = "Закрыть 01.2030"

                    page.get_by_role("button", name=label, exact=True).first.evaluate(
                        "e=>e.scrollIntoView({block:'center',behavior:'instant'})"
                    )
                    page.wait_for_timeout(300)
                    picture("month-shown")
                    btn(label)
                    page.wait_for_timeout(650)
                    with SessionLocal() as db:
                        months = [
                            d.month
                            for d in db.scalars(
                                select(m.DepositMonth).where(m.DepositMonth.client_id == "a")
                            )
                        ]
                    record("deposit_boundary", months == ["01.2030"], label=label, closed=months)

            if tag == "contact":
                form = page.locator("form").first
                form.locator('input[type="text"]').first.fill("Тест Аудит")
                form.locator('input[type="tel"]').fill("+79990000000")
                form.locator("button[type=submit]").click()
                page.wait_for_timeout(650)
                calls = [t for t in trace if t[1] == "/api/contact"]
                record(
                    "contact_payload",
                    len(calls) == 1 and 200 <= calls[0][2] < 300 and calls[0][3] == "dict",
                    requests=calls,
                )
            if tag in {"owner", "archive", "flow"}:
                page.locator("button[aria-label='Настройки']").first.click()
                page.wait_for_timeout(400)
                label = {"owner": "Депозит", "archive": "Архив", "flow": "Движение денег"}[tag]
                page.get_by_text(label, exact=True).first.click()
            if tag in {"archive", "flow"}:
                page.wait_for_timeout(750)
                btn("День")
                page.wait_for_timeout(900)
                card = "Прибыль" if tag == "archive" else "КАССА ЗА ПЕРИОД"
                before = card + " 700 ₽" in body()
                picture(tag + "-day")
                reply(*special.pop("waiting"))
                page.wait_for_timeout(650)
                after = card + " 700 ₽" in body()
                old = card + " 1 205 ₽" in body()
                picture(tag + "-late")
                record(
                    "late_" + tag, before and after, day_700=before, after_700=after, after_1205=old,
                    shown=body().split(card)[-1][:75]
                )
            if tag == "owner":
                page.get_by_text("Абонент Первый", exact=True).first.wait_for()
                special["hold"] = "/api/owner/deposits/a"
                page.get_by_text("Абонент Первый", exact=True).first.click()
                page.get_by_text("К списку абонентов", exact=True).first.click()
                page.get_by_text("Абонент Второй", exact=True).first.click()
                page.get_by_text("Пополнить", exact=True).first.wait_for()
                page.wait_for_timeout(400)
                before = "Баланс депозита 7 500 ₽" in body()
                picture("deposit-selected")
                reply(*special.pop("waiting"))
                special.clear()
                page.wait_for_timeout(500)
                after = "Баланс депозита 7 500 ₽" in body()
                picture("deposit-late")
                record(
                    "deposit_stale",
                    before and after,
                    before_7500=before,
                    after_7500=after,
                    after_4000="Баланс депозита 4 000 ₽" in body(),
                )
                page.get_by_text("Пополнить", exact=True).first.click()
                page.locator('input[type="number"]').last.fill("800")
                special["force_fail"] = "/api/owner/deposits/b/topup"
                page.get_by_text("Пополнить", exact=True).last.click()
                page.wait_for_timeout(400)
                draft = page.locator('input[type="number"]').last.input_value()
                record("draft_after_503", draft == "800", draft=draft)
                special.clear()
                number = page.locator('input[type="number"]').last
                number.fill("800")
                special["hold_two"] = "/api/owner/deposits/b/topup"
                button = page.get_by_text("Пополнить", exact=True).last
                button.click()
                page.wait_for_timeout(200)
                disabled = button.is_disabled()
                if not disabled:
                    button.click()
                page.wait_for_timeout(300)
                pending = special.pop("pending", [])
                for r, resp in pending:
                    assert resp.status_code == 200
                    r.fulfill(status=503, json={"detail": "Ответ после сохранения утрачен"})
                special.clear()
                page.locator('input[type="number"]').last.wait_for(state="hidden")
                page.wait_for_timeout(500)
                balance = api.get("/api/owner/deposits/b").json()["balance"]
                record(
                    "double_topup",
                    balance == 8300 and disabled and len(pending) == 1,
                    disabled=disabled,
                    requests=len(pending),
                    balance=balance,
                )
                topup = "/api/owner/deposits/b/topup"
                lookups = [t for t in trace if t[:3] == ["POST", topup + "/lookup", 200]]
                writes = [t for t in trace if t[:3] == ["POST", topup, 200]]
                record(
                    "topup_lost_reply",
                    "Баланс депозита 8 300 ₽" in body() and len(lookups) == len(writes) == 1 and not errors,
                    lookups=len(lookups), writes=len(writes), errors=errors,
                )

                # Две вкладки уже открыты на одной карточке. Ответ первого
                # запроса задержан, пока тот же черновик уходит из второй.
                other = context.new_page()
                other.set_default_timeout(12000)
                other.on("pageerror", lambda e: errors.append(str(e)[:120]))
                other.route("**/*", route)
                other.goto("https://local.test/", wait_until="domcontentloaded")
                other.locator("button[aria-label='Настройки']").first.click()
                other.get_by_text("Депозит", exact=True).first.click()
                other.get_by_text("Абонент Второй", exact=True).first.click()

                def topup_form(tab):
                    tab.get_by_text("Пополнить", exact=True).first.click()
                    tab.locator('input[type="number"]').last.fill("100")
                    return tab.get_by_text("Пополнить", exact=True).last

                first, second = topup_form(page), topup_form(other)
                special["hold_two"] = topup
                for tab, submit in ((page, first), (other, second)):
                    with tab.expect_request(lambda request: urlsplit(request.url).path == topup):
                        submit.click()
                for _ in range(50):
                    if len(special.get("pending", [])) >= 2:
                        break
                    page.wait_for_timeout(100)
                received = special.pop("pending", [])
                special.clear()
                keys = [r.request.post_data_json.get("clientRequestId") for r, _ in received]
                for r, response in reversed(received):
                    reply(r, response)
                for tab in (other, page):
                    tab.locator('input[type="number"]').last.wait_for(state="hidden")
                    tab.get_by_text("8 400 ₽", exact=True).first.wait_for()
                balance = api.get("/api/owner/deposits/b").json()["balance"]
                record(
                    "topup_two_tabs",
                    len(keys) == 2 and bool(keys[0]) and keys[0] == keys[1]
                    and all(resp.status_code == 200 for _, resp in received)
                    and balance == 8400 and not errors,
                    requests=len(keys), balance=balance,
                )
                other.close()
                with page.expect_request(lambda request: urlsplit(request.url).path == topup) as event:
                    topup_form(page).click()
                page.locator('input[type="number"]').last.wait_for(state="hidden")
                page.get_by_text("8 500 ₽", exact=True).first.wait_for()
                balance = api.get("/api/owner/deposits/b").json()["balance"]
                new_key = event.value.post_data_json.get("clientRequestId")
                record(
                    "topup_new_intent",
                    bool(new_key) and new_key not in keys and balance == 8500 and not errors,
                    balance=balance,
                )

            if tag in {"availability", "client"}:
                btn("Записаться", 2)
                if tag == "availability":
                    special["force_fail"] = "/api/bookings/availability"
                btn("Выбрать время")
                page.wait_for_timeout(800)
                if tag == "availability":
                    text = body()
                    picture("availability-error")
                    record(
                        "unavailable_after_503",
                        ("Не удалось" in text or "Повторить" in text) and any(t[2] == 503 for t in trace),
                        forced=any(t[2] == 503 for t in trace),
                        visible_error="Тестовый сбой" in text,
                        busy=text.count("Занято"),
                        message=text[:220],
                    )
                    return
                slots = page.locator("button:enabled").filter(has_text="Свободно")
                first = slots.first.inner_text().splitlines()[0]
                slots.first.click()
                special["lose_first"] = True
                btn("Подтвердить запись")
                page.wait_for_timeout(600)
                lookups = [t for t in trace if t[0:3] == ["POST", "/api/bookings/lookup", 200]]
                second = None
                if "Время " + first not in body() and slots.count() >= 2:
                    second = slots.nth(1).inner_text().splitlines()[0]
                    slots.nth(1).click()
                    btn("Подтвердить запись")
                    page.wait_for_timeout(800)
                picture("client-confirm")
                real = [
                    (b["date"], b["time"], b["status"])
                    for b in api.get("/api/auth/session").json().get("bookings", [])
                ]
                record(
                    "client_time_on_retry",
                    len(real) == 1 and real[0][1] == first and "Время " + real[0][1] in body() and len(lookups) == 1 and len(special.get("saved", [])) == 1 and not errors,
                    lookups=lookups,
                    first=first,
                    second=second,
                    display_second=bool(second and "Время " + second in body()),
                    saved=special.get("saved"),
                    same_key=special.get("same_key"),
                    stored=real,
                    errors=errors,
                )
                page.locator(".role-nav button").filter(has_text="Мои записи").first.click()
                page.wait_for_timeout(600)
                picture("client-history")
                page.get_by_text("Отменить запись", exact=True).first.click()
                btn("Отменить")
                page.wait_for_timeout(750)
                remaining = "Отменить запись?" in body()
                picture("client-cancel")
                record(
                    "client_cancel",
                    not remaining and any(t[0] == "DELETE" and t[2] == 200 for t in trace),
                    modal_open=remaining,
                    empty_list="У вас пока нет записей" in body(),
                )

            if tag in {"admin", "completed"}:
                btn("Новая запись")
                page.get_by_placeholder("Введите имя клиента", exact=True).first.fill("Тест Аудит")
                page.get_by_placeholder("Lada Vesta", exact=True).first.fill("Audi")
                page.get_by_placeholder("Выберите услугу", exact=True).first.click()
                page.wait_for_timeout(250)
                page.get_by_text("Мойка базовая", exact=True).last.click()
                page.wait_for_timeout(250)
                if tag == "completed":
                    page.locator("select").first.select_option("completed")
                else:
                    special["force_fail"] = "/api/notifications"
                page.wait_for_timeout(450)
                btn("Сохранить без уведомления")
                page.wait_for_timeout(600)
                if tag == "completed":
                    picture("admin-status")
                    rows = special.get("saved", [])
                    record(
                        "completed_no_phone",
                        len(rows) == 1 and rows[0]["status"] == "completed"
                        and "Запись сохранена! Завершено" in body(),
                        chosen="completed",
                        saved=rows,
                        success="Запись сохранена! Завершено" in body(),
                    )
                else:
                    error = "Тестовый сбой" in body()
                    if error:
                        special.pop("force_fail", None)
                        btn("Сохранить без уведомления")
                        page.wait_for_timeout(500)
                    with SessionLocal() as db:
                        work = [
                            (b.status, b.time, b.price)
                            for b in db.scalars(
                                select(m.Booking).where(
                                    m.Booking.client_name == "Тест Аудит",
                                    m.Booking.deleted_at.is_(None),
                                )
                            )
                        ]
                    record(
                        "admin_notification_retry",
                        len(work) == 1 and not error and len(special.get("saved", [])) == 1,
                        attempts=special.get("saved"),
                        visible_error=error,
                        same_key=special.get("same_key"),
                        stored=work,
                    )
        except Exception as exc:  # noqa: BLE001 — отмечаем провал и выполняем остальные сценарии
            record("not_completed_" + tag, False, index=index, error=str(exc)[:330], page_errors=errors, shown=body()[-180:])
            if index:
                picture(f"matrix-{index}")
        finally:
            if errors:
                record("browser_errors_" + tag, False, errors=errors)
            context.close()

    with sync_playwright() as pw:
        browser = getattr(pw, os.environ.get("AUDIT_ENGINE", "chromium")).launch(headless=True)
        try:
            print(os.environ.get("AUDIT_ENGINE", "chromium"), browser.version, flush=True)
            tags = (
                "contact",
                "stock",
                "archive",
                "flow",
                "owner",
                "availability",
                "client",
                "admin",
                "completed",
                "worker",
                "accountant",
                "boundary",
                "directory",
                "directory_admin",
                "history",
                "exports",
            )
            if matrix:
                for index in matrix:
                    visit(browser, "matrix", index)
                    if not results[-1]:
                        break
            else:
                for tag in tags:
                    visit(browser, tag)
        finally:
            browser.close()
    api.close()
    engine.dispose()
    print(f"PASS {sum(results)} / {len(results)}")
    if required - observed:
        print("Отсутствуют проверки", sorted(required - observed))
        return 1
    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(check() if sys.argv[1:] == ["--sandbox"] else run_isolated(Path.cwd()))
