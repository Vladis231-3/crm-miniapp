"""Проверка количества запросов копилки на заказах без снимка распределения."""

from sqlalchemy import event

from tests.test_money_fixes import MoneyFixTestBase


class PiggyQueryBudgetTests(MoneyFixTestBase):
    def test_legacy_bookings_share_owner_and_material_queries(self):
        from app.database import SessionLocal, engine
        from app.models import Booking, BookingWorker, Service, StockItem

        client_id, phone = self._create_client()
        with SessionLocal() as db:
            db.add(
                StockItem(
                    id="chemical",
                    name="Шампунь",
                    qty=40,
                    unit="л",
                    unit_price=100,
                    category="Расходники",
                )
            )
            db.get(Service, "s1").materials = [{"stockItemId": "chemical", "qty": 1}]
            db.commit()

        def add_bookings(start, end):
            with SessionLocal() as db:
                for index in range(start, end):
                    db.add(
                        Booking(
                            id=f"legacy-{index}",
                            client_id=client_id,
                            client_name="Клиент",
                            client_phone=phone,
                            service_id="s1",
                            service="Мойка",
                            date="10.12.2026",
                            time="10:00",
                            duration=60,
                            price=10000,
                            status="completed",
                            box="Бокс 1",
                            payment_type="cash",
                            payment_settled=index % 2 == 0,
                            worker_links=[
                                BookingWorker(
                                    worker_id="w1", worker_name="Иван", percent=30
                                )
                            ],
                        )
                    )
                db.commit()

        def measure(size):
            queries = []

            def count_select(conn, cursor, statement, params, context, many):
                if statement.startswith("SELECT"):
                    queries.append(statement)

            event.listen(engine, "before_cursor_execute", count_select)
            try:
                response = self.client.get(
                    "/api/owner/piggy-bank",
                    headers=self._auth_headers(self.owner_token),
                )
            finally:
                event.remove(engine, "before_cursor_execute", count_select)

            self.assertEqual(response.status_code, 200, response.text)
            data = response.json()
            # Материалы списываются до расчёта 30% мастера и 24% копилки.
            self.assertEqual(data["wash"]["totalMaster"], size * 2970)
            unpaid = [item for item in data["notInPiggy"] if item["reason"] == "unpaid"]
            self.assertEqual(len(unpaid), size // 2)
            self.assertEqual({row["amount"] for row in unpaid}, {2376})
            return len(queries)

        add_bookings(0, 2)
        small = measure(2)
        add_bookings(2, 30)
        large = measure(30)
        self.assertLessEqual(large, small + 1)
