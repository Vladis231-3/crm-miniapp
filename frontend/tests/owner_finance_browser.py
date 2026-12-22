"""Run from frontend after npm run build with Python Playwright and Chromium.

python tests/owner_finance_browser.py [-v]
The built app runs against FastAPI TestClient with a temporary SQLite database.
No HTTP requests leave the browser.
"""
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

from fastapi.testclient import TestClient
from playwright.sync_api import expect, sync_playwright
from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / os.getenv("FINANCE_TEST_BUILD", "dist")
sys.path.insert(0, str(ROOT.parent / "backend"))


def setUpModule():
    # FastAPI привязывает движок к базе при первом импорте. Все роли работают
    # с одной временной базой, перед каждым сценарием возвращаем её к seed.
    CrmBrowserCase.start()


class CrmBrowserCase(unittest.TestCase):
    @classmethod
    def start(cls):
        temp = tempfile.TemporaryDirectory()
        unittest.addModuleCleanup(temp.cleanup)
        cls.db_path = Path(temp.name) / "finance.sqlite3"
        os.environ.pop("BACKEND_DATABASE_URL", None)
        os.environ.update(
            DATABASE_URL=f"sqlite:///{cls.db_path.as_posix()}",
            PERSISTENT_DATA_DIR=temp.name, PYTHON_DOTENV_DISABLED="1",
            APP_ENV="development", APP_SECRET="test-secret", ALLOW_DEMO_SEED_DATA="true",
            ALLOW_INSECURE_CLIENT_AUTH="true", TELEGRAM_BOT_TOKEN="123456:test-bot-token",
            RUN_EMBEDDED_BOT="false", SYNC_TELEGRAM_WEBHOOK="false",
            OUTBOX_TG_ENABLED="false", OUTBOX_GOOGLE_ENABLED="false",
        )
        from app.database import SessionLocal, engine
        from app.main import _local_today, app
        from app.models import (
            AdditionalServiceWorker,
            Booking,
            BookingAdditionalService,
            BookingWorker,
            Client,
            OwnerProfitShare,
            StaffUser,
        )

        unittest.addModuleCleanup(engine.dispose)
        cls.api = unittest.enterModuleContext(TestClient(app))
        cls.today = _local_today().strftime("%d.%m.%Y")
        cls.earlier = (_local_today() - timedelta(days=14)).strftime("%d.%m.%Y")
        cls.week_start = (_local_today() - timedelta(days=(_local_today().weekday() - 5) % 7)).strftime("%d.%m.%Y")
        with SessionLocal.begin() as db:
            owner = db.scalar(select(StaffUser).where(StaffUser.login == "owner"))
            owner.telegram_chat_id = "662244"
            worker = db.scalar(select(StaffUser).where(StaffUser.role == "worker"))
            cls.worker_id = worker.id
            worker.name = "Тестер"
            client = Client(id="test-client", name="Тест", phone="+79990001122", car="Auto", plate="")
            booking = Booking(
                id="finance-test", client=client, client_name=client.name, client_phone=client.phone,
                service_id="s2", service="Проверка начислений", date=cls.today, time="01:55",
                duration=40, price=3500, status="completed", box="Тест", payment_type="cash",
                payment_settled=True, is_outsource=True, outsource_amount=123,
            )
            work = {"worker_id": worker.id, "worker_name": worker.name, "percent": 20, "pay_type": "fixed"}
            booking.worker_links = [BookingWorker(**work, fixed_amount=301)]
            booking.additional_services = [BookingAdditionalService(
                id="addon", name="Доплата", price=115, duration=10, status="completed",
                worker_links=[AdditionalServiceWorker(**work, fixed_amount=115)],
            )]
            db.add(booking)
            db.flush()
            db.add(OwnerProfitShare(id="share", booking_id=booking.id, owner_id=owner.id,
                                    amount=50.75, date=cls.today))
            db.add(OwnerProfitShare(id="paid", booking_id=booking.id, owner_id=owner.id,
                                    status="paid", amount=10, date=cls.today))
        cls.api.headers["Authorization"] = 'user={"id":662244}'
        cls.api.post("/api/auth/consent").raise_for_status()
        cls.seed = sqlite3.connect(":memory:")
        unittest.addModuleCleanup(cls.seed.close)
        with closing(sqlite3.connect(cls.db_path)) as db:
            db.backup(cls.seed)
        playwright = unittest.enterModuleContext(sync_playwright())
        cls.browser = playwright.chromium.launch()
        unittest.addModuleCleanup(cls.browser.close)

    def serve(self, route):
        request = route.request
        url = urlsplit(request.url)
        if url.path.startswith("/api/"):
            result = self.api.request(
                request.method, url.path + "?" + url.query,
                content=request.post_data_buffer, headers={"Content-Type": "application/json"},
            )
            route.fulfill(status=result.status_code, content_type="application/json", body=result.content)
        elif url.hostname == "crm.test":
            route.fulfill(path=BUILD / (url.path.lstrip("/") or "index.html"))
        else:
            route.abort()

    def open_crm(self, uid="662244"):
        with closing(sqlite3.connect(self.db_path)) as db:
            self.seed.backup(db)
        self.api.headers["Authorization"] = 'user={"id":' + uid + '}'
        self.prepare_session()
        self.page = self.browser.new_page(timezone_id="Europe/Moscow")
        self.addCleanup(self.page.close)
        self.page.set_default_timeout(12000)
        self.page.route("**/*", self.serve)
        self.page.goto("https://crm.test/")

    def prepare_session(self):
        pass

    def button(self, label):
        return self.page.get_by_role("button", name=label, exact=True)


class StaffSessionTests(CrmBrowserCase):
    def prepare_session(self):
        from app.database import SessionLocal
        from app.models import Booking, BookingWorker, Client, StaffUser

        with SessionLocal.begin() as db:
            worker = db.get(StaffUser, self.worker_id)
            admin = db.scalar(select(StaffUser).where(StaffUser.role == "admin"))
            worker.telegram_chat_id = "334455"
            admin.telegram_chat_id = "334456"
            client = db.get(Client, "test-client")
            db.add(Booking(
                id="old-visit", client=client, client_name=client.name, client_phone=client.phone,
                service_id="s2", service="Архивная полировка", car="Retro", date="31.01.2020",
                notes="Примечание из архивной карточки",
                time="12:00", duration=40, price=5000, status="completed", box="Тест",
                payment_type="cash", payment_settled=True,
                worker_links=[BookingWorker(worker_id=worker.id, worker_name=worker.name, percent=20)],
            ))
        self.api.post("/api/auth/consent").raise_for_status()
        self.requests = []

    def serve(self, route):
        url = urlsplit(route.request.url)
        if url.path.startswith("/api/"):
            self.requests.append(url)
        super().serve(route)

    def queries(self, path):
        return [r.query for r in self.requests if r.path == path]

    def test_worker_profile_history_and_calendar(self):
        self.open_crm("334455")
        self.button("Расписание").first.click()
        with self.page.expect_response("**/api/worker/calendar?month=*"):
            self.button("Календарь").click()
        self.assertFalse(self.queries("/api/worker/profile-summary"))
        with self.page.expect_response("**/api/worker/profile-summary"):
            self.button("Профиль").click()
        self.page.get_by_text("Безопасность", exact=True).click()
        self.button("Назад").click()
        self.assertFalse(self.queries("/api/auth/session/staff-booking-history"))
        self.page.get_by_text("История задач", exact=True).click()
        expect(self.page.get_by_text("Архивная полировка", exact=True)).to_be_visible()
        self.assertEqual(len(self.queries("/api/worker/profile-summary")), 1)
        self.assertEqual(len(self.queries("/api/auth/session/staff-booking-history")), 1)

    def test_worker_car_search_can_retry_opening_an_archived_booking(self):
        self.open_crm("334455")
        self.button("Поиск по записям").click()
        self.page.get_by_label("Поиск по записям").fill("Retro")
        expect(self.page.get_by_text("Retro", exact=True)).to_be_visible()
        self.assertFalse(self.queries("/api/auth/session/staff-booking-history"))
        self.page.route(
            "**/api/auth/session/staff-booking-history?*",
            lambda route: route.fulfill(status=503, json={"detail": "Temporary failure"}),
            times=1,
        )
        self.button("Открыть запись").click()
        expect(self.page.get_by_text("Не удалось загрузить историю.", exact=True)).to_be_visible()
        self.button("Повторить").click()
        expect(self.page.get_by_text("Примечание из архивной карточки", exact=True)).to_be_visible()
        self.assertEqual(len(self.queries("/api/auth/session/staff-booking-history")), 1)

    def test_admin_search_and_shift_rate(self):
        self.open_crm("334456")
        search = self.page.get_by_label("Поиск по записям")
        expect(search).to_be_visible()
        self.assertFalse(self.queries("/api/admin/workers/payroll"))
        self.assertFalse(self.queries("/api/auth/session/staff-booking-history"))
        search.fill("Retro")
        expect(self.page.get_by_text("Найдено записей: 1", exact=True)).to_be_visible()
        self.assertEqual(len(self.queries("/api/auth/session/staff-booking-history")), 1)
        self.button("Сотрудники").click()
        self.page.get_by_placeholder("Поиск мастера").fill("Тестер")
        self.page.get_by_text("Смена, ₽", exact=True).locator("..").locator("input").fill("1450")
        with self.page.expect_response(lambda r: r.request.method == "PUT" and "/workers/payroll?" in r.url) as put:
            self.button("Сохранить сотрудников").click()
        self.assertIn("include_payroll=false", put.value.url)
        saved = next(w for w in put.value.json() if w["id"] == self.worker_id)
        self.assertEqual(saved["salaryPerShift"], 1450)
        self.assertIsNone(saved["payrollSummary"])
        self.button("Зарплаты").click()
        expect(self.page.get_by_text("Тестер", exact=True).first).to_be_visible()
        self.assertTrue(any("preview_limit=4" in q for q in self.queries("/api/admin/workers/payroll")))

    def test_advance_uses_lifetime_earnings_even_in_day_view(self):
        self.open_crm("334456")
        self.button("Зарплаты").click()
        with self.page.expect_response("**/api/admin/workers/payroll?*period=day*") as day:
            self.button("День").click()
        worker = next(w for w in day.value.json() if w["id"] == self.worker_id)
        self.assertLess(worker["payrollSummary"]["accruedFromBookings"], 1000)
        card = self.page.locator("div").filter(
            has=self.page.get_by_text("Тестер", exact=True),
        ).filter(has=self.page.get_by_placeholder("Сумма", exact=True)).last
        card.get_by_placeholder("Сумма", exact=True).fill("100")
        with self.page.expect_response("**/api/payroll/entries") as advance:
            card.get_by_role("button", name="Аванс мастеру", exact=True).click()
        self.assertEqual(advance.value.status, 200, advance.value.text())
        self.assertEqual(advance.value.json()["id"], self.worker_id)


class RentalAssignmentTests(CrmBrowserCase):
    def prepare_session(self):
        from app.database import SessionLocal
        from app.models import Booking, Service, StaffUser

        with SessionLocal.begin() as db:
            admin = db.scalar(select(StaffUser).where(StaffUser.role == "admin"))
            admin.telegram_chat_id = "334456"
            db.get(StaffUser, self.worker_id).default_percent = 40
            rental = db.get(Service, "s4")
            rental.master_pay_type = "percent"
            rental.master_pay_value = 10
            booking = db.get(Booking, "finance-test")
            booking.service_id = rental.id
            booking.service = rental.name
            booking.worker_links = []
            booking.additional_services = []
            booking.price = 1000
            booking.status = "scheduled"
            booking.is_outsource = False
            booking.box = "Бокс 1"
            booking.time = "12:30"
        self.api.post("/api/auth/consent").raise_for_status()

    def pick_worker(self):
        row = self.page.locator("div").filter(
            has=self.page.get_by_text("Тестер", exact=True),
        ).filter(has=self.button("Выбрать")).last
        row.get_by_role("button", name="Выбрать", exact=True).click()
        return self.page.locator('input[step="0.00001"]:visible')

    def check_assignment(self, uid, assign, save):
        self.open_crm(uid)
        self.page.get_by_text("Аренда бокса", exact=True).first.click()
        self.button(assign).click()
        expect(self.pick_worker()).to_have_value("10")
        with self.page.expect_response("**/api/bookings/finance-test") as response:
            self.button(save).click()
        self.assertEqual(response.value.status, 200, response.value.text())
        self.assertEqual(response.value.json()["workers"][0]["percent"], 10)

    def test_admin_assigns_rental_rate(self):
        self.check_assignment("334456", "Назначить", "Назначить без уведомления")

    def test_new_booking_rental_listed_under_wash(self):
        self.open_crm("334456")
        services = self.api.get("/api/auth/session?compact=true").raise_for_status().json()["services"]
        rental = next(service for service in services if service["id"] == "s4")
        rental.update(category="Мойка", name="Аренда бокса на 1 час", masterPayType="percent", masterPayValue=10)
        self.api.put("/api/settings/services", json=services).raise_for_status()
        self.page.reload()
        self.button("Новая запись").first.click()
        self.page.get_by_placeholder("Выберите услугу").fill("Аренда")
        self.button(rental["name"]).click()
        percent = self.pick_worker()
        expect(percent).to_have_value("10")
        percent.fill("12")
        percent.blur()
        expect(percent).to_have_value("12")
        with self.page.expect_response("**/api/bookings") as saved:
            self.button("Сохранить без уведомления").click()
        self.assertTrue(saved.value.ok, saved.value.text())
        self.assertEqual(saved.value.json()["workers"][0]["percent"], 12)

    def test_admin_selects_worker_before_service(self):
        self.open_crm("334456")
        self.button("Новая запись").click()
        percent = self.pick_worker()
        expect(percent).to_have_value("40")
        self.page.get_by_placeholder("Выберите услугу").fill("Аренда")
        self.button("Аренда бокса").click()
        expect(percent).to_have_value("10")
        with self.page.expect_response("**/api/bookings") as saved:
            self.button("Сохранить без уведомления").click()
        self.assertTrue(saved.value.ok, saved.value.text())
        self.assertEqual(saved.value.json()["workers"][0]["percent"], 10)

    def test_owner_selects_rental_in_new_booking(self):
        self.open_crm()
        self.page.locator(".work-header button").last.click()
        self.page.get_by_placeholder("Выберите услугу").fill("Аренда")
        self.button("Аренда бокса").click()
        expect(self.pick_worker()).to_have_value("10")

    def test_owner_assigns_rental_rate(self):
        self.check_assignment("662244", "Мастера", "Сохранить")
        split = self.api.get("/api/owner/bookings/finance-test/money-split")
        split.raise_for_status()
        self.assertEqual(split.json()["masterTotal"], 100)


class OwnerFinanceTests(CrmBrowserCase):
    def setUp(self):
        self.open_crm()
        self.page.locator("[data-owner-build]").wait_for()

    def open_bank(self, name):
        self.button("Копилка").click()
        self.button(name).click()

    def open_settings(self, section):
        self.page.locator('button[aria-label="Настройки"]').click()
        self.page.get_by_text(section, exact=True).click()

    def test_detailing_preview_uses_base_before_master_even_when_reordered(self):
        from app.database import SessionLocal
        from app.models import Service

        with SessionLocal.begin() as db:
            db.add(Service(
                id="detail-preview", name="Проверка 24", category="Детейлинг", resource_group="detailing",
                price=1000, duration=60, material_consumption=100, master_pay_type="fixed",
                master_pay_value=400, piggy_target="general",
                split_order=["master", "materials", "piggy", "owners"],
            ))
        self.page.reload()
        self.open_settings("Услуги и цены")
        self.page.get_by_placeholder("Поиск услуг...").fill("Проверка 24")
        path = "**/api/settings/services/split-preview"
        held = []
        self.page.route(path, lambda route: held.append(route))
        with self.page.expect_request(path):
            self.button("Тонкая настройка расчёта").click()
        row = self.page.locator("span").filter(has_text="Копилка (24%").first.locator("..")
        with self.subTest("local preview"):
            expect(row).to_contain_text("216 ₽", timeout=1000)
        self.page.unroute(path)
        for route in held:
            self.serve(route)
        expect(self.page.get_by_text("точный расчёт", exact=False).first).to_be_visible()
        with self.subTest("server preview"):
            expect(row).to_contain_text("216 ₽", timeout=1000)
        self.button("+ Добавить доп").click()
        addon = self.page.get_by_placeholder("Доп 1").locator("xpath=../..")
        addon.get_by_role("combobox").first.select_option("detail-preview")
        addon.get_by_placeholder("0", exact=True).fill("1000")
        with self.subTest("additional service with 50% worker pay"):
            expect(self.page.get_by_text("· «Доп 1» →", exact=False).locator("..")).to_contain_text("240 ₽")
        # Заданный вручную процент при таком порядке остаётся процентом от остатка.
        held.clear()
        self.page.route(path, lambda route: held.append(route))
        fixed_pay = self.page.get_by_text("Сумма мастеру (₽)", exact=True).locator("..").get_by_role("spinbutton")
        fixed_pay.fill("850")
        with self.subTest("available balance"):
            expect(row).to_contain_text("50 ₽", timeout=1000)
        fixed_pay.fill("400")
        mode = self.page.locator('select:has(option[value="none"])').first
        mode.select_option("percent")
        self.page.get_by_text("Значение (%)", exact=True).locator("..").get_by_role("spinbutton").fill("24")
        with self.subTest("explicit rate"):
            expect(row).to_contain_text("120 ₽", timeout=1000)
        mode.select_option("fixed")
        self.page.get_by_text("Значение (₽)", exact=True).locator("..").get_by_role("spinbutton").fill("111")
        with self.subTest("fixed sum"):
            expect(self.page.get_by_text("Копилка (фикс)", exact=True).locator("..")).to_contain_text("111 ₽")
        mode.select_option("")
        self.page.get_by_text("Тип услуги", exact=True).locator("..").get_by_role("combobox").select_option("Мойка")
        with self.subTest("default wash"):
            expect(row).to_contain_text("120 ₽", timeout=1000)
        self.page.unroute(path)
        for route in held:
            self.serve(route)

    def test_booking_split_uses_main_pay_and_locks_partially_paid_owner(self):
        self.open_settings("История записей")
        self.page.get_by_text("Проверка начислений", exact=True).click()
        button = self.page.locator('button:has([title="Мастер: Тестер"])')
        with self.subTest("main only"):
            expect(button.locator("span").last).to_have_text("301 ₽")
        expect(self.page.get_by_text("50,75 ₽", exact=True).first).to_be_visible()
        with self.page.expect_response("**/finance-test/money-split") as save:
            self.button("Сохранить изменения").click()
        self.assertEqual(save.value.request.post_data_json["owners"], [])
        self.assertEqual(save.value.status, 200, save.value.text())
        self.assertEqual(save.value.json()["ownersTotal"], 60.75)
        self.assertEqual(save.value.json()["piggyDeposit"], 0)

    def test_booking_split_preserves_kopecks_for_pending_owner(self):
        from app.database import SessionLocal
        from app.models import OwnerProfitShare

        with SessionLocal.begin() as db:
            db.delete(db.get(OwnerProfitShare, "paid"))
            db.get(OwnerProfitShare, "share").amount = 123.45
        self.open_settings("История записей")
        self.page.get_by_text("Проверка начислений", exact=True).click()
        self.button("Сохранить изменения").wait_for()
        amount = self.page.get_by_role("spinbutton").last
        with self.subTest("initial value"):
            self.assertEqual(amount.input_value(), "123.45")
        amount.fill("123.45")
        with self.page.expect_response("**/finance-test/money-split") as save:
            self.button("Сохранить изменения").click()
        with self.subTest("request"):
            self.assertEqual(save.value.request.post_data_json["owners"][0]["amount"], 123.45)
        self.assertEqual(save.value.status, 200, save.value.text())
        self.assertEqual(save.value.json()["ownersTotal"], 123.45)
        expect(amount).to_have_value("123.45")

    def test_report_deducts_outsourcing(self):
        self.open_settings("Отчёты")
        profit = self.page.get_by_text("Прибыль", exact=True).locator("..")
        expect(profit).to_contain_text("3 377 ₽")

    def test_purchase_repayment_is_not_a_second_expense(self):
        self.api.post("/api/owner/piggy-bank/withdraw", json={
            "resourceGroup": "wash", "materialName": "Губка",
            "materialCost": 100, "date": self.today, "source": "own", "spentById": self.worker_id,
        }).raise_for_status()
        self.api.post("/api/owner/piggy-bank/repay", json={
            "resourceGroup": "wash", "amount": 80, "date": self.today, "spentById": self.worker_id,
        }).raise_for_status()
        self.page.reload()
        self.open_settings("Отчёты")
        profit = self.page.get_by_text("Прибыль", exact=True).locator("..")
        with self.subTest("purchase only"):
            expect(profit).to_contain_text("3 277 ₽", timeout=2500)
        self.page.reload()
        self.open_settings("Кошелёк")
        expect(self.page.get_by_text("Возврат долга, расход учтён при покупке", exact=True)).to_be_visible()
        expect(self.page.get_by_text("+3 277 ₽", exact=True)).to_be_visible()
        self.page.reload()
        self.open_settings("Архив")
        self.button("Расходы (2)").click()
        expect(self.page.get_by_text("Возврат долга, расход учтён при покупке", exact=True)).to_be_visible()

    def test_report_uses_same_week_as_wallet_and_all_banks(self):
        for date, amount in ((self.earlier, 500), (self.week_start, 300)):
            self.api.post("/api/owner/piggy-bank/deposit", json={
                "resourceGroup": "wash", "date": date, "amount": amount,
            }).raise_for_status()
        self.api.post("/api/owner/piggy-bank/withdraw", json={
            "resourceGroup": "general", "materialName": "Материалы",
            "materialCost": 42.50, "date": self.today,
        }).raise_for_status()
        self.open_settings("Отчёты")
        row = self.page.get_by_text("Снято на материалы", exact=True).locator("..")
        expect(row).to_contain_text("-42,5 ₽", timeout=2500)
        expect(self.page.get_by_text("Изменение за неделю", exact=True).locator("..")).to_contain_text("257,5 ₽")

    def test_failed_expense_is_not_confirmed(self):
        self.button("Добавить расход").click()
        self.page.get_by_placeholder("Закупка химии...").fill("Тест")
        self.page.get_by_placeholder("0", exact=True).fill("12")
        self.page.route("**/api/expenses", lambda route: route.fulfill(status=503, json={"detail": "Недоступно"}))
        with self.page.expect_response("**/api/expenses"):
            self.button("Добавить расход").last.click()
        expect(self.page.get_by_text("Расход добавлен!", exact=True)).to_have_count(0, timeout=600)
        expect(self.page.get_by_text("Недоступно", exact=True)).to_be_visible()

    def test_selected_bank_is_withdrawal_source(self):
        self.open_bank("📦 Общая")
        self.button("Снять на расходы").click()
        self.page.get_by_placeholder("Например: Пленка PPF / Ремонт оборудования").fill("Тест")
        self.page.get_by_placeholder("0", exact=True).fill("77")
        with self.page.expect_response("**/piggy-bank/withdraw") as response:
            self.button("Снять 77 ₽").click()
        self.assertEqual(response.value.json()["resourceGroup"], "general")

    def test_deposit_refreshes_daily_closing(self):
        self.open_bank("🚗 Мойка")
        self.button("Внести в копилку").click()
        self.page.get_by_placeholder("0", exact=True).fill("236")
        self.button("Внести 236 ₽").click()
        daily = self.button_by_daily_header()
        expect(daily).to_contain_text("236 ₽")

    def test_friday_close_is_separate_from_new_orders_and_weekly_spending(self):
        from app.database import SessionLocal
        from app.date_utils import parse_dmy
        from app.models import PiggyBankTransaction

        friday = (parse_dmy(self.week_start) - timedelta(days=1)).strftime("%d.%m.%Y")
        for group, previous, new in (("wash", 5560.21, 15200), ("detailing", 10115, 2640)):
            self.api.post("/api/owner/piggy-bank/adjust", json={
                "resourceGroup": group, "date": friday, "amount": previous,
            }).raise_for_status()
            with SessionLocal.begin() as db:
                db.add(PiggyBankTransaction(
                    id=f"new-{group}", resource_group=group, date=self.today, amount=new,
                    transaction_type="deposit_24percent", purpose="Вклад", booking_id="finance-test",
                ))
        self.api.post("/api/owner/piggy-bank/withdraw", json={
            "resourceGroup": "wash", "materialName": "Губка", "materialCost": 200, "date": self.today,
        }).raise_for_status()
        self.button("Копилка").click()
        for tab, previous, change, now, after_spending in [
            ("🚗 Мойка", "5 560,21", "+15 000", "20 560,21", "5 360,21"),
            ("✨ Детейлинг", "10 115", "+2 640", "12 755", "10 115"),
            ("Всё", "15 675,21", "+17 640", "33 315,21", "15 475,21"),
        ]:
            with self.subTest(tab):
                self.button(tab).click()
                card = self.page.get_by_role("region", name="Баланс копилки")
                expect(card).to_contain_text(f"На конец пятницы, {friday} {previous} ₽", timeout=2000)
                expect(card).to_contain_text(f"Изменение с {self.week_start} {change} ₽")
                expect(card).to_contain_text(f"Сейчас {now} ₽")
                expect(card).to_contain_text(f"Без поступлений недели {after_spending} ₽")

    def button_by_daily_header(self):
        return self.page.get_by_text("Сверка по дням", exact=True).locator("xpath=ancestor::button/..")

    def test_closed_week_shows_withdrawals_and_balance_before_adjustment(self):
        from app.database import SessionLocal
        from app.date_utils import parse_dmy
        from app.models import PiggyBankTransaction

        saturday = parse_dmy(self.week_start)
        first = (saturday - timedelta(days=7)).strftime("%d.%m.%Y")
        friday = (saturday - timedelta(days=1)).strftime("%d.%m.%Y")
        with SessionLocal.begin() as db:
            for index, (days_ago, kind, value) in enumerate([
                (8, "adjust", 2500.32), (7, "deposit_24percent", 30000),
                (6, "material_withdrawal", -1200), (1, "manual_deposit", 1000),
                (1, "material_withdrawal", -11000.75), (1, "adjust", -1250),
                (0, "deposit_24percent", 3000),
            ]):
                db.add(PiggyBankTransaction(
                    id=f"closing-{index}", resource_group="wash", transaction_type=kind,
                    purpose="Сверка", amount=value, date=(saturday - timedelta(days=days_ago)).strftime("%d.%m.%Y"),
                ))
        self.page.set_viewport_size({"width": 375, "height": 812})
        self.open_bank("🚗 Мойка")
        self.button("Сверить прошлую неделю").click()
        calculation = self.page.locator('dl[aria-label="Расчёт остатка"]')
        for label, amount in [
            ("На начало периода", "2 500,32"), ("Начислено за услуги", "+30 000"),
            ("Внесено вручную", "+1 000"), ("Снято на материалы", "−12 200,75"),
            ("Без корректировок периода", "21 299,57"), ("Корректировки", "−1 250"),
            (f"Остаток на {friday}", "20 049,57"),
        ]:
            expect(calculation.get_by_text(label, exact=True).locator("..")).to_contain_text(f"{amount} ₽")
        expect(self.button_by_daily_header()).to_contain_text(f"{first}–{friday}")
        card = self.page.get_by_role("region", name="Баланс копилки")
        expect(card).to_contain_text("20 049,57 ₽")
        expect(card).to_contain_text("+17 549,25 ₽")
        expect(card).not_to_contain_text("23 049,57 ₽")
        self.assertTrue(calculation.evaluate("el => el.scrollWidth <= el.clientWidth"))
        self.button("Всё").click()
        expect(card).to_contain_text("20 049,57 ₽")
        expect(self.button("Мойка").locator("xpath=ancestor::tr")).to_contain_text("20 049,57 ₽")
        self.button("🚗 Мойка").click()
        self.button("Внести в копилку").click()
        expect(self.page.get_by_text("Сейчас в копилке", exact=True).locator("..")).to_contain_text("23 049,57 ₽")

    def test_past_adjustment_records_target_and_optional_reason(self):
        from app.date_utils import parse_dmy

        friday = (parse_dmy(self.week_start) - timedelta(days=1)).strftime("%d.%m.%Y")
        for day, amount in [(friday, 21299.57), (self.today, 3000)]:
            self.api.post("/api/owner/piggy-bank/deposit", json={
                "resourceGroup": "wash", "date": day, "amount": amount,
            }).raise_for_status()
        self.open_bank("🚗 Мойка")
        self.button("Сверить прошлую неделю").click()
        calculation = self.page.locator('dl[aria-label="Расчёт остатка"]')
        calculation.get_by_title("Изменить сумму · 🚗 Мойка", exact=True).click()
        dialog = self.page.get_by_role("dialog", name="Изменить сумму копилки")
        expect(dialog).to_contain_text("21 299,57 ₽")
        target = dialog.get_by_label("Новая сумма (₽)")
        target.fill("20049,579")
        save = dialog.get_by_role("button", name="Сохранить")
        expect(save).to_be_disabled()
        target.fill("20 049,57")
        expect(dialog.get_by_role("status")).to_contain_text("−1 250 ₽")
        dialog.get_by_label("Причина корректировки").fill("Сверка с кассой")
        with self.page.expect_response("**/piggy-bank/adjust") as response:
            save.click()
        tx = response.value.json()
        self.assertEqual((tx["date"], tx["amount"]), (friday, -1250))
        purpose = tx["purpose"].replace("\xa0", " ")
        for value in ("21 299,57 ₽", "20 049,57 ₽", "Сверка с кассой"):
            self.assertIn(value, purpose)
        expect(calculation).to_contain_text("20 049,57 ₽")
        self.page.get_by_role("button", name="История операций").click()
        expect(self.page.get_by_text(f"За {friday} · внесено {self.today}", exact=True).first).to_be_visible()
        expect(self.page.get_by_text("Сверка с кассой", exact=False)).to_be_visible()
        self.button("За весь период").click()
        expect(self.page.get_by_role("region", name="Баланс копилки")).to_contain_text("Сейчас 23 049,57 ₽")

    def test_other_withdrawal_not_listed_again_as_materials(self):
        self.api.post("/api/owner/piggy-bank/withdraw", json={
            "resourceGroup": "detailing", "materialName": "Прочее",
            "materialCost": 42.50, "date": self.today, "withdrawKind": "other",
        }).raise_for_status()
        self.open_bank("✨ Детейлинг")
        materials = self.page.get_by_text("Снято на материалы", exact=True).locator("..")
        expect(materials).to_contain_text("−0 ₽")

    def test_unassigned_expense_does_not_debit_wash(self):
        self.button("Добавить расход").click()
        self.page.get_by_placeholder("Закупка химии...").fill("Бюджет")
        self.page.get_by_placeholder("0", exact=True).fill("106")
        with self.page.expect_response("**/api/expenses") as response:
            self.button("Добавить расход").last.click()
        self.assertEqual(response.value.json()["resourceGroup"], "")

    def test_unassigned_income_and_reload(self):
        self.page.locator(".work-header button:has(.lucide-wallet)").click()
        self.page.get_by_title("Изменить сумму — добавить доход", exact=True).click()
        self.page.get_by_placeholder("Аренда, продажа товара...").fill("Тестовый доход")
        self.page.get_by_placeholder("0", exact=True).fill("213")
        with self.page.expect_response("**/api/owner/incomes") as response:
            self.button("Добавить доход").last.click()
        with self.subTest("no piggy bank"):
            self.assertEqual(response.value.json()["resourceGroup"], "")
        self.page.reload()
        self.page.locator(".work-header button:has(.lucide-wallet)").click()
        expect(self.page.get_by_text("Тестовый доход", exact=True)).to_be_visible()

    def test_salary_editor_keeps_additional_pay_separate(self):
        self.button("Зарплаты").click()
        self.page.get_by_title("Открыть зарплату мастера", exact=True).filter(has_text="Тестер").click()
        row = self.page.get_by_text("Проверка начислений", exact=True).locator("xpath=../../..")
        row.get_by_title("Изменить заработок").click()
        expect(row.get_by_role("spinbutton")).to_have_value("301")
        with self.page.expect_response("**/booking-workers/*/override-earned") as save:
            row.get_by_role("spinbutton").press("Enter")
        self.assertEqual(save.value.status, 200, save.value.text())
        expect(row.get_by_title("Открыть детали записи")).to_have_text("416 ₽")

    def test_edit_moves_expense_out_of_wash_and_refreshes_wallet(self):
        item = self.api.post("/api/expenses", json={
            "title": "Сервис", "amount": 65, "date": self.today,
            "category": "Прочее", "resourceGroup": "wash",
        }).raise_for_status().json()
        self.open_settings("Кошелёк")
        self.page.get_by_title("Редактировать", exact=True).click()
        self.page.get_by_role("combobox").last.select_option("")
        self.page.get_by_placeholder("0", exact=True).fill("77")
        with self.page.expect_response(f"**/expenses/{item['id']}") as response:
            self.button("Сохранить").click()
        self.assertEqual(response.value.json()["resourceGroup"], "")
        expect(self.page.get_by_text("-77 ₽", exact=True).first).to_be_visible()
        self.assertEqual(self.api.get("/api/owner/piggy-bank").json()["remainingInPiggyBank"], 0)

    def test_budget_movements_are_visible_once_in_selected_bank(self):
        self.api.post("/api/expenses", json={
            "title": "Расход", "amount": 100, "date": self.today,
            "category": "Прочее", "resourceGroup": "general",
        }).raise_for_status()
        self.api.post("/api/owner/incomes", json={
            "source": "Доход", "amount": 151, "date": self.today, "resourceGroup": "general",
        }).raise_for_status()
        self.open_bank("📦 Общая")
        self.page.get_by_text("История операций", exact=False).click()
        for label in ("Расход бюджета", "Доход бюджета"):
            expect(self.page.get_by_text(label, exact=True)).to_have_count(1)
        expect(self.page.get_by_title("Удалить операцию", exact=False)).to_have_count(0)
        self.page.reload()
        self.open_settings("Архив")
        self.button("Копилка (2)").click()
        for label in ("Расход бюджета", "Доход бюджета"):
            expect(self.page.get_by_text(label, exact=True)).to_have_count(1)

    def test_slow_previous_tab_does_not_replace_selected_reconciliation(self):
        for group in ("wash", "detailing"):
            self.api.post("/api/owner/piggy-bank/deposit", json={
                "resourceGroup": group, "amount": 151, "date": self.today,
            }).raise_for_status()
        self.button("Копилка").click()
        held = []
        self.page.route("**/piggy-bank/daily?*resource_group=wash", lambda route: held.append(route))
        with self.page.expect_request("**/piggy-bank/daily?*resource_group=wash"):
            self.button("🚗 Мойка").click()
        self.button("✨ Детейлинг").click()
        daily = self.button_by_daily_header()
        expect(daily).to_contain_text("Детейлинг")
        with self.page.expect_response("**/piggy-bank/daily?*resource_group=wash"):
            self.serve(held[0])
        self.page.wait_for_load_state("networkidle")
        expect(daily).not_to_contain_text("Мойка", timeout=1000)

    def test_owner_payment_refresh_uses_selected_dates(self):
        self.button("Зарплаты").click()
        self.button("Свои").click()
        iso = "-".join(reversed(self.today.split(".")))
        self.page.locator('input[type="date"]').first.fill(iso)
        self.page.locator('input[type="date"]').last.fill(iso)
        self.page.get_by_title("Перейти к выплате остатка").filter(has_text="50,75 ₽").first.click()
        amount = self.page.get_by_placeholder("Сумма", exact=True)
        with self.subTest("kopecks"):
            self.assertEqual(amount.input_value(), "50.75")
        amount.fill("5.25")
        with self.page.expect_request("**/owners/salary-detail?*") as reload_request, \
                self.page.expect_request("**/owners/pay-salary") as payout:
            amount.locator("..").get_by_role("button", name="Выплатить").click()
        with self.subTest("payout period"):
            self.assertEqual(payout.value.post_data_json["dateFrom"], iso)
            self.assertEqual(payout.value.post_data_json["dateTo"], iso)
        self.assertIn(f"date_from={iso}", reload_request.value.url)
        self.assertIn(f"date_to={iso}", reload_request.value.url)
        expect(self.page.get_by_title("Перейти к выплате остатка").filter(has_text="45,5 ₽").first).to_be_visible()

    def test_owner_cards_follow_saved_weights_and_keep_previous_recipients(self):
        from app.database import SessionLocal
        from app.models import StaffUser

        with SessionLocal.begin() as db:
            for owner in db.scalars(select(StaffUser).where(StaffUser.role == "owner")):
                if owner.login == "owner":
                    owner.name = "Прежний"
                else:
                    owner.active = False
            for name in ("Первый", "Второй", "Запасной"):
                db.add(StaffUser(id=name, name=name, login=name, password_hash="unused", role="owner"))
        path = "/api/settings/owner/payout"
        selected = [{"ownerId": name, "weight": 1} for name in ("Первый", "Второй")]
        self.api.put(path, json={"weights": selected}).raise_for_status()
        self.button("Зарплаты").click()
        cards = self.page.get_by_role("switch").filter(visible=True)
        previous = self.page.get_by_role("switch", name="Работает как мастер: Прежний")
        expect(cards).to_have_count(2)
        expect(previous).not_to_be_visible()
        self.button("Другие владельцы (2)").click()
        expect(cards).to_have_count(4)
        expect(previous).to_be_visible()
        expect(self.page.get_by_title("Перейти к выплате остатка").filter(has_text="50,75 ₽")).to_be_visible()
        self.button("Другие владельцы (2)").click()
        self.page.get_by_role("spinbutton", name="Вес доли: Запасной").fill("1")
        expect(cards).to_have_count(2)
        self.button("Сохранить веса").click()
        expect(cards).to_have_count(3)

        self.page.reload()
        self.page.route("**" + path, lambda route: route.fulfill(status=503, json={"detail": "Вес недоступен"}))
        self.button("Зарплаты").click()
        expect(self.button("Повторить загрузку весов")).to_be_visible()
        expect(self.button("Сохранить веса")).to_have_count(0)
        self.page.unroute("**" + path)
        self.button("Повторить загрузку весов").click()
        expect(cards).to_have_count(3)

        self.page.reload()
        self.open_settings("История записей")
        self.page.get_by_text("Проверка начислений", exact=True).click()
        self.page.get_by_role("button").filter(has_text="Прежний (к выплате)").click()
        expect(previous).to_be_visible()
        expect(self.page.locator('[id^="archive-hl-owner-"]')).to_contain_text("Прежний")
        for name in ("Первый", "Второй", "Запасной"):
            self.page.get_by_role("spinbutton", name=f"Вес доли: {name}").fill("0")
        with self.page.expect_response("**" + path) as reset:
            self.button("Сохранить веса").click()
        self.assertEqual(reset.value.json()["weights"], [])
        expect(self.page.get_by_text("Поровну", exact=True)).to_have_count(4)
        expect(cards).to_have_count(4)


if __name__ == "__main__":
    unittest.main()
