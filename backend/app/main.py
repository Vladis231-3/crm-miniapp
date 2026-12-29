from __future__ import annotations

import asyncio
import base64
import json as _json_stdlib
import logging
import os
import re
import secrets
import sys
import time as time_module
import zlib
from collections.abc import Callable, Iterable, Sequence
from collections.abc import Set as AbstractSet
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace
from dataclasses import field as dataclass_field
from datetime import UTC, date, datetime, timedelta, timezone, tzinfo
from decimal import Decimal
from functools import lru_cache
from http.client import HTTPException as HTTPClientError
from itertools import chain, islice
from math import isfinite
from pathlib import Path
from threading import Event, Lock, Thread
from typing import TYPE_CHECKING, Annotated, Any, Literal
from typing import cast as type_cast
from uuid import uuid4

from fastapi import (
    BackgroundTasks,
    Depends,
    FastAPI,
    Header,
    HTTPException,
    Query,
    Request,
    UploadFile,
    status,
)
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response
from pydantic import ValidationError
from sqlalchemy import (
    ColumnElement,
    DateTime,
    Numeric,
    String,
    and_,
    case,
    cast,
    func,
    inspect,
    or_,
    select,
)
from sqlalchemy import delete as sa_delete
from sqlalchemy import update as sa_update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import (
    InstrumentedAttribute,
    Session,
    defer,
    joinedload,
    load_only,
    selectinload,
)

from . import booking_changes
from .audit_log import log_action
from .authz import authorize_role
from .booking_changes import BookingBefore
from .booking_materials import (
    allocated_materials,
    is_material_expense,
    report_material_cost,
    sync_material_costs,
    validate_posted_materials,
)
from .client_archive import change_archive, phone_candidates, unique_phone_match
from .complaints import (
    COMPLAINT_DURATION_DAYS,
    COMPLAINT_PERCENT_DEDUCTION,
    COMPLAINT_THRESHOLD,
    adjusted_booking_percent,
    clamp_worker_percent,
    complaint_active_until,
    complaint_status_for_percent,
)
from .config import PERSISTENT_DATA_DIR, get_settings
from .contacts import contact_page, save_contact
from .database import Base, engine, get_db, session_scope
from .date_utils import business_timezone, parse_date_param, parse_dmy, validate_range
from .date_utils import parse_booking_wall_time as _parse_booking_datetime
from .deposit_operations import (
    flush_transaction as _flush_deposit,
)
from .deposit_operations import (
    lock_client as _lock_deposit_client,
)
from .deposit_operations import (
    replay_transaction as _deposit_replay,
)
from .deposit_operations import (
    require_active as _require_deposit_active,
)
from .deposit_operations import (
    resolve_wash_service as _resolve_wash_service,
)
from .finance import money, money_int, period_profit, salary_base_for_period
from .finance_sync import is_piggy_budget_expense, sync_expense_piggy_transaction
from .frontend_assets import FrontendAssets
from .google_calendar import (
    GOOGLE_CALENDAR_INVITES_KEY,
    GOOGLE_CALENDAR_LAST_SYNC_KEY,
    OWNER_CONNECTION_ID,
    build_auth_url,
    clear_credentials,
    clear_invites,
    clear_tokens,
    consume_invite,
    create_invite,
    delete_connection,
    exchange_code,
    extract_account_email,
    get_connection,
    is_configured,
    list_connections,
    load_credentials,
    pull_calendar_changes,
    save_credentials,
    sync_booking_to_calendar,
    upsert_connection,
)
from .migrations_extra import EXTRA_MIGRATIONS, REFERENCE_DATA_ID
from .money_formula import formula_signature, formula_tail_error
from .outbox import (
    enqueue_google_sync,
    enqueue_tg_message,
    process_outbox_batch,
    start_outbox_worker_if_configured,
)
from .piggy_reporting import DailyAmount, in_piggy_period, period_balances, piggy_day
from .piggy_rules import PiggyRule, additional_shares
from .piggy_window import (
    BOOKING_BOUND_PIGGY_TX_TYPES,
    PIGGY_BUCKET_TX_TYPES,
)
from .piggy_window import (
    live_piggy_query as _live_piggy_query,
)
from .piggy_window import (
    load_window as load_piggy_window,
)
from .record_integrity import (
    check_deposit_booking_edit,
    check_posted_split,
    lock_payable_shares,
    protect_bookings,
    protect_cleanup,
    protect_clients,
    validate_deposit_restore,
)
from .record_integrity import (
    lock_money_record as _lock_money_record,
)
from .reminder_jobs import ELIGIBLE as BOOKING_REMINDER_ELIGIBLE_STATUSES
from .reminder_jobs import locked_state, reminder_timing
from .report_queries import (
    ReportSplits,
    SplitCatalog,
    booking_split_options,
    id_batches,
    in_period,
    load_report_splits,
    load_split_catalog,
    split_service,
)
from .request_identity import check_replay, lookup_saved, request_identity
from .reset_plan import clear_operational_data
from .reset_plan import reset_preview as _owner_database_reset_preview
from .runtime_migrations import run_startup_migrations
from .session_queries import (
    INLINE_CLIENTS,
    client_count,
    client_directory,
    dashboard_budget,
    directory_page,
)
from .vercel_jobs import wake_after_write

if TYPE_CHECKING:
    from .exports import (
        GeneratedExport,
        OwnerSummaryExportData,
        OwnerSummaryReport,
        ReportPeriod,
        ReportSegment,
    )


from .error_notifier import install_error_notifying, unhandled_exception_handler
from .models import (
    DEFAULT_SHIFT_PAY,
    AdditionalServiceWorker,
    AppSetting,
    AuditLog,
    Booking,
    BookingAdditionalService,
    BookingMaterial,
    BookingWorker,
    Box,
    Client,
    DataCleanupBatch,
    DataConsent,
    DepositMonth,
    DepositTransaction,
    Expense,
    Income,
    Notification,
    Outsourcer,
    OwnerProfitShare,
    PayrollEntry,
    Penalty,
    PiggyBankTransaction,
    PiggyCashCount,
    PiggyDeletion,
    ScheduleEntry,
    Service,
    StaffUser,
    StockCategory,
    StockItem,
    StockWriteOff,
    TelegramLinkCode,
    TrashItem,
    UploadedFile,
    WeeklyArchive,
)
from .schemas import (
    DATA_CLEANUP_ENTITY_DESCRIPTIONS,
    AddAdditionalServiceRequest,
    AddBookingServiceRequest,
    AdditionalServicePayload,
    AdditionalServiceWorkerPayload,
    AdminNotificationSettings,
    AdminProfilePayload,
    AdminShiftInspectionMasterPayload,
    AdminShiftInspectionPayload,
    AdminShiftInspectionReviewRequest,
    AdminShiftInspectionSubmitRequest,
    AdminShiftInspectionSupplyPayload,
    ArchiveAdditionalServiceItem,
    ArchiveBookingItem,
    ArchiveBookingWorkerItem,
    ArchiveOwnerItem,
    ArchivePayrollItem,
    ArchiveResponse,
    ArchiveSummary,
    AuditLogListPayload,
    AuditLogPayload,
    AuthSessionPayload,
    BookingAdditionalServiceItem,
    BookingAsvcPiggyItem,
    BookingAsvcWorkerItem,
    BookingAvailabilityPayload,
    BookingAvailabilitySlotPayload,
    BookingCreateRequest,
    BookingHistoryItem,
    BookingHistoryTotals,
    BookingMaterialPayload,
    BookingMoneySplitDetail,
    BookingMoneySplitOwnerItem,
    BookingMoneySplitUpdateRequest,
    BookingMoneySplitWorkerItem,
    BookingPayload,
    BookingPiggyTxItem,
    BookingServiceItem,
    BookingStatus,
    BookingTotalsOwnerItem,
    BookingTotalsPiggyItem,
    BookingTotalsWorkerItem,
    BookingUpdateRequest,
    BookingWorkerPayload,
    BootstrapPayload,
    BoxPayload,
    ChangePasswordRequest,
    ClientArchiveRequest,
    ClientCardUpdateRequest,
    ClientCreateRequest,
    ClientProfileInput,
    ClientProfilePayload,
    ClientRegisterRequest,
    ClientSummaryPayload,
    ClientVehiclePayload,
    ConsentCheckResponse,
    ConsentRecordPayload,
    ContactPage,
    ContactPayload,
    ContactReceipt,
    ContentAboutPayload,
    ContentHeroPayload,
    ContentPayload,
    ContentServicePayload,
    DataCleanupBatchPayload,
    DataCleanupExecutePayload,
    DataCleanupPreviewItem,
    DataCleanupPreviewPayload,
    DataCleanupRequest,
    DeliveryStatus,
    DepositAdjustRequest,
    DepositMonthBreakdown,
    DepositMonthPayload,
    DepositOverview,
    DepositSettleRequest,
    DepositStats,
    DepositSubscriptionUpdateRequest,
    DepositSummaryItem,
    DepositTopUpRequest,
    DepositTransactionPayload,
    DepositWashRequest,
    EmployeeSettingPayload,
    ExpenseCreateRequest,
    ExpensePayload,
    ExpenseUpdateRequest,
    GenericMessage,
    GoogleCredentialsPayload,
    GoogleInvitePayload,
    IncomeCreateRequest,
    IncomePayload,
    IncomeUpdateRequest,
    MasterPayType,
    MoneyFlowDistribution,
    MoneyFlowDistributionOwnerItem,
    MoneyFlowDistributionWorkerItem,
    MoneyFlowEntry,
    MoneyFlowPersonItem,
    MoneyFlowResponse,
    MoneyFlowSummary,
    NotificationCreateRequest,
    NotificationPayload,
    OutsourcerCreateRequest,
    OutsourcerPayload,
    OutsourcerUpdateRequest,
    OverrideEarnedRequest,
    OwnerCompanyPayload,
    OwnerDatabaseResetApprovePayload,
    OwnerDatabaseResetApproveRequest,
    OwnerDatabaseResetExecutePayload,
    OwnerDatabaseResetExecuteRequest,
    OwnerDatabaseResetPreviewPayload,
    OwnerDatabaseResetStartPayload,
    OwnerDatabaseResetStartRequest,
    OwnerExportDeliveryPayload,
    OwnerIntegrationsPayload,
    OwnerMasterRoleRequest,
    OwnerNotificationSettings,
    OwnerPayoutSettings,
    OwnerPayType,
    OwnerProfitShareItem,
    OwnerProfitShareSummary,
    OwnerReminderDispatchPayload,
    OwnerReminderDispatchRequest,
    OwnerSalaryDetailResponse,
    OwnerSecurityPayload,
    OwnerShiftOpeningRequest,
    OwnerWeightItem,
    PaymentType,
    PayOwnerSalaryRequest,
    PayOwnerSalaryResponse,
    PayrollEntryCreateRequest,
    PayrollEntryPayload,
    PayrollEntryUpdateRequest,
    PaySalaryRequest,
    PaySalaryResponse,
    PenaltyCreateRequest,
    PenaltyPayload,
    PiggyBankAdjustRequest,
    PiggyBankDepositRequest,
    PiggyBankDetailingBreakdown,
    PiggyBankOwnPurchase,
    PiggyBankRepayRequest,
    PiggyBankResponse,
    PiggyBankSpenderDebt,
    PiggyBankTransactionPayload,
    PiggyBankWashBreakdown,
    PiggyBankWithdrawRequest,
    PiggyCashCountRequest,
    PiggyNotCountedItem,
    PiggyPayType,
    PiggyPeriodSummary,
    ReadAllNotificationsRequest,
    ResetPasswordRequest,
    RolePreviewActor,
    RolePreviewOption,
    RolePreviewRequest,
    RolePreviewState,
    SalaryBookingItem,
    SalaryDetailResponse,
    SalaryPayoutItem,
    SchedulePayload,
    ServicePayload,
    SessionBookingHistoryPayload,
    SessionClientsPayload,
    SessionPayload,
    SettingsBundlePayload,
    ShiftAttendancePayload,
    ShiftChecklistItemPayload,
    ShiftChecklistPayload,
    ShiftChecklistSubmitRequest,
    SplitPreviewAsvcPiggy,
    SplitPreviewRequest,
    SplitPreviewResponse,
    SplitPreviewStep,
    StaffLinkRequest,
    StaffLoginRequest,
    StockCategoryCreateRequest,
    StockCategoryPayload,
    StockCategoryUpdateRequest,
    StockItemCreateRequest,
    StockItemPayload,
    StockItemUpdateRequest,
    StockWriteOffPayload,
    StockWriteOffRequest,
    SwitchRoleRequest,
    TelegramBroadcastPayload,
    TelegramDeliveryResult,
    TelegramLinkCodePayload,
    TrashItemPayload,
    TrashListPayload,
    TrashPurgeRequest,
    TrashRestoreRequest,
    UpdateAdditionalServiceRequest,
    WalletResponse,
    WeeklyArchivePayload,
    WorkerBookingEarnings,
    WorkerBroadcastRequest,
    WorkerBroadcastResponse,
    WorkerCalendarBookingPayload,
    WorkerCreateRequest,
    WorkerNotificationSettings,
    WorkerPayload,
    WorkerPayrollBookingPayload,
    WorkerPayrollSummaryPayload,
    WorkerProfilePayload,
    WorkerProfileSummary,
    normalize_phone,
    normalize_phone_digits,
    normalize_plate,
    normalize_split_order,
    normalize_vehicle_name,
)
from .security import (
    hash_one_time_code,
    hash_password,
    secure_equals,
    validate_telegram_init_data,
    verify_password,
)
from .seed import seed_database
from .telegram_linking import create_link_code, ensure_staff_chat_id_available

try:

    from backend.bot import (
        process_telegram_update,
        run_polling,
        send_telegram_document,
        send_telegram_message,
        send_telegram_photo,
        sync_telegram_webhook,
        telegram_webhook_secret,
    )

except ImportError:

    from bot import (
        process_telegram_update,
        run_polling,
        send_telegram_document,
        send_telegram_message,
        send_telegram_photo,
        sync_telegram_webhook,
        telegram_webhook_secret,
    )





settings = get_settings()

logger = logging.getLogger(__name__)

# На Vercel первую попытку выполняет тот же обработчик очереди после commit.
IS_SERVERLESS = bool(os.getenv("VERCEL"))





def _resolve_frontend_dist() -> Path:

    """Каталог собранного React-фронтенда.



    В обычном режиме — <project>/frontend/dist (родитель каталога app/).

    В frozen-режиме (PyInstaller bundle десктоп-приложения) фронт лежит рядом

    с исполняемым файлом в resources/frontend/dist.

    """

    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):

        return Path(sys._MEIPASS) / "frontend" / "dist"

    return Path(__file__).resolve().parents[2] / "frontend" / "dist"





frontend_dist = _resolve_frontend_dist()

frontend_assets = frontend_dist / "assets"

UPLOAD_DIR = PERSISTENT_DATA_DIR / "uploads"

try:

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

except OSError:

    logger.warning("Cannot create upload dir at %s", UPLOAD_DIR)

bot_thread: Thread | None = None

# T1.3-хвост: кооперативная остановка фоновых потоков (lifespan shutdown).
# Потоки daemon (процесс не блокируют), событие — best-effort graceful.
_shutdown_event = Event()


def _stop_thread(name: str, thread: Thread | None, *, timeout: float = 5.0) -> None:
    if thread is None:
        return
    thread.join(timeout=timeout)
    if thread.is_alive():
        logger.warning("shutdown: поток %s не остановился за %ss", name, timeout)

# Периодическая обратная синхронизация Google Calendar -> CRM.
GOOGLE_SYNC_INTERVAL_SECONDS = 300
google_sync_thread: Thread | None = None

PRIMARY_OWNER_ID = "owner-primary"

PRIMARY_OWNER_LOGIN = "creator_owner"

SECONDARY_OWNER_ID = "owner-1"

# Explicitly configured owners; no Telegram identifiers are stored in source.

# Format: (database id, login, Telegram id, display name).

PERMANENT_TELEGRAM_OWNERS = settings.permanent_telegram_owners

# Telegram id создателя. Только этим аккаунтам доступен предпросмотр ролей
# (переключение «посмотреть интерфейс как …»). Пусто -> функция отключена.
CREATOR_TELEGRAM_IDS = frozenset(settings.creator_telegram_ids)

ROLE_PREVIEW_SETTING_PREFIX = "role_preview_"

# Человекочитаемые подписи ролей для переключателя предпросмотра.
ROLE_PREVIEW_LABELS: dict[str, str] = {
    "client": "Клиент",
    "admin": "Администратор",
    "worker": "Мастер",
    "owner": "Владелец",
    "accountant": "Бухгалтер",
}

ROLE_PREVIEW_DESCRIPTIONS: dict[str, str] = {
    "client": "Каталог услуг, запись, свои визиты и профиль",
    "admin": "Календарь записей, клиенты, смены и зарплаты",
    "worker": "Личный кабинет мастера: смены, наряды, зарплата",
    "owner": "Финансы, склад, сотрудники и отчёты",
    "accountant": "Финансы и ведомости без управления персоналом",
}

OWNER_DATABASE_RESET_SETTING_KEY = "owner_database_reset"
# Расширение состава очищаемых таблиц требует нового согласия владельца.
OWNER_DATABASE_RESET_PLAN_VERSION = 2

BOOKING_REMINDER_STATE_KEY = "booking_reminder_dispatch_state"

RETURN_REMINDER_STATE_KEY = "return_visit_reminder_state"

SHIFT_CHECKLISTS_KEY = "worker_shift_checklists"

ADMIN_SHIFT_INSPECTIONS_KEY = "admin_shift_inspections"

ADMIN_SHIFT_OWNER_BOT_STATE_KEY = "admin_shift_owner_bot_state"

OWNER_DATABASE_RESET_CONFIRMATION_PHRASE = "ПОДТВЕРЖДАЮ ПОЛНУЮ ОЧИСТКУ"

OWNER_DATABASE_RESET_CODE_LIFETIME_MINUTES = 10

# P0: полный вайп за 10 секунд — ворота необратимой потери. В проде даём
# сутки на отмену (тесты форсируют finalizeAfter напрямую, им всё равно).
OWNER_DATABASE_RESET_DELAY_SECONDS = 86400

# Выборочная очистка за период: корзина живёт 30 дней, потом purge.
DATA_CLEANUP_TRASH_DAYS = 30

DATA_CLEANUP_ENTITY_TITLES: dict[str, str] = {
    "bookings": "Записи",
    "clients": "Клиенты",
    "incomes": "Доходы",
    "expenses": "Расходы",
    "piggy": "Копилка",
    "payroll": "Зарплата",
    "writeoffs": "Списания склада",
    "notifications": "Уведомления",
}

BOOKING_ACTIVE_STATUSES = {"new", "confirmed", "scheduled", "in_progress"}

BOOKING_CLIENT_CANCELLABLE_STATUSES = {"new", "confirmed", "scheduled", "admin_review"}


BOOKING_WORKER_MESSAGE_STATUSES = {

    "new",

    "confirmed",

    "scheduled",

    "in_progress",

    "admin_review",

}

DETAILING_REQUEST_TIME = "00:00"

DETAILING_REQUEST_BOX = "По согласованию"

DEFAULT_RESOURCE_GROUP = "wash"

DETAILING_RESOURCE_GROUP = "detailing"

WASH_RESOURCE_GROUP = "wash"

# Маркер версии формулы недельных остатков копилки (виден в UI рядом
# с «История операций»). Поднимать при каждом изменении weekly-расчёта,
# чтобы по скриншоту было понятно, какой бэкенд реально отвечает.
WEEKLY_FORMULA_VERSION = "w6-current-week"

DETAILING_BOX_NAMES = ("Детейлинг 1", "Детейлинг 2", "Детейлинг 3")

DETAILING_BOX_NAME = DETAILING_BOX_NAMES[0]

WASH_BOX_NAMES = ("Бокс 1", "Бокс 2")

CLIENT_PHONE_VERIFICATIONS_KEY = "client_phone_verifications"

DEFAULT_ADMIN_SHIFT_SUPPLIES = [

    {

        "id": "preset-foam",

        "name": "Активная пена",

        "category": "Химия",

        "unit": "шт",

        "qty": 0,

    },

    {

        "id": "preset-shampoo",

        "name": "Автошампунь",

        "category": "Химия",

        "unit": "шт",

        "qty": 0,

    },

    {

        "id": "preset-microfiber",

        "name": "Микрофибра",

        "category": "Расходники",

        "unit": "шт",

        "qty": 0,

    },

    {

        "id": "preset-gloves",

        "name": "Перчатки",

        "category": "Расходники",

        "unit": "шт",

        "qty": 0,

    },

]



class AsciiJSONResponse(JSONResponse):
    def render(self, content) -> bytes:
        # Пробуем отдать чистый ASCII \u0412... чтобы WebView, игнорирующий charset, всё равно показал В
        # Если WebView всё равно декодирует как windows-1251, \u0412 (5c 75...) останется \u0412
        return _json_stdlib.dumps(content, ensure_ascii=True, allow_nan=False, indent=None, separators=(",", ":")).encode("utf-8")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """T1.3-хвост: lifespan вместо deprecated on_event (тихий graceful shutdown)."""
    on_startup()
    # При одновременной сборке больших ответов SQLite и Python конкурируют
    # за процессор. Ограничиваем только входы персонала в этом процессе.
    if engine.dialect.name == "sqlite":
        app.state.staff_bootstraps = asyncio.Semaphore(2)
    yield
    _shutdown_event.set()
    from .outbox import stop_outbox_worker

    stop_outbox_worker()
    _stop_thread("telegram-bot", bot_thread)
    _stop_thread("google-sync", google_sync_thread)


# Схема API и /docs раскрывают все роуты и модели — в проде не отдаём их
# (низкая находка аудита 2026-11-13). В development/staging они остаются.
app = FastAPI(
    title=settings.app_name,
    default_response_class=AsciiJSONResponse,
    lifespan=lifespan,
    docs_url=None if settings.is_production else "/docs",
    redoc_url=None if settings.is_production else "/redoc",
    openapi_url=None if settings.is_production else "/openapi.json",
)

app.add_middleware(

    CORSMiddleware,

    allow_origins=list(settings.cors_origins),

    allow_credentials=True,

    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],

    allow_headers=["Authorization", "Content-Type", "X-Telegram-Bot-Api-Secret-Token"],

)

# SECURITY: небезопасный режим аутентификации позволяет войти любым
# telegram_id без подписи initData. Конфигурация принудительно выключает
# его в production/staging; если предупреждение видно в проде —
# деплой сконфигурирован неверно и должен быть остановлен.
if settings.allow_insecure_client_auth:
    logger.warning(
        "SECURITY: ALLOW_INSECURE_CLIENT_AUTH=true — неподписанный Telegram "
        "initData принимается как любой user.id. Запрещено публиковать такой "
        "бэкенд наружу (туннели, прод-домены)."
    )



# Глобальные уведомления об ошибках в Telegram (backend/app/error_notifier.py):

# - logging-handler пересылает ERROR/CRITICAL из любого модуля бэкенда;

# - exception-handler ловит все несловленные исключения в HTTP-роутах (500).

install_error_notifying()

app.add_exception_handler(Exception, unhandled_exception_handler)


@app.exception_handler(RequestValidationError)
async def _validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """422 с сериализуемым телом.

    Pydantic v2 включает в ошибку исходное значение поля (input). Для
    NaN/Infinity это ломает JSON-сериализацию ответа (ValueError → 500 вместо
    422), поэтому такие значения заменяются строковым представлением.
    """
    errors = [dict(error) for error in exc.errors()]
    for error in errors:
        value = error.get("input")
        if isinstance(value, (dict, list, tuple, bytes, bytearray)):
            # Внутри объекта могут быть NaN или сразу все поля заявки.
            error.pop("input")
        elif isinstance(value, float) and not isfinite(value):
            error["input"] = repr(value)
    # AsciiJSONResponse (ensure_ascii): единственный JSON-ответ вне default_response_class —
    # 422 с кириллицей обязан оставаться чистым ASCII, как остальные ответы API.
    return AsciiJSONResponse(status_code=422, content={"detail": jsonable_encoder(errors)})



# Rate limiting for login attempts (simple in-memory store)

_login_attempts: dict[str, list[float]] = {}

_LOGIN_RATE_LIMIT_WINDOW = 60  # seconds

_LOGIN_MAX_ATTEMPTS = 10  # max attempts per window

_last_rate_limit_cleanup: float = 0.0

_RATE_LIMIT_CLEANUP_INTERVAL = 300  # clean every 5 minutes



def _check_rate_limit(ip: str) -> None:

    global _last_rate_limit_cleanup

    now = time_module.time()

    window_start = now - _LOGIN_RATE_LIMIT_WINDOW



    # Periodic cleanup of stale entries to prevent memory growth

    if now - _last_rate_limit_cleanup > _RATE_LIMIT_CLEANUP_INTERVAL:

        _last_rate_limit_cleanup = now

        stale_keys = [

            key for key, attempts in _login_attempts.items()

            if not attempts or all(t <= window_start for t in attempts)

        ]

        for key in stale_keys:

            del _login_attempts[key]



    # Clean old attempts for this IP

    if ip in _login_attempts:

        _login_attempts[ip] = [t for t in _login_attempts[ip] if t > window_start]



    if ip not in _login_attempts:

        _login_attempts[ip] = []



    if len(_login_attempts[ip]) >= _LOGIN_MAX_ATTEMPTS:

        raise HTTPException(

            status_code=status.HTTP_429_TOO_MANY_REQUESTS,

            detail="Слишком много запросов. Попробуйте позже.",

        )



    _login_attempts[ip].append(now)



if frontend_assets.exists():

    app.mount("/assets", FrontendAssets(directory=frontend_assets), name="frontend-assets")





HTML_NO_CACHE_HEADERS = {

    "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",

    "Pragma": "no-cache",

    "Expires": "0",

}


SECURITY_HEADERS = {
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data: blob: https:; "
        # script-src без 'unsafe-inline': в сборке фронтенда нет inline-скриптов,
        # а разрешение ослабляло защиту от XSS (низкая находка аудита).
        "style-src 'self' 'unsafe-inline'; script-src 'self' https://telegram.org; "
        "connect-src 'self' https: wss:; frame-ancestors 'self' https://web.telegram.org"
    ),
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "X-Content-Type-Options": "nosniff",
    "X-XSS-Protection": "0",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    for key, value in SECURITY_HEADERS.items():
        response.headers[key] = value
    if request.url.path.startswith("/api/") and not request.url.path.startswith("/api/uploads/"):
        response.headers.setdefault("Cache-Control", "no-store")
    if settings.is_production and request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    # Явный charset для JSON/HTML/JS/CSS — чинит mojibake в iPhone/Telegram WebView когда клиент гадает кодировку
    ctype = response.headers.get("content-type", "")
    ctype_low = ctype.lower()
    if ctype.startswith("application/json") and "charset" not in ctype_low:
        response.headers["content-type"] = "application/json; charset=utf-8"
    elif ctype.startswith("text/html") and "charset" not in ctype_low:
        response.headers["content-type"] = "text/html; charset=utf-8"
    elif ctype.startswith("application/javascript") and "charset" not in ctype_low:
        response.headers["content-type"] = "application/javascript; charset=utf-8"
    elif ctype.startswith("text/css") and "charset" not in ctype_low:
        response.headers["content-type"] = "text/css; charset=utf-8"
    elif ctype.startswith("text/plain") and "charset" not in ctype_low:
        response.headers["content-type"] = "text/plain; charset=utf-8"
    return response


@app.middleware("http")

async def serve_single_page_app(request: Request, call_next):

    path = request.url.path

    index_file = frontend_dist / "index.html"



    if request.method not in {"GET", "HEAD"}:

        return await call_next(request)

    if path.startswith("/api") or path in {"/docs", "/redoc", "/openapi.json"}:

        return await call_next(request)

    if path.startswith("/assets/"):

        return await call_next(request)

    if not frontend_dist.exists() or not index_file.exists():

        return await call_next(request)



    candidate = (frontend_dist / path.lstrip("/")).resolve()

    if candidate.is_file() and candidate.is_relative_to(frontend_dist.resolve()):

        headers = HTML_NO_CACHE_HEADERS if candidate.suffix == ".html" else None

        response = FileResponse(candidate, headers=headers)
        for key, value in SECURITY_HEADERS.items():
            response.headers[key] = value
        return response

    response = FileResponse(index_file, headers=HTML_NO_CACHE_HEADERS)
    for key, value in SECURITY_HEADERS.items():
        response.headers[key] = value
    return response





_database_ready = False
_database_init_lock = Lock()


def _initialize_reference_data() -> None:
    with session_scope() as db:
        if engine.dialect.name == "postgresql":
            from sqlalchemy import text

            db.execute(text("SELECT pg_advisory_xact_lock(1096043855, 2)"))
        seed_database(db, include_demo_staff=settings.allow_demo_seed_data, is_production=settings.is_production)
        _ensure_owner_accounts(db)
        _normalize_worker_rules(db)
        _normalize_service_and_box_resources(db)
        _apply_default_shift_pay(db)


def ensure_database_ready(*, startup: bool = False) -> None:
    """Одинаковая схема для HTTP без lifespan, обычного старта и фоновой очереди."""
    global _database_ready
    if _database_ready and not startup:
        return
    with _database_init_lock:
        if _database_ready and not startup:
            return
        _database_ready = False
        result = run_startup_migrations(
            _apply_runtime_migrations, extra_migrations=EXTRA_MIGRATIONS,
            create_schema=lambda: Base.metadata.create_all(bind=engine),
        )
        if startup and REFERENCE_DATA_ID not in result["applied"]:
            _initialize_reference_data()
        _database_ready = True


def on_startup() -> None:
    """Инициализация из lifespan. Фоновые процессы не нужны обработчику очереди."""
    global bot_thread
    ensure_database_ready(startup=True)

    if (

        settings.telegram_delivery_mode == "webhook"

        and settings.sync_telegram_webhook

        and settings.telegram_bot_token

        and settings.webapp_url

    ):

        try:

            username = sync_telegram_webhook(drop_pending_updates=False)

            logger.info(

                "Telegram webhook synced for @%s -> %s",

                username,

                settings.telegram_webhook_path,

            )

        except Exception:

            logger.exception("Failed to sync Telegram webhook")



    if (

        settings.telegram_delivery_mode == "polling"

        and settings.run_embedded_bot

        and settings.telegram_bot_token

        and settings.webapp_url

        and bot_thread is None

    ):

        bot_thread = Thread(
            target=run_polling,
            kwargs={"stop_event": _shutdown_event},
            name="telegram-bot",
            daemon=True,
        )

        bot_thread.start()

    if not IS_SERVERLESS:
        start_google_sync_thread()
        start_outbox_worker_if_configured()


def start_google_sync_thread() -> None:
    """Запускает фоновый цикл синхронизации «Google Calendar -> CRM» (daemon-поток).

    Поток нужен только при настроенной интеграции: учётные данные OAuth-клиента
    могут прийти из env или из БД (владелец ввёл их через UI). Если нигде не
    заданы — поток не стартует, чтобы не заваливать логи ошибками.
    """
    global google_sync_thread
    configured = False
    try:
        db = next(get_db())
        try:
            configured = is_configured(settings, db)
        finally:
            db.close()
    except Exception:  # noqa: BLE001 — БД может быть ещё не готова на старте
        configured = bool(
            settings.google_calendar_client_id
            and settings.google_calendar_client_secret
        )
    if google_sync_thread is None and configured:
        google_sync_thread = Thread(
            target=_google_sync_loop,
            kwargs={"stop_event": _shutdown_event},
            name="google-sync",
            daemon=True,
        )
        google_sync_thread.start()





def _now() -> datetime:

    return datetime.now(UTC)


def _business_tz() -> tzinfo:
    """Бизнес-таймзона из настроек (P2-20).

    Сервер (Vercel) живёт в UTC, поэтому «сегодня» нужно брать в зоне бизнеса:
    иначе зарплатные операции и окна отчётов сдвигаются на 3 часа.
    """
    return business_timezone(settings.app_timezone)


def _business_now() -> datetime:
    return datetime.now(_business_tz())


def _business_wall_time() -> datetime:
    """Сравнение с локальными полями date и time без часового пояса в БД."""
    return _business_now().replace(tzinfo=None)


def _local_today() -> date:
    return _business_now().date()


def _local_day_bounds(date_str: str) -> tuple[datetime, datetime]:
    """Границы локального дня (DD.MM.YYYY) в UTC: (00:00, 23:59:59) местного времени.

    Периоды ЗП считаются по локальному календарю, а created_at хранится в UTC —
    иначе записи, созданные ночью, попадают не в тот день."""
    local_tz = _business_tz()
    day = datetime.strptime(date_str, "%d.%m.%Y").replace(tzinfo=local_tz)
    start = day.astimezone(UTC)
    end = day.replace(hour=23, minute=59, second=59).astimezone(UTC)
    return start, end





def _as_utc(value: datetime) -> datetime:

    if value.tzinfo is None:

        return value.replace(tzinfo=UTC)

    return value.astimezone(UTC)


def _format_moscow_dt(dt: datetime | None) -> str:

    if dt is None:
        return ""
    msk = dt.astimezone(timezone(timedelta(hours=3)))
    return msk.strftime("%H:%M %d.%m.%Y")





def _request_ip(request: Request) -> str:

    # For rate limiting, prefer direct client IP to prevent X-Forwarded-For spoofing

    if request.client is not None and request.client.host:

        return request.client.host

    forwarded_for = request.headers.get("x-forwarded-for", "").split(",", 1)[0].strip()

    if forwarded_for:

        return forwarded_for

    return ""





def _safe_text(value: Any) -> str:

    return value if isinstance(value, str) else ""





def _client_by_phone(db: Session, phone: str, *, selected: Client | None = None) -> Client | None:
    matches = phone_candidates(db, phone, selected=selected)
    if len(matches) > 1:
        raise HTTPException(
            409, "Номер указан у нескольких клиентов. Уточните карточку в списке клиентов или у администратора.",
        )
    client = unique_phone_match(db, phone, candidates=matches)
    if matches and client is None:
        raise HTTPException(409, "Номер клиента изменился. Обновите данные перед повтором.")
    return client


def _owner_query():

    return (

        select(StaffUser)

        .where(StaffUser.role == "owner")

        .order_by(StaffUser.created_at.asc(), StaffUser.id.asc())

    )





def _active_owner_id_select():
    """Подзапрос ID владельцев, участвующих в расчётах (только активные)."""

    return select(StaffUser.id).where(
        StaffUser.role == "owner",
        StaffUser.active.is_(True),
    )


def _inactive_owner_ids(db: Session) -> set[str]:
    """ID деактивированных владельцев: их исторические доли не трогаем и не показываем."""

    cached = db.info.get("inactive_owner_ids")
    if cached is not None:
        return cached
    cached = set(
        db.scalars(
            select(StaffUser.id).where(
                StaffUser.role == "owner",
                StaffUser.active.is_(False),
            )
        ).all()
    )
    db.info["inactive_owner_ids"] = cached
    return cached


def _active_owner_ids(db: Session) -> set[str]:
    """ID действующих владельцев — только они участвуют в весах и выплатах."""

    cached = db.info.get("active_owner_ids")
    if cached is not None:
        return cached
    cached = set(
        db.scalars(
            select(StaffUser.id).where(
                StaffUser.role == "owner",
                StaffUser.active.is_(True),
            )
        ).all()
    )
    db.info["active_owner_ids"] = cached
    return cached


def _primary_owner(db: Session) -> StaffUser | None:

    return db.scalar(

        select(StaffUser)

        .where(StaffUser.role == "owner", StaffUser.is_primary_owner.is_(True))

        .order_by(StaffUser.created_at.asc(), StaffUser.id.asc())

    )





def _owner_master_condition() -> Any:

    """Владелец, которому дополнительно выдана роль мастера.

    Такие владельцы попадают в списки мастеров: назначение на записи,

    зарплатная ведомость и зарплатное меню (выплаты/премии/штрафы).

    """

    # В старых базах встречается JSON в текстовой колонке или внутри JSON-строки.
    roles = func.replace(cast(StaffUser.extra_roles, String), r'\"', '"')
    return and_(StaffUser.role == "owner", roles.contains('"worker"'))




def _is_owner_master(worker: StaffUser) -> bool:

    return worker.role == "owner" and "worker" in (worker.extra_roles or [])




def _ensure_permanent_telegram_owners(db: Session) -> None:

    """Upsert explicitly configured owners without reassigning existing rows."""

    for staff_id, login, chat_id, owner_name in PERMANENT_TELEGRAM_OWNERS:

        owner = db.get(StaffUser, staff_id)

        chat_owner = db.scalar(

            select(StaffUser).where(StaffUser.telegram_chat_id == chat_id)

        )

        if chat_owner is not None and chat_owner.id != staff_id:

            logger.warning(

                "Configured permanent Telegram owner %s conflicts with existing staff %s; preserving database assignment",

                staff_id,

                chat_owner.id,

            )

            continue

        if owner is None:

            owner = StaffUser(

                id=staff_id,

                login=login,

                password_hash=hash_password(secrets.token_urlsafe(32)),

                role="owner",

                name=owner_name,

                phone="",

                email="",

                city="",

                experience="",

                specialty="",

                about="Владелец, настроенный через защищённую конфигурацию Telegram.",

                telegram_chat_id=chat_id,

                is_primary_owner=False,

                default_percent=0,

                salary_base=0,

                salary_per_shift=0,

                available=True,

                active=True,

            )

            db.add(owner)

        else:

            if owner.telegram_chat_id and owner.telegram_chat_id != chat_id:

                logger.warning(

                    "Configured permanent owner %s already has a different Telegram id; preserving database assignment",

                    staff_id,

                )

                continue

            owner.login = login

            owner.role = "owner"

            owner.name = owner_name

            owner.is_primary_owner = False

            owner.telegram_chat_id = chat_id

            owner.active = True

            owner.updated_at = _now()

        db.flush()





def _ensure_owner_accounts(db: Session) -> None:

    owners = list(db.scalars(_owner_query()))

    primary_owner = next((owner for owner in owners if owner.is_primary_owner), None)

    if primary_owner is None:

        primary_owner = StaffUser(

            id=PRIMARY_OWNER_ID,

            login=PRIMARY_OWNER_LOGIN,

            password_hash=hash_password(secrets.token_urlsafe(18)),

            role="owner",

            name="Создатель",

            phone="",

            email="",

            city="",

            experience="",

            specialty="",

            about="Главный владелец. Входит в Mini App напрямую через Telegram.",

            telegram_chat_id="",

            is_primary_owner=True,

            default_percent=0,

            salary_base=0,

            available=True,

            active=True,

        )

        db.add(primary_owner)

        db.flush()

        owners.append(primary_owner)

    else:

        primary_owner.is_primary_owner = True



    for owner in owners:

        if owner.id != primary_owner.id:

            owner.is_primary_owner = False



    if settings.allow_demo_seed_data and settings.is_production:

        logger.warning("ALLOW_DEMO_SEED_DATA is True in production — skipping demo owner creation for security")

    elif settings.allow_demo_seed_data and not any(

        owner.id != primary_owner.id for owner in owners

    ):

        db.add(

            StaffUser(

                id=SECONDARY_OWNER_ID,

                login="owner",

                password_hash=hash_password("owner"),

                role="owner",

                name="Владелец",

                phone="+7 (495) 000-00-00",

                email="info@atmosfera.ru",

                city="Москва",

                experience="12 лет",

                specialty="Управление бизнесом",

                about="Второй владелец, который работает в приложении по логину, паролю и 2FA.",

                telegram_chat_id="",

                is_primary_owner=False,

                default_percent=0,

                salary_base=0,

                available=True,

                active=True,

            )

        )

        db.flush()



    _ensure_permanent_telegram_owners(db)





def _device_label(user_agent: str) -> str:

    if "Telegram-Android" in user_agent:

        return "Telegram Android"

    if "Telegram-iOS" in user_agent:

        return "Telegram iPhone"

    if "iPhone" in user_agent:

        return "iPhone"

    if "Android" in user_agent:

        return "Android"

    if "Macintosh" in user_agent or "Mac OS X" in user_agent:

        return "Mac"

    if "Windows" in user_agent:

        return "Windows"

    if "Linux" in user_agent:

        return "Linux"

    return "Неизвестное устройство"





def _apply_runtime_migrations() -> None:

    from sqlalchemy import text

    def boolean_default_sql(value: bool) -> str:

        if engine.dialect.name == "postgresql":

            return "TRUE" if value else "FALSE"

        return "1" if value else "0"



    def ensure_postgres_varchar_length(

        table_name: str, column_name: str, minimum_length: int

    ) -> None:

        if engine.dialect.name != "postgresql":

            return

        column = next(

            (

                item

                for item in inspect(engine).get_columns(table_name)

                if item["name"] == column_name

            ),

            None,

        )

        if column is None:

            return

        current_length = getattr(column["type"], "length", None)

        if current_length is not None and current_length >= minimum_length:

            return

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE {table_name} ALTER COLUMN {column_name} TYPE VARCHAR({minimum_length})"

            )



    def ensure_postgres_text_column(table_name: str, column_name: str) -> None:

        if engine.dialect.name != "postgresql":

            return

        column = next(

            (

                item

                for item in inspect(engine).get_columns(table_name)

                if item["name"] == column_name

            ),

            None,

        )

        if column is None:

            return

        if column["type"].__class__.__name__.lower() == "text":

            return

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE {table_name} ALTER COLUMN {column_name} TYPE TEXT"

            )



    inspector = inspect(engine)

    piggy_columns = {
        column["name"] for column in inspector.get_columns("piggy_bank_transactions")
    }
    if "expense_id" not in piggy_columns:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE piggy_bank_transactions ADD COLUMN expense_id VARCHAR(64)"
            )
        piggy_columns.add("expense_id")
    if "spent_by_id" not in piggy_columns:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE piggy_bank_transactions ADD COLUMN spent_by_id VARCHAR(64)"
            )
    if "spent_by_name" not in piggy_columns:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE piggy_bank_transactions ADD COLUMN spent_by_name VARCHAR(120)"
            )
        piggy_columns.add("spent_by_name")
    if "request_key" not in piggy_columns:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE piggy_bank_transactions ADD COLUMN request_key VARCHAR(64)"
            )
        piggy_columns.add("request_key")
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_piggy_bank_transactions_expense_id "
                "ON piggy_bank_transactions (expense_id)"
            )
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_piggy_bank_transactions_request_key "
                "ON piggy_bank_transactions (request_key)"
            )
    except Exception:
        # Параллельные cold start (serverless) могут конфликтовать на DDL —
        # это не должно ронять старт приложения, повтор будет на следующем старте.
        logger.warning("piggy-bank indexes creation skipped", exc_info=True)
    # Link only exact one-to-one legacy candidates; ambiguous pairs stay untouched.
    # Бэкфилл выполняется только при наличии несвязанных legacy-строк: в устоявшемся
    # состоянии это дешёвый SELECT без RowExclusiveLock, поэтому параллельные старты
    # не дедлокаются (см. DeadlockDetected на piggy_bank_transactions, 10.09.2026).
    # Конфликт при реальном бэкфилле — warning, повтор на следующем старте.
    try:
        with engine.begin() as connection:
            if engine.dialect.name == "postgresql":
                connection.exec_driver_sql("SET LOCAL lock_timeout = '5s'")
            has_unlinked = connection.execute(
                text(
                    "SELECT 1 FROM piggy_bank_transactions "
                    "WHERE transaction_type = 'expense' AND expense_id IS NULL LIMIT 1"
                )
            ).first()
            if has_unlinked is not None:
                connection.execute(text("""
            UPDATE piggy_bank_transactions AS p
            SET expense_id = (
                SELECT e.id FROM expenses AS e
                WHERE p.date = e.date
                  AND p.resource_group = e.resource_group
                  AND p.purpose = 'Расход: ' || e.title
                  AND p.amount = -e.amount
            )
            WHERE p.transaction_type = 'expense'
              AND p.expense_id IS NULL
              AND 1 = (
                  SELECT COUNT(*) FROM expenses AS e
                  WHERE p.date = e.date
                    AND p.resource_group = e.resource_group
                    AND p.purpose = 'Расход: ' || e.title
                    AND p.amount = -e.amount
              )
              AND 1 = (
                  SELECT COUNT(*) FROM piggy_bank_transactions AS p2
                  WHERE p2.transaction_type = 'expense'
                    AND p2.expense_id IS NULL
                    AND p2.date = p.date
                    AND p2.resource_group = p.resource_group
                    AND p2.purpose = p.purpose
                    AND p2.amount = p.amount
              )
        """))
    except Exception:
        logger.warning("piggy-bank expense backfill skipped", exc_info=True)

    client_columns = {column["name"] for column in inspector.get_columns("clients")}

    if "notes" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN notes TEXT DEFAULT ''"

            )

    if "debt_balance" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN debt_balance INTEGER DEFAULT 0"

            )

    if "admin_rating" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN admin_rating INTEGER DEFAULT 0"

            )

    if "admin_note" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN admin_note TEXT DEFAULT ''"

            )

    if "referral_source" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN referral_source VARCHAR(64) DEFAULT ''"

            )

    if "plate_type" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN plate_type VARCHAR(16) NOT NULL DEFAULT 'russian'"

            )

    if "deposit_active" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE clients ADD COLUMN deposit_active BOOLEAN DEFAULT {boolean_default_sql(False)}"

            )

    if "deposit_monthly" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_monthly INTEGER DEFAULT 0"

            )

    if "deposit_start_month" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_start_month VARCHAR(16) DEFAULT ''"

            )

    if "deposit_plan" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_plan VARCHAR(16) DEFAULT 'fee'"

            )

    if "deposit_washes_included" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_washes_included INTEGER DEFAULT 0"

            )

    if "deposit_washes_carryover" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE clients ADD COLUMN deposit_washes_carryover BOOLEAN DEFAULT {boolean_default_sql(False)}"

            )

    if "deposit_min_balance" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_min_balance INTEGER DEFAULT 0"

            )

    if "deposit_billing_day" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_billing_day INTEGER DEFAULT 1"

            )

    if "deposit_wash_price" not in client_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE clients ADD COLUMN deposit_wash_price INTEGER DEFAULT 0"

            )

    deposit_month_columns = (
        {column["name"] for column in inspector.get_columns("deposit_months")}
        if "deposit_months" in inspector.get_table_names()
        else set()
    )

    if "carryover_washes" not in deposit_month_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE deposit_months ADD COLUMN carryover_washes INTEGER DEFAULT 0"

            )

    if "clients" in inspector.get_table_names():

        ensure_postgres_varchar_length("clients", "id", 64)

    columns = {column["name"] for column in inspector.get_columns("staff_users")}

    if "staff_users" in inspector.get_table_names():

        ensure_postgres_varchar_length("staff_users", "id", 64)

    if "telegram_chat_id" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN telegram_chat_id VARCHAR(64) DEFAULT ''"

            )

    elif "staff_users" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "UPDATE staff_users SET telegram_chat_id = '' WHERE telegram_chat_id IS NULL"

            )

    if "is_primary_owner" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE staff_users ADD COLUMN is_primary_owner BOOLEAN DEFAULT {boolean_default_sql(False)}"

            )

    if "two_factor_code_hash" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN two_factor_code_hash VARCHAR(128)"

            )

    if "two_factor_expires_at" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN two_factor_expires_at TIMESTAMP"

            )

    if "failed_login_attempts" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN failed_login_attempts INTEGER DEFAULT 0"

            )

    if "login_locked_until" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN login_locked_until TIMESTAMP"

            )

    if "extra_roles" not in columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN extra_roles JSON DEFAULT '[]'"

            )

    if "telegram_link_codes" not in inspector.get_table_names():

        Base.metadata.tables[TelegramLinkCode.__tablename__].create(bind=engine)

    else:

        ensure_postgres_varchar_length("telegram_link_codes", "staff_id", 64)

    if "bookings" in inspector.get_table_names():

        ensure_postgres_varchar_length("bookings", "id", 64)

        ensure_postgres_varchar_length("bookings", "client_id", 64)

    service_columns = (

        {column["name"] for column in inspector.get_columns("services")}

        if "services" in inspector.get_table_names()

        else set()

    )

    if (

        "resource_group" not in service_columns

        and "services" in inspector.get_table_names()

    ):

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE services ADD COLUMN resource_group VARCHAR(64) DEFAULT 'wash'"

            )

    box_columns = (

        {column["name"] for column in inspector.get_columns("boxes")}

        if "boxes" in inspector.get_table_names()

        else set()

    )

    if "resource_group" not in box_columns and "boxes" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE boxes ADD COLUMN resource_group VARCHAR(64) DEFAULT 'wash'"

                    )

            if "schedule_entries" in inspector.get_table_names():

                sched_columns = {col["name"] for col in inspector.get_columns("schedule_entries")}

                if "day_index" in sched_columns:

                    with engine.begin() as connection:

                        rows = connection.execute(text("SELECT day_index, day_label FROM schedule_entries")).fetchall()

                        index_to_label = {row[0]: row[1] for row in rows}

                        has_old_scheme = index_to_label.get(0) == "Пн"

                        if has_old_scheme:

                            connection.exec_driver_sql(

                                "UPDATE schedule_entries SET day_index = CASE day_index "

                                "WHEN 0 THEN 2 WHEN 1 THEN 3 WHEN 2 THEN 4 WHEN 3 THEN 5 "

                                "WHEN 4 THEN 6 WHEN 5 THEN 0 WHEN 6 THEN 1 END"

                            )

                            connection.exec_driver_sql(

                                "UPDATE schedule_entries SET day_label = CASE day_index "

                                "WHEN 0 THEN 'Сб' WHEN 1 THEN 'Вс' WHEN 2 THEN 'Пн' WHEN 3 THEN 'Вт' "

                                "WHEN 4 THEN 'Ср' WHEN 5 THEN 'Чт' WHEN 6 THEN 'Пт' END"

                            )



    # Миграция: columns.deleted_at для clients и bookings

    if "clients" in inspector.get_table_names():

        client_columns = {col["name"] for col in inspector.get_columns("clients")}

        if "deleted_at" not in client_columns:

            with engine.begin() as connection:

                connection.exec_driver_sql(

                    "ALTER TABLE clients ADD COLUMN deleted_at TIMESTAMP"

                )

    if "bookings" in inspector.get_table_names():

        booking_columns = {col["name"] for col in inspector.get_columns("bookings")}

        if "deleted_at" not in booking_columns:

            with engine.begin() as connection:

                connection.exec_driver_sql(

                    "ALTER TABLE bookings ADD COLUMN deleted_at TIMESTAMP"

                )

    if (

        "payment_settled" not in booking_columns

        and "bookings" in inspector.get_table_names()

    ):

        with engine.begin() as connection:

            connection.exec_driver_sql(

                f"ALTER TABLE bookings ADD COLUMN payment_settled BOOLEAN DEFAULT {boolean_default_sql(False)}"

            )

    if "services" not in booking_columns and "bookings" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE bookings ADD COLUMN services TEXT DEFAULT '[]'"

            )

    if "plate_type" not in booking_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE bookings ADD COLUMN plate_type VARCHAR(16) DEFAULT NULL"

            )

    if "booking_workers" in inspector.get_table_names():

        ensure_postgres_varchar_length("booking_workers", "booking_id", 64)

        ensure_postgres_varchar_length("booking_workers", "worker_id", 64)

        bw_cols = {col["name"] for col in inspector.get_columns("booking_workers")}

        if "pay_type" not in bw_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE booking_workers ADD COLUMN pay_type VARCHAR(16) NOT NULL DEFAULT 'percent'"
                    )
                )
                conn.commit()

        if "fixed_amount" not in bw_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE booking_workers ADD COLUMN fixed_amount INTEGER DEFAULT NULL"
                    )
                )
                conn.commit()

        if "override_earned" not in bw_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE booking_workers ADD COLUMN override_earned INTEGER DEFAULT NULL"
                    )
                )
                conn.commit()

    if "additional_service_workers" in inspector.get_table_names():

        asw_cols = {col["name"] for col in inspector.get_columns("additional_service_workers")}
        if "pay_type" not in asw_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE additional_service_workers ADD COLUMN pay_type VARCHAR(16) NOT NULL DEFAULT 'percent'"
                    )
                )
                conn.commit()

        if "fixed_amount" not in asw_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE additional_service_workers ADD COLUMN fixed_amount INTEGER DEFAULT NULL"
                    )
                )
                conn.commit()

    if "booking_additional_services" in inspector.get_table_names():
        bas_cols = {col["name"] for col in inspector.get_columns("booking_additional_services")}
        if "price_mode" not in bas_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE booking_additional_services ADD COLUMN price_mode VARCHAR(8) NOT NULL DEFAULT 'add'"
                    )
                )
                conn.commit()
        if "is_outsource" not in bas_cols:
            with engine.connect() as conn:
                if engine.dialect.name == "postgresql":
                    conn.execute(
                        text(
                            "ALTER TABLE booking_additional_services ADD COLUMN is_outsource BOOLEAN NOT NULL DEFAULT FALSE"
                        )
                    )
                else:
                    conn.execute(
                        text(
                            "ALTER TABLE booking_additional_services ADD COLUMN is_outsource BOOLEAN NOT NULL DEFAULT 0"
                        )
                    )
                conn.commit()
        if "outsource_amount" not in bas_cols:
            with engine.connect() as conn:
                conn.execute(
                    text(
                        "ALTER TABLE booking_additional_services ADD COLUMN outsource_amount INTEGER DEFAULT NULL"
                    )
                )
                conn.commit()

    if "owner_profit_shares" in inspector.get_table_names():
        ops_cols = {col["name"] for col in inspector.get_columns("owner_profit_shares")}
        if "paid_at" not in ops_cols:
            with engine.connect() as conn:
                conn.execute(
                    text("ALTER TABLE owner_profit_shares ADD COLUMN paid_at TIMESTAMP DEFAULT NULL")
                )
                conn.commit()

    if "notifications" in inspector.get_table_names():

        ensure_postgres_varchar_length("notifications", "id", 64)

        ensure_postgres_varchar_length("notifications", "recipient_id", 64)

    if "stock_items" in inspector.get_table_names():

        ensure_postgres_varchar_length("stock_items", "id", 64)

    if "expenses" in inspector.get_table_names():

        ensure_postgres_varchar_length("expenses", "id", 64)

    penalty_columns = {column["name"] for column in inspector.get_columns("penalties")}

    if "penalties" in inspector.get_table_names():

        ensure_postgres_varchar_length("penalties", "id", 64)

        ensure_postgres_varchar_length("penalties", "worker_id", 64)

        ensure_postgres_varchar_length("penalties", "owner_id", 64)

        ensure_postgres_varchar_length("penalties", "revoked_by", 64)

    if "active_until" not in penalty_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE penalties ADD COLUMN active_until TIMESTAMP"

            )

    if "revoked_at" not in penalty_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE penalties ADD COLUMN revoked_at TIMESTAMP"

            )

    if "revoked_by" not in penalty_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE penalties ADD COLUMN revoked_by VARCHAR(64)"

            )

    if "payroll_entries" not in inspector.get_table_names():

        Base.metadata.tables[PayrollEntry.__tablename__].create(bind=engine)

    else:

        ensure_postgres_varchar_length("payroll_entries", "id", 64)

        ensure_postgres_varchar_length("payroll_entries", "worker_id", 64)

        ensure_postgres_varchar_length("payroll_entries", "actor_id", 64)

        ensure_postgres_text_column("payroll_entries", "note")

    if "incomes" not in inspector.get_table_names():

        Base.metadata.tables[Income.__tablename__].create(bind=engine)

    # salary_per_shift column migration

    staff_columns = {col["name"] for col in inspector.get_columns("staff_users")}

    if "salary_per_shift" not in staff_columns:

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE staff_users ADD COLUMN salary_per_shift INTEGER DEFAULT 0"

            )



    payroll_columns = (
        {column["name"] for column in inspector.get_columns("payroll_entries")}
        if "payroll_entries" in inspector.get_table_names()
        else set()
    )

    if "expense_id" not in payroll_columns and "payroll_entries" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(
                "ALTER TABLE payroll_entries ADD COLUMN expense_id VARCHAR(64) DEFAULT NULL"
            )

    if "income_id" not in payroll_columns and "payroll_entries" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(
                "ALTER TABLE payroll_entries ADD COLUMN income_id VARCHAR(64) DEFAULT NULL"
            )

    if "entry_date" not in payroll_columns and "payroll_entries" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(
                "ALTER TABLE payroll_entries ADD COLUMN entry_date VARCHAR(10) DEFAULT NULL"
            )

    if "request_key" not in payroll_columns and "payroll_entries" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(
                "ALTER TABLE payroll_entries ADD COLUMN request_key VARCHAR(64) DEFAULT NULL"
            )
            # Уникальный индекс — жёсткая защита от двойной выплаты: повторный
            # INSERT с тем же ключом получит IntegrityError и будет превращён
            # в идемпотентный replay-ответ. NULL-ключи индексом не считаются.
            connection.exec_driver_sql(
                "CREATE UNIQUE INDEX IF NOT EXISTS ux_payroll_entries_request_key "
                "ON payroll_entries (request_key)"
            )



    expense_columns = (

        {column["name"] for column in inspector.get_columns("expenses")}

        if "expenses" in inspector.get_table_names()

        else set()

    )

    if "resource_group" not in expense_columns and "expenses" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "ALTER TABLE expenses ADD COLUMN resource_group VARCHAR(64) DEFAULT 'wash'"

            )



    income_columns = (

        {column["name"] for column in inspector.get_columns("incomes")}

        if "incomes" in inspector.get_table_names()

        else set()

    )

    if "resource_group" not in income_columns and "incomes" in inspector.get_table_names():
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE incomes ADD COLUMN resource_group VARCHAR(64) DEFAULT 'wash'"
            )



    # Миграция: фиксированная оплата мастеру для услуги (флаг is_fixed_master)
    service_columns = (
        {column["name"] for column in inspector.get_columns("services")}
        if "services" in inspector.get_table_names()
        else set()
    )

    if "is_fixed_master" not in service_columns and "services" in inspector.get_table_names():
        with engine.begin() as connection:
            if engine.dialect.name == "postgresql":
                connection.exec_driver_sql(
                    "ALTER TABLE services ADD COLUMN is_fixed_master BOOLEAN NOT NULL DEFAULT FALSE"
                )
            else:
                connection.exec_driver_sql(
                    "ALTER TABLE services ADD COLUMN is_fixed_master BOOLEAN NOT NULL DEFAULT 0"
                )

        # Seed: услуга "подготовка к полировке" получает фикс-оплату мастеру
        with engine.begin() as connection:
            from sqlalchemy import text as _text

            connection.execute(
                _text(
                    "UPDATE services SET is_fixed_master = :val WHERE lower(trim(name)) = :name"
                ),
                {"val": True, "name": FIXED_MASTER_SERVICE_NAME},
            )







    # Миграция: старые названия боксов -> новые

    if "bookings" in inspector.get_table_names():

        with engine.begin() as connection:

            connection.exec_driver_sql(

                "UPDATE bookings SET box = 'Бокс 1' WHERE box = 'Мойка самообслуживания'"

            )

            connection.exec_driver_sql(

                "UPDATE bookings SET box = 'Бокс 2' WHERE box = 'Мойка от мастера'"

            )



    # Расширение колонок процентов вынесено в миграцию 019.
    # Миграция расписания: старая схема (0=Пн..6=Вс) -> новая (0=Сб, 1=Вс, 2=Пн..6=Пт)

    if "schedule_entries" in inspector.get_table_names():

        sched_columns = {col["name"] for col in inspector.get_columns("schedule_entries")}

        if "day_index" in sched_columns:

            from sqlalchemy import text

            with engine.begin() as connection:

                rows = connection.execute(text("SELECT day_index, day_label FROM schedule_entries")).fetchall()

                # Проверяем по actual mapping: в старой схеме day_index=0 → "Пн", в новой → "Сб"

                index_to_label = {row[0]: row[1] for row in rows}

                has_old_scheme = index_to_label.get(0) == "Пн"

                if has_old_scheme:

                    connection.exec_driver_sql(

                        "UPDATE schedule_entries SET day_index = CASE day_index "

                        "WHEN 0 THEN 2 WHEN 1 THEN 3 WHEN 2 THEN 4 WHEN 3 THEN 5 "

                        "WHEN 4 THEN 6 WHEN 5 THEN 0 WHEN 6 THEN 1 END"

                    )

                    connection.exec_driver_sql(

                        "UPDATE schedule_entries SET day_label = CASE day_index "

                        "WHEN 0 THEN 'Сб' WHEN 1 THEN 'Вс' WHEN 2 THEN 'Пн' WHEN 3 THEN 'Вт' "

                        "WHEN 4 THEN 'Ср' WHEN 5 THEN 'Чт' WHEN 6 THEN 'Пт' END"

                    )



    # wash_type column migration

    if "services" in inspector.get_table_names():

        service_columns = {col["name"] for col in inspector.get_columns("services")}

        if "wash_type" not in service_columns:

            with engine.begin() as connection:

                connection.exec_driver_sql(

                    "ALTER TABLE services ADD COLUMN wash_type VARCHAR(32) DEFAULT ''"

                )

                connection.exec_driver_sql(

                    "UPDATE services SET wash_type = 'classic' WHERE category = 'Мойка' AND wash_type = ''"

                )

        if "material_consumption" not in service_columns:

            with engine.begin() as connection:

                connection.exec_driver_sql(

                    "ALTER TABLE services ADD COLUMN material_consumption INTEGER"

                )



    # Миграция: поля настраиваемого расчёта для услуг

    if "services" in inspector.get_table_names():

        svc_cols = {col["name"] for col in inspector.get_columns("services")}

        for col, col_type, col_default in [

            ("master_pay_type", "VARCHAR(16)", "''"),

            ("master_pay_value", "INTEGER", "0"),

            ("piggy_pay_type", "VARCHAR(16)", "''"),

            ("piggy_pay_value", "INTEGER", "0"),

            ("owner_pay_type", "VARCHAR(16)", "''"),

            ("owner_pay_value", "INTEGER", "0"),

            ("owner_split_enabled", "BOOLEAN", "TRUE"),

            ("materials", "JSON", "'[]'"),

            ("split_order", "JSON", "'[]'"),

            ("piggy_target", "VARCHAR(16)", "''"),

        ]:

            if col not in svc_cols:

                with engine.begin() as connection:

                    # Сбой DDL должен откатить этап, иначе вместо JSON или
                    # строки в старых записях может появиться числовая единица.
                    connection.exec_driver_sql(
                        f"ALTER TABLE services ADD COLUMN {col} {col_type} NOT NULL DEFAULT {col_default}"
                    )

    # Миграция таблицы долей прибыли владельцев
    if "owner_profit_shares" not in inspector.get_table_names():

        Base.metadata.tables[OwnerProfitShare.__tablename__].create(bind=engine)

    if "stock_categories" not in inspector.get_table_names():
        Base.metadata.tables[StockCategory.__tablename__].create(bind=engine)

    stock_columns = {col["name"] for col in inspector.get_columns("stock_items")} if "stock_items" in inspector.get_table_names() else set()
    if "category_id" not in stock_columns and "stock_items" in inspector.get_table_names():
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "ALTER TABLE stock_items ADD COLUMN category_id VARCHAR(64)"
            )

    if "booking_materials" not in inspector.get_table_names():
        Base.metadata.tables[BookingMaterial.__tablename__].create(bind=engine)

    # Миграция: override распределения денег по записи (JSON: {materialsCost})
    if "bookings" in inspector.get_table_names():
        booking_columns = {col["name"] for col in inspector.get_columns("bookings")}
        if "money_split_overrides" not in booking_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN money_split_overrides "
                    + ("JSONB DEFAULT NULL" if engine.dialect.name == "postgresql" else "TEXT DEFAULT NULL")
                )
        elif engine.dialect.name == "postgresql":
            column_type = next(
                col["type"].__class__.__name__.lower()
                for col in inspector.get_columns("bookings")
                if col["name"] == "money_split_overrides"
            )
            if column_type == "text":
                with engine.begin() as connection:
                    connection.exec_driver_sql(
                        "ALTER TABLE bookings ALTER COLUMN money_split_overrides "
                        "TYPE JSONB USING money_split_overrides::jsonb"
                    )

    # Миграция: замороженный авто-сплит записи (JSON: {"v": 1, ...}).
    if "bookings" in inspector.get_table_names():
        booking_snap_columns = {col["name"] for col in inspector.get_columns("bookings")}
        if "money_split_snapshot" not in booking_snap_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN money_split_snapshot "
                    + ("JSONB DEFAULT NULL" if engine.dialect.name == "postgresql" else "TEXT DEFAULT NULL")
                )
        elif engine.dialect.name == "postgresql":
            snap_column_type = next(
                col["type"].__class__.__name__.lower()
                for col in inspector.get_columns("bookings")
                if col["name"] == "money_split_snapshot"
            )
            if snap_column_type == "text":
                with engine.begin() as connection:
                    connection.exec_driver_sql(
                        "ALTER TABLE bookings ALTER COLUMN money_split_snapshot "
                        "TYPE JSONB USING money_split_snapshot::jsonb"
                    )

    # Миграция: поля Google Calendar интеграции на записи
    if "bookings" in inspector.get_table_names():
        booking_gc_columns = {col["name"] for col in inspector.get_columns("bookings")}
        if "google_event_id" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN google_event_id VARCHAR(256) DEFAULT NULL"
                )
        if "google_updated_at" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN google_updated_at TIMESTAMP"
                )
        if "source" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN source VARCHAR(32) DEFAULT NULL"
                )
        if "referral_source" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN referral_source VARCHAR(64) DEFAULT ''"
                )
        if "is_repeat_visit" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN is_repeat_visit BOOLEAN NOT NULL DEFAULT FALSE"
                )
        # Причина отмены / неявки.
        for _col, _ddl in (
            ("cancel_reason", "VARCHAR(32) DEFAULT ''"),
            ("cancel_comment", "TEXT DEFAULT ''"),
            ("cancelled_at", "TIMESTAMP"),
            ("cancelled_by", "VARCHAR(64) DEFAULT ''"),
        ):
            if _col not in booking_gc_columns:
                with engine.begin() as connection:
                    connection.exec_driver_sql(
                        f"ALTER TABLE bookings ADD COLUMN {_col} {_ddl}"
                    )
        # Карта событий по каждому подключённому Google-календарю
        # (мультиподключение): {connection_id: event_id}.
        if "google_event_ids" not in booking_gc_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE bookings ADD COLUMN google_event_ids "
                    + ("JSONB DEFAULT NULL" if engine.dialect.name == "postgresql" else "TEXT DEFAULT NULL")
                )

    # Миграция: привязка расхода к записи (списание материалов)
    if "expenses" in inspector.get_table_names():
        expense_columns = {col["name"] for col in inspector.get_columns("expenses")}
        if "booking_id" not in expense_columns:
            with engine.begin() as connection:
                connection.exec_driver_sql(
                    "ALTER TABLE expenses ADD COLUMN booking_id VARCHAR(64) DEFAULT NULL"
                )
                connection.exec_driver_sql(
                    "UPDATE expenses SET booking_id = ("
                    "SELECT b.id FROM bookings b WHERE b.deleted_at IS NULL"
                    " AND expenses.title = 'Списание материалов: ' || b.service || ' (' || b.client_name || ')'"
                    " LIMIT 1) WHERE expenses.category = 'Расходные материалы'"
                )

    # Миграция: справочные поля записи в списаниях материалов
    if "stock_write_offs" in inspector.get_table_names():
        write_off_columns = {col["name"] for col in inspector.get_columns("stock_write_offs")}
        for column, column_type in (
            ("booking_service", "VARCHAR(120)"),
            ("booking_client_name", "VARCHAR(120)"),
            ("booking_date", "VARCHAR(16)"),
            ("booking_worker_names", "VARCHAR(300)"),
        ):
            if column not in write_off_columns:
                with engine.begin() as connection:
                    connection.exec_driver_sql(
                        f"ALTER TABLE stock_write_offs ADD COLUMN {column} {column_type} DEFAULT NULL"
                    )
    # Миграция: soft-delete для выборочной очистки (корзина 30 дней).
    # Добавляем deleted_at туда, где его не было; новые таблицы создаёт create_all,
    # но для существующих БД создаём явно.
    for _table in (
        "expenses",
        "incomes",
        "piggy_bank_transactions",
        "payroll_entries",
        "stock_write_offs",
        "notifications",
    ):
        if _table in inspector.get_table_names():
            _cols = {col["name"] for col in inspector.get_columns(_table)}
            if "deleted_at" not in _cols:
                with engine.begin() as connection:
                    connection.exec_driver_sql(
                        f"ALTER TABLE {_table} ADD COLUMN deleted_at TIMESTAMP"
                    )
    if "data_cleanup_batches" not in inspector.get_table_names():
        Base.metadata.tables[DataCleanupBatch.__tablename__].create(bind=engine)
    if "trash_items" not in inspector.get_table_names():
        Base.metadata.tables[TrashItem.__tablename__].create(bind=engine)
    # Горячие индексы (AUDIT-16): create_all их не добавляет в существующие БД.
    # CREATE INDEX IF NOT EXISTS валиден и в SQLite, и в PostgreSQL.
    for index_statement in (
        "CREATE INDEX IF NOT EXISTS ix_bookings_date ON bookings (date)",
        "CREATE INDEX IF NOT EXISTS ix_bookings_status ON bookings (status)",
        "CREATE INDEX IF NOT EXISTS ix_bookings_client_id ON bookings (client_id)",
        "CREATE INDEX IF NOT EXISTS ix_bookings_deleted_at ON bookings (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_notifications_recipient ON notifications (recipient_role, recipient_id)",
        "CREATE INDEX IF NOT EXISTS ix_expenses_date ON expenses (date)",
        "CREATE INDEX IF NOT EXISTS ix_incomes_date ON incomes (date)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_expenses ON expenses (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_incomes ON incomes (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_piggy ON piggy_bank_transactions (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_payroll ON payroll_entries (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_writeoffs ON stock_write_offs (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_cleanup_deleted_at_notifications ON notifications (deleted_at)",
        "CREATE INDEX IF NOT EXISTS ix_trash_batch_id ON trash_items (batch_id)",
        "CREATE INDEX IF NOT EXISTS ix_trash_entity ON trash_items (entity_type, entity_id)",
    ):
        with engine.begin() as connection:
            connection.exec_driver_sql(index_statement)



def _apply_default_shift_pay(db: Session) -> None:

    """Один раз выставляет оклад за смену DEFAULT_SHIFT_PAY сотрудникам

    (кроме владельцев), у которых ставка не задана (0).

    Выполняется только при первом старте после внедрения правила

    «выход на смену = 1000 ₽ в ЗП»; повторно не трогает ставки.

    """

    if db.get(AppSetting, "shift_pay_default_applied") is not None:

        return

    db.execute(

        sa_update(StaffUser)

        .where(StaffUser.role != "owner", StaffUser.salary_per_shift == 0)

        .values(salary_per_shift=DEFAULT_SHIFT_PAY)

    )

    _upsert_setting(db, "shift_pay_default_applied", {"applied": True})



def _cyr_count(value: str) -> int:

    return sum(1 for ch in value if "\u0400" <= ch <= "\u04FF")



_MOJIBAKE_ENCODINGS = ("cp1251", "cp1252", "latin-1")



def _strict_utf8_variants(value: str) -> list[str]:

    """Детерминированные кандидаты ремонта: строка является UTF-8 байтами,

    ошибочно декодированными как cp1251/cp1252/latin-1.

    Никаких эвристик и маркеров-слов — только строгие encode/decode.

    """

    candidates = [value]

    # Апостроф при конвертациях искажается: байт 0x92 (’) часто превращался в '/`

    if "'" in value or "`" in value:

        candidates.append(value.replace("'", "\u2019").replace("`", "\u2019"))

    seen: set[str] = set()

    results: list[str] = []

    for text in candidates:

        for encoding in _MOJIBAKE_ENCODINGS:

            try:

                raw = text.encode(encoding)

            except UnicodeEncodeError:

                continue

            try:

                fixed = raw.decode("utf-8")

            except UnicodeDecodeError:

                continue

            if fixed == value or fixed in seen:

                continue

            seen.add(fixed)

            results.append(fixed)

    return results



def _repair_text_strict_step(value: str) -> str | None:

    """Один шаг строгого ремонта: кандидат обязан содержать кириллицу или ₽."""

    for fixed in _strict_utf8_variants(value):

        if _cyr_count(fixed) == 0 and "₽" not in fixed:

            continue

        return fixed

    return None



def _repair_text_value(value: str) -> str:

    """Строгий ремонт mojibake (UTF-8 байты, декодированные как cp1251/cp1252/latin-1).

    Корректный текст не изменяется: кириллица/латиница/emoji либо не кодируются

    в эти кодировки, либо дают невалидный UTF-8. Повтор до фикс-пойнта

    (максимум 3 итерации) чинит двойной mojibake.

    """

    if not value or value.isascii():

        return value

    current = value

    for _ in range(3):

        step = _repair_text_strict_step(current)

        if step is None:

            break

        current = step

    return current





def _repair_nested_text(value):

    if isinstance(value, str):

        return _repair_text_value(value)

    if isinstance(value, list):

        return [_repair_nested_text(item) for item in value]

    if isinstance(value, dict):

        return {key: _repair_nested_text(item) for key, item in value.items()}

    return value





def _repair_model_text_fields(
    db: Session, model, fields: tuple[str, ...], repair_value: Callable[[str], str],
) -> bool:

    changed = False

    columns = [getattr(model, field) for field in fields]
    query = select(model).options(load_only(*columns)).execution_options(yield_per=512)
    for item in db.scalars(query):

        for field in fields:

            current = getattr(item, field)

            if not isinstance(current, str):

                continue

            fixed = repair_value(current)

            if fixed != current:

                setattr(item, field, fixed)

                changed = True

    return changed





def _sanitize_notification_message(message: str) -> str:

    fixed = _repair_text_value(message).strip()

    for source, target in {

        "вЂў": "•",

        "в€¢": "•",

        "вВў": "•",

        "â€¢": "•",

        "вЂ”": "-",

        "в€“": "-",

    }.items():

        fixed = fixed.replace(source, target)

    compact = "".join(char for char in fixed if not char.isspace())

    if compact and compact.count("?") * 2 >= len(compact):

        return ""

    return fixed





_TEXT_REPAIR_TARGETS: tuple[tuple[type[Base], tuple[str, ...]], ...] = (
    (StaffUser, ("name", "city", "experience", "specialty", "about")),
    (Client, ("name", "car", "plate", "notes")),
    (Service, ("name", "category", "description")),
    (Box, ("name", "description")),
    (ScheduleEntry, ("day_label", "open_time", "close_time")),
    (Booking, ("client_name", "service", "box", "notes", "car", "plate")),
    (BookingWorker, ("worker_name",)),
    (StockItem, ("name", "unit", "category")),
    (Expense, ("title", "category", "note")),
    (Penalty, ("title", "reason")),
    (Income, ("source", "note")),
)


def _repair_text_data(db: Session) -> None:
    changed = False
    # Names of services, boxes and workers recur across bookings. Keep this cache local to the scan.
    repair_value = lru_cache(maxsize=1024)(_repair_text_value)
    for model, fields in _TEXT_REPAIR_TARGETS:
        changed |= _repair_model_text_fields(db, model, fields, repair_value)



    messages = select(Notification).options(load_only(Notification.message)).execution_options(yield_per=512)
    for notification in db.scalars(messages):

        fixed_message = _sanitize_notification_message(notification.message)

        if not fixed_message:
            # При обновлении схемы данные с пустым/неразборчивым текстом сохраняем.
            continue

        if fixed_message != notification.message:

            notification.message = fixed_message

            changed = True



    for setting in db.scalars(select(AppSetting)).all():

        fixed_value = _repair_nested_text(setting.value)

        if fixed_value != setting.value:

            setting.value = fixed_value

            changed = True



    if changed:

        db.flush()





def get_db_after_migrations() -> Any:
    ensure_database_ready()
    yield from get_db()


app.dependency_overrides[get_db] = get_db_after_migrations



def _setting(db: Session, key: str, default: Any) -> Any:
    # Вставка при чтении удерживает блокировку SQLite до закрытия сессии,
    # после чего GET откатывает её. Сохраняем изменения через _upsert_setting.
    row = db.get(AppSetting, key)
    return row.value if row is not None else default





def _merge_setting_dict(value: Any, default: dict[str, Any]) -> dict[str, Any]:

    if not isinstance(value, dict):

        return dict(default)

    merged = dict(default)

    for key, item in value.items():

        if key in default and isinstance(default[key], dict) and isinstance(item, dict):

            merged[key] = _merge_setting_dict(item, default[key])

        else:

            merged[key] = item

    return merged





def _normalize_client_vehicles(

    vehicles: list[ClientVehiclePayload] | list[dict[str, Any]] | None,

    *,

    fallback_car: str = "",

    fallback_plate: str = "",

) -> list[ClientVehiclePayload]:

    normalized: list[ClientVehiclePayload] = []

    has_main = False

    for item in vehicles or []:

        if isinstance(item, dict):

            car = item.get("car", "")

            plate = item.get("plate", "")

            plate_type = item.get("plateType", "russian")

            is_main = item.get("isMain", False)

        else:

            car = item.car

            plate = item.plate

            plate_type = item.plateType

            is_main = item.isMain

        car = normalize_vehicle_name(car) if car.strip() else ""

        plate = normalize_plate(plate, plate_type) if plate.strip() else ""

        if not car and not plate:

            continue

        if is_main and has_main:

            is_main = False

        if is_main:

            has_main = True

        normalized.append(ClientVehiclePayload(car=car, plate=plate, plateType=plate_type, isMain=is_main))

    if not normalized and (fallback_car.strip() or fallback_plate.strip()):

        try:

            normalized.append(ClientVehiclePayload(car=fallback_car, plate=fallback_plate))

        except ValueError:

            # Legacy-??????? ????? ?? ????????? ???????????? ("***", "###").

            # ???????????? ????????? ClientProfilePayload ??? ????? ????????????

            # ??????, ??????? ????? ??????????? ? bootstrap ?? ?????? ??????

            # (test_generic_telegram_auth_tolerates_legacy_client_profile_data).

            normalized.append(

                ClientVehiclePayload.model_construct(car="", plate="", plateType="russian", isMain=True)

            )

    deduped: list[ClientVehiclePayload] = []

    seen: set[tuple[str, str]] = set()

    main_vehicle: ClientVehiclePayload | None = None

    for item in normalized:

        key = (item.car, item.plate)

        if key in seen:

            continue

        seen.add(key)

        if item.isMain:

            main_vehicle = item

        else:

            deduped.append(item)

    if main_vehicle:

        deduped.insert(0, main_vehicle)

    return deduped[:5]





def _client_vehicles_map(db: Session) -> dict[str, Any]:

    return _setting(db, "client_vehicles", {})





def _client_vehicles_payload(client: Client, vehicles_by_client: dict[str, Any]) -> list[ClientVehiclePayload]:

    raw = vehicles_by_client.get(client.id, [])

    return _normalize_client_vehicles(

        raw, fallback_car=client.car or "", fallback_plate=client.plate or ""

    )





def _save_client_vehicles(

    db: Session, client_id: str, vehicles: list[ClientVehiclePayload]

) -> None:

    current = _client_vehicles_map(db)

    normalized = _normalize_client_vehicles(vehicles)

    updated = {k: v for k, v in current.items()}

    updated[client_id] = [item.model_dump() for item in normalized]

    _upsert_setting(db, "client_vehicles", updated)





def _client_phone_verifications_map(db: Session) -> dict[str, Any]:

    value = _setting(db, CLIENT_PHONE_VERIFICATIONS_KEY, {})

    return value if isinstance(value, dict) else {}





def _client_verified_phone_digits(db: Session, telegram_id: str | None) -> str | None:

    if not telegram_id:

        return None

    entry = _client_phone_verifications_map(db).get(str(telegram_id))

    if not isinstance(entry, dict):

        return None

    phone_digits = entry.get("phoneDigits")

    return phone_digits if isinstance(phone_digits, str) and phone_digits else None





def _client_phone_is_verified(db: Session, telegram_id: str | None, phone: str) -> bool:

    if not phone.strip():

        return True

    if not telegram_id:

        return bool(settings.allow_insecure_client_auth)

    try:

        normalized_digits = normalize_phone_digits(phone)

    except ValueError:

        return False

    verified_digits = _client_verified_phone_digits(db, telegram_id)

    return verified_digits == normalized_digits





def _require_client_phone_verification(

    db: Session, telegram_id: str | None, phone: str

) -> None:

    if _client_phone_is_verified(db, telegram_id, phone):

        return

    raise HTTPException(

        status_code=status.HTTP_409_CONFLICT,

        detail="Подтвердите номер телефона через Telegram, чтобы продолжить",

    )





def _client_payload(db: Session, actor_id: str) -> ClientProfilePayload | None:
    # У client_vehicles один ключ на весь справочник. Подключаем его к одной
    # карточке клиента, а не к каждой его записи.
    row = db.execute(
        select(Client, AppSetting.value)
        .outerjoin(AppSetting, AppSetting.key == "client_vehicles")
        .where(Client.id == actor_id)
        .options(load_only(
            Client.name, Client.phone, Client.car, Client.plate, Client.plate_type,
            Client.telegram_id, Client.registered,
        ))
    ).one_or_none()
    if row is None:
        return None

    client, vehicles_by_client = row
    vehicles = _client_vehicles_payload(client, vehicles_by_client or {})
    phone_verified = _client_phone_is_verified(db, client.telegram_id, client.phone)

    return ClientProfilePayload(

        name=client.name,

        phone=client.phone,

        car=client.car or "",

        plate=client.plate or "",

        plateType=client.plate_type or "russian",

        vehicles=vehicles,

        registered=client.registered,

        phoneVerified=phone_verified,

    )





def _client_summary_payload(

    client: Client, vehicles_by_client: dict[str, Any]

) -> ClientSummaryPayload:

    vehicles = _client_vehicles_payload(client, vehicles_by_client)

    return ClientSummaryPayload(

        id=client.id,
        archivedAt=_as_utc(client.archived_at) if client.archived_at else None,

        name=client.name,

        phone=client.phone,

        car=client.car or "",

        plate=client.plate or "",

        plateType=client.plate_type or "russian",

        vehicles=vehicles,

        notes=client.notes or "",

        debtBalance=client.debt_balance,

        adminRating=max(0, min(5, client.admin_rating or 0)),

        adminNote=client.admin_note or "",

        referralSource=client.referral_source or "",
        depositActive=bool(client.deposit_active),
        depositMonthly=int(client.deposit_monthly or 0),
        depositStartMonth=client.deposit_start_month or "",
        depositPlan=_deposit_plan_key(client.deposit_plan or ""),
        depositWashesIncluded=int(client.deposit_washes_included or 0),
        depositWashesCarryover=bool(client.deposit_washes_carryover),
        depositMinBalance=int(client.deposit_min_balance or 0),
        depositBillingDay=int(client.deposit_billing_day or 1),
        depositWashPrice=int(client.deposit_wash_price or 0),
        createdAt=client.created_at,

    )





def _booking_status_label(status_value: str) -> str:

    return {

        "new": "Новая заявка",

        "confirmed": "Подтверждена",

        "scheduled": "Запланирована",

        "in_progress": "В работе",

        "completed": "Завершена",

        "no_show": "Клиент не приехал",

        "cancelled": "Отменена",

        "admin_review": "На уточнении у администратора",

    }.get(status_value, status_value)





def _booking_status_short_label(status_value: str) -> str:

    return {

        "new": "Новая",

        "confirmed": "Подтв.",

        "scheduled": "Запл.",

        "in_progress": "В работе",

        "completed": "Завершена",

        "no_show": "Не приехал",

        "cancelled": "Отменена",

        "admin_review": "Уточнение",

    }.get(status_value, status_value)





def _format_local_datetime(value: datetime) -> str:

    return _as_utc(value).astimezone(_business_tz()).strftime("%d.%m.%Y %H:%M")





def _py_weekday_to_schedule_index(py_weekday: int) -> int:

    # Конвенция day_index (сид и фронт getScheduleDayIndex=(getDay()+1)%7): Сб=0, Вс=1, Пн=2..Пт=6.
    # Python weekday(): Пн=0..Вс=6 → сдвиг +2. fffb46 ошибочно вернул identity,
    # из-за чего вторник проверялся по неактивному «Вс», а часы — по чужим дням.
    return (py_weekday + 2) % 7





def _parse_time_to_minutes(time_value: str) -> int | None:

    raw = time_value.strip()

    if len(raw) != 5 or raw[2] != ":":

        return None

    try:

        hours = int(raw[:2])

        minutes = int(raw[3:])

    except ValueError:

        return None

    if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:

        return None

    return hours * 60 + minutes





def _today_label() -> str:

    return _business_now().strftime("%d.%m.%Y")





def _build_schedule_slots(

    open_minutes: int, close_minutes: int, step_minutes: int = 30

) -> list[str]:

    slots: list[str] = []

    current = open_minutes

    while current + step_minutes <= close_minutes:

        hours, minutes = divmod(current, 60)

        slots.append(f"{hours:02d}:{minutes:02d}")

        current += step_minutes

    return slots





def _booking_requires_scheduled_slot(status_value: str) -> bool:

    return status_value in BOOKING_ACTIVE_STATUSES





def _booking_slot_fields_changed(booking: Booking, updates: dict) -> bool:

    if "date" in updates and (updates.get("date") or "").strip() != (booking.date or "").strip():

        return True

    if "time" in updates and (updates.get("time") or "").strip() != (booking.time or "").strip():

        return True

    return "duration" in updates and updates.get("duration") != booking.duration





def _booking_time_range(

    date_value: str, time_value: str, duration: int

) -> tuple[datetime, datetime] | None:

    scheduled_at = _parse_booking_datetime(date_value, time_value)

    if scheduled_at is None or duration <= 0:

        return None

    return scheduled_at, scheduled_at + timedelta(minutes=duration)





def _time_ranges_overlap(

    start_at: datetime,

    end_at: datetime,

    other_start_at: datetime,

    other_end_at: datetime,

) -> bool:

    return start_at < other_end_at and end_at > other_start_at





def _ensure_booking_datetime_not_in_past(date_value: str, time_value: str, role: str) -> None:

    if role in {"admin", "owner"}:

        return

    scheduled_at = _parse_booking_datetime(date_value, time_value)

    if scheduled_at is None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Укажите корректные дату и время записи",

        )

    current_local = _business_wall_time().replace(second=0, microsecond=0)

    if scheduled_at < current_local:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Нельзя записаться на прошедшее время",

        )





def _ensure_booking_within_schedule(

    db: Session, date_value: str, time_value: str, duration: int

) -> None:

    time_range = _booking_time_range(date_value, time_value, duration)

    if time_range is None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Укажите корректные дату, время и длительность",

        )



    scheduled_at, _ = time_range

    day_schedule = db.scalar(

        select(ScheduleEntry).where(ScheduleEntry.day_index == _py_weekday_to_schedule_index(scheduled_at.weekday()))

    )

    if day_schedule is None or not day_schedule.active:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="В этот день запись недоступна",

        )



    open_minutes = _parse_time_to_minutes(day_schedule.open_time)

    close_minutes = _parse_time_to_minutes(day_schedule.close_time)

    start_minutes = _parse_time_to_minutes(time_value)

    if open_minutes is None or close_minutes is None or start_minutes is None:

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="Некорректно настроен график работы",

        )



    end_minutes = start_minutes + duration

    if start_minutes < open_minutes or end_minutes > close_minutes:

        def _minutes_label(value: int) -> str:

            value = max(0, value)

            day_shift, minutes_of_day = divmod(value, 24 * 60)

            label = f"{minutes_of_day // 60:02d}:{minutes_of_day % 60:02d}"

            return f"{label} (+{day_shift} дн.)" if day_shift else label

        if start_minutes < open_minutes:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail=(

                    f"Время начала {_minutes_label(start_minutes)} раньше открытия "

                    f"{day_schedule.open_time} (рабочее время {day_schedule.open_time}-{day_schedule.close_time})"

                ),

            )

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail=(

                f"Запись на {_minutes_label(start_minutes)} с длительностью {duration} мин "

                f"заканчивается в {_minutes_label(end_minutes)}, позже закрытия {day_schedule.close_time} "

                f"(рабочее время {day_schedule.open_time}-{day_schedule.close_time})"

            ),

        )





def _candidate_day_strings(date_value: str) -> list[str]:
    """Дата слота + соседи (ловим пересечения через полночь)."""
    try:
        base = _dmy_to_date(date_value)
    except (TypeError, ValueError):
        return [date_value]
    return [_dmy(base + timedelta(days=shift)) for shift in (-1, 0, 1)]


def _active_bookings_near_day(date_value: str):
    return (
        Booking.deleted_at.is_(None),
        Booking.status.in_(BOOKING_ACTIVE_STATUSES),
        Booking.date.in_(_candidate_day_strings(date_value)),
    )
def _slot_occupancy(
    db: Session,
    date_value: str,
    box_names: list[str],
    *,
    booking_id: str | None = None,
    worker_ids: set[str] | None = None,
):
    """Занятость всех подходящих боксов и назначенных мастеров за один запрос."""
    if not box_names and not worker_ids:
        return
    query = select(Booking.box, Booking.date, Booking.time, Booking.duration).where(
        *_active_bookings_near_day(date_value)
    )
    if booking_id:
        query = query.where(Booking.id != booking_id)
    matches: ColumnElement[bool] = Booking.box.in_(box_names)
    if worker_ids:
        # LEFT JOIN сохраняет занятость бокса, даже если мастер ещё не назначен.
        query = query.add_columns(BookingWorker.worker_id, BookingWorker.worker_name).outerjoin(
            BookingWorker,
            and_(BookingWorker.booking_id == Booking.id, BookingWorker.worker_id.in_(worker_ids)),
        )
        matches = or_(matches, BookingWorker.worker_id.is_not(None))
    # Один и тот же слот может повторяться в разных боксах и у нескольких
    # мастеров. Кеш живёт только во время чтения этой выборки.
    parse_interval = lru_cache(maxsize=256)(_booking_time_range)
    for row in db.execute(query.where(matches)):
        interval = parse_interval(row.date, row.time, row.duration or 0)
        if interval is not None:
            yield row, interval


def _pick_available_box(
    db: Session,
    *,
    booking_id: str | None,
    date_value: str,
    time_value: str,
    duration: int,
    resource_group: str | None = None,
    preferred_box: str | None = None,
) -> str | None:
    candidate_boxes = _compatible_box_names(db, resource_group)
    if preferred_box and preferred_box in candidate_boxes:
        candidate_boxes.remove(preferred_box)
        candidate_boxes.insert(0, preferred_box)
    if not candidate_boxes:
        return None
    if candidate_boxes[0] == DETAILING_REQUEST_BOX:
        return DETAILING_REQUEST_BOX
    candidate_range = _booking_time_range(date_value, time_value, duration)
    if candidate_range is None:
        return DETAILING_REQUEST_BOX if DETAILING_REQUEST_BOX in candidate_boxes else None
    busy = {
        row.box
        for row, interval in _slot_occupancy(db, date_value, candidate_boxes, booking_id=booking_id)
        if row.box != DETAILING_REQUEST_BOX and _time_ranges_overlap(*candidate_range, *interval)
    }
    return next((name for name in candidate_boxes if name not in busy), None)

    return None





def _booking_slot_availability(

    db: Session,

    *,

    date_value: str,

    duration: int,

    service_id: str | None = None,

    resource_group: str | None = None,

) -> BookingAvailabilityPayload:

    parsed_date = _parse_booking_datetime(date_value, "00:00")

    if parsed_date is None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Укажите дату в формате ДД.ММ.ГГГГ",

        )



    day_schedule = db.scalar(

        select(ScheduleEntry).where(ScheduleEntry.day_index == _py_weekday_to_schedule_index(parsed_date.weekday()))

    )

    if day_schedule is None or not day_schedule.active:

        return BookingAvailabilityPayload(date=date_value, duration=duration, slots=[])



    open_minutes = _parse_time_to_minutes(day_schedule.open_time)

    close_minutes = _parse_time_to_minutes(day_schedule.close_time)

    if open_minutes is None or close_minutes is None:

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="Некорректно настроен график работы",

        )



    service = db.get(Service, service_id) if service_id else None

    rental = _is_box_rental_service(service)
    if rental:
        duration = ((duration + 59) // 60) * 60
    active_boxes, hourly_prices = _booking_box_catalog(
        db, resource_group or _service_resource_group(service),
        rental_fallback=service.price if rental and service is not None else None,
    )
    busy_intervals: dict[str, list[tuple[datetime, datetime]]] = {}
    for row, interval in _slot_occupancy(db, date_value, active_boxes):
        if row.box != DETAILING_REQUEST_BOX:
            busy_intervals.setdefault(row.box, []).append(interval)
    for box_intervals in busy_intervals.values():
        box_intervals.sort(reverse=True)

    slots: list[BookingAvailabilitySlotPayload] = []
    now_local = _business_wall_time().replace(second=0, microsecond=0)

    for slot in _build_schedule_slots(open_minutes, close_minutes):

        slot_start = _parse_time_to_minutes(slot)

        if slot_start is None:

            continue

        slot_end = slot_start + duration

        if slot_start < open_minutes or slot_end > close_minutes:

            slots.append(

                BookingAvailabilitySlotPayload(

                    time=slot,

                    available=False,

                    freeBoxes=0,

                    occupiedBoxes=len(active_boxes),

                )

            )

            continue



        slot_dt = parsed_date + timedelta(minutes=slot_start)
        slot_end_dt = parsed_date + timedelta(minutes=slot_end)
        free_boxes = 0
        is_past = slot_dt < now_local
        rental_box = None
        # Слоты идут по возрастанию. Закончившиеся интервалы больше не понадобятся,
        # у оставшихся достаточно проверить самое раннее начало.
        for box_name in active_boxes:
            intervals = busy_intervals.get(box_name)
            while intervals and intervals[-1][1] <= slot_dt:
                intervals.pop()
            if intervals and intervals[-1][0] < slot_end_dt:
                continue
            free_boxes += 1
            if rental and not is_past and rental_box is None:
                rental_box = box_name

        slots.append(

            BookingAvailabilitySlotPayload(

                time=slot,

                available=free_boxes > 0 and not is_past,
                rentalBox=rental_box,
                rentalPrice=hourly_prices[rental_box] * (duration // 60) if rental_box else None,

                freeBoxes=free_boxes,

                occupiedBoxes=max(0, len(active_boxes) - free_boxes),

            )

        )

    return BookingAvailabilityPayload(date=date_value, duration=duration, slots=slots)





def _ensure_booking_has_no_conflicts(

    db: Session,

    *,

    booking_id: str | None,

    date_value: str,

    time_value: str,

    duration: int,

    box: str | None,

    worker_ids: set[str],

    status_value: str,

) -> None:

    if status_value not in BOOKING_ACTIVE_STATUSES:

        return



    candidate_range = _booking_time_range(date_value, time_value, duration)

    if candidate_range is None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Укажите корректные дату, время и длительность",

        )

    physical_boxes = [box] if box and box != DETAILING_REQUEST_BOX else []
    busy_names = set()
    for row, interval in _slot_occupancy(
        db, date_value, physical_boxes, booking_id=booking_id, worker_ids=worker_ids,
    ):
        if not _time_ranges_overlap(*candidate_range, *interval):
            continue
        if row.box in physical_boxes:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Бокс «{box}» занят в это время",
            )
        if worker_ids and row.worker_id is not None:
            busy_names.add(row.worker_name or row.worker_id)
    if busy_names:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Мастер занят в это время: {', '.join(sorted(busy_names))}",
        )


_BOOKING_SLOT_CONFLICT_DETAIL = "Бокс уже занят в это время — обновите календарь и попробуйте снова"


def _find_by_op_key(db: Session, model, op_key: str, *, tries: int = 5):
    """Найти запись по ключу идемпотентности с bounded retry.

    Проигравший гонку может не видеть незакоммиченную строку победителя —
    ждём до ~1с только на конфликтном пути (обычный replay попадает сразу).
    """
    for _ in range(tries):
        row = db.scalar(select(model).where(model.op_key == op_key))
        if row is not None:
            return row
        time_module.sleep(0.2)
    return None


def _resolve_booking_write_conflict(
    db: Session,
    exc: IntegrityError,
    *,
    op_key: str | None,
    fingerprint: str | None = None,
    role: str | None = None,
    booking_id: str | None = None,
    box: str | None = None,
    date_value: str | None = None,
    time_value: str | None = None,
) -> BookingPayload:
    """Разобрать IntegrityError записи брони (T3) — всегда возвращает или кидает.

    Определение причины — lookup'ом, а не парсингом текста ошибки (SQLite не
    отдаёт имя индекса): сначала replay по op_key, затем поиск активного
    занятия слота → 409, иначе переброс исходного исключения.
    """
    db.rollback()
    if op_key:
        existing = _find_by_op_key(db, Booking, op_key)
        if existing is not None:
            check_replay(existing, fingerprint)
            return _booking_payload_for_response(db, existing, role)
    if box:
        clash = db.scalar(
            select(Booking.id).where(
                Booking.box == box,
                Booking.date == date_value,
                Booking.time == time_value,
                Booking.deleted_at.is_(None),
                Booking.status.in_(BOOKING_ACTIVE_STATUSES),
                Booking.id != (booking_id or ""),
            ).limit(1)
        )
        if clash is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail=_BOOKING_SLOT_CONFLICT_DETAIL
            )
    raise exc





def _load_penalties(
    db: Session, *, worker_ids: set[str] | None = None, details: bool = True,
) -> list[Penalty]:
    if worker_ids is not None and not worker_ids:
        return []
    query = select(Penalty)
    if details:
        query = query.options(joinedload(Penalty.worker).load_only(StaffUser.name)).order_by(
            Penalty.created_at.desc()
        )
    else:
        # Для вычисления процента не нужны текст жалобы и профиль сотрудника.
        query = query.options(load_only(
            Penalty.worker_id, Penalty.created_at, Penalty.active_until, Penalty.revoked_at,
        ))
    if worker_ids is not None:
        query = query.where(Penalty.worker_id.in_(worker_ids))
    return list(db.scalars(query))





def _complaints_by_worker(penalties: list[Penalty]) -> dict[str, list[Penalty]]:

    grouped: dict[str, list[Penalty]] = {}

    for penalty in penalties:

        grouped.setdefault(penalty.worker_id, []).append(penalty)

    return grouped





def _normalize_worker_rules(db: Session) -> None:

    changed = False

    workers = db.scalars(select(StaffUser).where(StaffUser.role == "worker")).all()

    for worker in workers:

        capped_percent = clamp_worker_percent(worker.default_percent)

        if worker.default_percent != capped_percent:

            worker.default_percent = capped_percent

            worker.updated_at = _now()

            changed = True



    booking_links = db.scalars(select(BookingWorker)).all()

    for link in booking_links:

        capped_percent = clamp_worker_percent(link.percent)

        if link.percent != capped_percent:

            link.percent = capped_percent

            changed = True



    penalties = db.scalars(select(Penalty)).all()

    for penalty in penalties:

        if penalty.active_until is None:

            penalty.active_until = complaint_active_until(penalty.created_at)

            changed = True



    if changed:

        db.flush()





def _worker_payload(worker: StaffUser) -> WorkerPayload:

    return WorkerPayload(

        id=worker.id,

        role=worker.role,  # type: ignore[arg-type]

        name=worker.name,

        experience=worker.experience,

        defaultPercent=clamp_worker_percent(worker.default_percent),

        salaryBase=worker.salary_base,

        salaryPerShift=getattr(worker, "salary_per_shift", 0) or 0,

        available=worker.available,

        active=worker.active,

        phone=worker.phone,

        email=worker.email,

        city=worker.city,

        specialty=worker.specialty,

        about=worker.about,

        telegramChatId=worker.telegram_chat_id or "",

        extraRoles=list(worker.extra_roles or []),

    )





def _is_legacy_piggy_purchase(entry: PayrollEntry) -> bool:
    return (
        entry.kind == "bonus"
        and bool(entry.expense_id)
        and (entry.note or "").startswith("Компенсация расхода из своих денег (")
    )


def _payroll_entry_payload(entry: PayrollEntry, actor_name: str) -> PayrollEntryPayload:

    return PayrollEntryPayload(

        id=entry.id,

        workerId=entry.worker_id,

        kind=entry.kind,  # type: ignore[arg-type]

        kindLabel="Долг копилки" if _is_legacy_piggy_purchase(entry) else None,

        amount=money_int(entry.amount),

        note=entry.note or "",

        createdAt=entry.created_at,

        createdByRole=entry.actor_role,  # type: ignore[arg-type]

        createdByName=actor_name,

        entryDate=entry.entry_date,

    )





def _payroll_rows(db: Session, query) -> Iterable:
    """Читаем ведомость последовательно, не удерживая весь архив в ORM-сессии."""
    with db.scalars(query.execution_options(yield_per=500)) as rows:
        yield from rows


def _booking_date_key():
    """Ключ ГГГГММДД для ведомости и истории, включая старые даты ISO."""
    return case(
        (Booking.date.like("____-__-__"), func.replace(Booking.date, "-", "")),
        else_=_dmy_key(Booking.date),
    )


def _payroll_bookings_query(worker_ids: list[str] | set[str]):
    # yield_per несовместим с joinedload коллекции верхнего уровня.
    return select(Booking).options(
        load_only(
            Booking.id, Booking.service_id, Booking.service, Booking.price, Booking.services,
            Booking.date, Booking.time, Booking.created_at, Booking.plate, Booking.car,
            Booking.outsource_amount, Booking.is_outsource, Booking.materials_written_off,
            Booking.money_split_overrides, Booking.money_split_snapshot,
        ),
        selectinload(Booking.worker_links),
        selectinload(Booking.materials),
        selectinload(Booking.additional_services).joinedload(BookingAdditionalService.worker_links),
    ).where(
        Booking.deleted_at.is_(None), Booking.status == "completed", _assigned_to_workers(worker_ids),
    ).order_by(_booking_date_key().desc(), Booking.time.desc(), Booking.created_at.desc())


def _worker_payroll_summaries(
    db: Session,
    workers: Sequence[StaffUser],
    complaints_by_worker: dict[str, list[Penalty]],
    *,
    loaded_bookings: list[Booking] | None = None,
    catalog: SplitCatalog | None = None,
    preview_limit: int | None = None,
) -> dict[str, WorkerPayrollSummaryPayload]:
    if not workers:
        return {}
    worker_ids = {worker.id for worker in workers}
    if loaded_bookings is None:
        completed_bookings = _payroll_rows(db, _payroll_bookings_query(worker_ids))
    else:
        # Сессия уже выбрала записи и назначения в порядке зарплатной ведомости.
        completed_bookings = (
            booking for booking in loaded_bookings
            if any(link.worker_id in worker_ids for link in booking.worker_links)
            or any(link.worker_id in worker_ids for service in booking.additional_services
                   for link in service.worker_links)
        )
    entries = _payroll_rows(
        db,
        select(PayrollEntry)
        .where(_salary_entry_condition(), PayrollEntry.worker_id.in_(worker_ids))
        .order_by(PayrollEntry.created_at.desc())
    )
    return _worker_payroll_summaries_from_data(
        db, workers, completed_bookings, entries, complaints_by_worker, catalog=catalog,
        preview_limit=preview_limit,
    )


def _salary_additional_earnings(booking: Booking, split: dict) -> dict[str, int]:
    """Доплаты из тех же связок, что и при расчёте сплита. Общая сумма заморожена."""
    amounts: dict[str, int] = {}
    for service in booking.additional_services:
        for link, amount in _asvc_worker_payments(service):
            amounts[link.worker_id] = amounts.get(link.worker_id, 0) + amount
    return {
        worker_id: min(amount, split["master_by_worker"].get(worker_id, 0))
        for worker_id, amount in amounts.items()
    }


@dataclass
class _WorkerPayrollTotals:
    """Итоги за весь период и только те строки, которые попадут в ответ."""

    completed: int = 0
    revenue: int = 0
    earned: int = 0
    extra: int = 0
    by_kind: dict[str, int] = dataclass_field(default_factory=dict)
    bookings: list[WorkerPayrollBookingPayload] = dataclass_field(default_factory=list)
    entries: list[PayrollEntry] = dataclass_field(default_factory=list)

    def add_booking(self, booking: Booking, earned: int, extra: int) -> None:
        self.completed += 1
        self.revenue += booking.price
        self.earned += earned
        self.extra += extra


def _worker_payroll_summaries_from_data(
    db: Session,
    workers: Sequence[StaffUser],
    completed_bookings: Iterable[Booking],
    entries: Iterable[PayrollEntry],
    complaints_by_worker: dict[str, list[Penalty]],
    shift_from: date | None = None,
    shift_to: date | None = None,
    period: str = "all",
    *,
    catalog: SplitCatalog | None = None,
    preview_limit: int | None = None,
) -> dict[str, WorkerPayrollSummaryPayload]:
    if not workers:
        return {}
    actors = {worker.id: worker.name for worker in workers}
    # Владельцы-мастера (extra_roles) остаются в расчётке — регрессия e4674679:
    # фильтр исключал и их, из-за чего правки ЗП из архива не меняли страницу «Зарплаты».
    workers = [
        worker for worker in workers if worker.role != "owner" or _is_owner_master(worker)
    ]
    if not workers:
        return {}
    totals = {worker.id: _WorkerPayrollTotals() for worker in workers}
    booking_limit = 12 if preview_limit is None else min(12, preview_limit)
    entry_limit = 20 if preview_limit is None else min(20, preview_limit)
    for booking in completed_bookings:
        if catalog is None:
            catalog = load_split_catalog(db)
        split = _booking_split_auto(
            db, booking, complaints_by_worker, allocate_owner_ids=False, catalog=catalog,
        )
        master_by_worker = split["master_by_worker"]
        additional_by_worker = _salary_additional_earnings(booking, split)

        # Track which workers we've already added via worker_links
        processed_workers = set()
        
        for link in booking.worker_links:
            if link.worker_id not in totals:
                continue
            processed_workers.add(link.worker_id)
            # Сплит уже учитывает ручную сумму вместо основной услуги и допы сверху.
            earned = master_by_worker.get(link.worker_id, 0)
            extra = additional_by_worker.get(link.worker_id, 0)
            summary = totals[link.worker_id]
            summary.add_booking(booking, earned, extra)
            if len(summary.bookings) >= booking_limit:
                continue
            percent = adjusted_booking_percent(
                link.percent,
                complaints_by_worker.get(link.worker_id, []),
                date_value=booking.date,
                time_value=booking.time,
                fallback=booking.created_at,
            )
            summary.bookings.append(
                WorkerPayrollBookingPayload(
                    bookingId=booking.id,
                    service=booking.service,
                    date=booking.date,
                    time=booking.time,
                    price=booking.price,
                    percent=percent,
                    earned=earned,
                    mainEarned=earned - extra,
                    asvcEarned=extra,
                    overrideEarned=link.override_earned,
                    car=booking.car,
                    plate=booking.plate,
                )
            )
        
        # Now add workers who are ONLY on additional services
        for asvc in booking.additional_services or []:
            for alink in asvc.worker_links:
                if alink.worker_id in totals and alink.worker_id not in processed_workers:
                    # This worker is on additional service but NOT on main service
                    processed_workers.add(alink.worker_id)
                    earned = master_by_worker.get(alink.worker_id, 0)
                    summary = totals[alink.worker_id]
                    summary.add_booking(booking, earned, earned)
                    if len(summary.bookings) >= booking_limit:
                        continue
                    percent = alink.percent
                    summary.bookings.append(
                        WorkerPayrollBookingPayload(
                            bookingId=booking.id,
                            service=booking.service,
                            date=booking.date,
                            time=booking.time,
                            price=booking.price,
                            percent=percent,
                            earned=earned,
                            mainEarned=0,
                            asvcEarned=earned,
                            overrideEarned=None,
                            car=booking.car,
                            plate=booking.plate,
                        )
                    )
    for entry in entries:
        if entry.worker_id not in totals:
            continue
        summary = totals[entry.worker_id]
        # Округление каждой проводки совпадает с _payroll_entry_payload.
        summary.by_kind[entry.kind] = summary.by_kind.get(entry.kind, 0) + money_int(entry.amount)
        if len(summary.entries) < entry_limit:
            summary.entries.append(entry)
    actor_ids = {entry.actor_id for summary in totals.values() for entry in summary.entries}
    for missing in id_batches(actor_ids - actors.keys()):
        actors.update({key: name for key, name in db.execute(select(StaffUser.id, StaffUser.name).where(StaffUser.id.in_(missing)))})
    result: dict[str, WorkerPayrollSummaryPayload] = {}
    from datetime import date as _date
    # Инспекции смен не зависят от мастера — вычисляем один раз для всех,
    # а не повторно на каждого мастера (иначе лишние чтения настроек в БД).
    inspections = _admin_shift_inspections_state(db)
    today = _local_today()
    for worker in workers:
        summary = totals[worker.id]
        bonus_total = summary.by_kind.get("bonus", 0)
        advance_total = summary.by_kind.get("advance", 0)
        deduction_total = summary.by_kind.get("deduction", 0)
        fine_total = summary.by_kind.get("fine", 0)
        payout_total = summary.by_kind.get("payout", 0)
        adjustment_total = summary.by_kind.get("adjustment", 0)
        shift_count, _shift_dates = _compute_shift_attendance(
            inspections,
            worker.id,
            shift_from or _date(2000, 1, 1),
            shift_to or today,
        )
        salary_per_shift = getattr(worker, "salary_per_shift", 0) or 0
        shift_pay_total = shift_count * salary_per_shift
        base_from = shift_from or today.replace(day=1)
        base_to = shift_to or today
        period_base_salary = money_int(
            salary_base_for_period(
                worker.salary_base, base_from, base_to, period=period,
                today=today,
            )
        )
        total_accrued = (
            summary.earned
            + period_base_salary
            + shift_pay_total
            + bonus_total
            + max(adjustment_total, 0)
        )
        total_deducted = (
            advance_total + deduction_total + fine_total + payout_total + max(-adjustment_total, 0)
        )
        result[worker.id] = WorkerPayrollSummaryPayload(
            completedBookings=summary.completed,
            completedRevenue=summary.revenue,
            accruedFromBookings=summary.earned,
            accruedMain=summary.earned - summary.extra,
            accruedAsvc=summary.extra,
            baseSalary=period_base_salary,
            shiftPayTotal=shift_pay_total,
            shiftCount=shift_count,
            bonusTotal=bonus_total,
            adjustmentTotal=adjustment_total,
            advanceTotal=advance_total,
            deductionTotal=deduction_total,
            fineTotal=fine_total,
            payoutTotal=payout_total,
            totalAccrued=total_accrued,
            totalDeducted=total_deducted,
            balance=total_accrued - total_deducted,
            bookingItems=summary.bookings,
            entries=[
                _payroll_entry_payload(entry, actors.get(entry.actor_id, "Сотрудник"))
                for entry in summary.entries
            ],
        )
    return result





def _worker_payload_with_payroll(

    worker: StaffUser,

    payroll_summaries: dict[str, WorkerPayrollSummaryPayload] | None = None,

) -> WorkerPayload:

    payload = _worker_payload(worker)

    if payroll_summaries is not None:

        payload.payrollSummary = payroll_summaries.get(

            worker.id, WorkerPayrollSummaryPayload(baseSalary=worker.salary_base)

        )

    return payload





def _booking_payload(

    booking: Booking, complaints_by_worker: dict[str, list[Penalty]] | None = None

) -> BookingPayload:

    svc_list = booking.services if isinstance(booking.services, list) else []

    booking_services = [

        BookingServiceItem(

            name=s['name'],

            serviceId=s['serviceId'],

            price=float(s.get('price', 0)),

            duration=int(s.get('duration', 30)),

        )

        for s in svc_list

    ]

    additional_services = [

        AdditionalServicePayload(

            id=asvc.id,

            serviceId=asvc.service_id,

            name=asvc.name,

            price=asvc.price,

            duration=asvc.duration,

            status=asvc.status,

            priceMode=asvc.price_mode or "add",

            isOutsource=asvc.is_outsource,

            outsourceAmount=asvc.outsource_amount,

            outsourcerId=asvc.outsourcer_id,

            createdAt=asvc.created_at,

            workers=[

                AdditionalServiceWorkerPayload(

                    workerId=w.worker_id,

                    workerName=w.worker_name,

                    percent=w.percent,
                    payType=w.pay_type or "percent",
                    fixedAmount=w.fixed_amount,

                )

                for w in asvc.worker_links

            ],

        )

        for asvc in booking.additional_services

    ]

    return BookingPayload(

        id=booking.id,

        clientId=booking.client_id,

        clientName=booking.client_name,

        clientPhone=booking.client_phone,

        service=booking.service,

        serviceId=booking.service_id,

        date=booking.date,

        time=booking.time,

        duration=booking.duration,

        price=booking.price,

        status=type_cast(BookingStatus, booking.status),

        workers=[

            BookingWorkerPayload(

                workerId=link.worker_id,

                workerName=link.worker_name,

                percent=adjusted_booking_percent(

                    link.percent,

                    (complaints_by_worker or {}).get(link.worker_id, []),

                    date_value=booking.date,

                    time_value=booking.time,

                    fallback=booking.created_at,

                ),
                payType=link.pay_type or "percent",
                fixedAmount=link.fixed_amount,

            )

            for link in booking.worker_links

        ],

        box=booking.box,

        paymentType=type_cast(PaymentType, {"card": "transfer", "online": "invoice"}.get(booking.payment_type, booking.payment_type)),

        paymentSettled=booking.payment_settled,

        createdAt=_as_utc(booking.created_at),

        notes=booking.notes,

        car=booking.car,

        plate=booking.plate,

        plateType=booking.plate_type or "russian",

        services=booking_services,

        additionalServices=additional_services,
        materials=[
            BookingMaterialPayload(
                id=mat.id,
                stockItemId=mat.stock_item_id,
                name=mat.name,
                qty=mat.qty,
                unit=mat.unit,
                unitPrice=float(mat.unit_price),
            )
            for mat in booking.materials
        ],
        materialsWrittenOff=booking.materials_written_off,
        startedAt=booking.started_at,
        completedAt=booking.completed_at,
        source=getattr(booking, "source", None),
        referralSource=getattr(booking, "referral_source", None) or "",
        isRepeatVisit=bool(getattr(booking, "is_repeat_visit", False)),
        cancelReason=getattr(booking, "cancel_reason", None) or "",
        cancelComment=getattr(booking, "cancel_comment", None) or "",
        cancelledAt=getattr(booking, "cancelled_at", None),
        isOutsource=bool(booking.is_outsource),
        outsourceAmount=booking.outsource_amount,
        outsourcerId=booking.outsourcer_id,
        mainBaseAmount=_booking_main_base(booking),
    )


# Роли, которые заполняют записи и видят суммы аутсорса (отчёты — только owner/accountant).
OUTSOURCE_VISIBLE_ROLES = {"owner", "admin", "accountant"}


def _hide_outsource_for_role(payload: BookingPayload, role: str | None) -> BookingPayload:
    """Мастер и клиент не видят суммы аутсорса и исполнителя. role=None — без фильтра."""
    if role is None or role in OUTSOURCE_VISIBLE_ROLES:
        return payload
    hidden = payload.model_copy(
        update={"isOutsource": False, "outsourceAmount": None, "outsourcerId": None}
    )
    hidden.additionalServices = [
        item.model_copy(update={"outsourceAmount": None, "outsourcerId": None})
        for item in payload.additionalServices
    ]
    return hidden





def _notification_payload(notification: Notification) -> NotificationPayload:

    return NotificationPayload(

        id=notification.id,

        recipientRole=notification.recipient_role,  # type: ignore[arg-type]

        recipientId=notification.recipient_id,

        message=notification.message,

        read=notification.read,

        createdAt=notification.created_at,

    )


def _notification_recipient_filter(role: str, actor_id: str):
    if role in {"client", "worker"}:
        return Notification.recipient_id == actor_id
    if role in {"admin", "accountant", "owner"}:
        return or_(Notification.recipient_id == actor_id, Notification.recipient_id.is_(None))
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")


def _visible_notifications(db: Session, role: str, actor_id: str) -> list[NotificationPayload]:
    # У администратора и бухгалтера общая лента. При опросе мастером
    # сразу строим ответ из строк, без второго списка ORM-объектов.
    role_filter = (
        Notification.recipient_role.in_(("admin", "accountant"))
        if role in {"admin", "accountant"} else Notification.recipient_role == role
    )
    query = (
        select(
            Notification.id, Notification.recipient_role, Notification.recipient_id,
            Notification.message, Notification.read, Notification.created_at,
        )
        .where(Notification.deleted_at.is_(None), role_filter, _notification_recipient_filter(role, actor_id))
        .order_by(Notification.created_at.desc())
        .execution_options(yield_per=500)
    )
    return [
        NotificationPayload(
            id=notification_id, recipientRole=recipient_role, recipientId=recipient_id,
            message=message, read=read, createdAt=created_at,
        )
        for notification_id, recipient_role, recipient_id, message, read, created_at in db.execute(query)
    ]





def _stock_payload(item: StockItem) -> StockItemPayload:

    return StockItemPayload(
        id=item.id,
        name=item.name,
        qty=item.qty,
        unit=item.unit,
        unitPrice=float(item.unit_price),
        category=item.category,
        categoryId=item.category_id,
    )





def _repayment_expense_ids(db: Session, ids: list[str] | None = None) -> set[str]:
    """Расход уже признан при покупке за свои. Погашение меняет только кассу и долг."""
    query = select(PiggyBankTransaction.expense_id).where(
        PiggyBankTransaction.deleted_at.is_(None),
        PiggyBankTransaction.transaction_type == "debt_repayment",
        PiggyBankTransaction.expense_id.is_not(None),
    )
    if ids is None:
        return {value for value in db.scalars(query) if value is not None}
    return {value for batch in id_batches(ids)
            for value in db.scalars(query.where(PiggyBankTransaction.expense_id.in_(batch))) if value is not None}


def _expense_payload(expense: Expense, repayment_ids: set[str] | None = None) -> ExpensePayload:

    return ExpensePayload(

        id=expense.id,

        title=expense.title,

        amount=float(money(expense.amount)),

        category=expense.category,

        date=expense.date,

        note=expense.note,

        resourceGroup=expense.resource_group,
        isDebtRepayment=repayment_ids is not None and expense.id in repayment_ids,

    )




def _income_payload(income: Income) -> IncomePayload:

    # T3: единый конструктор ответа (create + replay повтора).

    return IncomePayload(

        id=income.id,

        amount=float(money(income.amount)),

        source=income.source,

        note=income.note,

        createdById=income.created_by_id,

        date=income.date,

        resourceGroup=income.resource_group,

        createdAt=income.created_at,

    )




def _penalty_payload(penalty: Penalty) -> PenaltyPayload:

    worker_name = penalty.worker.name if penalty.worker else ""

    return PenaltyPayload(

        id=penalty.id,

        workerId=penalty.worker_id,

        workerName=worker_name,

        ownerId=penalty.owner_id,

        title=penalty.title,

        reason=penalty.reason,

        createdAt=penalty.created_at,

        activeUntil=penalty.active_until or complaint_active_until(penalty.created_at),

        revokedAt=penalty.revoked_at,

    )





def _service_payload(service: Service) -> ServicePayload:

    return ServicePayload(

        id=service.id,

        name=service.name,

        category=service.category,

        price=service.price,

        duration=service.duration,

        resourceGroup=(service.resource_group or DEFAULT_RESOURCE_GROUP).strip()

        or DEFAULT_RESOURCE_GROUP,

        washType=service.wash_type or "",

        desc=service.description,

        active=service.active,

        materialConsumption=service.material_consumption,

        isFixedMaster=service.is_fixed_master,
        masterPayType=type_cast(MasterPayType, service.master_pay_type or ""),
        masterPayValue=service.master_pay_value or 0,
        piggyPayType=type_cast(PiggyPayType, service.piggy_pay_type or ""),
        piggyPayValue=service.piggy_pay_value or 0,
        ownerPayType=type_cast(OwnerPayType, service.owner_pay_type or ""),
        ownerPayValue=service.owner_pay_value or 0,
        ownerSplitEnabled=service.owner_split_enabled if service.owner_split_enabled is not None else True,
        materials=service.materials or [],
        splitOrder=service.split_order or [],
        piggyTarget=service.piggy_target or "",
        formulaError=formula_tail_error(
            piggy_pay_type=service.piggy_pay_type,
            piggy_pay_value=service.piggy_pay_value,
            owner_pay_type=service.owner_pay_type,
            owner_pay_value=service.owner_pay_value,
            owner_split_enabled=service.owner_split_enabled,
        ),

    )





def _box_payload(box: Box) -> BoxPayload:

    return BoxPayload(

        id=box.id,

        name=box.name,

        resourceGroup=(box.resource_group or DEFAULT_RESOURCE_GROUP).strip()

        or DEFAULT_RESOURCE_GROUP,

        pricePerHour=box.price_per_hour,

        active=box.active,

        description=box.description,

    )





def _visible_boxes(db: Session) -> list[Box]:

    boxes = db.scalars(select(Box).order_by(Box.name.asc())).all()

    wash_order_map = {name: index for index, name in enumerate(WASH_BOX_NAMES)}

    detailing_order_map = {name: index for index, name in enumerate(DETAILING_BOX_NAMES)}



    def box_order(box: Box) -> tuple[int, int, str, str]:

        resource_group = _resource_group_key(

            box.resource_group or _default_box_resource_group(box)

        )

        if resource_group == DETAILING_RESOURCE_GROUP:

            group_order = 1

            name_order = detailing_order_map.get(box.name, len(detailing_order_map))

        else:

            group_order = 0

            name_order = wash_order_map.get(box.name, len(wash_order_map))

        return (group_order, name_order, _normalized_text(box.name).lower(), box.id)



    return sorted(

        boxes,

        key=box_order,

    )





def _schedule_payload(entry: ScheduleEntry) -> SchedulePayload:

    return SchedulePayload(

        dayIndex=entry.day_index,

        day=entry.day_label,

        open=entry.open_time,

        close=entry.close_time,

        active=entry.active,

    )





_ADMIN_NOTIFICATION_DEFAULTS = {
    "newBooking": True,
    "cancelled": True,
    "paymentDue": False,
    "workerAssigned": True,
    "reminders": True,
}
_WORKER_NOTIFICATION_DEFAULTS = {
    "newTask": True,
    "taskUpdate": True,
    "payment": True,
    "reminders": True,
    "sms": False,
}


def _settings_payload(db: Session) -> SettingsBundlePayload:
    admin_profile_default = {

        "name": "Администратор",

        "email": "",

        "phone": "",

        "telegramChatId": "",

    }

    owner_company_default = {

        "name": "ATMOSFERA",

        "legalName": "",

        "inn": "",

        "address": "",

        "phone": "",

        "email": "",

        "operatingMode": "open",

    }

    owner_notification_default = {

        "telegramBot": True,

        "emailReports": True,

        "smsReminders": False,

        "lowStock": True,

        "dailyReport": True,

        "weeklyReport": False,

        "bookingReminders": True,

        "bookingReminderHours": 24,

        "bookingReminderDays": 1,

    }

    owner_integrations_default = {

        "telegram": True,

        "yookassa": False,

        "amoCrm": False,

        "googleCalendar": False,

    }

    owner_security_default = {"twoFactor": False}

    defaults: dict[str, dict[str, Any]] = {
        "admin_profile": admin_profile_default,
        "admin_notification_settings": _ADMIN_NOTIFICATION_DEFAULTS,
        "owner_company": owner_company_default,
        "owner_notification_settings": owner_notification_default,
        "owner_integrations": owner_integrations_default,
        "owner_security": owner_security_default,
        "worker_notification_settings": {},
    }
    rows = {
        setting.key: setting.value
        for setting in db.scalars(select(AppSetting).where(AppSetting.key.in_(tuple(defaults))))
    }
    values = {key: _merge_setting_dict(rows.get(key), default) for key, default in defaults.items()}
    admin_profile = values["admin_profile"]

    admin_staff = db.scalar(

        select(StaffUser).options(load_only(
            StaffUser.name, StaffUser.email, StaffUser.phone, StaffUser.telegram_chat_id,
        ))
        .where(StaffUser.role == "admin")
        .order_by(StaffUser.created_at.asc())
        .limit(1)
    )

    if admin_staff is not None:

        admin_profile = {

            **admin_profile,

            "name": admin_staff.name,

            "email": admin_staff.email,

            "phone": admin_staff.phone,

            "telegramChatId": admin_staff.telegram_chat_id or "",

        }

    owner_security = values["owner_security"]
    if owner_security.get("twoFactor"):
        owner_staff = _primary_owner(db)
        if not (owner_staff and _safe_text(owner_staff.telegram_chat_id).strip()):
            owner_security = {"twoFactor": False}

    return SettingsBundlePayload(

        adminProfile=AdminProfilePayload.model_validate(admin_profile),

        adminNotificationSettings=AdminNotificationSettings.model_validate(values["admin_notification_settings"]),
        ownerCompany=OwnerCompanyPayload.model_validate(values["owner_company"]),
        ownerNotificationSettings=OwnerNotificationSettings.model_validate(
            values["owner_notification_settings"],
        ),
        ownerIntegrations=OwnerIntegrationsPayload.model_validate(values["owner_integrations"]),
        ownerSecurity=OwnerSecurityPayload.model_validate(owner_security),
        workerNotificationSettings={
            worker_id: WorkerNotificationSettings.model_validate(
                _merge_setting_dict(value, _WORKER_NOTIFICATION_DEFAULTS)
            )
            for worker_id, value in values["worker_notification_settings"].items()
        },

    )





def _empty_settings_payload() -> SettingsBundlePayload:

    return SettingsBundlePayload(

        adminProfile=AdminProfilePayload(

            name="", email="", phone="", telegramChatId=""

        ),

        adminNotificationSettings=AdminNotificationSettings(

            newBooking=False,

            cancelled=False,

            paymentDue=False,

            workerAssigned=False,

            reminders=False,

        ),

        ownerCompany=OwnerCompanyPayload(

            name="",

            legalName="",

            inn="",

            address="",

            phone="",

            email="",

        ),

        ownerNotificationSettings=OwnerNotificationSettings(

            telegramBot=False,

            emailReports=False,

            smsReminders=False,

            lowStock=False,

            dailyReport=False,

            weeklyReport=False,

            bookingReminders=False,

            bookingReminderHours=24,

            bookingReminderDays=1,

        ),

        ownerIntegrations=OwnerIntegrationsPayload(

            telegram=False,

            yookassa=False,

            amoCrm=False,

            googleCalendar=False,

        ),

        ownerSecurity=OwnerSecurityPayload(twoFactor=False),

        workerNotificationSettings={},

    )





def _scoped_settings_payload(
    db: Session, role: str, actor_id: str
) -> SettingsBundlePayload:
    if role == "owner":
        return _settings_payload(db)

    scoped = _empty_settings_payload()
    if role in {"admin", "accountant"}:
        admin_staff = db.get(StaffUser, actor_id)
        if admin_staff is not None and admin_staff.role in {"admin", "accountant"}:
            scoped.adminProfile = AdminProfilePayload(
                name=admin_staff.name,
                email=admin_staff.email,
                phone=admin_staff.phone,
                telegramChatId=admin_staff.telegram_chat_id or "",
            )
            notifications = _setting(db, "admin_notification_settings", _ADMIN_NOTIFICATION_DEFAULTS)
            scoped.adminNotificationSettings = AdminNotificationSettings.model_validate(
                _merge_setting_dict(notifications, _ADMIN_NOTIFICATION_DEFAULTS)
            )
        else:
            full = _settings_payload(db)
            scoped.adminProfile = full.adminProfile
            scoped.adminNotificationSettings = full.adminNotificationSettings
    elif role == "worker":
        notifications = _setting(db, "worker_notification_settings", {})
        if isinstance(notifications, dict) and actor_id in notifications:
            scoped.workerNotificationSettings[actor_id] = WorkerNotificationSettings.model_validate(
                _merge_setting_dict(notifications[actor_id], _WORKER_NOTIFICATION_DEFAULTS)
            )
    return scoped





def _session_payload(session_data: dict) -> SessionPayload:

    return SessionPayload(
        databaseResetEnabled=session_data["role"] == "owner" and not session_data.get("isPreview") and _database_reset_enabled(),
        role=session_data["role"],

        actorId=session_data["actorId"],

        sessionId=session_data.get("sessionId", ""),

        login=session_data.get("login"),

        displayName=session_data["displayName"],

        isPreview=bool(session_data.get("isPreview")),

        realRole=session_data.get("realRole"),

        realDisplayName=session_data.get("realDisplayName"),

    )





def _mark_overdue_bookings_for_admin_review(db: Session) -> None:

    now_local = _business_wall_time().replace(second=0, microsecond=0)

    changed = False

    for booking in db.scalars(

        select(Booking).options(load_only(
            Booking.id, Booking.date, Booking.time, Booking.duration,
        )).where(

            Booking.status.in_(tuple(BOOKING_ACTIVE_STATUSES)),

            Booking.deleted_at.is_(None),

        )

    ).all():

        booking_range = _booking_time_range(

            booking.date, booking.time, booking.duration

        )

        if booking_range is None:

            continue

        _start_at, end_at = booking_range

        if end_at <= now_local:

            booking.status = "admin_review"

            changed = True

    if changed:

        db.commit()





def _session_booking_options(*, with_payroll: bool):
    # Эти JSON-поля отсутствуют в BookingPayload. Снимок и правки
    # распределения нужны только при расчёте ведомости в том же запросе.
    options = (*booking_split_options(), defer(Booking.google_event_ids))
    if with_payroll:
        return options
    return (*options, defer(Booking.money_split_snapshot), defer(Booking.money_split_overrides))


def _compact_booking_condition(history_from: date):
    # Незакрытые записи и «На уточнении» входят в счётчики за всё время.
    # Сохраняем также старые записи с нестандартной датой, в том числе ISO.
    return or_(
        Booking.status.not_in(("completed", "cancelled", "no_show")),
        ~Booking.date.like("__.__.____"),
        _dmy_key(Booking.date) >= history_from.strftime("%Y%m%d"),
    )


def _build_bootstrap(
    db: Session,
    session_data: dict,
    role_preview: RolePreviewState | None = None,
    compact: bool = False,
    include_history: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:

    role = session_data["role"]

    actor_id = session_data["actorId"]



    _mark_overdue_bookings_for_admin_review(db)



    services = db.scalars(select(Service).order_by(Service.name)).all()

    boxes = _visible_boxes(db)

    schedule = db.scalars(select(ScheduleEntry).order_by(ScheduleEntry.day_index)).all()

    owner_ids = [sid for sid, _, _, _ in PERMANENT_TELEGRAM_OWNERS]

    workers_query = (

        select(StaffUser)

        .where(
            StaffUser.role.in_(("admin", "worker", "accountant"))
            | StaffUser.id.in_(owner_ids)
            | _owner_master_condition()
        )

        .order_by(StaffUser.role.asc(), StaffUser.name.asc())

    )
    if role == "worker":
        workers_query = workers_query.where(StaffUser.id == actor_id)
    workers = [] if role == "client" else db.scalars(workers_query).all()

    clients: list[ClientSummaryPayload] = []
    dashboard_v2 = session_version == 2 and compact and defer_history and not include_history
    directory_count = 0
    clients_deferred = False
    stock_items: list[StockItemPayload] = []
    expenses: list[ExpensePayload] = []
    stock_rows: Sequence[StockItem] = []

    # Старые клиенты читают полные суммы и историю из compact-сессии.
    # Новый интерфейс запрашивает расчёт и архив отдельно при открытии экрана.
    staff_dashboard = compact and defer_history and not include_history and role in {"admin", "worker"}
    skip_payroll = staff_dashboard or (compact and role in {"owner", "accountant"})
    bookings_query = (
        select(Booking)
        .options(*_session_booking_options(with_payroll=bool(workers) and not skip_payroll))
        .where(Booking.deleted_at.is_(None))
        .order_by(_booking_date_key().desc(), Booking.time.desc(), Booking.created_at.desc())
    )
    history_from = None
    if staff_dashboard or (compact and not include_history and role in {"owner", "accountant"}):
        # Отказы за 30 дней + запас на разницу часовых поясов.
        history_from = _local_today() - timedelta(days=34)
        bookings_query = bookings_query.where(_compact_booking_condition(history_from))

    stock_query = select(StockItem).order_by(StockItem.name)

    expense_query = select(Expense).where(Expense.deleted_at.is_(None)).order_by(
        Expense.date.desc(), Expense.created_at.desc(), Expense.id.desc(),
    )
    income_query = select(Income).where(Income.deleted_at.is_(None)).order_by(
        Income.created_at.desc(), Income.id.desc(),
    )
    if dashboard_v2 and role in {"owner", "accountant"}:
        today = _local_today()
        expense_query = dashboard_budget(expense_query, Expense, today)
        income_query = dashboard_budget(income_query, Income, today)



    staff_profile = None

    penalties: list[PenaltyPayload] = []



    if role == "client":

        bookings_query = bookings_query.where(Booking.client_id == actor_id)

    else:

        staff_profile = db.get(StaffUser, actor_id)

        if role == "worker":

            # Мастер видит записи, где он назначен на основную услугу ИЛИ
            # участвует в доп. услуге (AdditionalServiceWorker).
            bookings_query = bookings_query.where(_assigned_to_workers([actor_id]))



        if role in {"admin", "owner", "accountant"}:

            if dashboard_v2:
                directory_count = client_count(db)
                clients_deferred = directory_count > INLINE_CLIENTS
            if not clients_deferred:
                vehicles_by_client = _client_vehicles_map(db)
                clients = [
                    _client_summary_payload(item, vehicles_by_client)
                    for item in db.scalars(client_directory())
                ]
                directory_count = len(clients)

            stock_rows = db.scalars(stock_query).all()
            stock_items = [_stock_payload(item) for item in stock_rows]

            if not compact or role != "admin":
                expense_rows = db.scalars(expense_query).all()
                repayment_ids = _repayment_expense_ids(db, [row.id for row in expense_rows] if dashboard_v2 else None)
                expenses = [_expense_payload(item, repayment_ids) for item in expense_rows]

    booking_rows = db.scalars(bookings_query).unique().all()
    # Проценты по основной услуге зависят и от жалоб на других мастеров записи.
    # Клиенту и мастеру не нужны данные о посторонних сотрудниках.
    complaint_ids = None
    if role in {"client", "worker"}:
        complaint_ids = {link.worker_id for row in booking_rows for link in row.worker_links}
        if role == "worker":
            complaint_ids.add(actor_id)
    all_penalties = _load_penalties(
        db, worker_ids=complaint_ids, details=role in {"owner", "worker"},
    )
    complaints_by_worker = _complaints_by_worker(all_penalties)
    if role == "owner":
        penalties = [_penalty_payload(item) for item in all_penalties]
    elif role == "worker":
        penalties = [_penalty_payload(item) for item in complaints_by_worker.get(actor_id, [])]

    # Владелец и бухгалтер запрашивают ведомость за выбранный период на экране зарплат.
    payroll_summaries: dict[str, WorkerPayrollSummaryPayload] | None = None if skip_payroll else {}
    if workers and payroll_summaries is not None:
        completed = [row for row in booking_rows if row.status == "completed"]
        catalog = None
        if completed:
            catalog = load_split_catalog(db, services=services) if role == "worker" else SplitCatalog(
                services={item.id: item for item in services},
                stock={item.id: item for item in stock_rows},
            )
        payroll_summaries = _worker_payroll_summaries(
            db, workers, complaints_by_worker, loaded_bookings=completed, catalog=catalog,
            # У мастера детализация открывается отдельно, администратору нужны 4 строки.
            preview_limit=(4 if role == "admin" else 0) if compact else None,
        )
    bookings = [

        _hide_outsource_for_role(_booking_payload(item, complaints_by_worker), role)

        for item in booking_rows

    ]

    notifications = _visible_notifications(db, role, actor_id)



    return BootstrapPayload(

        session=_session_payload(session_data),

        clientProfile=_client_payload(db, actor_id) if role == "client" else None,

        staffProfile=_worker_payload_with_payroll(staff_profile, payroll_summaries)

        if staff_profile

        else None,

        clients=clients,
        clientCount=directory_count,
        clientsDeferred=clients_deferred,
        bookings=bookings,
        bookingHistoryFrom=history_from.strftime("%d.%m.%Y") if history_from else None,

        notifications=notifications,

        stockItems=stock_items,
        stockCategories=[
            StockCategoryPayload(
                id=cat.id,
                name=cat.name,
                parentId=cat.parent_id,
            )
            for cat in db.scalars(select(StockCategory).order_by(StockCategory.name)).all()
        ] if not compact or role not in {"client", "worker"} else [],
        expenses=expenses,
        incomes=[_income_payload(item) for item in db.scalars(income_query)] if role in {"owner", "accountant"} else [],

        penalties=penalties,

        workers=[

            _worker_payload_with_payroll(worker, payroll_summaries)

            for worker in workers

        ]

        if role in {"admin", "owner", "accountant"}

        else [],

        services=[_service_payload(service) for service in services],

        boxes=[_box_payload(box) for box in boxes],

        schedule=[_schedule_payload(entry) for entry in schedule],

        settings=_scoped_settings_payload(db, role, actor_id),

        rolePreview=role_preview,

    )





def _resolve_user_from_init_data(authorization: str, db: Session) -> dict | None:

    try:

        validated = validate_telegram_init_data(
            authorization,
            settings.telegram_bot_token,
            max_age_seconds=settings.telegram_init_data_max_age_seconds,
            future_skew_seconds=settings.telegram_init_data_future_skew_seconds,
        )

    except ValueError:

        if settings.allow_insecure_client_auth:

            try:

                validated = validate_telegram_init_data(

                    authorization,

                    settings.telegram_bot_token,

                    skip_validation=True,

                    max_age_seconds=settings.telegram_init_data_max_age_seconds,

                    future_skew_seconds=settings.telegram_init_data_future_skew_seconds,

                )

            except ValueError:

                return None

        else:

            return None

    telegram_user = validated.get("user") or {}

    telegram_id = str(telegram_user.get("id")) if telegram_user.get("id") is not None else ""

    if not telegram_id:

        return None

    staff_matches = db.scalars(

        select(StaffUser).where(

            StaffUser.telegram_chat_id == telegram_id,

            or_(

                StaffUser.active.is_(True),

                # Скрытый создатель деактивирован, но сохраняет доступ к

                # системным функциям (сброс базы, вход через Telegram).

                StaffUser.is_primary_owner.is_(True),

            ),

        )

    ).all()

    if len(staff_matches) > 1:

        # Дубль привязки: молча выбрать первого — отдать сессию не тому сотруднику.

        raise HTTPException(

            status_code=status.HTTP_409_CONFLICT,

            detail="Telegram привязан к нескольким сотрудникам — обратитесь к владельцу",

        )

    staff = staff_matches[0] if staff_matches else None

    if staff is not None:

        return {

            "role": staff.role,

            "actorId": staff.id,

            "login": staff.login,

            "displayName": staff.name,

            "sessionId": "",

        }

    client = db.scalar(

        select(Client).where(

            Client.telegram_id == telegram_id,

            Client.deleted_at.is_(None),

        )

    )

    if client is not None:

        return {

            "role": "client",

            "actorId": client.id,

            "displayName": client.name,

            "sessionId": "",

        }

    return None





# ---------------------------------------------------------------------------
# Предпросмотр ролей («посмотреть интерфейс как …»).
#
# Доступно исключительно создателю (Telegram id из CREATOR_TELEGRAM_IDS).
# Состояние живёт в app_settings ключом role_preview_<telegram_id>, поэтому
# переживает перезагрузку страницы и рестарт бэкенда; снимается либо явно из
# UI, либо при выходе из аккаунта.
# ---------------------------------------------------------------------------


def _role_preview_setting_key(telegram_id: str) -> str:
    return f"{ROLE_PREVIEW_SETTING_PREFIX}{telegram_id}"


def _read_role_preview(db: Session, telegram_id: str) -> dict:
    if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS:
        return {}
    row = db.get(AppSetting, _role_preview_setting_key(telegram_id))
    value = row.value if row else None
    if not isinstance(value, dict):
        return {}
    role = value.get("role")
    if role not in ROLE_PREVIEW_LABELS:
        return {}
    actor_id = _safe_text(value.get("actorId")).strip()
    if not actor_id:
        return {}
    # P1: бессрочная имперсонация — ворота при компрометации initData создателя.
    # TTL 24ч: просроченное состояние чистим и считаем отсутствующим.
    try:
        # P2-12: _now() — aware UTC, а fromisoformat может дать naive: вычитание
        # падало с TypeError, ошибка глоталась и предпросмотр всегда был пуст.
        set_at = datetime.fromisoformat(str(value.get("setAt", "")))
        if set_at.tzinfo is None:
            set_at = set_at.replace(tzinfo=UTC)
        else:
            set_at = set_at.astimezone(UTC)
        if _now() - set_at > timedelta(hours=24):
            if row is not None:
                db.delete(row)
                db.commit()
            return {}
    except (ValueError, TypeError):
        return {}
    return {"role": role, "actorId": actor_id}


def _write_role_preview(db: Session, telegram_id: str, state: dict | None) -> None:
    if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS:
        return
    key = _role_preview_setting_key(telegram_id)
    row = db.get(AppSetting, key)
    if state is None:
        if row is not None:
            db.delete(row)
            db.commit()
        return
    stamped = dict(state)
    stamped["setAt"] = _now().isoformat()
    if row is None:
        db.add(AppSetting(key=key, value=stamped))
    else:
        row.value = stamped
    db.commit()


def _telegram_id_from_init_data(authorization: str) -> str:
    """Возвращает проверенный Telegram id или '' — без выброса исключений.

    Используется там, где отсутствие валидного initData уже обработано
    основным путём аутентификации и нужно лишь уточнить «кто именно».
    """
    if not authorization:
        return ""
    try:
        return _extract_telegram_id_from_init_data(authorization)
    except HTTPException:
        return ""
    except Exception:  # предпросмотр не должен ломать основной вход
        logger.debug("Не удалось извлечь telegram_id из initData", exc_info=True)
        return ""


def _preview_actor_query(db: Session, role: str) -> list[RolePreviewActor]:
    """Список аккаунтов, от имени которых можно посмотреть роль."""
    if role == "client":
        rows = db.scalars(
            select(Client)
            .where(Client.deleted_at.is_(None))
            .order_by(Client.name.asc())
            .limit(50)
        ).all()
        return [
            RolePreviewActor(
                id=row.id,
                name=row.name or "Клиент",
                login=None,
                hint=row.phone or None,
            )
            for row in rows
        ]

    staff_rows = db.scalars(
        select(StaffUser)
        .where(StaffUser.role == role, StaffUser.active.is_(True))
        .order_by(StaffUser.name.asc())
    ).all()
    return [
        RolePreviewActor(
            id=row.id,
            name=row.name or row.login or "Сотрудник",
            login=row.login,
            hint=ROLE_PREVIEW_LABELS.get(role, role),
        )
        for row in staff_rows
    ]


def _preview_session_data(db: Session, role: str, actor_id: str) -> dict | None:
    """Собирает session_data для предпросмотра указанного аккаунта."""
    if role == "client":
        client = db.get(Client, actor_id)
        if client is None or client.deleted_at is not None:
            return None
        return {
            "role": "client",
            "actorId": client.id,
            "login": None,
            "displayName": client.name or "Клиент",
            "sessionId": "",
        }
    staff = db.get(StaffUser, actor_id)
    if staff is None or staff.role != role:
        return None
    return {
        "role": staff.role,
        "actorId": staff.id,
        "login": staff.login,
        "displayName": staff.name or staff.login or "Сотрудник",
        "sessionId": "",
    }


def _apply_role_preview(db: Session, authorization: str, session_data: dict) -> dict:
    """Подменяет роль/аккаунт, если создатель включил предпросмотр."""
    if not CREATOR_TELEGRAM_IDS:
        return session_data
    telegram_id = _telegram_id_from_init_data(authorization)
    if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS:
        return session_data
    preview = _read_role_preview(db, telegram_id)
    if not preview:
        return session_data
    preview_data = _preview_session_data(db, preview["role"], preview["actorId"])
    if preview_data is None:
        # Аккаунт удалён/деактивирован — предпросмотр снимаем, чтобы создатель
        # не оказался заперт в битом состоянии.
        _write_role_preview(db, telegram_id, None)
        return session_data
    if preview_data["role"] == session_data.get("role") and preview_data["actorId"] == session_data.get(
        "actorId"
    ):
        return session_data
    preview_data["isPreview"] = True
    preview_data["realRole"] = session_data.get("role")
    preview_data["realDisplayName"] = session_data.get("displayName")
    return preview_data


def _role_preview_state(db: Session, authorization: str, session_data: dict) -> RolePreviewState:
    """Полное состояние переключателя для текущего пользователя."""
    telegram_id = _telegram_id_from_init_data(authorization)
    if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS:
        return RolePreviewState(available=False)

    options: list[RolePreviewOption] = []
    for role, label in ROLE_PREVIEW_LABELS.items():
        actors = _preview_actor_query(db, role)
        if not actors:
            continue
        options.append(
            RolePreviewOption(
                role=role,  # type: ignore[arg-type]
                label=label,
                description=ROLE_PREVIEW_DESCRIPTIONS.get(role, ""),
                actors=actors,
            )
        )

    preview = _read_role_preview(db, telegram_id)
    active_name: str | None = None
    if preview:
        target = _preview_session_data(db, preview["role"], preview["actorId"])
        active_name = target["displayName"] if target else None

    return RolePreviewState(
        available=True,
        roles=options,
        activeRole=preview.get("role") if preview else None,  # type: ignore[arg-type]
        activeActorId=preview.get("actorId") if preview else None,
        activeActorName=active_name,
        realRole=session_data.get("realRole") or session_data.get("role"),  # type: ignore[arg-type]
        realActorId=session_data.get("actorId"),
        realActorName=session_data.get("realDisplayName") or session_data.get("displayName"),
    )


def _require_session(

    authorization: str | None = Header(default=None),

    db: Session = Depends(get_db),

) -> dict:

    if not authorization:

        raise HTTPException(

            status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization"

        )

    session_data = _resolve_user_from_init_data(authorization, db)

    if session_data is None:

        raise HTTPException(

            status_code=status.HTTP_401_UNAUTHORIZED,

            detail="Аккаунт не привязан. Сначала завершите регистрацию или привязку профиля.",

        )

    return _apply_role_preview(db, authorization, session_data)


def _extract_telegram_id_from_init_data(authorization: str) -> str:
    if not authorization:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing initData")
    try:
        validated = validate_telegram_init_data(
            authorization,
            settings.telegram_bot_token,
            max_age_seconds=settings.telegram_init_data_max_age_seconds,
            future_skew_seconds=settings.telegram_init_data_future_skew_seconds,
        )
    except ValueError:
        if settings.allow_insecure_client_auth:
            logger.warning(
                "SECURITY: подпись initData не прошла проверку — принят "
                "непроверенный fallback (ALLOW_INSECURE_CLIENT_AUTH=true)"
            )
            try:
                validated = validate_telegram_init_data(
                    authorization,
                    settings.telegram_bot_token,
                    skip_validation=True,
                    max_age_seconds=settings.telegram_init_data_max_age_seconds,
                    future_skew_seconds=settings.telegram_init_data_future_skew_seconds,
                )
            except ValueError:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid initData"
                )
        else:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid initData")
    telegram_user = validated.get("user") or {}
    telegram_id = str(telegram_user.get("id")) if telegram_user.get("id") is not None else ""
    if not telegram_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Telegram user is missing"
        )
    return telegram_id


@app.post("/api/auth/client", response_model=BootstrapPayload)
def register_or_login_client(
    payload: ClientRegisterRequest,
    request: Request,
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
) -> BootstrapPayload:
    _check_rate_limit(_request_ip(request))
    authorization = (request.headers.get("authorization") or "").strip()
    if not authorization:
        authorization = (payload.initData or "").strip()
    if not authorization:
        if settings.allow_insecure_client_auth:
            telegram_id = ""
        else:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing initData"
            )
    else:
        telegram_id = _extract_telegram_id_from_init_data(authorization)

    if telegram_id:
        existing = db.scalar(
            select(Client).where(
                Client.telegram_id == telegram_id,
                Client.deleted_at.is_(None),
            )
        )
        if existing is not None:
            if payload.phone:
                phone_client = _client_by_phone(db, payload.phone, selected=existing)
                if (
                    phone_client is not None
                    and phone_client.id != existing.id
                    and telegram_id != (phone_client.telegram_id or "")
                ):
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Этот Telegram уже привязан к другому клиенту",
                    )
            _lock_money_record(db, Client, existing.id, allow_references=True)
            existing = db.get(Client, existing.id, populate_existing=True)
            if existing is None or existing.deleted_at is not None or existing.telegram_id != telegram_id:
                raise HTTPException(409, "Привязка клиента изменилась. Откройте приложение заново.")
            if payload.name:
                existing.name = payload.name
            if payload.car:
                existing.car = payload.car
            if payload.plate:
                existing.plate = payload.plate
            existing.updated_at = _now()
            change_archive(db, existing, False, "login")
            db.commit()
            db.refresh(existing)
            return _build_bootstrap(
                db,
                {
                    "role": "client",
                    "actorId": existing.id,
                    "displayName": existing.name,
                    "sessionId": "",
                },
                compact=compact,
                include_history=include_history,
            )

    if payload.phone:
        phone_owner = _client_by_phone(db, payload.phone)
        if phone_owner is not None:
            # Повторное использование записи. Конфликт только если телефон
            # принадлежит клиенту с ДРУГИМ уже привязанным Telegram
            # (test_client_registration_rejects_same_phone_for_different_telegram_ids).
            existing_tid = (phone_owner.telegram_id or "").strip()
            if telegram_id and existing_tid and telegram_id != existing_tid:
                # H-06 (squat): номер мог заранее занять чужой Telegram, а
                # настоящий владелец подтвердил его шарингом собственного
                # контакта (user_id == chat_id, см. bot._extract_contact_phone).
                # Возвращаем номер только доказанному владельцу и только если
                # текущий держатель его никогда не подтверждал — иначе 409.
                requester_verified = _client_phone_is_verified(db, telegram_id, payload.phone)
                holder_verified = _client_phone_is_verified(db, existing_tid, payload.phone)
                if requester_verified and not holder_verified:
                    logger.warning(
                        "SECURITY: verified reclaim номера %s: %s -> %s",
                        payload.phone,
                        existing_tid,
                        telegram_id,
                    )
                    phone_owner.telegram_id = telegram_id
                    phone_owner.updated_at = _now()
                else:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Этот телефон уже привязан к другому клиенту",
                    )
            if telegram_id and not existing_tid:
                # Привязка вручную созданной записи ТОЛЬКО после того, как
                # этот Telegram подтвердил номер через бота (шаринг своего
                # контакта). Иначе знание телефона жертвы позволило бы
                # перехватить её профиль.
                _require_client_phone_verification(db, telegram_id, payload.phone)
                phone_owner.telegram_id = telegram_id
                phone_owner.updated_at = _now()
            if telegram_id:
                change_archive(db, phone_owner, False, "login")
                db.commit()
                db.refresh(phone_owner)
            return _build_bootstrap(
                db,
                {
                    "role": "client",
                    "actorId": phone_owner.id,
                    "displayName": phone_owner.name,
                    "sessionId": "",
                },
                compact=compact,
                include_history=include_history,
            )

    client = Client(
        id=f"c-{uuid4()}",
        telegram_id=telegram_id or None,
        name=payload.name,
        phone=payload.phone,
        car=payload.car or "",
        plate=payload.plate or "",
        plate_type=payload.plateType,
        registered=True,
    )
    db.add(client)
    db.commit()
    db.refresh(client)
    return _build_bootstrap(
        db,
        {
            "role": "client",
            "actorId": client.id,
            "displayName": client.name,
            "sessionId": "",
        },
        compact=compact,
        include_history=include_history,
    )


@app.post("/api/auth/staff/login")
def staff_login(
    payload: StaffLoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> dict:
    """Парольный логин персонала — только для dev/test-окружения.

    В production/staging ALLOW_INSECURE_CLIENT_AUTH принудительно выключен
    конфигурацией (см. config.py), поэтому роут отвечает 404: персонал входит
    исключительно через Telegram initData. Токен ответа — initData-совместимая
    строка, которую _require_session резолвит в сессию сотрудника.
    """
    if not settings.allow_insecure_client_auth:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not Found")
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip)
    staff = db.scalar(select(StaffUser).where(StaffUser.login == payload.login.strip()))
    if (
        staff is None
        or not staff.active
        or not verify_password(payload.password, staff.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный логин или пароль.",
        )
    if not (staff.telegram_chat_id or "").strip():
        # Детерминированный dev-идентификатор: hash() рандомизирован между
        # процессами и мутировал бы привязку при каждом рестарте. Значение
        # обязано оставаться числовым — оно вкладывается в initData-совместимый
        # токен вида user={"id":<chat_id>} и матчится по telegram_chat_id.
        staff.telegram_chat_id = f"91{zlib.crc32(staff.login.encode('utf-8')) % 10 ** 8}"
        db.commit()
    session_data = {
        "role": staff.role,
        "actorId": staff.id,
        "login": staff.login,
        "displayName": staff.name,
        "sessionId": "",
    }
    token = f"user=%7B%22id%22%3A{staff.telegram_chat_id}%7D"
    return {
        "token": token,
        "role": staff.role,
        "actorId": staff.id,
        "session": session_data,
    }


@app.post("/api/auth/telegram", response_model=BootstrapPayload)
async def authenticate_via_telegram(
    request: Request,
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:
    _check_rate_limit(_request_ip(request))
    authorization = (request.headers.get("authorization") or "").strip()
    if not authorization:
        try:
            body_data = await request.json()
        except ValueError:
            body_data = {}
        if isinstance(body_data, dict):
            authorization = (body_data.get("initData") or "").strip()
    session_data = _resolve_user_from_init_data(authorization, db)
    if session_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Аккаунт для этого Telegram ещё не привязан. Сначала завершите регистрацию или привязку профиля.",
        )
    return _build_bootstrap(
        db, session_data, compact=compact, include_history=include_history, defer_history=defer_history,
        session_version=session_version,
    )


@app.post("/api/auth/staff/link", response_model=BootstrapPayload)
def link_staff_account(
    payload: StaffLinkRequest,
    request: Request,
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:
    client_ip = request.client.host if request.client else "unknown"
    # Брутфорс-защита: как в /api/auth/staff/login.
    _check_rate_limit(client_ip)
    authorization = (request.headers.get("authorization") or "").strip()
    telegram_id = _extract_telegram_id_from_init_data(authorization)
    staff = db.scalar(
        select(StaffUser).where(StaffUser.login == payload.login.strip().lower())
    )
    if staff is None or not verify_password(payload.password, staff.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный логин или пароль"
        )
    if staff.role not in {"admin", "worker", "owner", "accountant"} or not staff.active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Доступ к аккаунту отключён"
        )
    current_chat_id = (staff.telegram_chat_id or "").strip()
    if current_chat_id and current_chat_id != telegram_id:
        # Не перезаписываем существующую привязку: иначе знание пароля
        # позволило бы перехватить аккаунт у легитимного Telegram.
        logger.warning(
            "SECURITY: отказ в перепривязке staff=%s: уже привязан к другому Telegram (ip=%s)",
            staff.login,
            client_ip,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Этот аккаунт уже привязан к другому Telegram. Обратитесь к администратору.",
        )
    staff.telegram_chat_id = telegram_id
    staff.updated_at = _now()
    db.commit()
    return _build_bootstrap(
        db,
        {
            "role": staff.role,
            "actorId": staff.id,
            "login": staff.login,
            "displayName": staff.name,
            "sessionId": "",
        },
        compact=compact,
        include_history=include_history,
        defer_history=defer_history,
        session_version=session_version,
    )


@app.post("/api/auth/telegram-owner", response_model=BootstrapPayload)
def authenticate_primary_owner_via_telegram(
    request: Request,
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
) -> BootstrapPayload:
    authorization = (request.headers.get("authorization") or "").strip()
    telegram_id = _extract_telegram_id_from_init_data(authorization)
    owner = _primary_owner(db)
    if owner is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Главный владелец не настроен"
        )
    current_chat_id = _safe_text(owner.telegram_chat_id).strip()
    if not current_chat_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Telegram создателя ещё не привязан. Сначала войдите по логину и привяжите Telegram через CRM.",
        )
    if current_chat_id != telegram_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Этот Telegram не привязан к создателю"
        )
    if not owner.name.strip():
        owner.name = _telegram_display_name(telegram_user={}, fallback="Создатель")
        db.commit()
    return _build_bootstrap(
        db,
        {
            "role": owner.role,
            "actorId": owner.id,
            "login": owner.login,
            "displayName": owner.name,
            "sessionId": "",
        },
        compact=compact,
        include_history=include_history,
    )


@app.post("/api/auth/switch-role", response_model=BootstrapPayload)
def switch_role(
    payload: SwitchRoleRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
    compact: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:
    current_role = session_data["role"]
    if current_role not in {"owner", "admin", "worker", "accountant"}:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Недоступно для этой роли"
        )
    staff = db.scalar(select(StaffUser).where(StaffUser.id == session_data["actorId"]))
    if staff is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Сотрудник не найден"
        )
    allowed = {staff.role, *(staff.extra_roles or [])}
    if payload.targetRole not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Роль недоступна"
        )
    return _build_bootstrap(
        db,
        {
            "role": payload.targetRole,
            "actorId": staff.id,
            "login": staff.login,
            "displayName": staff.name,
            "sessionId": "",
        },
        compact=compact,
        include_history=not defer_history,
        defer_history=defer_history,
        session_version=session_version,
    )


def _ensure_staff_role(session_data: dict, allowed: set[str]) -> None:

    if session_data["role"] not in allowed:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")





def _validated_booking_workers(

    db: Session, workers: list[BookingWorkerPayload]

) -> list[BookingWorkerPayload]:

    if not workers:

        return []



    ordered_ids: list[str] = []

    worker_inputs: dict[str, BookingWorkerPayload] = {}

    for worker in workers:

        worker_id = worker.workerId.strip()

        if not worker_id:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите мастера"

            )

        if worker_id in worker_inputs:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail="Один и тот же мастер указан несколько раз",

            )

        ordered_ids.append(worker_id)

        worker_inputs[worker_id] = worker



    db_workers = {

        worker.id: worker

        for worker in db.scalars(

            select(StaffUser).where(StaffUser.id.in_(ordered_ids))

        ).all()

    }

    validated: list[BookingWorkerPayload] = []

    for worker_id in ordered_ids:

        staff_worker = db_workers.get(worker_id)

        if staff_worker is None or staff_worker.role not in ("worker", "owner") or not staff_worker.active:

            raise HTTPException(

                status_code=status.HTTP_404_NOT_FOUND,

                detail="Мастер не найден или недоступен",

            )

        worker_input = worker_inputs[worker_id]

        validated.append(

            BookingWorkerPayload(

                workerId=staff_worker.id,

                workerName=staff_worker.name,

                percent=clamp_worker_percent(worker_input.percent),
                payType=worker_input.payType or "percent",
                fixedAmount=worker_input.fixedAmount,

            )

        )

    _ensure_worker_percent_cap(validated)

    return validated



def _ensure_worker_percent_cap(workers: list) -> None:

    """Суммарный процент бригады не может превышать 100 (M-001).

    Фронт такие бригады блокирует, API — нет: сплит переплачивал мастеров
    сверх базы. Зеркалит условие фронта: кап действует, когда есть хоть один
    не-фиксированный мастер; сумма считается по всем (как totalNewBookingPercent).
    """

    if (
        any((w.payType or "percent") != "fixed" for w in workers)
        and sum(float(w.percent or 0) for w in workers) > 100
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Суммарный процент мастеров не может превышать 100",
        )


def _ensure_subtract_fits_net(db: Session, booking: Booking, new_subtract_total: int) -> None:

    """Вычет не может превышать базу (M-002).

    Subtract-carve-out паркуется в копилку как «остаток вычета». Если вычет
    больше net, при complete в копилку падает фантомный депозит сверх чека —
    баланс копилки завышается реальными деньгами, которых не поступало.
    """

    main_price = _booking_main_price(booking)
    main_outsource = _booking_main_outsource(booking, main_price)
    net = max(0, main_price - main_outsource - _booking_materials_cost(db, booking))

    if new_subtract_total > net:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail=f"Вычет {new_subtract_total} ₽ превышает базу {net} ₽",

        )





def _booking_payload_for_response(
    db: Session, booking: Booking, role: str | None = None
) -> BookingPayload:

    worker_ids = {link.worker_id for link in booking.worker_links}

    penalties = _load_penalties(db, worker_ids=worker_ids) if worker_ids else []

    return _hide_outsource_for_role(
        _booking_payload(booking, _complaints_by_worker(penalties)), role
    )





def _sync_booking_workers(

    db: Session, booking: Booking, workers: list[BookingWorkerPayload]

) -> None:

    # Полная форма отправляет мастеров даже при правке заметки. Ручная
    # сумма меняется отдельным API и отсутствует в BookingWorkerPayload.
    previous = {link.worker_id: link for link in booking.worker_links}
    links = []

    for worker in workers:

        link = previous.get(worker.workerId)
        terms = (clamp_worker_percent(worker.percent), worker.payType or "percent", worker.fixedAmount)
        if link is None:
            link = BookingWorker(worker_id=worker.workerId)
        elif (link.percent, link.pay_type, link.fixed_amount) != terms:
            link.override_earned = None
        link.worker_name = worker.workerName
        link.percent, link.pay_type, link.fixed_amount = terms
        links.append(link)

    booking.worker_links = links
    db.flush()



def _sync_booking_materials(
    db: Session, booking: Booking, materials: list[BookingMaterialPayload]
) -> None:
    """Материалы записи от персонала: ссылка на склад и цена — со склада.

    P0-2: присланные клиентом/персоналом unitPrice/name/unit больше не пишутся
    как есть. Позиция склада обязана существовать, цена берётся из неё —
    иначе через запись можно было провести материал по любой цене.
    """
    booking.materials.clear()
    for mat in materials:
        stock_item = db.get(StockItem, mat.stockItemId) if mat.stockItemId else None
        if mat.stockItemId and stock_item is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Материал не найден на складе",
            )
        booking.materials.append(
            BookingMaterial(
                id=f"bm-{uuid4()}",
                stock_item_id=stock_item.id if stock_item is not None else None,
                name=stock_item.name if stock_item is not None else mat.name,
                qty=mat.qty,
                unit=stock_item.unit if stock_item is not None else mat.unit,
                unit_price=(
                    float(stock_item.unit_price or 0)
                    if stock_item is not None
                    else mat.unitPrice
                ),
            )
        )
    db.flush()



def _send_telegram_safe(chat_id: str | None, text: str) -> None:

    if not chat_id:

        logger.warning("Пропущена отправка Telegram-уведомления: у получателя нет chat_id")

        return

    try:

        send_telegram_message(chat_id, text)

    except (OSError, RuntimeError, HTTPClientError, ValueError, TypeError) as exc:
        logger.warning("Ошибка отправки Telegram-уведомления (%s)", type(exc).__name__)


def tg_notify(db: Session, chat_id: str | None, text: str) -> None:
    """TG-уведомление жизненного цикла брони (T4-хвост).

    По умолчанию — строкой outbox в текущей транзакции (доставка воркером
    с ретраями вместо молчаливой потери). Флаг OUTBOX_TG_ENABLED=false —
    старый прямой вызов. Остальные домены (штрафы, рассылки, payroll)
    оставлены на прямом вызове отдельной задачей.
    """
    if not settings.outbox_tg_enabled:
        _send_telegram_safe(chat_id, text)
        return
    row = enqueue_tg_message(db, chat_id, text)
    if row is not None:
        db.info.setdefault("booking_tg_ids", []).append(row.id)


def _deliver_booking_messages(ids: tuple[str, ...]) -> None:
    try:
        process_outbox_batch(tg_ids=ids, limit=len(ids))
    except Exception:
        # Бронь уже сохранена. Повтор остаётся за воркером или cron.
        logger.exception("Не удалось запустить отправку уведомлений о записи")


def _commit_booking_notifications(db: Session, background_tasks: BackgroundTasks) -> None:
    ids = tuple(db.info.pop("booking_tg_ids", ()))
    db.commit()
    if not settings.outbox_tg_enabled or not settings.telegram_bot_token:
        return
    if IS_SERVERLESS:
        # После ответа выполнение функции может прерваться.
        if ids:
            _deliver_booking_messages(ids)
        # На Vercel cron запускается раз в день. В рабочее время при каждом
        # сохранении подбираем ещё до трёх просроченных заданий после ответа.
        background_tasks.add_task(process_outbox_batch, tg_backlog=True, limit=3)
    elif ids:
        background_tasks.add_task(_deliver_booking_messages, ids)





def _telegram_display_name(telegram_user: dict, fallback: str) -> str:

    first_name = str(telegram_user.get("first_name") or "").strip()

    last_name = str(telegram_user.get("last_name") or "").strip()

    return (

        " ".join(part for part in [first_name, last_name] if part).strip() or fallback

    )





def _owner_two_factor_recipient(db: Session) -> StaffUser:

    owner = _primary_owner(db)

    if owner is None:

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Главный владелец ещё не настроен. Перезапустите сервер и попробуйте снова.",

        )

    if not _safe_text(owner.telegram_chat_id).strip():

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Создатель ещё не открыл Mini App из Telegram. Сначала зайдите создателем через бота.",

        )

    return owner





def _all_active_owners(db: Session) -> list[StaffUser]:

    """Возвращает всех активных владельцев, отсортированных по created_at asc."""

    return list(

        db.scalars(

            select(StaffUser)

            .where(StaffUser.role == "owner", StaffUser.active.is_(True))

            .order_by(StaffUser.created_at.asc())

        ).all()

    )





def _all_owner_telegram_recipients(db: Session) -> list[StaffUser]:

    """Возвращает всех владельцев с непустым telegram_chat_id, отсортированных по created_at asc."""

    return list(

        db.scalars(

            select(StaffUser)

            .where(

                StaffUser.role == "owner",

                StaffUser.active.is_(True),

                StaffUser.telegram_chat_id != "",

            )

            .order_by(StaffUser.created_at.asc())

        ).all()

    )





def _booking_reminder_target_date(days_ahead: int = 1) -> str:

    return (_business_now() + timedelta(days=days_ahead)).strftime("%d.%m.%Y")


def _get_booking_reminder_hours(owner_settings: dict[str, Any]) -> int:
    """Вытащить из настроек владельца за сколько часов слать напоминание (1..168)."""
    for field_name, factor in (("bookingReminderHours", 1), ("bookingReminderDays", 24)):
        raw = owner_settings.get(field_name)
        if raw is not None:
            try:
                return max(1, min(168, int(raw) * factor))
            except (TypeError, ValueError, OverflowError):
                logger.warning("Некорректное значение настройки %s", field_name)
    return 24


def _worker_notification_settings_map(db: Session) -> dict[str, dict[str, Any]]:

    return _setting(db, "worker_notification_settings", {})





def _booking_reminder_state(db: Session) -> dict[str, Any]:

    return _setting(db, BOOKING_REMINDER_STATE_KEY, {"deliveries": {}})





def _return_reminder_state(db: Session) -> dict[str, Any]:

    return _setting(db, RETURN_REMINDER_STATE_KEY, {"deliveries": {}})





def _shift_checklists_state(db: Session) -> list[dict[str, Any]]:

    value = _setting(db, SHIFT_CHECKLISTS_KEY, [])

    return value if isinstance(value, list) else []





def _admin_shift_inspections_state(db: Session) -> list[dict[str, Any]]:

    value = _setting(db, ADMIN_SHIFT_INSPECTIONS_KEY, [])

    return value if isinstance(value, list) else []





def _compute_shift_attendance(

    inspections: list[dict],

    worker_id: str,

    date_from: date,

    date_to: date,

) -> tuple[int, list[str]]:

    """

    Вычисляет посещаемость мастера за период.



    Критерий включения инспекции:

    - ``createdAt`` попадает в ``[date_from, date_to]`` (включительно)

    - в ``masters`` есть объект с ``workerId == worker_id`` и ``checked == True``



    Возвращает ``(shiftCount, shiftDates)``, где ``shiftDates`` — список дат

    в формате ``DD.MM.YYYY``, отсортированный по убыванию.

    """

    shift_dates: set[date] = set()



    for inspection in inspections:

        raw_created_at = inspection.get("createdAt")

        if raw_created_at is None:

            continue



        # Разбираем дату создания инспекции

        if isinstance(raw_created_at, date) and not isinstance(raw_created_at, datetime):
            inspection_date = raw_created_at
        else:
            stamp = raw_created_at if isinstance(raw_created_at, datetime) else _parse_state_datetime(raw_created_at)
            if stamp is None:
                continue
            inspection_date = _as_utc(stamp).astimezone(_business_tz()).date()

        # Проверяем попадание в период

        if not (date_from <= inspection_date <= date_to):

            continue



        # Проверяем наличие мастера с checked=True

        masters = inspection.get("masters")

        if not isinstance(masters, list):

            continue



        worker_checked = any(

            isinstance(m, dict)

            and m.get("workerId") == worker_id

            and m.get("checked") is True

            for m in masters

        )

        if not worker_checked:

            continue



        shift_dates.add(inspection_date)



    # Сортируем по убыванию и форматируем

    shift_dates_str = [d.strftime("%d.%m.%Y") for d in sorted(shift_dates, reverse=True)]



    return len(shift_dates_str), shift_dates_str





def _period_to_date_range(period: str) -> tuple[date, date]:

    """

    Преобразует строковый период в диапазон дат (date_from, date_to).



    - ``week``  → последние 7 дней

    - ``month`` → последние 30 дней

    - ``year``  → последние 365 дней



    Неверный period → HTTP 422.

    """

    today = _local_today()

    if period == "week":

        return today - timedelta(days=6), today

    if period == "month":

        return today - timedelta(days=29), today

    if period == "year":

        return today - timedelta(days=364), today

    raise HTTPException(

        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,

        detail="period must be week, month or year",

    )





def _admin_shift_owner_bot_state(db: Session) -> dict[str, Any]:

    value = _setting(db, ADMIN_SHIFT_OWNER_BOT_STATE_KEY, {"pendingIssueByChat": {}})

    return value if isinstance(value, dict) else {"pendingIssueByChat": {}}





def _cleanup_booking_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]:

    threshold = _now() - timedelta(days=14)

    cleaned: dict[str, str] = {}

    for key, value in deliveries.items():

        delivered_at = _parse_state_datetime(value)

        if delivered_at is None or delivered_at >= threshold:

            cleaned[key] = value

    return cleaned





def _cleanup_return_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]:

    threshold = _now() - timedelta(days=30)

    cleaned: dict[str, str] = {}

    for key, value in deliveries.items():

        delivered_at = _parse_state_datetime(value)

        if delivered_at is None or delivered_at >= threshold:

            cleaned[key] = value

    return cleaned





def _booking_client_reminder_message(booking: Booking) -> str:

    add_block = _additional_services_block(booking)

    return (

        "Напоминание о записи\n"

        f"Услуга: {booking.service}{add_block}\n"

        f"Дата: {booking.date} {booking.time}\n"

        f"Бокс: {booking.box}\n"

        "Если планы изменились, пожалуйста, предупредите заранее."

    )





def _booking_worker_reminder_message(booking: Booking, worker_name: str) -> str:

    add_block = _additional_services_block(booking)

    return (

        f"Напоминание мастеру {worker_name}\n"

        f"Клиент: {booking.client_name}\n"

        f"Услуга: {booking.service}{add_block}\n"

        f"Дата: {booking.date} {booking.time}\n"

        f"Бокс: {booking.box}"

    )





def _dispatch_booking_reminders(
    db: Session,
    *,
    target_date: str | None = None,
    force: bool = False,
    pending: list[str] | None = None,
) -> OwnerReminderDispatchPayload:
    """Создать уведомления и задания. Сеть вызывается только после commit."""
    prefs = _setting(db, "owner_notification_settings", {})
    hours = _get_booking_reminder_hours(prefs)
    now = _business_now()
    current_utc = now.astimezone(UTC)
    target = (current_utc + timedelta(hours=hours)).astimezone(now.tzinfo)
    explicit = (target_date or "").strip()
    reminder_date = explicit or target.strftime("%d.%m.%Y")
    if not prefs.get("bookingReminders", True) and not force:
        return OwnerReminderDispatchPayload(
            message="Автоматические напоминания отключены в настройках владельца.",
            targetDate=reminder_date, clientReminders=0, workerReminders=0, telegramDelivered=0,
        )
    state = locked_state(db, BOOKING_REMINDER_STATE_KEY)
    old = state.mapping.get("deliveries")
    deliveries = _cleanup_booking_reminder_deliveries(old if isinstance(old, dict) else {})
    worker_settings = _worker_notification_settings_map(db)
    telegram_enabled = bool(prefs.get("telegramBot", True))
    counts = {"client": 0, "worker": 0}
    jobs: list[str] = []

    # Получатели — клиент и мастера основной услуги. Допуслуги нужны только
    # для текста, загружаем их отдельно, чтобы не умножать строки мастеров.
    eligible = (
        Booking.deleted_at.is_(None),
        Booking.status.in_(tuple(BOOKING_REMINDER_ELIGIBLE_STATUSES)),
    )
    query = (
        select(Booking)
        .options(
            load_only(Booking.id, Booking.client_id, Booking.client_name, Booking.service,
                      Booking.date, Booking.time, Booking.box),
            joinedload(Booking.client).load_only(Client.id, Client.telegram_id),
            joinedload(Booking.worker_links)
            .load_only(BookingWorker.worker_id, BookingWorker.worker_name)
            .joinedload(BookingWorker.worker).load_only(StaffUser.telegram_chat_id),
            selectinload(Booking.additional_services).load_only(
                BookingAdditionalService.name, BookingAdditionalService.price,
                BookingAdditionalService.price_mode, BookingAdditionalService.duration,
                BookingAdditionalService.is_outsource,
            ),
        )
        .where(*eligible)
        .order_by(Booking.time.asc(), Booking.created_at.asc())
    )
    # При задержке планировщика обрабатываем все уже наступившие сроки до
    # начала визита. Не отправляем раньше срока и не будим клиентов в полночь
    # при интервале, кратном 24 ч. Поддерживаем и старые форматы дат.
    if explicit:
        days = [explicit]
    else:
        days = []
        for raw in db.scalars(select(Booking.date).where(*eligible).distinct()):
            day = _parse_booking_datetime(raw, "00:00")
            if day is not None and now.date() <= day.date() <= target.date():
                days.append(raw)
    bookings = db.scalars(query.where(Booking.date.in_(days))).unique().all() if days else []
    latest_delay = 0
    for booking in bookings:
        when = _parse_booking_datetime(booking.date, booking.time)
        if when is None:
            continue
        planned, start = reminder_timing(when, now, hours)
        if start <= current_utc or (not explicit and planned > current_utc):
            continue

        def notify(
            role: str, actor: str, chat_id: str | None, text: str,
            booking: Booking = booking, planned: datetime = planned, start: datetime = start,
        ) -> None:
            nonlocal latest_delay
            prefix = "client" if role == "client" else f"worker:{actor}"
            legacy = f"{prefix}:{booking.id}:{booking.date}"
            key = f"{legacy}:{booking.time}:v2:{actor}"
            # Не дублируем уже отправленное старой версией. Начиная с v2,
            # смена интервала не создаёт второе напоминание на тот же визит.
            if not force and any(k in deliveries for k in (key, legacy, f"{legacy}:{booking.time}:{hours}h")):
                return
            db.add(Notification(
                id=f"n-{uuid4()}", recipient_role=role, recipient_id=actor, message=text,
                read=False, created_at=_now(),
            ))
            counts[role] += 1
            deliveries[key] = current_utc.isoformat()
            latest_delay = max(latest_delay, int((current_utc - planned).total_seconds()))
            if telegram_enabled and chat_id:
                job = enqueue_tg_message(db, chat_id, text, reminder={
                    "kind": role, "actor": actor, "booking": booking.id,
                    "date": booking.date, "time": booking.time, "box": booking.box,
                    "planned": planned.isoformat(), "expires": start.isoformat(),
                })
                if job:
                    jobs.append(job.id)

        if booking.client is not None:
            notify("client", booking.client.id, booking.client.telegram_id, _booking_client_reminder_message(booking))
        for link in booking.worker_links:
            if worker_settings.get(link.worker_id, {}).get("reminders", False):
                notify("worker", link.worker_id, link.worker.telegram_chat_id if link.worker else None,
                       _booking_worker_reminder_message(booking, link.worker_name))

    state.value = {**state.mapping, "deliveries": deliveries, "lastCheck": current_utc.isoformat()}
    if not explicit and any(counts.values()):
        state.value = {**state.mapping, "lastDelaySeconds": latest_delay}
    db.flush()
    if pending is not None:
        pending.extend(jobs)
    return OwnerReminderDispatchPayload(
        message="Напоминания созданы." if sum(counts.values()) else "Нет новых напоминаний.",
        targetDate=reminder_date, clientReminders=counts["client"], workerReminders=counts["worker"],
        telegramDelivered=0, telegramQueued=len(jobs),
    )


def _latest_completed_visits_query():
    # Как и раньше, выбираем одну запись по created_at, а дату самого визита
    # проверяем уже после отбора. Старый визит не должен заменить свежий.
    ranked = (
        select(
            Booking.id, Booking.client_id, Booking.date, Booking.time, Booking.car, Booking.created_at,
            func.row_number().over(
                partition_by=Booking.client_id, order_by=Booking.created_at.desc()
            ).label("position"),
        )
        .where(
            Booking.deleted_at.is_(None), Booking.status == "completed", Booking.client_id != "",
        )
        .subquery()
    )
    return (
        select(ranked, Client.car.label("client_car"), Client.name, Client.telegram_id)
        .join(Client, Client.id == ranked.c.client_id)
        .where(ranked.c.position == 1)
        .order_by(ranked.c.created_at.desc())
    )


def _dispatch_return_visit_reminders(
    db: Session, *, pending: list[str] | None = None, once_daily: bool = False,
    preferences: dict | None = None,
) -> int:
    prefs = preferences if preferences is not None else _setting(db, "owner_notification_settings", {})
    if not prefs.get("bookingReminders", True):
        return 0
    state = locked_state(db, RETURN_REMINDER_STATE_KEY)
    today = _local_today().isoformat()
    if once_daily and state.mapping.get("checked") == today:
        return 0
    old = state.mapping.get("deliveries")
    deliveries = _cleanup_return_reminder_deliveries(old if isinstance(old, dict) else {})
    threshold = _business_wall_time() - timedelta(days=5)
    sent_count = 0
    for booking in db.execute(_latest_completed_visits_query().where(Client.deleted_at.is_(None))):
        last_visit = _parse_booking_datetime(booking.date, booking.time) or _as_utc(

            booking.created_at

        ).astimezone(_business_tz()).replace(tzinfo=None)

        if last_visit > threshold:

            continue

        reminder_key = f"return:{booking.client_id}:{booking.id}"

        if reminder_key in deliveries:

            continue

        car_label = booking.car or booking.client_car or "ваша машина"

        message = (

            f"{car_label} давно не была чистой\n"

            "Пора вернуться на мойку и освежить автомобиль.\n"

            "Мы будем рады записать вас на удобное время."

        )

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="client",

                recipient_id=booking.client_id,

                message=message,

                read=False,

                created_at=_now(),

            )

        )

        if prefs.get("telegramBot", True) and booking.telegram_id:
            job = enqueue_tg_message(db, booking.telegram_id, message, reminder={
                "kind": "return", "actor": booking.client_id, "booking": booking.id,
                "expires": (_now() + timedelta(days=1)).isoformat(),
            })
            if job is not None and pending is not None:
                pending.append(job.id)
        deliveries[reminder_key] = _as_utc(_now()).isoformat()
        sent_count += 1
    state.value = {**state.mapping, "deliveries": deliveries, "checked": today}
    db.flush()
    return sent_count


def _run_reminders(
    db: Session, target_date: str | None = None, *, automatic: bool = False, deliver_now: bool = True,
) -> OwnerReminderDispatchPayload:
    jobs: list[str] = []
    dispatch = _dispatch_booking_reminders(db, target_date=target_date, pending=jobs)
    visits = _dispatch_return_visit_reminders(db, pending=jobs, once_daily=automatic)
    db.commit()
    # Небольшая первая пачка. Остальные и повторы подберёт очередь.
    sent = failed = 0
    if deliver_now:
        wake_after_write()
    if jobs and deliver_now and settings.telegram_bot_token:
        try:
            stats = process_outbox_batch(tg_ids=tuple(jobs[:8]), limit=8)
            sent, failed = stats["sent"], stats["failed"] + stats["gone"]
        except Exception:
            logger.exception("Напоминания сохранены, требуется повторная обработка очереди")
    return dispatch.model_copy(update={
        "message": "Напоминания созданы." if visits else dispatch.message,
        "clientReminders": dispatch.clientReminders + visits,
        "telegramDelivered": sent, "telegramQueued": max(0, len(jobs) - sent - failed),
        "telegramFailed": failed,
    })


def _shift_checklist_payload(entry: dict[str, Any]) -> ShiftChecklistPayload:

    return ShiftChecklistPayload(

        id=str(entry.get("id") or ""),

        workerId=str(entry.get("workerId") or ""),

        workerName=str(entry.get("workerName") or ""),

        phase=str(entry.get("phase") or "start"),  # type: ignore[arg-type]

        note=str(entry.get("note") or ""),

        createdAt=_parse_state_datetime(entry.get("createdAt")) or _now(),

        items=[

            ShiftChecklistItemPayload(

                stockItemId=str(item.get("stockItemId") or ""),

                name=str(item.get("name") or ""),

                unit=str(item.get("unit") or ""),

                startQty=int(item["startQty"])

                if item.get("startQty") is not None

                else None,

                endQty=int(item["endQty"])

                if item.get("endQty") is not None

                else None,

                actualQty=int(item.get("actualQty") or 0),

            )

            for item in entry.get("items", [])

            if isinstance(item, dict)

        ],

    )





def _chemistry_stock_items(db: Session) -> list[StockItem]:

    return list(db.scalars(

        select(StockItem)

        .where(StockItem.category == "Химия")

        .order_by(StockItem.name.asc())

    ))





def _latest_shift_checklist_entry(

    entries: list[dict[str, Any]], worker_id: str, phase: str

) -> dict[str, Any] | None:

    for entry in sorted(

        entries, key=lambda item: str(item.get("createdAt") or ""), reverse=True

    ):

        if entry.get("workerId") == worker_id and entry.get("phase") == phase:

            return entry

    return None





def _clean_data_url_prefix(data_url: str) -> str:

    return data_url.split(",", 1)[1] if "," in data_url else data_url





def _decode_data_url_image(data_url: str) -> tuple[str, bytes]:

    raw = data_url.strip()

    if not raw.startswith("data:image/"):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Нужно загрузить фото"

        )

    header, _, encoded = raw.partition(",")

    if not encoded:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Фото повреждено"

        )

    # Limit base64 payload to ~5MB (base64 encodes 3 bytes per 4 chars, so ~6.7M chars)

    _MAX_BASE64_CHARS = 7_000_000

    if len(encoded) > _MAX_BASE64_CHARS:

        raise HTTPException(

            status_code=status.HTTP_413_CONTENT_TOO_LARGE,

            detail="Фото слишком большое. Максимальный размер — 5 МБ.",

        )

    mime_type = header[5:].split(";", 1)[0] or "image/jpeg"

    try:

        content = base64.b64decode(encoded)

    except Exception as exc:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Не удалось прочитать фото"

        ) from exc

    if len(content) > 5 * 1024 * 1024:

        raise HTTPException(

            status_code=status.HTTP_413_CONTENT_TOO_LARGE,

            detail="Фото слишком большое. Максимальный размер — 5 МБ.",

        )

    return mime_type, content





def _admin_shift_inspection_supplies(db: Session) -> list[dict[str, Any]]:

    items = db.scalars(

        select(StockItem)

        .where(StockItem.category.in_(("Химия", "Расходники")))

        .order_by(StockItem.category.asc(), StockItem.name.asc())

    ).all()

    if items:

        return [

            {

                "stockItemId": item.id,

                "name": item.name,

                "category": item.category,

                "unit": item.unit,

                "qty": item.qty,

            }

            for item in items

        ]

    return [

        {

            "stockItemId": item["id"],

            "name": item["name"],

            "category": item["category"],

            "unit": item["unit"],

            "qty": item["qty"],

        }

        for item in DEFAULT_ADMIN_SHIFT_SUPPLIES

    ]





def _admin_shift_inspection_payload(

    entry: dict[str, Any],

) -> AdminShiftInspectionPayload:

    inspection_id = str(entry.get("id") or "")

    return AdminShiftInspectionPayload(

        id=inspection_id,

        adminId=str(entry.get("adminId") or ""),

        adminName=str(entry.get("adminName") or ""),

        status=str(entry.get("status") or "pending"),  # type: ignore[arg-type]

        createdAt=_parse_state_datetime(entry.get("createdAt")) or _now(),

        reviewedAt=_parse_state_datetime(entry.get("reviewedAt")),

        floorPhotoUrl=f"/api/admin/shift-inspections/{inspection_id}/photo"

        if str(entry.get("floorPhotoUrl") or "").strip()

        else "",

        clothsReady=bool(entry.get("clothsReady")),

        suppliesChecked=bool(entry.get("suppliesChecked")),

        note=str(entry.get("note") or ""),

        issueNote=str(entry.get("issueNote") or ""),

        ownerDecisionBy=str(entry.get("ownerDecisionBy") or "") or None,

        supplies=[

            AdminShiftInspectionSupplyPayload(

                stockItemId=str(item.get("stockItemId") or ""),

                name=str(item.get("name") or ""),

                category=str(item.get("category") or ""),

                unit=str(item.get("unit") or ""),

                qty=float(item.get("qty") or 0),

                checked=bool(item.get("checked")),

            )


        

            for item in entry.get("supplies", [])

            if isinstance(item, dict)

        ],

        masters=[

            AdminShiftInspectionMasterPayload(

                workerId=str(item.get("workerId") or ""),

                workerName=str(item.get("workerName") or ""),

                checked=bool(item.get("checked")),

            )

            for item in entry.get("masters", [])

            if isinstance(item, dict)

        ],

    )





def _admin_shift_caption(entry: dict[str, Any]) -> str:

    checked_supplies = [

        str(item["name"])

        for item in entry.get("supplies", [])

        if isinstance(item, dict) and item.get("checked") and item.get("name")

    ]

    checked_masters = [

        str(item["workerName"])

        for item in entry.get("masters", [])

        if isinstance(item, dict) and item.get("checked") and item.get("workerName")

    ]

    created_at = _parse_state_datetime(entry.get("createdAt")) or _now()

    lines = [

        "Открытие смены администратором",

        f"Админ: {entry.get('adminName') or 'Неизвестно'}",

        f"Дата: {_format_local_datetime(created_at)}",

        f"Чистые тряпки: {'Да' if entry.get('clothsReady') else 'Нет'}",

        f"Расходники отмечены: {'Да' if entry.get('suppliesChecked') else 'Нет'}",

        f"Мастера на смене: {', '.join(checked_masters) if checked_masters else 'Не выбраны'}",

        f"Проверено по складу: {', '.join(checked_supplies) if checked_supplies else 'Ничего не отмечено'}",

    ]

    if entry.get("note"):

        lines.append(f"Комментарий: {entry.get('note')}")

    return "\n".join(lines)





def _admin_shift_owner_inline_keyboard(inspection_id: str) -> dict[str, Any]:

    return {

        "inline_keyboard": [

            [

                {

                    "text": "Подтвердить",

                    "callback_data": f"shiftapprove:{inspection_id}",

                },

                {"text": "Отказать", "callback_data": f"shiftreject:{inspection_id}"},

            ]

        ]

    }





def _notify_owner_about_admin_shift(db: Session, entry: dict[str, Any]) -> None:

    caption = _admin_shift_caption(entry)

    mime_type, photo_bytes = _decode_data_url_image(

        str(entry.get("floorPhotoUrl") or "")

    )

    owners = db.scalars(

        select(StaffUser).where(StaffUser.role == "owner", StaffUser.active.is_(True))

    ).all()

    for owner in owners:

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="owner",

                recipient_id=owner.id,

                message=f"{caption}\nОжидает подтверждения владельца.",

                read=False,

                created_at=_now(),

            )

        )

        if owner.telegram_chat_id:

            try:

                send_telegram_photo(

                    owner.telegram_chat_id,

                    file_name=f"shift-{entry['id']}.jpg",

                    content=photo_bytes,

                    mime_type=mime_type,

                    caption=caption,

                    reply_markup=_admin_shift_owner_inline_keyboard(str(entry["id"])),

                )

            except Exception:

                logger.exception(

                    "Failed to send admin shift inspection photo to owner %s", owner.id

                )





def _apply_admin_shift_review(

    db: Session,

    inspection_id: str,

    *,

    action: str,

    issue_note: str,

    owner_actor_id: str,

) -> AdminShiftInspectionPayload:

    entries = _admin_shift_inspections_state(db)

    entry = next((item for item in entries if item.get("id") == inspection_id), None)

    if entry is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Чек-лист смены не найден"

        )

    if str(entry.get("status") or "") != "pending":

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Решение по смене уже принято",

        )

    if action == "rejected" and not issue_note.strip():

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Опишите проблему при отказе",

        )



    entry["status"] = action

    entry["issueNote"] = issue_note.strip()

    entry["reviewedAt"] = _serialize_state_datetime(_now())

    entry["ownerDecisionBy"] = owner_actor_id

    _upsert_setting(db, ADMIN_SHIFT_INSPECTIONS_KEY, entries[-200:])



    admin_id = str(entry.get("adminId") or "")

    admin = db.get(StaffUser, admin_id) if admin_id else None

    owner = db.get(StaffUser, owner_actor_id)

    owner_name = owner.name if owner is not None else "Владелец"

    result_line = (

        "подтвердил открытие смены"

        if action == "approved"

        else "отклонил открытие смены"

    )

    extra = f"\nПроблема: {issue_note.strip()}" if issue_note.strip() else ""

    message = (

        f"{owner_name} {result_line} администратора {entry.get('adminName')}.{extra}"

    )

    if admin is not None:

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="admin",

                recipient_id=admin.id,

                message=message,

                read=False,

                created_at=_now(),

            )

        )

        _send_telegram_safe(admin.telegram_chat_id, message)

    db.commit()

    return _admin_shift_inspection_payload(entry)





def _serialize_state_datetime(value: datetime | None) -> str | None:

    if value is None:

        return None

    return _as_utc(value).isoformat()





def _parse_state_datetime(value: Any) -> datetime | None:

    if not value:

        return None

    if not isinstance(value, str):

        return None

    try:

        return _as_utc(datetime.fromisoformat(value))

    except ValueError:

        return None





def _owner_database_reset_state(db: Session) -> dict[str, Any] | None:

    if db.get_bind().dialect.name == "sqlite":
        db.execute(sa_update(AppSetting).where(
            AppSetting.key == OWNER_DATABASE_RESET_SETTING_KEY,
        ).values(key=AppSetting.key))
    row = db.get(AppSetting, OWNER_DATABASE_RESET_SETTING_KEY, with_for_update=True, populate_existing=True)
    return dict(row.value) if row is not None and isinstance(row.value, dict) else None





def _save_owner_database_reset_state(

    db: Session, value: dict[str, Any]

) -> dict[str, Any]:

    return _upsert_setting(db, OWNER_DATABASE_RESET_SETTING_KEY, value)





def _clear_owner_database_reset_state(db: Session) -> None:

    row = db.get(AppSetting, OWNER_DATABASE_RESET_SETTING_KEY)

    if row is not None:

        db.delete(row)

        db.flush()





def _normalize_database_reset_phrase(value: str) -> str:

    normalized = " ".join(value.replace("\n", " ").split()).strip().upper()

    return normalized.replace("Ё", "Е")





def _database_reset_enabled() -> bool:
    return not settings.is_production or os.getenv("ALLOW_DATABASE_RESET", "").strip().lower() in {
        "1", "true", "yes", "on",
    }


def _require_reset_enabled(session_data: dict) -> None:
    _ensure_staff_role(session_data, {"owner"})
    if not _database_reset_enabled() or session_data.get("isPreview"):
        raise HTTPException(403, "Сброс базы отключён для этого окружения или режима просмотра.")


def _owner_database_reset_warnings(

    preview: OwnerDatabaseResetPreviewPayload,

) -> list[str]:

    return [

        (

            "Будут удалены все клиенты, записи, уведомления, склад, расходы и жалобы "

            f"({preview.clientsDeleted} клиентов, {preview.bookingsDeleted} записей, {preview.notificationsDeleted} уведомлений)."

        ),

        (

             "Будут удалены администраторы, мастера и бухгалтеры "

            f"({preview.employeesDeleted} сотрудников)."

        ),

        (

            "Услуги, боксы, расписание и настройки CRM будут сброшены до стартовых значений "

            f"({preview.servicesReset} услуг, {preview.boxesReset} боксов, {preview.scheduleReset} дней расписания)."

        ),

        "Также удалятся доходы, депозиты, выплаты, архивы, корзина и очередь отправки.",
        f"Сохранятся владельцы ({preview.ownersPreserved}), журнал аудита, согласия и загруженные файлы.",

        "СДЕЛАЙТЕ БЭКАП БД перед выполнением: операция необратима, откат только из внешней копии.",

    ]





def _perform_owner_database_reset(db: Session) -> None:

    clear_operational_data(db)

    for owner in db.scalars(select(StaffUser).where(StaffUser.role == "owner")).all():

        owner.two_factor_code_hash = None

        owner.two_factor_expires_at = None

        owner.updated_at = _now()



    seed_database(
        db,
        # Сброс = чистый лист: демо-персонал не пересоздаём (контракт теста
        # test_owner_database_reset_clears_operational_data_and_preserves_owners),
        # остаются только владельцы. Сервисы/боксы/расписание сидируются.
        include_demo_staff=False,
        is_production=settings.is_production,
    )

    _ensure_owner_accounts(db)

    _repair_text_data(db)

    _normalize_worker_rules(db)

    _clear_owner_database_reset_state(db)





@app.post("/api/owner/database-reset/start", response_model=OwnerDatabaseResetStartPayload)
def start_owner_database_reset(
    payload: OwnerDatabaseResetStartRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerDatabaseResetStartPayload:
    """Шаг 1 сброса базы: подтверждение паролем, код уходит владельцу в Telegram."""
    _require_reset_enabled(session_data)
    staff = db.get(StaffUser, session_data["actorId"])
    if staff is None or not verify_password(payload.password, staff.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный пароль"
        )
    recipient = _primary_owner(db)
    if recipient is None or not _safe_text(recipient.telegram_chat_id).strip():
        recipient = _owner_two_factor_recipient(db)
    chat_id = _safe_text(recipient.telegram_chat_id).strip() if recipient is not None else ""
    if not chat_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram владельца не привязан — подтвердить сброс невозможно",
        )
    code = f"{secrets.randbelow(1_000_000):06d}"
    expires_at = _now() + timedelta(minutes=OWNER_DATABASE_RESET_CODE_LIFETIME_MINUTES)
    locked_state(db, OWNER_DATABASE_RESET_SETTING_KEY)
    request_id = f"odr-{uuid4()}"
    preview = _owner_database_reset_preview(db)
    _save_owner_database_reset_state(
        db,
        {
            "requestId": request_id,
            "planVersion": OWNER_DATABASE_RESET_PLAN_VERSION,
            "requestedBy": session_data["actorId"],
            "codeHash": hash_one_time_code(code, settings.app_secret),
            "codeExpiresAt": expires_at.isoformat(),
            "confirmationPhrase": _normalize_database_reset_phrase(
                OWNER_DATABASE_RESET_CONFIRMATION_PHRASE
            ),
            "approved": False,
            "requestedAt": _now().isoformat(),
        },
    )
    log_action(
        db,
        action="owner.database_reset.start",
        session_data=session_data,
        object_type="database_reset",
        object_id=request_id,
    )
    db.commit()
    send_telegram_message(
        chat_id,
        f"Код подтверждения: {code}\n"
        f"Действует {OWNER_DATABASE_RESET_CODE_LIFETIME_MINUTES} мин. "
        f"Без него сброс базы невозможен.",
    )
    return OwnerDatabaseResetStartPayload(
        requestId=request_id,
        creatorCodeExpiresAt=expires_at,
        confirmationPhrase=OWNER_DATABASE_RESET_CONFIRMATION_PHRASE,
        preview=preview,
        warnings=_owner_database_reset_warnings(preview),
        message="Код подтверждения отправлен в Telegram владельца",
    )


@app.post("/api/owner/database-reset/approve", response_model=OwnerDatabaseResetApprovePayload)
def approve_owner_database_reset(
    payload: OwnerDatabaseResetApproveRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerDatabaseResetApprovePayload:
    """Шаг 2: проверка кода из Telegram и фразы-подтверждения."""
    _require_reset_enabled(session_data)
    state = _owner_database_reset_state(db)
    if (
        state is None
        or state.get("planVersion") != OWNER_DATABASE_RESET_PLAN_VERSION
        or state.get("requestedBy") != session_data["actorId"]
        or state.get("requestId") != payload.requestId
        or not state.get("codeHash")
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Заявка на сброс не найдена — начните заново",
        )
    expires_raw = state.get("codeExpiresAt")
    try:
        expires_at = datetime.fromisoformat(str(expires_raw))
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Заявка повреждена")
    if expires_at.tzinfo is not None:
        expires_at = expires_at.astimezone(UTC)
    if _now() > expires_at:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Код истёк — начните заново")
    expected_hash = str(state.get("codeHash"))
    provided_hash = hash_one_time_code(payload.creatorCode.strip(), settings.app_secret)
    if not secure_equals(expected_hash, provided_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Неверный код")
    if (
        _normalize_database_reset_phrase(payload.confirmationPhrase)
        != state.get("confirmationPhrase")
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Фраза подтверждения не совпадает",
        )
    finalize_after = _now() + timedelta(seconds=OWNER_DATABASE_RESET_DELAY_SECONDS)
    state.pop("codeHash", None)
    state["approved"] = True
    state["finalizeAfter"] = finalize_after.isoformat()
    _save_owner_database_reset_state(db, state)
    log_action(
        db,
        action="owner.database_reset.approve",
        session_data=session_data,
        object_type="database_reset",
        object_id=payload.requestId,
    )
    db.commit()
    preview = _owner_database_reset_preview(db)
    return OwnerDatabaseResetApprovePayload(
        requestId=payload.requestId,
        finalizeAfter=finalize_after,
        preview=preview,
        warnings=_owner_database_reset_warnings(preview),
        message="Сброс подтверждён — выполнение разблокировано",
    )


@app.post("/api/owner/database-reset/execute", response_model=OwnerDatabaseResetExecutePayload)
def execute_owner_database_reset(
    payload: OwnerDatabaseResetExecuteRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerDatabaseResetExecutePayload:
    """Шаг 3: запуск очистки (не раньше finalizeAfter из approve)."""
    _require_reset_enabled(session_data)
    state = _owner_database_reset_state(db)
    if (
        state is None
        or state.get("planVersion") != OWNER_DATABASE_RESET_PLAN_VERSION
        or state.get("requestedBy") != session_data["actorId"]
        or state.get("requestId") != payload.requestId
        or not state.get("approved", False)
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Сброс не подтверждён — выполните шаг подтверждения",
        )
    finalize_raw = state.get("finalizeAfter")
    try:
        finalize_after = datetime.fromisoformat(str(finalize_raw))
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Заявка повреждена")
    if finalize_after.tzinfo is not None:
        finalize_after = finalize_after.astimezone(UTC)
    if _now() < finalize_after:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Подтверждено — кнопка выполнения станет доступна через {OWNER_DATABASE_RESET_DELAY_SECONDS} c",
        )
    preview = _owner_database_reset_preview(db)
    _perform_owner_database_reset(db)
    log_action(
        db,
        action="owner.database_reset.execute",
        session_data=session_data,
        object_type="database_reset",
        object_id=payload.requestId,
    )
    db.commit()
    return OwnerDatabaseResetExecutePayload(message="База очищена", preview=preview)


# ── Выборочная очистка БД за период + корзина (30 дней) ────────────────────


def _dmy_key(col):
    return (
        func.substr(col, 7, 4)
        .op("||")(func.substr(col, 4, 2))
        .op("||")(func.substr(col, 1, 2))
    )


def _data_cleanup_resolve_period(payload: DataCleanupRequest):
    mode = (payload.mode or "range").strip() or "range"
    if mode not in ("range", "older_than"):
        raise HTTPException(status_code=422, detail="Режим должен быть range или older_than")
    if mode == "older_than":
        days = payload.olderThanDays
        if not days or int(days) < 1:
            raise HTTPException(status_code=422, detail="Укажите давность в днях (≥ 1)")
        days = int(days)
        today = _now().date()
        cutoff = date(today.year, today.month, today.day)
        # Сущности старше N дней: дата сущности <= cutoff.
        from datetime import timedelta as _td

        cutoff_date = cutoff - _td(days=days)
        return mode, "", "", None, cutoff_date, days, cutoff_date
    # mode == range: хотя бы одна граница.
    raw_from = (payload.dateFrom or "").strip()
    raw_to = (payload.dateTo or "").strip()
    if not raw_from and not raw_to:
        raise HTTPException(status_code=422, detail="Укажите период: дату от и/или до")
    try:
        dmy_from = _parse_booking_date_param(raw_from) if raw_from else ""
        dmy_to = _parse_booking_date_param(raw_to) if raw_to else ""
    except HTTPException:
        raise HTTPException(status_code=422, detail="Дата должна быть ДД.ММ.ГГГГ или YYYY-MM-DD")
    parsed_from = parse_dmy(dmy_from) if dmy_from else None
    parsed_to = parse_dmy(dmy_to) if dmy_to else None
    if parsed_from and parsed_to:
        try:
            validate_range(parsed_from, parsed_to)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
    lower = parsed_from or date.min
    upper = parsed_to or date.max
    return mode, dmy_from, dmy_to, parsed_from, parsed_to, lower, upper


def _data_cleanup_collect(db: Session, entities: list[str], period) -> dict[str, list[Any]]:
    mode, _dmy_from, _dmy_to, parsed_from, parsed_to, bound_a, bound_b = period
    result: dict[str, list[Any]] = {}

    def _range_filter_dmy(col):
        conds = []
        if parsed_from or parsed_to:
            lower_iso = (parsed_from or date.min).strftime("%Y%m%d")
            upper_iso = (parsed_to or date.max).strftime("%Y%m%d")
            conds.append(_dmy_key(col) >= lower_iso)
            conds.append(_dmy_key(col) <= upper_iso)
        return conds

    def _older_filter_dmy(col, cutoff: date):
        iso = cutoff.strftime("%Y%m%d")
        return [_dmy_key(col) <= iso]

    if "bookings" in entities:
        q = select(Booking).where(Booking.deleted_at.is_(None))
        if mode == "range":
            for c in _range_filter_dmy(Booking.date):
                q = q.where(c)
        else:
            for c in _older_filter_dmy(Booking.date, bound_b if isinstance(bound_b, date) else bound_a):
                q = q.where(c)
        result["bookings"] = list(db.scalars(q).all())

    if "incomes" in entities:
        income_q = select(Income).where(Income.deleted_at.is_(None))
        if mode == "range":
            for c in _range_filter_dmy(Income.date):
                income_q = income_q.where(c)
        else:
            for c in _older_filter_dmy(Income.date, bound_b if isinstance(bound_b, date) else bound_a):
                income_q = income_q.where(c)
        result["incomes"] = list(db.scalars(income_q).all())

    if "expenses" in entities:
        expense_q = select(Expense).where(Expense.deleted_at.is_(None))
        if mode == "range":
            for c in _range_filter_dmy(Expense.date):
                expense_q = expense_q.where(c)
        else:
            for c in _older_filter_dmy(Expense.date, bound_b if isinstance(bound_b, date) else bound_a):
                expense_q = expense_q.where(c)
        result["expenses"] = list(db.scalars(expense_q).all())

    if "piggy" in entities:
        piggy_q = select(PiggyBankTransaction).where(PiggyBankTransaction.deleted_at.is_(None))
        if mode == "range":
            for c in _range_filter_dmy(PiggyBankTransaction.date):
                piggy_q = piggy_q.where(c)
        else:
            for c in _older_filter_dmy(PiggyBankTransaction.date, bound_b if isinstance(bound_b, date) else bound_a):
                piggy_q = piggy_q.where(c)
        result["piggy"] = list(db.scalars(piggy_q).all())

    # CASCADE bookings -> piggy: удаление записей тянет связанные начисления
    # копилки в корзину, иначе после удаления bookings в истории копилки
    # висят orphan-транзакции, а суммы расходятся с календарём/финансами.
    # Связанные piggy добавляются к result["piggy"] (дедуп по id), даже если
    # сущность piggy явно не выбрана, — превью показывает их отдельной строкой.
    if "bookings" in entities and result.get("bookings"):
        _booking_ids = [b.id for b in result["bookings"]]
        if _booking_ids:
            _linked = list(
                db.scalars(
                    select(PiggyBankTransaction).where(
                        PiggyBankTransaction.deleted_at.is_(None),
                        PiggyBankTransaction.booking_id.in_(_booking_ids),
                    )
                ).all()
            )
            if _linked:
                _existing = {o.id for o in result.get("piggy", [])}
                _merged = list(result.get("piggy", []))
                for _tx in _linked:
                    if _tx.id not in _existing:
                        _merged.append(_tx)
                        _existing.add(_tx.id)
                result["piggy"] = _merged

    # CASCADE piggy -> bookings/expenses: удаление копилки тянет связанные
    # записи и зеркальные расходы, иначе после удаления только piggy
    # в табе копилки висят Выручка/ЗП (из записей), а остаток уходит
    # в огромный минус (расходы/выходы остались, а начислений нет).
    # Связанные bookings/expenses добавляются к result (дедуп по id),
    # даже если эти сущности явно не выбраны, — превью показывает их
    # отдельными строками, чтобы preview == execute.
    if "piggy" in entities and result.get("piggy"):
        _piggy_booking_ids = list({
            str(t.booking_id)
            for t in result["piggy"]
            if getattr(t, "booking_id", None)
        })
        if _piggy_booking_ids:
            _linked_bookings = list(
                db.scalars(
                    select(Booking).where(
                        Booking.deleted_at.is_(None),
                        Booking.id.in_(_piggy_booking_ids),
                    )
                ).all()
            )
            if _linked_bookings:
                _existing_b = {o.id for o in result.get("bookings", [])}
                _merged_b = list(result.get("bookings", []))
                for _b in _linked_bookings:
                    if _b.id not in _existing_b:
                        _merged_b.append(_b)
                        _existing_b.add(_b.id)
                result["bookings"] = _merged_b
        _piggy_expense_ids = list({
            str(t.expense_id)
            for t in result["piggy"]
            if getattr(t, "expense_id", None)
        })
        if _piggy_expense_ids:
            _linked_expenses = list(
                db.scalars(
                    select(Expense).where(
                        Expense.deleted_at.is_(None),
                        Expense.id.in_(_piggy_expense_ids),
                    )
                ).all()
            )
            if _linked_expenses:
                _existing_e = {o.id for o in result.get("expenses", [])}
                _merged_e = list(result.get("expenses", []))
                for _e in _linked_expenses:
                    if _e.id not in _existing_e:
                        _merged_e.append(_e)
                        _existing_e.add(_e.id)
                result["expenses"] = _merged_e

    # PERIOD piggy -> bookings: удаление копилки за период тянет записи
    # за ТОТ ЖЕ период (по дате), а не только связанные по booking_id.
    # Связей может не быть: кредитные записи (проводок копилки нет),
    # записи без начислений, повторная чистка после уже удалённой копилки.
    # Без этого Выручка/ЗП висят, хотя копилка пустая. Работает всегда,
    # когда выбрана копилка, — даже если транзакций уже нет.
    if "piggy" in entities:
        _pq = select(Booking).where(Booking.deleted_at.is_(None))
        if mode == "range":
            for _c in _range_filter_dmy(Booking.date):
                _pq = _pq.where(_c)
        else:
            _cutoff = bound_b if isinstance(bound_b, date) else bound_a
            for _c in _older_filter_dmy(Booking.date, _cutoff):
                _pq = _pq.where(_c)
        _period_bookings = list(db.scalars(_pq).all())
        if _period_bookings:
            _existing_pb = {o.id for o in result.get("bookings", [])}
            _merged_pb = list(result.get("bookings", []))
            for _b in _period_bookings:
                if _b.id not in _existing_pb:
                    _merged_pb.append(_b)
                    _existing_pb.add(_b.id)
            result["bookings"] = _merged_pb

    def _created_at_in_scope(created_at: datetime | None, fallback_dmy: str | None = None) -> bool:
        # Для payroll пробуем entry_date, иначе created_at.
        if fallback_dmy:
            try:
                d = parse_dmy(fallback_dmy)
            except (TypeError, ValueError):
                pass
            else:
                if mode == "range":
                    lo = parsed_from or date.min
                    hi = parsed_to or date.max
                    return lo <= d <= hi
                cutoff = bound_b if isinstance(bound_b, date) else bound_a
                return d <= cutoff
        if created_at is None:
            return False
        d = _as_utc(created_at).date()
        if mode == "range":
            lo = parsed_from or date.min
            hi = parsed_to or date.max
            return lo <= d <= hi
        cutoff = bound_b if isinstance(bound_b, date) else bound_a
        return d <= cutoff

    if "payroll" in entities:
        rows = list(db.scalars(select(PayrollEntry).where(PayrollEntry.deleted_at.is_(None))).all())
        result["payroll"] = [r for r in rows if _created_at_in_scope(r.created_at, getattr(r, "entry_date", None))]

    if "clients" in entities:
        clients = list(db.scalars(select(Client).where(Client.deleted_at.is_(None))).all())
        result["clients"] = [r for r in clients if _created_at_in_scope(r.created_at)]

    if "notifications" in entities:
        notifications = list(db.scalars(select(Notification).where(Notification.deleted_at.is_(None))).all())
        result["notifications"] = [r for r in notifications if _created_at_in_scope(r.created_at)]

    if "writeoffs" in entities:
        writeoffs = list(db.scalars(select(StockWriteOff).where(StockWriteOff.deleted_at.is_(None))).all())
        result["writeoffs"] = [r for r in writeoffs if _created_at_in_scope(r.created_at)]

    return result


def _data_cleanup_label(entity: str, obj: Any) -> tuple[str, str]:
    try:
        if entity == "bookings":
            return (f"{getattr(obj, 'date', '')} {getattr(obj, 'time', '')} · {getattr(obj, 'service', '')} · {getattr(obj, 'client_name', '')}".strip(), str(getattr(obj, "date", "") or ""))
        if entity == "clients":
            return (f"{getattr(obj, 'name', '')} · {getattr(obj, 'phone', '')}".strip(" ·"), _as_utc(obj.created_at).date().strftime("%d.%m.%Y") if getattr(obj, "created_at", None) else "")
        if entity == "incomes":
            return (f"{getattr(obj, 'source', '')} · {int(getattr(obj, 'amount', 0) or 0)} ₽".strip(), str(getattr(obj, "date", "") or ""))
        if entity == "expenses":
            return (f"{getattr(obj, 'title', '')} · {int(getattr(obj, 'amount', 0) or 0)} ₽".strip(), str(getattr(obj, "date", "") or ""))
        if entity == "piggy":
            return (f"{getattr(obj, 'purpose', '')} · {int(getattr(obj, 'amount', 0) or 0)} ₽".strip(), str(getattr(obj, "date", "") or ""))
        if entity == "payroll":
            d = getattr(obj, "entry_date", None) or (_as_utc(obj.created_at).date().strftime("%d.%m.%Y") if getattr(obj, "created_at", None) else "")
            return (f"{getattr(obj, 'kind', '')} · {int(getattr(obj, 'amount', 0) or 0)} ₽".strip(), str(d or ""))
        if entity == "writeoffs":
            d = _as_utc(obj.created_at).date().strftime("%d.%m.%Y") if getattr(obj, "created_at", None) else ""
            return (f"{getattr(obj, 'stock_item_name', '')} · {getattr(obj, 'qty', '')}".strip(), str(d or ""))
        if entity == "notifications":
            msg = str(getattr(obj, "message", "") or "")
            d = _as_utc(obj.created_at).date().strftime("%d.%m.%Y") if getattr(obj, "created_at", None) else ""
            return (msg[:120], str(d or ""))
    except (AttributeError, TypeError, ValueError, OverflowError):
        logger.warning("Некорректная подпись при просмотре очистки %s", entity)
    return (str(getattr(obj, "id", "")), "")


def _data_cleanup_preview_payload(db: Session, payload: DataCleanupRequest) -> DataCleanupPreviewPayload:
    period = _data_cleanup_resolve_period(payload)
    mode, dmy_from, dmy_to, _parsed_from, _parsed_to, bound_a, bound_b = period
    collected = _data_cleanup_collect(db, payload.entities, period)
    protect_cleanup(db, collected, lock=False)
    items: list[DataCleanupPreviewItem] = []
    total = 0
    if mode == "older_than":
        cutoff = bound_b if isinstance(bound_b, date) else bound_a
        cutoff_dmy = cutoff.strftime("%d.%m.%Y") if isinstance(cutoff, date) else ""
    else:
        cutoff_dmy = ""
    for entity in payload.entities:
        count = len(collected.get(entity, []))
        total += count
        items.append(
            DataCleanupPreviewItem(
                entity=entity,
                title=DATA_CLEANUP_ENTITY_TITLES.get(entity, entity),
                description=DATA_CLEANUP_ENTITY_DESCRIPTIONS.get(entity, ""),
                count=count,
            )
        )
    # Каскад bookings -> piggy: если связанные начисления найдены, а piggy
    # явно не выбран — показываем отдельной строкой, чтобы preview == execute.
    if "bookings" in payload.entities and "piggy" not in payload.entities:
        _cascaded = len(collected.get("piggy", []))
        if _cascaded:
            total += _cascaded
            items.append(
                DataCleanupPreviewItem(
                    entity="piggy",
                    title="Копилка (связанные с записями)",
                    description="Начисления копилки по удаляемым записям — уйдут в корзину вместе с записями.",
                    count=_cascaded,
                )
            )
    # Каскад piggy -> bookings/expenses: записи за период и зеркальные
    # расходы найдены, а эти сущности явно не выбраны — показываем
    # отдельными строками, чтобы preview == execute и таб копилки реально
    # обнулялся (иначе Выручка/ЗП висят, а остаток уходит в минус).
    if "piggy" in payload.entities and "bookings" not in payload.entities:
        _casc_b = len(collected.get("bookings", []))
        if _casc_b:
            total += _casc_b
            items.append(
                DataCleanupPreviewItem(
                    entity="bookings",
                    title="Записи за период (вместе с копилкой)",
                    description="Очистится: записи клиентов за выбранный период — календарь, история, Выручка и ЗП обнулятся. Без этого копилка пустеет, а выручка висит.",
                    count=_casc_b,
                )
            )
    if "piggy" in payload.entities and "expenses" not in payload.entities:
        _casc_e = len(collected.get("expenses", []))
        if _casc_e:
            total += _casc_e
            items.append(
                DataCleanupPreviewItem(
                    entity="expenses",
                    title="Расходы (связанные с копилкой)",
                    description="Очистится: зеркальные расходы трат из копилки — уйдут в корзину вместе с копилкой.",
                    count=_casc_e,
                )
            )
    return DataCleanupPreviewPayload(
        mode=mode,
        dateFrom=dmy_from,
        dateTo=dmy_to,
        olderThanDays=payload.olderThanDays if mode == "older_than" else None,
        cutoffDate=cutoff_dmy,
        expiresAt=_now() + timedelta(days=DATA_CLEANUP_TRASH_DAYS),
        items=items,
        total=total,
    )


def _locked_trash_items(
    db: Session, payload: TrashRestoreRequest | TrashPurgeRequest,
) -> list[TrashItem]:
    if payload.batchId:
        target = TrashItem.batch_id == payload.batchId
        if db.get_bind().dialect.name == "sqlite":
            _lock_money_record(db, DataCleanupBatch, payload.batchId)
    elif payload.itemIds:
        target = TrashItem.id.in_(payload.itemIds)
        if db.get_bind().dialect.name == "sqlite":
            _lock_money_record(db, TrashItem, payload.itemIds[0])
    else:
        raise HTTPException(422, "Укажите batchId или itemIds")
    return list(db.scalars(select(TrashItem).where(
        target, TrashItem.restored_at.is_(None), TrashItem.purged_at.is_(None),
    ).order_by(TrashItem.id).with_for_update()))


def _trash_get_entity(obj_type: str, entity_id: str, db: Session, *, restoring: bool = False) -> Any | None:
    mapping = {
        "bookings": Booking,
        "clients": Client,
        "incomes": Income,
        "expenses": Expense,
        "piggy": PiggyBankTransaction,
        "payroll": PayrollEntry,
        "writeoffs": StockWriteOff,
        "notifications": Notification,
    }
    model = mapping.get(obj_type)
    if model is None:
        return None
    return db.get(model, entity_id, with_for_update=restoring, populate_existing=restoring)


def _purge_trash_entity(db: Session, item: TrashItem) -> None:
    obj = _trash_get_entity(item.entity_type, item.entity_id, db)
    if obj is None:
        return
    protect_cleanup(db, {item.entity_type: [obj]}, lock=True)
    db.refresh(obj, with_for_update=True)
    # Старый элемент корзины не может удалить уже восстановленную или
    # удалённую повторно запись из другого пакета.
    removed = getattr(obj, "deleted_at", None)
    if removed is None or _as_utc(removed) != _as_utc(item.deleted_at):
        raise HTTPException(409, "Запись изменена после очистки. Обновите корзину.")
    if item.entity_type == "bookings":
        # Удаляем дочерние строки и на обновлённых БД без каскадных ключей.
        for child in (BookingWorker, BookingAdditionalService, BookingMaterial):
            db.execute(sa_delete(child).where(child.booking_id == obj.id))
    db.delete(obj)


def _trash_purge_expired(db: Session) -> int:
    now = _now()
    query = select(TrashItem).where(
        TrashItem.purged_at.is_(None),
        TrashItem.restored_at.is_(None),
        TrashItem.expires_at <= now,
    ).order_by(TrashItem.id)
    if db.get_bind().dialect.name == "sqlite":
        candidate = db.scalar(query.with_only_columns(TrashItem.id).limit(1))
        if not candidate:
            return 0
        _lock_money_record(db, TrashItem, candidate)
    expired = db.scalars(query.with_for_update(skip_locked=True)).all()
    purged = 0
    for item in expired:
        try:
            _purge_trash_entity(db, item)
        except HTTPException as error:
            if error.status_code != 409:
                raise
            # В старой корзине могут оставаться связанные с выплатами строки.
            # Сохраняем их доступными для восстановления.
            continue
        item.purged_at = now
        purged += 1
    if purged:
        db.flush()
    return purged


@app.post("/api/owner/data-cleanup/preview", response_model=DataCleanupPreviewPayload)
def preview_data_cleanup(
    payload: DataCleanupRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DataCleanupPreviewPayload:
    _ensure_staff_role(session_data, {"owner"})
    return _data_cleanup_preview_payload(db, payload)


@app.post("/api/owner/data-cleanup/execute", response_model=DataCleanupExecutePayload)
def execute_data_cleanup(
    payload: DataCleanupRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DataCleanupExecutePayload:
    _ensure_staff_role(session_data, {"owner"})
    period = _data_cleanup_resolve_period(payload)
    mode, dmy_from, dmy_to, _parsed_from, _parsed_to, _bound_a, _bound_b = period
    collected = _data_cleanup_collect(db, payload.entities, period)
    protect_cleanup(db, collected, lock=True)
    total = sum(len(v) for v in collected.values())
    if total == 0:
        raise HTTPException(status_code=400, detail="По заданному периоду ничего не найдено — удалять нечего")
    now = _now()
    expires_at = now + timedelta(days=DATA_CLEANUP_TRASH_DAYS)
    batch_id = f"cln-{uuid4()}"
    older_days = payload.olderThanDays if mode == "older_than" else None
    batch = DataCleanupBatch(
        id=batch_id,
        created_at=now,
        created_by_id=session_data.get("actorId"),
        mode=mode,
        date_from=dmy_from or None,
        date_to=dmy_to or None,
        older_than_days=older_days,
        entities=list(payload.entities),
        counts={k: len(v) for k, v in collected.items()},
        total=total,
        expires_at=expires_at,
        status="active",
    )
    db.add(batch)
    counts: dict[str, int] = {}
    for entity, objs in collected.items():
        counts[entity] = 0
        for obj in objs:
            if getattr(obj, "deleted_at", None) is not None:
                continue
            obj.deleted_at = now
            if entity == "bookings" and (obj.google_event_id or obj.google_event_ids or settings.outbox_google_enabled):
                enqueue_google_sync(db, obj.id, "delete")
            label, item_date = _data_cleanup_label(entity, obj)
            db.add(
                TrashItem(
                    id=f"tr-{uuid4()}",
                    batch_id=batch_id,
                    entity_type=entity,
                    entity_id=str(getattr(obj, "id", "")),
                    label=label[:255],
                    item_date=item_date or None,
                    deleted_at=now,
                    expires_at=expires_at,
                )
            )
            counts[entity] += 1
    log_action(
        db,
        action="owner.data_cleanup.execute",
        session_data=session_data,
        object_type="data_cleanup_batch",
        object_id=batch_id,
        detail=f"total={total} counts={counts}",
    )
    db.commit()
    if counts.get("bookings"):
        wake_after_write()
    return DataCleanupExecutePayload(
        batchId=batch_id,
        message=f"В корзину перемещено записей: {total}. Восстановить можно в течение {DATA_CLEANUP_TRASH_DAYS} дней.",
        mode=mode,
        dateFrom=dmy_from,
        dateTo=dmy_to,
        olderThanDays=older_days,
        expiresAt=expires_at,
        counts=counts,
        total=total,
    )


@app.get("/api/owner/data-cleanup/batches", response_model=list[DataCleanupBatchPayload])
def list_data_cleanup_batches(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[DataCleanupBatchPayload]:
    _ensure_staff_role(session_data, {"owner"})
    _trash_purge_expired(db)
    db.commit()
    batches = db.scalars(select(DataCleanupBatch).order_by(DataCleanupBatch.created_at.desc()).limit(50)).all()
    out: list[DataCleanupBatchPayload] = []
    for b in batches:
        active = db.scalar(
            select(func.count()).select_from(TrashItem).where(
                TrashItem.batch_id == b.id,
                TrashItem.restored_at.is_(None),
                TrashItem.purged_at.is_(None),
            )
        ) or 0
        restored = db.scalar(
            select(func.count()).select_from(TrashItem).where(
                TrashItem.batch_id == b.id,
                TrashItem.restored_at.is_not(None),
            )
        ) or 0
        status = b.status or "active"
        if active == 0 and restored > 0 and status == "active":
            status = "restored"
        out.append(
            DataCleanupBatchPayload(
                id=b.id,
                createdAt=_as_utc(b.created_at),
                createdById=b.created_by_id,
                mode=b.mode or "range",
                dateFrom=b.date_from or "",
                dateTo=b.date_to or "",
                olderThanDays=b.older_than_days,
                entities=list(b.entities or []),
                counts=dict(b.counts or {}),
                total=int(b.total or 0),
                expiresAt=_as_utc(b.expires_at) if b.expires_at else None,
                restoredAt=_as_utc(b.restored_at) if b.restored_at else None,
                purgedAt=_as_utc(b.purged_at) if b.purged_at else None,
                status=status,
                activeItems=int(active),
                restoredItems=int(restored),
            )
        )
    return out


@app.get("/api/owner/trash", response_model=TrashListPayload)
def list_trash(
    batchId: str | None = None,
    entity: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> TrashListPayload:
    _ensure_staff_role(session_data, {"owner"})
    _trash_purge_expired(db)
    db.commit()
    q = select(TrashItem).where(TrashItem.restored_at.is_(None), TrashItem.purged_at.is_(None))
    if batchId:
        q = q.where(TrashItem.batch_id == batchId)
    if entity:
        q = q.where(TrashItem.entity_type == entity)
    q = q.order_by(TrashItem.deleted_at.desc()).limit(500)
    rows = list(db.scalars(q).all())
    now = _now()
    items: list[TrashItemPayload] = []
    for r in rows:
        exp = _as_utc(r.expires_at) if r.expires_at else now
        days_left = max(0, (exp.date() - now.date()).days)
        items.append(
            TrashItemPayload(
                id=r.id,
                batchId=r.batch_id,
                entityType=r.entity_type,
                entityTitle=DATA_CLEANUP_ENTITY_TITLES.get(r.entity_type, r.entity_type),
                entityId=r.entity_id,
                label=r.label or "",
                itemDate=r.item_date or "",
                deletedAt=_as_utc(r.deleted_at),
                expiresAt=exp,
                daysLeft=days_left,
            )
        )
    return TrashListPayload(items=items, total=len(items))


PIGGY_DELETE_ACTION = "piggy.transaction.delete"


@app.get("/api/owner/audit-log", response_model=AuditLogListPayload)
def list_audit_log(
    action: str | None = None,
    limit: int = 100,
    offset: int = 0,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> AuditLogListPayload:
    """Бухгалтер может читать только историю удаления операций копилки."""
    allowed = {"owner", "accountant"} if action == PIGGY_DELETE_ACTION else {"owner"}
    _ensure_staff_role(session_data, allowed)
    limit = max(1, min(limit, 500))
    offset = max(0, offset)
    q = (
        select(AuditLog, StaffUser.name, PiggyDeletion.audit_id, PiggyDeletion.restored_at)
        .outerjoin(StaffUser, StaffUser.id == AuditLog.actor_id)
        .outerjoin(PiggyDeletion, PiggyDeletion.audit_id == AuditLog.id)
    )
    count_q = select(func.count()).select_from(AuditLog)
    if action:
        q = q.where(AuditLog.action == action)
        count_q = count_q.where(AuditLog.action == action)
    total = db.scalar(count_q) or 0
    rows = list(
        db.execute(
            q.order_by(AuditLog.created_at.desc(), AuditLog.id.desc()).limit(limit).offset(offset)
        ).all()
    )
    return AuditLogListPayload(
        items=[
            AuditLogPayload(
                id=r.id,
                createdAt=_as_utc(r.created_at),
                actorId=r.actor_id or "",
                actorRole=r.actor_role or "",
                actorName=actor_name,
                action=r.action,
                objectType=r.object_type,
                objectId=r.object_id,
                detail=r.detail or "",
                canRestore=deletion_id is not None and restored_at is None,
                restoredAt=_as_utc(restored_at) if restored_at else None,
            )
            for r, actor_name, deletion_id, restored_at in rows
        ],
        total=total,
    )


@app.post("/api/owner/trash/restore", response_model=GenericMessage)
def restore_trash(
    payload: TrashRestoreRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    _ensure_staff_role(session_data, {"owner"})
    now = _now()
    items = _locked_trash_items(db, payload)
    if not items:
        raise HTTPException(status_code=404, detail="В корзине ничего не найдено для восстановления")
    restored = 0
    touched_batches: set[str] = set()
    for item in items:
        obj = _trash_get_entity(item.entity_type, item.entity_id, db, restoring=True)
        if obj is None or obj.deleted_at is None or _as_utc(obj.deleted_at) != _as_utc(item.deleted_at):
            raise HTTPException(409, "Запись изменена после очистки. Обновите корзину.")
        if item.entity_type == "bookings":
            validate_deposit_restore(db, obj)
        obj.deleted_at = None
        if item.entity_type == "bookings" and (obj.google_event_id or obj.google_event_ids or settings.outbox_google_enabled):
            enqueue_google_sync(db, obj.id, "upsert")
        restored += 1
        item.restored_at = now
        touched_batches.add(item.batch_id)
    for bid in touched_batches:
        batch = db.get(DataCleanupBatch, bid)
        if batch is not None:
            left = db.scalar(
                select(func.count()).select_from(TrashItem).where(
                    TrashItem.batch_id == bid,
                    TrashItem.restored_at.is_(None),
                    TrashItem.purged_at.is_(None),
                )
            ) or 0
            if left == 0:
                batch.status = "restored"
                batch.restored_at = now
            else:
                batch.status = "partial"
    log_action(
        db,
        action="owner.trash.restore",
        session_data=session_data,
        object_type="trash",
        object_id=payload.batchId,
        detail=f"restored={restored} batches={len(touched_batches)}",
    )
    db.commit()
    if restored and any(item.entity_type == "bookings" for item in items):
        wake_after_write()
    return GenericMessage(message=f"Восстановлено записей: {restored}")


@app.post("/api/owner/trash/purge", response_model=GenericMessage)
def purge_trash(
    payload: TrashPurgeRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    _ensure_staff_role(session_data, {"owner"})
    now = _now()
    items = _locked_trash_items(db, payload)
    if not items:
        raise HTTPException(status_code=404, detail="В корзине ничего не найдено для удаления")
    purged = 0
    touched_batches: set[str] = set()
    for item in items:
        _purge_trash_entity(db, item)
        item.purged_at = now
        touched_batches.add(item.batch_id)
        purged += 1
    for bid in touched_batches:
        batch = db.get(DataCleanupBatch, bid)
        if batch is not None:
            left = db.scalar(
                select(func.count()).select_from(TrashItem).where(
                    TrashItem.batch_id == bid,
                    TrashItem.restored_at.is_(None),
                    TrashItem.purged_at.is_(None),
                )
            ) or 0
            if left == 0:
                has_restored = db.scalar(
                    select(func.count()).select_from(TrashItem).where(
                        TrashItem.batch_id == bid,
                        TrashItem.restored_at.is_not(None),
                    )
                ) or 0
                batch.status = "restored" if has_restored else "purged"
                if batch.status == "purged":
                    batch.purged_at = now
    log_action(
        db,
        action="owner.trash.purge",
        session_data=session_data,
        object_type="trash",
        object_id=payload.batchId,
        detail=f"purged={purged} batches={len(touched_batches)}",
    )
    db.commit()
    return GenericMessage(message=f"Безвозвратно удалено записей: {purged}")


def _parse_date(s: str) -> date | None:

    if "." in s:

        parts = s.split(".")

        try:

            return date(int(parts[2]), int(parts[1]), int(parts[0]))

        except (ValueError, IndexError):

            return None

    try:

        return date.fromisoformat(s)

    except (ValueError, TypeError):

        return None





def _owner_export_file(

    db: Session,

    actor_id: str,

    kind: str,

    segment: str = "all",

    date_from: str | None = None,

    date_to: str | None = None,

) -> GeneratedExport:

    owner = db.get(StaffUser, actor_id)

    if owner is None or owner.role != "owner":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found"

        )

    if kind not in {"report", "pdf"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Unknown export type"

        )



    _mark_overdue_bookings_for_admin_review(db)



    company_settings = _setting(

        db,

        "owner_company",

        {

            "name": "ATMOSFERA",

            "legalName": "",

            "inn": "",

            "address": "",

            "phone": "",

            "email": "",

        },

    )

    bookings = (

        db.scalars(

            select(Booking)

            .options(*booking_split_options())

            .where(Booking.deleted_at.is_(None))

            .order_by(

                Booking.date.desc(), Booking.time.desc(), Booking.created_at.desc()

            )

        )

        .unique()

        .all()

    )

    all_expenses = db.scalars(

        select(Expense).where(Expense.deleted_at.is_(None)).order_by(Expense.created_at.desc(), Expense.date.desc())

    ).all()

    penalties = _load_penalties(db)

    repayment_ids = _repayment_expense_ids(db)
    expenses = [e for e in all_expenses if e.id not in repayment_ids]
    workers = db.scalars(
        select(StaffUser).where(or_(StaffUser.role == "worker", _owner_master_condition()))
        .order_by(StaffUser.name)
    ).all()

    stock_items = db.scalars(select(StockItem).order_by(StockItem.name)).all()

    services = db.scalars(select(Service).order_by(Service.name)).all()

    incomes = db.scalars(

        select(Income).where(Income.deleted_at.is_(None)).order_by(Income.created_at.desc(), Income.date.desc())

    ).all()

    payroll_filter = _salary_entry_condition()
    if date_from or date_to:
        start = _parse_date(date_from) if date_from else date(1900, 1, 1)
        end = _parse_date(date_to) if date_to else date(9998, 12, 31)
        if not start or not end or start > end:
            raise HTTPException(status_code=400, detail="Некорректный период отчёта")
        payroll_filter = _payroll_entry_period_condition(
            PayrollEntry.worker_id.in_([w.id for w in workers]), _dmy(start), _dmy(end)
        )
    payroll_entries_list = db.scalars(
        select(PayrollEntry).where(payroll_filter).order_by(PayrollEntry.created_at.desc())
    ).all()

    piggy_transactions = _piggy_ledger(db, expenses=all_expenses, incomes=incomes)



    # Filter by segment

    if segment in ("wash", "detailing"):

        service_map = {s.id: s for s in services}
        expenses = [e for e in expenses if e.resource_group == segment]
        incomes = [i for i in incomes if i.resource_group == segment]
        piggy_transactions = [t for t in piggy_transactions if t.resource_group == segment]
        payroll_entries_list = _filter_payroll_entries_for_segment(db, list(payroll_entries_list), segment)

        from .exports import _booking_matches_segment

        bookings = [

            b for b in bookings

            if _booking_matches_segment(b, service_map.get(b.service_id), type_cast(Literal["wash", "detailing"], segment))

        ]



    # Начальный остаток нужен для итога. В журнал выгружаем только выбранные дни.
    piggy_opening = Decimal(0)
    if date_from or date_to:

        parsed_from = _parse_date(date_from) if date_from else None

        parsed_to = _parse_date(date_to) if date_to else None

        def _in_range(d: str | None) -> bool:

            if not d:

                return True

            parsed = _parse_date(d)

            if not parsed:

                return True

            if parsed_from and parsed < parsed_from:

                return False

            return not (parsed_to and parsed > parsed_to)

        bookings = [b for b in bookings if _in_range(b.date)]

        expenses = [e for e in expenses if _in_range(e.date)]

        incomes = [i for i in incomes if _in_range(i.date)]
        periods = period_balances(piggy_transactions, PIGGY_GROUPS, parsed_from, parsed_to)
        piggy_opening = sum((p.opening for p in periods.values()), Decimal(0))
        piggy_transactions = [
            t for t in piggy_transactions if in_piggy_period(t.date, parsed_from, parsed_to)
        ]



    # Compute shift pay for each worker to include in export
    # Строго за период отчёта (как на странице ЗП), а не за всё время:
    # при фильтре по датам смены и оклад пропорциональны диапазону.
    from datetime import date as _date

    inspections = _admin_shift_inspections_state(db)

    shift_pay_map: dict[str, int] = {}

    _salary_from: _date | None = None
    _salary_to: _date | None = None
    if date_from or date_to:
        try:
            _salary_from = _parse_date(date_from) if date_from else None
            _salary_to = _parse_date(date_to) if date_to else None
        except (ValueError, TypeError, AttributeError):
            _salary_from = _salary_to = None
        if _salary_from is None and _salary_to is None:
            _salary_from = _salary_to = None

    _shift_from = _salary_from or _date(2000, 1, 1)
    _shift_to = _salary_to or _local_today()
    if _shift_from > _shift_to:
        _shift_from, _shift_to = _shift_to, _shift_from

    for worker in workers:

        sc, _ = _compute_shift_attendance(inspections, worker.id, _shift_from, _shift_to)

        shift_pay_map[worker.id] = 0 if segment == "detailing" else sc * (getattr(worker, "salary_per_shift", 0) or 0)

    export_kind: Literal["report", "pdf"] = "report" if kind == "report" else "pdf"

    from .exports import build_owner_export

    return build_owner_export(

        kind=export_kind,

        owner=owner,

        company_name=str(company_settings.get("name") or "ATMOSFERA"),

        bookings=list(bookings),

        expenses=expenses,

        penalties=penalties,

        workers=list(workers),

        stock_items=list(stock_items),

        services=list(services),

        incomes=list(incomes),

        payroll_entries=list(payroll_entries_list),

        shift_pay_by_worker=shift_pay_map,

        piggy_transactions=list(piggy_transactions),
        piggy_opening=piggy_opening,

        db=db,

        salary_from=_salary_from if (_salary_from and _salary_to) else None,

        salary_to=_salary_to if (_salary_from and _salary_to) else None,
        include_base_salary=segment != "detailing",

    )



# Проводки копилки, которые существуют только пока их запись завершена:
# вклад и авто-возврат за материалы приходят из денег клиента. Отменили или
# удалили запись — денег нет, в баланс они не входят. Само снятие на
# материалы (material_withdrawal) — реальная трата, остаётся всегда.
def _live_piggy_transactions(
    db: Session, *, types: Iterable[str] | None = None,
    start: date | None = None, end: date | None = None,
) -> list[PiggyBankTransaction]:
    """Проводки копилки так, как их считает приложение (GET /piggy-bank).

    Вклад записи, которую после завершения отменили или удалили, в баланс
    приложения не входит (_is_live_deposit). Отчёты брали все живые проводки
    и расходились с приложением на сумму таких вкладов.
    """
    tx = PiggyBankTransaction
    query = _live_piggy_query()
    if types is not None:
        query = query.where(tx.transaction_type.in_(tuple(types)))
    query = in_period(query, tx.date, start, end)
    return list(db.scalars(query.order_by(tx.created_at.desc())))


def _transaction_bookings(db: Session, transactions, bookings, *, summary_only=False) -> dict[str, Booking]:
    """Движение и визит могут относиться к разным периодам."""
    known = {b.id: b for b in bookings}
    missing = {t.booking_id for t in transactions if t.booking_id and t.booking_id not in known}
    query = select(Booking)
    if summary_only:
        query = query.options(load_only(
            Booking.id, Booking.service_id, Booking.service, Booking.client_name, Booking.date, Booking.time,
            Booking.car, Booking.plate, Booking.price, Booking.status, Booking.payment_type, Booking.deleted_at,
        ))
    for ids in id_batches(missing):
        known.update((b.id, b) for b in db.scalars(query.where(Booking.id.in_(ids))))
    return known


def _piggy_bank_export_file(

    db: Session,

    actor_id: str,

    date_from: str | None = None,

    date_to: str | None = None,

    resource_group: str | None = None,

) -> GeneratedExport:

    owner = db.get(StaffUser, actor_id)

    if owner is None or owner.role not in {"owner", "accountant"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found"

        )

    bucket = (resource_group or "").strip()

    if bucket and bucket not in {"all", "wash", "detailing", "general"}:

        raise HTTPException(

            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,

            detail="Копилка: all, wash, detailing или general",

        )

    company_settings = _setting(

        db,

        "owner_company",

        {"name": "ATMOSFERA"},

    )

    piggy_transactions = _piggy_ledger(db)

    from .exports import build_piggy_bank_export

    return build_piggy_bank_export(

        company_name=str(company_settings.get("name") or "ATMOSFERA"),

        piggy_transactions=list(piggy_transactions),
        generated_at=_business_now(),

        date_from=date_from,

        date_to=date_to,

        resource_group=bucket or None,

    )





def _download_response(export_file: GeneratedExport) -> Response:

    return Response(

        content=export_file.content,

        media_type=export_file.media_type,

        headers={

            "Content-Disposition": f'attachment; filename="{export_file.file_name}"'

        },

    )





class _PartialBroadcastError(Exception):

    """Raised when a broadcast partially fails; carries the broadcast payload."""



    def __init__(self, payload: TelegramBroadcastPayload) -> None:

        super().__init__("partial broadcast failure")

        self.payload = payload




async def _partial_broadcast_error_handler(

    request: Request, exc: Exception

) -> AsciiJSONResponse:

    """HTTP 207: файл доставлен не всем получателям (отчёт по доставке в теле)."""

    if not isinstance(exc, _PartialBroadcastError):
        raise exc
    logger.warning(

        "Partial Telegram broadcast on %s %s: delivered=%d failed=%d",

        request.method,

        request.url.path,

        exc.payload.delivered,

        exc.payload.failed,

    )

    return AsciiJSONResponse(

        status_code=status.HTTP_207_MULTI_STATUS,

        content=exc.payload.model_dump(),

    )




app.add_exception_handler(_PartialBroadcastError, _partial_broadcast_error_handler)





def _send_export_to_telegram(

    db: Session, actor_id: str, export_file: GeneratedExport

) -> OwnerExportDeliveryPayload:

    all_owners = _all_active_owners(db)

    telegram_recipients = _all_owner_telegram_recipients(db)

    results: list[TelegramDeliveryResult] = []

    for recipient in telegram_recipients:

        try:

            send_telegram_document(

                recipient.telegram_chat_id,

                file_name=export_file.file_name,

                content=export_file.content,

                caption=export_file.telegram_caption,

                mime_type=export_file.media_type.split(";", 1)[0],

            )

            results.append(TelegramDeliveryResult(owner_id=recipient.id, success=True, error=None))

        except (OSError, RuntimeError, HTTPClientError, ValueError, TypeError) as exc:
            results.append(TelegramDeliveryResult(
                owner_id=recipient.id, success=False, error=f"Сбой отправки ({type(exc).__name__})",
            ))

    # Получатель видит статус своего файла, в том числе при частичной отправке.
    by_recipient = {result.owner_id: result.success for result in results}
    for owner in all_owners:
        if owner.id not in by_recipient:
            outcome = "Telegram не привязан."
        elif by_recipient[owner.id]:
            outcome = "Файл отправлен в Telegram."
        else:
            outcome = "Telegram не подтвердил отправку файла."

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="owner",

                recipient_id=owner.id,

                message=f"{export_file.telegram_caption or 'Файл подготовлен'}\n{outcome}",

                read=False,

                created_at=_now(),

            )

        )

    # Уведомления должны сохраниться при любом исходе доставки
    # (зеркалит _send_owner_summary_report; get_db не делает автокоммит).
    db.commit()

    delivered = sum(1 for r in results if r.success)

    failed = sum(1 for r in results if not r.success)

    if delivered == 0 and not telegram_recipients:

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Нет получателей с привязанным Telegram",

        )

    # Return legacy payload for backward compatibility when all succeeded

    if delivered > 0 and failed == 0:

        first_success = next(r for r in results if r.success)

        recipient_obj = next(u for u in telegram_recipients if u.id == first_success.owner_id)

        return OwnerExportDeliveryPayload(

            message=f"Файл отправлен в Telegram ({delivered} получателей).",

            fileName=export_file.file_name,

            telegramSent=True,

            telegramChatId=recipient_obj.telegram_chat_id,

        )

    if delivered == 0:

        return OwnerExportDeliveryPayload(

            message=f"Файл не отправлен. Telegram не подтвердил доставку. Ошибок отправки — {failed}.",

            fileName=export_file.file_name,

            telegramSent=False,

            telegramChatId="",

        )

    # Partial failure — HTTP 207 отдаёт app-level handler
    # _partial_broadcast_error_handler (см. _PartialBroadcastError выше).

    raise _PartialBroadcastError(

        TelegramBroadcastPayload(results=results, delivered=delivered, failed=failed)

    )





@dataclass
class _OwnerSummaryBatch:
    """Данные одного запуска. Время и набор операций едины для всех получателей."""

    company_name: str
    period: ReportPeriod
    period_as_of: datetime
    generated_at: datetime
    bookings: list[Booking]
    services: list[Service]
    expenses: list[Expense]
    incomes: list[Income]
    piggy_transactions: list[PiggyBankTransaction]
    penalties: list[Penalty]
    _prepared: dict[str, OwnerSummaryExportData] = dataclass_field(default_factory=dict, init=False)

    def report(self, segment: ReportSegment) -> OwnerSummaryReport:
        from .exports import build_owner_summary_report

        return build_owner_summary_report(
            company_name=self.company_name, period=self.period, now=self.period_as_of, segment=segment,
            bookings=self.bookings, services=self.services, piggy_transactions=self.piggy_transactions,
            expenses=self.expenses, incomes=self.incomes,
        )

    def export(self, db: Session, owner: StaffUser, segment: ReportSegment) -> GeneratedExport:
        from .exports import prepare_owner_summary_export, render_owner_summary_export

        if segment not in self._prepared:
            data = prepare_owner_summary_export(
                company_name=self.company_name, period=self.period, now=self.period_as_of, segment=segment,
                bookings=self.bookings, services=self.services, db=db, penalties=self.penalties,
            )
            self._prepared[segment] = replace(data, generated_at=self.generated_at)
        return render_owner_summary_export(self._prepared[segment], owner, self.period, segment)


def _owner_summary_files(

    db: Session, actor_id: str, period: str, segment: str

) -> tuple[OwnerSummaryReport, GeneratedExport]:

    owner = db.get(StaffUser, actor_id)

    if owner is None or owner.role != "owner":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Owner not found"

        )

    if period not in {"daily", "weekly"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Unknown report period"

        )

    if segment not in {"wash", "detailing"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Unknown report segment"

        )

    batch = _load_owner_summary_batch(db, "daily" if period == "daily" else "weekly")
    scope: Literal["wash", "detailing"] = "wash" if segment == "wash" else "detailing"
    return batch.report(scope), batch.export(db, owner, scope)


def _load_owner_summary_batch(db: Session, period: ReportPeriod, *, last_closed_day: bool = False) -> _OwnerSummaryBatch:
    from .exports import _summary_period_bounds

    _mark_overdue_bookings_for_admin_review(db)

    company_settings = _setting(

        db,

        "owner_company",

        {

            "name": "ATMOSFERA",

            "legalName": "",

            "inn": "",

            "address": "",

            "phone": "",

            "email": "",

        },

    )

    generated_at = _business_now()
    # Vercel запускает рассылку после полуночи по Москве. Ручной отчёт включает текущий день.
    period_as_of = generated_at - timedelta(days=1) if last_closed_day else generated_at
    start, end, _ = _summary_period_bounds(period, period_as_of)
    days = [start.date() + timedelta(days=i) for i in range((end.date() - start.date()).days)]
    raw_dates = [value for day in days for value in (day.isoformat(), _dmy(day))]
    bookings = (

        db.scalars(

            select(Booking)

            .options(*booking_split_options())

            .where(
                Booking.deleted_at.is_(None),
                or_(Booking.date.in_(raw_dates), func.length(Booking.date) != 10),
            )

            .order_by(

                Booking.date.desc(), Booking.time.desc(), Booking.created_at.desc()

            )

        )

        .unique()

        .all()

    )

    services = db.scalars(select(Service).order_by(Service.name)).all()

    all_expenses = db.scalars(select(Expense).where(Expense.deleted_at.is_(None)).order_by(Expense.created_at.desc())).all()
    repayment_ids = _repayment_expense_ids(db)
    expenses = [e for e in all_expenses if e.id not in repayment_ids]

    incomes = db.scalars(select(Income).where(Income.deleted_at.is_(None)).order_by(Income.created_at.desc())).all()

    piggy_transactions = _piggy_ledger(db, expenses=all_expenses, incomes=incomes)

    penalties = db.scalars(select(Penalty).order_by(Penalty.created_at.desc())).all()
    return _OwnerSummaryBatch(
        company_name=str(company_settings.get("name") or "ATMOSFERA"),
        period=period, period_as_of=period_as_of, generated_at=generated_at, bookings=list(bookings), services=list(services),
        expenses=expenses, incomes=list(incomes), piggy_transactions=piggy_transactions, penalties=list(penalties),
    )


def _send_summary_document(recipient: StaffUser, export_file: GeneratedExport, report: OwnerSummaryReport) -> None:
    caption = export_file.telegram_caption
    if report.piggy_summary:
        with_balance = f"{caption}\n\n{report.piggy_summary}"
        if len(with_balance.encode("utf-16-le")) <= 2 * 1024:
            caption = with_balance
    send_telegram_document(
        recipient.telegram_chat_id,
        file_name=export_file.file_name,
        content=export_file.content,
        caption=caption,
        mime_type=export_file.media_type.split(";", 1)[0],
    )


def _notify_owner_summary(db: Session, owners: list[StaffUser], report: OwnerSummaryReport) -> None:
    for owner in owners:
        db.add(Notification(
            id=f"n-{uuid4()}", recipient_role="owner", recipient_id=owner.id,
            message=report.message, read=False, created_at=_now(),
        ))


def _send_owner_summary_report(

    db: Session,

    actor_id: str,

    report: OwnerSummaryReport,

    export_file: GeneratedExport,

) -> Response:

    all_owners = _all_active_owners(db)

    telegram_recipients = _all_owner_telegram_recipients(db)

    results: list[TelegramDeliveryResult] = []

    for recipient in telegram_recipients:

        try:

            _send_summary_document(recipient, export_file, report)

            results.append(TelegramDeliveryResult(owner_id=recipient.id, success=True, error=None))

        except (OSError, RuntimeError, HTTPClientError, ValueError, TypeError) as exc:
            results.append(TelegramDeliveryResult(
                owner_id=recipient.id, success=False, error=f"Сбой отправки ({type(exc).__name__})",
            ))

    _notify_owner_summary(db, all_owners, report)

    delivered = sum(1 for r in results if r.success)

    failed = sum(1 for r in results if not r.success)

    if delivered == 0 and not telegram_recipients:

        db.commit()

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Нет получателей с привязанным Telegram",

        )

    db.commit()

    if delivered == 0:

        msg = GenericMessage(

            message=f"Отчёт сохранён в уведомлениях. Файл не отправлен в Telegram. Ошибок отправки — {failed}."

        )

        return Response(

            content=msg.model_dump_json(),

            status_code=status.HTTP_200_OK,

            media_type="application/json",

        )

    if failed == 0:

        msg = GenericMessage(

            message=f"{report.title} отправлен в Telegram файлом {export_file.file_name} ({delivered} получателей)."

        )

        return Response(

            content=msg.model_dump_json(),

            status_code=status.HTTP_200_OK,

            media_type="application/json",

        )

    broadcast_payload = TelegramBroadcastPayload(results=results, delivered=delivered, failed=failed)

    return Response(

        content=broadcast_payload.model_dump_json(),

        status_code=status.HTTP_207_MULTI_STATUS,

        media_type="application/json",

    )


@app.get("/api/owner/exports/{kind}")
def download_owner_export(
    kind: str,
    segment: str = "all",
    date_from: str | None = None,
    date_to: str | None = None,
    resource_group: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> Response:
    if kind == "piggy-bank":
        _ensure_staff_role(session_data, {"owner", "accountant"})
        export_file = _piggy_bank_export_file(
            db,
            session_data["actorId"],
            date_from=date_from,
            date_to=date_to,
            resource_group=resource_group,
        )
        return _download_response(export_file)
    _ensure_staff_role(session_data, {"owner"})
    export_file = _owner_export_file(
        db,
        session_data["actorId"],
        kind,
        segment=segment,
        date_from=date_from,
        date_to=date_to,
    )
    return _download_response(export_file)


@app.post("/api/owner/exports/{kind}/telegram", response_model=OwnerExportDeliveryPayload)
def send_owner_export_to_telegram(
    kind: str,
    segment: str = "all",
    date_from: str | None = None,
    date_to: str | None = None,
    resource_group: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerExportDeliveryPayload:
    if kind == "piggy-bank":
        _ensure_staff_role(session_data, {"owner", "accountant"})
        export_file = _piggy_bank_export_file(
            db,
            session_data["actorId"],
            date_from=date_from,
            date_to=date_to,
            resource_group=resource_group,
        )
        return _send_export_to_telegram(db, session_data["actorId"], export_file)
    _ensure_staff_role(session_data, {"owner"})
    export_file = _owner_export_file(
        db,
        session_data["actorId"],
        kind,
        segment=segment,
        date_from=date_from,
        date_to=date_to,
    )
    return _send_export_to_telegram(db, session_data["actorId"], export_file)


@app.post("/api/owner/reports/{period}/{segment}/telegram", response_model=GenericMessage)
def send_owner_summary_report_to_telegram(
    period: str,
    segment: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> Response:
    _ensure_staff_role(session_data, {"owner"})
    report, export_file = _owner_summary_files(db, session_data["actorId"], period, segment)
    return _send_owner_summary_report(db, session_data["actorId"], report, export_file)





def _booking_car_label(car: str | None, plate: str | None) -> str:

    car_value = (car or "").strip() or "Авто не указано"

    plate_value = (plate or "").strip()

    return f"{car_value}, {plate_value}" if plate_value else car_value





def _admin_booking_notification_title(

    client_name: str, car: str | None, plate: str | None

) -> str:

    return f"{client_name} - {_booking_car_label(car, plate)}"





def _booking_datetime_label(date: str | None, time: str | None) -> str:

    if not (date or "").strip():

        return "Время согласует администратор"

    if not (time or "").strip() or (time or "").strip() == DETAILING_REQUEST_TIME:

        return f"{date} - время согласует администратор"

    return f"{date} {time}"





def _admin_booking_notification_text(

    client_name: str,

    car: str | None,

    plate: str | None,

    date: str | None,

    time: str | None,

) -> str:

    return f"{_admin_booking_notification_title(client_name, car, plate)} - {_booking_datetime_label(date, time)}"





def _additional_services_block(booking: Booking) -> str:
    """Форматирует блок доп. услуг для вставки в Telegram/внутренние сообщения."""
    services = getattr(booking, "additional_services", None) or []
    if not services:
        return ""
    lines: list[str] = []
    for asvc in services:
        try:
            name = (getattr(asvc, "name", "") or "").strip() or "Доп. услуга"
            price_val = int(getattr(asvc, "price", 0) or 0)
            price_str = f"{price_val:,}".replace(",", " ") + " ₽"
            if getattr(asvc, "price_mode", "add") == "subtract":
                price_str = f"−{price_str} (вычет)"
            dur = getattr(asvc, "duration", None)
            dur_str = f", {int(dur)} мин" if dur else ""
            out_str = " · аутсорс" if getattr(asvc, "is_outsource", False) else ""
            lines.append(f"• {name} — {price_str}{dur_str}{out_str}")
        except (TypeError, ValueError, OverflowError):
            lines.append(f"• {(getattr(asvc, 'name', '') or 'Доп. услуга').strip()}")
    return "\nДоп. услуги:\n" + "\n".join(lines)



def _booking_all_worker_ids(booking: Booking) -> set[str]:
    """Все мастера записи: основная услуга + доп. услуги."""
    ids: set[str] = {link.worker_id for link in (booking.worker_links or [])}
    for asvc in (getattr(booking, "additional_services", None) or []):
        for link in (getattr(asvc, "worker_links", None) or []):
            if getattr(link, "worker_id", None):
                ids.add(link.worker_id)
    return ids

def _notify_admins_about_booking(db: Session, booking: Booking) -> None:

    admins = db.scalars(

        select(StaffUser).where(StaffUser.role == "admin", StaffUser.active.is_(True))

    ).all()

    add_block = _additional_services_block(booking)

    text = (

        "Новая запись\n"

        f"Клиент: {booking.client_name}\n"

        f"Авто: {_booking_car_label(booking.car, booking.plate)}\n"

        f"Услуга: {booking.service}{add_block}\n"

        f"Дата: {_booking_datetime_label(booking.date, booking.time)}\n"

        f"Телефон: {booking.client_phone}"

    )

    for admin in admins:

        tg_notify(db, admin.telegram_chat_id, text)





def _notify_owners_about_booking(db: Session, booking: Booking) -> None:

    owners = _all_owner_telegram_recipients(db)

    add_block = _additional_services_block(booking)

    text = (

        "Новая запись\n"

        f"Клиент: {booking.client_name}\n"

        f"Авто: {_booking_car_label(booking.car, booking.plate)}\n"

        f"Услуга: {booking.service}{add_block}\n"

        f"Дата: {_booking_datetime_label(booking.date, booking.time)}\n"

        f"Телефон: {booking.client_phone}"

    )

    for owner in owners:

        tg_notify(db, owner.telegram_chat_id, text)





def _service_category_key(value: str | None) -> str:

    return (value or "").strip().lower()





def _resource_group_key(value: str | None) -> str:

    return (value or "").strip().lower() or DEFAULT_RESOURCE_GROUP





def _normalized_text(value: str | None) -> str:

    return (value or "").strip()





def _default_service_resource_group(service: Service | None) -> str:

    if service is None:

        return DEFAULT_RESOURCE_GROUP

    return _resource_group_for_service_category(service.category)





def _default_box_resource_group(box: Box | None) -> str:

    if box is None:

        return DEFAULT_RESOURCE_GROUP

    name_key = (box.name or "").strip().lower()

    description_key = (box.description or "").strip().lower()

    if "детейл" in name_key or "детейл" in description_key:

        return DETAILING_RESOURCE_GROUP

    return WASH_RESOURCE_GROUP





def _service_resource_group(service: Service | None) -> str:

    if service is None:

        return DEFAULT_RESOURCE_GROUP

    return _resource_group_key(

        service.resource_group or _default_service_resource_group(service)

    )





def _booking_box_catalog(
    db: Session, resource_group: str | None, *, rental_fallback: int | None = None,
) -> tuple[list[str], dict[str, int]]:
    target_group = _resource_group_key(resource_group)
    query = select(Box).order_by(Box.name.asc())
    if rental_fallback is None:
        query = query.where(Box.active.is_(True))
    names = []
    hourly_prices: dict[str, int] = {}
    for box in db.scalars(query):
        if rental_fallback is not None:
            # Как и _box_by_name при сохранении, учитываем первое совпадение
            # по имени даже при наличии неактивного дубликата.
            hourly_prices.setdefault(box.name, _hourly_rate(box, rental_fallback))
        if not box.active or not _normalized_text(box.name):
            continue
        if _resource_group_key(box.resource_group or _default_box_resource_group(box)) == target_group:
            names.append(box.name)
    return names, hourly_prices


def _compatible_box_names(db: Session, resource_group: str | None) -> list[str]:
    return _booking_box_catalog(db, resource_group)[0]





def _is_box_rental_service(service: Service | None) -> bool:

    return (

        service is not None

        and _service_category_key(service.category) == "аренда бокса"

    )





_BOX_RENTAL_LABEL = re.compile(r"(?<![а-яё])аренд[аы]\s+бокса(?![а-яё])", re.IGNORECASE)


def _is_self_service_wash(service: Service | None) -> bool:
    if service is None:
        return False
    if getattr(service, "wash_type", "") == "self_service":
        return True
    # Как при назначении мастера, в отчёте учитываем и аренду из категории
    # «Мойка». Почасовой расчёт цены записи по-прежнему зависит от категории.
    return any(_BOX_RENTAL_LABEL.search(label or "") for label in (service.category, service.name))


def _is_detailing_service(service: Service | None) -> bool:

    return (

        service is not None and _service_category_key(service.category) == "детейлинг"

    )





def _resource_group_for_service_category(category: str | None) -> str:

    category_key = _service_category_key(category)

    if category_key == "детейлинг":

        return DETAILING_RESOURCE_GROUP

    return WASH_RESOURCE_GROUP





def _box_by_name(db: Session, box_name: str) -> Box | None:

    return db.scalar(select(Box).where(Box.name == box_name))





def _normalize_service_and_box_resources(db: Session) -> None:

    changed = False

    # Группа ресурсов услуг больше не привязывается к категории принудительно.

    boxes = list(db.scalars(select(Box).order_by(Box.name.asc())))

    if boxes:

        detailing_boxes = [

            box

            for box in boxes

            if _resource_group_key(box.resource_group) == DETAILING_RESOURCE_GROUP

        ]

        if not detailing_boxes:

            for i in range(len(DETAILING_BOX_NAMES)):

                target_box = Box(

                    id=f"box-detailing-{i + 1}",

                    name=DETAILING_BOX_NAMES[i],

                    resource_group=DETAILING_RESOURCE_GROUP,

                    price_per_hour=700,

                    active=True,

                    description="Отдельное помещение для детейлинга",

                )

                db.add(target_box)

                boxes.append(target_box)

            changed = True

        else:

            for index, box in enumerate(detailing_boxes):

                if (

                    index < len(DETAILING_BOX_NAMES)

                    and box.name != DETAILING_BOX_NAMES[index]

                ):

                    box.name = DETAILING_BOX_NAMES[index]

                    changed = True

                if not _normalized_text(box.description):

                    box.description = "Отдельное помещение для детейлинга"

                    changed = True

                if not box.active:

                    box.active = True

                    changed = True

            while len(detailing_boxes) < len(DETAILING_BOX_NAMES):

                target_box = Box(

                    id=f"box-detailing-{len(detailing_boxes) + 1}",

                    name=DETAILING_BOX_NAMES[len(detailing_boxes)],

                    resource_group=DETAILING_RESOURCE_GROUP,

                    price_per_hour=700,

                    active=True,

                    description="Отдельное помещение для детейлинга",

                )

                db.add(target_box)

                boxes.append(target_box)

                detailing_boxes.append(target_box)

                changed = True

            for index, box in enumerate(detailing_boxes):

                if index >= len(DETAILING_BOX_NAMES) and box.active:

                    box.active = False

                    changed = True



        wash_boxes = [

            box

            for box in boxes

            if _resource_group_key(box.resource_group) != DETAILING_RESOURCE_GROUP

        ]

        while len(wash_boxes) < len(WASH_BOX_NAMES):

            next_index = len(wash_boxes)

            next_box = Box(

                id=f"box-wash-{next_index + 1}",

                name=WASH_BOX_NAMES[next_index],

                resource_group=WASH_RESOURCE_GROUP,

                price_per_hour=500,

                active=True,

                description="Моечный бокс",

            )

            db.add(next_box)

            boxes.append(next_box)

            wash_boxes.append(next_box)

            changed = True



        for index, box in enumerate(wash_boxes):

            if index < len(WASH_BOX_NAMES) and box.name != WASH_BOX_NAMES[index]:

                box.name = WASH_BOX_NAMES[index]

                changed = True

            if index >= len(WASH_BOX_NAMES) and box.active:

                box.active = False

                changed = True



        for index, box in enumerate(boxes):

            expected_group = (

                DETAILING_RESOURCE_GROUP

                if _resource_group_key(box.resource_group) == DETAILING_RESOURCE_GROUP

                else WASH_RESOURCE_GROUP

            )

            if _resource_group_key(box.resource_group) != expected_group:

                box.resource_group = expected_group

                changed = True

            if expected_group == WASH_RESOURCE_GROUP and not _normalized_text(box.name):

                box.name = (

                    WASH_BOX_NAMES[index]

                    if index < len(WASH_BOX_NAMES)

                    else f"Бокс {index + 1}"

                )

                changed = True



    if changed:

        db.flush()





def _hourly_rate(box: Box | None, fallback_price: int) -> int:
    if box is not None and box.price_per_hour > 0:
        return box.price_per_hour
    return max(0, fallback_price)


def _box_hourly_price(db: Session, box_name: str, fallback_price: int) -> int:
    return _hourly_rate(_box_by_name(db, box_name), fallback_price)





def _payment_type_label(payment_type: str) -> str:

    return {

        "cash": "Наличные",

        "transfer": "Перевод",

        "invoice": "По счёту",

        "credit": "В долг (депозит)",

    }.get(payment_type, payment_type)





def _booking_payment_label(booking: Booking) -> str:

    if not booking.payment_settled:

        return "Не оплачено"

    return _payment_type_label(booking.payment_type)





def _notify_owners(db: Session, text: str) -> None:

    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="owner",

            recipient_id=None,

            message=text,

            read=False,

            created_at=_now(),

        )

    )

    owners = db.scalars(

        select(StaffUser).where(StaffUser.role == "owner", StaffUser.active.is_(True))

    ).all()

    for owner in owners:

        tg_notify(db, owner.telegram_chat_id, text)





def _booking_receipt_text(booking: Booking, *, worker_name: str | None = None) -> str:

    worker_line = f"\nМастер: {worker_name}" if worker_name else ""

    add_block = _additional_services_block(booking)

    return (

        "Чек по записи\n"

        f"Клиент: {booking.client_name}\n"

        f"Услуга: {booking.service}{add_block}\n"

        f"Дата: {booking.date} {booking.time}\n"

        f"Бокс: {booking.box}\n"

        f"Сумма: {booking.price:,} ₽\n".replace(",", " ")

        + f"Оплата: {_booking_payment_label(booking)}\n"

        + (f"Завершение: {_format_moscow_dt(booking.completed_at)}\n" if booking.completed_at else "")

        + worker_line

    )





def _notify_booking_completion_receipt(

    db: Session, booking: Booking, *, worker_name: str | None = None

) -> None:

    message = _booking_receipt_text(booking, worker_name=worker_name)

    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="admin",

            recipient_id=None,

            message=message,

            read=False,

            created_at=_now(),

        )

    )

    if booking.client_id:

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="client",

                recipient_id=booking.client_id,

                message=message,

                read=False,

                created_at=_now(),

            )

        )

        client = db.get(Client, booking.client_id)

        if client is not None:

            tg_notify(db, client.telegram_id, message)

    _notify_owners(db, message)

    admins = db.scalars(

        select(StaffUser).where(StaffUser.role == "admin", StaffUser.active.is_(True))

    ).all()

    for admin in admins:

        tg_notify(db, admin.telegram_chat_id, message)





def _notify_owner_about_worker_booking_event(

    db: Session, booking: Booking, *, worker_name: str, event_label: str

) -> None:

    event_time = (
        f"\nНачало: {_format_moscow_dt(booking.started_at)}"
        if event_label == "начал" and booking.started_at
        else f"\nЗавершение: {_format_moscow_dt(booking.completed_at)}"
        if event_label == "завершил" and booking.completed_at
        else ""
    )

    add_block = _additional_services_block(booking)

    _notify_owners(

        db,

        (

            f"Мастер {event_label} работу по записи\n"

            f"Мастер: {worker_name}\n"

            f"Клиент: {booking.client_name}\n"

            f"Услуга: {booking.service}{add_block}\n"

            f"Дата: {_booking_datetime_label(booking.date, booking.time)}\n"

            f"Бокс: {booking.box}"

            f"{event_time}"
        ),

    )





def _notify_workers_about_assignment(

    db: Session, booking: Booking, worker_ids: set[str]

) -> None:

    if not worker_ids:

        return

    workers = db.scalars(select(StaffUser).where(StaffUser.id.in_(worker_ids))).all()

    for worker in workers:

        worker_link = next(

            (link for link in booking.worker_links if link.worker_id == worker.id), None

        )

        percent_label = (

            f"{worker_link.percent}%" if worker_link is not None else "не указан"

        )

        car_part = ""

        if booking.car:

            car_part = f"\nАвто: {booking.car}"

            if booking.plate:

                car_part += f" ({booking.plate})"

        add_block = _additional_services_block(booking)

        text = (

            "Вам назначена запись\n"

            f"Клиент: {booking.client_name}\n"

            f"Услуга: {booking.service}{add_block}\n"

            f"Дата: {booking.date} {booking.time}\n"

            f"Бокс: {booking.box}\n"

            f"Процент: {percent_label}"

        )

        if car_part:

            text += car_part

        if booking.notes:

            text += f"\nПримечание администратора: {booking.notes}"

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="worker",

                recipient_id=worker.id,

                message=text,

                read=False,

                created_at=_now(),

            )

        )

        tg_notify(db, worker.telegram_chat_id, text)





def _notify_workers_about_additional_service(

    db: Session, booking: Booking, asvc: BookingAdditionalService

) -> None:

    if getattr(asvc, "is_outsource", False):

        return

    worker_ids = {link.worker_id for link in asvc.worker_links}

    if not worker_ids:

        return

    workers = db.scalars(select(StaffUser).where(StaffUser.id.in_(worker_ids))).all()

    for worker in workers:

        link = next(

            (item for item in asvc.worker_links if item.worker_id == worker.id), None

        )

        pay_label = "не указана"

        if link is not None:

            if (link.pay_type or "percent") == "fixed":

                pay_label = (

                    f"фикс {link.fixed_amount} ₽"

                    if link.fixed_amount is not None

                    else "фикс"

                )

            else:

                pay_label = f"{link.percent:g}%"

        car_part = ""

        if booking.car:

            car_part = f"\nАвто: {booking.car}"

            if booking.plate:

                car_part += f" ({booking.plate})"

        text = (

            "Вам назначена доп. услуга\n"

            f"Клиент: {booking.client_name}\n"

            f"Доп. услуга: {asvc.name}\n"

            f"Дата: {booking.date} {booking.time}\n"

            f"Бокс: {booking.box}\n"

            f"Оплата: {pay_label}"

        )

        if car_part:

            text += car_part

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="worker",

                recipient_id=worker.id,

                message=text,

                read=False,

                created_at=_now(),

            )

        )

        tg_notify(db, worker.telegram_chat_id, text)





def _notify_workers_about_note(

    db: Session, booking: Booking, worker_ids: set[str]

) -> None:

    note = (booking.notes or "").strip()

    if not worker_ids or not note:

        return

    workers = db.scalars(select(StaffUser).where(StaffUser.id.in_(worker_ids))).all()

    for worker in workers:

        car_part = ""

        if booking.car:

            car_part = f"\nАвто: {booking.car}"

            if booking.plate:

                car_part += f" ({booking.plate})"

        add_block = _additional_services_block(booking)

        text = (

            "Администратор обновил примечание к вашей записи\n"

            f"Клиент: {booking.client_name}\n"

            f"Услуга: {booking.service}{add_block}\n"

            f"Дата: {booking.date} {booking.time}"

        )

        if car_part:

            text += car_part

        text += f"\nПримечание: {note}"

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="worker",

                recipient_id=worker.id,

                message=text,

                read=False,

                created_at=_now(),

            )

        )

        _send_telegram_safe(worker.telegram_chat_id, text)





def _notify_workers_about_reschedule(

    db: Session,

    booking: Booking,

    worker_ids: set[str],

    previous_date: str,

    previous_time: str,

    previous_box: str,

) -> None:

    if not worker_ids:

        return

    workers = db.scalars(select(StaffUser).where(StaffUser.id.in_(worker_ids))).all()

    old_slot = (

        f"{_booking_datetime_label(previous_date, previous_time)} · {previous_box}"

    )

    new_slot = f"{_booking_datetime_label(booking.date, booking.time)} · {booking.box}"

    for worker in workers:

        car_part = ""

        if booking.car:

            car_part = f"\nАвто: {booking.car}"

            if booking.plate:

                car_part += f" ({booking.plate})"

        add_block = _additional_services_block(booking)

        text = (

            "Администратор перенёс вашу запись\n"

            f"Клиент: {booking.client_name}\n"

            f"Услуга: {booking.service}{add_block}"

        )

        if car_part:

            text += car_part

        text += f"\nБыло: {old_slot}\nСтало: {new_slot}"

        if booking.notes:

            text += f"\nПримечание администратора: {booking.notes}"

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="worker",

                recipient_id=worker.id,

                message=text,

                read=False,

                created_at=_now(),

            )

        )

        tg_notify(db, worker.telegram_chat_id, text)





def _payroll_entry_label(kind: str) -> str:

    return {

        "bonus": "премия",

        "advance": "аванс",

        "deduction": "списание",

        "fine": "штраф",

        "payout": "выплата",

        "adjustment": "корректировка",

    }.get(kind, "операция")





def _notify_worker_about_payroll_entry(

    db: Session,

    worker: StaffUser,

    *,

    actor_role: str,

    actor_id: str,

    kind: str,

    amount: int | Decimal,

    note: str,

) -> None:

    actor = (

        db.get(StaffUser, actor_id)

        if actor_role in {"owner", "admin", "worker", "accountant"}

        else None

    )

    actor_name = actor.name if actor is not None else "CRM"

    action_label = _payroll_entry_label(kind)

    note_suffix = f"\nПримечание: {note}" if note else ""

    message = (

        f"Изменение по зарплате\n"

        f"Операция: {action_label}\n"

        f"Сумма: {amount} ₽\n"

        f"Кто внёс: {actor_name}{note_suffix}"

    )

    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="worker",

            recipient_id=worker.id,

            message=message,

            read=False,

            created_at=_now(),

        )

    )

    _send_telegram_safe(worker.telegram_chat_id, message)


@app.patch("/api/clients/me", response_model=ClientProfilePayload)
def update_client_me(
    payload: ClientProfileInput,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ClientProfilePayload:
    _ensure_staff_role(session_data, {"client"})

    client = db.get(Client, session_data["actorId"])
    if client is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")

    if payload.name is not None:
        client.name = payload.name
    if payload.phone is not None:
        new_phone = payload.phone.strip()

        def _safe_digits(value: str) -> str:
            try:
                return normalize_phone_digits(value)
            except ValueError:
                return ""

        current_digits = _safe_digits(client.phone or "")
        new_digits = _safe_digits(new_phone)
        if new_phone and new_digits and new_digits != current_digits:
            # Нельзя забрать телефон другого клиента (409,
            # test_client_profile_cannot_take_phone_of_another_client)
            for other in db.scalars(
                select(Client).where(
                    Client.id != client.id,
                    Client.deleted_at.is_(None),
                )
            ):
                if other.phone and _safe_digits(other.phone) == new_digits:
                    raise HTTPException(
                        status_code=status.HTTP_409_CONFLICT,
                        detail="Этот телефон уже привязан к другому клиенту",
                    )
        client.phone = payload.phone

    if payload.vehicles is not None:
        _save_client_vehicles(db, client.id, payload.vehicles)

        vehicles = _client_vehicles_payload(client, _client_vehicles_map(db))
        if vehicles:
            client.car = vehicles[0].car
            client.plate = vehicles[0].plate
            client.plate_type = vehicles[0].plateType or "russian"
        else:
            client.car = payload.car or ""
            client.plate = payload.plate or ""
            client.plate_type = payload.plateType or "russian"
    else:
        if payload.car is not None:
            client.car = payload.car
        if payload.plate is not None:
            client.plate = payload.plate
        if payload.plateType is not None:
            client.plate_type = payload.plateType

    client.updated_at = _now()
    change_archive(db, client, False, "profile", session_data)
    db.commit()
    db.refresh(client)

    vehicles = _client_vehicles_payload(client, _client_vehicles_map(db))
    phone_verified = _client_phone_is_verified(db, client.telegram_id, client.phone)
    return ClientProfilePayload(
        name=client.name,
        phone=client.phone,
        car=client.car or "",
        plate=client.plate or "",
        plateType=client.plate_type or "russian",
        vehicles=vehicles,
        registered=client.registered,
        phoneVerified=phone_verified,
    )



@app.patch("/api/clients/{client_id}/archive", response_model=ClientSummaryPayload)
def archive_client(
    client_id: str,
    payload: ClientArchiveRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ClientSummaryPayload:
    _ensure_staff_role(session_data, {"admin", "owner"})
    _lock_money_record(db, Client, client_id)
    client = db.get(Client, client_id, populate_existing=True)
    if client is None or client.deleted_at is not None:
        raise HTTPException(404, "Клиент не найден")
    change_archive(db, client, payload.archived, "directory", session_data)
    db.commit()
    db.refresh(client)
    return _client_summary_payload(client, _client_vehicles_map(db))


@app.delete("/api/clients/{client_id}", response_model=GenericMessage)
def delete_client(
    client_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    """Физическое удаление разрешено только для профиля без истории."""
    _ensure_staff_role(session_data, {"admin", "owner"})
    protect_clients(db, [client_id])
    client = db.get(Client, client_id, populate_existing=True)
    if client is None or client.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    db.execute(sa_delete(Notification).where(
        Notification.recipient_id == client_id, Notification.recipient_role == "client"
    ))
    log_action(db, action="client.delete", session_data=session_data, object_type="client", object_id=client_id)
    db.execute(sa_delete(Client).where(Client.id == client_id))
    db.commit()
    return GenericMessage(message="Клиент удалён")


@app.patch("/api/clients/{client_id}/card", response_model=ClientSummaryPayload)

def update_client_card(

    client_id: str,
    payload: ClientCardUpdateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),

) -> ClientSummaryPayload:

    _ensure_staff_role(session_data, {"owner", "admin"})

    client = db.get(Client, client_id)

    if client is None:

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Client not found")

    if payload.name is not None:

        client.name = payload.name

    if payload.phone is not None:

        client.phone = payload.phone

    if payload.car is not None:

        client.car = payload.car

    if payload.plate is not None:

        client.plate = payload.plate

    if payload.plateType is not None:

        client.plate_type = payload.plateType

    if payload.notes is not None:

        client.notes = payload.notes

    if payload.debtBalance is not None:

        client.debt_balance = payload.debtBalance

    if payload.adminRating is not None:

        client.admin_rating = payload.adminRating

    if payload.adminNote is not None:

        client.admin_note = payload.adminNote

    if payload.referralSource is not None:

        client.referral_source = payload.referralSource

    if payload.depositActive is not None:

        client.deposit_active = payload.depositActive

    if payload.depositMonthly is not None:

        client.deposit_monthly = payload.depositMonthly

    if payload.depositStartMonth is not None:

        client.deposit_start_month = payload.depositStartMonth

    if payload.vehicles is not None:

        _save_client_vehicles(db, client_id, payload.vehicles)

        vehicles = _client_vehicles_payload(client, _client_vehicles_map(db))

        if vehicles:

            client.car = vehicles[0].car

            client.plate = vehicles[0].plate

            client.plate_type = vehicles[0].plateType or "russian"

        else:

            client.car = ""

            client.plate = ""

    client.updated_at = _now()

    db.commit()

    db.refresh(client)

    return _client_summary_payload(client, _client_vehicles_map(db))


@app.post("/api/clients", response_model=ClientSummaryPayload, status_code=status.HTTP_200_OK)

def create_client(

    payload: ClientCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ClientSummaryPayload:

    _ensure_staff_role(session_data, {"owner", "admin"})

    existing = _client_by_phone(db, payload.phone)

    if existing is not None:
        if existing.archived_at:
            _lock_money_record(db, Client, existing.id)
            db.refresh(existing)
            if (
                unique_phone_match(db, payload.phone) is existing
                and change_archive(db, existing, False, "new_client", session_data)
            ):
                db.commit()
                return _client_summary_payload(existing, _client_vehicles_map(db))

        raise HTTPException(

            status_code=status.HTTP_409_CONFLICT,

            detail="Клиент с таким номером телефона уже существует",

        )

    client = Client(

        id=f"c-{uuid4()}",

        name=payload.name,

        phone=payload.phone,

        car=payload.car,

        plate=payload.plate,

        plate_type=payload.plateType,

        notes=payload.notes,

        referral_source=payload.referralSource,

        registered=True,

    )

    db.add(client)

    db.commit()

    db.refresh(client)

    return _client_summary_payload(client, _client_vehicles_map(db))

@app.get("/api/health", response_model=GenericMessage)


def health(response: Response) -> GenericMessage:
    if not settings.allow_insecure_client_auth:
        response.headers["X-Atmosfera-Ready"] = "crm"
    return GenericMessage(message="ok")


def _debug_owner_session(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> dict:
    """Авторизация владельца для debug-эндпоинтов — только заголовок.

    P2-18: initData из query string больше не принимается: токен уходил в
    access-логи прокси и сервера (и в историю браузера) в открытом виде.
    """
    token = authorization
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing authorization"
        )
    session_data = _resolve_user_from_init_data(token, db)
    if session_data is None or session_data.get("role") != "owner":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return session_data




# ── T7: эндпоинты переехали в app/routers/debug.py (контракты те же) ──





_content_cache: dict[str, Any] = {"data": None, "ts": 0.0}





def _default_content() -> ContentPayload:

    return ContentPayload(

        hero=ContentHeroPayload(),

        about=ContentAboutPayload(

            text=(

                "<b>\u2728 \u041e \u0441\u0442\u0443\u0434\u0438\u0438 ATMOSFERA</b>\n\n"

                "\u041c\u044b \u2014 \u043f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u044b\u0439 \u0434\u0435\u0442\u0435\u0439\u043b\u0438\u043d\u0433-\u0446\u0435\u043d\u0442\u0440 \u0432 \u041a\u0430\u0437\u0430\u043d\u0438.\n\n"

                "<b>\u041d\u0430\u0448\u0438 \u043f\u0440\u0435\u0438\u043c\u0443\u0449\u0435\u0441\u0442\u0432\u0430:</b>\n"

                "\U0001f6e0 \u041f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u0430\u044f \u043c\u043e\u0439\u043a\u0430 \u0438 \u0434\u0435\u0442\u0435\u0439\u043b\u0438\u043d\u0433\n"

                "\U0001f9fc \u0411\u0435\u0440\u0435\u0436\u043d\u044b\u0439 \u0443\u0445\u043e\u0434\n"

                "\U0001f4c5 \u0423\u0434\u043e\u0431\u043d\u043e\u0435 \u043e\u043d\u043b\u0430\u0439\u043d-\u0431\u0440\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435\n"

                "\U0001f468\u200d\U0001f52c \u041e\u043f\u044b\u0442\u043d\u044b\u0435 \u043c\u0430\u0441\u0442\u0435\u0440\u0430\n"

                "\u2b50 \u0418\u043d\u0434\u0438\u0432\u0438\u0434\u0443\u0430\u043b\u044c\u043d\u044b\u0439 \u043f\u043e\u0434\u0445\u043e\u0434"

            ),

            features=[

                "\u041f\u0440\u043e\u0444\u0435\u0441\u0441\u0438\u043e\u043d\u0430\u043b\u044c\u043d\u0430\u044f \u043c\u043e\u0439\u043a\u0430",

                "\u0414\u0435\u0442\u0435\u0439\u043b\u0438\u043d\u0433",

                "\u041e\u043d\u043b\u0430\u0439\u043d-\u0431\u0440\u043e\u043d\u0438\u0440\u043e\u0432\u0430\u043d\u0438\u0435",

            ],

        ),

        services=[

            ContentServicePayload(

                title="\u042d\u043a\u0441\u043f\u0440\u0435\u0441\u0441-\u043c\u043e\u0439\u043a\u0430",

                subtitle="\u0411\u044b\u0441\u0442\u0440\u043e \u0438 \u043a\u0430\u0447\u0435\u0441\u0442\u0432\u0435\u043d\u043d\u043e",

                description="\u041c\u043e\u0439\u043a\u0430 \u043a\u0443\u0437\u043e\u0432\u0430 \u0437\u0430 15 \u043c\u0438\u043d\u0443\u0442",

                price="\u041e\u0442 500 \u20bd",

                features=["\u041f\u0435\u043d\u0430", "\u041c\u043e\u0439\u043a\u0430", "\u0421\u0443\u0448\u043a\u0430"],

            ),

            ContentServicePayload(

                title="\u0425\u0438\u043c\u0447\u0438\u0441\u0442\u043a\u0430 \u0441\u0430\u043b\u043e\u043d\u0430",

                subtitle="\u0413\u043b\u0443\u0431\u043e\u043a\u0430\u044f \u043e\u0447\u0438\u0441\u0442\u043a\u0430",

                description="\u041f\u043e\u043b\u043d\u0430\u044f \u0445\u0438\u043c\u0447\u0438\u0441\u0442\u043a\u0430 \u0441\u0430\u043b\u043e\u043d\u0430",

                price="\u041e\u0442 3000 \u20bd",

                features=["\u041f\u044b\u043b\u0435\u0441\u043e\u0441", "\u041f\u0430\u0440", "\u041a\u043e\u0436\u0430"],

            ),

        ],

        works=[],

    )





def _normalize_legacy_content(value: dict) -> dict:
    """Показываем старый заголовок в новом формате без записи в настройки."""
    hero = value.get("hero")
    if not isinstance(hero, dict):
        return value
    title_val = hero.get("title")
    if not isinstance(title_val, str):
        return value
    highlight = hero.get("titleHighlight") or ""
    if not isinstance(highlight, str):
        return value
    before, after = "", ""
    if highlight and highlight in title_val:
        idx = title_val.index(highlight)
        before, after = title_val[:idx], title_val[idx + len(highlight):]
    else:
        before = title_val
    normalized = dict(hero)
    normalized["title"] = {"before": before, "highlight": highlight, "after": after}
    normalized.pop("titleHighlight", None)
    return {**value, "hero": normalized}


def _get_content(db: Session) -> ContentPayload:
    row = db.get(AppSetting, "content")
    if row is None or not isinstance(row.value, dict):
        return _default_content()
    try:
        return ContentPayload.model_validate(_normalize_legacy_content(row.value))
    except ValidationError:
        # Даже если часть старого формата не распознана, публичный GET
        # не должен заменить исходные настройки и ссылки на файлы шаблоном.
        return _default_content()


@app.get("/api/content", response_model=ContentPayload)

def get_public_content(

    db: Session = Depends(get_db),

) -> ContentPayload:

    return _get_content(db)





@app.put("/api/content", response_model=ContentPayload)

def save_content(

    payload: ContentPayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ContentPayload:

    _ensure_staff_role(session_data, {"admin", "owner"})

    dumped = payload.model_dump()

    logger.info("Saving content: about.image=%s hero.backgroundImage=%s",

                dumped.get("about", {}).get("image"),

                dumped.get("hero", {}).get("backgroundImage"))

    _upsert_setting(db, "content", dumped)

    db.commit()

    logger.info("Content saved successfully")

    return payload





ALLOWED_UPLOAD_TYPES = {
    ".jpg": ("jpeg", "image/jpeg"),
    ".jpeg": ("jpeg", "image/jpeg"),
    ".png": ("png", "image/png"),
    ".gif": ("gif", "image/gif"),
    ".webp": ("webp", "image/webp"),
}
UPLOAD_CHUNK_SIZE = 64 * 1024


def _detected_image_format(header: bytes) -> str | None:
    if header.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if header.startswith((b"GIF87a", b"GIF89a")):
        return "gif"
    if len(header) >= 12 and header[:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "webp"
    return None


def _upload_headers(filename: str) -> dict[str, str]:
    # P2: filename отражается в заголовке — режем кавычки/CRLF, иначе header injection.
    # Имена генерируются как uuid4hex+ext, но защита в глубину обязательна.
    safe = re.sub(r'[^A-Za-z0-9._-]', '_', filename)[:64] or "file"
    return {
        "Cache-Control": "public, max-age=31536000, immutable",
        "Content-Disposition": f'inline; filename="{safe}"',
        "X-Content-Type-Options": "nosniff",
    }


@app.post("/api/upload")
async def upload_file(
    file: UploadFile,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    if not getattr(settings, "uploads_enabled", True):
        raise HTTPException(status_code=503, detail="Uploads require persistent external storage")
    _ensure_staff_role(session_data, {"admin", "owner"})
    ext = Path(file.filename or "").suffix.lower()
    expected = ALLOWED_UPLOAD_TYPES.get(ext)
    if expected is None:
        raise HTTPException(status_code=400, detail=f"Недопустимый формат файла: {ext}")

    unique_name = f"{uuid4().hex}{ext}"
    dest = UPLOAD_DIR / unique_name
    temp_path = UPLOAD_DIR / f".{unique_name}.tmp"
    total = 0
    header = bytearray()
    try:
        with temp_path.open("xb") as output:
            while chunk := await file.read(UPLOAD_CHUNK_SIZE):
                total += len(chunk)
                if total > settings.upload_max_bytes:
                    raise HTTPException(status_code=413, detail="Файл слишком большой")
                if len(header) < 16:
                    header.extend(chunk[: 16 - len(header)])
                output.write(chunk)
            output.flush()
            os.fsync(output.fileno())
        if not total or _detected_image_format(bytes(header)) != expected[0]:
            raise HTTPException(status_code=400, detail="Содержимое файла не соответствует формату")
        os.replace(temp_path, dest)
        db.add(
            UploadedFile(
                id=Path(unique_name).stem,
                filename=file.filename or unique_name,
                mime_type=expected[1],
                data=b"",
            )
        )
        db.commit()
    except Exception:
        temp_path.unlink(missing_ok=True)
        dest.unlink(missing_ok=True)
        db.rollback()
        raise
    finally:
        await file.close()
    return {"url": f"/api/uploads/{unique_name}"}


@app.get("/api/uploads/{filename}")
async def serve_upload(filename: str, db: Session = Depends(get_db)) -> Response:
    if "/" in filename or "\\" in filename or Path(filename).name != filename:
        raise HTTPException(status_code=400, detail="Invalid filename")
    ext = Path(filename).suffix.lower()
    allowed = ALLOWED_UPLOAD_TYPES.get(ext)
    if allowed is None:
        raise HTTPException(status_code=404, detail="File not found")
    headers = _upload_headers(filename)
    dest = UPLOAD_DIR / filename
    if dest.is_file():
        return FileResponse(dest, media_type=allowed[1], headers=headers)
    record = db.get(UploadedFile, Path(filename).stem)
    if record is not None and record.data:
        return Response(content=record.data, media_type=allowed[1], headers=headers)
    raise HTTPException(status_code=404, detail="File not found")





@app.post("/api/contact", response_model=ContactReceipt)
def submit_contact(
    payload: ContactPayload,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
) -> ContactReceipt:
    _check_rate_limit(_request_ip(request))
    prefs = _setting(db, "owner_notification_settings", {})
    recipients = _all_owner_telegram_recipients(db) if prefs.get("telegramBot", True) else []
    receipt, jobs = save_contact(db, payload, [row.telegram_chat_id for row in recipients])
    if jobs:
        wake_after_write()
    if jobs and settings.telegram_bot_token:
        background_tasks.add_task(_deliver_booking_messages, jobs)
    return receipt


@app.get("/api/owner/contact-requests", response_model=ContactPage)
def get_contact_requests(
    before: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ContactPage:
    _ensure_staff_role(session_data, {"owner"})
    return contact_page(db, before)


@app.post(settings.telegram_webhook_path, response_model=GenericMessage)

def handle_telegram_webhook(

    payload: dict[str, Any],

    telegram_secret: str | None = Header(

        default=None, alias="X-Telegram-Bot-Api-Secret-Token"

    ),

) -> GenericMessage:

    if not settings.telegram_bot_token:

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Telegram bot is not configured",

        )

    expected_secret = telegram_webhook_secret()

    if not secure_equals(telegram_secret, expected_secret):

        raise HTTPException(

            status_code=status.HTTP_401_UNAUTHORIZED,

            detail="Invalid Telegram webhook secret",

        )

    if type(payload.get("update_id")) is not int:
        raise HTTPException(422, "Ожидается числовой update_id")
    from .polling import process_once

    ensure_database_ready()
    bot_id = settings.telegram_bot_token.partition(":")[0]
    # Подтверждаем только сохранённое событие. Ошибка записи в БД должна
    # вернуть Telegram неуспешный ответ, чтобы он повторил запрос.
    if not process_once(bot_id, payload, process_telegram_update):
        wake_after_write()

    return GenericMessage(message="ok")





@app.post("/api/telegram/webhook/sync", response_model=GenericMessage)

def resync_telegram_webhook(

    session_data: dict = Depends(_require_session),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})

    if settings.telegram_delivery_mode != "webhook":

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Telegram delivery mode is not webhook",

        )

    if not settings.telegram_bot_token or not settings.webapp_url:

        raise HTTPException(

            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,

            detail="Configure TELEGRAM_BOT_TOKEN and WEBAPP_URL before syncing webhook",

        )

    username = sync_telegram_webhook(drop_pending_updates=False)

    return GenericMessage(message=f"Telegram webhook синхронизирован для @{username}")





# ── Stock Categories helpers (unlimited nesting) ──
def _stock_category_descendant_ids(db: Session, root_id: str) -> set[str]:
    """Собрать все id потомков категории root_id (BFS, безлимитная глубина)."""
    descendants: set[str] = set()
    queue: list[str] = [root_id]
    visited: set[str] = set()
    while queue:
        current = queue.pop(0)
        if current in visited:
            continue
        visited.add(current)
        children = db.scalars(select(StockCategory.id).where(StockCategory.parent_id == current)).all()
        for child_id in children:
            if child_id not in descendants:
                descendants.add(child_id)
                queue.append(child_id)
    return descendants


def _normalize_parent_id(value: str | None) -> str | None:
    if value is None or (isinstance(value, str) and value.strip() == ""):
        return None
    return value


def _validate_stock_category_parent(db: Session, category_id: str | None, new_parent_id: str | None) -> None:
    new_parent_id = _normalize_parent_id(new_parent_id)
    if new_parent_id is None:
        return
    if category_id is not None and new_parent_id == category_id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Категория не может быть родителем самой себя")
    parent = db.get(StockCategory, new_parent_id)
    if parent is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Родительская категория не найдена")
    if category_id is not None:
        # запрет цикла: новый родитель не должен быть потомком текущей категории
        descendants = _stock_category_descendant_ids(db, category_id)
        if new_parent_id in descendants:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Нельзя переместить категорию в собственного потомка (цикл)")


# ── Stock Categories CRUD ──


@app.get("/api/stock-categories", response_model=list[StockCategoryPayload])
def list_stock_categories(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[StockCategoryPayload]:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant", "worker"})
    categories = db.scalars(select(StockCategory).order_by(StockCategory.name)).all()
    return [
        StockCategoryPayload(id=cat.id, name=cat.name, parentId=cat.parent_id)
        for cat in categories
    ]


@app.post("/api/stock-categories", response_model=StockCategoryPayload)
def create_stock_category(
    payload: StockCategoryCreateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> StockCategoryPayload:
    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})
    name = (payload.name or "").strip()
    if not name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Название категории не может быть пустым")
    if len(name) > 120:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Название категории слишком длинное (макс. 120)")
    normalized_parent = _normalize_parent_id(payload.parentId)
    _validate_stock_category_parent(db, None, normalized_parent)
    cat = StockCategory(
        id=f"sc-{uuid4()}",
        name=name,
        parent_id=normalized_parent,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return StockCategoryPayload(id=cat.id, name=cat.name, parentId=cat.parent_id)


@app.patch("/api/stock-categories/{category_id}", response_model=StockCategoryPayload)
def update_stock_category(
    category_id: str,
    payload: StockCategoryUpdateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> StockCategoryPayload:
    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})
    cat = db.get(StockCategory, category_id)
    if cat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    data = payload.model_dump(exclude_unset=True)
    if "name" in data:
        name = (data["name"] or "").strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Название категории не может быть пустым")
        if len(name) > 120:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Название категории слишком длинное (макс. 120)")
        cat.name = name
        db.execute(sa_update(StockItem).where(StockItem.category_id == cat.id).values(category=name))
    if "parentId" in data:
        new_parent_id = _normalize_parent_id(data["parentId"])
        _validate_stock_category_parent(db, category_id, new_parent_id)
        cat.parent_id = new_parent_id
    # поддержка snake_case если вдруг прилетит
    if "parent_id" in data and "parentId" not in data:
        new_parent_id = _normalize_parent_id(data["parent_id"])
        _validate_stock_category_parent(db, category_id, new_parent_id)
        cat.parent_id = new_parent_id
    db.commit()
    db.refresh(cat)
    return StockCategoryPayload(id=cat.id, name=cat.name, parentId=cat.parent_id)


@app.delete("/api/stock-categories/{category_id}", response_model=GenericMessage)
def delete_stock_category(
    category_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})
    cat = db.get(StockCategory, category_id)
    if cat is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Category not found")
    # Собрать всё поддерево (категория + все потомки любой глубины) — безлимитное удаление
    all_ids = {category_id} | _stock_category_descendant_ids(db, category_id)
    # Сбросить category_id у всех товаров, которые ссылаются на удаляемые категории
    if all_ids:
        for item in db.scalars(select(StockItem).where(StockItem.category_id.in_(list(all_ids)))).all():
            item.category_id = None
            item.category = ""
        # Удалить категории поддерева (сначала листья, затем корни — bulk delete)
        # Используем ORM удаление по одному для корректного каскада, но достаточно bulk
        for cid in all_ids:
            obj = db.get(StockCategory, cid)
            if obj is not None and obj.id != category_id:
                db.delete(obj)
        name = cat.name
        db.delete(cat)
    else:
        name = cat.name
        db.delete(cat)
    db.commit()
    return GenericMessage(message=f"Категория «{name}» удалена")


# ── Shift Checklists ──


@app.get("/api/bookings/availability", response_model=BookingAvailabilityPayload)

def get_booking_availability(

    date: str,

    duration: int = 30,

    serviceId: str | None = None,

    resourceGroup: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> BookingAvailabilityPayload:

    if session_data["role"] not in {"client", "admin", "owner", "accountant"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    return _booking_slot_availability(

        db,

        date_value=date,

        duration=max(1, duration),

        service_id=serviceId,

        resource_group=resourceGroup,

    )





def _google_sync_booking(db, booking, *, action="upsert") -> None:
    """Best-effort синхронизация записи с Google Calendar.

    No-op, если интеграция не настроена или токены не привязаны. Ошибки
    Google API логируются модулем google_calendar и не ломают бронирование.
    """
    if not is_configured(settings, db):
        return
    sync_booking_to_calendar(db, settings, booking, action=action)
    db.flush()


def _commit_booking(
    db: Session, booking: Booking, background_tasks: BackgroundTasks | None = None, *, action: str = "upsert",
) -> None:
    """Сохраняет запись и очередь вместе. Сетевые вызовы идут только после commit."""
    job = enqueue_google_sync(db, booking.id, action) if settings.outbox_google_enabled else None
    if background_tasks is not None:
        _commit_booking_notifications(db, background_tasks)
    else:
        db.commit()
    _google_after_commit(db, booking, job.id if job else None, action)
    if action != "delete":
        db.refresh(booking)


def _google_after_commit(db: Session, booking: Booking, job_id: str | None, action: str) -> None:
    wake_after_write()
    try:
        if job_id is not None:
            if IS_SERVERLESS:
                # Быстрый запуск забирает то же задание, что и планировщик.
                process_outbox_batch(google_ids=(job_id,), limit=1)
        else:
            _google_sync_booking(db, booking, action=action)
            db.commit()
    except Exception:
        db.rollback()
        logger.exception("Ошибка синхронизации календаря после сохранения записи")


def _google_sync_loop(stop_event=None) -> None:
    """Фоновый цикл обратной синхронизации «Google Calendar -> CRM».

    Запускается daemon-потоком при старте приложения. No-op, если интеграция
    не настроена или токены не привязаны. Ошибки логируются и не роняют цикл.
    stop_event (lifespan shutdown) — кооперативная остановка.
    """
    while stop_event is None or not stop_event.is_set():
        try:
            db = next(get_db())
            try:
                pull_calendar_changes(db, settings)
                db.commit()
            finally:
                db.close()
        except Exception:
            logger.exception("Google Calendar background sync iteration failed")
        if stop_event is not None:
            if stop_event.wait(GOOGLE_SYNC_INTERVAL_SECONDS):
                break
        else:
            time_module.sleep(GOOGLE_SYNC_INTERVAL_SECONDS)


@app.post("/api/bookings/lookup", response_model=BookingPayload)
def lookup_booking_request(
    payload: BookingCreateRequest, session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingPayload:
    """Сверка потерянного ответа. Этот маршрут ничего не создаёт."""
    if session_data["role"] not in {"client", "admin", "owner", "accountant"}:
        raise HTTPException(403, "Нет доступа")
    booking = lookup_saved(db, Booking, payload, session_data)
    return _booking_payload_for_response(db, booking, session_data["role"])


@app.post("/api/bookings", response_model=BookingPayload)

def create_booking(

    payload: BookingCreateRequest,

    background_tasks: BackgroundTasks,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> BookingPayload:

    if session_data["role"] not in {"client", "admin", "owner", "accountant"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")



    service = db.get(Service, payload.serviceId) if payload.serviceId else None

    booking_service = payload.service

    booking_service_id = payload.serviceId

    booking_duration = payload.duration

    booking_price = payload.price

    booking_date = payload.date.strip()

    booking_time = payload.time.strip()

    booking_box: str | None = payload.box.strip()

    op_key, fingerprint = request_identity(payload, session_data)

    if op_key:

        # T3: повтор POST с тем же ключом — replay существующей записи.
        existing_booking = db.scalar(select(Booking).where(Booking.op_key == op_key))

        if existing_booking is not None:
            check_replay(existing_booking, fingerprint)

            return _booking_payload_for_response(db, existing_booking, session_data["role"])

    if session_data["role"] != "client" and payload.status == "completed" and not booking_date:
        raise HTTPException(422, "Для завершённой работы укажите дату. Она нужна для отчёта и зарплаты.")

    is_box_rental = _is_box_rental_service(service)
    service_resource_group = _service_resource_group(service)

    if session_data["role"] == "client":

        client = db.get(Client, session_data["actorId"])

        if client is None:

            raise HTTPException(

                status_code=status.HTTP_404_NOT_FOUND, detail="Client not found"

            )

        # Ограничение на существование/активность услуги снято: клиент может
        # записаться даже если услуги нет в каталоге или она неактивна.

        booking_client_name = client.name

        booking_client_phone = client.phone

        booking_car = payload.car or client.car or ""

        booking_plate = payload.plate or client.plate or ""

        booking_plate_type = payload.plateType or client.plate_type or "russian"

        booking_service = service.name if service is not None else (payload.service or "")

        booking_service_id = service.id if service is not None else (payload.serviceId or "")

        booking_duration = service.duration if service is not None else payload.duration

        # P0-2: цена клиентской записи — только из каталога. Неизвестная услуга
        # (её нет или она неактивна) даёт 0 ₽, цену проставит администратор.
        booking_price = service.price if service is not None else 0
        booking_referral_source = payload.referralSource or ""

        if is_box_rental:

            requested_hours = max(1, (payload.duration + 59) // 60)

            booking_duration = requested_hours * 60

    else:

        normalized_client_name = payload.clientName.strip()

        normalized_client_phone = (

            normalize_phone(payload.clientPhone) if payload.clientPhone.strip() else ""

        )

        client = db.get(Client, payload.clientId) if payload.clientId else None
        if client is not None and client.deleted_at is not None:
            raise HTTPException(409, "Карточка клиента удалена. Обновите список перед записью.")

        phone_client = (
            _client_by_phone(db, normalized_client_phone, selected=client)

            if normalized_client_phone

            else None

        )

        if client is None and phone_client is not None:

            client = phone_client

        if (
            client is not None
            and phone_client is not None
            and phone_client.id != client.id
        ):
            # clientId и телефон принадлежат разным клиентам — молча
            # перезаписывать нельзя (409, conflicting_client_and_phone).
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Указанный телефон принадлежит другому клиенту",
            )

        if client is None:

            client = Client(

                id=payload.clientId or f"c-{uuid4()}",

                name=normalized_client_name,

                phone=normalized_client_phone,

                car=payload.car or "",

                plate=payload.plate or "",

                plate_type=payload.plateType,
                referral_source=payload.referralSource or "",

                registered=True,

            )

            db.add(client)

        else:

            if normalized_client_name:

                client.name = normalized_client_name

            if normalized_client_phone:

                client.phone = normalized_client_phone

            if payload.car:

                client.car = payload.car

            if payload.plate:

                client.plate = payload.plate

                client.plate_type = payload.plateType

            if payload.referralSource:
                client.referral_source = payload.referralSource

            client.registered = True

            client.updated_at = _now()

        db.flush()

        booking_client_name = client.name

        booking_client_phone = client.phone

        booking_car = client.car or ""

        booking_plate = client.plate or ""

        booking_plate_type = client.plate_type or payload.plateType

        booking_referral_source = payload.referralSource if payload.referralSource is not None else (client.referral_source or "")



        if service is not None:

            booking_service = service.name

            booking_service_id = service.id



    booking_workers = (

        []

        if session_data["role"] == "client"

        else _validated_booking_workers(db, payload.workers)

    )

    booking_status = "admin_review" if session_data["role"] == "client" else payload.status



    # Статусы из BOOKING_ACTIVE_STATUSES (включая "scheduled") требуют валидный слот при создании —
    # иначе PATCH /api/bookings/{id} впоследствии не сможет перевести такую запись в другой активный
    # статус (400 «Укажите дату и время записи»). Раньше "scheduled" был исключением из проверки,
    # из-за чего появлялись записи без даты/времени, которые нельзя было редактировать.
    requires_scheduled_slot = _booking_requires_scheduled_slot(booking_status)

    # Клиент всегда выбирает дату/время в интерфейсе — даже для записи «на уточнении»
    # сохраняем проверки слота (не в прошлом, в графике работы, свободный бокс)
    if session_data["role"] == "client":
        requires_scheduled_slot = True

    if requires_scheduled_slot:

        _ensure_booking_datetime_not_in_past(booking_date, booking_time, session_data["role"])

        _ensure_booking_within_schedule(

            db, booking_date, booking_time, booking_duration

        )

    if session_data["role"] == "client" and requires_scheduled_slot:

        available_box = _pick_available_box(

            db,

            booking_id=None,

            date_value=booking_date,

            time_value=booking_time,

            duration=booking_duration,

            resource_group=service_resource_group,

            preferred_box=booking_box or None,

        )

        if available_box is None:

            raise HTTPException(

                status_code=status.HTTP_409_CONFLICT,

                detail="На это время нет свободных мест в нужном помещении",

            )

        booking_box = available_box

        if is_box_rental:

            booking_price = _box_hourly_price(

                db, booking_box, service.price if service is not None else booking_price

            ) * max(1, booking_duration // 60)

    elif booking_box:

        compatible_boxes = _compatible_box_names(db, service_resource_group)

        if compatible_boxes:

            if booking_box not in compatible_boxes:

                booking_box = compatible_boxes[0]

        elif requires_scheduled_slot:

            picked = _pick_available_box(

                db,

                booking_id=None,

                date_value=booking_date,

                time_value=booking_time,

                duration=booking_duration,

                resource_group=service_resource_group,

            )

            if picked is not None:

                booking_box = picked

    elif requires_scheduled_slot and not booking_box:

        booking_box = _pick_available_box(

            db,

            booking_id=None,

            date_value=booking_date,

            time_value=booking_time,

            duration=booking_duration,

            resource_group=service_resource_group,

        )

    _ensure_booking_has_no_conflicts(

        db,

        booking_id=None,

        date_value=booking_date,

        time_value=booking_time,

        duration=booking_duration,

        box=booking_box,

        worker_ids={worker.workerId for worker in booking_workers},

        status_value=booking_status,

    )



    booking = Booking(

        id=f"b-{uuid4()}",

        client_id=client.id,

        client_name=booking_client_name,

        client_phone=booking_client_phone,

        service=booking_service,

        service_id=booking_service_id,

        date=booking_date,

        time=booking_time,

        duration=booking_duration,

        price=booking_price,

        status=booking_status,

        box=booking_box,

        # P0-2: денежные поля клиент не задаёт — иначе одним запросом можно
        # создать запись за 1 ₽ с отметкой «оплачено» и списать склад.
        payment_type="cash" if session_data["role"] == "client" else payload.paymentType,

        payment_settled=False if session_data["role"] == "client" else payload.paymentSettled,

        source="bot" if session_data["role"] == "client" else "manual",

        services=[],

        notes=payload.notes,

        car=booking_car,

        plate=booking_plate,

        plate_type=booking_plate_type,

        referral_source=booking_referral_source,

        is_repeat_visit=payload.isRepeatVisit,

        op_key=op_key, op_fingerprint=fingerprint,

        created_at=_now(),

    )

    # Клиент и мастер аутсорс не задают; поля принимаем только от персонала.
    if payload.isOutsource and session_data["role"] in OUTSOURCE_VISIBLE_ROLES:
        booking.is_outsource = True
        booking.outsource_amount = payload.outsourceAmount
        booking.outsourcer_id = _resolve_outsourcer_id(db, payload.outsourcerId)
        _ensure_main_outsource_fits(booking)

    db.add(booking)

    try:

        db.flush()

    except IntegrityError as exc:

        # T3: гонка мимо app-проверки — replay (свой ключ) или 409 (слот).
        return _resolve_booking_write_conflict(
            db,
            exc,
            op_key=op_key, fingerprint=fingerprint, role=session_data["role"],
            booking_id=booking.id,
            box=booking_box,
            date_value=booking_date,
            time_value=booking_time,
        )

    change_archive(db, client, False, "booking", session_data)
    _sync_booking_workers(db, booking, booking_workers)

    # P0-1/P0-2: материалы — только от персонала. Клиент не задаёт ни объём,
    # ни цену материалов (раньше это обнуляло склад и съедало базу сплита).
    if payload.materials and session_data["role"] != "client":
        _sync_booking_materials(db, booking, payload.materials)

    if session_data["role"] in {"admin", "owner"} and payload.notifyWorkers:

        _notify_workers_about_assignment(

            db, booking, {link.worker_id for link in booking.worker_links}

        )

    if session_data["role"] in {"admin", "owner"}:

        admin_message = f"Новая запись: {booking_client_name} — {_booking_datetime_label(booking_date, booking_time)}"

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="admin",

                recipient_id=None,

                message=admin_message,

                read=False,

                created_at=_now(),

            )

        )

        if session_data["role"] == "owner":
            db.add(Notification(
                id=f"n-{uuid4()}", recipient_role="owner", recipient_id=None,
                message=admin_message, read=False, created_at=_now(),
            ))
        if payload.notifyClient and booking.client_id and booking.status != "completed":
            db.add(Notification(
                id=f"n-{uuid4()}", recipient_role="client", recipient_id=booking.client_id,
                message=f"Создана запись на {booking.service} — {_booking_datetime_label(booking.date, booking.time)}",
                read=False, created_at=_now(),
            ))
        _notify_admins_about_booking(db, booking)
        _notify_owners_about_booking(db, booking)

    if session_data["role"] == "client":

        client_message = f"Заявка на {booking_service} создана на {booking_date} в {booking_time}. Статус: {_booking_status_label(booking_status)}"

        admin_booking_text = _admin_booking_notification_text(

            booking_client_name,

            booking_car,

            booking_plate,

            booking_date,

            booking_time,

        )

        db.add_all(

            [

                Notification(

                    id=f"n-{uuid4()}",

                    recipient_role="client",

                    recipient_id=client.id,

                    message=client_message,

                    read=False,

                    created_at=_now(),

                ),

                Notification(

                    id=f"n-{uuid4()}",

                    recipient_role="admin",

                    recipient_id=None,

                    message=admin_booking_text,

                    read=False,

                    created_at=_now(),

                ),

                Notification(

                    id=f"n-{uuid4()}",

                    recipient_role="owner",

                    recipient_id=None,

                    message=admin_booking_text,

                    read=False,

                    created_at=_now(),

                ),

            ]

        )

        _notify_admins_about_booking(db, booking)

        _notify_owners_about_booking(db, booking)

    _post_booking_money(db, booking)
    _commit_booking(db, booking, background_tasks)

    return _booking_payload_for_response(db, booking, session_data["role"])





def _write_off_booking_materials(db: Session, booking: Booking) -> None:

    if booking.materials_written_off:
        logger.debug(f"[WRITE_OFF] skip booking {booking.id[:8]} — already written off")
        return

    logger.debug(f"[WRITE_OFF] booking {booking.id[:8]} materials_written_off=False, {len(booking.materials)} materials")

    service = db.get(Service, booking.service_id) if booking.service_id else None
    rg = _service_resource_group(service)

    if not booking.materials and service and (service.materials or []):
        for mat in service.materials:
            si = db.get(StockItem, mat.get("stockItemId")) if mat.get("stockItemId") else None
            if not si:
                logger.debug(f"[WRITE_OFF] service material '{mat.get('name')}' stock item NOT FOUND — skipped")
                continue
            booking.materials.append(
                BookingMaterial(
                    id=f"bm-{uuid4()}",
                    stock_item_id=si.id,
                    name=si.name,
                    qty=float(mat.get("qty") or 0),
                    unit=si.unit,
                    unit_price=si.unit_price,
                )
            )
        db.flush()
        logger.debug(f"[WRITE_OFF] auto-filled {len(booking.materials)} materials from service '{service.name}'")

    total_cost = Decimal(0)
    material_details = []

    for bm in booking.materials:
        logger.debug(f"[WRITE_OFF] material '{bm.name}' stock_item_id={bm.stock_item_id} qty={bm.qty} unit_price={bm.unit_price}")
        if bm.stock_item_id:
            stock_item = db.get(StockItem, bm.stock_item_id)
            if stock_item:
                logger.debug(f"[WRITE_OFF] stock '{stock_item.name}' before={stock_item.qty}, deducting {bm.qty}")
                _lock_money_record(db, StockItem, stock_item.id)
                db.refresh(stock_item)
                actual_qty = min(max(0.0, stock_item.qty), bm.qty)
                bm.qty = actual_qty
                if actual_qty <= 0:
                    continue
                stock_item.qty -= actual_qty
                line_total = money(Decimal(str(actual_qty)) * bm.unit_price)
                total_cost += line_total
                material_details.append(f"{bm.name} x{bm.qty} {bm.unit}")
                worker_names = ", ".join(w.worker_name for w in booking.worker_links) if booking.worker_links else None
                db.add(StockWriteOff(
                    id=f"swo-{uuid4()}",
                    stock_item_id=bm.stock_item_id,
                    stock_item_name=bm.name,
                    qty=bm.qty,
                    unit=bm.unit,
                    unit_price=bm.unit_price,
                    total_cost=line_total,
                    source="booking",
                    booking_id=booking.id,
                    booking_service=booking.service,
                    booking_client_name=booking.client_name,
                    booking_date=booking.date,
                    booking_worker_names=worker_names,
                    created_at=_now(),
                ))
            else:
                logger.debug(f"[WRITE_OFF] stock_item {bm.stock_item_id} NOT FOUND")
        else:
            logger.debug(f"[WRITE_OFF] material '{bm.name}' has NO stock_item_id — skipped")

    if total_cost > 0 and material_details:
        db.add(
            Expense(
                id=f"e-{uuid4()}",
                title=f"Списание материалов: {booking.service} ({booking.client_name})",
                amount=total_cost,
                category="Расходные материалы",
                date=booking.date,
                note=", ".join(material_details),
                resource_group=rg,
                booking_id=booking.id,
                created_at=_now(),
            )
        )
        logger.debug(f"[WRITE_OFF] expense created: {total_cost} ₽ ({', '.join(material_details)})")
    else:
        logger.debug(f"[WRITE_OFF] no expense — total_cost={total_cost}")

    booking.materials_written_off = True
    db.flush()
    logger.debug(f"[WRITE_OFF] booking {booking.id[:8]} done, materials_written_off=True")


def _booking_materials_cost(
    db: Session, booking: Booking, service_override: Service | None = None,
    *, catalog: SplitCatalog | None = None,
) -> int:
    """Фактическая стоимость материалов по записи; fallback — материалы услуги со склада."""
    override = (booking.money_split_overrides or {}).get("materialsCost")
    if override is not None:
        return max(0, int(override))
    return _booking_materials_cost_actual(db, booking, service_override, catalog=catalog)


def _booking_materials_cost_actual(
    db: Session, booking: Booking, service_override: Service | None = None,
    *, catalog: SplitCatalog | None = None,
) -> int:
    """Фактическая стоимость материалов по записи; fallback — материалы услуги со склада."""
    materials_cost = 0
    for bm in (booking.materials or []):
        materials_cost += money_int((bm.qty or 0) * float(bm.unit_price or 0))
    if booking.materials:
        return materials_cost
    svc = service_override
    if svc is None and booking.service_id:
        svc = split_service(db, booking.service_id, catalog)
    if svc:
        if booking.materials_written_off and svc.materials:
            return 0
        for mat in (svc.materials or []):
            stock_id = mat.get("stockItemId") if isinstance(mat, dict) else None
            if not isinstance(stock_id, str) or not stock_id:
                continue
            si = catalog.stock.get(stock_id) if catalog is not None else db.get(StockItem, stock_id)
            if si:
                materials_cost += money_int((mat.get("qty") or 0) * float(si.unit_price or 0))
        if materials_cost > 0:
            return materials_cost
        return int(svc.material_consumption or 0)
    return 0


def _asvc_link_earned(asvc_price: int, alink) -> int:
    """Оплата мастеру доп-услуги по одной связке.

    H4: фикс упирается в цену допа — иначе мастер допа получал бы больше
    цены допа, а остаток уходил бы в минус. Процент ограничен схемой (0..100).
    """
    if alink.pay_type == "fixed":
        return max(0, min(int(alink.fixed_amount or 0), max(0, int(asvc_price or 0))))
    return money_int(asvc_price * (alink.percent or 0) / 100)


def _asvc_worker_payments(asvc: BookingAdditionalService) -> list[tuple[AdditionalServiceWorker, int]]:
    if asvc.is_outsource:
        return []
    remaining = max(0, int(asvc.price or 0))
    payments = []
    for link in asvc.worker_links:
        amount = max(0, min(_asvc_link_earned(asvc.price, link), remaining))
        payments.append((link, amount))
        remaining -= amount
    return payments


def _asvc_paid_amount(asvc: BookingAdditionalService) -> int:
    if asvc.is_outsource:
        return int(asvc.outsource_amount or 0)
    return sum(amount for _, amount in _asvc_worker_payments(asvc))


def _ensure_extra_outsource_fits(asvc: BookingAdditionalService) -> None:
    if asvc.is_outsource and (asvc.outsource_amount or 0) > asvc.price:
        raise HTTPException(status_code=400, detail="Сумма аутсорсеру больше цены дополнительной услуги")


def _booking_main_outsource(booking: Booking, main_price: int) -> int:
    """Сколько уходит аутсорсеру с основной услуги: не больше её цены."""
    if not getattr(booking, "is_outsource", False):
        return 0
    return min(max(0, int(booking.outsource_amount or 0)), max(0, int(main_price or 0)))


def _catalog_lines(booking: Booking) -> list[dict]:
    return [item for item in (getattr(booking, "services", None) or [])
            if isinstance(item, dict) and int(item.get("price") or 0) > 0]


def _booking_added_price(booking: Booking) -> int:
    additional = sum(int(a.price or 0) for a in booking.additional_services or [] if a.price_mode != "subtract")
    catalog = sum(int(item["price"]) for item in _catalog_lines(booking))
    return additional + catalog


def _booking_main_price(booking: Booking) -> int:
    return max(0, int(booking.price or 0) - _booking_added_price(booking))


def _booking_main_base(booking: Booking) -> int:
    """Цена основной услуги за вычетом аутсорса."""
    main_price = _booking_main_price(booking)
    return main_price - _booking_main_outsource(booking, main_price)


def _ensure_main_outsource_fits(booking: Booking) -> None:
    """Сумма аутсорса основной услуги: больше нуля и в пределах её цены."""
    if not booking.is_outsource:
        return
    amount = int(booking.outsource_amount or 0)
    if amount <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите сумму аутсорсеру",
        )
    main_price = _booking_main_price(booking)
    if amount > main_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Сумма аутсорсеру {amount} ₽ больше цены услуги {main_price} ₽",
        )


def _resolve_outsourcer_id(
    db: Session, outsourcer_id: str | None, *, current_id: str | None = None
) -> str | None:
    """Проверяет ссылку на исполнителя; уже привязанного отключённого не отвергаем."""
    value = (outsourcer_id or "").strip()
    if not value:
        return None
    if value == current_id:
        return value
    item = db.get(Outsourcer, value)
    if item is None or not item.active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Аутсорсер не найден",
        )
    return value


def _booking_outsource_total(booking: Booking) -> int:
    """Всё, что запись отдаёт аутсорсерам: основная услуга и допы."""
    additional = booking.additional_services or []
    main_price = _booking_main_price(booking)
    return _booking_main_outsource(booking, main_price) + sum(
        int(a.outsource_amount or 0) for a in additional if a.is_outsource
    )


def _outsourcer_name(db: Session, outsourcer_id: str | None) -> str:
    item = db.get(Outsourcer, outsourcer_id) if outsourcer_id else None
    return item.name if item is not None else ""


def _should_persist_owner_shares(split: dict) -> bool:
    """Доли владельцев персистятся только для мойки/детейлинга или кастомных услуг.

    H2: раньше карточка и архив показывали ownersTotalAuto общей услуги без
    кастома как живые деньги, хотя доли никогда не создавались (фантомы).
    Единый гард для _process_owner_profit_share и деталей сплита.
    Строго по настройкам услуги: кастом = любой из master/piggy/owner/порядка.
    Доп-доля владельцев (asvc_owner_extra) тоже требует персиста, иначе
    остаток допа с owner-настройками терялся для general-услуг.
    """
    if split.get("resource_group") in ("detailing", "wash"):
        return True
    if bool(split.get("has_custom")):
        return True
    try:
        if int(split.get("asvc_owner_extra") or 0) > 0:
            return True
    except (TypeError, ValueError):
        pass
    return False


def _booking_money_split(
    db: Session,
    booking: Booking,
    complaints_by_worker: dict[str, list] | None = None,
    *,
    service_override: Service | None = None,
    validate_overrides: bool = False,
    allocate_owner_ids: bool = True,
    catalog: SplitCatalog | None = None,
) -> dict:
    """Единая модель распределения денег по записи.

    Порядок: цена → аутсорс → материалы → мастера → копилка → владельцы.
    Фикс/процент мастера — общая сумма на услугу и делится между мастерами
    пропорционально их процентам из профиля (новичок с меньшим % получает меньше).
    service_override — транзитная услуга для split-preview (без записи в БД).
    """
    if service_override is not None:
        svc = service_override
    else:
        svc = split_service(db, booking.service_id, catalog)

    # Кэш услуг доп. услуг в рамках одного вызова: избегаем N+1 при пакетной
    # обработке завершённых записей на странице зарплат.
    _asvc_svc_cache: dict[str, Service | None] = {}

    def _asvc_service(asvc):
        if asvc.service_id is None:
            return None
        if asvc.service_id not in _asvc_svc_cache:
            _asvc_svc_cache[asvc.service_id] = split_service(db, asvc.service_id, catalog)
        return _asvc_svc_cache[asvc.service_id]

    rg = _service_resource_group(svc)

    main_price = _booking_main_price(booking)
    # Аутсорс основной услуги уходит исполнителю до деления; main_price остаётся валовым.
    main_outsource = _booking_main_outsource(booking, main_price)
    materials_cost = _booking_materials_cost(db, booking, service_override, catalog=catalog)
    net = max(0, main_price - main_outsource - materials_cost)
    # Вычитаемые доп услуги уменьшают базу расчёта зп мастера/копилки/владельцев
    subtract_total = sum(
        asvc.price
        for asvc in (booking.additional_services or [])
        if asvc.price_mode == "subtract"
    )
    split_base = max(0, net - subtract_total)

    master_pay_type = svc.master_pay_type if svc else ""
    master_pay_value = int(svc.master_pay_value or 0) if svc else 0
    piggy_pay_type = svc.piggy_pay_type if svc else ""
    owner_pay_type = svc.owner_pay_type if svc else ""
    owner_pay_value = int(svc.owner_pay_value or 0) if svc else 0
    owner_split_enabled = svc.owner_split_enabled if svc else True

    complaints_map = complaints_by_worker or {}

    def _compute_master(base: int) -> tuple[dict[str, int], int, int]:
        """Доля мастеров: явные суммы (override/fixed) + сервисный режим/проценты профиля от base.
        Возвращает (master_by_worker, master_total, main_master_total), где main_master_total —
        оплата только мастеров основной услуги (без оплат мастеров доп услуг)."""
        master_by_worker: dict[str, int] = {}
        weighted_workers: list[tuple[str, int]] = []
        has_service_master_mode = bool(master_pay_type)
        for link in booking.worker_links:
            if link.override_earned is not None:
                amount = int(link.override_earned)
                master_by_worker[link.worker_id] = master_by_worker.get(link.worker_id, 0) + amount
        explicit_total = sum(master_by_worker.values())
        if validate_overrides and explicit_total > base:
            raise HTTPException(status_code=400, detail=f'Ручные начисления превышают доступные {base} ₽')
        for link in booking.worker_links:
            if link.override_earned is None and link.pay_type == "fixed":
                amount = max(0, min(int(link.fixed_amount or 0), base - explicit_total))
                master_by_worker[link.worker_id] = master_by_worker.get(link.worker_id, 0) + amount
                explicit_total += amount

        for link in booking.worker_links:
            if link.override_earned is not None or link.pay_type == "fixed":
                continue
            if has_service_master_mode:
                # Вес в сервисном режиме тоже учитывает комплайнты (как и в обычном)
                adjusted_percent = adjusted_booking_percent(
                    link.percent,
                    complaints_map.get(link.worker_id, []),
                    date_value=booking.date,
                    time_value=booking.time,
                    fallback=booking.created_at,
                )
                weighted_workers.append((link.worker_id, max(0, int(adjusted_percent))))
            else:
                percent = adjusted_booking_percent(
                    link.percent,
                    complaints_map.get(link.worker_id, []),
                    date_value=booking.date,
                    time_value=booking.time,
                    fallback=booking.created_at,
                )
                if (
                    (service_override is not None and service_override.is_fixed_master)
                    or _is_fixed_master_service_db(db, booking.service_id, booking.service, catalog=catalog)
                ):
                    amount = FIXED_MASTER_EARNED
                else:
                    amount = money_int(base * percent / 100)
                amount = max(0, min(amount, base - explicit_total))
                master_by_worker[link.worker_id] = master_by_worker.get(link.worker_id, 0) + amount
                explicit_total += amount

        if has_service_master_mode and weighted_workers:
            # H4: котёл не может превышать базу — иначе мастер получал бы больше
            # чека, а деньги брались бы из воздуха (превью честно предупреждает).
            base_cap = max(0, base - explicit_total)
            if master_pay_type == "fixed":
                total_master_pay = max(0, min(int(master_pay_value or 0), base_cap))
            elif master_pay_type == "percent":
                total_master_pay = max(0, min(money_int(base * master_pay_value / 100), base_cap))
            else:
                total_master_pay = 0
            if total_master_pay > 0:
                weight_sum = sum(weight for _, weight in weighted_workers)
                if weight_sum <= 0:
                    share = total_master_pay // len(weighted_workers)
                    remainder = total_master_pay - share * len(weighted_workers)
                    for index, (worker_id, _weight) in enumerate(weighted_workers):
                        amount = share + (1 if index < remainder else 0)
                        master_by_worker[worker_id] = master_by_worker.get(worker_id, 0) + amount
                        explicit_total += amount
                else:
                    allocated = 0
                    for index, (worker_id, weight) in enumerate(weighted_workers):
                        if index == len(weighted_workers) - 1:
                            amount = total_master_pay - allocated
                        else:
                            amount = min(total_master_pay - allocated, money_int(total_master_pay * weight / weight_sum))
                            allocated += amount
                        master_by_worker[worker_id] = master_by_worker.get(worker_id, 0) + amount
                        explicit_total += amount
                if len(weighted_workers) == 1 and master_pay_type != "fixed":
                    # P3: котёл из одного мастера всегда полный, поэтому штраф
                    # по жалобам не уменьшал выплату. Уменьшаем пропорционально
                    # снижению процента (30% → 15% = половина).
                    worker_id, weight = weighted_workers[0]
                    original = next(
                        (
                            link.percent
                            for link in booking.worker_links
                            if link.worker_id == worker_id
                        ),
                        0,
                    )
                    current = master_by_worker.get(worker_id, 0)
                    if original and 0 <= weight < original and current > 0:
                        scaled = money_int(current * weight / original)
                        explicit_total -= current - scaled
                        master_by_worker[worker_id] = scaled

        master_total = explicit_total
        main_master_total = explicit_total

        # Дополнительные услуги (оплата работникам)
        for asvc in (booking.additional_services or []):
            for alink, amount in _asvc_worker_payments(asvc):
                master_by_worker[alink.worker_id] = master_by_worker.get(alink.worker_id, 0) + amount
                master_total += amount

        return master_by_worker, master_total, main_master_total

    asvc_owner_extra_total = 0
    asvc_piggy_deposits = []
    for asvc in booking.additional_services or []:
        dop_service = _asvc_service(asvc)
        group = _service_resource_group(dop_service) if dop_service else rg
        rule = PiggyRule.from_service(dop_service, group)
        amount, owners, rule_base = additional_shares(
            dop_service, rule, int(asvc.price), _asvc_paid_amount(asvc), outsourced=asvc.is_outsource
        )
        asvc_owner_extra_total += owners
        if amount:
            asvc_piggy_deposits.append({
                "name": asvc.name, "resource_group": rule.bank, "amount": amount,
                "label": f"{rule.label(rule_base)} · {asvc.name}",
            })

    asvc_piggy_total = sum(d["amount"] for d in asvc_piggy_deposits)
    split_order = normalize_split_order(svc.split_order if svc else [])
    pipeline_mode = bool(split_order) and split_order != ["materials", "master", "piggy", "owners"]
    main_rule = PiggyRule.from_service(svc, rg)

    def _allocate_owners(claimed: int, limit: int) -> tuple[int, dict[str, int]]:
        owner_by_owner: dict[str, int] = {}
        if claimed <= 0:
            return 0, owner_by_owner
        owners_total = max(0, min(claimed, limit))
        if not allocate_owner_ids:
            return owners_total, {}
        if owners_total > 0:
            owner_ids = [sid for sid, _, _, _ in PERMANENT_TELEGRAM_OWNERS]
            owners = (
                db.scalars(
                    select(StaffUser).where(
                        StaffUser.id.in_(owner_ids),
                        StaffUser.active.is_(True),
                    )
                ).all()
                if owner_ids
                else []
            )
            if not owners:
                # Фолбэк без PERMANENT_TELEGRAM_OWNERS: все активные владельцы из БД.
                # Иначе доли не создаются, выплаты невозможны и в движении денег
                # не видно, что владельцам деньги ушли.
                owners = db.scalars(
                    select(StaffUser).where(
                        StaffUser.role == "owner",
                        StaffUser.active.is_(True),
                    )
                ).all()
            weights = _owner_payout_weights(db)
            def _distribute_legacy() -> None:
                # P3: без явных весов делим долю поровну между ВСЕМИ активными
                # владельцами (раньше третий и следующие молча получали 0).
                owners_sorted = sorted(owners, key=lambda owner: owner.id)
                if not owners_sorted:
                    return
                share, remainder = divmod(owners_total, len(owners_sorted))
                for index, owner in enumerate(owners_sorted):
                    owner_by_owner[owner.id] = share + (1 if index < remainder else 0)
            if weights:
                # Явные веса: пул + владельцы из весов с весом > 0.
                # Кривая конфигурация (веса есть, получателей нет) — фолбэк
                # на legacy 50/50, чтобы деньги не исчезали из отчётности.
                by_id = {owner.id: owner for owner in owners}
                extra = db.scalars(
                    select(StaffUser).where(
                        StaffUser.role == "owner",
                        StaffUser.active.is_(True),
                    )
                ).all()
                for owner in extra:
                    by_id.setdefault(owner.id, owner)
                weighted = sorted(
                    ((oid, weights[oid]) for oid in by_id if weights.get(oid, 0) > 0),
                    key=lambda item: item[0],
                )
                if weighted:
                    total_w = sum(w for _, w in weighted)
                    alloc = 0
                    remainders: list[tuple[float, str, int]] = []
                    for oid, w in weighted:
                        exact = owners_total * w / total_w
                        base = int(exact)
                        owner_by_owner[oid] = base
                        alloc += base
                        remainders.append((exact - base, oid, base))
                    leftover = owners_total - alloc
                    remainders.sort(key=lambda item: (-item[0], item[1]))
                    for index in range(min(leftover, len(remainders))):
                        owner_by_owner[remainders[index][1]] += 1
                    owner_by_owner = {oid: amt for oid, amt in owner_by_owner.items() if amt > 0}
                else:
                    _distribute_legacy()
            else:
                _distribute_legacy()
        return owners_total, owner_by_owner

    # Пошаговая трассировка для симулятора: [{step, name, amount, pool_after, bank}].
    # amount шага основного потока = взято из пула; допы идут отдельными
    # записями (carve-out, пул не затрагивают). Только для чтения/превью.
    trace: list[dict] = []

    if pipeline_mode:
        # Конвейер: каждый шаг забирает свою сумму из текущего остатка
        pool = max(0, main_price - main_outsource - subtract_total)
        pool_start = pool
        trace.append({"step": "start", "name": "", "amount": 0, "pool_after": pool + main_outsource, "bank": ""})
        if main_outsource > 0:
            trace.append({"step": "outsource", "name": "", "amount": main_outsource, "pool_after": pool, "bank": ""})
        materials_deducted = 0
        master_by_worker: dict[str, int] = {}
        master_total = 0
        main_master_total = 0
        piggy_deposit = 0
        piggy_base = 0
        owners_total = 0
        owner_by_owner: dict[str, int] = {}
        for step in split_order:
            trace_before = pool
            trace_added = 0
            if step == "materials":
                materials_deducted = min(materials_cost, pool)
                pool = max(0, pool - materials_deducted)
            elif step == "master":
                master_by_worker, master_total, main_master_total = _compute_master(pool)
                pool = max(0, pool - main_master_total)
            elif step == "piggy":
                piggy_base = main_rule.calculation_base(split_base, pool)
                piggy_deposit = main_rule.amount(piggy_base, pool)
                pool = max(0, pool - piggy_deposit)
            elif step == "owners":
                # Владельцы без % = весь текущий остаток в любой позиции (скрытых 50% нет).
                if owner_pay_type == "percent":
                    claimed = money_int(pool * owner_pay_value / 100)
                else:
                    claimed = pool
                main_claim = max(0, min(claimed, pool)) if owner_split_enabled else 0
                trace_added = asvc_owner_extra_total
                owners_total, owner_by_owner = _allocate_owners(main_claim + trace_added, pool + trace_added)
                pool -= main_claim
            trace.append({"step": step, "name": "", "amount": max(0, trace_before + trace_added - pool),
                          "pool_after": pool, "bank": ""})
        # Вклады вычитаемых доп услуг — из их carve-out, пул не затрагивают
        piggy_deposit += asvc_piggy_total
        # База отчёта = пул минус фактически ушедшее на шаге материалов
        split_base_report = pool_start - materials_deducted
    else:
        # Классический порядок: материалы → мастера → копилка → владельцы
        split_base_report = split_base
        trace_pool0 = max(0, main_price - main_outsource - subtract_total)
        trace.append({"step": "start", "name": "", "amount": 0, "pool_after": trace_pool0 + main_outsource, "bank": ""})
        if main_outsource > 0:
            trace.append({"step": "outsource", "name": "", "amount": main_outsource, "pool_after": trace_pool0, "bank": ""})
        trace.append({"step": "materials", "name": "", "amount": max(0, trace_pool0 - split_base),
                      "pool_after": split_base, "bank": ""})
        master_by_worker, master_total, main_master_total = _compute_master(split_base)
        trace.append({"step": "master", "name": "", "amount": main_master_total,
                      "pool_after": split_base - main_master_total, "bank": ""})
        piggy_base = split_base
        main_piggy = main_rule.amount(split_base, split_base - main_master_total)
        trace.append({"step": "piggy", "name": "", "amount": main_piggy,
                      "pool_after": split_base - main_master_total - main_piggy, "bank": ""})
        # Вклад доп услуг в копилку — из carve-out цены доп услуги, долю владельцев не уменьшает
        piggy_deposit = main_piggy + asvc_piggy_total
        remaining = split_base - main_master_total - main_piggy
        claimed = remaining if owner_pay_type != "percent" else money_int(remaining * owner_pay_value / 100)
        # Доп. доля владельцев от остатка не-вычитаемых доп услуг (после 24% в копилку)
        if not owner_split_enabled:
            claimed = 0
        if asvc_owner_extra_total > 0:
            remaining += asvc_owner_extra_total
            claimed += asvc_owner_extra_total
        owners_total, owner_by_owner = _allocate_owners(claimed, remaining)
        trace.append({"step": "owners", "name": "", "amount": owners_total,
                      "pool_after": max(0, remaining - owners_total), "bank": ""})

    # Ранний формат /bookings/{id}/services хранит строки каталога в JSON.
    # Они входят в чек и каждая получает собственную формулу и копилку.
    for item in _catalog_lines(booking):
        line = Booking(
            price=int(item["price"]), service_id=item.get("serviceId"), service=item.get("name") or "",
            date=booking.date, time=booking.time, created_at=booking.created_at,
            money_split_overrides={"materialsCost": 0},  # фактические материалы уже учтены на уровне заказа
            worker_links=[BookingWorker(worker_id=w.worker_id, percent=w.percent, pay_type=w.pay_type)
                          for w in booking.worker_links if w.override_earned is None and w.pay_type != "fixed"],
        )
        part = _booking_money_split(
            db, line, complaints_by_worker, allocate_owner_ids=allocate_owner_ids, catalog=catalog
        )
        for worker_id, amount in part["master_by_worker"].items():
            master_by_worker[worker_id] = master_by_worker.get(worker_id, 0) + amount
        master_total += part["master_total"]
        owners_total += part["owners_total"]
        asvc_owner_extra_total += part["owners_total"]
        for owner_id, amount in part["owner_by_owner"].items():
            owner_by_owner[owner_id] = owner_by_owner.get(owner_id, 0) + amount
        if part["piggy_deposit"]:
            piggy_deposit += part["piggy_deposit"]
            asvc_piggy_deposits.append({
                "name": line.service, "resource_group": part["piggy_target"],
                "amount": part["piggy_deposit"], "label": f"{part['piggy_label']} «{line.service}»",
            })

    for dep in asvc_piggy_deposits:
        trace.append({"step": "dop", "name": str(dep.get("name") or ""),
                      "amount": int(dep.get("amount") or 0), "pool_after": 0,
                      "bank": str(dep.get("resource_group") or "")})
    if master_total - main_master_total > 0:
        trace.append({"step": "dop_masters", "name": "", "amount": master_total - main_master_total,
                      "pool_after": 0, "bank": ""})

    return {
        "resource_group": rg,
        "main_price": main_price,
        "main_outsource": main_outsource,
        "piggy_target": main_rule.bank,
        "piggy_label": main_rule.label(piggy_base),
        "materials_cost": materials_cost,
        "net": net,
        "split_base": split_base_report,
        "master_total": master_total,
        "master_by_worker": master_by_worker,
        "asvc_master_pay": master_total - main_master_total,
        "asvc_piggy_deposits": asvc_piggy_deposits,
        "asvc_owner_extra": asvc_owner_extra_total,
        "piggy_deposit": piggy_deposit,
        "owners_total": owners_total,
        "owner_by_owner": owner_by_owner,
        "master_pay_type": master_pay_type,
        "master_pay_value": master_pay_value,
        "piggy_pay_value": int(svc.piggy_pay_value or 0) if svc else 0,
        "piggy_pay_type": piggy_pay_type,
        "owner_pay_type": owner_pay_type,
        "owner_split_enabled": owner_split_enabled,
        "has_custom": bool(master_pay_type) or bool(piggy_pay_type) or bool(owner_pay_type) or (owner_split_enabled is False) or pipeline_mode,
        "trace": trace,
    }


_SNAPSHOT_REQUIRED_KEYS = (
    "resource_group", "main_price", "materials_cost", "net", "split_base",
    "master_total", "master_by_worker", "asvc_master_pay", "asvc_piggy_deposits",
    "asvc_owner_extra", "piggy_deposit", "owners_total", "owner_by_owner",
    "master_pay_type", "piggy_pay_type", "has_custom",
)

# Опциональные ключи снапшота v1 (строгая owner-часть настроек услуги).
# Старые снапшоты их не имеют — читаем через .get с дефолтом, живой пересчёт
# новых записей всегда пишет их (_booking_money_split).
_SNAPSHOT_OPTIONAL_DEFAULTS = {
    "owner_pay_type": "",
    "owner_split_enabled": True,
}


def _freeze_booking_split(
    db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None = None
) -> dict:
    """Заморозить авто-сплит записи: смена настроек услуги историю не перепишет.

    Пишет {"v": 1, ...split} в booking.money_split_snapshot (коммитит вызывающий).
    Фактические проводки/ручные правки поверх — как раньше (effective-слой).
    Зарплата и отчёты читают сохранённое распределение.
    """
    if complaints_by_worker is None:
        complaints_by_worker = _complaints_by_worker(_load_penalties(db))
    split = _booking_money_split(db, booking, complaints_by_worker, validate_overrides=True)
    booking.money_split_snapshot = {"v": 1, **split}
    return split


def _booking_split_auto(
    db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None = None,
    *, allocate_owner_ids: bool = True, catalog: SplitCatalog | None = None,
) -> dict:
    """Авто-сплит для чтения: замороженный при наличии, иначе живой расчёт.

    Битый/неполный снапшот молча игнорируется (fail-safe к живому расчёту).
    """
    snap = getattr(booking, "money_split_snapshot", None)
    if isinstance(snap, dict) and snap.get("v") == 1:
        try:
            frozen = {key: snap[key] for key in _SNAPSHOT_REQUIRED_KEYS}
            if not isinstance(frozen["master_by_worker"], dict):
                raise KeyError("master_by_worker")
            if not isinstance(frozen["owner_by_owner"], dict):
                raise KeyError("owner_by_owner")
            if not isinstance(frozen["asvc_piggy_deposits"], list):
                raise KeyError("asvc_piggy_deposits")
            for dep in frozen["asvc_piggy_deposits"]:
                int(dep.get("amount") or 0)
            # Backfill старых снапшотов (без owner-ключей): суммы заморожены и не
            # трогаем, но owner-часть и has_custom выводим строго из текущих
            # настроек услуги — иначе general+ownerPercent история вечно пряталась
            # до ручного PUT-refresh. Новые снапшоты несут ключи с собой.
            if "owner_pay_type" not in snap or "owner_split_enabled" not in snap:
                _live_svc = split_service(db, booking.service_id, catalog)
                _live_owner_type = (_live_svc.owner_pay_type if _live_svc else "") or ""
                _live_enabled = (_live_svc.owner_split_enabled if _live_svc else True) is not False
                _live_custom = (
                    bool(_live_owner_type)
                    or (_live_enabled is False)
                )
                _owner_type = _live_owner_type
                _owner_enabled = _live_enabled
                _has_custom = bool(frozen["has_custom"]) or _live_custom
            else:
                _owner_type = str(snap.get("owner_pay_type", _SNAPSHOT_OPTIONAL_DEFAULTS["owner_pay_type"]) or "")
                _owner_enabled = bool(snap.get("owner_split_enabled", _SNAPSHOT_OPTIONAL_DEFAULTS["owner_split_enabled"]) is not False)
                _has_custom = bool(frozen["has_custom"])
            # Скрытые (деактивированные) владельцы не участвуют в расчётах:
            # их суммы остаются в снапшоте, но наружу не отдаются.
            active_owner_ids = _active_owner_ids(db)
            frozen_owner_by_owner = {
                str(k): int(v)
                for k, v in frozen["owner_by_owner"].items()
                if str(k) in active_owner_ids
            }
            return {
                "resource_group": str(frozen["resource_group"]),
                "main_price": int(frozen["main_price"]),
                "main_outsource": int(snap.get("main_outsource") or 0),
                "piggy_target": snap.get("piggy_target"),
                "piggy_label": snap.get("piggy_label"),
                "master_pay_value": snap.get("master_pay_value"),
                "piggy_pay_value": snap.get("piggy_pay_value"),
                "materials_cost": int(frozen["materials_cost"]),
                "net": int(frozen["net"]),
                "split_base": int(frozen["split_base"]),
                "master_total": int(frozen["master_total"]),
                "master_by_worker": {str(k): int(v) for k, v in frozen["master_by_worker"].items()},
                "asvc_master_pay": int(frozen["asvc_master_pay"]),
                "asvc_piggy_deposits": [
                    {
                        "name": str(dep.get("name") or ""),
                        "resource_group": str(dep.get("resource_group") or ""),
                        "amount": int(dep.get("amount") or 0),
                        "label": str(dep.get("label") or ""),
                    }
                    for dep in frozen["asvc_piggy_deposits"]
                ],
                "asvc_owner_extra": int(frozen["asvc_owner_extra"]),
                "piggy_deposit": int(frozen["piggy_deposit"]),
                "owners_total": sum(frozen_owner_by_owner.values()),
                "owner_by_owner": frozen_owner_by_owner,
                "master_pay_type": str(frozen["master_pay_type"] or ""),
                "piggy_pay_type": str(frozen["piggy_pay_type"] or ""),
                "owner_pay_type": _owner_type,
                "owner_split_enabled": _owner_enabled,
                "has_custom": _has_custom,
            }
        except (KeyError, TypeError, ValueError):
            pass
    return _booking_money_split(
        db, booking, complaints_by_worker, allocate_owner_ids=allocate_owner_ids, catalog=catalog
    )


ASVC_PIGGY_PURPOSE_PREFIX = "Доп. услуга:"


def _booking_deposits(booking: Booking, split: dict):
    """Одна строка основной услуги и отдельная строка каждого допа."""
    extras = split["asvc_piggy_deposits"]
    main = split["piggy_deposit"] - sum(d["amount"] for d in extras)
    if main > 0:
        label = split.get("piggy_label") or "По распределению"
        yield main, split.get("piggy_target") or split["resource_group"], (
            f"{label} в копилку: {booking.service} ({booking.client_name})"
        )
    for dep in extras:
        if dep["amount"] > 0:
            yield dep["amount"], dep["resource_group"], (
                f"{ASVC_PIGGY_PURPOSE_PREFIX} {dep['label']} ({booking.client_name})"
            )


def _process_piggy_bank_for_booking(
    db: Session, booking: Booking, *, force_credit_replay: bool = False
) -> None:

    """Auto-deposit into piggy bank per service settings (+ repay material withdrawals).

    Кредитные записи по умолчанию пропускаются (возврат — через settle-month).
    settle-month вызывает с force_credit_replay=True и тем самым проигрывает
    обычный сплит: вклады ложатся по piggyPayType/Value/Target услуги.
    """

    # P2-16: сериализуем денежные проводки записи.
    _lock_money_record(db, Booking, booking.id)

    transfers = db.scalars(select(PiggyBankTransaction).where(
        PiggyBankTransaction.booking_id == booking.id,
        PiggyBankTransaction.transaction_type.in_(("material_withdrawal", "material_repayment")),
        PiggyBankTransaction.deleted_at.is_(None),
    )).all()
    material_balance: dict[str, Decimal] = {}
    for tx in transfers:
        group = tx.resource_group or DEFAULT_RESOURCE_GROUP
        material_balance[group] = material_balance.get(group, 0) + tx.amount
    for group, balance in material_balance.items():
        if balance < 0:
            db.add(PiggyBankTransaction(
                id=f"pb-{uuid4()}", booking_id=booking.id, amount=-balance,
                transaction_type="material_repayment", resource_group=group,
                purpose=f"Возврат за материалы: {booking.service} ({booking.client_name})",
                date=booking.date, created_at=_now(),
            ))

    if booking.payment_type == "credit" and not force_credit_replay:
        return
    calculate = _booking_split_auto if force_credit_replay else _booking_money_split
    split = calculate(db, booking, _complaints_by_worker(_load_penalties(db)))
    _sync_service_deposits(db, booking, split, fill_only=True)


def _sync_service_deposits(db: Session, booking: Booking, split: dict, *, fill_only: bool = False) -> None:
    """Сохраняет строки распределения, сохраняя идентификатор и дату создания каждой проводки."""
    rows = db.scalars(select(PiggyBankTransaction).where(
        PiggyBankTransaction.booking_id == booking.id,
        PiggyBankTransaction.transaction_type == "deposit_24percent",
    ).order_by(PiggyBankTransaction.created_at, PiggyBankTransaction.id)).all()
    # В режиме повторной оплаты оставляем ручные правки и удалённые вклады.
    buckets: dict[bool, list[PiggyBankTransaction]] = {False: [], True: []}
    for row in rows:
        if fill_only or row.deleted_at is None:
            buckets[(row.purpose or "").startswith(ASVC_PIGGY_PURPOSE_PREFIX)].append(row)
    for amount, group, purpose in _booking_deposits(booking, split):
        bucket = buckets[purpose.startswith(ASVC_PIGGY_PURPOSE_PREFIX)]
        if bucket:
            row = bucket.pop(0)
            if fill_only:
                continue
        else:
            row = PiggyBankTransaction(id=f"pb-{uuid4()}", booking_id=booking.id,
                                       transaction_type="deposit_24percent", created_at=_now())
            db.add(row)
        row.amount, row.resource_group, row.purpose, row.date = amount, group, purpose, booking.date
    if not fill_only:
        for bucket in buckets.values():
            for row in bucket:
                db.delete(row)


def _reconcile_piggy_for_booking(
    db: Session, booking: Booking, *, include_credit: bool = False,
    complaints_by_worker: dict[str, list] | None = None,
) -> None:
    if booking.status != "completed" or (booking.payment_type == "credit" and not include_credit):
        return
    _lock_money_record(db, Booking, booking.id)
    if complaints_by_worker is None:
        complaints_by_worker = _complaints_by_worker(_load_penalties(db))
    _sync_service_deposits(db, booking, _booking_money_split(db, booking, complaints_by_worker))


def _reconcile_owner_shares_for_booking(
    db: Session,
    booking: Booking,
    complaints_by_worker: dict[str, list] | None = None,
    inactive_owner_ids: set[str] | None = None,
) -> dict:
    """Привести pending-доли владельцев записи к текущему сплиту.

    Выплаченные (paid) доли не трогаем: их сумма вычитается из ожидаемой,
    переплата сверх формулы возвращается как paid_mismatch (для отчёта).
    Исторические доли деактивированных владельцев сохраняем без изменений.
    Возвращает {"before": доли_до, "after": доли_после, "paid_mismatch": int}.
    """
    if complaints_by_worker is None:
        complaints_by_worker = _complaints_by_worker(_load_penalties(db))
    if inactive_owner_ids is None:
        inactive_owner_ids = _inactive_owner_ids(db)
    split = _booking_money_split(db, booking, complaints_by_worker)
    expected: dict[str, int] = {}
    if _should_persist_owner_shares(split) and int(split.get("owners_total") or 0) > 0:
        expected = {
            str(k): int(v) for k, v in (split.get("owner_by_owner") or {}).items() if int(v) > 0
        }
    shares = db.scalars(
        select(OwnerProfitShare).where(OwnerProfitShare.booking_id == booking.id).with_for_update()
    ).all()
    before = sum(
        money(sh.amount) for sh in shares if sh.owner_id not in inactive_owner_ids
    )
    paid_by_owner: dict[str, Decimal] = {}
    pending_by_owner: dict[str, list[OwnerProfitShare]] = {}
    for sh in shares:
        if sh.status == "paid":
            paid_by_owner[sh.owner_id] = paid_by_owner.get(sh.owner_id, 0) + money(sh.amount)
        else:
            pending_by_owner.setdefault(sh.owner_id, []).append(sh)
    paid_mismatch = Decimal(0)
    after = Decimal(0)
    for owner_id in sorted(set(expected) | set(paid_by_owner) | set(pending_by_owner)):
        # Доли деактивированных владельцев — исторический долг: не трогаем.
        if owner_id in inactive_owner_ids:
            continue
        paid = paid_by_owner.get(owner_id, Decimal(0))
        pending_want = expected.get(owner_id, 0) - paid
        if pending_want < 0:
            # Выплачено больше, чем положено по формуле — не откатываем, в отчёт.
            paid_mismatch += -pending_want
            pending_want = Decimal(0)
        rows = pending_by_owner.get(owner_id, [])
        if pending_want > 0 and rows:
            rows[0].amount = pending_want
            rows[0].date = booking.date
            rows = rows[1:]
        elif pending_want > 0:
            db.add(
                OwnerProfitShare(
                    id=f"ops-{uuid4()}",
                    booking_id=booking.id,
                    owner_id=owner_id,
                    amount=pending_want,
                    status="pending",
                    date=booking.date,
                    created_at=_now(),
                )
            )
        for row in rows:
            db.delete(row)
        after += paid + pending_want
    return {"before": before, "after": after, "paid_mismatch": paid_mismatch}


def _resync_completed_booking_money(
    db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None = None
) -> None:
    """Правка завершённой записи: вклады копилки и pending-доли владельцев
    приводятся к текущему сплиту, снапшот перезамораживается.

    Без этого вклад оставался по цене на момент завершения (цену услуг
    «от N ₽» часто ставят после). Неоплаченную запись копилка не видит
    (правило «только оплаченные»): для неё только перезамораживаем снапшот.
    Выплаченные доли и ЗП сверка не трогает.
    """
    if booking.status != "completed":
        return
    # Сплит должен видеть только что добавленные/удалённые допы, мастеров, материалы.
    db.flush()
    db.refresh(booking)
    if complaints_by_worker is None:
        complaints_by_worker = _complaints_by_worker(_load_penalties(db))
    if booking.payment_settled:
        _reconcile_piggy_for_booking(db, booking, complaints_by_worker=complaints_by_worker)
        if (booking.payment_type or "") != "credit":
            _reconcile_owner_shares_for_booking(db, booking, complaints_by_worker)
    _freeze_booking_split(db, booking, complaints_by_worker)


def _process_owner_profit_share(
    db: Session, booking: Booking, *, force_credit_replay: bool = False
) -> None:

    """Расчёт доли владельцев: цена → материалы → мастера → копилка → остаток владельцам (50/50).

    Кредитные записи по умолчанию пропускаются; settle-month доигрывает их
    с force_credit_replay=True по тем же настройкам услуги.
    """

    if booking.payment_type == "credit" and not force_credit_replay:
        return

    # P2-16: не создаём доли дважды при параллельном завершении записи.
    _lock_money_record(db, Booking, booking.id)

    # Сплит с учётом жалоб — доли владельцев должны сходиться с расчёткой
    # мастеров и деталями сплита (master + piggy + owners = база).
    calculate_split = _booking_split_auto if force_credit_replay else _booking_money_split
    split = calculate_split(
        db, booking, _complaints_by_worker(_load_penalties(db))
    )

    # Only process for detailing/wash or services with custom piggy/master settings

    if not _should_persist_owner_shares(split):
        return

    if split["owners_total"] <= 0:
        return

    # Check if already processed

    existing = db.scalars(

        select(OwnerProfitShare).where(

            OwnerProfitShare.booking_id == booking.id,

        )

    ).all()

    if existing:
        return

    for owner_id, amt in split["owner_by_owner"].items():

        if amt <= 0:

            continue

        db.add(

            OwnerProfitShare(

                id=f"ops-{uuid4()}",

                booking_id=booking.id,

                owner_id=owner_id,

                amount=amt,

                status="pending",

                date=booking.date,

                created_at=_now(),

            )

        )





def _validate_booking_patch(
    db: Session, booking: Booking, payload: BookingUpdateRequest, updates: dict, session_data: dict,
) -> list[BookingWorkerPayload]:
    """Проверить переход, услугу и слот. Сохраняем существующие правила расписания."""
    if session_data["role"] == "worker":
        booking_changes.validate_worker(booking, payload, updates, session_data["actorId"])
    if "serviceId" in updates:
        service = db.get(Service, updates["serviceId"])
        if service is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Service not found"
            )
        updates["service"] = service.name
        # Длительность и цена подставляются из каталога, только если их не
        # передали явно. Цена записи включает не-вычитаемые доп-услуги, поэтому
        # каталожную цену складываем с их суммой: иначе смена услуги «съедала»
        # стоимость допов (низкая находка аудита).
        updates.setdefault("duration", service.duration)
        if "price" not in updates:
            updates["price"] = int(service.price or 0) + _booking_added_price(booking)
    else:
        service = db.get(Service, booking.service_id) if booking.service_id else None
    next_date = (updates.get("date", booking.date) or "").strip()
    next_time = (updates.get("time", booking.time) or "").strip()
    next_duration = updates.get("duration", booking.duration)
    next_box = (updates.get("box", booking.box) or "").strip()
    next_status = updates.get("status", booking.status)
    if next_status == "completed" and not next_date and (booking.status != "completed" or "date" in updates):
        raise HTTPException(422, "Для завершённой работы укажите дату. Она нужна для отчёта и зарплаты.")
    service_resource_group = _service_resource_group(service)
    next_workers = (
        _validated_booking_workers(db, payload.workers)
        if payload.workers is not None
        else [
            BookingWorkerPayload(
                workerId=link.worker_id,
                workerName=link.worker_name,
                percent=link.percent,
                payType=link.pay_type or "percent",
                fixedAmount=link.fixed_amount,
            )
            for link in booking.worker_links
        ]
    )
    slot_fields_updated = _booking_slot_fields_changed(booking, updates)
    # Активные статусы (BOOKING_ACTIVE_STATUSES) всегда требуют заполненный слот.
    # Изменение слота валидируем только пока он остаётся заполненным: перевод записи
    # в неактивный статус (admin_review/cancelled/no_show/completed) вправе ОЧИСТИТЬ
    # дату/время (фронтенд так делает для детейлинг-заявок «на уточнении») — раньше
    # такой запрос падал с 400 «Укажите дату и время записи», хотя дата/время были
    # видны в форме и намеренно сбрасывались.
    next_requires_slot = _booking_requires_scheduled_slot(next_status)
    has_candidate_slot = bool(next_date and next_time)
    if next_requires_slot and not has_candidate_slot:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите дату и время записи",
        )
    if slot_fields_updated and has_candidate_slot:
        _ensure_booking_datetime_not_in_past(next_date, next_time, session_data["role"])
        # График работы проверяем только для активных статусов: завершённую/отменённую
        # запись (уже выполненная работа) можно провести на любое время и длительность.
        if next_requires_slot:
            _ensure_booking_within_schedule(db, next_date, next_time, next_duration)
    if _booking_requires_scheduled_slot(next_status):
        if not next_box or next_box == DETAILING_REQUEST_BOX:
            picked = _pick_available_box(
                db,
                booking_id=booking.id,
                date_value=next_date,
                time_value=next_time,
                duration=next_duration,
                resource_group=service_resource_group,
                preferred_box=next_box or None,
            )
            if picked:
                next_box = picked
                updates["box"] = next_box
        if not next_box:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите бокс для записи"
            )
    if next_box:
        compatible_boxes = _compatible_box_names(db, service_resource_group)
        if compatible_boxes and next_box not in compatible_boxes:
            next_box = compatible_boxes[0]
            updates["box"] = next_box
    _ensure_booking_has_no_conflicts(
        db,
        booking_id=booking.id,
        date_value=next_date,
        time_value=next_time,
        duration=next_duration,
        box=next_box,
        worker_ids={worker.workerId for worker in next_workers},
        status_value=next_status,
    )
    check_deposit_booking_edit(
        db, booking, updates, changes_lines=payload.workers is not None or payload.materials is not None,
    )
    if payload.materials is not None and booking.materials_written_off:
        validate_posted_materials(booking, payload.materials)
    return next_workers


def _apply_booking_patch(
    db: Session, booking: Booking, payload: BookingUpdateRequest, updates: dict,
    session_data: dict, next_workers: list[BookingWorkerPayload], before: BookingBefore,
) -> None:
    booking_changes.apply_cancellation(booking, updates, session_data, _now())
    booking_changes.update_client_card(db, booking, updates, _now())
    updates.pop("notifyWorkers", None)
    # Аутсорс основной услуги: поля не пишем общим циклом — сумма и исполнитель
    # сбрасываются при снятии флага, а менять их может только персонал.
    outsource_fields = {
        key: updates.pop(key) for key in ("isOutsource", "outsourceAmount", "outsourcerId") if key in updates
    }
    if outsource_fields:
        if session_data["role"] not in OUTSOURCE_VISIBLE_ROLES:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
        if outsource_fields.get("isOutsource") is not None:
            booking.is_outsource = bool(outsource_fields["isOutsource"])
        if booking.is_outsource:
            if "outsourceAmount" in outsource_fields:
                booking.outsource_amount = outsource_fields["outsourceAmount"]
            if "outsourcerId" in outsource_fields:
                booking.outsourcer_id = _resolve_outsourcer_id(
                    db, outsource_fields["outsourcerId"], current_id=booking.outsourcer_id
                )
        else:
            booking.outsource_amount = None
            booking.outsourcer_id = None
    for field, value in updates.items():
        target_field = {
            "clientName": "client_name",
            "clientPhone": "client_phone",
            "serviceId": "service_id",
            "paymentType": "payment_type",
            "paymentSettled": "payment_settled",
            "plateType": "plate_type",
            "referralSource": "referral_source",
            "isRepeatVisit": "is_repeat_visit",
        }.get(field, field)
        setattr(booking, target_field, value)
    # Сначала проверяем индекс слота. Любая ошибка откатывает и карточку клиента.
    try:
        db.flush()
    except IntegrityError as exc:
        _resolve_booking_write_conflict(
            db, exc, op_key=None, booking_id=booking.id, box=booking.box,
            date_value=booking.date, time_value=booking.time,
        )
    if payload.workers is not None:
        if not payload.workers and before.worker_ids:
            logger.warning(
                "Booking %s: empty workers list provided, clearing %d worker assignments",
                booking.id,
                len(before.worker_ids),
            )
        _sync_booking_workers(db, booking, next_workers)
    if payload.materials is not None and not booking.materials_written_off:
        _sync_booking_materials(db, booking, payload.materials)
    if payload.workers is not None or payload.materials is not None:
        db.flush()
        db.expire(booking, ["worker_links", "materials"])
    # T1.1: смена цены/материалов может сделать существующий вычет больше базы.
    # Проверяем инвариант M-002 и здесь, а не только при add/update допа.
    _current_subtract = sum(
        asvc.price for asvc in (booking.additional_services or [])
        if asvc.price_mode == "subtract"
    )
    if booking.price != before.price and booking.price < _booking_added_price(booking):
        raise HTTPException(status_code=400, detail="Цена заказа меньше суммы добавленных услуг")
    _ensure_main_outsource_fits(booking)
    if _current_subtract > 0:
        _ensure_subtract_fits_net(db, booking, _current_subtract)


def _post_booking_money(db: Session, booking: Booking, before: BookingBefore | None = None) -> None:
    """Единственное проведение при создании, завершении, оплате и правке заказа."""
    completed = booking.status == "completed" and (before is None or before.status != "completed")
    paid = before is not None and not before.paid and booking.payment_settled

    if before and ((before.paid and not booking.payment_settled)
                   or (before.payment_type != "credit" and booking.payment_type == "credit")):
        _sync_service_deposits(db, booking, {"piggy_deposit": 0, "asvc_piggy_deposits": []})
        booking_changes.cancel_unpaid_shares(db, booking)

    if completed or paid:
        _write_off_booking_materials(db, booking)
        if booking.payment_settled:
            _process_piggy_bank_for_booking(db, booking)
            _process_owner_profit_share(db, booking)
            if completed and before is not None:
                # Суммы при предоплате могли измениться к моменту завершения.
                db.flush()
                db.refresh(booking)
                _reconcile_piggy_for_booking(db, booking)
            if before and booking.status == "completed" and booking.payment_type != "credit":
                _reconcile_owner_shares_for_booking(db, booking)
        _freeze_booking_split(db, booking)
    elif before and booking.status == "completed" and before.money_changed(booking):
        _resync_completed_booking_money(db, booking)

    if before and booking.date != before.date:
        booking_changes.move_accruals(db, booking)


def _queue_booking_changes(
    db: Session, booking: Booking, payload: BookingUpdateRequest, session_data: dict, before: BookingBefore,
) -> None:
    """Уведомления и фактическое время работы сохраняются в транзакции заказа."""
    worker = db.get(StaffUser, session_data["actorId"]) if session_data["role"] == "worker" else None
    client_notification_parts: list[str] = []
    if booking.client_id:
        if booking.date != before.date or booking.time != before.time:
            client_notification_parts.append(
                f"Дата и время: {_booking_datetime_label(booking.date, booking.time)}"
            )
        if booking.status != before.status:
            client_notification_parts.append(
                f"Статус: {_booking_status_label(booking.status)}"
            )
        if booking.service != before.service:
            client_notification_parts.append(f"Услуга: {booking.service}")
        add_block_client = _additional_services_block(booking)
        if add_block_client:
            dop_line = add_block_client.replace("\n", ", ").strip()
            client_notification_parts.append(dop_line)
        if booking.box != before.box:
            client_notification_parts.append(f"Бокс: {booking.box}")
    if client_notification_parts:
        db.add(
            Notification(
                id=f"n-{uuid4()}",
                recipient_role="client",
                recipient_id=booking.client_id,
                message=f"Изменения по записи: {'; '.join(client_notification_parts)}",
                read=False,
                created_at=_now(),
            )
        )
    if (
        session_data["role"] == "worker"
        and before.status != "completed"
        and booking.status == "completed"
    ):
        worker_name = worker.name if worker is not None else "Мастер"
        db.add(
            Notification(
                id=f"n-{uuid4()}",
                recipient_role="admin",
                recipient_id=None,
                message=(
                    f"{worker_name} завершил работу. Клиент: {booking.client_name}. "
                    f"Услуга: {booking.service}. Сумма: {booking.price:,} ₽. "
                    f"Оплата: {_booking_payment_label(booking)}".replace(",", " ")
                ),
                read=False,
                created_at=_now(),
            )
        )
    current_worker_ids = _booking_all_worker_ids(booking)
    if payload.workers is not None and session_data["role"] in {"admin", "owner"}:
        assigned = current_worker_ids - before.worker_ids
        if payload.notifyWorkers and assigned:
            _notify_workers_about_assignment(db, booking, assigned)
    if session_data["role"] in {"admin", "owner"} and before.rescheduled(booking):
        _notify_workers_about_reschedule(
            db,
            booking,
            current_worker_ids,
            before.date,
            before.time,
            before.box,
        )
    if (
        session_data["role"] in {"admin", "owner"}
        and (booking.notes or "").strip() != before.notes
    ):
        _notify_workers_about_note(db, booking, current_worker_ids)
    if (
        session_data["role"] == "worker"
        and worker is not None
        and booking.status != before.status
    ):
        if booking.status == "in_progress":
            booking.started_at = _now()
            _notify_owner_about_worker_booking_event(
                db, booking, worker_name=worker.name, event_label="начал"
            )
        if booking.status == "completed":
            booking.completed_at = _now()
            _notify_owner_about_worker_booking_event(
                db, booking, worker_name=worker.name, event_label="завершил"
            )
            _notify_booking_completion_receipt(db, booking, worker_name=worker.name)


@app.patch("/api/bookings/{booking_id}", response_model=BookingPayload)
def update_booking(
    booking_id: str,
    payload: BookingUpdateRequest,
    background_tasks: BackgroundTasks,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingPayload:
    _ensure_staff_role(session_data, {"admin", "worker", "owner", "accountant"})
    if session_data["role"] == "accountant":
        # T1.2 permissive: правка любой брони бухгалтером без ограничения полей —
        # FINDING матрицы (test_accountant_patch_any_booking_allowed_FINDING).
        authorize_role(session_data, {"admin", "owner"}, action="booking.update")
    booking = booking_changes.lock_booking(db, booking_id)
    before = BookingBefore.capture(booking, _booking_all_worker_ids(booking))
    updates = payload.model_dump(exclude_unset=True, exclude={"workers", "materials"})
    next_workers = _validate_booking_patch(db, booking, payload, updates, session_data)
    _apply_booking_patch(db, booking, payload, updates, session_data, next_workers, before)
    _post_booking_money(db, booking, before)
    _queue_booking_changes(db, booking, payload, session_data, before)
    _commit_booking(db, booking, background_tasks)
    return _booking_payload_for_response(db, booking, session_data["role"])





@app.delete("/api/bookings/{booking_id}", response_model=GenericMessage)

def delete_booking(

    booking_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    if session_data["role"] not in {"client", "admin", "owner", "accountant"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "accountant":
        # T1.2 permissive: удаление броней бухгалтером — FINDING матрицы
        # (test_accountant_delete_any_booking_allowed_FINDING). В enforce-режиме
        # authorize_role вернёт 403.
        authorize_role(session_data, {"admin", "owner"}, action="booking.delete")

    _lock_money_record(db, Booking, booking_id)
    booking = db.get(Booking, booking_id, populate_existing=True)
    if booking is None:
        raise HTTPException(status_code=404, detail="Запись не найдена")

    if session_data["role"] == "client":

        if booking.client_id != session_data["actorId"]:

            raise HTTPException(

                status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden"

            )

        if booking.status not in BOOKING_CLIENT_CANCELLABLE_STATUSES:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail="Клиент может отменить только новую, подтверждённую, запланированную запись или запись на уточнении",

            )

    if booking.deleted_at is not None:
        return GenericMessage(message="Запись уже удалена")
    protect_bookings(db, [booking_id])

    if session_data["role"] == "client":
        db.add_all(
            [
                Notification(
                    id=f"n-{uuid4()}",
                    recipient_role="client",
                    recipient_id=booking.client_id,
                    message=f"Запись на {booking.service} от {booking.date} в {booking.time} отменена.",

                    read=False,

                    created_at=_now(),

                ),

                Notification(

                    id=f"n-{uuid4()}",

                    recipient_role="admin",

                    recipient_id=None,

                    message=f"Клиент отменил запись: {booking.client_name}, {booking.date} {booking.time}, {booking.service}",

                    read=False,

                    created_at=_now(),

                ),

            ]

        )

    booking.deleted_at = _now()

    # Сбой на любой строке должен отменить всю операцию.
    db.execute(sa_update(PiggyBankTransaction).where(
        PiggyBankTransaction.booking_id == booking_id, PiggyBankTransaction.deleted_at.is_(None)
    ).values(deleted_at=booking.deleted_at))
    db.execute(sa_delete(OwnerProfitShare).where(
        OwnerProfitShare.booking_id == booking_id, OwnerProfitShare.status == "pending",
    ))
    log_action(db, action="booking.delete", session_data=session_data,
               object_type="booking", object_id=booking_id)

    _commit_booking(db, booking, action="delete")

    return GenericMessage(message="Запись удалена")







@app.post("/api/bookings/{booking_id}/services", response_model=BookingPayload)

def add_booking_service(

    booking_id: str,

    payload: AddBookingServiceRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> BookingPayload:

    if session_data["role"] not in {"admin", "owner", "accountant"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "accountant":
        # T1.2 permissive: добавление услуг бухгалтером меняет сплит —
        # та же категория FINDING, что и booking.update.
        authorize_role(session_data, {"admin", "owner"}, action="booking.add_service")

    booking = booking_changes.lock_booking(db, booking_id, editing_services=True)

    svc_list = list(booking.services or [])

    svc_list.append({

        "name": payload.name,

        "serviceId": payload.serviceId,

        "price": payload.price,

        "duration": payload.duration,

    })

    booking.services = svc_list

    booking.price = (booking.price or 0) + payload.price

    booking.duration = (booking.duration or 0) + payload.duration

    # Услуга к уже завершённой записи: вклады копилки/доли — по новой цене.
    _resync_completed_booking_money(db, booking)
    _commit_booking(db, booking)

    return _booking_payload_for_response(db, booking)





@app.post(

    "/api/bookings/{booking_id}/additional-services",

    response_model=BookingPayload,

)

def add_booking_additional_service(

    booking_id: str,

    payload: AddAdditionalServiceRequest,

    background_tasks: BackgroundTasks,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> BookingPayload:

    # P2-17: доп-услуги — правка записи, бухгалтеру она закрыта (как и
    # booking.update через authorize_role).
    if session_data["role"] not in {"admin", "owner"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Validate: if not outsource, must have at least one worker
    if not payload.isOutsource and not payload.workers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нужно выбрать хотя бы одного мастера или отметить услугу как аутсорс"
        )

    _ensure_worker_percent_cap(payload.workers)

    booking = booking_changes.lock_booking(db, booking_id, editing_services=True)

    if (payload.priceMode or "add") == "subtract":

        existing_subtract = sum(

            asvc.price for asvc in (booking.additional_services or [])

            if asvc.price_mode == "subtract"

        )

        _ensure_subtract_fits_net(db, booking, existing_subtract + (payload.price or 0))

    asvc = BookingAdditionalService(

        id=str(uuid4()),

        booking_id=booking_id,

        service_id=payload.serviceId,

        name=payload.name,

        price=payload.price,

        duration=payload.duration,

        status="pending",

        price_mode=payload.priceMode or "add",

        is_outsource=payload.isOutsource,

        outsource_amount=payload.outsourceAmount,

        outsourcer_id=_resolve_outsourcer_id(db, payload.outsourcerId) if payload.isOutsource else None,

        created_at=_now(),

    )

    if not payload.isOutsource:

        for w in payload.workers:

            asvc.worker_links.append(

                AdditionalServiceWorker(

                    worker_id=w.workerId,

                    worker_name=w.workerName,

                    percent=clamp_worker_percent(w.percent),

                    pay_type=w.payType or "percent",

                    fixed_amount=w.fixedAmount,

                )

            )
    _ensure_extra_outsource_fits(asvc)
    db.add(asvc)
    if not payload.isOutsource:

        _notify_workers_about_additional_service(db, booking, asvc)

    if (payload.priceMode or "add") != "subtract":

        booking.price = (booking.price or 0) + payload.price

    booking.duration = (booking.duration or 0) + payload.duration

    # Доп к уже завершённой записи: вклады копилки/доли — по новому сплиту.
    _resync_completed_booking_money(db, booking)

    _commit_booking(db, booking, background_tasks)
    return _booking_payload_for_response(db, booking)





@app.delete(

    "/api/bookings/{booking_id}/additional-services/{additional_service_id}",

    response_model=BookingPayload,

)

def remove_booking_additional_service(

    booking_id: str,

    additional_service_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> BookingPayload:

    if session_data["role"] not in {"admin", "owner"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    booking = booking_changes.lock_booking(db, booking_id, editing_services=True)

    asvc = db.get(BookingAdditionalService, additional_service_id)

    if asvc is None or asvc.booking_id != booking_id:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Additional service not found"

        )

    if asvc.price_mode != "subtract":
        booking.price = max(0, (booking.price or 0) - asvc.price)

    booking.duration = max(0, (booking.duration or 0) - asvc.duration)

    db.delete(asvc)

    # Удаление допа у завершённой записи: его вклад уходит, основной — по новой цене.
    _resync_completed_booking_money(db, booking)
    _commit_booking(db, booking)

    return _booking_payload_for_response(db, booking)


@app.patch(
    "/api/bookings/{booking_id}/additional-services/{additional_service_id}",
    response_model=BookingPayload,
)

def update_booking_additional_service(
    booking_id: str,
    additional_service_id: str,
    payload: UpdateAdditionalServiceRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingPayload:
    if session_data["role"] not in {"admin", "owner"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    # Validate: if explicitly setting outsource=false with empty workers, reject
    if payload.isOutsource is False and payload.workers is not None and not payload.workers:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нужно выбрать хотя бы одного мастера или отметить услугу как аутсорс"
        )

    booking = booking_changes.lock_booking(db, booking_id, editing_services=True)

    asvc = db.get(BookingAdditionalService, additional_service_id)
    if asvc is None or asvc.booking_id != booking_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Additional service not found"
        )

    if payload.isOutsource is not None:
        asvc.is_outsource = payload.isOutsource
        if payload.isOutsource:
            asvc.worker_links.clear()
        else:
            asvc.outsourcer_id = None
    if payload.outsourceAmount is not None:
        asvc.outsource_amount = payload.outsourceAmount
    if payload.outsourcerId is not None and asvc.is_outsource:
        asvc.outsourcer_id = _resolve_outsourcer_id(db, payload.outsourcerId, current_id=asvc.outsourcer_id)

    if payload.workers is not None:
        _ensure_worker_percent_cap(payload.workers)
        asvc.worker_links.clear()
        if not asvc.is_outsource:
            for w in payload.workers:
                asvc.worker_links.append(
                    AdditionalServiceWorker(
                        worker_id=w.workerId,
                        worker_name=w.workerName,
                        percent=clamp_worker_percent(w.percent),
                        pay_type=w.payType or "percent",
                        fixed_amount=w.fixedAmount,
                    )
                )

    if payload.name is not None:
        asvc.name = payload.name
    if payload.duration is not None:
        booking.duration = max(0, (booking.duration or 0) - asvc.duration + payload.duration)
        asvc.duration = payload.duration
    if payload.price is not None or payload.priceMode is not None:
        new_mode = payload.priceMode or asvc.price_mode
        new_price = payload.price if payload.price is not None else asvc.price
        new_subtract = sum(
            (new_price if a.id == asvc.id else a.price)
            for a in (booking.additional_services or [])
            if (new_mode if a.id == asvc.id else a.price_mode) == "subtract"
        )
        _ensure_subtract_fits_net(db, booking, new_subtract)
        old_effect = 0 if asvc.price_mode == "subtract" else asvc.price
        new_mode = payload.priceMode or asvc.price_mode
        new_price = payload.price if payload.price is not None else asvc.price
        new_effect = 0 if new_mode == "subtract" else new_price
        booking.price = max(0, (booking.price or 0) - old_effect + new_effect)
    if payload.price is not None:
        asvc.price = payload.price
    if payload.priceMode is not None:
        asvc.price_mode = payload.priceMode
    _ensure_extra_outsource_fits(asvc)

    # Правка допа у завершённой записи: вклады копилки/доли — по новому сплиту.
    _resync_completed_booking_money(db, booking)
    _commit_booking(db, booking)

    return _booking_payload_for_response(db, booking)


@app.post("/api/notifications", response_model=NotificationPayload)

def create_notification(

    payload: NotificationCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> NotificationPayload:

    if session_data["role"] not in {"admin", "worker", "owner", "accountant"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "worker":

        if payload.recipientRole != "client" or not payload.recipientId:

            raise HTTPException(

                status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden"

            )

        assigned_booking = db.scalar(

            select(Booking)

            .join(Booking.worker_links)

            .where(

                BookingWorker.worker_id == session_data["actorId"],

                Booking.deleted_at.is_(None),

                Booking.client_id == payload.recipientId,

                Booking.status.in_(tuple(BOOKING_WORKER_MESSAGE_STATUSES)),

            )

        )

        if assigned_booking is None:

            raise HTTPException(

                status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden"

            )

    notification = Notification(

        id=f"n-{uuid4()}",

        recipient_role=payload.recipientRole,

        recipient_id=payload.recipientId,

        message=payload.message,

        read=payload.read,

        created_at=_now(),

    )

    db.add(notification)

    db.commit()

    db.refresh(notification)

    return _notification_payload(notification)





@app.patch(

    "/api/notifications/{notification_id}/read", response_model=NotificationPayload

)

def mark_notification_read(

    notification_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> NotificationPayload:

    notification = db.get(Notification, notification_id)

    if notification is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found"

        )

    allowed_recipient_roles = {session_data["role"]}

    if session_data["role"] == "accountant":

        allowed_recipient_roles.add("admin")

    if notification.recipient_role not in allowed_recipient_roles:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if (

        session_data["role"] in {"client", "worker"}

        and notification.recipient_id != session_data["actorId"]

    ):

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] in {

        "admin",

        "accountant",

    } and notification.recipient_id not in {None, session_data["actorId"]}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "owner" and notification.recipient_id not in {

        None,

        session_data["actorId"],

    }:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    notification.read = True

    db.commit()

    db.refresh(notification)

    return _notification_payload(notification)





@app.post("/api/notifications/read-all", response_model=GenericMessage)

def mark_all_notifications_read(

    payload: ReadAllNotificationsRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    if payload.role != session_data["role"]:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    

    # В общей ленте отмечаем только сообщения роли, от которой пришёл запрос.
    db.execute(
        sa_update(Notification)
        .where(
            Notification.recipient_role == payload.role,
            _notification_recipient_filter(payload.role, session_data["actorId"]),
            Notification.read.is_(False),
        )
        .values(read=True)
    )

    db.commit()

    return GenericMessage(message="ok")





@app.get("/api/notifications", response_model=list[NotificationPayload])
def list_my_notifications(session_data: dict = Depends(_require_session), db: Session = Depends(get_db)) -> list[NotificationPayload]:
    return _visible_notifications(db, session_data["role"], session_data["actorId"])


def _active_master_recipients(db: Session) -> list[StaffUser]:
    return list(db.scalars(select(StaffUser).where(StaffUser.active.is_(True), or_(StaffUser.role == "worker", _owner_master_condition())).order_by(StaffUser.name.asc(), StaffUser.id.asc())).all())


@app.post("/api/broadcasts/workers", response_model=WorkerBroadcastResponse)
def broadcast_to_workers(payload: WorkerBroadcastRequest, session_data: dict = Depends(_require_session), db: Session = Depends(get_db)) -> WorkerBroadcastResponse:
    if session_data["role"] not in {"owner", "admin"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    text = (payload.message or "").strip()
    if not text:
        raise HTTPException(status_code=422, detail="Пустое сообщение")
    if len(text) > 2000:
        raise HTTPException(status_code=422, detail="Сообщение слишком длинное (макс. 2000)")
    sender = str(session_data.get("displayName") or "Владелец").strip() or "Владелец"
    eligible = {worker.id: worker for worker in _active_master_recipients(db)}
    if not eligible:
        raise HTTPException(status_code=404, detail="Нет активных мастеров для рассылки")
    if payload.workerIds is None:
        recipients = list(eligible.values())
        scope_label = "всем мастерам"
    else:
        seen: list[str] = []
        for raw_id in payload.workerIds:
            candidate = str(raw_id or "").strip()
            if candidate and candidate not in seen:
                seen.append(candidate)
        if not seen:
            raise HTTPException(status_code=422, detail="Выберите хотя бы одного мастера")
        if len(seen) > 50:
            raise HTTPException(status_code=422, detail="Слишком много получателей (макс. 50)")
        invalid = [candidate for candidate in seen if candidate not in eligible]
        if invalid:
            raise HTTPException(status_code=422, detail="Выбраны недоступные мастера")
        recipients = [eligible[candidate] for candidate in seen]
        scope_label = f"выбранным мастерам ({len(recipients)})" if len(recipients) != len(eligible) else "всем мастерам"
    inbox_text = f"📢🔥👑 от {sender}: {text} ✨"
    tg_text = f"📢🔥👑 Сообщение от {sender} ({scope_label}):\n✨ {text} ✨"
    telegram_sent = 0
    for worker in recipients:
        db.add(Notification(id=f"n-{uuid4()}", recipient_role="worker", recipient_id=worker.id, message=inbox_text, read=False, created_at=_now()))
    db.commit()
    for worker in recipients:
        chat_id = (_safe_text(getattr(worker, "telegram_chat_id", ""))).strip()
        if not chat_id:
            continue
        _send_telegram_safe(chat_id, tg_text)
        telegram_sent += 1
    count = len(recipients)
    if count % 10 == 1 and count % 100 != 11:
        who = "мастеру"
    else:
        who = "мастерам"
    return WorkerBroadcastResponse(delivered=count, telegramSent=telegram_sent, message=f"Отправлено {count} {who}", recipientIds=[worker.id for worker in recipients])


def _claim_tag(notification_id: str, worker_id: str, action: str) -> str:
    return f"[task:{action}:{notification_id}:{worker_id}]"


def _already_reported(db: Session, tag: str) -> bool:
    row = db.scalar(select(Notification.id).where(Notification.message.like(f"%{tag}%")).limit(1))
    return row is not None


@app.post("/api/notifications/{notification_id}/take-to-work", response_model=NotificationPayload)
def take_notification_to_work(notification_id: str, session_data: dict = Depends(_require_session), db: Session = Depends(get_db)) -> NotificationPayload:
    if session_data["role"] not in {"worker", "owner"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    actor_id = session_data["actorId"]
    notification = db.get(Notification, notification_id)
    if notification is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    if notification.recipient_role != "worker" or notification.recipient_id != actor_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    worker = db.get(StaffUser, actor_id)
    worker_name = (worker.name if worker and worker.name else str(session_data.get("displayName") or "Мастер")).strip()
    raw = (notification.message or "").strip()
    short = raw if len(raw) <= 300 else raw[:300] + "…"
    tag = _claim_tag(notification.id, actor_id, "take")
    notification.read = True
    if not _already_reported(db, tag):
        report = f"🔧 {worker_name} взял(а) в работу: {short} {tag}"
        db.add(Notification(id=f"n-{uuid4()}", recipient_role="owner", recipient_id=None, message=report, read=False, created_at=_now()))
        db.add(Notification(id=f"n-{uuid4()}", recipient_role="admin", recipient_id=None, message=report, read=False, created_at=_now()))
        db.commit()
        tg_report = f"🔧 {worker_name} взял(а) в работу:\n{short}"
        for owner in db.scalars(select(StaffUser).where(StaffUser.role == "owner", StaffUser.active.is_(True))).all():
            _send_telegram_safe((_safe_text(owner.telegram_chat_id)).strip() or None, tg_report)
        for admin in db.scalars(select(StaffUser).where(StaffUser.role == "admin", StaffUser.active.is_(True))).all():
            _send_telegram_safe((_safe_text(admin.telegram_chat_id)).strip() or None, tg_report)
    else:
        db.commit()
    db.refresh(notification)
    return _notification_payload(notification)


@app.post("/api/notifications/{notification_id}/complete", response_model=NotificationPayload)
def complete_notification_task(notification_id: str, session_data: dict = Depends(_require_session), db: Session = Depends(get_db)) -> NotificationPayload:
    if session_data["role"] not in {"worker", "owner"}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    actor_id = session_data["actorId"]
    notification = db.get(Notification, notification_id)
    if notification is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    if notification.recipient_role != "worker" or notification.recipient_id != actor_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    worker = db.get(StaffUser, actor_id)
    worker_name = (worker.name if worker and worker.name else str(session_data.get("displayName") or "Мастер")).strip()
    raw = (notification.message or "").strip()
    short = raw if len(raw) <= 300 else raw[:300] + "…"
    tag = _claim_tag(notification.id, actor_id, "done")
    notification.read = True
    if not _already_reported(db, tag):
        report = f"✅ {worker_name} выполнил(а): {short} {tag}"
        db.add(Notification(id=f"n-{uuid4()}", recipient_role="owner", recipient_id=None, message=report, read=False, created_at=_now()))
        db.add(Notification(id=f"n-{uuid4()}", recipient_role="admin", recipient_id=None, message=report, read=False, created_at=_now()))
        db.commit()
        tg_report = f"✅ {worker_name} выполнил(а):\n{short}"
        for owner in db.scalars(select(StaffUser).where(StaffUser.role == "owner", StaffUser.active.is_(True))).all():
            _send_telegram_safe((_safe_text(owner.telegram_chat_id)).strip() or None, tg_report)
        for admin in db.scalars(select(StaffUser).where(StaffUser.role == "admin", StaffUser.active.is_(True))).all():
            _send_telegram_safe((_safe_text(admin.telegram_chat_id)).strip() or None, tg_report)
    else:
        db.commit()
    db.refresh(notification)
    return _notification_payload(notification)


def _assign_stock_category(db: Session, item: StockItem, data: dict) -> None:
    if "categoryId" not in data:
        if "category" in data:
            # Старые клиенты отправляли только текст, без идентификатора.
            label = (data["category"] or "").strip()
            if label != item.category:
                item.category_id = None
            item.category = label
        return
    key = (data["categoryId"] or "").strip()
    if not key:
        item.category_id, item.category = None, ""
        return
    category = db.get(StockCategory, key, with_for_update=True, populate_existing=True)
    if category is None:
        raise HTTPException(422, "Категория не найдена. Обновите список категорий.")
    item.category_id, item.category = category.id, category.name


@app.post("/api/stock-items/lookup", response_model=StockItemPayload)
def lookup_stock_receipt(
    payload: StockItemCreateRequest,
    session_data: dict = Depends(_require_session), db: Session = Depends(get_db),
) -> StockItemPayload:
    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})
    return _stock_payload(lookup_saved(db, StockItem, payload, session_data))


@app.post("/api/stock-items", response_model=StockItemPayload)

def create_stock_item(

    payload: StockItemCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> StockItemPayload:

    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})

    key, fingerprint = request_identity(payload, session_data)
    if key:
        current = db.scalar(select(StockItem).where(StockItem.op_key == key))
        if current:
            check_replay(current, fingerprint)
            return _stock_payload(current)
    item = StockItem(
        id=f"st-{uuid4()}",
        name=payload.name,
        qty=payload.qty,
        unit=payload.unit,
        unit_price=payload.unitPrice,
        category="", op_key=key, op_fingerprint=fingerprint,
    )
    _assign_stock_category(db, item, payload.model_dump(exclude_unset=True))
    db.add(item)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        if key:
            current = _find_by_op_key(db, StockItem, key)
            if current is not None:
                check_replay(current, fingerprint)
                return _stock_payload(current)
        raise
    db.refresh(item)

    return _stock_payload(item)





@app.patch("/api/stock-items/{item_id}", response_model=StockItemPayload)

def update_stock_item(

    item_id: str,

    payload: StockItemUpdateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> StockItemPayload:

    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})

    _lock_money_record(db, StockItem, item_id)
    item = db.get(StockItem, item_id, populate_existing=True)

    if item is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found"

        )

    data = payload.model_dump(exclude_unset=True)

    _assign_stock_category(db, item, data)
    for field, column in (("unitPrice", "unit_price"), ("name", "name"), ("unit", "unit"), ("qty", "qty")):
        if field in data:
            if data[field] is None:
                raise HTTPException(422, "Обязательное поле товара не может быть пустым.")
            setattr(item, column, data[field])

    db.commit()

    db.refresh(item)

    return _stock_payload(item)





@app.post("/api/stock-items/{item_id}/write-off", response_model=StockItemPayload)

def write_off_stock(

    item_id: str,

    payload: StockWriteOffRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> StockItemPayload:

    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})

    _lock_money_record(db, StockItem, item_id)
    item = db.get(StockItem, item_id)

    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found"
        )

    actual_qty = min(max(0.0, item.qty), payload.qty)
    if not actual_qty:
        return _stock_payload(item)
    item.qty -= actual_qty
    total_cost = money(Decimal(str(actual_qty)) * item.unit_price)

    db.add(StockWriteOff(
        id=f"swo-{uuid4()}",
        stock_item_id=item.id,
        stock_item_name=item.name,
        qty=actual_qty,
        unit=item.unit,
        unit_price=item.unit_price,
        total_cost=total_cost,
        source="manual",
        created_at=_now(),
    ))

    db.commit()

    db.refresh(item)

    return _stock_payload(item)


@app.get("/api/stock/write-off-history", response_model=list[StockWriteOffPayload])
def get_write_off_history(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[StockWriteOffPayload]:
    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})
    rows = db.scalars(
        select(StockWriteOff).where(StockWriteOff.deleted_at.is_(None)).order_by(StockWriteOff.created_at.desc()).limit(200)
    ).all()
    return [
        StockWriteOffPayload(
            id=r.id,
            stockItemId=r.stock_item_id,
            stockItemName=r.stock_item_name,
            qty=r.qty,
            unit=r.unit,
            unitPrice=float(r.unit_price),
            totalCost=float(r.total_cost),
            source=r.source,
            bookingId=r.booking_id,
            bookingService=r.booking_service,
            bookingClientName=r.booking_client_name,
            bookingDate=r.booking_date,
            bookingWorkerNames=r.booking_worker_names,
            note=r.note,
            createdAt=r.created_at.isoformat() if r.created_at else "",
        )
        for r in rows
    ]


@app.delete("/api/stock-items/{item_id}", response_model=GenericMessage)

def delete_stock_item(

    item_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})

    item = db.get(StockItem, item_id)

    if item is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Stock item not found"

        )

    name = item.name

    db.delete(item)

    db.commit()

    return GenericMessage(message=f"Товар «{name}» удалён")





@app.get("/api/shift-checklists", response_model=list[ShiftChecklistPayload])

def list_shift_checklists(

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[ShiftChecklistPayload]:

    _ensure_staff_role(session_data, {"owner", "admin", "worker", "accountant"})

    entries = _shift_checklists_state(db)

    if session_data["role"] == "worker":

        entries = [

            entry

            for entry in entries

            if entry.get("workerId") == session_data["actorId"]

        ]

    return [

        _shift_checklist_payload(entry)

        for entry in sorted(

            entries, key=lambda item: str(item.get("createdAt") or ""), reverse=True

        )

    ]





@app.post("/api/shift-checklists", response_model=ShiftChecklistPayload)

def submit_shift_checklist(

    payload: ShiftChecklistSubmitRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ShiftChecklistPayload:

    _ensure_staff_role(session_data, {"worker"})

    worker = db.get(StaffUser, session_data["actorId"])

    if worker is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Сотрудник не найден"

        )

    stock_items = _chemistry_stock_items(db)

    previous_entries = _shift_checklists_state(db)

    previous_start = _latest_shift_checklist_entry(previous_entries, worker.id, "start")

    previous_start_map = {

        str(item.get("stockItemId")): int(item.get("actualQty") or 0)

        for item in (previous_start or {}).get("items", [])

        if isinstance(item, dict)

    }

    submitted_map = {item.stockItemId: item.actualQty for item in payload.items}

    checklist_items: list[dict[str, Any]] = []

    for stock_item in stock_items:

        actual_qty = float(submitted_map.get(stock_item.id, stock_item.qty))

        checklist_items.append(

            {

                "stockItemId": stock_item.id,

                "name": stock_item.name,

                "unit": stock_item.unit,

                "actualQty": actual_qty,

                "startQty": previous_start_map.get(stock_item.id)

                if payload.phase == "end"

                else stock_item.qty,

                "endQty": actual_qty if payload.phase == "end" else None,

            }

        )

    entry = {

        "id": f"shift-{uuid4()}",

        "workerId": worker.id,

        "workerName": worker.name,

        "phase": payload.phase,

        "note": payload.note.strip(),

        "createdAt": _serialize_state_datetime(_now()),

        "items": checklist_items,

    }

    previous_entries.append(entry)

    _upsert_setting(db, SHIFT_CHECKLISTS_KEY, previous_entries[-200:])

    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="owner",

            recipient_id=None,

            message=f"Мастер {worker.name} заполнил чек-лист {('начала' if payload.phase == 'start' else 'закрытия')} смены.",

            read=False,

            created_at=_now(),

        )

    )

    db.commit()

    return _shift_checklist_payload(entry)





@app.get(

    "/api/admin/shift-inspections", response_model=list[AdminShiftInspectionPayload]

)

def list_admin_shift_inspections(

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[AdminShiftInspectionPayload]:

    _ensure_staff_role(session_data, {"owner", "admin"})

    entries = _admin_shift_inspections_state(db)

    if session_data["role"] == "admin":

        entries = [

            entry

            for entry in entries

            if entry.get("adminId") == session_data["actorId"]

        ]

    return [

        _admin_shift_inspection_payload(entry)

        for entry in sorted(

            entries, key=lambda item: str(item.get("createdAt") or ""), reverse=True

        )

    ]





@app.get("/api/admin/shift-inspections/{inspection_id}/photo")

def get_admin_shift_inspection_photo(

    inspection_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> Response:

    _ensure_staff_role(session_data, {"owner", "admin"})

    entry = next(

        (

            item

            for item in _admin_shift_inspections_state(db)

            if item.get("id") == inspection_id

        ),

        None,

    )

    if entry is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Чек-лист смены не найден"

        )

    if (

        session_data["role"] == "admin"

        and entry.get("adminId") != session_data["actorId"]

    ):

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Нет доступа к фото этой смены",

        )

    raw_photo = str(entry.get("floorPhotoUrl") or "").strip()

    if not raw_photo:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND,

            detail="Фото открытия смены не найдено",

        )

    mime_type, content = _decode_data_url_image(raw_photo)

    return Response(

        content=content,

        media_type=mime_type,

        headers={"Cache-Control": "private, max-age=300"},

    )





@app.post("/api/admin/shift-inspections", response_model=AdminShiftInspectionPayload)

def submit_admin_shift_inspection(

    payload: AdminShiftInspectionSubmitRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> AdminShiftInspectionPayload:

    _ensure_staff_role(session_data, {"admin"})

    admin = db.get(StaffUser, session_data["actorId"])

    if admin is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Администратор не найден"

        )

    _decode_data_url_image(payload.floorPhotoUrl)

    if not payload.clothsReady:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Подтвердите наличие чистых тряпок",

        )



    supply_checks = {item.stockItemId: item.checked for item in payload.supplies}

    supplies = _admin_shift_inspection_supplies(db)

    supplies_payload = [

        {

            "stockItemId": str(item.get("stockItemId") or ""),

            "name": str(item.get("name") or ""),

            "category": str(item.get("category") or ""),

            "unit": str(item.get("unit") or ""),

            "qty": float(item.get("qty") or 0),

            "checked": bool(

                supply_checks.get(str(item.get("stockItemId") or ""), False)

            ),

        }

        for item in supplies

    ]



    worker_checks = {item.workerId: item.checked for item in payload.masters}

    masters = db.scalars(

        select(StaffUser)

        .where(StaffUser.role == "worker", StaffUser.active.is_(True))

        .order_by(StaffUser.name.asc())

    ).all()

    masters_payload = [

        {

            "workerId": worker.id,

            "workerName": worker.name,

            "checked": bool(worker_checks.get(worker.id, False)),

        }

        for worker in masters

    ]

    if not any(item["checked"] for item in masters_payload):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Отметьте мастеров на смене"

        )



    entries = _admin_shift_inspections_state(db)

    entry = {

        "id": f"admin-shift-{uuid4()}",

        "adminId": admin.id,

        "adminName": admin.name,

        "status": "pending",

        "createdAt": _serialize_state_datetime(_now()),

        "reviewedAt": None,

        "floorPhotoUrl": payload.floorPhotoUrl.strip(),

        "clothsReady": payload.clothsReady,

        "suppliesChecked": any(item["checked"] for item in supplies_payload),

        "note": payload.note.strip(),

        "issueNote": "",

        "ownerDecisionBy": None,

        "supplies": supplies_payload,

        "masters": masters_payload,

    }

    entries.append(entry)

    _upsert_setting(db, ADMIN_SHIFT_INSPECTIONS_KEY, entries[-200:])

    _notify_owner_about_admin_shift(db, entry)

    db.commit()

    return _admin_shift_inspection_payload(entry)





@app.post(

    "/api/admin/shift-inspections/{inspection_id}/review",

    response_model=AdminShiftInspectionPayload,

)

def review_admin_shift_inspection(

    inspection_id: str,

    payload: AdminShiftInspectionReviewRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> AdminShiftInspectionPayload:

    _ensure_staff_role(session_data, {"owner"})

    return _apply_admin_shift_review(

        db,

        inspection_id,

        action=payload.action,

        issue_note=payload.issueNote,

        owner_actor_id=session_data["actorId"],

    )




@app.post("/api/owner/shift-openings", response_model=AdminShiftInspectionPayload)

def open_shift_for_masters(

    payload: OwnerShiftOpeningRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> AdminShiftInspectionPayload:

    """Владелец открывает смену для мастеров без фото-чеклиста.

    Запись сразу сохраняется как подтверждённая (владелец — финальный

    решающий), попадает в посещаемость мастеров и общий список смен.

    """

    _ensure_staff_role(session_data, {"owner"})

    owner = db.get(StaffUser, session_data["actorId"])

    if owner is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Владелец не найден"

        )

    requested_ids = set(payload.masterIds)

    if not requested_ids:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Отметьте мастеров на смене"

        )

    masters = db.scalars(

        select(StaffUser)

        .where(StaffUser.role == "worker", StaffUser.active.is_(True))

        .order_by(StaffUser.name.asc())

    ).all()

    selected_ids = {worker.id for worker in masters} & requested_ids

    if not selected_ids:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Отметьте мастеров на смене"

        )

    masters_payload = [

        {

            "workerId": worker.id,

            "workerName": worker.name,

            "checked": worker.id in selected_ids,

        }

        for worker in masters

    ]

    entries = _admin_shift_inspections_state(db)

    now_iso = _serialize_state_datetime(_now())

    entry = {

        "id": f"owner-shift-{uuid4()}",

        "adminId": owner.id,

        "adminName": owner.name,

        "status": "approved",

        "createdAt": now_iso,

        "reviewedAt": now_iso,

        "floorPhotoUrl": "",

        "clothsReady": False,

        "suppliesChecked": False,

        "note": payload.note.strip(),

        "issueNote": "",

        "ownerDecisionBy": owner.id,

        "supplies": [],

        "masters": masters_payload,

    }

    entries.append(entry)

    _upsert_setting(db, ADMIN_SHIFT_INSPECTIONS_KEY, entries[-200:])

    db.commit()

    return _admin_shift_inspection_payload(entry)





@app.post("/api/expenses", response_model=ExpensePayload)

def create_expense(

    payload: ExpenseCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ExpensePayload:

    _ensure_staff_role(session_data, {"owner", "accountant"})

    op_key, fingerprint = request_identity(payload, session_data)

    if op_key:

        # T3: повтор POST с тем же ключом — replay (по образцу Piggy/Payroll).
        existing_expense = db.scalar(select(Expense).where(Expense.op_key == op_key))

        if existing_expense is not None:
            check_replay(existing_expense, fingerprint)

            return _expense_payload(existing_expense)

    expense = Expense(

        id=f"e-{uuid4()}",

        title=payload.title,

        amount=payload.amount,

        category=payload.category,

        date=payload.date,

        note=payload.note,

        resource_group=payload.resourceGroup,

        op_key=op_key, op_fingerprint=fingerprint,

    )

    db.add(expense)

    try:

        # T3: форсируем проверку op_key до sync_expense_piggy_transaction,
        # чьи SELECT иначе размазали бы IntegrityError через autoflush.
        db.flush()

    except IntegrityError:

        db.rollback()

        if op_key:

            winner = _find_by_op_key(db, Expense, op_key)

            if winner is not None:
                check_replay(winner, fingerprint)

                return _expense_payload(winner)

        raise

    sync_expense_piggy_transaction(db, expense)

    db.commit()

    db.refresh(expense)

    return _expense_payload(expense)





def _check_payroll_budget_amount(amount: Decimal) -> None:
    # Тот же контракт, что у прямой операции в ведомости.
    if amount != amount.to_integral_value():
        raise HTTPException(status_code=422, detail="Сумма зарплатной операции должна быть в целых рублях")


def _check_piggy_debt_reduction(db: Session, worker_id: str, reduction: Decimal) -> None:
    """Проверить изменение до записи новых сумм, под той же блокировкой, что и /repay."""
    if reduction <= 0:
        return
    _lock_money_record(db, StaffUser, worker_id)
    debt = _piggy_debts(db, worker_id).get(worker_id)
    available = max(Decimal(0), debt.total) if debt else Decimal(0)
    if reduction > available:
        raise HTTPException(
            status_code=409,
            detail=f"Изменение приведёт к переплате. Остаток долга копилки: {available} ₽",
        )


@app.patch("/api/expenses/{expense_id}", response_model=ExpensePayload)

def update_expense(

    expense_id: str,

    payload: ExpenseUpdateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ExpensePayload:

    _ensure_staff_role(session_data, {"owner", "accountant"})

    _lock_money_record(db, Expense, expense_id)
    expense = db.get(Expense, expense_id)

    if expense is None or expense.deleted_at is not None:

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Расход не найден")

    if is_material_expense(expense) and any(
        value is not None and value != previous
        for value, previous in (
            (payload.amount, expense.amount), (payload.category, expense.category),
            (payload.date, expense.date), (payload.resourceGroup, expense.resource_group),
        )
    ):
        raise HTTPException(409, "Расход связан со складским списанием. Измените стоимость материалов в записи.")

    linked_entry = db.scalar(
        select(PayrollEntry).where(PayrollEntry.deleted_at.is_(None), PayrollEntry.expense_id == expense.id).limit(1)
    )
    if payload.amount is not None:
        repayment = db.scalar(select(PiggyBankTransaction).where(
            PiggyBankTransaction.expense_id == expense.id,
            PiggyBankTransaction.transaction_type == "debt_repayment",
            PiggyBankTransaction.deleted_at.is_(None),
        ))
        if repayment is not None and repayment.spent_by_id:
            _check_piggy_debt_reduction(db, repayment.spent_by_id, payload.amount - abs(repayment.amount))
        elif linked_entry is not None and linked_entry.kind == PIGGY_OWN_EXPENSE_KIND:
            _check_piggy_debt_reduction(db, linked_entry.worker_id, expense.amount - payload.amount)
        elif linked_entry is not None and linked_entry.is_owner_distribution:
            if linked_entry.amount != payload.amount:
                raise HTTPException(status_code=409, detail="Сумма выплаты владельцу уже распределена по долям")
        elif linked_entry is not None:
            _check_payroll_budget_amount(payload.amount)

    if payload.title is not None:

        expense.title = payload.title

    if payload.amount is not None:

        expense.amount = payload.amount

    if payload.category is not None:

        expense.category = payload.category

    if payload.date is not None:

        expense.date = payload.date

    if "note" in payload.model_fields_set:

        expense.note = payload.note

    if payload.resourceGroup is not None:

        expense.resource_group = payload.resourceGroup

    # Обратная синхронизация: прямое редактирование расхода бюджета обновляет
    # связанную зарплатную операцию (иначе бюджет и ведомость расходятся).
    if linked_entry is not None:
        if payload.amount is not None:
            linked_entry.amount = abs(expense.amount)
        if payload.date is not None:
            linked_entry.entry_date = expense.date

    sync_expense_piggy_transaction(db, expense)

    db.commit()

    db.refresh(expense)

    return _expense_payload(expense, _repayment_expense_ids(db))





@app.get("/api/owner/incomes", response_model=list[IncomePayload])

def list_incomes(

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[IncomePayload]:

    _ensure_staff_role(session_data, {"owner", "admin"})

    incomes = db.scalars(

        select(Income).where(Income.deleted_at.is_(None)).order_by(Income.created_at.desc())

    ).all()

    return [

        IncomePayload(

            id=income.id,

            amount=float(money(income.amount)),

            source=income.source,

            note=income.note,

            createdById=income.created_by_id,

            date=income.date,

            resourceGroup=income.resource_group,

            createdAt=income.created_at,

        )

        for income in incomes

    ]





@app.post("/api/owner/incomes", response_model=IncomePayload, status_code=status.HTTP_201_CREATED)

def create_income(

    payload: IncomeCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> IncomePayload:

    _ensure_staff_role(session_data, {"owner", "admin"})

    op_key, fingerprint = request_identity(payload, session_data)

    if op_key:

        # T3: повтор POST с тем же ключом — replay.
        existing_income = db.scalar(select(Income).where(Income.op_key == op_key))

        if existing_income is not None:
            check_replay(existing_income, fingerprint)

            return _income_payload(existing_income)

    income = Income(

        id=str(uuid4()),

        amount=payload.amount,

        source=payload.source,

        note=payload.note,

        created_by_id=session_data["actorId"],

        date=payload.date,

        resource_group=payload.resourceGroup,

        op_key=op_key, op_fingerprint=fingerprint,

        created_at=_now(),

    )

    db.add(income)

    try:

        db.flush()

    except IntegrityError:

        # T3: гонка двух POST с одним ключом — возвращаем победителя.
        db.rollback()

        if op_key:

            winner = _find_by_op_key(db, Income, op_key)

            if winner is not None:
                check_replay(winner, fingerprint)

                return _income_payload(winner)

        raise

    db.commit()

    db.refresh(income)

    return IncomePayload(

        id=income.id,

        amount=float(money(income.amount)),

        source=income.source,

        note=income.note,

        createdById=income.created_by_id,

        date=income.date,

        resourceGroup=income.resource_group,

        createdAt=income.created_at,

    )





@app.patch("/api/owner/incomes/{income_id}", response_model=IncomePayload)

def update_income(

    income_id: str,

    payload: IncomeUpdateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> IncomePayload:

    _ensure_staff_role(session_data, {"owner"})

    _lock_money_record(db, Income, income_id)
    income = db.get(Income, income_id)

    if income is None or income.deleted_at is not None:

        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Доход не найден")

    if payload.amount is not None:

        income.amount = payload.amount

    if payload.source is not None:

        income.source = payload.source

    if "note" in payload.model_fields_set:

        income.note = payload.note

    if payload.date is not None:

        income.date = payload.date

    if payload.resourceGroup is not None:

        income.resource_group = payload.resourceGroup

    # Обратная синхронизация: прямое редактирование дохода бюджета обновляет
    # связанную зарплатную операцию (иначе бюджет и ведомость расходятся).
    # deduction хранит положительную сумму; отрицательная корректировка —
    # отрицательную (доход зеркалится с abs()).
    linked_entry = db.scalar(
        select(PayrollEntry).where(PayrollEntry.deleted_at.is_(None), PayrollEntry.income_id == income.id).limit(1)
    )
    if linked_entry is not None:
        if payload.amount is not None:
            _check_payroll_budget_amount(payload.amount)
            linked_entry.amount = -abs(income.amount) if linked_entry.kind == "adjustment" else abs(income.amount)
        if payload.date is not None:
            linked_entry.entry_date = income.date

    db.commit()

    db.refresh(income)

    return IncomePayload(

        id=income.id,

        amount=float(money(income.amount)),

        source=income.source,

        note=income.note,

        createdById=income.created_by_id,

        date=income.date,

        resourceGroup=income.resource_group,

        createdAt=income.created_at,

    )





# ---------------------------------------------------------------------------

# Piggy Bank Endpoints

# ---------------------------------------------------------------------------



def _piggy_not_counted_items(
    db: Session,
    *,
    booking_id: str | None,
    completed_bookings: Sequence[Booking],
    catalog: SplitCatalog,
    tx_bookings: dict[str, Booking],
    complaints_by_worker: dict[str, list],
    all_txs: Sequence[PiggyBankTransaction],
    is_live_deposit: Callable[[Any], bool],
    bucket_tx_types: AbstractSet[str],
    groups: tuple[str, ...],
) -> list[PiggyNotCountedItem]:
    """Блок «Не в копилке» для сверки копилки с кассой.

    unpaid — запись завершена, но не «Оплачено»: вклада нет. Сумма — то, что
      ляжет при оплате (живой сплит и банки как в _process_piggy_bank_for_booking).
    cancelled — вклад есть, но запись отменили после оплаты: в баланс не входит.
    after_adjust — проводка создана ПОСЛЕ последней корректировки своей группы,
      но датой не позже её: могла задвоиться с прошлым подсчётом кассы.
    Фильтр по датам не применяется — баланс копилки всегда за всё время.
    unpaid/cancelled — только с даты ПЕРВОЙ корректировки группы (первая
    сверка с кассой): более старые записи к нынешней кассе отношения не имеют,
    а их «Оплачено» задним числом раздуло бы копилку. Нет корректировок — без отсечки.
    Баланс этот блок не меняет; ошибка здесь не роняет копилку.
    """

    def _day(value: str | None) -> date | None:
        return _parse_date(value.strip()) if value and value.strip() else None

    def _ts(obj: Any) -> datetime:
        ca = getattr(obj, "created_at", None)
        # aware/naive вперемешку не сравниваются — как _created_key в копилке.
        return ca.replace(tzinfo=None) if isinstance(ca, datetime) else datetime.min  # noqa: DTZ901

    def _booking_fields(b: Booking | None) -> dict[str, Any]:
        if b is None:
            return {}
        return {
            "bookingId": b.id,
            "date": b.date or "",
            "time": b.time,
            "service": (b.service or "").strip() or None,
            "clientName": b.client_name,
            "car": b.car,
            "price": float(b.price or 0),
            "paymentType": b.payment_type,
            "status": b.status,
        }

    items: list[PiggyNotCountedItem] = []
    try:
        first_adjust_day: dict[str, date] = {}
        for t in all_txs:
            if t.transaction_type != "adjust":
                continue
            t_day = _day(t.date)
            t_group = t.resource_group or ""
            if t_day is not None and (t_group not in first_adjust_day or t_day < first_adjust_day[t_group]):
                first_adjust_day[t_group] = t_day

        def _before_first_count(group: str, b: Booking) -> bool:
            start = first_adjust_day.get(group)
            if start is None:
                return False
            b_day = _day(b.date)
            return b_day is None or b_day < start

        # 1. Завершены, но не оплачены (кредит — отдельный цикл settle-month).
        for b in completed_bookings:
            if booking_id and b.id != booking_id:
                continue
            if b.payment_settled or (b.payment_type or "") == "credit":
                continue
            svc = catalog.services.get(b.service_id) if b.service_id else None
            rg = _service_resource_group(svc)
            try:
                split = _booking_split_auto(db, b, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
            except Exception:
                logger.exception("not-in-piggy: split failed for %s", b.id)
                continue
            asvc = split.get("asvc_piggy_deposits") or []
            per_group: dict[str, int] = {}
            main_amount = max(
                0,
                int(split.get("piggy_deposit") or 0)
                - sum(int(d.get("amount") or 0) for d in asvc),
            )
            target = (svc.piggy_target or "").strip() if svc is not None else ""
            if target not in ("detailing", "wash", "general"):
                target = ""
            if main_amount > 0:
                group = target or rg
                per_group[group] = per_group.get(group, 0) + main_amount
            for dep in asvc:
                amount = int(dep.get("amount") or 0)
                if amount <= 0:
                    continue
                group = dep.get("resource_group") or rg
                per_group[group] = per_group.get(group, 0) + amount
            for group, amount in per_group.items():
                if _before_first_count(group, b):
                    continue
                items.append(
                    PiggyNotCountedItem(
                        reason="unpaid", resourceGroup=group, amount=amount, **_booking_fields(b)
                    )
                )

        # 2. Оплачены, но отменены: вклад есть, в баланс не входит.
        dead: dict[tuple[str, str], float] = {}
        for t in all_txs:
            if t.transaction_type not in BOOKING_BOUND_PIGGY_TX_TYPES or not t.booking_id:
                continue
            if is_live_deposit(t):
                continue
            if booking_id and t.booking_id != booking_id:
                continue
            key = (t.booking_id, t.resource_group or "")
            dead[key] = dead.get(key, 0.0) + float(t.amount or 0)
        for (bid, group), dead_amount in dead.items():
            if not dead_amount:
                continue
            cancelled = tx_bookings.get(bid)
            if cancelled is None or cancelled.deleted_at is not None or _before_first_count(group, cancelled):
                continue
            items.append(
                PiggyNotCountedItem(
                    reason="cancelled", resourceGroup=group, amount=round(dead_amount, 2), **_booking_fields(cancelled)
                )
            )

        # 3. Добавлено задним числом после последней корректировки группы.
        for group in groups:
            adjusts = [
                t for t in all_txs
                if t.transaction_type == "adjust" and (t.resource_group or "") == group
            ]
            if not adjusts:
                continue
            last = max(adjusts, key=lambda t: (_ts(t), t.id))
            last_day = _day(last.date)
            if last_day is None:
                continue
            last_ts = _ts(last)
            for t in all_txs:
                if (t.resource_group or "") != group or t.transaction_type == "adjust":
                    continue
                if t.transaction_type not in bucket_tx_types or not is_live_deposit(t):
                    continue
                if booking_id and t.booking_id != booking_id:
                    continue
                if _ts(t) <= last_ts:
                    continue
                tx_day = _day(t.date)
                if tx_day is None or tx_day > last_day:
                    continue
                fields = _booking_fields(tx_bookings.get(t.booking_id) if t.booking_id else None)
                fields["date"] = t.date or ""
                items.append(
                    PiggyNotCountedItem(
                        reason="after_adjust",
                        resourceGroup=group,
                        amount=float(t.amount or 0),
                        txId=t.id,
                        purpose=t.purpose,
                        adjustDate=last.date,
                        createdAt=t.created_at,
                        **fields,
                    )
                )
    except Exception:
        logger.exception("piggy not-in-piggy block failed")
        return []

    items.sort(key=lambda i: (_day(i.date) or date.min, i.time or ""), reverse=True)
    return items






PIGGY_OWN_EXPENSE_KIND = "piggy_own_expense"


@dataclass
class _PiggyDebt:
    name: str
    first_purchase_at: datetime
    total: Decimal = Decimal(0)
    purchases: list[PiggyBankOwnPurchase] = dataclass_field(default_factory=list)
    group_totals: dict[str, Decimal] = dataclass_field(default_factory=dict)

    def apply_movement(self, group: str, amount: Decimal) -> None:
        self.total += amount
        if amount > 0:
            self.group_totals[group] = self.group_totals.get(group, Decimal(0)) + amount
            return
        # Источник платежа может быть указан вручную. Сначала погашаем долг
        # этой группы, остаток относим на крупнейший из остальных открытых долгов.
        remaining = -amount
        for source in sorted(self.group_totals, key=lambda g: (g != group, -self.group_totals[g])):
            paid = min(remaining, self.group_totals[source])
            self.group_totals[source] -= paid
            remaining -= paid
            if not remaining:
                break


def _piggy_debts(db: Session, worker_id: str | None = None) -> dict[str, _PiggyDebt]:
    # Старые компенсации вида bonus могли уже выплатить вместе с зарплатой.
    purchases = (
        select(PayrollEntry, Expense, StaffUser.name)
        .join(Expense, Expense.id == PayrollEntry.expense_id)
        .join(StaffUser, StaffUser.id == PayrollEntry.worker_id)
        .where(
            PayrollEntry.kind == PIGGY_OWN_EXPENSE_KIND,
            PayrollEntry.deleted_at.is_(None),
            Expense.deleted_at.is_(None),
            Expense.amount > 0,
        )
        .order_by(PayrollEntry.created_at, PayrollEntry.id)
    )
    if worker_id is not None:
        purchases = purchases.where(PayrollEntry.worker_id == worker_id)
    debts: dict[str, _PiggyDebt] = {}
    movements: dict[str, list[tuple[datetime, str, Decimal]]] = {}
    for entry, expense, name in db.execute(purchases):
        debt = debts.setdefault(entry.worker_id, _PiggyDebt(name, entry.created_at))
        amount = money(expense.amount)
        group = expense.resource_group or "wash"
        if group not in {"wash", "detailing", "general"}:
            group = "wash"
        movements.setdefault(entry.worker_id, []).append((_as_utc(entry.created_at), group, amount))
        debt.purchases.append(
            PiggyBankOwnPurchase(
                id=expense.id, title=expense.title, amount=float(amount),
                date=expense.date, resourceGroup=group,
            )
        )
    if debts:
        repayments = db.scalars(
            select(PiggyBankTransaction).where(
                PiggyBankTransaction.transaction_type == "debt_repayment",
                PiggyBankTransaction.deleted_at.is_(None),
                PiggyBankTransaction.amount < 0,
                PiggyBankTransaction.spent_by_id.in_(debts),
            )
        )
        for repayment in repayments:
            if repayment.spent_by_id is None:
                continue
            debt = debts[repayment.spent_by_id]
            # Погашения старых долгов не уменьшают новые покупки за свои.
            if _as_utc(repayment.created_at) >= _as_utc(debt.first_purchase_at):
                movements[repayment.spent_by_id].append(
                    (_as_utc(repayment.created_at), repayment.resource_group, money(repayment.amount))
                )
    # Перебираем в порядке проведения, чтобы уже закрытая покупка не меняла
    # автоматический выбор копилки для следующего возврата.
    for person_id, events in movements.items():
        for _, group, amount in sorted(events, key=lambda item: item[0]):
            debts[person_id].apply_movement(group, amount)
    return debts


@app.get("/api/owner/piggy-bank", response_model=PiggyBankResponse)

def get_piggy_bank(

    booking_id: str | None = None,

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PiggyBankResponse:

    _ensure_staff_role(session_data, {"owner", "accountant"})



    parsed_from = piggy_day(date_from)
    parsed_to = piggy_day(date_to)

    def _in_range(d: str | None) -> bool:
        return in_piggy_period(d, parsed_from, parsed_to)



    window = load_piggy_window(db, parsed_from, parsed_to, PIGGY_GROUPS)
    tx = PiggyBankTransaction
    raw_tx = window.raw if window else db.scalars(
        select(tx).where(tx.deleted_at.is_(None)).order_by(tx.created_at.desc())
    ).all()

    completed_query = (
        select(Booking)
        .options(*booking_split_options())
        .where(Booking.status == "completed", Booking.deleted_at.is_(None))
        .order_by(Booking.date.desc())
    )
    shares_query = (
        select(OwnerProfitShare)
        .where(OwnerProfitShare.owner_id.in_(_active_owner_id_select()))
        .order_by(OwnerProfitShare.created_at.desc())
    )
    if parsed_from or parsed_to:
        # Выручке нужны связи визитов за период, а сверке ещё и старые
        # неоплаченные визиты. Для остальных проводок достаточно полей карточки.
        lower = (parsed_from or date.min).isoformat().replace("-", "")
        upper = (parsed_to or date.max).isoformat().replace("-", "")

        def period_candidate(column):
            # ISO и старые форматы проверяет _in_range после выборки.
            return or_(~column.like("__.__.____"), _dmy_key(column).between(lower, upper))

        completed_query = completed_query.where(or_(
            period_candidate(Booking.date),
            (Booking.payment_settled.is_(False) & (Booking.payment_type != "credit")),
        ))
        shares_query = shares_query.where(period_candidate(OwnerProfitShare.date))
    completed_bookings = db.scalars(completed_query).unique().all()
    all_owner_shares = db.scalars(shares_query).all()
    # Дата доли или проводки не обязана совпадать с датой визита.
    tx_bookings = _transaction_bookings(
        db, chain(raw_tx, all_owner_shares), completed_bookings, summary_only=True,
    )
    _completed_by_id = {
        key: b for key, b in tx_bookings.items() if b.status == "completed" and b.deleted_at is None
    }

    def _is_live_deposit(tx: PiggyBankTransaction) -> bool:
        return (tx.transaction_type not in BOOKING_BOUND_PIGGY_TX_TYPES
                or not tx.booking_id or tx.booking_id in _completed_by_id)

    # Строки для сверки вне интервала уже включены в дневные суммы.
    details = _piggy_ledger(
        db,
        [t for t in raw_tx if _is_live_deposit(t)
         and (not window or t.date in window.detail_dates or t.transaction_type == "expense")],
        expenses=window.expenses if window else None,
        incomes=window.incomes if window else None,
    )
    full_piggy_transactions: list[PiggyBankTransaction | DailyAmount] = [*details, *window.history] if window else [*details]
    all_tx = [t for t in details if not booking_id or t.booking_id == booking_id]
    filtered_tx = sorted((t for t in all_tx if _in_range(t.date)), key=lambda t: t.created_at, reverse=True)

    transaction_payloads = []

    for t in filtered_tx:

        booking_info = None

        b = None

        if t.booking_id:

            b = tx_bookings.get(t.booking_id)

            if b:

                booking_info = f"{b.service} — {b.client_name} ({b.date})"

        posted_day = _piggy_tx_local_date(t.created_at)
        effective_day = piggy_day(t.date)
        transaction_payloads.append(

            PiggyBankTransactionPayload(

                id=t.id,

                bookingId=t.booking_id,

                amount=float(t.amount),

                transactionType=t.transaction_type,

                purpose=t.purpose,

                materialName=t.material_name,

                materialCost=float(t.material_cost) if t.material_cost is not None else None,

                date=t.date,

                resourceGroup=t.resource_group,

                createdAt=t.created_at,
                backdatedOn=(
                    _dmy(posted_day) if posted_day and effective_day and posted_day > effective_day else None
                ),

                bookingInfo=booking_info,

                bookingClientName=b.client_name if b else None,

                bookingService=b.service if b else None,

                bookingDate=b.date if b else None,

                bookingTime=b.time if b else None,

                bookingCar=b.car if b else None,

                bookingPlate=b.plate if b else None,

                bookingPrice=b.price if b else None,

                bookingStatus=b.status if b else None,

                spentById=getattr(t, "spent_by_id", None),

                spentByName=getattr(t, "spent_by_name", None),

            )

        )



    catalog = load_split_catalog(db)
    services_map = catalog.services

    # === Wash breakdown ===

    self_service_revenue = 0
    self_service_master = 0
    self_service_piggy = 0
    classic_revenue = 0
    classic_master = 0
    classic_piggy = 0
    wash_asvc_revenue = 0
    wash_asvc_master = 0
    wash_asvc_piggy = 0
    detailing_asvc_revenue = 0
    detailing_asvc_master = 0
    detailing_asvc_piggy = 0
    detailing_main_revenue = 0
    detailing_main_master = 0
    # Жалобы режут процент мастеров — одна карта на все записи (как в зарплатах).
    complaints_by_worker = _complaints_by_worker(_load_penalties(db, details=False))
    for booking in completed_bookings:
        if not _in_range(booking.date):
            continue
        add_dops = [a for a in (booking.additional_services or []) if (getattr(a, "price_mode", "add") or "add") != "subtract" and (a.price or 0) > 0]
        add_total = sum(int(a.price or 0) for a in add_dops)
        main_price = max(0, int(booking.price or 0) - add_total)
        main_price -= _booking_main_outsource(booking, main_price)
        svc = services_map.get(booking.service_id)
        # Реальный сплит вместо захардкоженных 10/90 и 40/60: учитывает
        # материалы, вычеты, жалобы, кастомные режимы услуги и ручные правки.
        # Иначе баланс мойки/детейлинга врёт при любом кастомном сплите.
        # Группа — нормализованная (сырой мусор legacy не роняет выручку мимо корзин).
        # Доли владельцев читаются отдельно из проводок, здесь нужны только суммы.
        split = _booking_split_auto(db, booking, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
        main_master = split["master_total"] - split["asvc_master_pay"]
        svc_group = _service_resource_group(svc) if svc is not None else ""
        if svc is not None and svc_group == WASH_RESOURCE_GROUP:
            if _is_self_service_wash(svc):
                self_service_revenue += main_price
                self_service_master += main_master
            else:
                classic_revenue += main_price
                classic_master += main_master
        elif svc is not None and svc_group == "detailing":
            detailing_main_revenue += main_price
            detailing_main_master += main_master
        for asvc in add_dops:
            dop_svc = services_map.get(asvc.service_id) if asvc.service_id else None
            if dop_svc is not None:
                dop_group = _service_resource_group(dop_svc)
            elif svc is not None:
                dop_group = _service_resource_group(svc)
            else:
                dop_group = DEFAULT_RESOURCE_GROUP
            dop_master = sum(amount for _, amount in _asvc_worker_payments(asvc))
            dop_bank = PiggyRule.from_service(dop_svc, dop_group).bank
            if dop_bank == WASH_RESOURCE_GROUP:
                wash_asvc_revenue += int(asvc.price or 0)
                wash_asvc_master += dop_master
            elif dop_bank == "detailing":
                detailing_asvc_revenue += int(asvc.price or 0)
                detailing_asvc_master += dop_master
            else:
                # Банк general/другой: выручка/мастера допа относятся к группе допа,
                # вклад уже учтён фактическими транзакциями ниже (general_net_piggy).
                if dop_group == WASH_RESOURCE_GROUP:
                    wash_asvc_revenue += int(asvc.price or 0)
                    wash_asvc_master += dop_master
                elif dop_group == "detailing":
                    detailing_asvc_revenue += int(asvc.price or 0)
                    detailing_asvc_master += dop_master
    # FIX piggy-cleanup hang: «В копилку» мойки/допов считаем по фактическим
    # НЕудалённым piggy-транзакциям, а не пересчётом сплита броней.
    # Иначе удаление копилки через Очистку данных опустошает историю/balance,
    # а wash.totalPiggy/remaining/combined висят (считались из bookings).
    # Выручка/мастера остаются booking-derived (заработок не исчезает с копилкой).
    service_accruals = {"wash": 0, "detailing": 0, "general": 0}
    _tx_self_piggy = 0
    _tx_classic_piggy = 0
    _tx_wash_dop_piggy = 0
    _tx_detail_dop_piggy = 0
    for _t in all_tx:
        if _t.transaction_type != "deposit_24percent":
            continue
        if not _in_range(_t.date):
            continue
        if _t.booking_id and _t.booking_id not in _completed_by_id:
            continue
        try:
            _amt = int(_t.amount or 0)
        except (TypeError, ValueError):
            continue
        if _amt == 0:
            continue
        _is_dop = (_t.purpose or "").startswith(ASVC_PIGGY_PURPOSE_PREFIX)
        _grp = (_t.resource_group or "")
        if _grp in service_accruals:
            service_accruals[_grp] += _amt
        if _grp == WASH_RESOURCE_GROUP:
            if _is_dop:
                _tx_wash_dop_piggy += _amt
            else:
                _b = _completed_by_id.get(_t.booking_id) if _t.booking_id else None
                _svc2 = services_map.get(_b.service_id) if _b is not None else None
                _svc2_group = _service_resource_group(_svc2) if _svc2 is not None else ""
                if _svc2 is not None and _svc2_group == WASH_RESOURCE_GROUP and _is_self_service_wash(_svc2):
                    _tx_self_piggy += _amt
                else:
                    _tx_classic_piggy += _amt
        elif _grp == "detailing" and _is_dop:
            _tx_detail_dop_piggy += _amt
    self_service_piggy = _tx_self_piggy
    classic_piggy = _tx_classic_piggy
    wash_asvc_piggy = _tx_wash_dop_piggy
    detailing_asvc_piggy = _tx_detail_dop_piggy
    total_revenue = self_service_revenue + classic_revenue + wash_asvc_revenue
    total_master = self_service_master + classic_master + wash_asvc_master
    total_piggy = Decimal(self_service_piggy + classic_piggy + wash_asvc_piggy)
    # Возвраты settle-month (deposit_return, без записи): реальные деньги
    # копилки мойки, у revenue-цикла пары нет — добавляем явно.
    total_piggy += sum(
        t.amount for t in all_tx
        if t.transaction_type == "deposit_return"
        and t.resource_group == WASH_RESOURCE_GROUP
        and _in_range(t.date)
    )



    # === Detailing breakdown (main without dop + dop in its own group) ===
    detailing_revenue = detailing_main_revenue + detailing_asvc_revenue
    detailing_master = detailing_main_master + detailing_asvc_master


    # Master daily outputs (use date range if provided)

    inspections = _admin_shift_inspections_state(db)

    workers_list = db.scalars(select(StaffUser).where(

        StaffUser.role.in_({"worker", "admin"}),

        StaffUser.active.is_(True),

    )).all()

    total_daily_outputs = 0

    for w in workers_list:

        sd = parsed_from or date(2000, 1, 1)

        ed = parsed_to or _local_today()

        shift_count, _ = _compute_shift_attendance(inspections, w.id, sd, ed)

        salary_per_shift = getattr(w, "salary_per_shift", 0) or 0

        total_daily_outputs += shift_count * salary_per_shift



    # Расшифровка и баланс идут из одного журнала. Фильтр по заказу
    # сужает только список операций, остаток относится ко всей копилке.
    totals = period_balances(full_piggy_transactions, PIGGY_GROUPS, parsed_from, parsed_to)
    period_summary = {
        group: PiggyPeriodSummary(
            opening=float(period.opening), closing=float(period.closing), current=float(period.current),
            byType={kind: float(amount) for kind, amount in period.by_type.items()},
        )
        for group, period in totals.items()
    }

    def _budget_sum(group: str, *types: str):
        return sum(totals[group].by_type.get(kind, 0) for kind in types)

    wash_expenses = -_budget_sum(WASH_RESOURCE_GROUP, "expense", "budget_expense")
    wash_incomes = _budget_sum(WASH_RESOURCE_GROUP, "income")
    detailing_expenses = -_budget_sum("detailing", "expense", "budget_expense")
    detailing_incomes = _budget_sum("detailing", "income")

    deposits_24 = sum(t.amount for t in all_tx if t.transaction_type == "deposit_24percent" and t.resource_group == "detailing" and _in_range(t.date) and _is_live_deposit(t))

    withdrawals = sum(abs(t.amount) for t in all_tx if t.transaction_type == "material_withdrawal" and t.amount < 0 and t.resource_group == "detailing" and _in_range(t.date))

    repayments = sum(t.amount for t in all_tx if t.transaction_type == "material_repayment" and t.resource_group == "detailing" and _in_range(t.date) and _is_live_deposit(t))

    remaining = totals[WASH_RESOURCE_GROUP].net
    net_piggy = totals["detailing"].net
    general_net_piggy = totals["general"].net
    wash_net_piggy = remaining

    combined_balance = sum(period.net for period in totals.values())

    # Weekly archives (последние 26 недель; полная история — отдельным эндпоинтом архивов)

    archives_db = db.scalars(

        select(WeeklyArchive).order_by(WeeklyArchive.week_start.desc()).limit(26)

    ).all()



    # Owner profit shares

    owner_share_items = []

    owner_total_accrued = Decimal(0)

    owner_total_paid = Decimal(0)

    for s in all_owner_shares:

        if not _in_range(s.date):

            continue

        b = _completed_by_id.get(s.booking_id)
        # FIX cleanup: доли удалённых записей не висят в копилке.
        # Иначе после очистки bookings Выручка/ЗП уходят, а доли владельцев остаются.
        # Отменённые после завершения — тоже (как вклады, _is_live_deposit).
        if b is None or getattr(b, "deleted_at", None) is not None or b.status != "completed":
            continue

        owner_share_items.append(

            OwnerProfitShareItem(

                id=s.id,

                bookingId=s.booking_id,

                service=b.service if b else "",

                clientName=b.client_name if b else "",

                date=s.date,

                price=b.price if b else 0,

                amount=float(s.amount),

                status=s.status,

                createdAt=s.created_at,

            )

        )

        # При выплате доля меняет статус, начисление остаётся.
        owner_total_accrued += s.amount
        if s.status == "paid":
            owner_total_paid += s.amount

    spender_debts = [
        PiggyBankSpenderDebt(
            spentById=worker_id, spentByName=debt.name, totalSpent=float(debt.total),
            count=len(debt.purchases), purchases=list(reversed(debt.purchases)),
        )
        for worker_id, debt in _piggy_debts(db).items()
        if debt.total > 0
    ]
    spender_debts.sort(key=lambda x: x.totalSpent, reverse=True)

    # Остаток на утро субботы и расход с начала недели для каждой копилки.
    _cur_week_start_str = ""
    _wash_ws = _det_ws = _gen_ws = None
    _wash_wsb = _det_wsb = _gen_wsb = None
    _wash_wdw = _det_wdw = _gen_wdw = None
    _wash_wb = _det_wb = _gen_wb = _combined_wb = None
    if not booking_id:
        from .piggy_weekly import saturday_of, weekly_balances

        try:
            today = _local_today()
            weekly = weekly_balances(
                full_piggy_transactions, transaction_payloads, PIGGY_GROUPS, today, piggy_day,
            )
            _cur_week_start_str = saturday_of(today).strftime("%d.%m.%Y")
            _wash_wsb, _wash_wdw = weekly[WASH_RESOURCE_GROUP]
            _det_wsb, _det_wdw = weekly["detailing"]
            _gen_wsb, _gen_wdw = weekly["general"]
            _wash_ws = _det_ws = _gen_ws = _cur_week_start_str
            _wash_wb = round(_wash_wsb - _wash_wdw, 2)
            _det_wb = round(_det_wsb - _det_wdw, 2)
            _gen_wb = round(_gen_wsb - _gen_wdw, 2)
            _combined_wb = round(_wash_wb + _det_wb + _gen_wb, 2)
        except Exception:
            logger.exception("piggy weekly balances failed")

    not_in_piggy = _piggy_not_counted_items(
        db,
        booking_id=booking_id,
        completed_bookings=completed_bookings,
        catalog=catalog,
        tx_bookings=tx_bookings,
        complaints_by_worker=complaints_by_worker,
        all_txs=raw_tx,
        is_live_deposit=_is_live_deposit,
        bucket_tx_types=PIGGY_BUCKET_TX_TYPES,
        groups=PIGGY_GROUPS,
    )

    return PiggyBankResponse(
        periodSummary=period_summary,
        serviceAccruals=service_accruals,

        balance=float(sum(period.current for period in totals.values())),

        transactions=[t for t in transaction_payloads if t.transactionType not in ("budget_expense", "income")],
        budgetMovements=[t for t in transaction_payloads if t.transactionType in ("budget_expense", "income")],

        wash=PiggyBankWashBreakdown(
            selfServiceRevenue=self_service_revenue,
            selfServiceMaster=self_service_master,
            selfServicePiggy=self_service_piggy,
            classicRevenue=classic_revenue,
            classicMaster=classic_master,
            classicPiggy=classic_piggy,
            totalRevenue=total_revenue,
            totalMaster=total_master,
            totalPiggy=float(total_piggy),
            washNetPiggy=float(wash_net_piggy),
            additionalRevenue=wash_asvc_revenue,
            additionalMaster=wash_asvc_master,
            additionalPiggy=wash_asvc_piggy,
        ),

        detailing=PiggyBankDetailingBreakdown(
            detailingRevenue=detailing_revenue,
            detailingMaster=detailing_master,
            deposits24Percent=float(deposits_24),
            materialWithdrawals=float(withdrawals),
            materialRepayments=float(repayments),
            netPiggy=float(net_piggy),
            detailingExpenses=detailing_expenses,
            detailingIncomes=detailing_incomes,
            additionalRevenue=detailing_asvc_revenue,
            additionalMaster=detailing_asvc_master,
            additionalPiggy=detailing_asvc_piggy,
        ),

        masterDailyOutputs=total_daily_outputs,

        washExpenses=wash_expenses,

        washIncomes=wash_incomes,

        detailingExpenses=detailing_expenses,

        detailingIncomes=detailing_incomes,

        remainingInPiggyBank=float(remaining),

        combinedBalance=float(combined_balance),

        generalNetPiggy=float(general_net_piggy),

        archives=[

            WeeklyArchivePayload(

                id=a.id,

                weekStart=a.week_start,

                weekEnd=a.week_end,

                totalRevenue=a.total_revenue,

                totalIncome=a.total_income,

                totalExpense=a.total_expense,

                bookingCount=a.booking_count,

                incomeCount=a.income_count,

                expenseCount=a.expense_count,

                piggyBankBalance=a.piggy_bank_balance,

                createdAt=a.created_at,

            )

            for a in archives_db

        ],

        ownerProfitShares=owner_share_items,

        ownerProfitTotal=float(owner_total_accrued),

        ownerProfitPaid=float(owner_total_paid),

        ownerProfitBalance=float(owner_total_accrued - owner_total_paid),

        spenderDebts=spender_debts,

        notInPiggy=not_in_piggy,

        weeklyFormula=WEEKLY_FORMULA_VERSION,

        currentWeekStart=_cur_week_start_str,
        washWeekStart=_wash_ws,
        washWeekStartBalance=_wash_wsb,
        washWeeklyWithdrawn=_wash_wdw,
        washWeeklyBalance=_wash_wb,
        detailingWeekStart=_det_ws,
        detailingWeekStartBalance=_det_wsb,
        detailingWeeklyWithdrawn=_det_wdw,
        detailingWeeklyBalance=_det_wb,
        generalWeekStart=_gen_ws,
        generalWeekStartBalance=_gen_wsb,
        generalWeeklyWithdrawn=_gen_wdw,
        generalWeeklyBalance=_gen_wb,
        combinedWeeklyBalance=_combined_wb,

    )





# === Сверка копилки по дням: расчётный остаток vs факт кассы ===
#
# Владелец вечером считает наличные в ящике и вносит факт. Карточка показывает
# по каждому дню вклады/снятия/корректировки, остаток на конец дня и разницу
# «факт − расчёт», чтобы расхождение (как перекос чека 3772 на 5 850 ₽) было
# видно в тот же день, а не только на общей сверке в конце месяца.

PIGGY_GROUPS = (WASH_RESOURCE_GROUP, "detailing", "general")
PIGGY_CASH_COUNT_GROUPS = ("wash", "detailing")
PIGGY_DAILY_MAX_DAYS = 92


def _piggy_daily_zero() -> dict[str, float]:
    return {
        "deposits": 0.0,
        "withdrawals": 0.0,
        "adjust": 0.0,
        "expenses": 0.0,
        "incomes": 0.0,
        "count": 0,
        "backdated": 0,
    }


def _piggy_tx_local_date(created_at: datetime | None) -> date | None:
    """Локальная дата создания проводки (для отметки «внесено задним числом»)."""

    if created_at is None:
        return None
    try:
        return _as_utc(created_at).astimezone(_business_tz()).date()
    except (ValueError, OverflowError, TypeError, AttributeError):
        return None


def _piggy_expense_day(expense: Expense) -> date | None:
    """Keep legacy expenses with malformed dates on their business creation day."""
    try:
        return parse_date_param(expense.date or "")
    except (TypeError, ValueError):
        created_at = expense.created_at
        if created_at is None:
            return None
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=UTC)
        return created_at.astimezone(_business_tz()).date()


def _payroll_mirror_ids(db: Session) -> tuple[set[str], set[str]]:
    payroll = db.execute(select(PayrollEntry.expense_id, PayrollEntry.income_id).where(
        PayrollEntry.deleted_at.is_(None),
        or_(PayrollEntry.expense_id.is_not(None), PayrollEntry.income_id.is_not(None)),
    )).all()
    return ({row.expense_id for row in payroll if row.expense_id},
            {row.income_id for row in payroll if row.income_id})


def _piggy_budget_movements(db: Session, linked_expense_ids: Iterable[str], *, expenses=None, incomes=None):
    """Бюджетные операции, которые входят в остаток копилки ровно один раз."""
    excluded_expenses, excluded_incomes = _payroll_mirror_ids(db)
    excluded_expenses.update(linked_expense_ids)
    if expenses is None:
        expenses = db.execute(select(
            Expense.id, Expense.booking_id, Expense.deleted_at, Expense.category,
            Expense.amount, Expense.title, Expense.resource_group, Expense.date, Expense.created_at,
        ).where(Expense.deleted_at.is_(None)).execution_options(yield_per=500))
    if incomes is None:
        incomes = db.execute(select(
            Income.id, Income.amount, Income.source, Income.resource_group, Income.date, Income.created_at,
        ).where(Income.deleted_at.is_(None)).execution_options(yield_per=500))
    return (
        (e for e in expenses if e.id not in excluded_expenses and is_piggy_budget_expense(e)),
        (i for i in incomes if i.id not in excluded_incomes),
    )


def _piggy_ledger(
    db: Session, live_tx: list[PiggyBankTransaction] | None = None,
    *, expenses=None, incomes=None,
) -> list[PiggyBankTransaction]:
    """Движения карточки, кошелька, дневной сверки и отчётов.

    Бюджет читаем из исходных строк, даже если зеркало устарело или отсутствует.
    Строки для отображения не добавляются в сессию. При наличии зеркала
    сохраняем его id, чтобы продолжали работать действия журнала.
    """
    if live_tx is None:
        live_tx = _live_piggy_transactions(db)
    linked = (tx.expense_id for tx in live_tx if tx.expense_id and tx.transaction_type != "expense")
    expenses, incomes = _piggy_budget_movements(db, linked, expenses=expenses, incomes=incomes)
    mirrors = {t.expense_id: t for t in live_tx if t.transaction_type == "expense" and t.expense_id}
    rows = [t for t in live_tx if t.transaction_type in PIGGY_BUCKET_TX_TYPES]
    for expense in expenses:
        mirror = mirrors.get(expense.id)
        day = _piggy_expense_day(expense)
        rows.append(PiggyBankTransaction(
            id=mirror.id if mirror else f"budget-expense:{expense.id}",
            expense_id=expense.id, amount=-expense.amount,
            transaction_type="expense" if mirror else "budget_expense",
            purpose=f"Расход: {expense.title}", resource_group=expense.resource_group,
            date=day.strftime("%d.%m.%Y") if day else expense.date, created_at=expense.created_at,
        ))
    for income in incomes:
        rows.append(PiggyBankTransaction(
            id=f"budget-income:{income.id}", amount=income.amount, transaction_type="income",
            purpose=income.source, resource_group=income.resource_group,
            date=income.date, created_at=income.created_at,
        ))
    return [t for t in rows if t.resource_group in PIGGY_GROUPS]


def _piggy_amounts(db: Session, *, daily: bool = False):
    """Итоги без создания ORM-объектов и строк журнала за всю историю.

    Суммы остаются Decimal. Для SQLite сумма в SQL по дробным рублям
    может отличаться от суммы отдельных проводок, округлённых до копеек.
    """
    tx = PiggyBankTransaction
    columns: list[InstrumentedAttribute[Any]] = [tx.transaction_type, tx.expense_id, tx.resource_group, tx.amount]
    query = _live_piggy_query()
    if daily:
        columns.extend((tx.date, tx.created_at))
        query = query.order_by(tx.created_at.desc())
    linked = set()
    for row in db.execute(query.with_only_columns(*columns).execution_options(yield_per=500)):
        kind, expense_id, group, amount = row[:4]
        if expense_id and kind != "expense":
            linked.add(expense_id)
        if kind in PIGGY_BUCKET_TX_TYPES and group in PIGGY_GROUPS:
            yield group, kind, amount, row.date if daily else None, row.created_at if daily else None
    expenses, incomes = _piggy_budget_movements(db, linked)
    for expense in expenses:
        if expense.resource_group in PIGGY_GROUPS:
            day = _piggy_expense_day(expense) if daily else None
            yield expense.resource_group, "budget_expense", -expense.amount, day, expense.created_at if daily else None
    for income in incomes:
        if income.resource_group in PIGGY_GROUPS:
            yield income.resource_group, "income", income.amount, income.date, income.created_at if daily else None


def _piggy_daily_aggregates(db: Session, groups: list[str]) -> dict[str, dict[date, dict[str, float]]]:
    """Движения дневной сверки с теми же исключениями, что в общем остатке."""
    per_day: dict[str, dict[date, dict[str, float]]] = {g: {} for g in groups}

    def _row(group: str, day: date) -> dict[str, float]:
        return per_day[group].setdefault(day, _piggy_daily_zero())

    for group, kind, value, raw_day, created_at in _piggy_amounts(db, daily=True):
        if group not in per_day:
            continue
        try:
            day = raw_day if isinstance(raw_day, date) else parse_date_param(raw_day or "")
        except (TypeError, ValueError):
            continue
        row = _row(group, day)
        amount = float(value or 0)
        created_day = _piggy_tx_local_date(created_at)
        if created_day is not None and created_day > day:
            row["backdated"] += 1
        if kind == "budget_expense":
            row["expenses"] -= amount
            continue
        if kind == "income":
            row["incomes"] += amount
            continue
        if kind == "adjust":
            row["adjust"] += amount
        elif amount >= 0:
            row["deposits"] += amount
        else:
            row["withdrawals"] += amount
        row["count"] += 1

    return per_day


def _piggy_day_net(row: dict[str, float]) -> float:
    return round(
        row["deposits"] + row["withdrawals"] + row["adjust"] - row["expenses"] + row["incomes"],
        2,
    )


@app.get("/api/owner/piggy-bank/daily")
def get_piggy_bank_daily(
    date_from: str | None = None,
    date_to: str | None = None,
    resource_group: str = "all",
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Расчётный остаток копилки по дням + сравнение с фактом кассы.

    Для каждого дня: вклады, снятия, корректировки, обычные расходы/доходы,
    остаток на конец дня и разница «факт − расчёт» (если владелец внёс факт).
    Даты с движением денег помечаются, если проводка внесена задним числом.
    """

    _ensure_staff_role(session_data, {"owner", "accountant"})

    group = (resource_group or "all").strip().lower()
    if group not in ("all", *PIGGY_CASH_COUNT_GROUPS):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="resource_group: all, wash или detailing",
        )
    groups = list(PIGGY_CASH_COUNT_GROUPS) if group == "all" else [group]

    try:
        parsed_to = parse_date_param(date_to) if date_to else _local_today()
        parsed_from = (
            parse_date_param(date_from) if date_from else parsed_to - timedelta(days=13)
        )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Даты в формате DD.MM.YYYY",
        ) from None
    if parsed_from > parsed_to:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата начала позже даты конца",
        )
    if (parsed_to - parsed_from).days + 1 > PIGGY_DAILY_MAX_DAYS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Максимум {PIGGY_DAILY_MAX_DAYS} дней за раз",
        )

    per_day = _piggy_daily_aggregates(db, groups)

    opening: dict[str, float] = {}
    for g in groups:
        opening[g] = round(
            sum(_piggy_day_net(row) for day, row in per_day[g].items() if day < parsed_from),
            2,
        )

    facts: dict[tuple[date, str], tuple[float, str]] = {}
    for count in db.scalars(
        select(PiggyCashCount).where(PiggyCashCount.resource_group.in_(groups))
    ).all():
        try:
            count_day = parse_dmy(count.date or "")
        except (TypeError, ValueError):
            continue
        if parsed_from <= count_day <= parsed_to:
            facts[(count_day, count.resource_group)] = (
                float(count.amount or 0),
                count.note or "",
            )

    day_keys: set[date] = set()
    for g in groups:
        day_keys.update(per_day[g].keys())
    day_keys.update(day for day, _g in facts)
    day_keys = {d for d in day_keys if parsed_from <= d <= parsed_to}

    running = {g: opening[g] for g in groups}
    days: list[dict] = []
    for day in sorted(day_keys):
        entry: dict = {
            "date": day.strftime("%d.%m.%Y"),
            "isoDate": day.isoformat(),
            "groups": {},
            "facts": {},
            "diffs": {},
            "hasBackdated": False,
        }
        total_net = 0.0
        for g in groups:
            row = per_day[g].get(day) or _piggy_daily_zero()
            net = _piggy_day_net(row)
            running[g] = round(running[g] + net, 2)
            entry["groups"][g] = {
                "deposits": round(row["deposits"], 2),
                "withdrawals": round(row["withdrawals"], 2),
                "adjust": round(row["adjust"], 2),
                "expenses": round(row["expenses"], 2),
                "incomes": round(row["incomes"], 2),
                "count": int(row["count"]),
                "net": net,
                "closing": running[g],
            }
            fact = facts.get((day, g))
            entry["facts"][g] = fact[0] if fact else None
            entry["diffs"][g] = round(fact[0] - running[g], 2) if fact else None
            if fact and fact[1]:
                entry[f"note_{g}"] = fact[1]
            if row["backdated"]:
                entry["hasBackdated"] = True
            total_net += net
        entry["total"] = {
            "net": round(total_net, 2),
            "closing": round(sum(running.values()), 2),
        }
        days.append(entry)
    days.reverse()

    recorded = {
        g: sum(1 for (d, gg) in facts if gg == g) for g in groups
    }
    unexplained = {
        g: round(
            sum(
                float(entry["diffs"][g] or 0)
                for entry in days
                if entry["diffs"].get(g) is not None
            ),
            2,
        )
        for g in groups
    }

    return {
        "dateFrom": parsed_from.strftime("%d.%m.%Y"),
        "dateTo": parsed_to.strftime("%d.%m.%Y"),
        "groups": groups,
        "opening": {**opening, "total": round(sum(opening.values()), 2)},
        "closing": {**running, "total": round(sum(running.values()), 2)},
        "days": days,
        "recorded": recorded,
        "unexplained": unexplained,
    }


@app.put("/api/owner/piggy-bank/cash-count")
def put_piggy_cash_count(
    payload: PiggyCashCountRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Внести/обновить факт кассы копилки на конец дня (одна запись на день+копилку)."""

    _ensure_staff_role(session_data, {"owner", "accountant"})

    group = (payload.resourceGroup or "").strip().lower()
    if group not in PIGGY_CASH_COUNT_GROUPS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Копилка: wash или detailing",
        )
    try:
        parsed = parse_dmy(payload.date)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата в формате DD.MM.YYYY",
        ) from None
    if parsed > _local_today():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя внести факт на будущую дату",
        )

    day = parsed.strftime("%d.%m.%Y")
    amount = money(payload.amount)
    note = (payload.note or "").strip()[:255]
    actor_id = str(session_data.get("actorId") or "") or None

    record = db.scalar(
        select(PiggyCashCount).where(
            PiggyCashCount.date == day,
            PiggyCashCount.resource_group == group,
        )
    )
    if record is None:
        record = PiggyCashCount(
            id=f"pcc-{uuid4()}",
            date=day,
            resource_group=group,
            amount=amount,
            note=note,
            created_by_id=actor_id,
            created_at=_now(),
            updated_at=_now(),
        )
        db.add(record)
    else:
        record.amount = amount
        record.note = note
        record.updated_at = _now()
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "date": record.date,
        "resourceGroup": record.resource_group,
        "amount": float(record.amount or 0),
        "note": record.note or "",
        "updatedAt": record.updated_at,
    }


@app.delete("/api/owner/piggy-bank/cash-count")
def delete_piggy_cash_count(
    date_value: str = Query(alias="date"),
    resource_group: str = Query(alias="resource_group"),
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Убрать факт кассы (ошибочный ввод)."""

    _ensure_staff_role(session_data, {"owner", "accountant"})

    group = (resource_group or "").strip().lower()
    if group not in PIGGY_CASH_COUNT_GROUPS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Копилка: wash или detailing",
        )
    try:
        parsed = parse_dmy(date_value)
    except (TypeError, ValueError):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Дата в формате DD.MM.YYYY",
        ) from None

    record = db.scalar(
        select(PiggyCashCount).where(
            PiggyCashCount.date == parsed.strftime("%d.%m.%Y"),
            PiggyCashCount.resource_group == group,
        )
    )
    if record is not None:
        db.delete(record)
        db.commit()
    return {"ok": True}


def _piggy_operation_payload(
    tx: PiggyBankTransaction, booking: Booking | None = None, payroll_id: str | None = None,
) -> PiggyBankTransactionPayload:
    return PiggyBankTransactionPayload(
        id=tx.id, bookingId=tx.booking_id, amount=float(tx.amount), transactionType=tx.transaction_type,
        purpose=tx.purpose, materialName=tx.material_name, materialCost=float(tx.material_cost) if tx.material_cost is not None else None,
        date=tx.date, resourceGroup=tx.resource_group, createdAt=_as_utc(tx.created_at),
        bookingInfo=f"{booking.service} — {booking.client_name} ({booking.date})" if booking else None,
        bookingClientName=booking.client_name if booking else None,
        bookingService=booking.service if booking else None,
        bookingDate=booking.date if booking else None,
        bookingTime=booking.time if booking else None,
        bookingCar=booking.car if booking else None,
        bookingPlate=booking.plate if booking else None,
        bookingPrice=booking.price if booking else None,
        bookingStatus=booking.status if booking else None,
        spentById=tx.spent_by_id, spentByName=tx.spent_by_name,
        source="own" if tx.transaction_type == "own_expense" else "piggy",
        payrollEntryId=payroll_id,
    )


def _piggy_request_replay(
    db: Session,
    payload: PiggyBankWithdrawRequest | PiggyBankRepayRequest | PiggyBankDepositRequest | PiggyBankAdjustRequest,
) -> PiggyBankTransactionPayload | None:
    """Повтор подтверждаем только по сохранённой операции того же вида, суммы и получателя."""
    key = payload.clientRequestId
    if not key:
        return None
    tx = db.scalar(select(PiggyBankTransaction).where(PiggyBankTransaction.request_key == key))
    entry = db.scalar(select(PayrollEntry).where(PayrollEntry.request_key == key))
    if tx is None and entry is None:
        return None
    conflict = HTTPException(status_code=409, detail="Ключ уже использован для другой или изменённой операции")
    group = payload.resourceGroup
    booking = None
    payroll_id = None
    if isinstance(payload, PiggyBankWithdrawRequest):
        if payload.bookingId:
            group = ""  # Копилка определялась по услуге записи.
            booking = db.get(Booking, payload.bookingId)
        if payload.source == "own":
            # Личная покупка не создаёт строку копилки. Ответ строим из фактической покупки.
            if (tx is not None or entry is None or entry.deleted_at is not None
                    or entry.kind != PIGGY_OWN_EXPENSE_KIND or not entry.expense_id
                    or (payload.spentById and payload.spentById != entry.worker_id)):
                raise conflict
            expense = db.get(Expense, entry.expense_id)
            if (expense is None or expense.deleted_at is not None or expense.amount != payload.materialCost
                    or (group and expense.resource_group != group) or expense.date != payload.date
                    or expense.title.partition(": ")[2] != payload.materialName):
                raise conflict
            staff = db.get(StaffUser, entry.worker_id)
            synthetic = PiggyBankTransaction(
                id=entry.id, amount=0, transaction_type="own_expense", purpose=entry.note,
                material_name=payload.materialName, material_cost=expense.amount,
                date=expense.date, resource_group=expense.resource_group, created_at=entry.created_at,
                spent_by_id=entry.worker_id, spent_by_name=staff.name if staff else None,
            )
            return _piggy_operation_payload(synthetic, booking, entry.id)
        expected_type = "other_withdrawal" if payload.withdrawKind == "other" else "material_withdrawal"
        amount = -payload.materialCost
        if (tx is None or tx.booking_id != payload.bookingId or tx.material_name != payload.materialName
                or (payload.spentById and payload.spentById != tx.spent_by_id)):
            raise conflict
    elif isinstance(payload, PiggyBankRepayRequest):
        expected_type = "debt_repayment"
        amount = -payload.amount
        worker_id = (payload.workerId or payload.spentById or "").strip()
        if (tx is None or tx.spent_by_id != worker_id or entry is None or entry.deleted_at is not None
                or entry.worker_id != worker_id or entry.kind != "payout" or entry.expense_id != tx.expense_id):
            raise conflict
        payroll_id = entry.id
    else:
        expected_type = "manual_deposit" if isinstance(payload, PiggyBankDepositRequest) else "adjust"
        amount = payload.amount
    if (tx is None or tx.deleted_at is not None or tx.transaction_type != expected_type
            or tx.amount != amount or (group and group != tx.resource_group)
            or (payload.date and payload.date != tx.date)):
        raise conflict
    return _piggy_operation_payload(tx, booking, payroll_id)


@app.post("/api/owner/piggy-bank/withdraw", response_model=PiggyBankTransactionPayload)

def piggy_bank_withdraw(

    payload: PiggyBankWithdrawRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PiggyBankTransactionPayload:

    _ensure_staff_role(session_data, {"owner", "accountant"})

    replay = _piggy_request_replay(db, payload)
    if replay is not None:
        return replay

    booking: Booking | None = None

    if payload.bookingId:

        booking = db.get(Booking, payload.bookingId)

        if booking is None:

            raise HTTPException(

                status_code=status.HTTP_404_NOT_FOUND, detail="Запись не найдена"

            )



    # Копилка-источник: из записи (старое поведение) или выбранная вручную

    if booking is not None:

        service = db.get(Service, booking.service_id) if booking.service_id else None

        rg = _service_resource_group(service)

    else:

        rg = (payload.resourceGroup or "").strip()

        if rg not in {"wash", "detailing", "general"}:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail="Укажите копилку списания (мойка или детейлинг) либо запись",

            )



    is_own_money = payload.source == "own"

    is_other = payload.withdrawKind == "other"

    transaction_type = "other_withdrawal" if is_other else "material_withdrawal"

    expense_category = (
        payload.expenseCategory.strip()
        if payload.expenseCategory and payload.expenseCategory.strip()
        else ("Прочие расходы" if is_other else "Материалы")
    )

    purpose = payload.purpose.strip()

    if not purpose:

        if is_own_money:

            purpose = f"Расход (свои деньги): {payload.materialName}"

        elif is_other:

            purpose = f"Прочие расходы: {payload.materialName}"

        elif booking is not None:

            purpose = f"Закупка {payload.materialName} для {booking.service}"

        else:

            purpose = f"Закупка: {payload.materialName}"

    # --- Кто потратил ---
    # piggy: «кто взял» — только для истории, на зарплату не влияет.
    # own: у сотрудника появляется долг копилки за покупку.
    spent_by_id: str | None = None
    spent_by_name: str | None = None
    if payload.spentById:
        staff = db.get(StaffUser, payload.spentById)
        if staff is not None:
            spent_by_id = staff.id
            spent_by_name = staff.name
        elif payload.spentByName:
            spent_by_name = payload.spentByName.strip() or None
        else:
            # если id не найден — считаем что имя передано в spentByName или игнор
            spent_by_name = payload.spentByName.strip() if payload.spentByName else None
    elif payload.spentByName:
        spent_by_name = payload.spentByName.strip() or None
    else:
        # fallback: текущий пользователь (тот кто нажал "снять")
        actor = db.get(StaffUser, session_data.get("actorId"))
        if actor is not None:
            spent_by_id = actor.id
            spent_by_name = actor.name

    if is_own_money and not spent_by_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Выберите сотрудника, который оплатил расход своими деньгами",
        )

    transaction = PiggyBankTransaction(

        id=f"pb-{uuid4()}",

        # source=own — движение денег копилки не касается: зеркала не будет
        booking_id=None if is_own_money else payload.bookingId,

        amount=0 if is_own_money else -payload.materialCost,

        transaction_type=transaction_type,

        purpose=purpose,

        material_name=payload.materialName,

        material_cost=payload.materialCost,

        date=payload.date,

        resource_group=rg,

        spent_by_id=spent_by_id,

        spent_by_name=spent_by_name,

        request_key=payload.clientRequestId if not is_own_money else None,

        created_at=_now(),

    )

    if not is_own_money:

        db.add(transaction)



    expense_note = purpose

    if booking is not None:

        expense_note = (

            f"Закупка для заказа {booking.service} ({booking.client_name}). "

            f"{payload.purpose}".strip()

        )



    expense_prefix = "Прочие расходы" if is_other else "Материалы"

    expense = Expense(

        id=f"e-{uuid4()}",

        title=f"{expense_prefix}: {payload.materialName}",

        amount=payload.materialCost,

        category=expense_category,

        date=payload.date,

        note=expense_note,

        resource_group=rg,

        created_at=_now(),

    )

    db.add(expense)

    if not is_own_money:
        # Связываем зеркальную транзакцию копилки с расходом бюджета:
        # иначе при редактировании этого расхода (PATCH /api/expenses/{id})
        # sync_expense_piggy_transaction не найдёт связанную транзакцию и
        # создаст второе зеркало — списание из копилки задвоится.
        transaction.expense_id = expense.id

    # Связь с расходом позволяет редактировать сумму без зеркала в копилке.
    payroll_comp_id: str | None = None
    if is_own_money:
        payroll_comp = PayrollEntry(
            id=f"pay-{uuid4()}",
            worker_id=spent_by_id,
            actor_id=session_data.get("actorId") or spent_by_id,
            actor_role=session_data.get("role", "owner"),
            kind=PIGGY_OWN_EXPENSE_KIND,
            amount=payload.materialCost,
            note=purpose,
            entry_date=payload.date,
            expense_id=expense.id,
            request_key=payload.clientRequestId,
            created_at=_now(),
        )
        db.add(payroll_comp)
        payroll_comp_id = payroll_comp.id
        transaction.id = payroll_comp.id
        transaction.transaction_type = "own_expense"
        transaction.created_at = payroll_comp.created_at

    try:
        db.commit()
    except IntegrityError:
        # Вторая транзакция с тем же ключом могла завершиться после первого SELECT.
        db.rollback()
        replay = _piggy_request_replay(db, payload)
        if replay is not None:
            return replay
        raise
    if not is_own_money:
        db.refresh(transaction)
    return _piggy_operation_payload(transaction, booking, payroll_comp_id)


@app.post("/api/owner/piggy-bank/repay", response_model=PiggyBankTransactionPayload)
def piggy_bank_repay(
    payload: PiggyBankRepayRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> PiggyBankTransactionPayload:
    """Возврат долга копилки человеку (копилка возвращает долг за покупку на свои).

    Было: кнопка «Погасить» начисляла bonus (рост «К выплате»), но не создавала
    piggy-транзакцию и не уменьшала долг/баланс — деньги «выдавались», но
    внешне никуда не уходили. Стало: создаём debt_repayment (− из копилки) +
    один Expense + PayrollEntry payout (реальная выплата наружу).
    Expense и транзакция в ОДНОЙ группе (иначе combined уменьшится дважды:
    wash считает расходы, detailing — транзакции).
    """
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})

    worker_id = (payload.workerId or payload.spentById or "").strip()
    spent_name = (payload.spentByName or "").strip() or None
    if not worker_id and not spent_name:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите сотрудника (workerId) для возврата долга",
        )
    amount = money(payload.amount)
    if worker_id:
        _lock_money_record(db, StaffUser, worker_id)

    worker = db.get(StaffUser, worker_id) if worker_id else None
    if worker is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Сотрудник не найден"
        )
    if worker.role not in {"owner", "admin", "worker", "accountant"}:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Сотрудник не найден"
        )
    if session_data["role"] == "admin" and not (
        worker.role == "worker" or _is_owner_master(worker)
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Администратор может возвращать долги только мастерам",
        )
    spent_by_id = worker.id
    spent_by_name = worker.name

    replay = _piggy_request_replay(db, payload)
    if replay is not None:
        return replay

    debt = _piggy_debts(db, spent_by_id).get(spent_by_id)
    outstanding = debt.total if debt else Decimal(0)
    if debt is None or outstanding <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Долг по копилке уже погашен"
        )
    if amount > outstanding:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Сумма больше долга ({outstanding} ₽)",
        )

    rg = (payload.resourceGroup or "").strip()
    if rg not in {"wash", "detailing", "general"}:
        rg = max(debt.group_totals, key=debt.group_totals.__getitem__)

    op_date = (payload.date or "").strip() or _local_today().strftime("%d.%m.%Y")
    note = (payload.note or "").strip() or "Погашение долга по копилке"

    expense = Expense(
        id=f"exp-{uuid4()}",
        title=f"Возврат долга копилки: {spent_by_name}",
        amount=amount,
        category="Зарплата",
        date=op_date,
        note=f"{note} · {spent_by_name}",
        resource_group=rg,
        created_at=_now(),
    )
    db.add(expense)
    db.flush()

    transaction = PiggyBankTransaction(
        id=f"pb-{uuid4()}",
        booking_id=None,
        amount=-amount,
        transaction_type="debt_repayment",
        purpose=f"Возврат долга по копилке: {spent_by_name} — {note}",
        material_name=None,
        material_cost=amount,
        date=op_date,
        resource_group=rg,
        spent_by_id=spent_by_id,
        spent_by_name=spent_by_name,
        expense_id=expense.id,
        request_key=payload.clientRequestId,
        created_at=_now(),
    )
    db.add(transaction)

    pay_entry = PayrollEntry(
        id=f"pay-{uuid4()}",
        worker_id=worker.id,
        actor_id=session_data["actorId"],
        actor_role=session_data["role"],
        kind="payout",
        amount=amount,
        note=note,
        entry_date=op_date,
        expense_id=expense.id,
        request_key=payload.clientRequestId,
        created_at=_now(),
    )
    db.add(pay_entry)
    worker.updated_at = _now()
    try:
        db.commit()
    except IntegrityError:
        # Вторая транзакция с тем же ключом могла завершиться после первого SELECT.
        db.rollback()
        replay = _piggy_request_replay(db, payload)
        if replay is not None:
            return replay
        raise
    db.refresh(transaction)
    _notify_worker_about_payroll_entry(
        db,
        worker,
        actor_role=session_data["role"],
        actor_id=session_data["actorId"],
        kind="payout",
        amount=amount,
        note=note,
    )
    return _piggy_operation_payload(transaction, payroll_id=pay_entry.id)


@app.post("/api/owner/piggy-bank/deposit", response_model=PiggyBankTransactionPayload)
def piggy_bank_deposit(
    payload: PiggyBankDepositRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> PiggyBankTransactionPayload:
    """Внести деньги в копилку — ручное пополнение (мойка или детейлинг).

    Отдельная операция «manual_deposit» в истории копилки, а не корректировка:
    хранит примечание и дату внесения и увеличивает баланс выбранной копилки.
    Бюджет (Income/Expense) не трогаем — это деньги, уже поступившие владельцу.
    """
    _ensure_staff_role(session_data, {"owner", "accountant"})

    replay = _piggy_request_replay(db, payload)
    if replay is not None:
        return replay

    date = payload.date or _business_now().strftime("%d.%m.%Y")
    transaction = PiggyBankTransaction(
        id=f"pb-{uuid4()}",
        booking_id=None,
        amount=payload.amount,
        transaction_type="manual_deposit",
        purpose=payload.purpose.strip() or "Внесение в копилку",
        material_name=None,
        material_cost=None,
        date=date,
        resource_group=payload.resourceGroup,
        request_key=payload.clientRequestId,
        created_at=_now(),
    )
    db.add(transaction)
    try:
        db.commit()
    except IntegrityError:
        # Вторая транзакция с тем же ключом могла завершиться после первого SELECT.
        db.rollback()
        replay = _piggy_request_replay(db, payload)
        if replay is not None:
            return replay
        raise
    db.refresh(transaction)
    return _piggy_operation_payload(transaction)


@app.post("/api/owner/piggy-bank/adjust", response_model=PiggyBankTransactionPayload)

def piggy_bank_adjust(

    payload: PiggyBankAdjustRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PiggyBankTransactionPayload:

    _ensure_staff_role(session_data, {"owner", "accountant"})



    if payload.amount == 0:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Сумма корректировки не может быть равна нулю",

        )



    replay = _piggy_request_replay(db, payload)
    if replay is not None:
        return replay

    date = payload.date or _business_now().strftime("%d.%m.%Y")



    transaction = PiggyBankTransaction(

        id=f"pb-{uuid4()}",

        booking_id=None,

        amount=payload.amount,

        transaction_type="adjust",

        purpose=payload.purpose.strip() or "Корректировка копилки",

        material_name=None,

        material_cost=None,

        date=date,

        resource_group=payload.resourceGroup,

        request_key=payload.clientRequestId,

        created_at=_now(),

    )



    db.add(transaction)

    try:
        db.commit()
    except IntegrityError:
        # Вторая транзакция с тем же ключом могла завершиться после первого SELECT.
        db.rollback()
        replay = _piggy_request_replay(db, payload)
        if replay is not None:
            return replay
        raise
    db.refresh(transaction)
    return _piggy_operation_payload(transaction)





# ---------------------------------------------------------------------------

# Deposit Endpoints (абонентенты/цех малярка)

# ---------------------------------------------------------------------------

def _piggy_deleted_row_snapshot(
    row: PiggyBankTransaction | Expense | PayrollEntry,
) -> dict[str, Any]:
    return jsonable_encoder(
        {column.key: getattr(row, column.key) for column in row.__table__.columns},
        custom_encoder={Decimal: str},
    )


def _restore_piggy_deleted_row(
    db: Session,
    model: type[PiggyBankTransaction | Expense | PayrollEntry],
    snapshot: dict[str, Any],
) -> None:
    columns = model.__table__.columns
    values = {}
    for key, value in snapshot.items():
        if key not in columns:
            continue
        if value is not None and isinstance(columns[key].type, DateTime):
            value = datetime.fromisoformat(value)
        if value is not None and isinstance(columns[key].type, Numeric):
            value = Decimal(value)
        values[key] = value
    db.add(model(**values))


@app.delete("/api/owner/piggy-bank/transactions/{tx_id}")
def delete_piggy_bank_transaction(
    tx_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    _ensure_staff_role(session_data, {"owner", "accountant"})
    tx = db.get(PiggyBankTransaction, tx_id)
    if tx is None or tx.deleted_at is not None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Операция не найдена")
    tx_titles = {
        "adjust": "Корректировка",
        "manual_deposit": "Внесение в копилку",
        "material_withdrawal": "Снятие на материалы",
        "other_withdrawal": "Снятие на прочие расходы",
        "debt_repayment": "Возврат долга копилки",
        "expense": "Расход из копилки",
    }
    if tx.transaction_type not in tx_titles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Системную операцию удалить нельзя (начисление/авто-возврат от заказа)",
        )
    linked_expense_id = tx.expense_id
    group = {"wash": "Мойка", "detailing": "Детейлинг", "general": "Общая"}.get(tx.resource_group)
    description = " · ".join(filter(None, [
        tx_titles[tx.transaction_type], f"{money(tx.amount):+f} ₽", tx.date, group, tx.purpose,
    ]))
    snapshot: dict[str, Any] = {"transaction": _piggy_deleted_row_snapshot(tx), "payroll": []}
    # Сначала удаляем саму транзакцию, чтобы разорвать FK piggy->expense:
    # иначе удаление Expense каскадно снесёт строку piggy на уровне БД,
    # и повторный DELETE той же строки даст warning «0 rows matched».
    deleted = db.execute(sa_delete(PiggyBankTransaction).where(
        PiggyBankTransaction.id == tx_id,
        PiggyBankTransaction.deleted_at.is_(None),
    ))
    if not deleted.rowcount:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Операция не найдена")
    if linked_expense_id:
        linked_payrolls = db.scalars(
            select(PayrollEntry).where(PayrollEntry.expense_id == linked_expense_id)
        ).all()
        for entry in linked_payrolls:
            snapshot["payroll"].append(_piggy_deleted_row_snapshot(entry))
            db.delete(entry)
        linked_expense = db.get(Expense, linked_expense_id)
        if linked_expense is not None:
            snapshot["expense"] = _piggy_deleted_row_snapshot(linked_expense)
            db.delete(linked_expense)
    audit = log_action(
        db, action=PIGGY_DELETE_ACTION, session_data=session_data,
        object_type="piggy", object_id=tx_id, detail=description,
    )
    db.add(PiggyDeletion(audit_id=audit.id, snapshot=snapshot))
    db.commit()
    return {"ok": True, "deletedId": tx_id}


@app.post("/api/owner/piggy-bank/deletions/{deletion_id}/restore")
def restore_piggy_bank_transaction(
    deletion_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    _ensure_staff_role(session_data, {"owner", "accountant"})
    deletion = db.get(PiggyDeletion, deletion_id)
    if deletion is None:
        raise HTTPException(status_code=404, detail="Для этой операции нет данных восстановления")
    transaction = deletion.snapshot["transaction"]
    result = {"ok": True, "restoredId": transaction["id"]}
    claimed = db.execute(sa_update(PiggyDeletion).where(
        PiggyDeletion.audit_id == deletion_id,
        PiggyDeletion.restored_at.is_(None),
    ).values(restored_at=_now()))
    if not claimed.rowcount:
        return result

    if transaction["transaction_type"] == "debt_repayment" and transaction.get("spent_by_id"):
        _check_piggy_debt_reduction(db, transaction["spent_by_id"], abs(money(transaction["amount"])))

    try:
        if "expense" in deletion.snapshot:
            _restore_piggy_deleted_row(db, Expense, deletion.snapshot["expense"])
            db.flush()
        _restore_piggy_deleted_row(db, PiggyBankTransaction, transaction)
        for entry in deletion.snapshot["payroll"]:
            _restore_piggy_deleted_row(db, PayrollEntry, entry)
        log_action(
            db, action="piggy.transaction.restore", session_data=session_data,
            object_type="piggy", object_id=transaction["id"],
        )
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Восстановление невозможно: операция уже существует или изменились связанные записи",
        ) from exc
    return result


def _deposit_balance(db: Session, client_id: str) -> Decimal:
    return money(db.scalar(select(func.sum(DepositTransaction.amount)).where(
        DepositTransaction.client_id == client_id
    )) or 0)


def _deposit_add_transaction(
    db: Session,
    client_id: str,
    txn_type: str,
    amount: float,
    description: str,
    *,
    date: str,
    booking_id: str | None = None,
    created_by_id: str | None = None,
    op_key: str | None = None,
    op_fingerprint: str | None = None,
) -> DepositTransaction:
    amount_dec = money(amount)
    balance_after = _deposit_balance(db, client_id) + amount_dec
    txn = DepositTransaction(
        id=f"dep-{uuid4()}",
        client_id=client_id,
        date=date,
        transaction_type=txn_type,
        amount=amount_dec,
        balance_after=balance_after,
        description=description,
        booking_id=booking_id,
        created_by_id=created_by_id,
        op_key=op_key, op_fingerprint=op_fingerprint,
        created_at=_now(),
    )
    db.add(txn)
    return txn


def _post_deposit_amount(
    db: Session, client_id: str, payload: DepositTopUpRequest | DepositAdjustRequest, session_data: dict,
) -> tuple[Client, DepositTransaction]:
    client = _lock_deposit_client(db, client_id, payload.clientId)
    key, fingerprint = request_identity(payload, session_data)
    previous = _deposit_replay(db, key, fingerprint)
    if previous is not None:
        return client, previous
    _require_deposit_active(client)
    topup = isinstance(payload, DepositTopUpRequest)
    txn = _deposit_add_transaction(
        db, client_id, "topup" if topup else "adjust", payload.amount,
        payload.note.strip() or ("Пополнение депозита" if topup else "Корректировка депозита"),
        date=payload.date or _business_now().strftime("%d.%m.%Y"),
        created_by_id=session_data["actorId"], op_key=key, op_fingerprint=fingerprint,
    )
    saved = _flush_deposit(db, txn)
    if topup and saved is txn:
        change_archive(db, client, False, "deposit.topup", session_data)
    db.commit()
    return client, saved


def _deposit_txn_payload(
    db: Session, txn: DepositTransaction, *, vehicle: tuple[str | None, str | None] | None = None,
) -> DepositTransactionPayload:
    if vehicle is None and txn.booking_id:
        booking = db.get(Booking, txn.booking_id)
        if booking is not None:
            vehicle = (booking.car, booking.plate)
    car, plate = vehicle or ("", "")
    return DepositTransactionPayload(
        id=txn.id,
        clientId=txn.client_id,
        date=txn.date,
        transaction_type=txn.transaction_type,
        amount=float(txn.amount),
        balance_after=float(txn.balance_after),
        description=txn.description or "",
        bookingId=txn.booking_id,
        createdById=txn.created_by_id,
        createdAt=_as_utc(txn.created_at),
        car=car or "",
        plate=plate or "",
    )


def _deposit_month_label() -> str:
    return _business_now().strftime("%m.%Y")
def _deposit_month_of(date_str: str) -> str:
    parts = (date_str or "").split(".")
    if len(parts) == 3:
        return f"{parts[1]}.{parts[2]}"
    return ""


def _deposit_month_key(month: str) -> tuple[int, int]:
    """Сортируемый ключ месяца «MM.YYYY» → (год, месяц).

    P1-9: месяцы сравнивались и сортировались как строки, поэтому с 01.2027
    порядок и остатки на начало месяца считались неверно («12.2026» < «01.2027»
    строкой ложно).
    """
    match = re.fullmatch(r"(\d{2})\.(\d{4})", (month or "").strip())
    if not match:
        return (0, 0)
    return (int(match.group(2)), int(match.group(1)))


def _deposit_month_wash_total_for(db: Session, client_id: str, month: str) -> float:
    return float(sum(amount for _, amount in _deposit_month_bookings_for(db, client_id, month)))


def _deposit_plan_key(value: str | None) -> str:
    plan = (value or "").strip() or "fee"
    return plan if plan in {"fee", "washes", "per_wash", "unlimited"} else "fee"


def _deposit_prev_month(month: str) -> str:
    try:
        m, y = month.split(".")
        yi = int(y) - (1 if int(m) == 1 else 0)
        mi = 12 if int(m) == 1 else int(m) - 1
        return f"{mi:02d}.{yi}"
    except (ValueError, TypeError):
        return ""


def _deposit_month_wash_count_for(db: Session, client_id: str, month: str) -> int:
    return len(_deposit_month_bookings_for(db, client_id, month))


def _deposit_carried_washes(db: Session, client: Client, month: str) -> int:
    prev = _deposit_prev_month(month)
    row = db.scalar(
        select(DepositMonth).where(
            DepositMonth.client_id == client.id,
            DepositMonth.month == prev,
        )
    )
    return int(row.carryover_washes or 0) if row else 0


def _deposit_wash_limit(db: Session, client: Client, month: str, *, carried: int | None = None) -> int:
    """Лимит моек по плану 'washes' (включённые + перенесённые)."""
    if _deposit_plan_key(client.deposit_plan or "") != "washes":
        return 0
    included = int(client.deposit_washes_included or 0)
    if not bool(client.deposit_washes_carryover):
        return included
    return included + (carried if carried is not None else _deposit_carried_washes(db, client, month))


def _deposit_month_wash_extra(db: Session, client: Client, month: str) -> float:
    """Сумма цен моек сверх включённого лимита по плану 'washes'."""
    if _deposit_plan_key(client.deposit_plan or "") != "washes":
        return 0.0
    limit = _deposit_wash_limit(db, client, month)
    month_rows = _deposit_month_bookings_for(db, client.id, month)
    return float(sum(amount for _, amount in month_rows[limit:]))


def _deposit_month_bookings_for(
    db: Session, client_id: str, month: str,
) -> list[tuple[Booking, Decimal]]:
    """Возвращает завершённые мойки с фактическим списанием из депозита."""
    charges = (
        select(DepositTransaction.booking_id, (-func.sum(DepositTransaction.amount)).label("amount"))
        .where(
            DepositTransaction.client_id == client_id,
            DepositTransaction.transaction_type == "wash_deduction",
            DepositTransaction.booking_id.is_not(None),
            DepositTransaction.amount < 0,
            func.substr(DepositTransaction.date, 4) == month,
        )
        .group_by(DepositTransaction.booking_id)
        .subquery()
    )
    rows = db.execute(
        select(Booking, charges.c.amount)
        .join(charges, charges.c.booking_id == Booking.id)
        .where(
            Booking.client_id == client_id,
            Booking.payment_type == "credit",
            Booking.status == "completed",
            Booking.deleted_at.is_(None),
        )
    )
    month_rows = list(rows.tuples())

    def _sort_key(booking: Booking) -> tuple:
        # P2-13: время завершения бывает aware (только что созданная мойка) и
        # naive (прочитано из SQLite) — приводим к naive UTC, иначе сравнение
        # двух записей падает с TypeError.
        stamp = booking.completed_at or booking.created_at or _now()
        if isinstance(stamp, datetime) and stamp.tzinfo is not None:
            stamp = stamp.astimezone(UTC).replace(tzinfo=None)
        return (booking.date or "", stamp)

    month_rows.sort(key=lambda row: _sort_key(row[0]))
    return month_rows


def _deposit_month_payable(client: Client, wash_total: float, wash_count: int, limit: int) -> float:
    """Сколько клиент должен заплатить за месяц по своему типу абонемента."""
    plan = _deposit_plan_key(client.deposit_plan or "")
    subscription = float(client.deposit_monthly or 0)
    if plan == "per_wash":
        return wash_total
    if plan == "washes":
        unit = float(client.deposit_wash_price or 0)
        if unit <= 0:
            unit = subscription / limit if limit > 0 else 0.0
        covered = float(min(wash_count, limit)) * unit
        extra = float(max(0, wash_count - limit)) * unit
        return max(0.0, subscription - covered) + extra
    return max(0.0, subscription - wash_total)


def _deposit_months_active(start_month: str) -> int:
    match = re.fullmatch(r"(\d{2})\.(\d{4})", (start_month or "").strip())
    if not match:
        return 0
    start_total = int(match.group(2)) * 12 + int(match.group(1))
    now = _business_now()
    return max(0, (now.year * 12 + now.month) - start_total + 1)


def _deposit_wash_charges(*columns):
    """Те же завершённые мойки с фактическим списанием, что в _deposit_month_bookings_for."""
    tx = DepositTransaction
    # EXISTS проверяет только записи выбранных списаний по первичному ключу.
    # При обычном JOIN SQLite может перебрать всю историю для каждого визита.
    completed = select(Booking.id).where(
        Booking.id == tx.booking_id, Booking.client_id == tx.client_id,
        Booking.payment_type == "credit", Booking.status == "completed", Booking.deleted_at.is_(None),
    ).exists()
    return select(*columns).where(
        tx.transaction_type == "wash_deduction", tx.amount < 0, tx.booking_id.is_not(None), completed,
    )


def _deposit_month_usage(db: Session, client_id: str) -> dict[str, tuple[Decimal, int]]:
    # Месяц определяется датой списания. Несколько списаний по одной записи
    # складываются до подсчёта моек, в том же порядке вычислений, что при закрытии.
    tx = DepositTransaction
    month = func.substr(tx.date, 4)
    query = (
        _deposit_wash_charges(month, -func.sum(tx.amount))
        .where(tx.client_id == client_id)
        .group_by(month, tx.booking_id)
    )
    usage: dict[str, tuple[Decimal, int]] = {}
    for label, amount in db.execute(query):
        total, count = usage.get(label, (Decimal(0), 0))
        usage[label] = total + amount, count + 1
    return usage


def _deposit_month_rows(
    db: Session,
    client: Client,
    transactions: list[DepositTransaction],
    closed_months: dict[str, DepositMonth],
    usage: dict[str, tuple[Decimal, int]],
) -> list[DepositMonthBreakdown]:
    grouped: dict[str, list[DepositTransaction]] = {}
    for txn in transactions:
        if label := _deposit_month_of(txn.date):
            grouped.setdefault(label, []).append(txn)
    months = set(grouped)
    months.update(closed_months)
    changes = {label: sum((t.amount for t in txns), Decimal(0)) for label, txns in grouped.items()}
    # При совпадении ключей (например, старые нестандартные даты) начальный
    # остаток включает только операции со строго меньшим ключом месяца.
    starts: dict[tuple[int, int], Decimal] = {}
    balance = Decimal(0)
    for month in sorted(months, key=_deposit_month_key):
        starts.setdefault(_deposit_month_key(month), balance)
        balance += changes.get(month, 0)

    rows: list[DepositMonthBreakdown] = []
    for month in sorted(months, key=_deposit_month_key, reverse=True):
        month_txns = grouped.get(month, [])
        balance_before = starts[_deposit_month_key(month)]
        closed_row = closed_months.get(month)
        previous = closed_months.get(_deposit_prev_month(month))
        carried = int(previous.carryover_washes or 0) if previous else 0
        wash_total, wash_count = usage.get(month, (Decimal(0), 0))
        rows.append(
            DepositMonthBreakdown(
                month=month,
                washTotal=float(closed_row.wash_total if closed_row else wash_total),
                washCount=(
                    closed_row.wash_count if closed_row and closed_row.wash_count is not None
                    else wash_count
                ),
                subscription=float(closed_row.subscription) if closed_row else float(client.deposit_monthly or 0),
                washLimit=closed_row.wash_limit if closed_row else _deposit_wash_limit(db, client, month, carried=carried),
                carriedWashes=int(closed_row.carryover_washes or 0) if closed_row else carried,
                topUp=float(sum(t.amount for t in month_txns if t.transaction_type == "topup")),
                adjust=float(sum(t.amount for t in month_txns if t.transaction_type == "adjust")),
                closed=closed_row is not None,
                balanceStart=float(balance_before),
                balanceAfter=float(balance_before + changes.get(month, 0)),
            )
        )
    return rows


def _deposit_overview(
    db: Session, client_id: str, client: Client
) -> DepositOverview:
    month = _deposit_month_label()
    usage = _deposit_month_usage(db, client_id)
    total, wash_count = usage.get(month, (Decimal(0), 0))
    wash_total = float(total)
    month_subscription = float(client.deposit_monthly or 0)
    plan = _deposit_plan_key(client.deposit_plan or "")
    min_balance = int(client.deposit_min_balance or 0)

    transaction_rows = db.execute(
        select(DepositTransaction, Booking.car, Booking.plate)
        .outerjoin(Booking, Booking.id == DepositTransaction.booking_id)
        .where(DepositTransaction.client_id == client_id)
        .order_by(DepositTransaction.created_at.asc())
    ).all()
    transactions = [txn for txn, _, _ in transaction_rows]
    balance = sum((txn.amount for txn in transactions), Decimal(0))

    closed_months = db.scalars(
        select(DepositMonth)
        .where(DepositMonth.client_id == client_id)
        .order_by(DepositMonth.month.desc())
    ).all()
    closed_by_month = {row.month: row for row in closed_months}
    previous = closed_by_month.get(_deposit_prev_month(month))
    carried = int(previous.carryover_washes or 0) if previous else 0
    wash_limit = _deposit_wash_limit(db, client, month, carried=carried)
    month_payable = _deposit_month_payable(client, wash_total, wash_count, wash_limit)

    total_topups = sum(t.amount for t in transactions if t.transaction_type == "topup")
    total_wash_debits = sum(
        t.amount for t in transactions if t.transaction_type == "wash_deduction"
    )
    total_wash_count = sum(
        1 for t in transactions if t.transaction_type == "wash_deduction"
    )
    avg_wash = abs(total_wash_debits) / total_wash_count if total_wash_count else 0.0

    return DepositOverview(
        clientId=client.id,
        clientName=client.name,
        depositActive=bool(client.deposit_active),
        balance=float(balance),
        depositMonthly=int(client.deposit_monthly or 0),
        depositStartMonth=client.deposit_start_month or "",
        depositPlan=plan,
        depositWashesIncluded=int(client.deposit_washes_included or 0),
        depositWashesCarryover=bool(client.deposit_washes_carryover),
        depositMinBalance=min_balance,
        depositBillingDay=int(client.deposit_billing_day or 1),
        depositWashPrice=int(client.deposit_wash_price or 0),
        monthLabel=month,
        monthWashTotal=wash_total,
        monthWashCount=wash_count,
        monthSubscription=month_subscription,
        monthPayable=month_payable,
        planWashLimit=wash_limit,
        washesLeft=max(0, wash_limit - wash_count) if wash_limit else 0,
        carriedWashes=carried,
        needsTopUp=bool(min_balance > 0 and balance < min_balance),
        monthPending=month not in closed_by_month,
        stats=DepositStats(
            totalTopUps=float(total_topups),
            totalWashDebits=float(abs(total_wash_debits)),
            totalAdjustments=float(
                sum(
                    t.amount
                    for t in transactions
                    if t.transaction_type in ("adjust", "month_return") and t.amount < 0
                )
            ),
            totalWashCount=total_wash_count,
            avgWashPrice=round(float(avg_wash), 2),
            monthsActive=_deposit_months_active(client.deposit_start_month or ""),
            startMonth=client.deposit_start_month or "",
        ),
        transactions=[
            _deposit_txn_payload(db, txn, vehicle=(car, plate))
            for txn, car, plate in reversed(transaction_rows)
        ],
        closedMonths=[
            DepositMonthPayload(
                id=dm.id,
                clientId=dm.client_id,
                month=dm.month,
                subscription=float(dm.subscription or 0),
                washTotal=float(dm.wash_total or 0),
                balanceAfter=float(dm.balance_after or 0),
                carryoverWashes=int(dm.carryover_washes or 0),
                closedAt=_as_utc(dm.closed_at) if dm.closed_at else None,
            )
            for dm in closed_months
        ],
        monthRows=_deposit_month_rows(db, client, transactions, closed_by_month, usage),
    )


@app.get("/api/owner/deposits", response_model=list[DepositSummaryItem])
def list_deposit_clients(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[DepositSummaryItem]:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})
    active = (Client.deleted_at.is_(None), Client.deposit_active.is_(True))
    clients = db.scalars(
        select(Client).where(*active).order_by(Client.name.asc()).options(load_only(
            Client.id, Client.name, Client.deposit_monthly, Client.deposit_min_balance,
            Client.deposit_plan, Client.deposit_start_month, Client.deposit_washes_included,
            Client.deposit_washes_carryover,
        ))
    ).all()
    if not clients:
        return []
    month = _deposit_month_label()
    active_ids = select(Client.id).where(*active)
    tx = DepositTransaction
    # SUM(NUMERIC) в SQLite может округлить до float. Складываем Decimal,
    # читая только две колонки и не материализуя всю историю абонементов.
    balances: dict[str, Decimal] = {}
    amounts = select(tx.client_id, tx.amount).where(tx.client_id.in_(active_ids)).execution_options(yield_per=1000)
    for client_id, amount in db.execute(amounts):
        balances[client_id] = balances.get(client_id, Decimal(0)) + amount
    counts = (
        _deposit_wash_charges(tx.client_id, func.count(tx.booking_id.distinct()))
        .where(tx.client_id.in_(active_ids), func.substr(tx.date, 4) == month)
        .group_by(tx.client_id)
    )
    wash_counts = {client_id: count for client_id, count in db.execute(counts)}
    previous = _deposit_prev_month(month)
    dm = DepositMonth
    closed = {
        (client_id, label): int(carried or 0)
        for client_id, label, carried in db.execute(
            select(dm.client_id, dm.month, dm.carryover_washes)
            .where(dm.client_id.in_(active_ids), dm.month.in_((previous, month)))
        )
    }
    items: list[DepositSummaryItem] = []
    for c in clients:
        balance = balances.get(c.id, Decimal(0))
        min_balance = int(c.deposit_min_balance or 0)
        wash_count = wash_counts.get(c.id, 0)
        limit = _deposit_wash_limit(db, c, month, carried=closed.get((c.id, previous), 0))
        items.append(
            DepositSummaryItem(
                clientId=c.id,
                clientName=c.name,
                depositMonthly=int(c.deposit_monthly or 0),
                balance=float(balance),
                active=True,
                depositPlan=_deposit_plan_key(c.deposit_plan or ""),
                monthLabel=month,
                monthWashCount=wash_count,
                planWashLimit=limit,
                washesLeft=max(0, limit - wash_count) if limit else 0,
                needsTopUp=bool(min_balance > 0 and balance < min_balance),
                monthPending=(c.id, month) not in closed,
                startMonth=c.deposit_start_month or "",
            )
        )
    return items


@app.patch("/api/owner/deposits/{client_id}", response_model=DepositOverview)
def update_deposit_subscription(
    client_id: str,
    payload: DepositSubscriptionUpdateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositOverview:
    _ensure_staff_role(session_data, {"owner", "admin"})
    client = _lock_deposit_client(db, client_id, payload.clientId)
    if payload.depositActive is not None:
        client.deposit_active = payload.depositActive
    if payload.depositMonthly is not None:
        client.deposit_monthly = payload.depositMonthly
    if payload.depositStartMonth:
        client.deposit_start_month = payload.depositStartMonth
    elif client.deposit_active and not client.deposit_start_month:
        client.deposit_start_month = _deposit_month_label()
    if payload.depositPlan:
        client.deposit_plan = payload.depositPlan
    if payload.depositWashesIncluded is not None:
        client.deposit_washes_included = payload.depositWashesIncluded
    if payload.depositWashesCarryover is not None:
        client.deposit_washes_carryover = payload.depositWashesCarryover
    if payload.depositMinBalance is not None:
        client.deposit_min_balance = payload.depositMinBalance
    if payload.depositBillingDay is not None:
        client.deposit_billing_day = payload.depositBillingDay
    if payload.depositWashPrice is not None:
        client.deposit_wash_price = payload.depositWashPrice
    client.updated_at = _now()
    db.commit()
    db.refresh(client)
    return _deposit_overview(db, client_id, client)


@app.post("/api/owner/deposits/{client_id}/topup", response_model=DepositTransactionPayload)
def deposit_topup(
    client_id: str,
    payload: DepositTopUpRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositTransactionPayload:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})
    _, txn = _post_deposit_amount(db, client_id, payload, session_data)
    return _deposit_txn_payload(db, txn)


@app.post("/api/owner/deposits/{client_id}/adjust", response_model=DepositOverview)
def deposit_adjust(
    client_id: str,
    payload: DepositAdjustRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositOverview:
    _ensure_staff_role(session_data, {"owner", "admin"})
    client, _ = _post_deposit_amount(db, client_id, payload, session_data)
    return _deposit_overview(db, client_id, client)



@app.get("/api/owner/deposits/export-all.xlsx", response_model=None)
def deposit_export_all_excel(
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> Response:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})
    from .exports import build_deposit_export_all

    try:
        export_file = build_deposit_export_all(db, date_from=date_from, date_to=date_to)
    except ValueError as exc:
        raise HTTPException(422, "Проверьте даты начала и окончания периода выгрузки.") from exc
    return _download_response(export_file)


@app.post("/api/owner/deposits/export-all.xlsx/telegram", response_model=OwnerExportDeliveryPayload)
def deposit_export_all_excel_telegram(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerExportDeliveryPayload:
    _ensure_staff_role(session_data, {"owner", "admin"})
    from .exports import build_deposit_export_all

    export_file = build_deposit_export_all(db)
    return _send_export_to_telegram(db, session_data["actorId"], export_file)


@app.post("/api/owner/deposits/{client_id}/export.xlsx/telegram", response_model=OwnerExportDeliveryPayload)
def deposit_export_excel_telegram(
    client_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerExportDeliveryPayload:
    _ensure_staff_role(session_data, {"owner", "admin"})
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    from .exports import build_deposit_export

    export_file = build_deposit_export(
        db, client, _deposit_overview(db, client_id, client)
    )
    return _send_export_to_telegram(db, session_data["actorId"], export_file)


@app.get("/api/owner/deposits/{client_id}", response_model=DepositOverview)
def get_deposit_overview(
    client_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositOverview:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    return _deposit_overview(db, client_id, client)


def _lookup_deposit_operation(
    db: Session, client_id: str, payload: DepositTopUpRequest | DepositAdjustRequest | DepositWashRequest,
    session_data: dict,
) -> DepositTransaction:
    roles = {"owner", "admin", "accountant"} if isinstance(payload, DepositTopUpRequest) else {"owner", "admin"}
    _ensure_staff_role(session_data, roles)
    if payload.clientId != client_id:
        raise HTTPException(422, "Клиент в запросе не совпадает с выбранным абонентом.")
    return lookup_saved(db, DepositTransaction, payload, session_data)


@app.post("/api/owner/deposits/{client_id}/topup/lookup", response_model=DepositTransactionPayload)
def lookup_topup(
    client_id: str, payload: DepositTopUpRequest,
    session_data: dict = Depends(_require_session), db: Session = Depends(get_db),
) -> DepositTransactionPayload:
    txn = _lookup_deposit_operation(db, client_id, payload, session_data)
    return _deposit_txn_payload(db, txn)


@app.post("/api/owner/deposits/{client_id}/adjust/lookup", response_model=DepositOverview)
def lookup_adjustment(
    client_id: str, payload: DepositAdjustRequest,
    session_data: dict = Depends(_require_session), db: Session = Depends(get_db),
) -> DepositOverview:
    _lookup_deposit_operation(db, client_id, payload, session_data)
    return get_deposit_overview(client_id, session_data, db)


@app.post("/api/owner/deposits/{client_id}/washes/lookup", response_model=DepositOverview)
def lookup_deposit_wash(
    client_id: str, payload: DepositWashRequest,
    session_data: dict = Depends(_require_session), db: Session = Depends(get_db),
) -> DepositOverview:
    _lookup_deposit_operation(db, client_id, payload, session_data)
    return get_deposit_overview(client_id, session_data, db)


@app.post("/api/owner/deposits/{client_id}/washes", response_model=DepositOverview)
def deposit_record_wash(
    client_id: str,
    payload: DepositWashRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositOverview:
    _ensure_staff_role(session_data, {"owner", "admin"})
    client = _lock_deposit_client(db, client_id, payload.clientId)
    op_key, fingerprint = request_identity(payload, session_data)
    if _deposit_replay(db, op_key, fingerprint) is not None:
        return _deposit_overview(db, client_id, client)
    _require_deposit_active(client)
    service_name, service_id = _resolve_wash_service(db, payload)
    booking_date = payload.date or _business_now().strftime("%d.%m.%Y")
    booking_time = payload.time or _business_now().strftime("%H:%M")

    month = _deposit_month_of(booking_date)
    closed_month = db.scalar(
        select(DepositMonth).where(
            DepositMonth.client_id == client_id,
            DepositMonth.month == month,
        )
    )
    if closed_month is not None:
        # P2-13: такая мойка списывалась с депозита, но в закрытый месяц уже
        # не попадала — ни в копилку, ни в доли владельцев.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Месяц {month} закрыт: мойка не попадёт в копилку и доли. Укажите другую дату.",
        )

    plan = _deposit_plan_key(client.deposit_plan or "")
    tariff = float(client.deposit_wash_price or 0)
    # P2-13: int(charge) отбрасывал копейки, а с депозита списывалась полная
    # сумма — выручка и списание расходились. Округляем один раз и одинаково.
    charge = float(money_int(float(payload.price)))
    charge_note = ""
    if plan == "per_wash" and tariff > 0:
        charge = float(money_int(tariff))
        charge_note = f" (тариф {int(charge)} ₽ за мойку)"

    booking = Booking(
        id=f"b-{uuid4()}",
        client_id=client.id,
        client_name=client.name,
        client_phone=client.phone,
        service=service_name,
        service_id=service_id,
        date=booking_date,
        time=booking_time,
        duration=max(1, int(payload.duration or 30)),
        price=money_int(charge),
        status="completed",
        box="",
        payment_type="credit",
        payment_settled=True,
        notes="Запись через депозит (цех малярка)",
        car=payload.car,
        plate=payload.plate,
        plate_type=payload.plateType or "russian",
        completed_at=_now(),
        source="manual",
    )
    db.add(booking)
    db.flush()

    if payload.workerId:
        db.add(
            BookingWorker(
                booking_id=booking.id,
                worker_id=payload.workerId,
                worker_name=payload.workerName or "Мастер",
                percent=max(0, min(100, int(payload.workerPercent))),
                pay_type="percent",
                fixed_amount=None,
            )
        )

    txn = _deposit_add_transaction(
        db,
        client_id,
        "wash_deduction",
        -charge,
        f"Мойка {payload.plate or payload.car or 'авто'} ({booking_date}){charge_note}",
        date=booking_date,
        booking_id=booking.id, created_by_id=session_data["actorId"],
        op_key=op_key, op_fingerprint=fingerprint,
    )
    if _flush_deposit(db, txn) is not txn:
        return _deposit_overview(db, client_id, client)
    change_archive(db, client, False, "deposit.wash", session_data)

    # P2-13: мойка вне абонемента — тариф per_wash или сверх лимита плана
    # washes. Это платная выручка, закрытие месяца её не возвращает, поэтому
    # сплит (копилка + доли владельцев) проводим сразу: раньше такие мойки
    # списывались с депозита и не попадали никуда.
    covered = True
    if plan == "per_wash":
        covered = False
    elif plan == "washes":
        limit = _deposit_wash_limit(db, client, month)
        month_rows = _deposit_month_bookings_for(db, client_id, month)
        position = next(
            (index for index, (row, _) in enumerate(month_rows) if row.id == booking.id),
            None,
        )
        covered = position is not None and limit > 0 and position < limit
    if not covered:
        db.flush()
        _process_piggy_bank_for_booking(db, booking, force_credit_replay=True)
        _process_owner_profit_share(db, booking, force_credit_replay=True)

    # Депозитная мойка сразу завершена: замораживаем авто-сплит (для
    # включённых в абонемент проводок нет, доиграет settle-month; история
    # не поплывёт при смене настроек).
    _freeze_booking_split(db, booking)

    db.commit()
    return _deposit_overview(db, client_id, client)


@app.post("/api/owner/deposits/{client_id}/settle-month", response_model=DepositOverview)
def deposit_settle_month(
    client_id: str,
    payload: DepositSettleRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DepositOverview:
    _ensure_staff_role(session_data, {"owner", "admin"})
    client = _lock_deposit_client(db, client_id, payload.clientId)

    month = payload.month
    if _deposit_month_key(month) > _deposit_month_key(_deposit_month_label()):
        # P2-13: будущий месяц закрывать бессмысленно — моек в нём ещё нет,
        # а месяц становится «закрытым» и блокирует последующие записи.
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Нельзя закрыть будущий месяц",
        )
    existing = db.scalar(
        select(DepositMonth).where(
            DepositMonth.client_id == client_id,
            DepositMonth.month == month,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=400, detail="Месяц уже закрыт")

    month_rows = _deposit_month_bookings_for(db, client_id, month)
    # Не закрываем период по неполному журналу из старой базы. Удалённая
    # либо изменённая до обновления мойка требует сверки, а не потери возврата.
    charged = db.scalar(select(-func.sum(DepositTransaction.amount)).where(
        DepositTransaction.client_id == client_id,
        DepositTransaction.transaction_type == "wash_deduction",
        DepositTransaction.amount < 0,
        func.substr(DepositTransaction.date, 4) == month,
    )) or Decimal(0)
    wash_total = sum(amount for _, amount in month_rows)
    if money(charged) != money(wash_total):
        raise HTTPException(409, "Не найдены все депозитные мойки месяца. Восстановите записи и сверьте журнал.")
    wash_limit = _deposit_wash_limit(db, client, month)
    # T5: точные деньги — модель хранит Numeric, квантуем на записи.
    subscription = money(client.deposit_monthly or 0)
    wash_total = money(wash_total)

    carryover_washes = 0
    if (
        _deposit_plan_key(client.deposit_plan or "") == "washes"
        and bool(client.deposit_washes_carryover)
    ):
        carryover_washes = max(0, wash_limit - len(month_rows))

    closed_month = DepositMonth(
        id=f"dm-{uuid4()}",
        client_id=client_id,
        month=month,
        subscription=subscription,
        wash_total=wash_total,
        carryover_washes=carryover_washes,
        wash_limit=wash_limit,
        wash_count=len(month_rows),
        closed_at=_now(),
        created_at=_now(),
    )

    # Возврат — строго по настройкам услуг: доигрываем сплит кредитных записей
    # месяца (копилка по piggyPayType/Value/Target + доли владельцев).
    # Мастера уже получили зарплату при записи, их не трогаем.
    # Планы: fee/unlimited — все записи; washes — только включённые в лимит
    # (сверх лимита остаются списанными); per_wash — возврата нет
    # (тариф списан при мойке, копилка не участвует — см. test_per_wash).
    plan_key = _deposit_plan_key(client.deposit_plan or "")
    if plan_key == "per_wash":
        eligible = []
    elif plan_key == "washes":
        eligible = month_rows[:wash_limit]
    else:
        eligible = month_rows
    # P2-13: сверхлимитные мойки плана washes — платная выручка (тариф «сверх
    # лимита»), поэтому их сплит тоже проводим, но в возврат они не попадают.
    replay_rows = month_rows if plan_key == "washes" else eligible
    for _booking, _ in replay_rows:
        _process_piggy_bank_for_booking(db, _booking, force_credit_replay=True)
        _process_owner_profit_share(db, _booking, force_credit_replay=True)
        if not _booking.money_split_snapshot:
            _freeze_booking_split(db, _booking)

    refund = money(sum(amount for _, amount in eligible))

    closing_balance = money(_deposit_balance(db, client_id))
    if refund > 0:
        _deposit_add_transaction(
            db,
            client_id,
            "month_return",
            float(refund),
            f"Закрытие {month}: возврат моек (копилка и владельцы — по настройкам услуг)",
            date=_business_now().strftime("%d.%m.%Y"),
        )
    closed_month.balance_after = closing_balance + refund
    db.add(closed_month)

    try:
        db.commit()
    except IntegrityError:
        # T5: гонка двух закрытий месяца — побеждает одна, второй replay.
        # Последовательный повтор отклонён выше 400-й ("Месяц уже закрыт").
        db.rollback()
        existing_month = db.scalar(
            select(DepositMonth).where(
                DepositMonth.client_id == client_id,
                DepositMonth.month == month,
            )
        )
        if existing_month is not None:
            return _deposit_overview(db, client_id, client)
        raise
    return _deposit_overview(db, client_id, client)


@app.get("/api/owner/deposits/{client_id}/export.xlsx")
def deposit_export_excel(
    client_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> Response:
    _ensure_staff_role(session_data, {"owner", "admin", "accountant"})
    client = db.get(Client, client_id)
    if client is None:
        raise HTTPException(status_code=404, detail="Клиент не найден")
    from .exports import build_deposit_export

    export_file = build_deposit_export(
        db, client, _deposit_overview(db, client_id, client)
    )
    return _download_response(export_file)


# ---------------------------------------------------------------------------

# Wallet Endpoints

# ---------------------------------------------------------------------------





def _week_bounds() -> tuple[date, date]:

    today = _local_today()

    saturday = today - timedelta(days=(today.weekday() - 5) % 7)

    friday = saturday + timedelta(days=6)

    return saturday, friday


def _dmy(d: date) -> str:

    return f"{d.day:02d}.{d.month:02d}.{d.year}"


def _dmy_to_date(s: str) -> date:

    return parse_dmy(s)


def _stored_date_in_range(value: str, date_from: date, date_to: date) -> bool:
    try:
        parsed = parse_dmy(value)
    except (TypeError, ValueError):
        return False
    return date_from <= parsed <= date_to





@app.get("/api/owner/wallet", response_model=WalletResponse)

def get_wallet(
    date_from: str | None = None,
    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> WalletResponse:

    _ensure_staff_role(session_data, {"owner", "accountant"})



    saturday, friday = _week_bounds()
    if date_from:
        saturday = _dmy_to_date(_parse_booking_date_param(date_from))
    if date_to:
        friday = _dmy_to_date(_parse_booking_date_param(date_to))
    try:
        validate_range(saturday, friday)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    week_start_str = _dmy(saturday)

    week_end_str = _dmy(friday)

    week_start_iso = saturday.isoformat()

    week_end_iso = friday.isoformat()

    week_iso_min = min(week_start_iso, week_end_iso).replace("-", "")
    week_iso_max = max(week_start_iso, week_end_iso).replace("-", "")

    incomes = db.scalars(
        select(Income)
        .where(
            Income.date.is_not(None),
            Income.deleted_at.is_(None),
            _dmy_key(Income.date).between(week_iso_min, week_iso_max),
        )
        .order_by(Income.date.desc(), Income.created_at.desc())
    ).all()

    expenses = db.scalars(
        select(Expense)
        .where(
            Expense.date.is_not(None),
            Expense.deleted_at.is_(None),
            _dmy_key(Expense.date).between(week_iso_min, week_iso_max),
        )
        .order_by(Expense.date.desc(), Expense.created_at.desc())
    ).all()

    completed_bookings = db.scalars(
        select(Booking).options(
            load_only(
                Booking.price, Booking.services, Booking.service_id, Booking.is_outsource, Booking.outsource_amount,
                Booking.money_split_snapshot, Booking.money_split_overrides, Booking.materials_written_off,
            ),
            selectinload(Booking.materials).load_only(BookingMaterial.qty, BookingMaterial.unit_price),
            selectinload(Booking.additional_services).load_only(
                BookingAdditionalService.price, BookingAdditionalService.price_mode,
                BookingAdditionalService.is_outsource, BookingAdditionalService.outsource_amount,
            ),
        ).where(
            Booking.status == "completed",
            Booking.deleted_at.is_(None),
            Booking.date.is_not(None),
            _dmy_key(Booking.date).between(week_iso_min, week_iso_max),
        )
    ).all()

    revenue = sum(b.price for b in completed_bookings)

    total_income = sum(i.amount for i in incomes)

    repayment_ids = _repayment_expense_ids(db, [row.id for row in expenses])
    total_expense = sum(e.amount for e in expenses if e.id not in repayment_ids and not is_material_expense(e))

    # Деньги аутсорсера — не наша прибыль (основная услуга и допы).
    outsource_total = sum(_booking_outsource_total(b) for b in completed_bookings)

    catalog = {s.id: s for s in db.scalars(select(Service))} if completed_bookings else {}
    materials_total = sum(report_material_cost(b, catalog) for b in completed_bookings)
    profit = period_profit(revenue - outsource_total - materials_total, total_income, total_expense)



    piggy_balance = money(sum(amount for _, _, amount, _, _ in _piggy_amounts(db)))

    # Archives

    archives_db = db.scalars(

        select(WeeklyArchive).order_by(WeeklyArchive.week_start.desc()).limit(26)

    ).all()



    return WalletResponse(

        weekStart=week_start_str,

        weekEnd=week_end_str,

        revenue=revenue,

        totalIncome=float(total_income),

        totalExpense=float(total_expense),

        outsourceTotal=outsource_total,

        profit=float(profit),

        bookingCount=len(completed_bookings),

        incomes=[

            IncomePayload(

                id=i.id,

                amount=float(money(i.amount)),

                source=i.source,

                note=i.note,

                createdById=i.created_by_id,

                date=i.date,

                resourceGroup=i.resource_group,

                createdAt=i.created_at,

            )

            for i in incomes

        ],

        expenses=[_expense_payload(e, repayment_ids) for e in expenses],

        piggyBankBalance=float(piggy_balance),

        archives=[

            WeeklyArchivePayload(

                id=a.id,

                weekStart=a.week_start,

                weekEnd=a.week_end,

                totalRevenue=a.total_revenue,

                totalIncome=a.total_income,

                totalExpense=a.total_expense,

                bookingCount=a.booking_count,

                incomeCount=a.income_count,

                expenseCount=a.expense_count,

                piggyBankBalance=a.piggy_bank_balance,

                createdAt=a.created_at,

            )

            for a in archives_db

        ],

    )





# ---------------------------------------------------------------------------

# Shift Attendance Endpoints

# ---------------------------------------------------------------------------





@app.get(

    "/api/owner/workers/{worker_id}/shift-attendance",

    response_model=ShiftAttendancePayload,

)

def get_worker_shift_attendance(

    worker_id: str,

    period: str | None = None,

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ShiftAttendancePayload:

    _ensure_staff_role(session_data, {"owner", "admin"})



    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role != "worker":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found"

        )



    # Resolve date range

    if date_from is not None and date_to is not None:

        try:

            d_from = date.fromisoformat(date_from)

            d_to = date.fromisoformat(date_to)

        except ValueError:

            raise HTTPException(

                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,

                detail="date_from and date_to must be in YYYY-MM-DD format",

            )

    elif period is not None:

        d_from, d_to = _period_to_date_range(period)

    else:

        # Default to week if nothing provided

        d_from, d_to = _period_to_date_range("week")



    inspections = _admin_shift_inspections_state(db)

    shift_count, shift_dates = _compute_shift_attendance(

        inspections, worker_id, d_from, d_to

    )

    return ShiftAttendancePayload(

        workerId=worker.id,

        workerName=worker.name,

        shiftCount=shift_count,

        shiftDates=shift_dates,

    )





@app.get(

    "/api/owner/shift-attendance",

    response_model=list[ShiftAttendancePayload],

)

def get_all_workers_shift_attendance(

    period: str = "week",

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[ShiftAttendancePayload]:

    _ensure_staff_role(session_data, {"owner", "admin"})



    d_from, d_to = _period_to_date_range(period)



    active_workers = db.scalars(

        select(StaffUser)

        .where(StaffUser.role == "worker", StaffUser.active.is_(True))

        .order_by(StaffUser.name.asc())

    ).all()



    inspections = _admin_shift_inspections_state(db)



    results: list[ShiftAttendancePayload] = []

    for worker in active_workers:

        shift_count, shift_dates = _compute_shift_attendance(

            inspections, worker.id, d_from, d_to

        )

        results.append(

            ShiftAttendancePayload(

                workerId=worker.id,

                workerName=worker.name,

                shiftCount=shift_count,

                shiftDates=shift_dates,

            )

        )



    # Sort by shiftCount descending

    results.sort(key=lambda x: x.shiftCount, reverse=True)

    return results





@app.get(

    "/api/worker/shift-attendance",

    response_model=ShiftAttendancePayload,

)

def get_own_shift_attendance(

    period: str = "week",

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> ShiftAttendancePayload:

    if session_data.get("role") != "worker":

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden"

        )



    worker_id = session_data["actorId"]

    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role != "worker":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found"

        )



    d_from, d_to = _period_to_date_range(period)



    inspections = _admin_shift_inspections_state(db)

    shift_count, shift_dates = _compute_shift_attendance(

        inspections, worker_id, d_from, d_to

    )

    return ShiftAttendancePayload(

        workerId=worker.id,

        workerName=worker.name,

        shiftCount=shift_count,

        shiftDates=shift_dates,

    )



def _assigned_to_workers(worker_ids: list[str] | set[str]):
    # Вложенный EXISTS в SQLite повторно сканировал назначения для каждого визита.
    # IN сохраняет одну запись и при участии сразу в двух услугах.
    main_ids = select(BookingWorker.booking_id).where(BookingWorker.worker_id.in_(worker_ids))
    extra_ids = (
        select(BookingAdditionalService.booking_id)
        .join(BookingAdditionalService.worker_links)
        .where(AdditionalServiceWorker.worker_id.in_(worker_ids))
    )
    return Booking.id.in_(main_ids.union_all(extra_ids))


def _worker_bookings_query(db: Session, session_data: dict):
    if session_data.get("role") != "worker":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    worker_id = session_data["actorId"]
    worker = db.get(StaffUser, worker_id, options=[load_only(StaffUser.role)])
    if worker is None or worker.role != "worker":
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found")

    return select(Booking).where(
        Booking.deleted_at.is_(None),
        Booking.status != "cancelled",
        _assigned_to_workers([worker_id]),
    )


@app.get("/api/worker/bookings/{booking_id}/earnings", response_model=WorkerBookingEarnings)
def get_worker_booking_earnings(
    booking_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> WorkerBookingEarnings:
    """Тот же расчёт, что в ведомости, только для назначенного мастера."""
    query = _worker_bookings_query(db, session_data).where(Booking.id == booking_id)
    row = db.scalars(query.options(*booking_split_options())).unique().one_or_none()
    if row is None:
        raise HTTPException(404, "Запись не найдена")
    worker_id = session_data["actorId"]
    worker_ids = {link.worker_id for link in row.worker_links}
    penalties = _load_penalties(db, worker_ids=worker_ids, details=False) if worker_ids else []
    split = _booking_split_auto(db, row, _complaints_by_worker(penalties), allocate_owner_ids=False)
    earned = split["master_by_worker"].get(worker_id, 0)
    extra = _salary_additional_earnings(row, split).get(worker_id, 0)
    return WorkerBookingEarnings(
        estimated=row.status != "completed",
        base=split["split_base"],
        materialsCost=split["materials_cost"],
        subtractTotal=sum(item.price for item in row.additional_services if item.price_mode == "subtract"),
        mainEarned=earned - extra,
        additionalEarned=extra,
        total=earned,
    )


def _worker_calendar_payload(booking: Booking) -> WorkerCalendarBookingPayload:
    return WorkerCalendarBookingPayload(
        id=booking.id,
        clientName=_safe_text(booking.client_name),
        service=_safe_text(booking.service),
        serviceId=booking.service_id or "",
        date=_safe_text(booking.date),
        time=_safe_text(booking.time),
        duration=int(booking.duration or 0),
        status=type_cast(BookingStatus, booking.status),
        box=_safe_text(booking.box),
        workers=[
            BookingWorkerPayload(
                workerId=link.worker_id,
                workerName=_safe_text(link.worker_name),
            )
            for link in booking.worker_links
        ],
        car=_safe_text(booking.car) or None,
        plate=_safe_text(booking.plate) or None,
        source=getattr(booking, "source", None) or None,
        referralSource=getattr(booking, "referral_source", None) or "",
        isRepeatVisit=bool(getattr(booking, "is_repeat_visit", False)),
        additionalServices=[
            AdditionalServicePayload(
                id=asvc.id,
                serviceId=asvc.service_id,
                name=_safe_text(asvc.name),
                price=int(asvc.price or 0),
                duration=int(asvc.duration or 0),
                status=asvc.status or "pending",
                priceMode=asvc.price_mode or "add",
                isOutsource=bool(asvc.is_outsource),
                outsourceAmount=None,
                createdAt=asvc.created_at,
                workers=[
                    AdditionalServiceWorkerPayload(
                        workerId=w.worker_id,
                        workerName=_safe_text(w.worker_name),
                        percent=int(w.percent or 0),
                        payType=w.pay_type or "percent",
                        fixedAmount=w.fixed_amount,
                    )
                    for w in asvc.worker_links
                ],
            )
            for asvc in (booking.additional_services or [])
        ],
    )


def _worker_calendar_rows(db: Session, query) -> list[WorkerCalendarBookingPayload]:
    query = query.options(
        load_only(
            Booking.id, Booking.client_name, Booking.service, Booking.service_id,
            Booking.date, Booking.time, Booking.duration, Booking.status, Booking.box,
            Booking.car, Booking.plate, Booking.source, Booking.referral_source,
            Booking.is_repeat_visit,
        ),
        selectinload(Booking.worker_links).load_only(
            BookingWorker.worker_id, BookingWorker.worker_name,
        ),
        selectinload(Booking.additional_services).selectinload(
            BookingAdditionalService.worker_links
        ),
    ).execution_options(yield_per=500)
    with db.scalars(query) as rows:
        return [_worker_calendar_payload(booking) for booking in rows]


@app.get("/api/worker/profile-summary", response_model=WorkerProfileSummary)
def get_worker_profile_summary(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> WorkerProfileSummary:
    """Общие показатели профиля без передачи самих записей и расчётных листков."""
    _ensure_staff_role(session_data, {"worker"})
    worker = db.get(StaffUser, session_data["actorId"])
    if worker is None:
        raise HTTPException(status_code=404, detail="Мастер не найден")
    task_count = db.scalar(select(func.count()).select_from(Booking).where(
        Booking.deleted_at.is_(None), _assigned_to_workers([worker.id]),
    ))
    summaries = _worker_payroll_summaries(
        db, [worker], _complaints_by_worker(_load_penalties(db, details=False)), preview_limit=0,
    )
    summary = summaries.get(worker.id)
    return WorkerProfileSummary(
        taskCount=task_count or 0,
        completedBookings=summary.completedBookings if summary else 0,
        accruedFromBookings=summary.accruedFromBookings if summary else 0,
    )


@app.get("/api/worker/calendar", response_model=list[WorkerCalendarBookingPayload])
def get_worker_calendar_bookings(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
    month: str | None = None,
) -> list[WorkerCalendarBookingPayload]:
    """Записи мастера за месяц YYYY-MM. Без month сохраняется выдача всех дат."""
    query = _worker_bookings_query(db, session_data)
    if month is not None:
        from calendar import monthrange

        try:
            first = parse_date_param(f"{month}-01")
        except ValueError as exc:
            raise HTTPException(status_code=422, detail="Месяц должен быть в формате YYYY-MM") from exc
        # Равенство по исходному полю сохраняет индекс bookings.date. У старых
        # записей встречается ISO, у текущих дата имеет формат ДД.ММ.ГГГГ.
        dates: list[str] = []
        for day in range(1, monthrange(first.year, first.month)[1] + 1):
            current = first.replace(day=day)
            dates.extend((current.strftime("%d.%m.%Y"), current.isoformat()))
        query = query.where(Booking.date.in_(dates))
    return _worker_calendar_rows(db, query.order_by(Booking.date.asc(), Booking.time.asc()))


_SEARCH_LATIN_TO_CYRILLIC = {
    "a": "а",
    "b": "в",
    "c": "с",
    "e": "е",
    "h": "н",
    "k": "к",
    "m": "м",
    "o": "о",
    "p": "р",
    "t": "т",
    "x": "х",
    "y": "у",
}


def _search_text_normalize(value: str) -> str:
    return value.lower().replace("ё", "е")


def _search_text_compact(value: str) -> str:
    return re.sub(r"[\s-]", "", _search_text_normalize(value))


def _search_plate_normalize(value: str) -> str:
    compact = _search_text_compact(value)
    return "".join(_SEARCH_LATIN_TO_CYRILLIC.get(char, char) for char in compact)


def _search_phone_digits(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    return digits[1:] if len(digits) == 11 and digits[0] in "78" else digits


def _booking_search_predicate(query: str) -> Callable[[Any, Iterable[str]], bool]:
    text = _search_text_normalize(query.strip())
    terms = text.split()
    plate = _search_plate_normalize(text)
    is_date = re.fullmatch(r"\d{1,2}\.\d{1,2}\.\d{4}", text)
    phone = _search_phone_digits(text) if re.fullmatch(r"[\d\s+().-]+", text) and not is_date else ""
    compact = _search_text_compact(text)
    terms_with_plates = [(term, _search_plate_normalize(term)) for term in terms]

    def matches(booking: Any, additional_names: Iterable[str]) -> bool:
        if phone and phone in _search_phone_digits(booking.client_phone or ""):
            return True
        stored_plate = _search_plate_normalize(booking.plate or "")
        if plate and plate in stored_plate:
            return True
        if compact and any(compact in _search_text_compact(value or "") for value in (booking.client_name, booking.car)):
            return True

        fields = [
            booking.id, booking.client_name, booking.car, booking.plate, booking.service,
            booking.date, booking.time, booking.box,
            *(item.get("name") for item in booking.services or [] if isinstance(item, dict)),
            *additional_names,
        ]
        normalized_fields = [_search_text_normalize(field) for field in fields if isinstance(field, str)]
        return all(
            any(term in field for field in normalized_fields) or (plate_term and plate_term in stored_plate)
            for term, plate_term in terms_with_plates
        )

    return matches


def _booking_search_ids(db: Session, query, text: str, *, limit: int, offset: int = 0) -> list[str]:
    # Нормализация номера и телефона выполняется в Python. Читаем только поля
    # поиска, без ORM-объектов, расчёток и назначений мастеров всех прошлых визитов.
    candidates = query.with_only_columns(
        Booking.id, Booking.client_name, Booking.client_phone, Booking.car, Booking.plate,
        Booking.service, Booking.date, Booking.time, Booking.box, Booking.services,
    ).execution_options(yield_per=500)
    matches = _booking_search_predicate(text)

    def matching_ids(batches) -> Iterable[str]:
        for batch in batches:
            names: dict[str, list[str]] = {}
            for booking_id, name in db.execute(
                select(BookingAdditionalService.booking_id, BookingAdditionalService.name)
                .where(BookingAdditionalService.booking_id.in_([row.id for row in batch]))
            ):
                names.setdefault(booking_id, []).append(name)
            for row in batch:
                if matches(row, names.get(row.id, ())):
                    yield row.id

    # Смещение и размер страницы применяются после поиска по всем полям.
    with db.execute(candidates) as rows:
        return list(islice(matching_ids(rows.partitions()), offset, offset + limit))


@app.get(
    "/api/worker/cars/search",
    response_model=list[WorkerCalendarBookingPayload],
)
def search_worker_cars(
    q: str = "",
    date: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[WorkerCalendarBookingPayload]:
    query = _worker_bookings_query(db, session_data)
    normalized = q.strip()
    date_filter = (date or "").strip()
    if date_filter:
        query = query.where(Booking.date == date_filter)
    elif not normalized:
        query = query.where(Booking.date == _business_now().strftime("%d.%m.%Y"))

    ordered = query.order_by(Booking.date.desc(), Booking.time.desc())
    if not normalized:
        return _worker_calendar_rows(db, ordered.limit(500))

    ids = _booking_search_ids(db, ordered, normalized, limit=50)
    if not ids:
        return []
    # После повторной проверки прав сохраняем порядок совпадений, в т.ч. при равном времени.
    rows = _worker_calendar_rows(db, query.where(Booking.id.in_(ids)))
    by_id = {row.id: row for row in rows}
    return [by_id[booking_id] for booking_id in ids if booking_id in by_id]




@app.post("/api/penalties", response_model=PenaltyPayload)

def create_penalty(

    payload: PenaltyCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PenaltyPayload:

    _ensure_staff_role(session_data, {"owner"})

    worker = db.get(StaffUser, payload.workerId)

    if worker is None or worker.role != "worker":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found"

        )

    created_at = _now()

    penalty = Penalty(

        id=f"p-{uuid4()}",

        worker_id=worker.id,

        owner_id=session_data["actorId"],

        title=payload.title.strip(),

        reason=payload.reason.strip(),

        amount=0,

        score=5,

        active_until=created_at + timedelta(days=COMPLAINT_DURATION_DAYS),

        revoked_at=None,

        revoked_by=None,

        created_at=created_at,

    )

    db.add(penalty)

    db.flush()

    worker_penalties = _load_penalties(db, worker_ids={worker.id})

    complaint_status = complaint_status_for_percent(

        worker.default_percent, worker_penalties, at=created_at

    )

    if (

        complaint_status.reduction_active

        and complaint_status.reduction_until is not None

    ):

        status_line = (

            f"Активных жалоб: {complaint_status.active_count}. "

            f"Процент по работе снижен на {COMPLAINT_PERCENT_DEDUCTION} п.п. "

            f"до {_format_local_datetime(complaint_status.reduction_until)}."

        )

    else:

        remaining = max(0, COMPLAINT_THRESHOLD - complaint_status.active_count)

        status_line = (

            f"Активных жалоб: {complaint_status.active_count}. "

            f"До снижения процента осталось {remaining}."

        )

    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="worker",

            recipient_id=worker.id,

            message=f"Жалоба от владельца: {penalty.title}. {status_line}",

            read=False,

            created_at=created_at,

        )

    )

    db.commit()

    saved_penalty = db.scalar(

        select(Penalty)

        .options(joinedload(Penalty.worker))

        .where(Penalty.id == penalty.id)

    )

    if saved_penalty is None:

        raise HTTPException(

            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,

            detail="Penalty was not saved",

        )

    _send_telegram_safe(

        worker.telegram_chat_id,

        f"Новая жалоба от владельца\n{saved_penalty.title}\n{status_line}\n{saved_penalty.reason}",

    )

    return _penalty_payload(saved_penalty)





@app.post("/api/penalties/{penalty_id}/revoke", response_model=GenericMessage)

def revoke_penalty(

    penalty_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})

    penalty = db.scalar(

        select(Penalty)

        .options(joinedload(Penalty.worker))

        .where(Penalty.id == penalty_id)

    )

    if penalty is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Complaint not found"

        )

    now = _now()

    active_until = penalty.active_until or complaint_active_until(penalty.created_at)

    if penalty.revoked_at is not None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Complaint already revoked"

        )

    if now >= _as_utc(active_until):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Complaint already expired"

        )



    worker = penalty.worker or db.get(StaffUser, penalty.worker_id)

    penalty_title = penalty.title

    penalty.revoked_at = now

    penalty.revoked_by = session_data["actorId"]

    db.flush()



    worker_penalties = _load_penalties(db, worker_ids={penalty.worker_id})

    complaint_status = complaint_status_for_percent(

        worker.default_percent if worker else 0, worker_penalties, at=now

    )

    if (

        complaint_status.reduction_active

        and complaint_status.reduction_until is not None

    ):

        status_line = (

            f"Активных жалоб осталось {complaint_status.active_count}. "

            f"Снижение процента действует до {_format_local_datetime(complaint_status.reduction_until)}."

        )

    else:

        status_line = (

            f"Активных жалоб осталось {complaint_status.active_count}. "

            "Снижение процента сейчас не действует."

        )



    if worker is not None:

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="worker",

                recipient_id=worker.id,

                message=f"Владелец снял жалобу: {penalty_title}. {status_line}",

                read=False,

                created_at=now,

            )

        )

    db.commit()

    if worker is not None:

        _send_telegram_safe(

            worker.telegram_chat_id,

            f"Жалоба снята досрочно\n{penalty_title}\n{status_line}",

        )

    return GenericMessage(message=f"Жалоба '{penalty_title}' снята")





@app.post(

    "/api/workers/{worker_id}/penalties/revoke-all", response_model=GenericMessage

)

def revoke_all_worker_penalties(

    worker_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})

    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role not in {"worker", "dismissed_worker"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found"

        )



    now = _now()

    penalties = db.scalars(

        select(Penalty)

        .options(joinedload(Penalty.worker))

        .where(Penalty.worker_id == worker_id)

        .order_by(Penalty.created_at.desc())

    ).all()

    revoked_count = 0

    for penalty in penalties:

        active_until = penalty.active_until or complaint_active_until(

            penalty.created_at

        )

        if penalty.revoked_at is not None or now >= _as_utc(active_until):

            continue

        penalty.revoked_at = now

        penalty.revoked_by = session_data["actorId"]

        revoked_count += 1

    db.flush()



    if revoked_count == 0:

        return GenericMessage(message="Активных жалоб у мастера нет")



    worker_penalties = _load_penalties(db, worker_ids={worker_id})

    complaint_status = complaint_status_for_percent(

        worker.default_percent, worker_penalties, at=now

    )

    if (

        complaint_status.reduction_active

        and complaint_status.reduction_until is not None

    ):

        status_line = (

            f"Активных жалоб осталось {complaint_status.active_count}. "

            f"Снижение процента действует до {_format_local_datetime(complaint_status.reduction_until)}."

        )

    else:

        status_line = (

            f"Активных жалоб осталось {complaint_status.active_count}. "

            "Снижение процента сейчас не действует."

        )



    db.add(

        Notification(

            id=f"n-{uuid4()}",

            recipient_role="worker",

            recipient_id=worker.id,

            message=f"Владелец снял все активные жалобы. {status_line}",

            read=False,

            created_at=now,

        )

    )

    db.commit()

    _send_telegram_safe(

        worker.telegram_chat_id,

        f"Все активные жалобы сняты\n{status_line}",

    )

    return GenericMessage(message=f"Снято жалоб: {revoked_count}")





@app.post("/api/telegram/link-code", response_model=TelegramLinkCodePayload)

def generate_telegram_link_code(

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> TelegramLinkCodePayload:

    _ensure_staff_role(session_data, {"admin", "worker", "owner", "accountant"})

    item = create_link_code(db, session_data["actorId"])

    staff = db.get(StaffUser, session_data["actorId"])

    db.commit()

    return TelegramLinkCodePayload(

        code=item.code,

        expiresAt=item.expires_at,

        linked=bool(staff and staff.telegram_chat_id),

    )





def _upsert_setting[Value: (dict[str, Any], list[dict[str, Any]])](
    db: Session, key: str, value: Value,
) -> Value:

    row = db.get(AppSetting, key)

    if row is None:

        row = AppSetting(key=key, value=value)

        db.add(row)

    else:

        row.value = value

    db.flush()

    return value





@app.put("/api/settings/services", response_model=list[ServicePayload])

def save_services(

    payload: list[ServicePayload],

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[ServicePayload]:

    _ensure_staff_role(session_data, {"admin", "owner"})

    existing = {service.id: service for service in db.scalars(select(Service)).all()}

    # Формула обязана распределять чек целиком: хвост, который никому не
    # уходит, делал копилки/доли кривыми. Новые услуги и услуги с изменённой
    # формулой такую формулу не сохраняют; унаследованную нетронутую формулу
    # старой услуги не трогаем — иначе она блокирует правки остальных услуг.
    formula_errors = []
    for item in payload:
        reason = formula_tail_error(
            piggy_pay_type=item.piggyPayType,
            piggy_pay_value=item.piggyPayValue,
            owner_pay_type=item.ownerPayType,
            owner_pay_value=item.ownerPayValue,
            owner_split_enabled=item.ownerSplitEnabled,
        )
        if not reason:
            continue
        saved = existing.get(item.id)
        if saved is not None and formula_signature(
            piggy_pay_type=saved.piggy_pay_type,
            piggy_pay_value=saved.piggy_pay_value,
            owner_pay_type=saved.owner_pay_type,
            owner_pay_value=saved.owner_pay_value,
            owner_split_enabled=saved.owner_split_enabled,
        ) == formula_signature(
            piggy_pay_type=item.piggyPayType,
            piggy_pay_value=item.piggyPayValue,
            owner_pay_type=item.ownerPayType,
            owner_pay_value=item.ownerPayValue,
            owner_split_enabled=item.ownerSplitEnabled,
        ):
            continue
        formula_errors.append(f"«{item.name}»: {reason}")
    if formula_errors:
        raise HTTPException(
            status_code=400,
            detail="Формула раздела денег с нераспределённым хвостом:\n" + "\n".join(formula_errors),
        )

    submitted_ids = {item.id for item in payload}

    for item in payload:

        service = existing.get(item.id)

        if service is None:

            service = Service(id=item.id)

            db.add(service)

        service.name = item.name

        service.category = item.category

        service.price = item.price

        service.duration = item.duration

        # Группа ресурсов: только wash/detailing/general, иначе fallback по категории.
        # Раньше сохранялось как прислали — произвольная строка давала piggy=0
        # и расхождение с фронтом (Мойка→wash, Детейлинг→detailing).
        _rg_raw = _resource_group_key(item.resourceGroup)
        if _rg_raw not in ("wash", "detailing", "general"):
            _rg_raw = _resource_group_for_service_category(item.category)
        service.resource_group = _rg_raw

        service.wash_type = item.washType or ""

        service.description = item.desc

        service.active = item.active

        service.material_consumption = item.materialConsumption

        service.is_fixed_master = item.isFixedMaster
        service.master_pay_type = item.masterPayType
        service.master_pay_value = item.masterPayValue
        service.piggy_pay_type = item.piggyPayType
        service.piggy_pay_value = item.piggyPayValue
        service.owner_pay_type = item.ownerPayType
        service.owner_pay_value = item.ownerPayValue
        service.owner_split_enabled = item.ownerSplitEnabled
        service.materials = item.materials or []
        service.split_order = item.splitOrder or []
        # piggyTarget: только wash/detailing/general или пусто (иначе игнор в сплите).
        _piggy_target_raw = (item.piggyTarget or "").strip().lower()
        if _piggy_target_raw not in ("wash", "detailing", "general"):
            _piggy_target_raw = ""
        service.piggy_target = _piggy_target_raw

    for service_id, service in existing.items():

        if service_id not in submitted_ids:

            db.delete(service)

    log_action(db, action="services.save", session_data=session_data,
               detail=f"services={len(payload)}")
    db.commit()

    services = db.scalars(select(Service).order_by(Service.name)).all()

    return [_service_payload(service) for service in services]




@app.post("/api/settings/services/split-preview", response_model=SplitPreviewResponse)
def preview_service_split(
    payload: SplitPreviewRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> SplitPreviewResponse:
    """O1: каноническое превью сплита черновика услуги.

    Считает тот же _booking_money_split, что и проводки/карточки, — вместо
    дубля логики на фронте. Обычная наличная запись по цене сэмпла, один
    мастер с samplePercent, без жалоб/допов/вычетов (их нет в черновике).
    Ничего не пишет в БД.
    """
    _ensure_staff_role(session_data, {"admin", "owner"})
    item = payload.service
    sample_price = max(0, int(payload.samplePrice or 0))
    _rg = _resource_group_key(item.resourceGroup)
    if _rg not in ("wash", "detailing", "general"):
        _rg = _resource_group_for_service_category(item.category)
    _target = (item.piggyTarget or "").strip().lower()
    if _target not in ("wash", "detailing", "general"):
        _target = ""
    preview_id = f"preview-{uuid4().hex}"
    svc = Service(
        id=preview_id,
        name=item.name or "Услуга",
        category=item.category or "",
        price=sample_price,
        duration=max(0, int(item.duration or 0)),
        resource_group=_rg,
        wash_type=item.washType or "",
        description=item.desc or "",
        active=True,
        material_consumption=item.materialConsumption,
        is_fixed_master=bool(item.isFixedMaster),
        master_pay_type=item.masterPayType,
        master_pay_value=item.masterPayValue,
        piggy_pay_type=item.piggyPayType,
        piggy_pay_value=item.piggyPayValue,
        owner_pay_type=item.ownerPayType,
        owner_pay_value=item.ownerPayValue,
        owner_split_enabled=item.ownerSplitEnabled,
        materials=item.materials or [],
        split_order=item.splitOrder or [],
        piggy_target=_target,
    )
    booking = Booking(
        id=f"pb-preview-{uuid4().hex}",
        client_id="",
        client_name="Превью",
        client_phone="",
        service=svc.name,
        service_id=svc.id,
        date=_business_now().strftime("%d.%m.%Y"),
        time="12:00",
        duration=max(1, int(item.duration or 60)),
        price=sample_price,
        status="scheduled",
        box="",
        payment_type="cash",
        payment_settled=True,
        is_outsource=bool(payload.outsourceAmount),
        outsource_amount=payload.outsourceAmount,
    )
    booking.worker_links = [
        BookingWorker(
            booking_id=booking.id,
            worker_id="preview",
            worker_name="Мастер",
            percent=max(0.0, float(payload.samplePercent or 0) - float(payload.complaintPenaltyPp or 0)),
            pay_type="percent",
        )
    ]
    transient_dops: list[BookingAdditionalService] = []
    for dop_index, dop in enumerate(payload.dops or []):
        asvc = BookingAdditionalService(
            id=f"preview-asvc-{uuid4().hex}",
            booking_id=booking.id,
            service_id=dop.serviceId,
            name=(dop.name or "Доп")[:120],
            price=max(0, int(dop.price or 0)),
            duration=30,
            price_mode=dop.priceMode,
            is_outsource=bool(dop.isOutsource),
            outsource_amount=dop.outsourceAmount,
            created_at=_now(),
        )
        asvc.worker_links = [
            AdditionalServiceWorker(
                additional_service_id=asvc.id,
                worker_id=f"preview-dw-{dop_index}-{link_index}",
                worker_name="Мастер",
                percent=float(w.percent or 0),
                pay_type=w.payType,
                fixed_amount=w.fixedAmount,
            )
            for link_index, w in enumerate(dop.workers or [])
        ]
        transient_dops.append(asvc)
    booking.additional_services = transient_dops
    booking.price = sample_price + sum(
        int(d.price or 0) for d in (payload.dops or []) if d.priceMode != "subtract"
    )
    booking.materials = []
    split = _booking_money_split(db, booking, {}, service_override=svc)
    bank = _target or split.get("resource_group") or "general"
    return SplitPreviewResponse(
        materialsCost=split["materials_cost"],
        net=split["net"],
        splitBase=split["split_base"],
        masterTotal=split["master_total"],
        piggyDeposit=split["piggy_deposit"],
        ownersTotal=split["owners_total"],
        resourceGroup=split["resource_group"],
        piggyBank=bank,
        hasCustom=split["has_custom"],
        totalPrice=int(booking.price or 0),
        asvcMaster=int(split.get("asvc_master_pay") or 0),
        asvcOwnerExtra=int(split.get("asvc_owner_extra") or 0),
        asvcPiggy=[
            SplitPreviewAsvcPiggy(
                name=str(d.get("name") or ""),
                resourceGroup=str(d.get("resource_group") or ""),
                amount=int(d.get("amount") or 0),
            )
            for d in split.get("asvc_piggy_deposits") or []
        ],
        steps=[
            SplitPreviewStep(
                step=str(t.get("step") or ""),
                name=str(t.get("name") or ""),
                amount=int(t.get("amount") or 0),
                poolAfter=int(t.get("pool_after") or 0),
                bank=str(t.get("bank") or ""),
            )
            for t in split.get("trace") or []
        ],
    )



@app.put("/api/settings/boxes", response_model=list[BoxPayload])

def save_boxes(

    payload: list[BoxPayload],

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[BoxPayload]:

    _ensure_staff_role(session_data, {"admin", "owner"})

    existing = {box.id: box for box in db.scalars(select(Box)).all()}

    submitted_ids = {item.id for item in payload}

    submitted_groups = {_resource_group_key(item.resourceGroup) for item in payload}

    for item in payload:

        box = existing.get(item.id)

        if box is None:

            box = Box(id=item.id)

            db.add(box)

        box.name = item.name

        box.resource_group = _resource_group_key(item.resourceGroup)

        box.price_per_hour = item.pricePerHour

        box.active = item.active

        box.description = item.description

    for box_id, box in existing.items():

        box_group = _resource_group_key(box.resource_group or _default_box_resource_group(box))

        if box_id not in submitted_ids and box_group in submitted_groups:

            db.delete(box)

    db.commit()

    boxes = _visible_boxes(db)

    return [_box_payload(box) for box in boxes]





@app.put("/api/settings/schedule", response_model=list[SchedulePayload])

def save_schedule(

    payload: list[SchedulePayload],

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[SchedulePayload]:

    _ensure_staff_role(session_data, {"admin", "owner"})

    existing = {

        entry.day_index: entry for entry in db.scalars(select(ScheduleEntry)).all()

    }

    for item in payload:

        entry = existing.get(item.dayIndex)

        if entry is None:

            entry = ScheduleEntry(day_index=item.dayIndex)

            db.add(entry)

        entry.day_label = item.day

        entry.open_time = item.open

        entry.close_time = item.close

        entry.active = item.active

    db.commit()

    schedule = db.scalars(select(ScheduleEntry).order_by(ScheduleEntry.day_index)).all()

    return [_schedule_payload(entry) for entry in schedule]





@app.put("/api/settings/admin/profile", response_model=AdminProfilePayload)

def save_admin_profile(

    payload: AdminProfilePayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> AdminProfilePayload:

    _ensure_staff_role(session_data, {"admin"})

    staff = db.get(StaffUser, session_data["actorId"])

    telegram_chat_id = ""

    if staff is not None:

        staff.name = payload.name

        staff.phone = payload.phone

        staff.email = payload.email

        try:

            telegram_chat_id = ensure_staff_chat_id_available(

                db,

                payload.telegramChatId,

                exclude_staff_id=staff.id,

            )

        except ValueError as exc:

            raise HTTPException(

                status_code=status.HTTP_409_CONFLICT, detail=str(exc)

            ) from exc

        staff.telegram_chat_id = telegram_chat_id

        staff.updated_at = _now()

    value = _upsert_setting(

        db,

        "admin_profile",

        {

            **payload.model_dump(),

            "telegramChatId": telegram_chat_id,

        },

    )

    db.commit()

    return AdminProfilePayload.model_validate(value)





@app.put("/api/settings/admin/notifications", response_model=AdminNotificationSettings)

def save_admin_notifications(

    payload: AdminNotificationSettings,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> AdminNotificationSettings:

    _ensure_staff_role(session_data, {"admin"})

    value = _upsert_setting(db, "admin_notification_settings", payload.model_dump())

    db.commit()

    return AdminNotificationSettings.model_validate(value)





@app.put("/api/settings/workers/{worker_id}/profile", response_model=WorkerPayload)

def save_worker_profile(

    worker_id: str,

    payload: WorkerProfilePayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> WorkerPayload:

    if session_data["role"] not in {"worker", "owner"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "worker" and session_data["actorId"] != worker_id:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role != "worker":

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found"

        )

    worker.name = payload.name

    worker.phone = payload.phone

    worker.email = payload.email

    worker.city = payload.city

    worker.experience = payload.experience

    worker.specialty = payload.specialty

    worker.about = payload.about

    worker.default_percent = clamp_worker_percent(payload.percent)

    worker.updated_at = _now()

    db.commit()

    db.refresh(worker)

    return _worker_payload(worker)





@app.put(

    "/api/settings/workers/{worker_id}/notifications",

    response_model=WorkerNotificationSettings,

)

def save_worker_notifications(

    worker_id: str,

    payload: WorkerNotificationSettings,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> WorkerNotificationSettings:

    if session_data["role"] not in {"worker", "owner"}:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    if session_data["role"] == "worker" and session_data["actorId"] != worker_id:

        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    current = dict(_setting(db, "worker_notification_settings", {}))

    current[worker_id] = payload.model_dump()

    value = _upsert_setting(db, "worker_notification_settings", current)

    db.commit()

    return WorkerNotificationSettings.model_validate(value[worker_id])





@app.put("/api/settings/owner/company", response_model=OwnerCompanyPayload)

def save_owner_company(

    payload: OwnerCompanyPayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> OwnerCompanyPayload:

    _ensure_staff_role(session_data, {"owner"})

    value = _upsert_setting(db, "owner_company", payload.model_dump())

    db.commit()

    return OwnerCompanyPayload.model_validate(value)





@app.get("/api/owner/delivery-status", response_model=DeliveryStatus)
def owner_delivery_status(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> DeliveryStatus:
    _ensure_staff_role(session_data, {"owner"})
    from .models import Outbox, PollingUpdate
    from .outbox import STATUS_FAILED, STATUS_PENDING
    from .vercel_jobs import STATUS_KEY, enabled

    queue = _setting(db, STATUS_KEY, {}) if IS_SERVERLESS else {}
    updates = {state: n for state, n in db.execute(
        select(PollingUpdate.status, func.count()).where(
            PollingUpdate.status.in_(("pending", "failed"))
        ).group_by(PollingUpdate.status)
    )}
    stats = {state: (count, oldest) for state, count, oldest in db.execute(
        select(Outbox.status, func.count(), func.min(Outbox.created_at))
        .where(Outbox.status.in_([STATUS_PENDING, STATUS_FAILED])).group_by(Outbox.status)
    )}
    pending, oldest = stats.get(STATUS_PENDING, (0, None))
    reminders = _booking_reminder_state(db)
    report = _setting(db, "daily_report_last_success", {})
    return DeliveryStatus(
        serverless=IS_SERVERLESS,
        scheduledJobsConfigured=bool(settings.cron_secret),
        delayedJobsEnabled=enabled(),
        lastQueueCheck=_parse_state_datetime(queue.get("lastCheck")),
        lastQueueError=_parse_state_datetime(queue.get("lastError")),
        telegramUpdatesPending=updates.get("pending", 0), telegramUpdatesFailed=updates.get("failed", 0),
        telegramConfigured=bool(settings.telegram_bot_token),
        ownerChats=len(_all_owner_telegram_recipients(db)),
        pending=pending, failed=stats.get(STATUS_FAILED, (0, None))[0],
        oldestPendingSeconds=max(0, int((_now() - _as_utc(oldest)).total_seconds())) if oldest else None,
        lastReminderCheck=_parse_state_datetime(reminders.get("lastCheck")),
        lastReminderDelaySeconds=reminders.get("lastDelaySeconds"),
        lastReportSuccess=_parse_state_datetime(report.get("at")),
    )


@app.put("/api/settings/owner/notifications", response_model=OwnerNotificationSettings)

def save_owner_notifications(

    payload: OwnerNotificationSettings,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> OwnerNotificationSettings:

    _ensure_staff_role(session_data, {"owner"})

    value = _upsert_setting(db, "owner_notification_settings", payload.model_dump())

    db.commit()
    wake_after_write()

    return OwnerNotificationSettings.model_validate(value)




def _owner_payout_weights(db: Session) -> dict[str, float]:
    """Веса владельцев {owner_id: weight}; пусто = legacy 50/50.

    Чтение без записи (в отличие от _setting): вызывается из каждого сплита.
    """
    row = db.get(AppSetting, "owner_payout")
    if row is None or not isinstance(row.value, dict):
        return {}
    weights: dict[str, float] = {}
    for item in row.value.get("weights") or []:
        if not isinstance(item, dict):
            continue
        owner_id = str(item.get("ownerId") or "").strip()
        try:
            weight = float(item.get("weight") or 0)
        except (TypeError, ValueError):
            continue
        if owner_id and weight > 0:
            weights[owner_id] = weight
    return weights


@app.get("/api/settings/owner/payout", response_model=OwnerPayoutSettings)
def get_owner_payout(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerPayoutSettings:
    _ensure_staff_role(session_data, {"owner"})
    active_owner_ids = _active_owner_ids(db)
    weights = {
        oid: w for oid, w in _owner_payout_weights(db).items() if oid in active_owner_ids
    }
    return OwnerPayoutSettings(
        weights=[OwnerWeightItem(ownerId=oid, weight=w) for oid, w in sorted(weights.items())]
    )


@app.put("/api/settings/owner/payout", response_model=OwnerPayoutSettings)
def save_owner_payout(
    payload: OwnerPayoutSettings,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerPayoutSettings:
    _ensure_staff_role(session_data, {"owner"})
    active_owner_ids = _active_owner_ids(db)
    merged: dict[str, float] = {}
    for item in payload.weights[:50]:
        owner_id = (item.ownerId or "").strip()
        if not owner_id or owner_id not in active_owner_ids:
            continue
        merged[owner_id] = max(0.0, float(item.weight or 0))
    merged = {oid: w for oid, w in merged.items() if w > 0}
    value = _upsert_setting(
        db,
        "owner_payout",
        {"weights": [{"ownerId": oid, "weight": w} for oid, w in sorted(merged.items())]},
    )
    log_action(db, action="owner.payout.save", session_data=session_data,
               detail=f"weights={len(merged)}")
    db.commit()
    return OwnerPayoutSettings.model_validate(value)





@app.put("/api/settings/owner/integrations", response_model=OwnerIntegrationsPayload)

def save_owner_integrations(

    payload: OwnerIntegrationsPayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> OwnerIntegrationsPayload:

    _ensure_staff_role(session_data, {"owner"})

    value = _upsert_setting(db, "owner_integrations", payload.model_dump())

    db.commit()

    return OwnerIntegrationsPayload.model_validate(value)






def _google_callback_uri(request: Request) -> str:
    """Google OAuth redirect URI на основе хоста текущего запроса.

    Используется как fallback, когда redirect_uri не задан ни в env, ни в БД
    (владелец подключает календарь через UI с того же хоста, где крутится API).
    """
    base = str(request.base_url).rstrip("/")
    return f"{base}/api/owner/integrations/google/callback"


@app.get("/api/owner/integrations/google/auth-url")
def get_google_calendar_auth_url(
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Вернуть OAuth-URL для подключения Google Calendar владельца."""
    _ensure_staff_role(session_data, {"owner"})
    if not is_configured(settings, db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Calendar не настроен на сервере (нет GOOGLE_CALENDAR_CLIENT_ID/SECRET)",
        )
    state = secrets.token_urlsafe(32)
    _upsert_setting(db, "google_calendar_oauth_state", {"state": state})
    db.commit()
    auth_url = build_auth_url(
        settings, state, db, fallback_redirect_uri=_google_callback_uri(request)
    )
    return {"authUrl": auth_url}


def _google_callback_page(ok: bool, text: str, hint: str = "") -> HTMLResponse:
    """Простая HTML-страница результата Google OAuth для браузера владельца.

    После OAuth Google редиректит браузер на callback, и голый JSON
    выглядит как «пустое окно». Страница объясняет, что делать дальше.
    """

    def esc(value: str) -> str:
        return (
            value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        )

    color = "#22C55E" if ok else "#EF4444"
    icon = "✓" if ok else "✕"
    lines = [esc(text)]
    if hint:
        lines.append(esc(hint))
    body = "<br>".join(lines)
    return HTMLResponse(
        f"""<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Подключение Google Календаря</title></head>
<body style="margin:0;font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;
background:#0F172A;display:flex;align-items:center;justify-content:center;min-height:100vh">
<div style="background:#1E293B;border-radius:16px;padding:32px;max-width:380px;width:88%;
text-align:center;color:#E2E8F0">
<div style="font-size:40px;color:{color}">{icon}</div>
<div style="font-size:17px;font-weight:600;margin:14px 0 8px">{body}</div>
<div style="font-size:13px;color:#94A3B8;margin-top:12px">Можно закрыть это окно и вернуться в Telegram.</div>
</div></body></html>"""
    )


def _state_is_pending_invite(db: Session, state: str) -> bool:
    """Проверить, что OAuth-state принадлежит приглашению (не потребляя его).

    Приглашение расходуется позже, после успешного exchange_code, — здесь
    только валидация, что state из ссылки-приглашения, а не подделка.
    """
    if not state:
        return False
    invites = _setting(db, GOOGLE_CALENDAR_INVITES_KEY, {})
    items = invites.get("invites") if isinstance(invites, dict) else None
    return bool(
        isinstance(items, list)
        and any(isinstance(i, dict) and i.get("state") == state for i in items)
    )


@app.get("/api/owner/integrations/google/callback", response_model=None)
def google_calendar_callback(
    code: str = "",
    state: str = "",
    error: str | None = None,
    request: Request = None,  # type: ignore[assignment]  # FastAPI инжектит Request
    db: Session = Depends(get_db),
) -> Response | dict:
    """Callback от Google после OAuth. Сохраняет токены и включает интеграцию.

    Endpoint публичный (браузер перенаправляется Google), поэтому защищаемся
    параметром state, сохранённым при запросе auth-url. Для браузера отдаём
    человекочитаемую HTML-страницу, для остальных клиентов — JSON.
    """
    saved = _setting(db, "google_calendar_oauth_state", {})
    error_text: str | None = None
    if error:
        error_text = f"google_error:{error}"
    elif not code:
        error_text = "missing_code"
    elif not _state_is_pending_invite(db, state) and (saved or {}).get("state") != state:
        # state может быть либо от владельца (/auth-url), либо от приглашения.
        error_text = "state_mismatch"
    elif not is_configured(settings, db):
        error_text = "not_configured"

    tokens: dict | None = None
    if error_text is None:
        try:
            tokens = exchange_code(settings, code, db)
        except Exception:
            logger.exception("Google OAuth token exchange failed")
            error_text = "exchange_failed"

    want_html = bool(request) and "text/html" in (request.headers.get("accept", "") or "").lower()
    if error_text is not None:
        if want_html:
            return _google_callback_page(
                False,
                "Не удалось подключить Google Календарь",
                f"Код ошибки: {error_text}. Вернитесь в Telegram и попробуйте ещё раз.",
            )
        return {"ok": False, "error": error_text}

    account_email = extract_account_email(tokens)
    # id_token в хранилище не нужен — email уже извлечён.
    storable_tokens = {
        key: value for key, value in dict(tokens or {}).items() if key != "id_token"
    }
    invite_label = consume_invite(db, state) if state else None
    if invite_label:
        # Подключение приглашённого человека (ссылка-приглашение владельца).
        connection = {
            "id": f"gc-{uuid4()}",
            "name": str(invite_label.get("label") or "Участник"),
            "email": account_email,
            "tokens": storable_tokens,
            "sync_token": None,
            "created_at": datetime.now(UTC).isoformat(),
        }
    else:
        # Обычный поток владельца: обновляем его подключение (или создаём).
        connection = get_connection(db, OWNER_CONNECTION_ID) or {
            "id": OWNER_CONNECTION_ID,
            "name": "Владелец",
            "email": "",
            "tokens": {},
            "sync_token": None,
            "created_at": datetime.now(UTC).isoformat(),
        }
        connection["tokens"] = storable_tokens
        if account_email:
            connection["email"] = account_email
    upsert_connection(db, connection)

    # Сразу после подключения выполняем первый pull: события из Google
    # появляются в CRM (source="google"), ошибки не блокируют OAuth.
    try:
        pull_calendar_changes(db, settings)
    except Exception:
        logger.exception("Initial Google Calendar pull after OAuth failed")

    integrations = _merge_setting_dict(
        _setting(db, "owner_integrations", {}),
        {"telegram": True, "yookassa": False, "amoCrm": False, "googleCalendar": False},
    )
    integrations["googleCalendar"] = bool(list_connections(db))
    _upsert_setting(db, "owner_integrations", integrations)
    db.commit()
    wake_after_write()
    if want_html:
        return _google_callback_page(
            True,
            "Google Календарь подключён!",
            "Синхронизация уже запущена. Вернитесь в Telegram.",
        )
    return {"ok": True}


@app.post("/api/owner/integrations/google/disconnect")
def disconnect_google_calendar(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Отключить Google Calendar полностью: удалить все подключения и флаг."""
    _ensure_staff_role(session_data, {"owner"})
    clear_tokens(db)
    clear_invites(db)
    integrations = _merge_setting_dict(
        _setting(db, "owner_integrations", {}),
        {"telegram": True, "yookassa": False, "amoCrm": False, "googleCalendar": False},
    )
    integrations["googleCalendar"] = False
    _upsert_setting(db, "owner_integrations", integrations)
    db.commit()
    return {"ok": True}


@app.get("/api/owner/integrations/google/status")
def get_google_calendar_status(
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Статус готовности Google Calendar: настроен ли OAuth-клиент и откуда.

    source: "db" — учётные данные введены владельцем через UI,
            "env" — заданы переменными окружения на сервере,
            None — не настроено (фронт показывает мастер подключения).
    redirectUri — куда Google должен вернуть после OAuth (нужно вписать
    в Google Cloud Console как Authorized redirect URI).
    connections — список подключённых календарей людей (без токенов).
    """
    _ensure_staff_role(session_data, {"owner"})
    creds = load_credentials(db)
    db_configured = bool(
        creds.get("client_id") and creds.get("client_secret")
    )
    env_configured = is_configured(settings)
    redirect_uri = (
        str(creds.get("redirect_uri") or "").strip()
        or (settings.google_calendar_redirect_uri or "").strip()
        or _google_callback_uri(request)
    )
    connections = list_connections(db)
    return {
        "configured": env_configured or db_configured,
        "source": "db" if db_configured else ("env" if env_configured else None),
        "redirectUri": redirect_uri,
        "hasDbCredentials": db_configured,
        "connections": connections,
        "connectionsCount": len(connections),
    }


@app.post("/api/owner/integrations/google/invites")
def create_google_calendar_invite(
    payload: GoogleInvitePayload,
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Создать ссылку-приглашение для подключения календаря другого человека.

    Владелец указывает имя человека, получает OAuth-ссылку и пересылает её
    (Telegram и т.п.). Человек открывает ссылку, входит в СВОЙ Google-аккаунт
    и подтверждает доступ — после этого его календарь появляется в списке
    подключённых и получает все записи.
    """
    _ensure_staff_role(session_data, {"owner"})
    if not is_configured(settings, db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Calendar не настроен на сервере (нет GOOGLE_CALENDAR_CLIENT_ID/SECRET)",
        )
    label = payload.label.strip()[:120]
    if not label:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите имя человека",
        )
    state = secrets.token_urlsafe(32)
    create_invite(db, label, state)
    auth_url = build_auth_url(
        settings, state, db, fallback_redirect_uri=_google_callback_uri(request)
    )
    db.commit()
    return {"inviteUrl": auth_url, "label": label, "state": state}


@app.delete("/api/owner/integrations/google/connections/{connection_id}")
def delete_google_calendar_connection(
    connection_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Отключить один календарь (человека), не трогая остальные подключения."""
    _ensure_staff_role(session_data, {"owner"})
    removed = delete_connection(db, connection_id)
    if not removed:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Подключение не найдено",
        )
    remaining = list_connections(db)
    if not remaining:
        integrations = _merge_setting_dict(
            _setting(db, "owner_integrations", {}),
            {"telegram": True, "yookassa": False, "amoCrm": False, "googleCalendar": False},
        )
        integrations["googleCalendar"] = False
        _upsert_setting(db, "owner_integrations", integrations)
    db.commit()
    return {"ok": True, "connectionsCount": len(remaining)}


@app.put("/api/owner/integrations/google/credentials")
def save_google_calendar_credentials(
    payload: GoogleCredentialsPayload,
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Сохранить учётные данные Google OAuth, введённые владельцем через UI.

    Позволяет подключить Google Calendar без правки .env: client_id/secret
    хранятся в БД и перекрывают env при построении OAuth-запросов.
    """
    _ensure_staff_role(session_data, {"owner"})
    client_id = payload.clientId.strip()
    client_secret = payload.clientSecret.strip()
    if not client_id or not client_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Укажите Client ID и Client Secret",
        )
    redirect_uri = payload.redirectUri.strip() or _google_callback_uri(request)
    save_credentials(
        db,
        {
            "client_id": client_id,
            "client_secret": client_secret,
            "redirect_uri": redirect_uri,
        },
    )
    db.commit()
    return {"ok": True, "source": "db", "redirectUri": redirect_uri}


@app.delete("/api/owner/integrations/google/credentials")
def delete_google_calendar_credentials(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Удалить учётные данные Google OAuth, введённые через UI."""
    _ensure_staff_role(session_data, {"owner"})
    clear_credentials(db)
    db.commit()
    return {"ok": True}


@app.post("/api/owner/integrations/google/sync")
def sync_google_calendar_now(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Ручная обратная синхронизация «Google Calendar -> CRM».

    Импортирует события, созданные/изменённые в Google, в записи CRM
    (source="google"), переносит правки времени в существующие записи и
    отменяет записи, события которых удалены. Возвращает статистику и
    время последней синхронизации.
    """
    _ensure_staff_role(session_data, {"owner"})
    if not is_configured(settings, db):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Calendar не настроен на сервере (нет GOOGLE_CALENDAR_CLIENT_ID/SECRET)",
        )
    result = pull_calendar_changes(db, settings)
    db.commit()
    wake_after_write()
    last = _setting(db, GOOGLE_CALENDAR_LAST_SYNC_KEY, {})
    return {**result, "lastSyncAt": last.get("at")}




# ── T7: эндпоинты переехали в app/routers/cron.py (контракты те же) ──


# ── T7: owner-напоминания остались в main (не cron-домен) ──
@app.post("/api/owner/inactive-clients/remind-admin", response_model=GenericMessage)
def remind_admin_about_inactive_clients(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    """Сообщает администратору о клиентах без завершённых визитов дольше двух
    недель: уведомление в CRM + Telegram админу
    (test_owner_can_notify_admin_about_inactive_clients)."""
    _ensure_staff_role(session_data, {"owner", "admin"})
    stale_names: list[str] = []
    visits = _latest_completed_visits_query().where(Client.deleted_at.is_(None))
    for booking in db.execute(visits):
        last_visit = _parse_booking_datetime(booking.date, booking.time)
        if last_visit is None:
            continue
        if last_visit > _business_wall_time() - timedelta(days=14):
            continue
        stale_names.append(booking.name or booking.client_id)
        if len(stale_names) == 10:
            break
    if not stale_names:
        return GenericMessage(message="Неактивных клиентов нет")
    listing = "; ".join(stale_names)
    admin_message = (
        f"Неактивные клиенты (не были более двух недель): {listing}. "
        "Стоит напомнить о себе."
    )
    admins = db.scalars(
        select(StaffUser).where(
            StaffUser.role == "admin",
            StaffUser.active.is_(True),
        )
    ).all()
    for admin in admins:
        db.add(
            Notification(
                id=f"n-{uuid4()}",
                recipient_role="admin",
                recipient_id=admin.id,
                message=admin_message,
                read=False,
                created_at=_now(),
            )
        )
        if admin.telegram_chat_id:
            send_telegram_message(admin.telegram_chat_id, admin_message)
    db.commit()
    return GenericMessage(message="Админу отправлено напоминание")


@app.post("/api/owner/reminders/dispatch", response_model=OwnerReminderDispatchPayload)
def dispatch_owner_booking_reminders(
    payload: OwnerReminderDispatchRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OwnerReminderDispatchPayload:
    _ensure_staff_role(session_data, {"owner", "admin"})
    return _run_reminders(db, payload.targetDate)


@app.put("/api/settings/owner/security", response_model=OwnerSecurityPayload)

def save_owner_security(

    payload: OwnerSecurityPayload,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> OwnerSecurityPayload:

    _ensure_staff_role(session_data, {"owner"})

    owner = _primary_owner(db)

    if payload.twoFactor and (owner is None or not _safe_text(owner.telegram_chat_id).strip()):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Сначала главный владелец должен открыть Mini App из Telegram, затем можно включать двухфакторную аутентификацию.",

        )

    value = _upsert_setting(db, "owner_security", payload.model_dump())

    db.commit()

    return OwnerSecurityPayload.model_validate(value)





@app.put("/api/workers/settings", response_model=list[WorkerPayload])

def save_worker_settings(

    payload: list[EmployeeSettingPayload],

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> list[WorkerPayload]:

    _ensure_staff_role(session_data, {"owner", "accountant"})

    workers = {

        worker.id: worker

        for worker in db.scalars(

            select(StaffUser).where(

                StaffUser.role.in_(("admin", "worker", "accountant"))

            )

        ).all()

    }

    for item in payload:

        worker = workers.get(item.id)

        if worker is None:

            continue

        worker.name = item.name

        worker.default_percent = clamp_worker_percent(item.percent)

        worker.salary_base = item.salaryBase

        if hasattr(worker, "salary_per_shift"):

            worker.salary_per_shift = max(0, item.salaryPerShift)

        worker.active = item.active

        worker.available = item.active

        try:

            worker.telegram_chat_id = ensure_staff_chat_id_available(

                db,

                item.telegramChatId,

                exclude_staff_id=worker.id,

            )

        except ValueError as exc:

            raise HTTPException(

                status_code=status.HTTP_409_CONFLICT, detail=str(exc)

            ) from exc

        worker.updated_at = _now()

    db.commit()

    refreshed = db.scalars(

        select(StaffUser)

        .where(StaffUser.role.in_(("admin", "worker", "accountant")))

        .order_by(StaffUser.role.asc(), StaffUser.name.asc())

    ).all()

    payroll_summaries = _worker_payroll_summaries(

        db, refreshed, _complaints_by_worker(_load_penalties(db))

    )

    return [

        _worker_payload_with_payroll(worker, payroll_summaries) for worker in refreshed

    ]






def _validated_salary_period(
    period: str, date_from: str | None, date_to: str | None
) -> tuple[str, str]:
    """Проверяем календарные даты и границы до любых изменений ведомости."""
    if period not in {"day", "week", "month", "all", "custom"}:
        raise HTTPException(status_code=400, detail="Invalid period")
    if period != "custom":
        return _salary_date_range(period)
    if not date_from or not date_to:
        raise HTTPException(status_code=400, detail="Укажите начало и конец периода")
    try:
        start, end = parse_date_param(date_from), parse_date_param(date_to)
        validate_range(start, end)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return start.strftime("%d.%m.%Y"), end.strftime("%d.%m.%Y")


def _payroll_period_data(
    db: Session,
    worker_ids: list[str],
    *,
    period: str,
    date_from: str,
    date_to: str,
) -> tuple[Iterable[Booking], Iterable[PayrollEntry], date | None, date | None]:
    """Единая выборка ведомости за период (GET и PUT сверяются одинаково).

    Возвращает (завершённые записи, зарплатные операции, начало/конец смен).
    Строго как на странице ЗП: записи и операции фильтруются диапазоном,
    смены — тем же диапазоном (all — всё время). Раньше PUT после сохранения
    возвращал all-time сводки, и глобальное состояние briefly врало при
    просмотре месяца/недели.
    """
    date_from_key = date_from[6:10] + date_from[3:5] + date_from[0:2]
    date_to_key = date_to[6:10] + date_to[3:5] + date_to[0:2]
    query = _payroll_bookings_query(worker_ids)
    worker_filter = PayrollEntry.worker_id.in_(worker_ids)
    shift_from: date | None
    shift_to: date | None
    if period != "all":
        query = query.where(_booking_date_key().between(date_from_key, date_to_key))
        entry_filter = _payroll_entry_period_condition(worker_filter, date_from, date_to)
        shift_from = parse_dmy(date_from)
        shift_to = parse_dmy(date_to)
    else:
        entry_filter = and_(worker_filter, _salary_entry_condition())
        shift_from = shift_to = None
    entries = select(PayrollEntry).where(entry_filter).order_by(PayrollEntry.created_at.desc())
    return _payroll_rows(db, query), _payroll_rows(db, entries), shift_from, shift_to


@app.get("/api/admin/workers/payroll", response_model=list[WorkerPayload])
def get_admin_workers_payroll(
    period: str = "month",
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
    preview_limit: Annotated[int | None, Query(ge=0, le=4)] = None,
) -> list[WorkerPayload]:
    _ensure_staff_role(session_data, {"admin", "accountant", "owner"})
    date_from, date_to = _validated_salary_period(period, date_from, date_to)
    workers_list = db.scalars(
        select(StaffUser)
        .where(or_(StaffUser.role == "worker", _owner_master_condition()))
        .order_by(StaffUser.name.asc())
    ).all()
    worker_ids = [w.id for w in workers_list]
    completed_bookings, entries, shift_from, shift_to = _payroll_period_data(
        db, worker_ids, period=period, date_from=date_from, date_to=date_to,
    )
    payroll_summaries = _worker_payroll_summaries_from_data(
        db, workers_list, completed_bookings, entries, _complaints_by_worker(_load_penalties(db, details=False)),
        shift_from=shift_from, shift_to=shift_to, period=period, preview_limit=preview_limit,
    )
    return [
        _worker_payload_with_payroll(w, payroll_summaries) for w in workers_list
    ]


@app.put("/api/admin/workers/payroll", response_model=list[WorkerPayload])

def save_admin_worker_payroll(

    payload: list[EmployeeSettingPayload],

    period: str = "all",

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

    include_payroll: bool = True,

) -> list[WorkerPayload]:

    _ensure_staff_role(session_data, {"admin", "accountant"})

    # Период сводок в ответе — тот же, что смотрит фронт (дефолт all =
    # прежнее поведение). Раньше ответ всегда был all-time и briefly затирал
    # month/week-сводки в глобальном состоянии до следующего GET.
    date_from, date_to = _validated_salary_period(period, date_from, date_to)
    workers = {

        worker.id: worker

        for worker in db.scalars(
            select(StaffUser).where(or_(StaffUser.role == "worker", _owner_master_condition()))
        ).all()

    }

    for item in payload:

        worker = workers.get(item.id)

        if worker is None:

            continue

        worker.default_percent = clamp_worker_percent(item.percent)

        worker.salary_base = max(0, item.salaryBase)

        if "salaryPerShift" in item.model_fields_set:
            worker.salary_per_shift = max(0, item.salaryPerShift)

        worker.active = item.active

        worker.available = item.active

        worker.updated_at = _now()

    db.commit()

    refreshed = db.scalars(

        select(StaffUser)

        .where(or_(StaffUser.role == "worker", _owner_master_condition()))

        .order_by(StaffUser.name.asc())

    ).all()

    if not include_payroll:
        return [_worker_payload(worker) for worker in refreshed]

    refreshed_ids = [w.id for w in refreshed]
    completed_bookings, entries, shift_from, shift_to = _payroll_period_data(
        db, refreshed_ids, period=period, date_from=date_from, date_to=date_to,
    )
    payroll_summaries = _worker_payroll_summaries_from_data(
        db, refreshed, completed_bookings, entries, _complaints_by_worker(_load_penalties(db, details=False)),
        shift_from=shift_from, shift_to=shift_to, period=period,
    )

    return [

        _worker_payload_with_payroll(worker, payroll_summaries) for worker in refreshed

    ]




# Строка «Без исполнителя» в отчётах: старые записи и допы без привязки.
OUTSOURCE_NO_EXECUTOR_ID = "none"


def _outsource_period_keys(period: str, date_from: str | None, date_to: str | None) -> tuple[str, str]:
    """Границы периода отчётов аутсорса как сортируемые YYYYMMDD."""
    if period not in {"day", "week", "month", "all", "custom"}:
        raise HTTPException(status_code=400, detail="Invalid period")
    if period == "custom":
        if not date_from or not date_to:
            raise HTTPException(status_code=400, detail="date_from and date_to are required for custom period")
        date_from = _parse_booking_date_param(date_from)
        date_to = _parse_booking_date_param(date_to)
    else:
        date_from, date_to = _salary_date_range(period, custom_from=date_from, custom_to=date_to)
    return (
        date_from[6:10] + date_from[3:5] + date_from[0:2],
        date_to[6:10] + date_to[3:5] + date_to[0:2],
    )


def _outsource_movements(
    db: Session, period: str, date_from: str | None, date_to: str | None
) -> list[dict]:
    """Начисления аутсорса за период: только завершённые записи, основная услуга и допы."""
    from_key, to_key = _outsource_period_keys(period, date_from, date_to)
    query = (
        select(Booking)
        .options(joinedload(Booking.additional_services))
        .where(
            Booking.deleted_at.is_(None),
            Booking.status == "completed",
            or_(
                Booking.is_outsource.is_(True),
                Booking.additional_services.any(BookingAdditionalService.is_outsource.is_(True)),
            ),
        )
    )
    if period != "all":
        date_col_key = (
            func.substr(Booking.date, 7, 4)
            .concat(func.substr(Booking.date, 4, 2))
            .concat(func.substr(Booking.date, 1, 2))
        )
        query = query.where(date_col_key >= from_key, date_col_key <= to_key)

    rows: list[dict] = []
    for booking in db.scalars(query).unique().all():
        def _row(name: str, price: int, paid: int, outsourcer_id: str | None, booking: Booking = booking) -> dict:
            return {
                "bookingId": booking.id,
                "date": booking.date,
                "time": booking.time or "",
                "clientName": booking.client_name or "",
                "service": name,
                "price": price,
                "paid": paid,
                "left": max(0, price - paid),
                "outsourcerId": outsourcer_id or OUTSOURCE_NO_EXECUTOR_ID,
            }

        additional_total = sum(
            int(a.price or 0) for a in (booking.additional_services or []) if a.price_mode != "subtract"
        )
        main_price = max(0, int(booking.price or 0) - additional_total)
        main_outsource = _booking_main_outsource(booking, main_price)
        if main_outsource > 0:
            rows.append(_row(booking.service, main_price, main_outsource, booking.outsourcer_id))
        for asvc in booking.additional_services or []:
            if asvc.is_outsource:
                rows.append(
                    _row(asvc.name, int(asvc.price or 0), int(asvc.outsource_amount or 0), asvc.outsourcer_id)
                )
    rows.sort(key=lambda r: (r["date"][6:10] + r["date"][3:5] + r["date"][0:2], r["time"]), reverse=True)
    return rows


@app.get("/api/owner/outsource/payroll")
def get_owner_outsource_payroll(
    period: str = "month",
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Сумма, потраченная на аутсорс за период (по услугам)."""
    _ensure_staff_role(session_data, {"owner", "accountant"})
    agg: dict[str, dict] = {}
    for item in _outsource_movements(db, period, date_from, date_to):
        row = agg.setdefault(item["service"], {"name": item["service"], "count": 0, "total": 0})
        row["count"] += 1
        row["total"] += item["paid"]

    rows = sorted(agg.values(), key=lambda r: r["total"], reverse=True)
    return {
        "name": "Аутсорс",
        "total": sum(r["total"] for r in rows),
        "rows": rows,
    }


def _outsourcer_payload(item: Outsourcer, *, full: bool = True) -> OutsourcerPayload:
    return OutsourcerPayload(
        id=item.id,
        name=item.name,
        phone=(item.phone or "") if full else "",
        note=(item.note or "") if full else "",
        active=bool(item.active),
    )


def _ensure_outsourcer_name_free(db: Session, name: str, *, exclude_id: str | None = None) -> None:
    wanted = name.casefold()
    for item in db.scalars(select(Outsourcer)).all():
        if item.id != exclude_id and (item.name or "").strip().casefold() == wanted:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Аутсорсер «{item.name}» уже есть",
            )


@app.get("/api/outsourcers", response_model=list[OutsourcerPayload])
def list_outsourcers(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[OutsourcerPayload]:
    """Справочник для выбора в записи. Админу — только имена, контакты у владельца и бухгалтера."""
    _ensure_staff_role(session_data, OUTSOURCE_VISIBLE_ROLES)
    full = session_data["role"] != "admin"
    items = db.scalars(select(Outsourcer).order_by(Outsourcer.name.asc())).all()
    return [_outsourcer_payload(item, full=full) for item in items]


@app.post("/api/outsourcers", response_model=OutsourcerPayload)
def create_outsourcer(
    payload: OutsourcerCreateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OutsourcerPayload:
    _ensure_staff_role(session_data, OUTSOURCE_VISIBLE_ROLES)
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите имя аутсорсера")
    _ensure_outsourcer_name_free(db, name)
    item = Outsourcer(
        id=f"out-{uuid4()}",
        name=name,
        phone=payload.phone.strip(),
        note=payload.note.strip() or None,
        active=True,
        created_at=_now(),
    )
    db.add(item)
    log_action(db, action="outsourcer.create", session_data=session_data, object_type="outsourcer", object_id=item.id)
    db.commit()
    return _outsourcer_payload(item, full=session_data["role"] != "admin")


@app.patch("/api/outsourcers/{outsourcer_id}", response_model=OutsourcerPayload)
def update_outsourcer(
    outsourcer_id: str,
    payload: OutsourcerUpdateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> OutsourcerPayload:
    _ensure_staff_role(session_data, {"owner", "accountant"})
    item = db.get(Outsourcer, outsourcer_id)
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Аутсорсер не найден")
    if payload.name is not None:
        name = payload.name.strip()
        if not name:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите имя аутсорсера")
        _ensure_outsourcer_name_free(db, name, exclude_id=item.id)
        item.name = name
    if payload.phone is not None:
        item.phone = payload.phone.strip()
    if payload.note is not None:
        item.note = payload.note.strip() or None
    if payload.active is not None:
        item.active = payload.active
    log_action(db, action="outsourcer.update", session_data=session_data, object_type="outsourcer", object_id=item.id)
    db.commit()
    return _outsourcer_payload(item)


@app.get("/api/owner/outsourcers/report")
def get_outsourcers_report(
    period: str = "month",
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Итоги по исполнителям за период: сколько работ, цена клиенту, отдано, осталось нам."""
    _ensure_staff_role(session_data, {"owner", "accountant"})
    agg: dict[str, dict] = {
        item.id: {
            "id": item.id,
            "name": item.name,
            "phone": item.phone or "",
            "note": item.note or "",
            "active": bool(item.active),
            "count": 0,
            "price": 0,
            "paid": 0,
            "left": 0,
        }
        for item in db.scalars(select(Outsourcer)).all()
    }
    for line in _outsource_movements(db, period, date_from, date_to):
        row = agg.get(line["outsourcerId"])
        if row is None:
            row = agg.setdefault(
                OUTSOURCE_NO_EXECUTOR_ID,
                {
                    "id": OUTSOURCE_NO_EXECUTOR_ID,
                    "name": "Без исполнителя",
                    "phone": "",
                    "note": "",
                    "active": True,
                    "count": 0,
                    "price": 0,
                    "paid": 0,
                    "left": 0,
                },
            )
        row["count"] += 1
        row["price"] += line["price"]
        row["paid"] += line["paid"]
        row["left"] += line["left"]
    rows = sorted(agg.values(), key=lambda r: (-r["paid"], r["name"]))
    return {
        "rows": rows,
        "totalPrice": sum(r["price"] for r in rows),
        "totalPaid": sum(r["paid"] for r in rows),
        "totalLeft": sum(r["left"] for r in rows),
    }


@app.get("/api/owner/outsourcers/{outsourcer_id}/movements")
def get_outsourcer_movements(
    outsourcer_id: str,
    period: str = "month",
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Движения по одному исполнителю; id «none» — записи без исполнителя."""
    _ensure_staff_role(session_data, {"owner", "accountant"})
    if outsourcer_id != OUTSOURCE_NO_EXECUTOR_ID and db.get(Outsourcer, outsourcer_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Аутсорсер не найден")
    rows = [
        line
        for line in _outsource_movements(db, period, date_from, date_to)
        if line["outsourcerId"] == outsourcer_id
    ]
    return {
        "rows": rows,
        "totalPrice": sum(r["price"] for r in rows),
        "totalPaid": sum(r["paid"] for r in rows),
        "totalLeft": sum(r["left"] for r in rows),
    }




@app.post("/api/payroll/entries", response_model=WorkerPayload)

def create_payroll_entry(

    payload: PayrollEntryCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> WorkerPayload:

    _ensure_staff_role(session_data, {"admin", "owner", "accountant"})

    worker = db.get(StaffUser, payload.workerId)

    if worker is None or (
        worker.role not in {"admin", "worker", "accountant"} and not _is_owner_master(worker)
    ):

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Сотрудник не найден"

        )

    if session_data["role"] in {"admin", "accountant"} and not (
        worker.role == "worker" or _is_owner_master(worker)
    ):

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Администратор может вести выплаты только по мастерам",

        )



    amount = int(payload.amount)

    if payload.kind == "adjustment":

        if amount == 0:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail="Укажите сумму корректировки",

            )

    else:

        if amount <= 0:

            raise HTTPException(

                status_code=status.HTTP_400_BAD_REQUEST,

                detail="Сумма должна быть больше нуля",

            )



    complaints_by_worker = _complaints_by_worker(_load_penalties(db))

    seg_from, seg_to = _validated_salary_period(
        payload.period or "all", payload.dateFrom, payload.dateTo
    )
    if payload.kind in {"payout", "advance"}:
        _lock_money_record(db, StaffUser, worker.id)

    def _confirmed_request() -> bool:
        if not payload.clientRequestId:
            return False
        existing = db.scalar(
            select(PayrollEntry).where(
                PayrollEntry.request_key == payload.clientRequestId,
                _salary_entry_condition(),
            )
        )
        if existing is None:
            return False
        if (
            existing.worker_id != worker.id
            or existing.kind != payload.kind
            or existing.amount != amount
        ):
            raise HTTPException(status_code=409, detail="Ключ уже использован для другой операции")
        return True

    payroll_summaries = _worker_payroll_summaries(db, [worker], complaints_by_worker)
    # Повтор после успешной выдачи всей суммы должен вернуть подтверждение
    # до проверки уже уменьшившегося остатка.
    if _confirmed_request():
        return _worker_payload_with_payroll(worker, payroll_summaries)
    worker_summary = payroll_summaries.get(worker.id)

    if (

        session_data["role"] in {"admin", "accountant"}

        and payload.kind == "advance"

        and (worker_summary is None or worker_summary.accruedFromBookings < 1000)

    ):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Администратор не может выдать аванс, пока мастер не заработал минимум 1000 ₽",

        )



    # Дата, которой падает операция. Периоды day/week/month вычисляются от
    # сегодняшней даты, и проведение всегда происходит внутри периода —
    # поэтому запись падает реальным днём проведения, а не концом периода.
    # Для custom период может быть в прошлом: привязываем к концу выбранного
    # диапазона, иначе операция выпадет из баланса выбранного периода.
    # Операция без периода (или период "all") учитывается по дате создания.
    today = _local_today().strftime("%d.%m.%Y")
    entry_date = seg_to if payload.period == "custom" else (
        today if payload.period in ("day", "week", "month") else None
    )
    op_date = entry_date or today

    # P2-14: выплата ложится в тот сегмент, где мастер реально заработал (как
    # pay-salary). Для остальных операций без явно заданного сегмента — мойка.
    if payload.segment == "detailing":
        payroll_rg = "detailing"
    elif payload.segment == "wash":
        payroll_rg = "wash"
    elif payload.kind == "payout":
        seg_earned = _worker_segment_earnings(
            db,
            worker.id,
            date_from=seg_from,
            date_to=seg_to,
            complaints_by_worker=complaints_by_worker,
        )
        wash_earned = int(seg_earned.get("wash") or 0)
        detailing_earned = int(seg_earned.get("detailing") or 0)
        # Заработок в обоих сегментах — одна выплата не может лечь в две
        # копилки; берём сегмент с большей долей (ничья → мойка), чтобы деньги
        # не уезжали в чужой сегмент молча.
        payroll_rg = "detailing" if detailing_earned > wash_earned else "wash"
    else:
        payroll_rg = "wash"

    if (
        payload.kind == "payout" and not payload.clientRequestId
        and _recent_salary_payout(
            db, worker_id=worker.id, actor_id=session_data["actorId"], amount=amount,
            op_date=op_date, resource_group=payroll_rg,
        ) is not None
    ):
        return _worker_payload_with_payroll(worker, payroll_summaries)

    # P2-17: админ и бухгалтер не проводят выплаты/премии/авансы сверх
    # остатка мастера — иначе деньги уходят «из воздуха».
    # Премия не ограничивается остатком: это начисление мастеру (баланс растёт),
    # ограничение — только для реального вывода денег.
    if session_data["role"] in {"admin", "accountant"} and payload.kind in {
        "payout",
        "advance",
    }:
        available = int(worker_summary.balance) if worker_summary is not None else 0
        if amount > available:
            kind_label = {"payout": "выплату", "bonus": "премию", "advance": "аванс"}[payload.kind]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Нельзя провести {kind_label} больше остатка мастера. "
                    f"Доступно: {max(0, available)} ₽"
                ),
            )

    entry = PayrollEntry(

        id=f"pay-{uuid4()}",

        worker_id=worker.id,

        actor_id=session_data["actorId"],

        actor_role=session_data["role"],

        kind=payload.kind,

        amount=amount,

        note=payload.note.strip(),

        entry_date=entry_date,

        request_key=payload.clientRequestId,

        created_at=_now(),

    )

    db.add(entry)

    # Budget integration: bonus/advance → expense, deduction → income, adjustment by sign
    created_expense_id = None
    created_income_id = None
    if payload.kind in ("bonus", "advance"):
        expense = Expense(
            id=f"exp-{uuid4()}",
            title=f"{'Премия' if payload.kind == 'bonus' else 'Аванс'}: {worker.name}",
            amount=amount,
            category="Зарплата",
            date=op_date,
            note=payload.note.strip() or ("Премия" if payload.kind == "bonus" else "Аванс"),
            resource_group=payroll_rg,
            created_at=_now(),
        )
        db.add(expense)
        created_expense_id = expense.id
    elif payload.kind == "payout":
        # Выплата должна так же списываться из бюджета, как и через
        # pay-salary (иначе ведомость и бюджет расходятся).
        expense = Expense(
            id=f"exp-{uuid4()}",
            title=f"Выплата: {worker.name}",
            amount=amount,
            category="Зарплата",
            date=op_date,
            note=payload.note.strip() or "Выплата",
            resource_group=payroll_rg,
            created_at=_now(),
        )
        db.add(expense)
        created_expense_id = expense.id
    elif payload.kind in ("deduction", "fine"):
        income = Income(
            id=str(uuid4()),
            amount=amount,
            source=f"{'Штраф' if payload.kind == 'fine' else 'Списание'}: {worker.name}",
            note=payload.note.strip() or ("Штраф" if payload.kind == "fine" else "Списание"),
            created_by_id=session_data["actorId"],
            date=op_date,
            resource_group=payroll_rg,
            created_at=_now(),
        )
        db.add(income)
        created_income_id = income.id
    elif payload.kind == "adjustment":
        if amount > 0:
            expense = Expense(
                id=f"exp-{uuid4()}",
                title=f"Корректировка: {worker.name}",
                amount=amount,
                category="Зарплата",
                date=op_date,
                note=payload.note.strip() or "Корректировка",
                resource_group=payroll_rg,
                created_at=_now(),
            )
            db.add(expense)
            created_expense_id = expense.id
        elif amount < 0:
            income = Income(
                id=str(uuid4()),
                amount=abs(amount),
                source=f"Корректировка: {worker.name}",
                note=payload.note.strip() or "Корректировка",
                created_by_id=session_data["actorId"],
                date=op_date,
                resource_group=payroll_rg,
                created_at=_now(),
            )
            db.add(income)
            created_income_id = income.id

    if created_expense_id is not None:
        entry.expense_id = created_expense_id
    if created_income_id is not None:
        entry.income_id = created_income_id

    worker.updated_at = _now()

    try:

        db.commit()

    except IntegrityError:

        # Гонка/повторная отправка: операция с тем же clientRequestId уже
        # проведена — возвращаем результат первой, дубликат не создаём.
        db.rollback()
        if _confirmed_request():
            db.refresh(worker)
            payroll_summaries = _worker_payroll_summaries(db, [worker], complaints_by_worker)
            return _worker_payload_with_payroll(worker, payroll_summaries)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Операция с тем же ключом уже существует",
        )

    db.refresh(worker)

    # Уведомление — только после успешного коммита, иначе воркер получит
    # сообщение об операции, которая не сохранилась (например, при гонке).
    _notify_worker_about_payroll_entry(

        db,

        worker,

        actor_role=session_data["role"],

        actor_id=session_data["actorId"],

        kind=payload.kind,

        amount=amount,

        note=payload.note.strip(),

    )

    payroll_summaries = _worker_payroll_summaries(db, [worker], complaints_by_worker)

    return _worker_payload_with_payroll(worker, payroll_summaries)





def _editable_salary_entry(db: Session, entry_id: str) -> PayrollEntry:
    entry = db.get(PayrollEntry, entry_id)
    if entry is None or entry.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    if entry.kind == PIGGY_OWN_EXPENSE_KIND:
        raise HTTPException(status_code=400, detail="Покупка за свои деньги оформлена как расход")
    if entry.is_owner_distribution:
        raise HTTPException(status_code=400, detail="Выплата долей владельца не относится к зарплате мастера")
    if entry.expense_id and db.scalar(
        select(PiggyBankTransaction.id).where(
            PiggyBankTransaction.expense_id == entry.expense_id,
            PiggyBankTransaction.transaction_type == "debt_repayment",
        )
    ):
        raise HTTPException(status_code=400, detail="Измените возврат долга через копилку или расход")
    return entry


@app.put("/api/payroll/entries/{entry_id}", response_model=PayrollEntryPayload)

def update_payroll_entry(

    entry_id: str,

    payload: PayrollEntryUpdateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PayrollEntryPayload:

    _ensure_staff_role(session_data, {"owner"})



    entry = _editable_salary_entry(db, entry_id)

    worker = db.get(StaffUser, entry.worker_id)

    if worker is None:

        raise HTTPException(status_code=404, detail="Сотрудник не найден")



    # Отрицательные суммы допустимы только для корректировок (adjustment):
    # положительная корректировка даёт Expense, отрицательная — Income
    # (та же логика, что и при создании операции).
    if payload.amount < 0 and entry.kind != "adjustment":

        raise HTTPException(status_code=400, detail="Сумма не может быть отрицательной для этого типа операции")



    entry.amount = money(payload.amount)

    entry.note = payload.note.strip()

    # Не перезаписываем автора операции при редактировании — сохраняем
    # исходный аудиторский след (кто провёл операцию изначально).



    # Синхронизация бюджета: тип бюджетной записи определяется видом операции
    # и знаком суммы. При смене знака корректировки запись переводится между
    # Expense и Income, не создавая задвоения.
    new_amount = money(abs(payload.amount))
    want_income = entry.kind in ("deduction", "fine") or (
        entry.kind == "adjustment" and payload.amount < 0
    )

    linked_expense = db.get(Expense, entry.expense_id) if entry.expense_id else None
    linked_income = db.get(Income, entry.income_id) if entry.income_id else None
    # При смене знака старая проводка заменяется новой на том же счёте и той же датой.
    linked = linked_expense or linked_income
    group = linked.resource_group if linked is not None else "wash"
    op_date = entry.entry_date or (
        linked.date if linked is not None
        else _as_utc(entry.created_at).astimezone(_business_tz()).strftime("%d.%m.%Y")
    )

    if want_income:
        if linked_expense is not None:
            db.delete(linked_expense)
            entry.expense_id = None
        if linked_income is not None:
            linked_income.amount = new_amount
            linked_income.note = payload.note.strip() or linked_income.note
        else:
            if entry.kind == "deduction":
                source = f"Списание: {worker.name}"
                note = payload.note.strip() or "Списание"
            elif entry.kind == "fine":
                source = f"Штраф: {worker.name}"
                note = payload.note.strip() or "Штраф"
            else:
                source = f"Корректировка: {worker.name}"
                note = payload.note.strip() or "Корректировка"
            income = Income(
                id=str(uuid4()),
                amount=new_amount,
                source=source,
                note=note,
                created_by_id=session_data["actorId"],
                date=op_date,
                resource_group=group,
                created_at=_now(),
            )
            db.add(income)
            entry.income_id = income.id
    else:
        if linked_income is not None:
            db.delete(linked_income)
            entry.income_id = None
        if linked_expense is not None:
            linked_expense.amount = new_amount
            linked_expense.note = payload.note.strip() or linked_expense.note
        else:
            if entry.kind == "adjustment":
                title = f"Корректировка: {worker.name}"
                note = payload.note.strip() or "Корректировка"
            elif entry.kind == "bonus":
                title = f"Премия: {worker.name}"
                note = payload.note.strip() or "Премия"
            elif entry.kind == "advance":
                title = f"Аванс: {worker.name}"
                note = payload.note.strip() or "Аванс"
            else:  # payout
                title = f"Выплата: {worker.name}"
                note = payload.note.strip() or "Выплата"
            expense = Expense(
                id=f"exp-{uuid4()}",
                title=title,
                amount=new_amount,
                category="Зарплата",
                date=op_date,
                note=note,
                resource_group=group,
                created_at=_now(),
            )
            db.add(expense)
            entry.expense_id = expense.id

    db.commit()

    db.refresh(entry)



    actor = db.get(StaffUser, entry.actor_id)

    actor_name = actor.name if actor is not None else "Сотрудник"



    _notify_worker_about_payroll_entry(

        db,

        worker,

        actor_role=session_data["role"],

        actor_id=session_data["actorId"],

        kind=entry.kind,

        amount=entry.amount,

        note=f"Изменено: {payload.note.strip()}" if payload.note else "Изменено",

    )



    return _payroll_entry_payload(entry, actor_name)


@app.delete("/api/payroll/entries/{entry_id}", response_model=GenericMessage)

def delete_payroll_entry(

    entry_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})



    entry = _editable_salary_entry(db, entry_id)

    worker = db.get(StaffUser, entry.worker_id)

    if worker is None:

        raise HTTPException(status_code=404, detail="Сотрудник не найден")



    # Удаляем связанные бюджетные записи (расход для выплаты/премии/аванса,
    # доход для штрафа/отрицательной корректировки), чтобы бюджет остался согласованным
    if entry.expense_id:

        linked_expense = db.get(Expense, entry.expense_id)

        if linked_expense is not None:

            db.delete(linked_expense)

    if entry.income_id:

        linked_income = db.get(Income, entry.income_id)

        if linked_income is not None:

            db.delete(linked_income)



    kind_label = _payroll_entry_label(entry.kind)

    kind_value = entry.kind

    amount_value = int(entry.amount)

    worker.updated_at = _now()

    db.delete(entry)

    db.commit()

    # Уведомление — только после успешного удаления: иначе воркер получит
    # «Операция удалена» об операции, которая на самом деле не удалилась.
    _notify_worker_about_payroll_entry(

        db,

        worker,

        actor_role=session_data["role"],

        actor_id=session_data["actorId"],

        kind=kind_value,

        amount=amount_value,

        note="Операция удалена",

    )



    return GenericMessage(message=f"{kind_label.capitalize()} удалена")



@app.put("/api/payroll/booking-workers/{link_id}/override-earned")

def update_booking_worker_override_earned(

    link_id: int,

    payload: OverrideEarnedRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> dict:

    _ensure_staff_role(session_data, {"admin", "owner"})

    previous = db.execute(select(
        BookingWorker.booking_id, BookingWorker.worker_id,
    ).where(BookingWorker.id == link_id)).one_or_none()
    if previous is None:
        raise HTTPException(status_code=404, detail="Связь не найдена")
    _lock_money_record(db, Booking, previous.booking_id)
    booking = db.get(Booking, previous.booking_id, populate_existing=True)
    if booking is None or booking.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    link = db.get(BookingWorker, link_id, populate_existing=True)
    if link is None or link.booking_id != booking.id or link.worker_id != previous.worker_id:
        raise HTTPException(status_code=404, detail="Мастер больше не назначен на эту запись")

    if booking.status not in ("completed", "confirmed"):

        raise HTTPException(status_code=400, detail="Нельзя изменить заработок для незавершённой записи")



    link.override_earned = payload.overrideEarned
    db.flush()
    complaints = _complaints_by_worker(_load_penalties(db))
    split = _booking_money_split(db, booking, complaints, validate_overrides=True)
    _resync_completed_booking_money(db, booking, complaints)
    check_posted_split(db, booking, split, _booking_outsource_total(booking))
    db.commit()

    return {"message": "Заработок обновлён", "overrideEarned": payload.overrideEarned}



# ── Booking money split (owner, история записей) ─────────────────────────



def _parse_booking_date_param(value: str) -> str:
    """Принимает YYYY-MM-DD или DD.MM.YYYY, возвращает DD.MM.YYYY."""
    if value and len(value) == 10 and value[2] == ".":
        return value
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=422, detail="Дата должна быть в формате YYYY-MM-DD")
    return parsed.strftime("%d.%m.%Y")



def _booking_money_split_detail(
    db: Session,
    booking: Booking,
    *,
    report: ReportSplits | None = None,
    complaints_by_worker: dict[str, list] | None = None,
) -> BookingMoneySplitDetail:
    """Полная деталь распределения денег по записи: авто-расчёт + фактические значения."""
    if complaints_by_worker is None:
        complaints_by_worker = _complaints_by_worker(_load_penalties(db))
    catalog = report.catalog if report is not None else None
    # Авто-часть заморожена на момент завершения; effective-слой поверх как раньше.
    # В отчётах завершённых заказов владельцы получают только фактические доли.
    # Для карточки заказа нужен также предварительный расчёт по каждому владельцу.
    split = _booking_split_auto(
        db, booking, complaints_by_worker, allocate_owner_ids=report is None, catalog=catalog
    )

    overrides = booking.money_split_overrides or {}
    materials_auto = _booking_materials_cost_actual(db, booking, catalog=catalog)

    workers: list[BookingMoneySplitWorkerItem] = []
    master_effective_total = 0
    master_by_worker_auto = split["master_by_worker"]
    for link in booking.worker_links:
        earned_auto = master_by_worker_auto.get(link.worker_id, 0)
        # master_by_worker уже учитывает override (основная услуга заменена,
        # доп-услуги сверху) — вторая подмена обрезала бы допы (P2-14).
        earned = earned_auto
        master_effective_total += earned
        workers.append(
            BookingMoneySplitWorkerItem(
                linkId=link.id,
                workerId=link.worker_id,
                workerName=link.worker_name,
                percent=float(link.percent or 0),
                payType=link.pay_type or "percent",
                fixedAmount=link.fixed_amount,
                earned=earned,
                overrideEarned=link.override_earned,
            )
        )

    all_txs = report.transactions.get(booking.id, []) if report is not None else db.scalars(
        select(PiggyBankTransaction)
        .where(PiggyBankTransaction.deleted_at.is_(None), PiggyBankTransaction.booking_id == booking.id)
        .order_by(PiggyBankTransaction.created_at.asc())
    ).all()
    deposit_txs = [t for t in all_txs if t.transaction_type == "deposit_24percent"]
    is_credit = (booking.payment_type or "") == "credit"
    # Кредит: проводок копилки нет (возврат lump-суммой через settle-month),
    # поэтому эффективный вклад = факт (0), а не авто-расчёт (R6).
    # Авто-значения piggyDepositAuto/ownersTotalAuto остаются для прозрачности.
    piggy_effective = int(sum(t.amount for t in deposit_txs)) if deposit_txs or booking.status == "completed" or is_credit else split["piggy_deposit"]

    owner_shares: list[BookingMoneySplitOwnerItem] = []
    owner_by_owner_effective: dict[str, Decimal] = {}
    shares = report.shares.get(booking.id, []) if report is not None else db.scalars(
        select(OwnerProfitShare)
        .where(
            OwnerProfitShare.booking_id == booking.id,
            OwnerProfitShare.owner_id.in_(_active_owner_id_select()),
        )
        .order_by(OwnerProfitShare.created_at.asc())
    ).all()
    for share in shares:
        if report is not None:
            owner_name = report.owner_names[share.owner_id]
        else:
            owner = db.get(StaffUser, share.owner_id) if share.owner_id else None
            owner_name = owner.name if owner else "Владелец"
        owner_shares.append(
            BookingMoneySplitOwnerItem(
                ownerId=share.owner_id,
                ownerName=owner_name,
                amount=float(share.amount),
                status=share.status,
                shareId=share.id,
            )
        )
        owner_by_owner_effective[share.owner_id] = owner_by_owner_effective.get(share.owner_id, Decimal(0)) + share.amount
    # Кредит: долей владельцев нет до settle-month — эффективный итог 0, авто остаётся.
    # Общая услуга без кастома: доли не персистятся (H2) — эффективный итог 0.
    owners_effective = sum(owner_by_owner_effective.values())
    if not owner_shares and booking.status != "completed" and not is_credit and _should_persist_owner_shares(split):
        owners_effective = split["owners_total"]

    piggy_svc = split_service(db, booking.service_id, catalog)
    piggy_target = split.get("piggy_target") or ((piggy_svc.piggy_target or "").strip() if piggy_svc else "")
    if piggy_target not in ("detailing", "wash", "general"):
        piggy_target = split["resource_group"]

    add_services = sorted(
        (booking.additional_services or []),
        key=lambda a: _as_utc(a.created_at) if a.created_at else datetime.min.replace(tzinfo=UTC),
    )
    asvc_workers: list[BookingAsvcWorkerItem] = []
    for asvc in add_services:
        for alink, earned in _asvc_worker_payments(asvc):
            asvc_workers.append(
                BookingAsvcWorkerItem(
                    linkId=alink.id,
                    workerId=alink.worker_id,
                    workerName=alink.worker_name,
                    percent=float(alink.percent or 0),
                    payType=alink.pay_type or "percent",
                    fixedAmount=alink.fixed_amount,
                    earned=earned,
                    additionalServiceName=asvc.name,
                )
            )
    additional_total = sum(a.price for a in add_services if a.price_mode != "subtract")
    subtract_total = sum(a.price for a in add_services if a.price_mode == "subtract")
    main_price = split["main_price"]
    split_base = int(split.get("split_base", max(0, split["net"] - subtract_total)))

    link_worker_ids = {link.worker_id for link in booking.worker_links}
    # master_by_worker из сплита уже включает оплату доп-услуг мастерам основы,
    # поэтому повторно добавляем только тех, кто занят ИСКЛЮЧИТЕЛЬНО на допах
    # (иначе override + доп считались дважды — тест test_detail_override_keeps_own_dop).
    master_effective_total += sum(
        w.earned for w in asvc_workers if w.workerId not in link_worker_ids
    )
    asvc_by_worker: dict[str, int] = {}
    for w in asvc_workers:
        asvc_by_worker[w.workerId] = asvc_by_worker.get(w.workerId, 0) + w.earned
    main_by_worker = {
        w.workerId: w.earned - asvc_by_worker.get(w.workerId, 0) for w in workers
    }

    outsourcer_name = ""
    if booking.is_outsource:
        outsourcer_name = (
            report.outsourcers.get(booking.outsourcer_id or "", "") if report is not None
            else _outsourcer_name(db, booking.outsourcer_id)
        )
    return BookingMoneySplitDetail(
        id=booking.id,
        clientName=booking.client_name,
        clientPhone=booking.client_phone,
        service=booking.service,
        serviceId=booking.service_id,
        date=booking.date,
        time=booking.time,
        box=booking.box,
        price=int(booking.price),
        status=type_cast(BookingStatus, booking.status),
        paymentType=booking.payment_type,
        paymentSettled=booking.payment_settled,
        resourceGroup=split["resource_group"],
        mainPrice=main_price,
        mainOutsourceAmount=int(split.get("main_outsource") or 0),
        mainOutsourcerName=outsourcer_name,
        additionalServices=[
            BookingAdditionalServiceItem(
                name=a.name,
                price=int(a.price),
                priceMode=a.price_mode or "add",
                duration=a.duration or 0,
                isOutsource=a.is_outsource,
                outsourceAmount=a.outsource_amount,
            )
            for a in add_services
        ],
        additionalTotal=additional_total,
        subtractTotal=subtract_total,
        splitBase=split_base,
        materialsCost=split["materials_cost"],
        materialsCostAuto=materials_auto,
        materialsCostOverride=overrides.get("materialsCost"),
        net=split["net"],
        masterTotal=master_effective_total,
        masterTotalAuto=split["master_total"],
        masterByWorker=master_by_worker_auto,
        mainByWorker=main_by_worker,
        asvcByWorker=asvc_by_worker,
        asvcMasterPayTotal=int(split.get("asvc_master_pay", 0)),
        asvcOwnerExtra=int(split.get("asvc_owner_extra", 0)),
        asvcPiggyDeposits=[
            BookingAsvcPiggyItem(
                name=d["name"],
                resourceGroup=d["resource_group"],
                amount=int(d["amount"]),
            )
            for d in split.get("asvc_piggy_deposits", [])
        ],
        asvcWorkers=asvc_workers,
        piggyDeposit=piggy_effective,
        piggyDepositAuto=split["piggy_deposit"],
        ownersTotal=float(owners_effective),
        ownersTotalAuto=split["owners_total"],
        ownerByOwner={key: float(value) for key, value in owner_by_owner_effective.items()},
        ownerByOwnerAuto=split["owner_by_owner"],
        masterPayType=split["master_pay_type"],
        masterPayValue=split["master_pay_value"] if split.get("master_pay_value") is not None else int(getattr(piggy_svc, "master_pay_value", 0) or 0),
        piggyPayType=split["piggy_pay_type"],
        piggyPayValue=split["piggy_pay_value"] if split.get("piggy_pay_value") is not None else int(getattr(piggy_svc, "piggy_pay_value", 0) or 0),
        piggyTarget=piggy_target,
        hasCustom=split["has_custom"],
        workers=workers,
        piggyTransactions=[
            BookingPiggyTxItem(
                id=t.id,
                amount=float(t.amount),
                transactionType=t.transaction_type,
                purpose=t.purpose,
                resourceGroup=t.resource_group or "",
                date=t.date or "",
            )
            for t in all_txs
        ],
        ownerShares=owner_shares,
        canEdit=booking.status in ("completed", "confirmed"),
    )



@app.get("/api/owner/bookings-history", response_model=list[BookingHistoryItem])
def get_owner_bookings_history(
    date_from: str | None = None,
    date_to: str | None = None,
    status: str | None = None,
    q: str | None = None,
    limit: int = Query(default=500, ge=1, le=5000),
    offset: int = Query(default=0, ge=0),
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[BookingHistoryItem]:
    _ensure_staff_role(session_data, {"owner"})
    try:
        parsed_from = parse_date_param(date_from) if date_from else None
        parsed_to = parse_date_param(date_to) if date_to else None
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if parsed_from and parsed_to:
        try:
            validate_range(parsed_from, parsed_to)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc


    query = (
        select(Booking)
        .where(Booking.deleted_at.is_(None))
        .order_by(Booking.date.desc(), Booking.time.desc(), Booking.created_at.desc())
    )

    if status:
        query = query.where(Booking.status == status)


    if parsed_from or parsed_to:
        lower = (parsed_from or date.min).strftime("%Y%m%d")
        upper = (parsed_to or date.max).strftime("%Y%m%d")
        query = query.where(_dmy_key(Booking.date).between(lower, upper))
    page_query = query.options(load_only(
        Booking.id, Booking.date, Booking.time, Booking.service, Booking.client_name,
        Booking.car, Booking.plate, Booking.box, Booking.price, Booking.status,
        Booking.payment_type, Booking.payment_settled, Booking.created_at,
        Booking.cancel_reason, Booking.cancel_comment,
    ))
    if q and q.strip():
        ids = _booking_search_ids(db, query, q, limit=limit, offset=offset)
        # IN не гарантирует порядок, в том числе для записей с одинаковым временем.
        # Сохраняем фильтры исходного запроса и подгружаем мастеров только для страницы.
        details = page_query.order_by(None).options(selectinload(Booking.worker_links))
        by_id = {
            booking.id: booking
            for batch in id_batches(ids)
            for booking in db.scalars(details.where(Booking.id.in_(batch)))
        }
        bookings = [by_id[key] for key in ids if key in by_id]
    else:
        page_query = page_query.options(joinedload(Booking.worker_links)).limit(limit).offset(offset)
        bookings = list(db.scalars(page_query).unique())

    return [
        BookingHistoryItem(
            id=b.id,
            date=b.date,
            time=b.time,
            service=b.service,
            clientName=b.client_name,
            car=b.car,
            plate=b.plate,
            box=b.box,
            price=int(b.price),
            status=type_cast(BookingStatus, b.status),
            paymentType=b.payment_type,
            paymentSettled=b.payment_settled,
            workers=[
                BookingWorkerPayload(
                    workerId=w.worker_id,
                    workerName=w.worker_name,
                    percent=float(w.percent or 0),
                    payType=w.pay_type or "percent",
                    fixedAmount=w.fixed_amount,
                )
                for w in b.worker_links
            ],
            createdAt=b.created_at,
            cancelReason=b.cancel_reason or "",
            cancelComment=b.cancel_comment or "",
        )
        for b in bookings
    ]


def _booking_owner_totals(rows: Iterable[tuple[OwnerProfitShare, str]]) -> dict[str, dict]:
    """После частичной выплаты на один заказ приходится несколько строк доли."""
    totals: dict[str, dict] = {}
    for share, name in rows:
        row = totals.setdefault(share.owner_id, {
            "name": name, "accrued": Decimal(0), "paid": Decimal(0), "bookings": set(),
        })
        row["accrued"] += share.amount
        if share.status == "paid":
            row["paid"] += share.amount
        row["bookings"].add(share.booking_id)
    return totals


@app.get("/api/owner/bookings-history/totals", response_model=BookingHistoryTotals)
def get_owner_bookings_history_totals(
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingHistoryTotals:
    """Итоги за период из расчётки: по каждому мастеру — начисления/вычеты по компонентам,
    владельцам — доли прибыли (к выплате / выплачено), копилкам — вклады по банкам."""
    _ensure_staff_role(session_data, {"owner"})
    try:
        parsed_from = parse_date_param(date_from) if date_from else None
        parsed_to = parse_date_param(date_to) if date_to else None
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if parsed_from and parsed_to:
        try:
            validate_range(parsed_from, parsed_to)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc


    completed_query = (
        select(Booking)
        .options(*booking_split_options())
        .where(Booking.deleted_at.is_(None), Booking.status == "completed")
    )
    completed_query = in_period(completed_query, Booking.date, parsed_from, parsed_to)
    bookings = db.scalars(completed_query).unique().all()
    if parsed_from or parsed_to:
        lower = parsed_from or date.min
        upper = parsed_to or date.max
        bookings = [b for b in bookings if _stored_date_in_range(b.date, lower, upper)]

    # ── Расчётка мастеров: записи + оклад + смены + бонусы + поправки − авансы/вычеты/выплаты ──
    workers_list = db.scalars(
        select(StaffUser).where(or_(StaffUser.role == "worker", _owner_master_condition())).order_by(StaffUser.name.asc())
    ).all()
    worker_ids = [w.id for w in workers_list]
    worker_bookings = [
        b for b in bookings
        if any(link.worker_id in worker_ids for link in b.worker_links)
        or any(
            alink.worker_id in worker_ids
            for asvc in (b.additional_services or [])
            for alink in asvc.worker_links
        )
    ]
    shift_from, shift_to = parsed_from, parsed_to
    entries_query = select(PayrollEntry).where(_salary_entry_condition(), PayrollEntry.worker_id.in_(worker_ids))
    if parsed_from or parsed_to:
        entries_query = entries_query.where(_payroll_entry_period_condition(
            PayrollEntry.worker_id.in_(worker_ids),
            (parsed_from or date(1900, 1, 1)).strftime("%d.%m.%Y"),
            (parsed_to or date(9998, 12, 31)).strftime("%d.%m.%Y"),
        ))
    entries = db.scalars(entries_query.order_by(PayrollEntry.created_at.desc())).all()
    payroll_summaries = _worker_payroll_summaries_from_data(
        db,
        workers_list,
        worker_bookings,
        entries,
        _complaints_by_worker(_load_penalties(db, details=False)),
        shift_from=shift_from,
        shift_to=shift_to,
        period="custom" if shift_from and shift_to else "all",
    )

    workers = [
        BookingTotalsWorkerItem(
            workerId=worker.id,
            workerName=worker.name,
            bookingCount=summary.completedBookings,
            accruedFromBookings=summary.accruedFromBookings,
            baseSalary=summary.baseSalary,
            shiftPayTotal=summary.shiftPayTotal,
            shiftCount=summary.shiftCount,
            bonusTotal=summary.bonusTotal,
            adjustmentTotal=summary.adjustmentTotal,
            advanceTotal=summary.advanceTotal,
            deductionTotal=summary.deductionTotal,
            fineTotal=summary.fineTotal,
            payoutTotal=summary.payoutTotal,
            totalAccrued=summary.totalAccrued,
            totalDeducted=summary.totalDeducted,
            balance=summary.balance,
        )
        for worker in workers_list
        for summary in [payroll_summaries.get(worker.id)]
        if summary is not None
        and (
            summary.completedBookings > 0
            or summary.balance != 0
            or summary.baseSalary > 0
            or summary.shiftPayTotal > 0
            or summary.bonusTotal > 0
            or summary.adjustmentTotal != 0
        )
    ]
    workers.sort(key=lambda item: item.balance, reverse=True)

    # ── Владельцы: доли прибыли по завершённым записям периода (к выплате / выплачено) ──
    booking_ids = [b.id for b in bookings]
    owner_totals = _booking_owner_totals(
        (share, name) for ids in id_batches(booking_ids)
        for share, name in db.execute(
            select(OwnerProfitShare, StaffUser.name)
            .join(StaffUser, StaffUser.id == OwnerProfitShare.owner_id)
            .where(OwnerProfitShare.booking_id.in_(ids), StaffUser.role == "owner", StaffUser.active.is_(True))
        )
    )
    owners = [
        BookingTotalsOwnerItem(
            ownerId=owner_id,
            ownerName=data["name"] or owner_id,
            # В истории это поле подписано «к выплате», в архиве — «начислено».
            totalAccrued=data["accrued"] - data["paid"],
            totalPaid=data["paid"],
            bookingCount=len(data["bookings"]),
        )
        for owner_id, data in sorted(owner_totals.items(), key=lambda kv: -kv[1]["accrued"])
    ]

    # ── Копилка: вклады по банкам (фактические проводки как в архиве,
    # авто-расчёт только если проводок ещё нет) ──
    piggy_totals: dict[str, dict] = {}
    for ids in id_batches(booking_ids):
        rows = db.execute(select(
            PiggyBankTransaction.booking_id, PiggyBankTransaction.resource_group, PiggyBankTransaction.amount
        ).where(
            PiggyBankTransaction.deleted_at.is_(None),
            PiggyBankTransaction.booking_id.in_(ids),
            PiggyBankTransaction.transaction_type == "deposit_24percent",
        ))
        for txn in rows:
            bank = txn.resource_group or "general"
            entry = piggy_totals.setdefault(bank, {"amount": 0, "booking_ids": set()})
            entry["amount"] += int(txn.amount or 0)
            entry["booking_ids"].add(txn.booking_id)

    piggy = [
        BookingTotalsPiggyItem(
            resourceGroup=bank,
            amount=data["amount"],
            bookingCount=len(data["booking_ids"]),
        )
        for bank, data in sorted(piggy_totals.items(), key=lambda kv: -kv[1]["amount"])
    ]
    return BookingHistoryTotals(workers=workers, owners=owners, piggy=piggy)


@app.get("/api/owner/archive", response_model=ArchiveResponse)
def get_owner_archive(
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ArchiveResponse:
    """Архив — главная библиотека за период: записи с расчёткой, доходы, расходы,
    движения копилки, расчётка мастеров и доли владельцев."""
    _ensure_staff_role(session_data, {"owner"})

    date_from_dmy = _parse_booking_date_param(date_from) if date_from else None
    date_to_dmy = _parse_booking_date_param(date_to) if date_to else None
    parsed_from = parse_dmy(date_from_dmy) if date_from_dmy else None
    parsed_to = parse_dmy(date_to_dmy) if date_to_dmy else None
    if parsed_from and parsed_to:
        try:
            validate_range(parsed_from, parsed_to)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    def _in_range(d: str | None) -> bool:
        if not d:
            return not (parsed_from or parsed_to)
        if not (parsed_from or parsed_to):
            return True
        return _stored_date_in_range(d, parsed_from or date.min, parsed_to or date.max)

    # ── Записи (завершённые) с лёгкой расчёткой ──
    booking_query = (
        select(Booking)
        .options(*booking_split_options())
        .where(Booking.deleted_at.is_(None), Booking.status == "completed")
        .order_by(Booking.date.desc(), Booking.time.desc(), Booking.created_at.desc())
    )
    if parsed_from or parsed_to:
        lower = (parsed_from or date.min).strftime("%Y%m%d")
        upper = (parsed_to or date.max).strftime("%Y%m%d")
        booking_query = booking_query.where(_dmy_key(Booking.date).between(lower, upper))
    bookings = db.scalars(booking_query).unique().all()

    penalties = _load_penalties(db, details=False)
    complaints_by_worker = _complaints_by_worker(penalties)

    archive_bookings: list[ArchiveBookingItem] = []
    summary = ArchiveSummary()
    report = load_report_splits(db, bookings)
    for b in bookings:
        detail = _booking_money_split_detail(db, b, report=report, complaints_by_worker=complaints_by_worker)
        archive_bookings.append(
            ArchiveBookingItem(
                id=b.id,
                date=b.date,
                time=b.time,
                service=b.service,
                clientName=b.client_name,
                clientPhone=b.client_phone or "",
                clientId=b.client_id or None,
                car=b.car,
                plate=b.plate,
                box=b.box,
                price=int(b.price or 0),
                net=detail.net,
                status=type_cast(BookingStatus, b.status),
                paymentType=b.payment_type or "",
                paymentSettled=bool(b.payment_settled),
                resourceGroup=detail.resourceGroup,
                masterTotal=detail.masterTotal,
                piggyDeposit=detail.piggyDeposit,
                ownersTotal=detail.ownersTotal,
                materialsCost=detail.materialsCost,
                workers=[
                    ArchiveBookingWorkerItem(
                        workerId=w.workerId,
                        workerName=w.workerName,
                        percent=w.percent,
                        payType=w.payType,
                        fixedAmount=w.fixedAmount,
                        earned=w.earned,
                    )
                    for w in detail.workers
                ],
                asvcWorkers=[
                    ArchiveBookingWorkerItem(
                        workerId=w.workerId,
                        workerName=w.workerName,
                        percent=w.percent,
                        payType=w.payType,
                        fixedAmount=w.fixedAmount,
                        earned=w.earned,
                        additionalServiceName=w.additionalServiceName,
                    )
                    for w in detail.asvcWorkers
                ],
                additionalServices=[
                    ArchiveAdditionalServiceItem(
                        name=a.name,
                        price=a.price,
                        priceMode=a.priceMode,
                        isOutsource=bool(getattr(a, "isOutsource", False)),
                        outsourceAmount=getattr(a, "outsourceAmount", None),
                    )
                    for a in detail.additionalServices
                ],
                createdAt=b.created_at,
            )
        )
        summary.revenue += int(b.price or 0)
        summary.net += int(b.price or 0) - _booking_outsource_total(b) - detail.materialsCost
        summary.masterTotal += detail.masterTotal
        summary.piggyDeposit += detail.piggyDeposit

    summary.bookingCount = len(bookings)

    # ── Доходы и расходы за период ──
    all_incomes = db.scalars(select(Income).where(Income.deleted_at.is_(None))).all()
    incomes = [i for i in all_incomes if i.date and _in_range(i.date)]
    incomes.sort(key=lambda i: (i.date, i.created_at), reverse=True)
    all_expenses = db.scalars(select(Expense).where(Expense.deleted_at.is_(None))).all()
    expenses = [e for e in all_expenses if e.date and _in_range(e.date)]
    expenses.sort(key=lambda e: (e.date, e.created_at), reverse=True)

    summary.totalIncome = float(money(sum(i.amount for i in incomes)))
    # Списания материалов по записям уже сидят в net (materials_cost):
    # их Expense-строки («Расходные материалы» с booking_id) исключаем из
    # итогов, иначе материалы вычитаются дважды (net + expenses).
    # Строки остаются видимыми в списке, в итоги не входят.
    _writeoff_ids = {
        e.id for e in expenses
        if is_material_expense(e)
    }
    repayment_ids = _repayment_expense_ids(db)
    excluded = _writeoff_ids | repayment_ids
    summary.totalExpense = float(money(sum(e.amount for e in expenses if e.id not in excluded)))
    summary.incomeCount = len(incomes)
    summary.expenseCount = len(expenses)

    archive_incomes = [
        IncomePayload(
            id=i.id,
            amount=float(money(i.amount)),
            source=i.source,
            note=i.note,
            createdById=i.created_by_id,
            date=i.date,
            resourceGroup=i.resource_group,
            createdAt=i.created_at,
        )
        for i in incomes
    ]
    archive_expenses = [_expense_payload(e, repayment_ids) for e in expenses]

    # ── Движения копилки за период ──
    piggy_txs = sorted(
        (t for t in _piggy_ledger(db, expenses=all_expenses, incomes=all_incomes) if _in_range(t.date)),
        key=lambda t: t.created_at, reverse=True,
    )
    summary.piggyTxCount = len(piggy_txs)

    piggy_payloads = []
    tx_bookings = _transaction_bookings(db, piggy_txs, bookings)
    for t in piggy_txs:
        linked_booking = tx_bookings.get(t.booking_id) if t.booking_id else None
        piggy_payloads.append(
            PiggyBankTransactionPayload(
                id=t.id,
                bookingId=t.booking_id,
                amount=float(t.amount),
                transactionType=t.transaction_type,
                purpose=t.purpose,
                materialName=t.material_name,
                materialCost=float(t.material_cost) if t.material_cost is not None else None,
                date=t.date,
                resourceGroup=t.resource_group,
                createdAt=t.created_at,
                bookingInfo=f"{linked_booking.service} — {linked_booking.client_name} ({linked_booking.date})" if linked_booking else None,
                bookingClientName=linked_booking.client_name if linked_booking else None,
                bookingService=linked_booking.service if linked_booking else None,
                bookingDate=linked_booking.date if linked_booking else None,
                bookingTime=linked_booking.time if linked_booking else None,
                bookingCar=linked_booking.car if linked_booking else None,
                bookingPlate=linked_booking.plate if linked_booking else None,
                bookingPrice=float(linked_booking.price or 0) if linked_booking else None,
                bookingStatus=linked_booking.status if linked_booking else None,
            )
        )

    # ── Расчётка мастеров за период ──
    # Владельцы с доп. ролью мастера тоже попадают в расчётку архива
    # (как на странице «Зарплаты» и в списках мастеров).
    workers_list = db.scalars(
        select(StaffUser)
        .where(or_(StaffUser.role == "worker", _owner_master_condition()))
        .order_by(StaffUser.name.asc())
    ).all()
    worker_ids = [w.id for w in workers_list]
    worker_bookings = [
        b for b in bookings
        if any(link.worker_id in worker_ids for link in b.worker_links)
        or any(
            alink.worker_id in worker_ids
            for asvc in (b.additional_services or [])
            for alink in asvc.worker_links
        )
    ]
    shift_from, shift_to = parsed_from, parsed_to
    entry_query = select(PayrollEntry).where(_salary_entry_condition(), PayrollEntry.worker_id.in_(worker_ids))
    if parsed_from or parsed_to:
        entry_query = entry_query.where(_payroll_entry_period_condition(
            PayrollEntry.worker_id.in_(worker_ids), date_from_dmy or "01.01.1900", date_to_dmy or "31.12.9998"
        ))
    entries = db.scalars(entry_query.order_by(PayrollEntry.created_at.desc())).all()
    payroll_summaries = _worker_payroll_summaries_from_data(
        db,
        workers_list,
        worker_bookings,
        entries,
        complaints_by_worker,
        shift_from=shift_from,
        shift_to=shift_to,
        period="custom" if shift_from and shift_to else "all",
        catalog=report.catalog,
    )
    archive_payroll = [
        ArchivePayrollItem(
            workerId=worker.id,
            workerName=worker.name,
            bookingCount=summary_row.completedBookings,
            accruedFromBookings=summary_row.accruedFromBookings,
            baseSalary=summary_row.baseSalary,
            shiftPayTotal=summary_row.shiftPayTotal,
            shiftCount=summary_row.shiftCount,
            bonusTotal=summary_row.bonusTotal,
            adjustmentTotal=summary_row.adjustmentTotal,
            advanceTotal=summary_row.advanceTotal,
            deductionTotal=summary_row.deductionTotal,
            fineTotal=summary_row.fineTotal,
            payoutTotal=summary_row.payoutTotal,
            totalAccrued=summary_row.totalAccrued,
            totalDeducted=summary_row.totalDeducted,
            balance=summary_row.balance,
        )
        for worker in workers_list
        for summary_row in [payroll_summaries.get(worker.id)]
        if summary_row is not None
        and (
            summary_row.completedBookings > 0
            or summary_row.balance != 0
            or summary_row.baseSalary > 0
            or summary_row.shiftPayTotal > 0
            or summary_row.bonusTotal > 0
            or summary_row.adjustmentTotal != 0
        )
    ]
    archive_payroll.sort(key=lambda item: item.balance, reverse=True)

    # ── Доли владельцев по записям периода ──
    owner_totals = _booking_owner_totals(
        (share, report.owner_names[share.owner_id])
        for shares in report.shares.values() for share in shares
    )
    archive_owners = [
        ArchiveOwnerItem(
            ownerId=oid,
            ownerName=data["name"] or "Владелец",
            totalAccrued=data["accrued"],
            totalPaid=data["paid"],
            bookingCount=len(data["bookings"]),
        )
        for oid, data in owner_totals.items()
    ]
    summary.ownersAccrued = float(sum(d["accrued"] for d in owner_totals.values()))
    summary.ownersPaid = float(sum(d["paid"] for d in owner_totals.values()))

    summary.profit = float(period_profit(summary.net, summary.totalIncome, summary.totalExpense))

    return ArchiveResponse(
        dateFrom=date_from_dmy or "",
        dateTo=date_to_dmy or "",
        summary=summary,
        bookings=archive_bookings,
        incomes=archive_incomes,
        expenses=archive_expenses,
        piggyTransactions=piggy_payloads,
        payroll=archive_payroll,
        owners=archive_owners,
    )


@app.get("/api/owner/money-flow", response_model=MoneyFlowResponse)
def get_owner_money_flow(
    date_from: str | None = None,
    date_to: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> MoneyFlowResponse:
    """Единый журнал движения денег за период: приходы → распределения → выплаты.

    Правила исключения двойного учёта:
    - Income/Expense, зеркалящие зарплатные проводки (expense_id/income_id у
      PayrollEntry), не попадают в итоги приходов/расходов;
    - вклады копилки из брони видны внутри распределения записи;
    - снятия из копилки идут как «move» — сам расход уже учтён в Expense;
    - оплаты с депозита (payment_type=credit) не считаются приходом кассы:
      деньги пришли ранее как пополнение депозита.
    """
    _ensure_staff_role(session_data, {"owner"})
    try:
        parsed_from = parse_date_param(date_from) if date_from else None
        parsed_to = parse_date_param(date_to) if date_to else None
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if parsed_from and parsed_to:
        try:
            validate_range(parsed_from, parsed_to)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    def _in_range(d: str | None) -> bool:
        if not d:
            return not (parsed_from or parsed_to)
        if not (parsed_from or parsed_to):
            return True
        return _stored_date_in_range(d, parsed_from or date.min, parsed_to or date.max)

    payment_labels = {
        "cash": "Наличные",
        "transfer": "Перевод",
        "invoice": "По счёту",
        "credit": "С депозита",
    }

    def _sort_dt(value: datetime | None) -> datetime:
        if value is None:
            return datetime.min.replace(tzinfo=UTC)
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value

    def _entry_date_str(p: PayrollEntry) -> str:
        if p.entry_date:
            return p.entry_date
        if not p.created_at:
            return ""
        # created_at хранится в UTC — показываем локальный день выплаты,
        # иначе ночные выплаты уезжают на соседнюю дату и теряются в журнале.
        return _as_utc(p.created_at).astimezone(_business_tz()).strftime("%d.%m.%Y")

    def _date_sort_key(entry: MoneyFlowEntry) -> tuple[str, str]:
        """DD.MM.YYYY или YYYY-MM-DD -> сортируемый YYYY-MM-DD (без datetime)."""
        raw = (entry.date or "").strip()
        parts = raw.split(".")
        if len(parts) == 3 and len(parts[0]) == 2 and len(parts[2]) == 4:
            iso = f"{parts[2]}-{parts[1]}-{parts[0]}"
        elif len(raw) == 10 and raw[4] == "-" and raw[7] == "-":
            iso = raw
        else:
            iso = raw
        return (iso, entry.time or "")

    entries: list[MoneyFlowEntry] = []
    summary = MoneyFlowSummary()

    penalties = _load_penalties(db, details=False)
    complaints_by_worker = _complaints_by_worker(penalties)
    staff_by_id = {s.id: s for s in db.scalars(select(StaffUser).order_by(StaffUser.name))}

    # Зеркала зарплатных проводок: исключаем из доходов/расходов, чтобы не задваивать
    payroll_expense_ids, payroll_income_ids = _payroll_mirror_ids(db)

    # ── 1. Завершённые записи: приход выручки + распределение ──
    booking_query = (
        select(Booking)
        .options(*booking_split_options())
        .where(Booking.deleted_at.is_(None), Booking.status == "completed")
        .order_by(Booking.date.desc(), Booking.time.desc(), Booking.created_at.desc())
    )
    booking_query = in_period(booking_query, Booking.date, parsed_from, parsed_to)
    bookings = db.scalars(booking_query).unique().all()
    bookings = [b for b in bookings if _in_range(b.date)]

    report = load_report_splits(db, bookings)
    for b in bookings:
        detail = _booking_money_split_detail(db, b, report=report, complaints_by_worker=complaints_by_worker)
        outsource_total = sum(
            int(a.outsource_amount or 0)
            for a in (b.additional_services or [])
            if a.is_outsource
        ) + int(detail.mainOutsourceAmount or 0)
        distribution = MoneyFlowDistribution(
            materialsCost=int(detail.materialsCost or 0),
            masterTotal=int(detail.masterTotal or 0),
            piggyDeposit=int(detail.piggyDeposit or 0),
            ownersTotal=detail.ownersTotal,
            outsourceTotal=outsource_total,
            workers=[
                MoneyFlowDistributionWorkerItem(
                    workerId=w.workerId,
                    workerName=w.workerName,
                    earned=int(w.earned or 0),
                )
                for w in detail.workers
            ]
            + [
                MoneyFlowDistributionWorkerItem(
                    workerId=w.workerId,
                    workerName=w.workerName,
                    earned=int(w.earned or 0),
                )
                # detail.workers уже включает оплату доп-услуг мастерам основы
                # (сплит складывает override + допы), поэтому добавляем только
                # тех, кто занят исключительно на допах — иначе задвоение.
                for w in detail.asvcWorkers
                if w.workerId not in {x.workerId for x in detail.workers}
            ],
            owners=[
                MoneyFlowDistributionOwnerItem(
                    ownerId=o.ownerId,
                    ownerName=o.ownerName,
                    amount=float(o.amount or 0),
                    status=o.status,
                )
                for o in detail.ownerShares
            ]
            or [
                MoneyFlowDistributionOwnerItem(
                    ownerId=oid,
                    ownerName=(
                        staff.name
                        if (staff := staff_by_id.get(oid))
                        else "Владелец"
                    ),
                    amount=int(amount),
                    status="pending",
                )
                for oid, amount in (detail.ownerByOwnerAuto or {}).items() if detail.ownersTotal
            ],
        )

        settled_cash = bool(b.payment_settled) and b.payment_type != "credit"
        if settled_cash:
            kind, etype = "in", "booking_payment"
        elif b.payment_type == "credit":
            kind, etype = "allocation", "booking_deposit_payment"
        else:
            kind, etype = "allocation", "booking_unpaid"

        method_key = b.payment_type or ""
        entries.append(
            MoneyFlowEntry(
                id=f"mf-b:{b.id}",
                kind=kind,
                type=etype,
                date=b.date,
                time=b.time or "",
                title=f"{b.service} — {b.client_name}",
                amount=int(b.price or 0),
                counterparty=b.client_name or "",
                method=method_key,
                methodLabel=payment_labels.get(method_key, ""),
                note=(
                    ""
                    if settled_cash
                    else (
                        "Оплачено с депозита клиента"
                        if b.payment_type == "credit"
                        else "Не оплачено (долг)"
                    )
                ),
                bookingId=b.id,
                distribution=distribution,
                createdAt=b.created_at,
            )
        )
        summary.bookingCount += 1
        if settled_cash:
            summary.bookingRevenue += int(b.price or 0)
        summary.allocatedWorkers += int(detail.masterTotal or 0)
        summary.allocatedPiggy += int(detail.piggyDeposit or 0)
        summary.allocatedOwners = float(money(summary.allocatedOwners) + money(detail.ownersTotal))
        summary.allocatedMaterials += int(detail.materialsCost or 0)
        summary.allocatedOutsource += outsource_total

    # ── 2. Прочие доходы ──
    income_query = in_period(select(Income).where(Income.deleted_at.is_(None)), Income.date, parsed_from, parsed_to)
    incomes = [i for i in db.scalars(income_query) if i.date and _in_range(i.date)]
    for i in sorted(incomes, key=lambda x: (x.date, _sort_dt(x.created_at)), reverse=True):
        if i.id in payroll_income_ids:
            continue  # зеркало вычета из зарплаты — не реальный приход
        amount = float(money(i.amount))
        entries.append(
            MoneyFlowEntry(
                id=f"mf-i:{i.id}",
                kind="in",
                type="income",
                date=i.date,
                title=i.source or "Прочий доход",
                amount=amount,
                counterparty=i.source or "",
                note=i.note or "",
                createdAt=i.created_at,
            )
        )
        summary.otherIncome += amount

    # ── 3. Расходы ──
    expense_query = in_period(select(Expense).where(Expense.deleted_at.is_(None)), Expense.date, parsed_from, parsed_to)
    expenses = [e for e in db.scalars(expense_query) if e.date and _in_range(e.date)]
    for e in sorted(expenses, key=lambda x: (x.date, _sort_dt(x.created_at)), reverse=True):
        if e.id in payroll_expense_ids:
            continue  # зеркало премии/аванса/корректировки — учтено в выплатах
        amount = float(money(e.amount))
        entries.append(
            MoneyFlowEntry(
                id=f"mf-e:{e.id}",
                kind="out",
                type="expense",
                date=e.date,
                title=e.title or "Расход",
                amount=amount,
                counterparty=e.category or "",
                note=e.note or "",
                createdAt=e.created_at,
            )
        )
        summary.expensesTotal += amount

    # ── 4. Зарплатные проводки: выплаты/авансы (касса) и начисления (справочно) ──
    workers_list = [s for s in staff_by_id.values() if s.role == "worker"]
    worker_ids = [w.id for w in workers_list]
    shift_from: date | None = None
    shift_to: date | None = None
    if date_from and date_to:
        shift_from = parsed_from
        shift_to = parsed_to
    # Фильтруем проводки по локальному дню выплаты (entry_date, иначе created_at
    # в локальной зоне), а не только по created_at в UTC: иначе выплаты владельцам
    # и мастерам за прошлый период не видны в журнале этого периода, а ночные
    # выплаты уезжают в соседний день и «теряются» в движении денег.
    all_payroll_entries = db.scalars(
        select(PayrollEntry).where(_cash_payroll_condition()).order_by(PayrollEntry.created_at.desc())
    ).all()
    if parsed_from or parsed_to:
        payroll_entries = [
            p for p in all_payroll_entries if _in_range(_entry_date_str(p))
        ]
    else:
        payroll_entries = list(all_payroll_entries)

    for p in payroll_entries:
        person = staff_by_id.get(p.worker_id)
        person_name = person.name if person else "Сотрудник"
        amount = float(money(abs(p.amount or 0)))

        if p.kind == "payout":
            is_owner = p.is_owner_distribution
            entries.append(
                MoneyFlowEntry(
                    id=f"mf-p:{p.id}",
                    kind="out",
                    type="payout_owner" if is_owner else "payout_worker",
                    date=_entry_date_str(p),
                    title=f"Выплата владельцу: {person_name}" if is_owner else f"Выплата зарплаты: {person_name}",
                    amount=amount,
                    counterparty=person_name,
                    note=p.note or "",
                    personId=p.worker_id, createdAt=p.created_at,
                )
            )
            if is_owner:
                summary.ownerPayouts += amount
            else:
                # мастера и прочие сотрудники (админ/бухгалтер)
                summary.workerPayouts += amount
        elif p.kind == "advance":
            entries.append(
                MoneyFlowEntry(
                    id=f"mf-p:{p.id}",
                    kind="out",
                    type="advance",
                    date=_entry_date_str(p),
                    title=f"Аванс: {person_name}",
                    amount=amount,
                    counterparty=person_name,
                    note=p.note or "",
                    personId=p.worker_id, createdAt=p.created_at,
                )
            )
            summary.advances += amount
        elif p.kind in ("bonus", "deduction", "adjustment", "fine"):
            is_piggy_purchase = _is_legacy_piggy_purchase(p)
            titles = {
                "bonus": f"Премия: {person_name}",
                "deduction": f"Списание: {person_name}",
                "fine": f"Штраф: {person_name}",
                "adjustment": f"Корректировка зарплаты: {person_name}",
            }
            entries.append(
                MoneyFlowEntry(
                    id=f"mf-p:{p.id}",
                    kind="allocation",
                    type="piggy_purchase_compensation" if is_piggy_purchase else f"salary_{p.kind}",
                    date=_entry_date_str(p),
                    title=f"Долг копилки: {person_name}" if is_piggy_purchase else titles[p.kind],
                    amount=amount,
                    counterparty=person_name,
                    note=p.note or ("со знаком минус в расчётке" if p.kind in ("deduction", "fine") else ""),
                    personId=p.worker_id, createdAt=p.created_at,
                )
            )

    # ── 5. Депозиты клиентов: пополнения = предоплата ──
    deposit_query = (
        select(DepositTransaction, Client.name)
        .outerjoin(Client, DepositTransaction.client_id == Client.id)
        .where(DepositTransaction.transaction_type.in_(("topup", "adjust")))
    )
    deposit_txs = db.execute(in_period(deposit_query, DepositTransaction.date, parsed_from, parsed_to))
    for t, name in sorted(deposit_txs, key=lambda x: (x[0].date, _sort_dt(x[0].created_at)), reverse=True):
        if not t.date or not _in_range(t.date):
            continue
        amount = float(money(abs(t.amount or 0)))
        cname = name if name is not None else t.client_id
        ttype = t.transaction_type or ""
        if ttype == "topup":
            entries.append(
                MoneyFlowEntry(
                    id=f"mf-d:{t.id}",
                    kind="in",
                    type="deposit_topup",
                    date=t.date,
                    title=f"Пополнение депозита: {cname}",
                    amount=amount,
                    counterparty=cname,
                    note=(t.description or "") + " · предоплата",
                    createdAt=t.created_at,
                )
            )
            summary.depositTopups += amount
        elif ttype == "adjust" and amount > 0:
            sign_positive = (t.amount or 0) > 0
            entries.append(
                MoneyFlowEntry(
                    id=f"mf-d:{t.id}",
                    kind="in" if sign_positive else "move",
                    type="deposit_adjust",
                    date=t.date,
                    title=f"Корректировка депозита: {cname}",
                    amount=amount,
                    counterparty=cname,
                    note=t.description or "",
                    createdAt=t.created_at,
                )
            )
            if sign_positive:
                summary.depositTopups += amount
        # wash_deduction / month_return — внутренние движения баланса клиента,
        # деньги уже учтены при пополнении; в журнал не добавляем.

    # ── 6. Копилка: внутренние перемещения (расход уже учтён в Expense) ──
    piggy_move_types = {
        "material_withdrawal": "piggy_withdrawal",
        "other_withdrawal": "piggy_withdrawal",
        "adjust": "piggy_adjust",
        "manual_deposit": "piggy_manual_deposit",
        "material_repayment": "piggy_repayment",
        "debt_repayment": "piggy_debt_repayment",
        "deposit_return": "piggy_deposit_return",
    }
    piggy_txs = [
        t for t in _live_piggy_transactions(
            db, types=piggy_move_types, start=parsed_from, end=parsed_to
        ) if t.date and _in_range(t.date)
    ]
    for t in sorted(piggy_txs, key=lambda x: (x.date, _sort_dt(x.created_at)), reverse=True):
        mapped = piggy_move_types.get(t.transaction_type or "")
        if mapped is None:
            continue  # deposit_24percent — внутри распределения записей; expense — зеркало Expense
        titles = {
            "piggy_withdrawal": "Снятие из копилки",
            "piggy_adjust": "Корректировка копилки",
            "piggy_manual_deposit": "Внесение в копилку",
            "piggy_repayment": "Возврат материалов в копилку",
            "piggy_debt_repayment": "Возврат долга копилки человеку",
            "piggy_deposit_return": "Возврат депозитных моек в копилку",
        }
        is_debt_payment = t.transaction_type == "debt_repayment"
        amount = float(money(abs(t.amount or 0)))
        if is_debt_payment:
            summary.expensesTotal += amount
        entries.append(
            MoneyFlowEntry(
                id=f"mf-pb:{t.id}",
                kind="out" if is_debt_payment else "move",
                type=mapped,
                date=t.date,
                title=titles[mapped],
                amount=amount,
                piggyAdjustmentAmount=float(money(t.amount or 0)) if mapped == "piggy_adjust" else None,
                counterparty=t.resource_group or "",
                note=t.purpose or "",
                createdAt=t.created_at,
            )
        )

    # Итоги
    summary.otherIncome = float(money(summary.otherIncome))
    summary.depositTopups = float(money(summary.depositTopups))
    summary.totalIn = float(money(summary.bookingRevenue + summary.otherIncome + summary.depositTopups))
    summary.expensesTotal = float(money(summary.expensesTotal))
    summary.workerPayouts = float(money(summary.workerPayouts))
    summary.ownerPayouts = float(money(summary.ownerPayouts))
    summary.advances = float(money(summary.advances))
    summary.totalOut = float(money(
        summary.workerPayouts + summary.ownerPayouts + summary.advances + summary.expensesTotal
    ))
    summary.cashBalance = float(money(summary.totalIn - summary.totalOut))
    summary.entryCount = len(entries)

    # ── 7. Люди: кому сколько начислено и выплачено ──
    people: list[MoneyFlowPersonItem] = []

    worker_bookings = [
        b for b in bookings
        if any(link.worker_id in worker_ids for link in b.worker_links)
        or any(
            alink.worker_id in worker_ids
            for asvc in (b.additional_services or [])
            for alink in asvc.worker_links
        )
    ]
    # В итогах по сотрудникам используем те же границы, включая открытый период.
    all_worker_entries = [
        p for p in payroll_entries if not p.is_owner_distribution and p.worker_id in worker_ids
    ]
    # Старые кассовые проводки могут содержать копейки. Расчёт зарплаты
    # мастера ведётся в рублях, движение кассы сверяем по точной сумме.
    worker_paid: dict[str, Decimal] = {}
    for payment in all_worker_entries:
        if payment.kind in {"payout", "advance"}:
            worker_paid[payment.worker_id] = worker_paid.get(payment.worker_id, Decimal(0)) + abs(payment.amount)
    payroll_summaries = _worker_payroll_summaries_from_data(
        db,
        workers_list,
        worker_bookings,
        all_worker_entries,
        complaints_by_worker,
        shift_from=shift_from,
        shift_to=shift_to,
        period="custom" if shift_from and shift_to else "all",
        catalog=report.catalog,
    )
    for worker in workers_list:
        s = payroll_summaries.get(worker.id)
        if s is None:
            continue
        if (
            s.completedBookings <= 0
            and s.balance == 0
            and s.baseSalary <= 0
            and s.shiftPayTotal <= 0
            and s.bonusTotal <= 0
            and s.adjustmentTotal == 0
            and not worker_paid.get(worker.id)
        ):
            continue
        paid_amount = worker_paid.get(worker.id, Decimal(0))
        people.append(
            MoneyFlowPersonItem(
                personId=worker.id,
                personName=worker.name,
                role="worker",
                accrued=s.totalAccrued,
                paid=float(paid_amount),
                balance=float(s.balance + s.payoutTotal + s.advanceTotal - paid_amount),
            )
        )

    owner_totals: dict[str, dict] = {}
    for shares in report.shares.values():
        for share in shares:
            row = owner_totals.setdefault(
                share.owner_id, {"accrued": 0, "paid_shares": 0, "payouts": 0}
            )
            amt = float(share.amount or 0)
            # Начислено за период — все доли по записям периода (pending + paid),
            # иначе после выплаты начисление «исчезает» и баланс уходит в минус.
            row["accrued"] += amt
            if share.status == "paid":
                row["paid_shares"] += amt
    # Фактические выплаты владельцам за период (деньги ушли из кассы).
    # payroll_entries уже отфильтрованы по локальному дню выплаты выше,
    # поэтому владельцы видны в «Кому сколько выплатили» даже когда
    # выплата относится к старым записям вне периода.
    for p in payroll_entries:
        if p.kind != "payout":
            continue
        person = staff_by_id.get(p.worker_id)
        # Деактивированные владельцы — исторические выплаты: остаются в журнале
        # проводок, но в блоке «Кому сколько выплатили» не показываются.
        if not (p.is_owner_distribution and person and person.active):
            continue
        row = owner_totals.setdefault(
            p.worker_id, {"accrued": 0, "paid_shares": 0, "payouts": 0}
        )
        row["payouts"] += float(money(abs(p.amount or 0)))
    for owner_id, data in owner_totals.items():
        person = staff_by_id.get(owner_id)
        paid = float(data.get("payouts") or 0)
        # Фолбэк для старых данных без PayrollEntry: выплаченные доли тоже
        # считаются выплатой, чтобы не задваивать при наличии проводки — max.
        paid = float(money(max(paid, float(data.get("paid_shares") or 0))))
        accrued = float(money(data.get("accrued") or 0))
        people.append(
            MoneyFlowPersonItem(
                personId=owner_id,
                personName=person.name if person else "Владелец",
                role="owner",
                accrued=accrued,
                paid=paid,
                balance=float(money(accrued - paid)),
            )
        )

    people.sort(key=lambda p: (0 if p.role == "worker" else 1, -(abs(p.accrued) + abs(p.paid))))

    entries.sort(key=_date_sort_key, reverse=True)

    date_from_dmy = _parse_booking_date_param(date_from) if date_from else ""
    date_to_dmy = _parse_booking_date_param(date_to) if date_to else ""
    return MoneyFlowResponse(
        dateFrom=date_from_dmy,
        dateTo=date_to_dmy,
        summary=summary,
        people=people,
        entries=entries,
    )


@app.get("/api/owner/bookings/{booking_id}/money-split", response_model=BookingMoneySplitDetail)
def get_owner_booking_money_split(
    booking_id: str,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingMoneySplitDetail:
    _ensure_staff_role(session_data, {"owner"})
    booking = db.get(Booking, booking_id)
    if booking is None or booking.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return _booking_money_split_detail(db, booking)



@app.put("/api/owner/bookings/{booking_id}/money-split", response_model=BookingMoneySplitDetail)
def update_owner_booking_money_split(
    booking_id: str,
    payload: BookingMoneySplitUpdateRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> BookingMoneySplitDetail:
    _ensure_staff_role(session_data, {"owner"})
    _lock_money_record(db, Booking, booking_id)
    booking = db.get(Booking, booking_id)
    if booking is None or booking.deleted_at is not None:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    if booking.status not in ("completed", "confirmed"):
        raise HTTPException(status_code=400, detail="Нельзя менять распределение для незавершённой записи")
    # Вклад по счёту проводит расчёт депозита. До оплаты обычной записи
    # вклада тоже ещё нет. Не подтверждаем изменения, которые не будут записаны.
    if payload.piggyDeposit is not None and (booking.payment_type == "credit" or not booking.payment_settled):
        posted = db.scalar(select(func.sum(PiggyBankTransaction.amount)).where(
            PiggyBankTransaction.booking_id == booking_id,
            PiggyBankTransaction.transaction_type == "deposit_24percent",
            PiggyBankTransaction.deleted_at.is_(None),
        ))
        if money(posted) != payload.piggyDeposit:
            raise HTTPException(409, "Вклад в копилку фиксируется при оплате или расчёте депозита.")
    # Пре-валидация ДО любых мутаций: нельзя менять уже выплаченные доли владельцев.
    # Иначе исключение посреди изменений оставляло бы сессию в грязном состоянии,
    # и целостность держалась только на неявном rollback при закрытии сессии (AUDIT-14).
    shares = db.scalars(select(OwnerProfitShare).where(
        OwnerProfitShare.booking_id == booking.id,
        OwnerProfitShare.owner_id.in_(_active_owner_id_select()),
    ).with_for_update()).all()
    # Частичная выплата создаёт несколько строк одного владельца.
    # Словарь по owner_id терял paid-строку в зависимости от порядка SQL.
    requested = {row.ownerId: row.amount for row in payload.owners}
    if len(requested) != len(payload.owners):
        raise HTTPException(status_code=400, detail="Доля владельца указана дважды")
    # В кредитных заказах доли появляются при закрытии месяца или сверх лимита.
    # Ручная правка не должна создавать начисления до фактического расчёта.
    can_accrue = bool(shares) if booking.payment_type == "credit" else booking.payment_settled
    if any(requested.values()) and (booking.status != "completed" or not can_accrue):
        raise HTTPException(status_code=400, detail="Доли доступны после завершения и расчёта заказа")
    if any(s.owner_id in requested and s.status == "paid" for s in shares):
        raise HTTPException(status_code=400, detail="Нельзя изменить выплаченную долю владельца")

    for worker_update in payload.workers:
        link = db.get(BookingWorker, worker_update.linkId)
        if link is None or link.booking_id != booking.id:
            raise HTTPException(status_code=400, detail=f"Мастер не найден (linkId={worker_update.linkId})")
        link.override_earned = worker_update.overrideEarned

    overrides = dict(booking.money_split_overrides or {})
    if payload.materialsCost is not None:
        overrides["materialsCost"] = int(payload.materialsCost)
    else:
        overrides.pop("materialsCost", None)
    booking.money_split_overrides = overrides or None

    target_materials = int(payload.materialsCost) if payload.materialsCost is not None else _booking_materials_cost_actual(db, booking)
    # Сплит с учётом жалоб: авто-пересчёт депозита при сохранении должен
    # совпадать с расчётом на странице ЗП и деталями сплита.
    split = _booking_money_split(
        db, booking, _complaints_by_worker(_load_penalties(db)), validate_overrides=True
    )
    # P2-15: ручная правка не может распределить больше чека. Проверяем сумму
    # Все получатели плюс фактические вычеты по формуле данной услуги.
    check_total = max(0, int(booking.price or 0))
    masters_now = max(0, int(split.get("master_total") or 0))
    piggy_now = (
        max(0, int(payload.piggyDeposit))
        if payload.piggyDeposit is not None
        else max(0, int(split.get("piggy_deposit") or 0))
    )
    # Суммы пропущенных владельцев остаются на счёте, включая уже выплаченное.
    owners_now = sum(requested.values()) + sum(s.amount for s in shares if s.owner_id not in requested)
    reset_auto = not requested and payload.piggyDeposit is None
    if reset_auto:
        owners_now = split["owners_total"]
        # Сверх уже выплаченного нельзя заново распределить ту же сумму.
        paid: dict[str, Decimal] = {}
        for share in shares:
            if share.status == "paid":
                paid[share.owner_id] = paid.get(share.owner_id, Decimal(0)) + share.amount
        owners_now += sum(max(0, amount - split["owner_by_owner"].get(owner_id, 0))
                          for owner_id, amount in paid.items())
    outsource_now = _booking_outsource_total(booking)
    materials_now = allocated_materials(split)
    if masters_now + piggy_now + owners_now + outsource_now + materials_now > check_total:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Распределение превышает чек: мастера {masters_now} ₽ + "
                f"копилка {piggy_now} ₽ + владельцы {owners_now} ₽ + "
                f"материалы {materials_now} ₽ + аутсорс {outsource_now} ₽ > {check_total} ₽"
            ),
        )
    extras_total = sum(dep["amount"] for dep in split["asvc_piggy_deposits"])
    if piggy_now < extras_total:
        raise HTTPException(status_code=400, detail=f"Вклады допуслуг составляют {extras_total} ₽")
    sync_material_costs(db, booking, target_materials, manual=payload.materialsCost is not None)
    if booking.payment_settled and booking.payment_type != "credit":
        effective_split = {**split, "piggy_deposit": piggy_now}
        if payload.piggyDeposit is not None:
            effective_split["piggy_label"] = "Ручное распределение"
        _sync_service_deposits(db, booking, effective_split)
        if reset_auto:
            _reconcile_owner_shares_for_booking(db, booking)

    if payload.owners:
        existing_shares = {}
        for share in shares:
            if share.owner_id not in requested:
                continue
            if share.owner_id in existing_shares:
                # Несколько ожидающих строк заменяются одной введённой суммой.
                db.delete(share)
            else:
                existing_shares[share.owner_id] = share
        for owner_update in payload.owners:
            current_share = existing_shares.get(owner_update.ownerId)
            amount = requested[owner_update.ownerId]
            if current_share is not None:
                if amount > 0:
                    current_share.amount = amount
                else:
                    db.delete(current_share)
            elif amount > 0:
                owner = db.get(StaffUser, owner_update.ownerId)
                if owner is None or owner.role != "owner" or not owner.active:
                    raise HTTPException(status_code=400, detail="Владелец не найден")
                db.add(
                    OwnerProfitShare(
                        id=f"ops-{uuid4()}",
                        booking_id=booking.id,
                        owner_id=owner_update.ownerId,
                        amount=amount,
                        status="pending",
                        date=booking.date,
                        created_at=_now(),
                    )
                )

    # Распределение и его новая заморозка фиксируются одной транзакцией.
    check_posted_split(db, booking, split, outsource_now)
    _freeze_booking_split(db, booking)
    db.commit()
    db.refresh(booking)
    return _booking_money_split_detail(db, booking)



@app.post("/api/admin/maintenance/repair-owner-shares")
def repair_missing_owner_shares(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Одноразовый ремонт истории под строгий has_custom (идемпотентен).

    Чинит два остаточных расхождения без переписывания замороженных сумм:
    1. Завершённые оплаченные записи без долей владельцев, хотя живой сплит по
       текущим настройкам услуги требует персиста (general + ownerPercent,
       завершённые до строгого has_custom) — доли до-создаются.
    2. Старые снапшоты без owner-ключей — ключи дописываются из текущих
       настроек услуги, суммы не трогаем (заморозка истории сохраняется).
    Кредитные записи без settle-month не трогаем (доли появятся в settle).
    """
    _ensure_staff_role(session_data, {"admin", "owner"})
    complaints = _complaints_by_worker(_load_penalties(db))
    bookings = db.scalars(
        select(Booking)
        .options(
            joinedload(Booking.worker_links),
            joinedload(Booking.additional_services).joinedload(BookingAdditionalService.worker_links),
        )
        .where(Booking.deleted_at.is_(None), Booking.status == "completed")
        .order_by(Booking.id)
        .with_for_update(of=Booking, key_share=True)
    ).unique().all()
    repaired_shares = 0
    backfilled_snapshots = 0
    for booking in bookings:
        if (booking.payment_type or "") == "credit":
            continue
        if not booking.payment_settled:
            continue
        live = _booking_money_split(db, booking, complaints)
        if _should_persist_owner_shares(live) and int(live.get("owners_total") or 0) > 0:
            existing = db.scalar(
                select(OwnerProfitShare.id).where(OwnerProfitShare.booking_id == booking.id)
            )
            if existing is None:
                _process_owner_profit_share(db, booking)
                repaired_shares += 1
        snap = getattr(booking, "money_split_snapshot", None)
        if isinstance(snap, dict) and snap.get("v") == 1 and (
            "owner_pay_type" not in snap or "owner_split_enabled" not in snap
        ):
            svc = db.get(Service, booking.service_id) if booking.service_id else None
            owner_type = (svc.owner_pay_type if svc else "") or ""
            enabled = (svc.owner_split_enabled if svc else True) is not False
            patched = dict(snap)
            patched["owner_pay_type"] = owner_type
            patched["owner_split_enabled"] = enabled
            patched["has_custom"] = bool(snap.get("has_custom")) or bool(owner_type) or (enabled is False)
            booking.money_split_snapshot = patched
            backfilled_snapshots += 1
    log_action(
        db,
        action="maintenance.repair-owner-shares",
        session_data=session_data,
        detail=f"repaired_shares={repaired_shares} backfilled={backfilled_snapshots}",
    )
    db.commit()
    return {"repairedShares": repaired_shares, "backfilledSnapshots": backfilled_snapshots}


@app.post("/api/admin/maintenance/recalc-money")
def recalc_money_by_formulas(
    dryRun: bool = True,
    dateFrom: str | None = None,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> dict:
    """Пересчитать всю историю по текущим формулам услуг.

    По каждой завершённой оплаченной записи: вклады в копилки и pending-доли
    владельцев приводятся к живому сплиту, снапшот перезамораживается.
    Кредит — только если месяц уже закрыт (вклады/доли есть). Выплаченные
    доли и ЗП не трогаем: переплаты по формуле попадают в отчёт.
    dryRun=true — всё считается и откатывается, возвращается сводка.
    dateFrom=ДД.ММ.ГГГГ — только записи с этой даты: прошлое, выверенное
    корректировками копилки, не трогаем.
    """
    _ensure_staff_role(session_data, {"owner"})
    date_from = _parse_date(dateFrom.strip()) if dateFrom else None
    if dateFrom and date_from is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="dateFrom: формат ДД.ММ.ГГГГ",
        )
    invalid = []
    for svc in db.scalars(select(Service)).all():
        reason = formula_tail_error(
            piggy_pay_type=svc.piggy_pay_type,
            piggy_pay_value=svc.piggy_pay_value,
            owner_pay_type=svc.owner_pay_type,
            owner_pay_value=svc.owner_pay_value,
            owner_split_enabled=svc.owner_split_enabled,
        )
        if reason:
            invalid.append(f"«{svc.name}»: {reason}")
    if invalid:
        raise HTTPException(
            status_code=409,
            detail="Сначала исправьте формулы услуг:\n" + "\n".join(invalid),
        )

    def _piggy_by_group() -> dict[str, int]:
        totals: dict[str, int] = {}
        for txn in db.scalars(
            select(PiggyBankTransaction).where(
                PiggyBankTransaction.deleted_at.is_(None),
                PiggyBankTransaction.booking_id.is_not(None),
                PiggyBankTransaction.transaction_type == "deposit_24percent",
            )
        ).all():
            group = txn.resource_group or "general"
            totals[group] = totals.get(group, 0) + int(txn.amount or 0)
        return totals

    complaints = _complaints_by_worker(_load_penalties(db))
    inactive_owner_ids = _inactive_owner_ids(db)
    bookings = db.scalars(
        select(Booking)
        .options(
            joinedload(Booking.worker_links),
            joinedload(Booking.additional_services).joinedload(BookingAdditionalService.worker_links),
        )
        .where(Booking.deleted_at.is_(None), Booking.status == "completed")
        .order_by(Booking.id)
        .with_for_update(of=Booking, key_share=True)
    ).unique().all()

    piggy_before = _piggy_by_group()
    owners_before = 0
    owners_after = 0
    processed = 0
    paid_mismatches: list[dict] = []
    for booking in bookings:
        if not booking.payment_settled:
            continue
        if date_from is not None:
            booking_day = _parse_date((booking.date or "").strip())
            # Битая дата при фильтре по дате — не трогаем (как в карточке копилки).
            if booking_day is None or booking_day < date_from:
                continue
        if (booking.payment_type or "") == "credit":
            has_money = db.scalar(
                select(PiggyBankTransaction.id).where(
                    PiggyBankTransaction.booking_id == booking.id,
                    PiggyBankTransaction.transaction_type == "deposit_24percent",
                    PiggyBankTransaction.deleted_at.is_(None),
                ).limit(1)
            ) or db.scalar(
                select(OwnerProfitShare.id).where(OwnerProfitShare.booking_id == booking.id).limit(1)
            )
            if not has_money:
                continue
        _reconcile_piggy_for_booking(
            db, booking, include_credit=True, complaints_by_worker=complaints
        )
        result = _reconcile_owner_shares_for_booking(
            db, booking, complaints, inactive_owner_ids
        )
        owners_before += result["before"]
        owners_after += result["after"]
        if result["paid_mismatch"] > 0:
            paid_mismatches.append(
                {
                    "bookingId": booking.id,
                    "date": booking.date,
                    "service": booking.service,
                    "client": booking.client_name,
                    "overpaid": float(result["paid_mismatch"]),
                }
            )
        _freeze_booking_split(db, booking, complaints)
        processed += 1
    db.flush()
    piggy_after = _piggy_by_group()

    groups = sorted(set(piggy_before) | set(piggy_after))
    summary = {
        "dryRun": dryRun,
        "dateFrom": dateFrom,
        "bookings": processed,
        "piggy": [
            {
                "resourceGroup": g,
                "before": piggy_before.get(g, 0),
                "after": piggy_after.get(g, 0),
                "delta": piggy_after.get(g, 0) - piggy_before.get(g, 0),
            }
            for g in groups
        ],
        "owners": {
            "before": float(owners_before), "after": float(owners_after),
            "delta": float(owners_after - owners_before),
        },
        "paidMismatches": paid_mismatches,
    }
    if dryRun:
        db.rollback()
        return summary
    log_action(
        db,
        action="maintenance.recalc-money",
        session_data=session_data,
        detail=f"bookings={processed} owners_delta={owners_after - owners_before} dateFrom={dateFrom or ''}",
    )
    db.commit()
    return summary



# ── Salary detail (owner) ─────────────────────────────────────────────────



def _salary_date_range(period: str, ref: date | None = None, custom_from: str | None = None, custom_to: str | None = None) -> tuple[str, str]:

    """Возвращает (date_from, date_to) в формате DD.MM.YYYY."""

    ref = ref or _local_today()

    if period == "day":

        return ref.strftime("%d.%m.%Y"), ref.strftime("%d.%m.%Y")

    elif period == "week":

        saturday = ref - timedelta(days=(ref.weekday() - 5) % 7)

        friday = saturday + timedelta(days=6)

        return saturday.strftime("%d.%m.%Y"), friday.strftime("%d.%m.%Y")

    elif period == "month":

        first = ref.replace(day=1)

        if ref.month == 12:

            last = ref.replace(year=ref.year + 1, month=1, day=1) - timedelta(days=1)

        else:

            last = ref.replace(month=ref.month + 1, day=1) - timedelta(days=1)

        return first.strftime("%d.%m.%Y"), last.strftime("%d.%m.%Y")

    elif period == "custom":

        cf = custom_from or ref.strftime("%d.%m.%Y")

        ct = custom_to or ref.strftime("%d.%m.%Y")

        return cf, ct

    else:  # all

        return "01.01.2000", "31.12.2099"





FIXED_MASTER_SERVICE_NAME = "подготовка к полировке"

FIXED_MASTER_EARNED = 1200





def is_fixed_master_service(name: str | None) -> bool:

    return name is not None and name.strip().lower() == FIXED_MASTER_SERVICE_NAME


def _is_fixed_master_service_db(
    db: Session, service_id: str | None, service_name: str | None, *, catalog: SplitCatalog | None = None,
) -> bool:
    """Определяет, оплачивается ли услуга мастеру фиксированно.

    Привязка СТРОГО ПО НАЗВАНИЮ: услуга "подготовка к полировке" всегда фиксированная
    (независимо от флага в БД). Флаг is_fixed_master у услуги позволяет включить фикс
    для любой ДРУГОЙ услуги.
    """
    if is_fixed_master_service(service_name):
        return True
    svc = split_service(db, service_id, catalog)
    if svc is not None:
        return bool(svc.is_fixed_master)
    return False


def _resource_group_for_service(catalog: SplitCatalog, service_id: str) -> str:
    svc = catalog.services.get(service_id)
    return svc.resource_group if svc else "wash"



def _worker_period_bookings(
    db: Session, worker_id: str, start: str, end: str, *, segment: str = "all",
) -> list[Booking]:
    """Одна и та же выборка для карточки мастера, расчёта баланса и выплаты."""
    query = (
        select(Booking)
        .options(*booking_split_options())
        .where(
            Booking.deleted_at.is_(None), Booking.status == "completed",
            _assigned_to_workers([worker_id]),
            _booking_date_key().between(
                start[6:10] + start[3:5] + start[:2], end[6:10] + end[3:5] + end[:2]
            ),
        )
        .order_by(_booking_date_key().desc(), Booking.time.desc(), Booking.created_at.desc())
    )
    if segment != "all":
        # Как в _resource_group_for_service, удалённая из каталога услуга относится к мойке.
        query = query.outerjoin(Service, Service.id == Booking.service_id).where(
            func.coalesce(Service.resource_group, "wash") == segment
        )
    return list(db.scalars(query).unique())


def _salary_detail_bookings(
    db: Session, worker_id: str, start: str, end: str, segment: str,
) -> tuple[list[Booking], SplitCatalog, dict[str, list[Penalty]]]:
    bookings = _worker_period_bookings(db, worker_id, start, end, segment=segment)
    if not bookings:
        return [], SplitCatalog({}, {}), {}
    # При распределении процента важны жалобы на всех мастеров основной услуги.
    # В карточке не нужны профили и тексты жалоб.
    worker_ids = {link.worker_id for booking in bookings for link in booking.worker_links}
    complaints = _complaints_by_worker([
        penalty for batch in id_batches(worker_ids)
        for penalty in _load_penalties(db, worker_ids=set(batch), details=False)
    ])
    return bookings, load_split_catalog(db), complaints


def _worker_segment_earnings(
    db: Session,
    worker_id: str,
    *,
    date_from: str,
    date_to: str,
    complaints_by_worker: dict[str, list],
) -> dict[str, int]:
    """Заработок мастера по сегментам за период — строго из единого сплита.

    Используется, чтобы выплата с segment=all легла в ту копилку, где деньги
    реально заработаны, а не молча в wash. Возвращает {"wash": x, "detailing": y}.
    """
    completed = _worker_period_bookings(db, worker_id, date_from, date_to)
    catalog = load_split_catalog(db) if completed else SplitCatalog({}, {})
    earned: dict[str, int] = {"wash": 0, "detailing": 0}
    for b in completed:
        split = _booking_split_auto(db, b, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
        # Сплит уже содержит и override, и оплату доп-услуг (P2-14).
        amount = int(split["master_by_worker"].get(worker_id, 0))
        if amount <= 0:
            continue
        rg = _resource_group_for_service(catalog, b.service_id)
        if rg in earned:
            earned[rg] += amount
    return earned



def _salary_booking_rate(
    booking: Booking, worker: StaffUser, link: BookingWorker | None,
    complaints: list[Penalty],
) -> tuple[float, str]:
    if link is not None:
        return adjusted_booking_percent(
            link.percent, complaints, date_value=booking.date,
            time_value=booking.time, fallback=booking.created_at,
        ), link.pay_type
    # Для допов процент/фикс берутся из их назначения, как в _asvc_worker_payments.
    extra = next(
        (w for service in booking.additional_services for w in service.worker_links
         if w.worker_id == worker.id),
        None,
    )
    if extra is None:
        return worker.default_percent, "percent"
    return extra.percent, extra.pay_type


def _salary_booking_actual_service(
    b: Booking,
    worker_id: str,
    worker_link: BookingWorker | None,
) -> tuple[str, str | None]:
    """Возвращает (название, service_id) услуги, которую мастер реально выполнял.

    Если мастер не назначен на основную услугу записи, но назначен на
    дополнительные — показываем их (то, что он фактически делал), а не
    основную услугу. Иначе — основную услугу."""
    if worker_link is None:
        performed = [
            asvc
            for asvc in b.additional_services
            if any(asw.worker_id == worker_id for asw in asvc.worker_links)
        ]
        if performed:
            name = ", ".join(a.name for a in performed)
            service_id = next((a.service_id for a in performed if a.service_id), None)
            return name, service_id
    return b.service, b.service_id



def _recent_salary_payout(
    db: Session, *, worker_id: str, actor_id: str, amount: int,
    op_date: str, resource_group: str,
) -> PayrollEntry | None:
    """Без ключа запроса одинаковая сумма в другой день или из другой кассы — новая выплата."""
    return db.scalar(
        select(PayrollEntry)
        .join(Expense, Expense.id == PayrollEntry.expense_id)
        .where(
            _salary_entry_condition(),
            PayrollEntry.worker_id == worker_id,
            PayrollEntry.kind == "payout",
            PayrollEntry.amount == amount,
            PayrollEntry.actor_id == actor_id,
            PayrollEntry.created_at >= _now() - timedelta(seconds=60),
            Expense.date == op_date,
            Expense.resource_group == resource_group,
            Expense.deleted_at.is_(None),
        )
    )


def _salary_entry_condition():
    return and_(PayrollEntry.is_owner_distribution.is_(False), _cash_payroll_condition())


def _cash_payroll_condition():
    return and_(
        PayrollEntry.deleted_at.is_(None),
        PayrollEntry.kind != PIGGY_OWN_EXPENSE_KIND,
        ~select(PiggyBankTransaction.id).where(
            PiggyBankTransaction.expense_id == PayrollEntry.expense_id,
            PiggyBankTransaction.transaction_type == "debt_repayment",
        ).exists(),
    )


def _payroll_entry_period_condition(
    worker_condition: Any, date_from: str, date_to: str
) -> Any:
    """Условие выборки зарплатных операций за период (DD.MM.YYYY): операции с
    entry_date попадают в период по своей дате, остальные (legacy) — по дате создания."""
    date_from_key = date_from[6:10] + date_from[3:5] + date_from[0:2]
    date_to_key = date_to[6:10] + date_to[3:5] + date_to[0:2]
    entry_date_key = (
        func.substr(PayrollEntry.entry_date, 7, 4)
        .concat(func.substr(PayrollEntry.entry_date, 4, 2))
        .concat(func.substr(PayrollEntry.entry_date, 1, 2))
    )
    return and_(
        worker_condition,
        _salary_entry_condition(),
        or_(
            and_(
                PayrollEntry.entry_date.is_not(None),
                entry_date_key >= date_from_key,
                entry_date_key <= date_to_key,
            ),
            and_(
                PayrollEntry.entry_date.is_(None),
                PayrollEntry.created_at >= _local_day_bounds(date_from)[0],
                PayrollEntry.created_at <= _local_day_bounds(date_to)[1].replace(microsecond=999999),
            ),
        ),
    )





def _payroll_entry_segments(db: Session, entries: list[PayrollEntry]) -> dict[str, str]:
    """Берём фактический сегмент связанного расхода/дохода. Общие операции — мойка."""
    expense_ids = {entry.expense_id for entry in entries if entry.expense_id}
    income_ids = {entry.income_id for entry in entries if entry.income_id}
    detailing_expenses = set(db.scalars(
        select(Expense.id).where(Expense.id.in_(expense_ids), Expense.resource_group == "detailing")
    )) if expense_ids else set()
    detailing_incomes = set(db.scalars(
        select(Income.id).where(Income.id.in_(income_ids), Income.resource_group == "detailing")
    )) if income_ids else set()
    return {
        entry.id: (
            "detailing"
            if entry.expense_id in detailing_expenses or entry.income_id in detailing_incomes
            else "wash"
        )
        for entry in entries
    }


def _filter_payroll_entries_for_segment(
    db: Session, entries: list[PayrollEntry], segment: str
) -> list[PayrollEntry]:
    """Операции ЗП, относящиеся к сегменту. all = wash + detailing без пересечений."""
    if segment not in ("wash", "detailing"):
        return list(entries)
    seg = _payroll_entry_segments(db, entries)
    return [e for e in entries if seg.get(e.id) == segment]


def _salary_detail_entries(
    db: Session, worker_id: str, start: str, end: str, segment: str,
) -> tuple[list[PayrollEntry], dict[str, str]]:
    query = (
        select(PayrollEntry, StaffUser.name)
        .outerjoin(StaffUser, StaffUser.id == PayrollEntry.actor_id)
        .where(_payroll_entry_period_condition(PayrollEntry.worker_id == worker_id, start, end))
        .order_by(PayrollEntry.created_at.desc())
    )
    if segment != "all":
        # Та же классификация, что в _payroll_entry_segments: связь хотя бы с одной
        # операцией детейлинга относит проводку к нему. Остальные — общие (мойка).
        detailing = or_(
            select(Expense.id).where(
                Expense.id == PayrollEntry.expense_id, Expense.id != "",
                Expense.resource_group == "detailing",
            ).exists(),
            select(Income.id).where(
                Income.id == PayrollEntry.income_id, Income.id != "",
                Income.resource_group == "detailing",
            ).exists(),
        )
        query = query.where(detailing if segment == "detailing" else ~detailing)
    entries = []
    actors = {}
    for entry, name in db.execute(query):
        entries.append(entry)
        if name is not None:
            actors[entry.actor_id] = name
    return entries, actors


def _worker_period_balance(
    db: Session,
    worker: StaffUser,
    *,
    date_from: str,
    date_to: str,
    period: str,
    segment: str,
    complaints_by_worker: dict[str, list[Penalty]],
) -> int:
    """Баланс мастера за период — ровно как на странице ЗП: заработанное по записям
    периода (сплит) + оклад (пропорция периоду) + смены + премии/корректировки −
    авансы − удержания − выплаты."""
    completed_bookings = _worker_period_bookings(db, worker.id, date_from, date_to, segment=segment)
    catalog = load_split_catalog(db) if completed_bookings else SplitCatalog({}, {})

    total_earned = 0
    for b in completed_bookings:
        rg = _resource_group_for_service(catalog, b.service_id)
        if segment != "all" and rg != segment:
            continue
        split = _booking_split_auto(db, b, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
        # Ровно как в salary-detail: сплит включает и ручную сумму, и доп-услуги.
        total_earned += split["master_by_worker"].get(worker.id, 0)

    entries = db.scalars(
        select(PayrollEntry).where(
            _payroll_entry_period_condition(
                PayrollEntry.worker_id == worker.id, date_from, date_to
            )
        )
    ).all()
    entries = _filter_payroll_entries_for_segment(db, list(entries), segment)

    d_from = parse_dmy(date_from)
    d_to = _local_today() if period == "all" else parse_dmy(date_to)
    inspections = _admin_shift_inspections_state(db)
    shift_count, _ = _compute_shift_attendance(inspections, worker.id, d_from, d_to)
    shift_pay_total = shift_count * (getattr(worker, "salary_per_shift", 0) or 0)
    # Оклад и смены — общие начисления, относятся к мойке.
    if segment == "detailing":
        shift_pay_total = 0

    # Старые операции могли содержать копейки. Как в ведомости и в карточке,
    # округляем каждую строку по правилам ЗП, не усекаем итоговый баланс.
    bonus_total = sum(money_int(e.amount) for e in entries if e.kind == "bonus")
    advance_total = sum(money_int(e.amount) for e in entries if e.kind == "advance")
    deduction_total = sum(money_int(e.amount) for e in entries if e.kind in ("deduction", "fine"))
    payout_total = sum(money_int(e.amount) for e in entries if e.kind == "payout")
    adjustment_total = sum(money_int(e.amount) for e in entries if e.kind == "adjustment")

    # Оклад пропорционален периоду — как на странице ЗП
    # (salary_base_for_period), а не полный месячный.
    period_base_salary = money_int(
        salary_base_for_period(
            worker.salary_base, d_from, d_to, period=period, today=_local_today()
        )
    )
    if segment == "detailing":
        period_base_salary = 0

    return int(
        total_earned
        + period_base_salary
        + shift_pay_total
        + bonus_total
        + max(adjustment_total, 0)
        - advance_total
        - deduction_total
        - payout_total
        - max(-adjustment_total, 0)
    )


@app.get(

    "/api/owner/workers/{worker_id}/salary-detail",

    response_model=SalaryDetailResponse,

)

def owner_worker_salary_detail(

    worker_id: str,

    period: str = "month",

    segment: str = "all",

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> SalaryDetailResponse:

    _ensure_staff_role(session_data, {"owner"})



    if segment not in ("all", "wash", "detailing"):
        raise HTTPException(status_code=400, detail="Invalid segment")
    df, dt = _validated_salary_period(period, date_from, date_to)
    range_from, range_to = parse_dmy(df), parse_dmy(dt)

    worker = db.get(StaffUser, worker_id)

    if worker is None:

        raise HTTPException(status_code=404, detail="Мастер не найден")



    completed_bookings, catalog, complaints_by_worker = _salary_detail_bookings(
        db, worker_id, df, dt, segment,
    )

    worker_complaints = complaints_by_worker.get(worker_id, [])



    # ── Build booking items ──

    booking_items: list[SalaryBookingItem] = []

    shift_dates: set[str] = set()

    total_earned = 0

    for b in completed_bookings:

        worker_link = next(
            (link for link in b.worker_links if link.worker_id == worker_id),
            None,
        )

        percent, pay_type = _salary_booking_rate(b, worker, worker_link, worker_complaints)

        rg = _resource_group_for_service(catalog, b.service_id)

        if segment != "all" and rg != segment:

            continue

        # Main + additional services contribution (единая модель распределения)

        split = _booking_split_auto(db, b, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)

        # Сплит уже включает ручную сумму и оплату доп-услуг (P2-14).

        earned = split["master_by_worker"].get(worker_id, 0)
        extra_earned = (
            _salary_additional_earnings(b, split).get(worker_id, 0)
            if worker_link is not None else earned
        )

        total_earned += earned

        shift_dates.add(b.date)

        actual_service, actual_service_id = _salary_booking_actual_service(
            b, worker_id, worker_link
        )

        booking_items.append(

            SalaryBookingItem(

                id=b.id,

                date=b.date,

                time=b.time,

                service=actual_service,

                serviceId=actual_service_id,

                box=b.box,

                price=b.price,

                earned=earned,
                mainEarned=earned - extra_earned,
                asvcEarned=extra_earned,

                percent=percent,

                overrideEarned=worker_link.override_earned if worker_link else None,

                linkId=worker_link.id if worker_link else None,

                payType=pay_type,

                resourceGroup=rg,

                car=b.car,

                plate=b.plate,

                clientName=b.client_name,

                clientPhone=b.client_phone,

                paymentType=b.payment_type,

                paymentSettled=b.payment_settled,

                notes=b.notes,

                additionalServices=[

                    BookingAdditionalServiceItem(

                        name=asvc.name,

                        price=asvc.price,

                        priceMode=asvc.price_mode,

                        duration=asvc.duration,

                        isOutsource=asvc.is_outsource,

                        outsourceAmount=asvc.outsource_amount,

                    )

                    for asvc in b.additional_services

                ],

            )

        )

    # ── Payroll entries within date range ──

    all_entries, actors = _salary_detail_entries(db, worker_id, df, dt, segment)

    payout_entries = [e for e in all_entries if e.kind == "payout"]

    payout_items = [

        SalaryPayoutItem(

            id=e.id,

            amount=money_int(e.amount),

            note=e.note,

            createdAt=e.created_at,

            createdBy=actors.get(e.actor_id, "Сотрудник"),

        )

        for e in payout_entries

    ]

    total_paid = sum(item.amount for item in payout_items)



    entry_payloads = [

        _payroll_entry_payload(e, actors.get(e.actor_id, "Сотрудник"))

        for e in all_entries

    ]



    # ── Shift count ──

    salary_per_shift = getattr(worker, "salary_per_shift", 0) or 0

    inspections = _admin_shift_inspections_state(db)
    shift_count, attendance_dates = _compute_shift_attendance(
        inspections, worker.id, range_from, _local_today() if period == "all" else range_to
    )

    # ── Full balance: earned + base + shifts + bonuses − advances − deductions − payouts ──

    bonus_total = sum(e.amount for e in entry_payloads if e.kind == "bonus")

    advance_total = sum(e.amount for e in entry_payloads if e.kind == "advance")

    deduction_total = sum(e.amount for e in entry_payloads if e.kind in ("deduction", "fine"))

    adjustment_total = sum(e.amount for e in entry_payloads if e.kind == "adjustment")

    # Оклад и смены — общие начисления, относятся к мойке. salary_per_shift
    # обнуляем и в ответе: фронт считает «За смены» как shiftCount × salaryPerShift.
    if segment == "detailing":
        salary_per_shift = 0
    shift_pay_total = shift_count * salary_per_shift
    period_base_salary = money_int(
        salary_base_for_period(
            worker.salary_base, range_from, range_to, period=period,
            today=_local_today(),
        )
    )
    if segment == "detailing":
        period_base_salary = 0

    balance_to_pay = int(
        total_earned
        + period_base_salary
        + shift_pay_total
        + bonus_total
        + max(adjustment_total, 0)
        - advance_total
        - deduction_total
        - total_paid
        - max(-adjustment_total, 0)
    )



    piggy_debt = _piggy_debts(db, worker.id).get(worker.id)
    return SalaryDetailResponse(

        workerId=worker.id,

        workerName=worker.name,

        salaryBase=period_base_salary,

        salaryPerShift=salary_per_shift,

        defaultPercent=worker.default_percent,

        active=worker.active,

        totalEarned=total_earned,
        totalMainEarned=sum(item.mainEarned for item in booking_items),
        totalAsvcEarned=sum(item.asvcEarned for item in booking_items),

        totalPaid=total_paid,

        balanceToPay=balance_to_pay,

        piggyDebt=float(max(Decimal(0), piggy_debt.total) if piggy_debt else 0),

        completedBookingsCount=len(booking_items),

        shiftCount=shift_count,

        shiftDates=attendance_dates,

        bookings=booking_items,

        payouts=payout_items,

        entries=entry_payloads,

    )





@app.get(

    "/api/worker/salary-detail",

    response_model=SalaryDetailResponse,

)

def worker_my_salary_detail(

    period: str = "month",

    segment: str = "all",

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> SalaryDetailResponse:

    _ensure_staff_role(session_data, {"worker"})

    worker_id = session_data["actorId"]



    if segment not in ("all", "wash", "detailing"):
        raise HTTPException(status_code=400, detail="Invalid segment")
    df, dt = _validated_salary_period(period, date_from, date_to)
    range_from, range_to = parse_dmy(df), parse_dmy(dt)

    worker = db.get(StaffUser, worker_id)

    if worker is None:

        raise HTTPException(status_code=404, detail="Мастер не найден")



    completed_bookings, catalog, complaints_by_worker = _salary_detail_bookings(
        db, worker_id, df, dt, segment,
    )

    worker_complaints = complaints_by_worker.get(worker_id, [])



    booking_items: list[SalaryBookingItem] = []

    shift_dates: set[str] = set()

    total_earned = 0

    for b in completed_bookings:

        worker_link = next(
            (link for link in b.worker_links if link.worker_id == worker_id),
            None,
        )

        percent, pay_type = _salary_booking_rate(b, worker, worker_link, worker_complaints)

        rg = _resource_group_for_service(catalog, b.service_id)

        if segment != "all" and rg != segment:

            continue

        # Main + additional services contribution (единая модель распределения)

        split = _booking_split_auto(db, b, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)

        # Сплит уже включает ручную сумму и оплату доп-услуг (P2-14).

        earned = split["master_by_worker"].get(worker_id, 0)
        extra_earned = (
            _salary_additional_earnings(b, split).get(worker_id, 0)
            if worker_link is not None else earned
        )

        total_earned += earned

        shift_dates.add(b.date)

        actual_service, actual_service_id = _salary_booking_actual_service(
            b, worker_id, worker_link
        )

        booking_items.append(

            SalaryBookingItem(

                id=b.id,

                date=b.date,

                time=b.time,

                service=actual_service,

                serviceId=actual_service_id,

                box=b.box,

                price=b.price,

                earned=earned,
                mainEarned=earned - extra_earned,
                asvcEarned=extra_earned,

                percent=percent,

                overrideEarned=worker_link.override_earned if worker_link else None,

                linkId=worker_link.id if worker_link else None,

                payType=pay_type,

                resourceGroup=rg,

                car=b.car,

                plate=b.plate,

                clientName=b.client_name,

                paymentType=b.payment_type,

                paymentSettled=b.payment_settled,

            )

        )

    all_entries, actors = _salary_detail_entries(db, worker_id, df, dt, segment)

    payout_entries = [e for e in all_entries if e.kind == "payout"]

    payout_items = [

        SalaryPayoutItem(

            id=e.id,

            amount=money_int(e.amount),

            note=e.note,

            createdAt=e.created_at,

            createdBy=actors.get(e.actor_id, "Сотрудник"),

        )

        for e in payout_entries

    ]

    total_paid = sum(item.amount for item in payout_items)



    entry_payloads = [

        _payroll_entry_payload(e, actors.get(e.actor_id, "Сотрудник"))

        for e in all_entries

    ]



    salary_per_shift = getattr(worker, "salary_per_shift", 0) or 0

    inspections = _admin_shift_inspections_state(db)
    shift_count, attendance_dates = _compute_shift_attendance(
        inspections, worker.id, range_from, _local_today() if period == "all" else range_to
    )

    # ── Full balance: earned + base + shifts + bonuses − advances − deductions − payouts ──

    bonus_total = sum(e.amount for e in entry_payloads if e.kind == "bonus")

    advance_total = sum(e.amount for e in entry_payloads if e.kind == "advance")

    deduction_total = sum(e.amount for e in entry_payloads if e.kind in ("deduction", "fine"))

    adjustment_total = sum(e.amount for e in entry_payloads if e.kind == "adjustment")

    # Оклад и смены — общие начисления, относятся к мойке. salary_per_shift
    # обнуляем и в ответе: фронт считает «За смены» как shiftCount × salaryPerShift.
    if segment == "detailing":
        salary_per_shift = 0
    shift_pay_total = shift_count * salary_per_shift
    period_base_salary = money_int(
        salary_base_for_period(
            worker.salary_base, range_from, range_to, period=period,
            today=_local_today(),
        )
    )
    if segment == "detailing":
        period_base_salary = 0

    balance_to_pay = int(
        total_earned
        + period_base_salary
        + shift_pay_total
        + bonus_total
        + max(adjustment_total, 0)
        - advance_total
        - deduction_total
        - total_paid
        - max(-adjustment_total, 0)
    )



    piggy_debt = _piggy_debts(db, worker.id).get(worker.id)
    return SalaryDetailResponse(

        workerId=worker.id,

        workerName=worker.name,

        salaryBase=period_base_salary,

        salaryPerShift=salary_per_shift,

        defaultPercent=worker.default_percent,

        active=worker.active,

        totalEarned=total_earned,
        totalMainEarned=sum(item.mainEarned for item in booking_items),
        totalAsvcEarned=sum(item.asvcEarned for item in booking_items),

        totalPaid=total_paid,

        balanceToPay=balance_to_pay,

        piggyDebt=float(max(Decimal(0), piggy_debt.total) if piggy_debt else 0),

        completedBookingsCount=len(booking_items),

        shiftCount=shift_count,

        shiftDates=attendance_dates,

        bookings=booking_items,

        payouts=payout_items,

        entries=entry_payloads,

    )





@app.post(

    "/api/owner/workers/{worker_id}/pay-salary",

    response_model=PaySalaryResponse,

)

def owner_worker_pay_salary(

    worker_id: str,

    payload: PaySalaryRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PaySalaryResponse:

    _ensure_staff_role(session_data, {"owner"})



    worker = db.get(StaffUser, worker_id)

    if worker is None or (worker.role != "worker" and not _is_owner_master(worker)):

        raise HTTPException(status_code=404, detail="Мастер не найден")

    date_from, date_to = _validated_salary_period(
        payload.period, payload.dateFrom, payload.dateTo
    )
    _lock_money_record(db, StaffUser, worker.id)

    def _replay_response(existing: PayrollEntry) -> PaySalaryResponse:
        all_penalties = _load_penalties(db)
        replay_balance = _worker_period_balance(
            db,
            worker,
            date_from=date_from,
            date_to=date_to,
            period=payload.period,
            segment=payload.segment,
            complaints_by_worker=_complaints_by_worker(all_penalties),
        )
        return PaySalaryResponse(
            message="Выплата уже проведена ранее",
            payoutId=existing.id,
            newBalance=replay_balance,
            expenseId=existing.expense_id or "",
        )

    if payload.clientRequestId:
        existing_entry = db.scalar(
            select(PayrollEntry).where(
                PayrollEntry.request_key == payload.clientRequestId,
                PayrollEntry.worker_id == worker.id,
                PayrollEntry.kind == "payout",
                _salary_entry_condition(),
            )
        )
        if existing_entry is not None:
            return _replay_response(existing_entry)



    # Строгая копилка выплаты: явный wash/detailing — как выбрано; all — туда,
    # где деньги реально заработаны за период (раньше detailing-заработок молча
    # падал в wash-бюджет). Ноль в обоих сегментах (выплата только оклада/смен)
    # — wash для совместимости. Заработок в обоих — 400: нужны две выплаты,
    # иначе один расход неизбежно припишет чужой сегмент.
    if payload.segment == "detailing":
        resource_group = "detailing"
    elif payload.segment == "wash":
        resource_group = "wash"
    else:
        _seg_earned = _worker_segment_earnings(
            db,
            worker.id,
            date_from=date_from,
            date_to=date_to,
            complaints_by_worker=_complaints_by_worker(_load_penalties(db)),
        )
        _wash_e = int(_seg_earned.get("wash") or 0)
        _det_e = int(_seg_earned.get("detailing") or 0)
        if _wash_e > 0 and _det_e > 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    "Выплата за весь период: мастер заработал и на мойке "
                    f"({_wash_e} ₽), и на детейлинге ({_det_e} ₽). "
                    "Проведите две выплаты отдельно по сегментам, иначе расход "
                    "припишется чужой копилке."
                ),
            )
        resource_group = "detailing" if _det_e > 0 else "wash"



    amount = payload.amount

    # Произвольный период привязан к его концу, остальные — к дню выплаты.
    op_date = date_to if payload.period == "custom" else _local_today().strftime("%d.%m.%Y")
    payout_date = None if payload.period == "all" else op_date
    if not payload.clientRequestId:
        duplicate = _recent_salary_payout(
            db, worker_id=worker.id, actor_id=session_data["actorId"], amount=amount,
            op_date=op_date, resource_group=resource_group,
        )
        if duplicate is not None:
            return _replay_response(duplicate)

    # 1. Create PayrollEntry

    entry = PayrollEntry(

        id=f"pay-{uuid4()}",

        worker_id=worker.id,

        actor_id=session_data["actorId"],

        actor_role=session_data["role"],

        kind="payout",

        amount=amount,

        note=payload.note.strip() or f"Выплата зарплаты ({payload.period})",

        entry_date=payout_date,

        request_key=payload.clientRequestId,

        created_at=_now(),

    )

    db.add(entry)



    # 2. Create Expense (auto-deduct from budget)


    expense = Expense(

        id=f"exp-{uuid4()}",

        title=f"Зарплата: {worker.name}",

        amount=amount,

        category="Зарплата",

        date=op_date,

        note=payload.note.strip() or f"Выплата зарплаты ({payload.period})",

        resource_group=resource_group,

        created_at=_now(),

    )

    db.add(expense)

    entry.expense_id = expense.id

    worker.updated_at = _now()

    try:

        db.commit()

    except IntegrityError:

        # Гонка: два параллельных запроса с одним clientRequestId.
        # Уникальный индекс не дал создать дубликат — возвращаем результат
        # первой (уже закоммиченной) выплаты.
        db.rollback()
        if payload.clientRequestId:
            winner = db.scalar(
                select(PayrollEntry).where(
                    PayrollEntry.request_key == payload.clientRequestId,
                    PayrollEntry.worker_id == worker.id,
                    PayrollEntry.kind == "payout",
                    _salary_entry_condition(),
                )
            )
            if winner is not None:
                return _replay_response(winner)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Повторная выплата с тем же ключом уже существует",
        )

    db.refresh(worker)

    # Уведомление — только после успешного коммита: при гонке проигравший
    # запрос уходит в replay и воркеру не приходит лишнее сообщение.
    _notify_worker_about_payroll_entry(
        db,
        worker,
        actor_role=session_data["role"],
        actor_id=session_data["actorId"],
        kind="payout",
        amount=amount,
        note=payload.note.strip() or f"Выплата зарплаты ({payload.period})",
    )



    # Recalculate balance за тот же период, что показывает экран ЗП
    all_penalties = _load_penalties(db)
    complaints_by_worker = _complaints_by_worker(all_penalties)
    new_balance = _worker_period_balance(
        db,
        worker,
        date_from=date_from,
        date_to=date_to,
        period=payload.period,
        segment=payload.segment,
        complaints_by_worker=complaints_by_worker,
    )

    return PaySalaryResponse(

        message="Выплата проведена",

        payoutId=entry.id,

        newBalance=new_balance,

        expenseId=expense.id,

    )





# ---------------------------------------------------------------------------

# Owner Profit Share Endpoints

# ---------------------------------------------------------------------------





def _owner_salary_period(
    period: str, date_from: str | None, date_to: str | None,
) -> tuple[date | None, date | None]:
    if period != "all":
        start, end = _validated_salary_period(period, date_from, date_to)
        return parse_dmy(start), parse_dmy(end)
    # Архив передаёт period=all вместе с явными границами.
    try:
        lower = parse_date_param(date_from) if date_from else None
        upper = parse_date_param(date_to) if date_to else None
        if lower and upper:
            validate_range(lower, upper)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return lower, upper


@app.get("/api/owner/owners/salary-detail", response_model=OwnerSalaryDetailResponse)

def owner_salary_detail(

    period: str = "month",

    date_from: str | None = None,

    date_to: str | None = None,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> OwnerSalaryDetailResponse:

    # P2-17: детализация доходов владельцев — только владельцу.
    _ensure_staff_role(session_data, {"owner"})

    owners = db.scalars(

        select(StaffUser)

        .where(StaffUser.role == "owner", StaffUser.active.is_(True))

        .order_by(StaffUser.name)

    ).all()



    # Зарплата владельца, архив и история привязаны к дате заказа. Дата
    # реального движения денег учитывается отдельно в журнале выплат.
    parsed_from, parsed_to = _owner_salary_period(period, date_from, date_to)
    shares_query = (
        select(OwnerProfitShare, Booking)
        .outerjoin(Booking, Booking.id == OwnerProfitShare.booking_id)
        .options(
            load_only(Booking.service, Booking.client_name, Booking.client_phone, Booking.price,
                      Booking.time, Booking.car, Booking.plate),
            selectinload(Booking.worker_links).load_only(BookingWorker.worker_name),
        )
        .where(
            OwnerProfitShare.owner_id.in_(_active_owner_id_select()),
            or_(OwnerProfitShare.booking_id.is_(None),
                and_(Booking.status == "completed", Booking.deleted_at.is_(None))),
        )
        .order_by(OwnerProfitShare.created_at.desc())
    )
    period_shares = db.execute(in_period(shares_query, OwnerProfitShare.date, parsed_from, parsed_to))

    total_accrued = 0

    total_paid = 0

    owner_data: dict[str, dict] = {}



    for o in owners:

        owner_data[o.id] = {"shares": [], "total_accrued": 0, "total_paid": 0}



    for share, booking_obj in period_shares:
        if (parsed_from or parsed_to) and not _stored_date_in_range(
            share.date, parsed_from or date.min, parsed_to or date.max
        ):

            continue

        if share.owner_id not in owner_data:

            continue

        service = booking_obj.service if booking_obj else ""

        client_name = booking_obj.client_name if booking_obj else ""

        client_phone = booking_obj.client_phone if booking_obj else ""

        price = booking_obj.price if booking_obj else 0

        time_val = booking_obj.time if booking_obj else ""

        car = booking_obj.car if booking_obj and booking_obj.car else ""

        plate = booking_obj.plate if booking_obj and booking_obj.plate else ""

        worker_name = ", ".join(wl.worker_name for wl in booking_obj.worker_links) if booking_obj else ""



        item = OwnerProfitShareItem(

            id=share.id,
            payoutId=share.payout_entry_id,
            paidAt=share.paid_at,
            bookingId=share.booking_id,

            service=service,

            clientName=client_name,

            clientPhone=client_phone,

            date=share.date,

            time=time_val,

            price=price,

            amount=share.amount,

            status=share.status,

            createdAt=share.created_at,

            workerName=worker_name,

            car=car,

            plate=plate,

        )

        owner_data[share.owner_id]["shares"].append(item)

        # При выплате доля меняет статус, но остаётся частью начисления.
        owner_data[share.owner_id]["total_accrued"] += share.amount
        total_accrued += share.amount
        if share.status == "paid":
            owner_data[share.owner_id]["total_paid"] += share.amount
            total_paid += share.amount

    summaries = []

    for owner in owners:

        d = owner_data[owner.id]

        summaries.append(

            OwnerProfitShareSummary(

                ownerId=owner.id,

                ownerName=owner.name,

                totalAccrued=d["total_accrued"],

                totalPaid=d["total_paid"],

                balanceToPay=d["total_accrued"] - d["total_paid"],

                worksAsMaster=_is_owner_master(owner),

                shares=d["shares"],

            )

        )



    total_balance = total_accrued - total_paid

    return OwnerSalaryDetailResponse(

        owners=summaries,

        totalAccrued=total_accrued,

        totalPaid=total_paid,

        totalBalanceToPay=total_balance,

    )





@app.patch("/api/owner/owners/{owner_id}/master-role", response_model=WorkerPayload)
def set_owner_master_role(
    owner_id: str,
    payload: OwnerMasterRoleRequest,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> WorkerPayload:
    """Тумблер «Работает как мастер» для владельца.

    Вкл → extra_roles=["worker"]: владелец попадает в списки мастеров,
    ведомость и выплату ЗП как мастеру. Выкл → extra_roles=[].
    Только для роли owner; пассивный доход владельца не затрагивается.
    """
    _ensure_staff_role(session_data, {"owner"})

    owner = db.get(StaffUser, owner_id)

    if owner is None or owner.role != "owner":
        raise HTTPException(status_code=404, detail="Владелец не найден")

    owner.extra_roles = ["worker"] if payload.worksAsMaster else []
    owner.updated_at = _now()
    db.commit()
    db.refresh(owner)
    return _worker_payload(owner)


@app.post("/api/owner/owners/pay-salary", response_model=PayOwnerSalaryResponse)

def owner_pay_salary(

    payload: PayOwnerSalaryRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> PayOwnerSalaryResponse:

    # P2-17: выплаты долей владельцев проводит только владелец.
    _ensure_staff_role(session_data, {"owner"})



    lower, upper = _owner_salary_period(payload.period, payload.dateFrom, payload.dateTo)
    # В SQLite SELECT FOR UPDATE игнорируется. Берём блокировку записи до
    # чтения остатка, иначе два запроса могут выплатить одни и те же доли.
    _lock_money_record(db, StaffUser, payload.ownerId, allow_references=True)
    owner = db.get(StaffUser, payload.ownerId)
    if owner is None or owner.role != "owner" or not owner.active:
        raise HTTPException(status_code=404, detail="Владелец не найден")

    def _pending_shares() -> list[OwnerProfitShare]:
        return [
            share for share in lock_payable_shares(db, payload.ownerId)
            if (lower is None and upper is None)
            or _stored_date_in_range(share.date, lower or date.min, upper or date.max)
        ]

    def _replay() -> PayOwnerSalaryResponse | None:
        if not payload.clientRequestId:
            return None
        existing = db.scalar(
            select(PayrollEntry).where(
                PayrollEntry.request_key == payload.clientRequestId,
                PayrollEntry.worker_id == payload.ownerId,
                PayrollEntry.kind == "payout",
                PayrollEntry.is_owner_distribution.is_(True),
                PayrollEntry.deleted_at.is_(None),
            )
        )
        if existing is None:
            return None
        if existing.amount != payload.amount or existing.actor_id != session_data["actorId"]:
            raise HTTPException(409, "Номер операции уже использован для другой выплаты.")
        return PayOwnerSalaryResponse(
            message="Выплата уже проведена ранее",
            payoutId=existing.id,
            expenseId=existing.expense_id or "",
            newBalance=float(sum(share.amount for share in _pending_shares())),
        )

    replay = _replay()
    if replay is not None:
        return replay

    amount = payload.amount
    pending_shares = _pending_shares()
    pending_total = sum(share.amount for share in pending_shares)
    if amount > pending_total:

        raise HTTPException(

            status_code=400,

            detail=f"Нельзя выплатить больше, чем накоплено. Доступно: {pending_total} ₽",

        )



    paid_parts: list[OwnerProfitShare] = []
    paid_at_dt = _now()

    to_pay = amount

    for share in pending_shares:

        if to_pay <= 0:

            break

        paid_parts.append(share)
        if share.amount <= to_pay:

            share.status = "paid"

            share.paid_at = paid_at_dt

            to_pay -= share.amount

        else:

            remaining = share.amount - to_pay

            share.amount = to_pay

            share.status = "paid"

            share.paid_at = paid_at_dt

            db.add(

                OwnerProfitShare(

                    id=f"ops-{uuid4()}",

                    booking_id=share.booking_id,

                    owner_id=share.owner_id,

                    amount=remaining,

                    status="pending",

                    date=share.date,

                    # Остаток доли остаётся в периоде исходной записи,
                    # а не переезжает в период выплаты
                    created_at=share.created_at,

                )

            )

            to_pay = Decimal(0)



    # Create PayrollEntry
    # entry_date = локальный день выплаты: выплата видна в движении денег
    # за день проведения (как у мастеров), а не по UTC-дате created_at.
    today_str = _local_today().strftime("%d.%m.%Y")

    entry = PayrollEntry(

        id=f"pay-{uuid4()}",

        worker_id=owner.id,

        actor_id=session_data["actorId"],

        actor_role=session_data["role"],

        kind="payout",
        is_owner_distribution=True,

        amount=amount,

        note=payload.note.strip() or f"Выплата ЗП владельцу {owner.name}",

        entry_date=today_str,

        request_key=payload.clientRequestId,

        created_at=_now(),

    )

    db.add(entry)



    # Create Expense

    expense = Expense(

        id=f"exp-{uuid4()}",

        title=f"ЗП владельца: {owner.name}",

        amount=amount,

        category="Зарплата",

        date=today_str,

        note=payload.note.strip() or f"Выплата ЗП владельцу {owner.name}",

        resource_group="detailing",

        created_at=_now(),

    )

    db.add(expense)

    entry.expense_id = expense.id



    owner.updated_at = _now()

    try:
        # Запись выплаты должна существовать до обновления внешних ключей.
        # Оба шага и журнал входят в ту же транзакцию, включая частичную оплату.
        db.flush()
        for part in paid_parts:
            part.payout_entry_id = entry.id
        log_action(
            db, action="owner.salary.paid", session_data=session_data,
            object_type="payroll_entry", object_id=entry.id,
            detail=f"owner={owner.id} amount={amount} expense={expense.id} shares={len(paid_parts)}",
        )
        db.commit()

    except IntegrityError:
        # Гонка/повторная отправка: выплата с тем же clientRequestId уже
        # проведена — возвращаем результат первой, дубликат не создаём.
        db.rollback()
        replay = _replay()
        if replay is not None:
            return replay
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Выплата с тем же ключом уже существует",
        )



    new_balance = pending_total - amount

    return PayOwnerSalaryResponse(

        message="Выплата проведена",

        payoutId=entry.id,

        expenseId=expense.id,

        newBalance=float(new_balance),

    )





@app.post("/api/workers", response_model=WorkerPayload)

def create_worker(

    payload: WorkerCreateRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> WorkerPayload:

    _ensure_staff_role(session_data, {"owner"})

    name = payload.name.strip()

    login = payload.login.strip().lower()

    password = payload.password.strip()

    if not name:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите имя сотрудника"

        )

    if not login:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Укажите логин сотрудника"

        )

    if not password:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Введите пароль"

        )

    if len(password) < 8:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Пароль должен содержать минимум 8 символов",

        )

    try:

        telegram_chat_id = ensure_staff_chat_id_available(db, payload.telegramChatId)

    except ValueError as exc:

        raise HTTPException(

            status_code=status.HTTP_409_CONFLICT, detail=str(exc)

        ) from exc



    existing = db.scalar(select(StaffUser).where(StaffUser.login == login))

    if existing is not None:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Логин уже занят"

        )



    worker = StaffUser(

        id=f"w-{uuid4()}",

        login=login,

        password_hash=hash_password(password),

        role=payload.role,

        name=name,

        phone=payload.phone.strip(),

        email=payload.email.strip(),

        city="",

        experience="",

        specialty="",

        about="",

        telegram_chat_id=telegram_chat_id,

        is_primary_owner=False,

        default_percent=clamp_worker_percent(payload.percent),

        salary_base=max(0, payload.salaryBase),

        salary_per_shift=DEFAULT_SHIFT_PAY,

        available=True,

        active=True,

    )

    db.add(worker)

    db.commit()

    db.refresh(worker)

    payroll_summaries = _worker_payroll_summaries(

        db, [worker], _complaints_by_worker(_load_penalties(db))

    )

    return _worker_payload_with_payroll(worker, payroll_summaries)





@app.post("/api/workers/{worker_id}/reset-password", response_model=GenericMessage)

def reset_worker_password(

    worker_id: str,

    payload: ResetPasswordRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})

    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role not in {"admin", "worker", "accountant"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"

        )

    if worker.is_primary_owner:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Primary owner password cannot be reset this way",

        )

    new_password = payload.newPassword.strip()

    if len(new_password) < 8:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Новый пароль должен содержать минимум 8 символов",

        )

    worker.password_hash = hash_password(new_password)

    worker.updated_at = _now()

    db.commit()

    return GenericMessage(message="Пароль сброшен")





@app.delete("/api/workers/{worker_id}", response_model=GenericMessage)

def fire_worker(

    worker_id: str,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    _ensure_staff_role(session_data, {"owner"})

    worker = db.get(StaffUser, worker_id)

    if worker is None or worker.role not in {"admin", "worker", "accountant"}:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found"

        )

    if worker.is_primary_owner:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Primary owner cannot be dismissed",

        )



    now = _now()

    assigned_bookings: Sequence[Booking] = []

    if worker.role == "worker":

        assigned_bookings = (

            db.scalars(

                select(Booking)

                .join(Booking.worker_links)

                .options(joinedload(Booking.worker_links))

                .where(

                    BookingWorker.worker_id == worker_id,

                    Booking.deleted_at.is_(None),

                    Booking.status.in_(tuple(BOOKING_ACTIVE_STATUSES)),

                )

                .order_by(Booking.date.asc(), Booking.time.asc())

            )

            .unique()

            .all()

        )

    in_progress_bookings = [

        booking for booking in assigned_bookings if booking.status == "in_progress"

    ]

    if in_progress_bookings:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="У мастера есть активные записи. Сначала завершите их или снимите мастера с текущей работы.",

        )



    scheduled_count = 0

    for booking in assigned_bookings:

        if booking.status in {"new", "confirmed", "scheduled"}:

            scheduled_count += 1

        for link in list(booking.worker_links):

            if link.worker_id == worker_id:

                booking.worker_links.remove(link)



    db.execute(

        sa_delete(TelegramLinkCode).where(TelegramLinkCode.staff_id == worker_id)

    )



    employee_label = (

        "Администратор"

        if worker.role == "admin"

        else "Бухгалтер"

        if worker.role == "accountant"

        else "Мастер"

    )

    dismissed_role = f"dismissed_{worker.role}"

    previous_telegram_chat_id = worker.telegram_chat_id

    worker.role = dismissed_role

    worker.active = False

    worker.available = False

    worker.telegram_chat_id = ""

    worker.login = f"dismissed_{worker.id[-6:]}_{uuid4().hex[:8]}"

    worker.two_factor_code_hash = None

    worker.two_factor_expires_at = None

    worker.updated_at = now



    if scheduled_count > 0:

        db.add(

            Notification(

                id=f"n-{uuid4()}",

                recipient_role="admin",

                recipient_id=None,

                message=(

                    f"{employee_label} {worker.name} уволен. "

                    f"С него снято {scheduled_count} запланированных записей, их нужно переназначить."

                ),

                read=False,

                created_at=now,

            )

        )



    db.commit()

    _send_telegram_safe(

        previous_telegram_chat_id,

        "Доступ в CRM и Mini App отключён владельцем. Если это ошибка, свяжитесь с руководителем.",

    )

    return GenericMessage(message=f"{employee_label} {worker.name} уволен")





async def _bootstrap_session(
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
):
    slots = getattr(request.app.state, "staff_bootstraps", None)
    if slots is None or session_data["role"] == "client":
        yield session_data
        return
    if slots.locked():
        # Авторизация закончена, session_data содержит только обычные значения.
        # Перед ожиданием возвращаем соединение в пул, не занимая поток FastAPI.
        await asyncio.to_thread(db.rollback)
    async with slots:
        yield session_data


@app.get("/api/auth/session", response_model=BootstrapPayload)
def get_session_bootstrap(
    request: Request,
    session_data: dict = Depends(_bootstrap_session, scope="function"),
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:
    authorization = (request.headers.get("authorization") or "").strip()
    return _build_bootstrap(
        db,
        session_data,
        role_preview=_role_preview_state(db, authorization, session_data),
        compact=compact,
        include_history=include_history,
        defer_history=defer_history,
        session_version=session_version,
    )


@app.get("/api/auth/session/clients", response_model=SessionClientsPayload)
def get_session_clients(
    after_id: str | None = None,
    limit: Annotated[int, Query(ge=1, le=500)] = 500,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> SessionClientsPayload:
    """Справочник для поиска по телефону, номеру автомобиля и имени."""
    _ensure_staff_role(session_data, {"owner", "accountant", "admin"})
    rows, cursor = directory_page(db, after_id, limit)
    vehicles = _client_vehicles_map(db)
    return SessionClientsPayload(
        session=_session_payload(session_data),
        clients=[_client_summary_payload(item, vehicles) for item in rows],
        clientCount=client_count(db),
        nextAfterId=cursor,
    )


@app.get("/api/auth/session/booking-history", response_model=SessionBookingHistoryPayload)
def get_session_booking_history(
    before: str,
    after_id: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 1000,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> SessionBookingHistoryPayload:
    """Вернуть закрытые записи, пропущенные при компактном входе."""
    _ensure_staff_role(session_data, {"owner", "accountant"})
    return _session_history_page(db, session_data, before, after_id, limit)


@app.get("/api/auth/session/staff-booking-history", response_model=SessionBookingHistoryPayload)
def get_staff_booking_history(
    before: str,
    after_id: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 1000,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> SessionBookingHistoryPayload:
    _ensure_staff_role(session_data, {"admin", "worker"})
    return _session_history_page(db, session_data, before, after_id, limit)


def _session_history_page(
    db: Session, session_data: dict, before: str, after_id: str | None, limit: int,
) -> SessionBookingHistoryPayload:
    # Сохраняем границу из bookingHistoryFrom даже при смене дня между запросами.
    try:
        history_from = parse_dmy(before)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail="Ожидается дата в формате ДД.ММ.ГГГГ") from exc

    query = select(Booking).where(
        Booking.deleted_at.is_(None), ~_compact_booking_condition(history_from),
    )
    if session_data["role"] == "worker":
        query = query.where(_assigned_to_workers([session_data["actorId"]]))
    if after_id is not None:
        query = query.where(Booking.id > after_id)
    rows = db.scalars(
        query.options(*_session_booking_options(with_payroll=False)).order_by(Booking.id.asc()).limit(limit + 1)
    ).unique().all()
    has_more = len(rows) > limit
    if has_more:
        rows = rows[:limit]

    worker_ids = {link.worker_id for row in rows for link in row.worker_links}
    complaints = _complaints_by_worker([
        penalty for batch in id_batches(worker_ids)
        for penalty in _load_penalties(db, worker_ids=set(batch), details=False)
    ])
    return SessionBookingHistoryPayload(
        session=_session_payload(session_data),
        bookings=[
            _hide_outsource_for_role(_booking_payload(row, complaints), session_data["role"])
            for row in rows
        ],
        nextAfterId=rows[-1].id if has_more else None,
    )


@app.get("/api/auth/role-preview", response_model=RolePreviewState)
def get_role_preview(
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> RolePreviewState:
    """Состояние переключателя ролей.

    Для всех, кроме создателя, отвечает `available=false` — фронтенд по этому
    флагу не отрисовывает переключатель вовсе.
    """
    authorization = (request.headers.get("authorization") or "").strip()
    return _role_preview_state(db, authorization, session_data)


@app.post("/api/auth/role-preview", response_model=BootstrapPayload)
def set_role_preview(
    payload: RolePreviewRequest,
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
    compact: bool = False,
    include_history: bool = False,
    defer_history: bool = False,
    session_version: int = 1,
) -> BootstrapPayload:
    """Включает/выключает предпросмотр роли. Только для создателя."""
    authorization = (request.headers.get("authorization") or "").strip()
    telegram_id = _telegram_id_from_init_data(authorization)
    if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Предпросмотр ролей доступен только создателю",
        )

    if payload.role is None:
        _write_role_preview(db, telegram_id, None)
    else:
        actor_id = (payload.actorId or "").strip()
        if not actor_id:
            actors = _preview_actor_query(db, payload.role)
            if not actors:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Для этой роли нет ни одного аккаунта",
                )
            actor_id = actors[0].id
        if _preview_session_data(db, payload.role, actor_id) is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Аккаунт не найден или не относится к выбранной роли",
            )
        _write_role_preview(db, telegram_id, {"role": payload.role, "actorId": actor_id})
        logger.warning(
            "ROLE PREVIEW: создатель (tg=%s) открыл интерфейс как %s/%s",
            telegram_id,
            payload.role,
            actor_id,
        )

    # Пересобираем bootstrap в целевой роли: session_data, пришедший из
    # _require_session, ещё отражает предыдущее состояние предпросмотра.
    real_session = _resolve_user_from_init_data(authorization, db) or session_data
    effective = _apply_role_preview(db, authorization, real_session)
    return _build_bootstrap(
        db,
        effective,
        role_preview=_role_preview_state(db, authorization, real_session),
        compact=compact,
        include_history=include_history,
        defer_history=defer_history,
        session_version=session_version,
    )


@app.get("/api/auth/consent/check", response_model=ConsentCheckResponse)
def check_consent(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ConsentCheckResponse:
    actor_id = session_data.get("actorId", "")
    consent = db.scalar(
        select(DataConsent).where(DataConsent.telegram_id == actor_id)
    )
    return ConsentCheckResponse(consented=consent is not None)


@app.post("/api/auth/consent", response_model=ConsentRecordPayload)
def record_consent(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> ConsentRecordPayload:
    actor_id = session_data.get("actorId", "")
    existing = db.scalar(
        select(DataConsent).where(DataConsent.telegram_id == actor_id)
    )
    if existing is not None:
        return ConsentRecordPayload(
            consented=True,
            consentedAt=existing.consented_at.isoformat(),
        )
    consent = DataConsent(telegram_id=actor_id)
    db.add(consent)
    db.commit()
    db.refresh(consent)
    return ConsentRecordPayload(
        consented=True,
        consentedAt=consent.consented_at.isoformat(),
    )


@app.get("/api/auth/sessions", response_model=list[AuthSessionPayload])
def get_active_sessions(
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> list[AuthSessionPayload]:
    return []


@app.post("/api/auth/logout", response_model=GenericMessage)
def logout(
    request: Request,
    session_data: dict = Depends(_require_session),
    db: Session = Depends(get_db),
) -> GenericMessage:
    # Выход всегда сбрасывает предпросмотр роли, иначе создатель рискует
    # надолго остаться в «чужом» интерфейсе.
    authorization = (request.headers.get("authorization") or "").strip()
    _write_role_preview(db, _telegram_id_from_init_data(authorization), None)
    return GenericMessage(message="Выход выполнен")


@app.post("/api/auth/change-password", response_model=GenericMessage)

def change_password(

    payload: ChangePasswordRequest,

    session_data: dict = Depends(_require_session),

    db: Session = Depends(get_db),

) -> GenericMessage:

    if session_data["role"] == "client":

        raise HTTPException(

            status_code=status.HTTP_403_FORBIDDEN,

            detail="Clients do not use password auth",

        )

    staff = db.get(StaffUser, session_data["actorId"])

    if staff is None:

        raise HTTPException(

            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"

        )

    if not verify_password(payload.currentPassword, staff.password_hash):

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST, detail="Текущий пароль неверный"

        )

    if len(payload.newPassword.strip()) < 8:

        raise HTTPException(

            status_code=status.HTTP_400_BAD_REQUEST,

            detail="Новый пароль должен содержать минимум 8 символов",

        )

    staff.password_hash = hash_password(payload.newPassword)

    staff.updated_at = _now()

    db.commit()

    return GenericMessage(message="Пароль обновлён")


# ── T7: доменные роутеры (вынос без смены контрактов) ──
from .routers.cron import router as _cron_router
from .routers.debug import router as _debug_router

app.include_router(_cron_router)
app.include_router(_debug_router)
