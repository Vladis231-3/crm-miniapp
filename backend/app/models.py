from __future__ import annotations

import json
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    DDL,
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    event,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from .database import Base

OWNER_PROFIT_PENDING = "pending"
OWNER_PROFIT_PAID = "paid"


def utc_now() -> datetime:
    return datetime.now(UTC)


class Client(Base):
    __tablename__ = "clients"
    __table_args__ = (
        Index("ix_clients_phone", "phone"),
        Index("ix_clients_directory", "deleted_at", "updated_at", "created_at", "id"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    telegram_id: Mapped[str | None] = mapped_column(
        String(64), unique=True, nullable=True
    )
    name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(64))
    car: Mapped[str] = mapped_column(String(120), default="")
    plate: Mapped[str] = mapped_column(String(32), default="")
    plate_type: Mapped[str] = mapped_column(String(16), default="russian")
    notes: Mapped[str] = mapped_column(Text, default="")
    debt_balance: Mapped[int] = mapped_column(Integer, default=0)
    admin_rating: Mapped[int] = mapped_column(Integer, default=0)
    admin_note: Mapped[str] = mapped_column(Text, default="")
    referral_source: Mapped[str] = mapped_column(String(64), default="")
    deposit_active: Mapped[bool] = mapped_column(Boolean, default=False)
    deposit_monthly: Mapped[int] = mapped_column(Integer, default=0)
    deposit_start_month: Mapped[str] = mapped_column(String(16), default="")
    deposit_plan: Mapped[str] = mapped_column(String(16), default="fee")
    deposit_washes_included: Mapped[int] = mapped_column(Integer, default=0)
    deposit_washes_carryover: Mapped[bool] = mapped_column(Boolean, default=False)
    deposit_min_balance: Mapped[int] = mapped_column(Integer, default=0)
    deposit_billing_day: Mapped[int] = mapped_column(Integer, default=1)
    deposit_wash_price: Mapped[int] = mapped_column(Integer, default=0)
    registered: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    # Скрытие в справочнике. Не использовать как признак удаления.
    archived_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    bookings: Mapped[list[Booking]] = relationship(back_populates="client")


# Оклад мастера за один выход на смену по умолчанию (₽)
DEFAULT_SHIFT_PAY = 1000


class _StaffRoles(TypeDecorator[list[str]]):
    """Старые PostgreSQL-базы хранят массив ролей в столбце TEXT."""

    impl = JSON
    cache_ok = True

    def process_result_value(self, value, dialect) -> list[str]:
        if isinstance(value, str):
            value = json.loads(value)
        if value is None:
            return []
        if not isinstance(value, list) or not all(isinstance(role, str) for role in value):
            raise ValueError("Некорректный список дополнительных ролей сотрудника")
        return value


class StaffUser(Base):
    __tablename__ = "staff_users"
    __table_args__ = (Index("ix_staff_users_telegram_chat_id", "telegram_chat_id"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    login: Mapped[str] = mapped_column(String(64), unique=True)
    password_hash: Mapped[str] = mapped_column(String(512))
    role: Mapped[str] = mapped_column(String(32))
    name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(64), default="")
    email: Mapped[str] = mapped_column(String(160), default="")
    city: Mapped[str] = mapped_column(String(120), default="")
    experience: Mapped[str] = mapped_column(String(120), default="")
    specialty: Mapped[str] = mapped_column(String(255), default="")
    about: Mapped[str] = mapped_column(Text, default="")
    telegram_chat_id: Mapped[str] = mapped_column(String(64), default="")
    is_primary_owner: Mapped[bool] = mapped_column(Boolean, default=False)
    two_factor_code_hash: Mapped[str | None] = mapped_column(String(128), nullable=True)
    two_factor_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    failed_login_attempts: Mapped[int] = mapped_column(Integer, default=0)
    login_locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    extra_roles: Mapped[list[str]] = mapped_column(_StaffRoles(), default=list)
    default_percent: Mapped[float] = mapped_column(Numeric(8, 5, asdecimal=False), default=0)
    salary_base: Mapped[int] = mapped_column(Integer, default=0)
    salary_per_shift: Mapped[int] = mapped_column(Integer, default=DEFAULT_SHIFT_PAY)
    available: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )

    assignments: Mapped[list[BookingWorker]] = relationship(back_populates="worker")
    penalties: Mapped[list[Penalty]] = relationship(
        back_populates="worker",
        foreign_keys="Penalty.worker_id",
    )
    payroll_entries: Mapped[list[PayrollEntry]] = relationship(
        back_populates="worker",
        foreign_keys="PayrollEntry.worker_id",
    )
    incomes: Mapped[list[Income]] = relationship(back_populates="created_by")


class Service(Base):
    __tablename__ = "services"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    category: Mapped[str] = mapped_column(String(120))
    price: Mapped[int] = mapped_column(Integer)
    duration: Mapped[int] = mapped_column(Integer)
    resource_group: Mapped[str] = mapped_column(String(64), default="wash")
    wash_type: Mapped[str] = mapped_column(String(32), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    material_consumption: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_fixed_master: Mapped[bool] = mapped_column(Boolean, default=False)
    master_pay_type: Mapped[str] = mapped_column(String(16), default="")
    master_pay_value: Mapped[int] = mapped_column(Integer, default=0)
    piggy_pay_type: Mapped[str] = mapped_column(String(16), default="")
    piggy_pay_value: Mapped[int] = mapped_column(Integer, default=0)
    owner_pay_type: Mapped[str] = mapped_column(String(16), default="")
    owner_pay_value: Mapped[int] = mapped_column(Integer, default=0)
    owner_split_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    materials: Mapped[list[dict]] = mapped_column(JSON, default=list)
    split_order: Mapped[list[str]] = mapped_column(JSON, default=list)
    piggy_target: Mapped[str] = mapped_column(String(16), default="")


class Box(Base):
    __tablename__ = "boxes"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    resource_group: Mapped[str] = mapped_column(String(64), default="wash")
    price_per_hour: Mapped[int] = mapped_column(Integer)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    description: Mapped[str] = mapped_column(Text, default="")


class ScheduleEntry(Base):
    __tablename__ = "schedule_entries"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    day_index: Mapped[int] = mapped_column(Integer)
    day_label: Mapped[str] = mapped_column(String(8))
    open_time: Mapped[str] = mapped_column(String(8))
    close_time: Mapped[str] = mapped_column(String(8))
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class Outsourcer(Base):
    """Внешний исполнитель: не сотрудник, в зарплатах и входе не участвует."""

    __tablename__ = "outsourcers"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    phone: Mapped[str] = mapped_column(String(64), default="")
    note: Mapped[str | None] = mapped_column(Text, nullable=True, default=None)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class Booking(Base):
    __tablename__ = "bookings"
    __table_args__ = (
        Index("ix_bookings_status_deleted", "status", "deleted_at"),
        Index("ix_bookings_date", "date"),
        Index("ix_bookings_client_id", "client_id"),
        Index("ix_bookings_box_date_time", "box", "date", "time"),
        # T3: бэкстоп гонки check-then-act (_ensure_booking_has_no_conflicts).
        # Точный старт слота; предикат = BOOKING_ACTIVE_STATUSES (история слот
        # не блокирует). Оверлапы с разным стартом ловит app-проверка.
        # NULL не конфликтуют — ключ идемпотентности опционален.
        Index("ux_bookings_op_key", "op_key", unique=True),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    client_id: Mapped[str] = mapped_column(String(64), ForeignKey("clients.id", ondelete="CASCADE"))
    client_name: Mapped[str] = mapped_column(String(120))
    client_phone: Mapped[str] = mapped_column(String(64))
    service: Mapped[str] = mapped_column(String(120))
    service_id: Mapped[str] = mapped_column(String(36))
    date: Mapped[str] = mapped_column(String(16))
    time: Mapped[str] = mapped_column(String(8))
    duration: Mapped[int] = mapped_column(Integer)
    price: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32))
    box: Mapped[str] = mapped_column(String(120))
    payment_type: Mapped[str] = mapped_column(String(32))
    payment_settled: Mapped[bool] = mapped_column(Boolean, default=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    car: Mapped[str | None] = mapped_column(String(120), nullable=True)
    plate: Mapped[str | None] = mapped_column(String(32), nullable=True)
    plate_type: Mapped[str | None] = mapped_column(String(16), nullable=True)
    services: Mapped[list[dict]] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    materials_written_off: Mapped[bool] = mapped_column(Boolean, default=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    money_split_overrides: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=None)
    # Замороженный авто-сплит на момент завершения ({"v": 1, ...поля сплита}).
    # Смена настроек услуги не переписывает историю; ручная правка обновляет.
    money_split_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=None)

    # Google Calendar интеграция (бот -> Google).
    google_event_id: Mapped[str | None] = mapped_column(String(256), nullable=True, default=None)
    google_updated_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    # Идентификаторы событий по каждому подключённому календарю:
    # {connection_id: event_id}. google_event_id дублирует событие первого
    # (основного) календаря для совместимости.
    google_event_ids: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=None)

    # Источник записи: "bot" (Telegram-миниапп), "google" (Google Calendar),
    # "manual" (создана вручную в админке). NULL — исторические записи.
    source: Mapped[str | None] = mapped_column(String(32), nullable=True, default=None)

    # T3: ключ идемпотентности создания (clientRequestId). Повтор с тем же
    # ключом возвращает существующую запись вместо дубликата.
    op_key: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)

    # «Откуда о нас узнал» — на уровне визита (дублируется в карточку клиента).

    # «Откуда о нас узнал» — на уровне визита (дублируется в карточку клиента).
    referral_source: Mapped[str] = mapped_column(String(64), default="")
    # Повторный визит (клиент уже был раньше).
    is_repeat_visit: Mapped[bool] = mapped_column(Boolean, default=False)

    # Причина отмены / неявки (код из CANCEL_REASON_CODES) и свободный комментарий.
    cancel_reason: Mapped[str] = mapped_column(String(32), default="")
    cancel_comment: Mapped[str] = mapped_column(Text, default="")
    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    cancelled_by: Mapped[str] = mapped_column(String(64), default="")

    # Аутсорс основной услуги: сумма уходит исполнителю до деления остатка.
    is_outsource: Mapped[bool] = mapped_column(Boolean, default=False)
    outsource_amount: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    outsourcer_id: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)

    client: Mapped[Client] = relationship(back_populates="bookings")
    worker_links: Mapped[list[BookingWorker]] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan",
    )
    additional_services: Mapped[list[BookingAdditionalService]] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan",
    )
    materials: Mapped[list[BookingMaterial]] = relationship(
        back_populates="booking",
        cascade="all, delete-orphan",
    )


class BookingWorker(Base):
    __tablename__ = "booking_workers"
    __table_args__ = (
        Index("ix_booking_workers_booking_id", "booking_id"),
        Index("ix_booking_workers_worker_id", "worker_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    booking_id: Mapped[str] = mapped_column(String(64), ForeignKey("bookings.id", ondelete="CASCADE"))
    worker_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id", ondelete="CASCADE"))
    worker_name: Mapped[str] = mapped_column(String(120))
    percent: Mapped[float] = mapped_column(Numeric(8, 5, asdecimal=False))
    pay_type: Mapped[str] = mapped_column(String(16), default="percent")
    fixed_amount: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    override_earned: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)

    booking: Mapped[Booking] = relationship(back_populates="worker_links")
    worker: Mapped[StaffUser] = relationship(back_populates="assignments")


class BookingAdditionalService(Base):
    __tablename__ = "booking_additional_services"
    __table_args__ = (Index("ix_bas_booking_id", "booking_id"),)

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    booking_id: Mapped[str] = mapped_column(String(64), ForeignKey("bookings.id", ondelete="CASCADE"))
    service_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    name: Mapped[str] = mapped_column(String(120))
    price: Mapped[int] = mapped_column(Integer)
    duration: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    price_mode: Mapped[str] = mapped_column(String(8), default="add")
    is_outsource: Mapped[bool] = mapped_column(Boolean, default=False)
    outsource_amount: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    outsourcer_id: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    booking: Mapped[Booking] = relationship(back_populates="additional_services")
    worker_links: Mapped[list[AdditionalServiceWorker]] = relationship(
        back_populates="additional_service",
        cascade="all, delete-orphan",
    )


class BookingMaterial(Base):
    __tablename__ = "booking_materials"
    __table_args__ = (Index("ix_booking_materials_booking_id", "booking_id"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    booking_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("bookings.id", ondelete="CASCADE")
    )
    stock_item_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("stock_items.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(120))
    qty: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(16))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    booking: Mapped[Booking] = relationship(back_populates="materials")
    stock_item: Mapped[StockItem | None] = relationship()


class AdditionalServiceWorker(Base):
    __tablename__ = "additional_service_workers"
    __table_args__ = (
        Index("ix_asvc_workers_service_id", "additional_service_id"),
        Index("ix_asvc_workers_worker_id", "worker_id", "additional_service_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    additional_service_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("booking_additional_services.id", ondelete="CASCADE")
    )
    worker_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id", ondelete="CASCADE"))
    worker_name: Mapped[str] = mapped_column(String(120))
    percent: Mapped[int] = mapped_column(Integer)
    pay_type: Mapped[str] = mapped_column(String(16), default="percent")
    fixed_amount: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)

    additional_service: Mapped[BookingAdditionalService] = relationship(back_populates="worker_links")
    worker: Mapped[StaffUser] = relationship()


class PollingUpdate(Base):
    """Учёт update_id без текста успешно обработанных сообщений."""
    __tablename__ = "polling_updates"
    __table_args__ = (Index("ix_polling_updates_status_updated", "status", "updated_at"),)

    id: Mapped[str] = mapped_column(String(96), primary_key=True)
    status: Mapped[str] = mapped_column(String(16))
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    lease: Mapped[str | None] = mapped_column(String(32), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    error_type: Mapped[str | None] = mapped_column(String(120), nullable=True)
    payload: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=None)


class ContactRequest(Base):
    """Входящие заявки хранятся независимо от доставки Telegram и очистки уведомлений."""
    __tablename__ = "contact_requests"
    __table_args__ = (Index("ix_contact_requests_created", "created_at", "id"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    source: Mapped[str] = mapped_column(String(32))
    name: Mapped[str] = mapped_column(String(100))
    phone: Mapped[str] = mapped_column(String(32))
    service: Mapped[str] = mapped_column(String(120))
    message: Mapped[str] = mapped_column(Text)
    delivery_ids: Mapped[list[str]] = mapped_column(JSON, default=list)
    op_key: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True)


# В Supabase у новых таблиц могут быть автоматические права для Data API.
# Формы и очередь обслуживаются через FastAPI. Ограничиваем их при CREATE
# в той же транзакции. Существующие таблицы и пользовательские политики
# при повторном запуске не затрагиваются.
_PRIVATE_INBOX = DDL("""
DO $crm$
BEGIN
    IF pg_catalog.to_regrole('supabase_admin') IS NOT NULL
       AND pg_catalog.to_regrole('anon') IS NOT NULL
       AND pg_catalog.to_regrole('authenticated') IS NOT NULL THEN
        REVOKE ALL ON TABLE %(fullname)s FROM PUBLIC, anon, authenticated;
        ALTER TABLE %(fullname)s ENABLE ROW LEVEL SECURITY;
    END IF;
END;
$crm$
""").execute_if(dialect="postgresql")

for _inbox in (ContactRequest, PollingUpdate):
    event.listen(_inbox.__table__, "after_create", _PRIVATE_INBOX)


class Notification(Base):
    __tablename__ = "notifications"
    __table_args__ = (
        Index("ix_notifications_recipient", "recipient_role", "recipient_id"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    recipient_role: Mapped[str] = mapped_column(String(32))
    recipient_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    message: Mapped[str] = mapped_column(Text)
    read: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )


class StockCategory(Base):
    __tablename__ = "stock_categories"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    parent_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("stock_categories.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    children: Mapped[list[StockCategory]] = relationship(
        back_populates="parent",
        cascade="all, delete-orphan",
    )
    parent: Mapped[StockCategory | None] = relationship(
        back_populates="children",
        remote_side="StockCategory.id",
    )


class StockItem(Base):
    __tablename__ = "stock_items"
    __table_args__ = (Index("ux_stock_items_op_key", "op_key", unique=True),)
    op_key: Mapped[str | None] = mapped_column(String(64), nullable=True)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    qty: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(16))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    category: Mapped[str] = mapped_column(String(120))
    category_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("stock_categories.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )


class Expense(Base):
    __tablename__ = "expenses"
    __table_args__ = (
        Index("ix_expenses_date", "date"),
        Index("ix_expenses_booking_id", "booking_id"),
        Index("ux_expenses_op_key", "op_key", unique=True),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    title: Mapped[str] = mapped_column(String(255))
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    category: Mapped[str] = mapped_column(String(120))
    date: Mapped[str] = mapped_column(String(16))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    resource_group: Mapped[str] = mapped_column(String(64), default="wash")
    booking_id: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    # T3: ключ идемпотентности создания (clientRequestId), см. Booking.op_key.
    op_key: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )


class StockWriteOff(Base):
    __tablename__ = "stock_write_offs"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    stock_item_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("stock_items.id", ondelete="SET NULL"), nullable=True
    )
    stock_item_name: Mapped[str] = mapped_column(String(120))
    qty: Mapped[float] = mapped_column(Float)
    unit: Mapped[str] = mapped_column(String(16))
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    total_cost: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    source: Mapped[str] = mapped_column(String(32), default="manual")
    booking_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    booking_service: Mapped[str | None] = mapped_column(String(120), nullable=True)
    booking_client_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    booking_date: Mapped[str | None] = mapped_column(String(16), nullable=True)
    booking_worker_names: Mapped[str | None] = mapped_column(String(300), nullable=True)
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )


class Penalty(Base):
    __tablename__ = "penalties"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    worker_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id"))
    owner_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id"))
    title: Mapped[str] = mapped_column(String(160))
    reason: Mapped[str] = mapped_column(Text)
    amount: Mapped[int] = mapped_column(Integer, default=0)
    score: Mapped[int] = mapped_column(Integer, default=5)
    active_until: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    revoked_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )

    worker: Mapped[StaffUser] = relationship(
        back_populates="penalties",
        foreign_keys=[worker_id],
    )


class PayrollEntry(Base):
    __tablename__ = "payroll_entries"
    __table_args__ = (Index("ix_payroll_entries_worker_id", "worker_id"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    worker_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id"))
    actor_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id"))
    actor_role: Mapped[str] = mapped_column(String(32))
    kind: Mapped[str] = mapped_column(String(32))
    is_owner_distribution: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    note: Mapped[str] = mapped_column(Text, default="")
    expense_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    income_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # Дата периода (DD.MM.YYYY), к которому относится операция (если задана —
    # операция учитывается в зарплате выбранного периода, а не по дате создания).
    entry_date: Mapped[str | None] = mapped_column(String(10), nullable=True)
    # Ключ идемпотентности выплаты (clientRequestId): защищает от двойной
    # выплаты при повторной отправке формы. Nullable + unique index.
    request_key: Mapped[str | None] = mapped_column(
        String(64), nullable=True, unique=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    worker: Mapped[StaffUser] = relationship(
        back_populates="payroll_entries",
        foreign_keys=[worker_id],
    )


class TelegramLinkCode(Base):
    __tablename__ = "telegram_link_codes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    code: Mapped[str] = mapped_column(String(16), unique=True, index=True)
    staff_id: Mapped[str] = mapped_column(String(64), ForeignKey("staff_users.id"))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class AppSetting(Base):
    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(String(120), primary_key=True)
    # Формы и параметры сохраняют словарь, история проверок смены — список.
    value: Mapped[dict[str, Any] | list[dict[str, Any]]] = mapped_column(JSON)

    @property
    def mapping(self) -> dict[str, Any]:
        if not isinstance(self.value, dict):
            raise TypeError(f"Ожидался словарь настроек {self.key}")
        return self.value


class UploadedFile(Base):
    __tablename__ = "uploaded_files"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    mime_type: Mapped[str] = mapped_column(String(100))
    data: Mapped[bytes] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class DataConsent(Base):
    __tablename__ = "data_consent"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    telegram_id: Mapped[str] = mapped_column(String(64), unique=True)
    consented_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)


class Income(Base):
    __tablename__ = "incomes"
    __table_args__ = (
        Index("ix_incomes_date", "date"),
        Index("ux_incomes_op_key", "op_key", unique=True),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    source: Mapped[str] = mapped_column(String(255))
    note: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("staff_users.id")
    )
    date: Mapped[str] = mapped_column(String(16))
    resource_group: Mapped[str] = mapped_column(String(64), default="wash")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )

    # T3: ключ идемпотентности создания (clientRequestId), см. Booking.op_key.
    op_key: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)

    created_by: Mapped[StaffUser] = relationship(back_populates="incomes")


class WeeklyArchive(Base):
    __tablename__ = "weekly_archives"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    week_start: Mapped[str] = mapped_column(String(16))
    week_end: Mapped[str] = mapped_column(String(16))
    total_revenue: Mapped[int] = mapped_column(Integer, default=0)
    total_income: Mapped[int] = mapped_column(Integer, default=0)
    total_expense: Mapped[int] = mapped_column(Integer, default=0)
    booking_count: Mapped[int] = mapped_column(Integer, default=0)
    income_count: Mapped[int] = mapped_column(Integer, default=0)
    expense_count: Mapped[int] = mapped_column(Integer, default=0)
    piggy_bank_balance: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class PiggyBankTransaction(Base):
    __tablename__ = "piggy_bank_transactions"
    __table_args__ = (
        Index("ix_piggy_booking_id", "booking_id"),
        Index("ix_piggy_date", "date"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    booking_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("bookings.id", ondelete="SET NULL"), nullable=True
    )
    expense_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("expenses.id", ondelete="CASCADE"),
        nullable=True, unique=True, index=True,
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    transaction_type: Mapped[str] = mapped_column(String(32))
    purpose: Mapped[str] = mapped_column(String(255))
    material_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    material_cost: Mapped[Decimal | None] = mapped_column(Numeric(18, 2), nullable=True)
    date: Mapped[str] = mapped_column(String(16))
    # Дефолт wash = DEFAULT_RESOURCE_GROUP. Все 8 мест создания в коде
    # передают resource_group явно; дефолт — страховка, а не логика.
    resource_group: Mapped[str] = mapped_column(String(64), default="wash")
    spent_by_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("staff_users.id", ondelete="SET NULL"), nullable=True
    )
    spent_by_name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    # Ключ идемпотентности (clientRequestId): защищает от двойного списания
    # при дабл-клике / ретрае сети. Nullable + unique index, как у PayrollEntry.
    request_key: Mapped[str | None] = mapped_column(
        String(64), nullable=True, unique=True, index=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )


class DepositTransaction(Base):
    __tablename__ = "deposit_transactions"
    __table_args__ = (
        Index("ux_deposit_tx_op_key", "op_key", unique=True),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    client_id: Mapped[str] = mapped_column(
        String(64), index=True
    )
    date: Mapped[str] = mapped_column(String(16))
    transaction_type: Mapped[str] = mapped_column(String(32))
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    balance_after: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    description: Mapped[str] = mapped_column(String(255), default="")
    booking_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_by_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    # T5: ключ идемпотентности (clientRequestId), см. Booking.op_key.
    op_key: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    op_fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True, default=None)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class DepositMonth(Base):
    __tablename__ = "deposit_months"
    __table_args__ = (
        # T5: повторное закрытие месяца — replay существующей строки.
        Index("ux_deposit_month_client_month", "client_id", "month", unique=True),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    client_id: Mapped[str] = mapped_column(String(64), index=True)
    month: Mapped[str] = mapped_column(String(16))
    # T5: точные деньги вместо Float (миграция 2026-10-депозит; на SQLite
    # приложение квантует через money() на записи/чтении).
    subscription: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal(0))
    wash_total: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal(0))
    balance_after: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=Decimal(0))
    carryover_washes: Mapped[int] = mapped_column(Integer, default=0)
    wash_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    wash_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class OwnerProfitShare(Base):
    __tablename__ = "owner_profit_shares"
    __table_args__ = (Index("ix_owner_shares_booking_id", "booking_id"),)

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    booking_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("bookings.id", ondelete="CASCADE")
    )
    owner_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("staff_users.id", ondelete="CASCADE")
    )
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    status: Mapped[str] = mapped_column(String(16), default=OWNER_PROFIT_PENDING)
    date: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    paid_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    # У старых выплат связь может быть неизвестна. Не восстанавливаем её
    # по близости времени или совпадению сумм.
    payout_entry_id: Mapped[str | None] = mapped_column(
        String(64), ForeignKey("payroll_entries.id"), nullable=True, index=True
    )


class DataCleanupBatch(Base):
    """Пакет выборочной очистки БД за период (мягкое удаление + корзина 30 дней)."""

    __tablename__ = "data_cleanup_batches"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    created_by_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    mode: Mapped[str] = mapped_column(String(16), default="range")
    date_from: Mapped[str | None] = mapped_column(String(16), nullable=True)
    date_to: Mapped[str | None] = mapped_column(String(16), nullable=True)
    older_than_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    entities: Mapped[list[str]] = mapped_column(JSON, default=list)
    counts: Mapped[dict] = mapped_column(JSON, default=dict)
    total: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    restored_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    purged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(32), default="active")


class TrashItem(Base):
    """Индекс корзины: связь пакета очистки с конкретной мягко-удалённой строкой."""

    __tablename__ = "trash_items"
    __table_args__ = (
        Index("ix_trash_batch", "batch_id"),
        Index("ix_trash_entity", "entity_type", "entity_id"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    batch_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("data_cleanup_batches.id", ondelete="CASCADE")
    )
    entity_type: Mapped[str] = mapped_column(String(32))
    entity_id: Mapped[str] = mapped_column(String(64))
    label: Mapped[str] = mapped_column(String(255), default="")
    item_date: Mapped[str | None] = mapped_column(String(16), nullable=True)
    deleted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    restored_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    purged_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class AuditLog(Base):
    """Аудит owner-опасных и security-чувствительных действий (T1.2).

    Строка пишется в той же транзакции, что и действие (откат действия
    откатывает и запись). Новая таблица создаётся через create_all,
    ALTER существующих таблиц не требуется.
    """

    __tablename__ = "audit_log"
    __table_args__ = (
        Index("ix_audit_log_created_at", "created_at"),
        Index("ix_audit_log_action", "action"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    actor_id: Mapped[str] = mapped_column(String(64), default="")
    actor_role: Mapped[str] = mapped_column(String(32), default="")
    action: Mapped[str] = mapped_column(String(64))
    object_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    object_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    detail: Mapped[str] = mapped_column(String(500), default="")


class PiggyDeletion(Base):
    __tablename__ = "piggy_deletions"

    audit_id: Mapped[str] = mapped_column(
        ForeignKey("audit_log.id", ondelete="CASCADE"), primary_key=True
    )
    snapshot: Mapped[dict[str, Any]] = mapped_column(JSON)
    restored_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class SchemaMigration(Base):
    """Реестр применённых схема-миграций (T2.1).

    Одна строка = одна успешно применённая версия. Warm-старт пропускает
    тело рантайм-миграций, если baseline уже записан. Downgrade отдельных
    версий не поддерживается (DDL частично необратим) — откат только
    restore из pre-migration dump, см. runtime_migrations.downgrade().
    """

    __tablename__ = "schema_migrations"

    version: Mapped[str] = mapped_column(String(128), primary_key=True)
    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class Outbox(Base):
    """Очередь синхронизации Google Calendar и уведомлений Telegram.

    Строка пишется в ТОЙ ЖЕ транзакции, что и бизнес-операция: откат операции
    откатывает и задание (нет «событие ушло, записи нет» и наоборот).
    Ограниченная по времени блокировка защищает от параллельной отправки.
    При сбое между ответом Telegram и фиксацией статуса возможен повтор.
    """

    __tablename__ = "outbox"
    __table_args__ = (
        Index("ix_outbox_status_retry", "status", "next_retry_at"),
        Index("ix_outbox_booking_id", "booking_id"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    # Коалесцирование: одна pending-строка на (сущность, действие).
    op_key: Mapped[str] = mapped_column(String(128), unique=True)
    kind: Mapped[str] = mapped_column(String(32))
    booking_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(16), default="pending")
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    next_retry_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    locked_by: Mapped[str | None] = mapped_column(String(64), nullable=True)
    locked_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True, default=None
    )
    last_error: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )


class PiggyCashCount(Base):
    """Фактический остаток кассы копилки на конец дня.

    Владелец вечером считает наличные в ящике мойки/детейлинга и вносит сумму;
    карточка «Сверка по дням» сравнивает её с расчётным остатком копилки на эту
    дату и сразу показывает расхождение. Одна запись на пару (дата, копилка) —
    повторное сохранение обновляет факт, а не плодит дубли.
    """

    __tablename__ = "piggy_cash_counts"
    __table_args__ = (
        UniqueConstraint("date", "resource_group", name="ux_piggy_cash_count"),
        Index("ix_piggy_cash_count_date", "date"),
    )

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    date: Mapped[str] = mapped_column(String(16))
    resource_group: Mapped[str] = mapped_column(String(64))
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2))
    note: Mapped[str] = mapped_column(String(255), default="")
    created_by_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, onupdate=utc_now
    )
