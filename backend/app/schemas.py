from __future__ import annotations

import re
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from enum import Enum
from typing import Any, Literal, Self

from pydantic import BaseModel, Field, field_validator, model_validator

from .date_utils import parse_date_param, parse_dmy

Role = Literal["client", "admin", "worker", "owner", "accountant"]
PlateType = Literal["russian", "motorcycle", "foreign"]
StaffRole = Literal["admin", "worker", "owner", "accountant"]
EmployeeRole = Literal["admin", "worker", "accountant"]
BookingStatus = Literal[
    "new",
    "confirmed",
    "scheduled",
    "in_progress",
    "completed",
    "no_show",
    "cancelled",
    "admin_review",
]
PaymentType = Literal["cash", "transfer", "invoice", "credit"]
MasterPayType = Literal["", "percent", "fixed"]
PiggyPayType = Literal["", "percent", "fixed", "rest", "none"]
OwnerPayType = Literal["", "percent"]
PayrollEntryKind = Literal["bonus", "advance", "deduction", "payout", "adjustment", "fine"]

NAME_PATTERN = re.compile(r"^[A-Za-zА-Яа-яЁё0-9][A-Za-zА-Яа-яЁё0-9' -]{1,59}$")
REPEATED_LETTERS_PATTERN = re.compile(r"([A-Za-zА-Яа-яЁё])\1{3,}")
VEHICLE_PATTERN = re.compile(r"^[A-Za-zА-Яа-яЁё0-9][A-Za-zА-Яа-яЁё0-9 .-]{1,39}$")
REPEATED_VEHICLE_PATTERN = re.compile(r"([A-Za-zА-Яа-яЁё0-9])\1{3,}")
PLATE_LATIN_TO_CYRILLIC = {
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
PLATE_PATTERN = re.compile(r"^[авекмнорстух]\d{3}[авекмнорстух]{2}$")
MOTORCYCLE_PLATE_PATTERN = re.compile(r"^\d{4}[авекмнорстух]{2}\d{2,3}$")


def normalize_person_name(value: str) -> str:
    normalized = re.sub(r"\s+", " ", value).strip()
    if len(normalized) < 1:
        raise ValueError("Введите настоящее имя")
    if not NAME_PATTERN.fullmatch(normalized):
        raise ValueError("Имя должно содержать только буквы, цифры, пробелы или дефис")
    return normalized


def normalize_phone_digits(value: str) -> str:
    digits = re.sub(r"\D", "", value)
    if len(digits) == 10:
        digits = f"7{digits}"
    elif len(digits) == 11 and digits[0] in {"7", "8"}:
        digits = f"7{digits[1:]}"
    else:
        raise ValueError("Введите реальный номер телефона")
    if digits[1] in {"0", "1"}:
        raise ValueError("Введите реальный номер телефона")
    return digits


def normalize_phone(value: str) -> str:
    digits = normalize_phone_digits(value)
    return f"+7 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"


def normalize_vehicle_name(value: str) -> str:
    normalized = re.sub(r"\s+", " ", value).strip()
    letters_only = "".join(char for char in normalized if char.isalpha())
    if not normalized:
        raise ValueError("Введите автомобиль")
    if len(letters_only) < 2:
        raise ValueError("Введите реальный автомобиль")
    if not VEHICLE_PATTERN.fullmatch(normalized):
        raise ValueError("Введите марку и модель без лишних символов")
    if normalized.isdigit():
        raise ValueError("Введите марку и модель автомобиля")
    if REPEATED_VEHICLE_PATTERN.search(normalized):
        raise ValueError("Введите реальный автомобиль")
    return normalized


def normalize_plate(value: str, plate_type: str = "russian") -> str:
    if plate_type == "foreign":
        normalized = re.sub(r"[^A-Za-z0-9]", "", value).lower()
        if not normalized:
            raise ValueError("Enter vehicle plate")
        if len(normalized) < 2 or len(normalized) > 15:
            raise ValueError("Foreign plate must be 2-15 characters")
        return normalized

    cleaned = re.sub(r"\s+", "", value).lower()
    latin_map = {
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
        "а": "а",
        "в": "в",
        "с": "с",
        "е": "е",
        "н": "н",
        "к": "к",
        "м": "м",
        "о": "о",
        "р": "р",
        "т": "т",
        "х": "х",
        "у": "у",
        "ё": "е",
    }
    normalized_chars: list[str] = []
    for char in cleaned:
        if char in latin_map:
            normalized_chars.append(latin_map[char])
        elif char.isdigit():
            normalized_chars.append(char)
    normalized = "".join(normalized_chars)
    if not normalized:
        raise ValueError("Enter vehicle plate")
    if len(normalized) > 9:
        raise ValueError("Номерной знак слишком длинный (максимум 9 символов)")
    if plate_type == "russian":
        if not re.fullmatch(
            r"^[авекмнорстух]\d{3}[авекмнорстух]{2}(?:\d{2,3})?$", normalized
        ):
            raise ValueError("Enter plate as а123вс77 or а123вс777")
    elif plate_type == "motorcycle":
        if not re.fullmatch(
            r"^\d{4}[авекмнорстух]{2}\d{2,3}$", normalized
        ):
            raise ValueError("Enter plate as 1234ав77")
    else:
        raise ValueError(f"Unknown plate type: {plate_type}")
    return normalized


def _coerce_money_int(value: Any) -> int:
    """Coerce Decimal/float/str monetary values to int rubles (ROUND_HALF_UP).

    Handles Decimal('15881.54') from DB Numeric(18,2) that would otherwise
    fail int validation (int_from_float). Used for Expense/Income/Payroll
    payloads where DB stores Decimal but API contract is int rubles.
    """
    if isinstance(value, Decimal):
        return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))
    if isinstance(value, float):
        # str() avoids binary float artefacts: Decimal(15881.54) != Decimal('15881.54')
        return int(Decimal(str(value)).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    if isinstance(value, str):
        try:
            return int(Decimal(value).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        except (InvalidOperation, ValueError):
            pass
    return int(value) if not isinstance(value, int) else value


class ClientVehiclePayload(BaseModel):
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    isMain: bool = False

    @model_validator(mode="after")
    def validate_vehicle(self) -> ClientVehiclePayload:
        if self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class ClientProfilePayload(BaseModel):
    name: str
    phone: str
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    vehicles: list[ClientVehiclePayload] = Field(default_factory=list)
    registered: bool = True
    phoneVerified: bool = False


class ClientProfileInput(BaseModel):
    name: str
    phone: str = ""
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    vehicles: list[ClientVehiclePayload] = Field(default_factory=list)
    registered: bool = True

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return normalize_person_name(value)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not value.strip():
            return ""
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> ClientProfileInput:
        if self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class ClientArchiveRequest(BaseModel):
    archived: bool = Field(strict=True)


class ClientSummaryPayload(BaseModel):
    id: str
    archivedAt: datetime | None = None
    name: str
    phone: str
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    vehicles: list[ClientVehiclePayload] = Field(default_factory=list)
    notes: str = ""
    debtBalance: int = 0
    adminRating: int = Field(default=0, ge=0, le=5)
    adminNote: str = ""
    referralSource: str = ""
    depositActive: bool = False
    depositMonthly: int = 0
    depositStartMonth: str = ""
    depositPlan: str = "fee"
    depositWashesIncluded: int = 0
    depositWashesCarryover: bool = False
    depositMinBalance: int = 0
    depositBillingDay: int = 1
    depositWashPrice: int = 0
    createdAt: datetime


class ClientCreateRequest(BaseModel):
    name: str
    phone: str
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    notes: str = ""
    referralSource: str = ""

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return normalize_person_name(value)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not value.strip():
            return ""
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> ClientCreateRequest:
        if self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class WorkerPayload(BaseModel):
    id: str
    role: StaffRole
    name: str
    experience: str
    defaultPercent: float = Field(ge=0, le=100, default=0)
    salaryBase: int = 0
    salaryPerShift: int = 0
    available: bool
    active: bool = True
    phone: str = ""
    email: str = ""
    city: str = ""
    specialty: str = ""
    about: str = ""
    telegramChatId: str = ""
    payrollSummary: WorkerPayrollSummaryPayload | None = None
    # Доп. роли (например, владелец с ["worker"] работает как мастер).
    extraRoles: list[str] = Field(default_factory=list)


class PayrollEntryPayload(BaseModel):
    id: str
    workerId: str
    kind: PayrollEntryKind
    kindLabel: str | None = None
    amount: int
    note: str = ""
    createdAt: datetime
    createdByRole: StaffRole
    createdByName: str
    entryDate: str | None = None

    @field_validator("amount", mode="before")
    @classmethod
    def _validate_amount(cls, value: Any) -> int:
        return _coerce_money_int(value)


class WorkerPayrollBookingPayload(BaseModel):
    bookingId: str
    service: str
    date: str
    time: str
    price: int
    percent: float
    earned: int
    mainEarned: int = 0
    asvcEarned: int = 0
    overrideEarned: int | None = None
    car: str | None = None
    plate: str | None = None


class WorkerProfileSummary(BaseModel):
    taskCount: int
    completedBookings: int
    accruedFromBookings: int


class WorkerPayrollSummaryPayload(BaseModel):
    completedBookings: int = 0
    completedRevenue: int = 0
    accruedFromBookings: int = 0
    accruedMain: int = 0
    accruedAsvc: int = 0
    baseSalary: int = 0
    shiftPayTotal: int = 0
    shiftCount: int = 0
    bonusTotal: int = 0
    adjustmentTotal: int = 0
    advanceTotal: int = 0
    deductionTotal: int = 0
    fineTotal: int = 0
    payoutTotal: int = 0
    totalAccrued: int = 0
    totalDeducted: int = 0
    balance: int = 0
    bookingItems: list[WorkerPayrollBookingPayload] = Field(default_factory=list)
    entries: list[PayrollEntryPayload] = Field(default_factory=list)


# --- Salary detail schemas ---

SalaryPeriod = Literal["day", "week", "month", "all", "custom"]
SalarySegment = Literal["all", "wash", "detailing"]


class SalaryBookingItem(BaseModel):
    id: str
    date: str
    time: str
    service: str
    serviceId: str | None = None
    box: str
    price: int
    earned: int
    mainEarned: int = 0
    asvcEarned: int = 0
    percent: float
    linkId: int | None = None
    overrideEarned: int | None = None
    payType: str = "percent"
    resourceGroup: str
    car: str | None = None
    plate: str | None = None
    clientName: str | None = None
    clientPhone: str | None = None
    paymentType: str | None = None
    paymentSettled: bool | None = None
    notes: str | None = None
    additionalServices: list[BookingAdditionalServiceItem] = Field(default_factory=list)


class SalaryPayoutItem(BaseModel):
    id: str
    amount: int
    note: str
    createdAt: datetime
    createdBy: str


class SalaryDetailResponse(BaseModel):
    workerId: str
    workerName: str
    salaryBase: int
    salaryPerShift: int
    defaultPercent: float
    active: bool
    totalEarned: int
    totalMainEarned: int = 0
    totalAsvcEarned: int = 0
    totalPaid: int
    balanceToPay: int
    piggyDebt: float = 0
    completedBookingsCount: int
    shiftCount: int
    shiftDates: list[str] = Field(default_factory=list)  # DD.MM.YYYY, по убыванию
    bookings: list[SalaryBookingItem] = Field(default_factory=list)
    payouts: list[SalaryPayoutItem] = Field(default_factory=list)
    entries: list[PayrollEntryPayload] = Field(default_factory=list)


class PaySalaryRequest(BaseModel):
    period: SalaryPeriod = "month"
    dateFrom: str | None = None
    dateTo: str | None = None
    segment: SalarySegment = "all"
    amount: int = Field(ge=1, le=10_000_000)
    note: str = ""
    # Ключ идемпотентности (uuid из формы выплаты): повторная отправка с тем же
    # ключом не создаёт вторую выплату, а возвращает результат первой.
    clientRequestId: str | None = Field(default=None, max_length=64)


class PaySalaryResponse(BaseModel):
    message: str
    payoutId: str
    newBalance: int
    expenseId: str


class BookingWorkerPayload(BaseModel):
    workerId: str
    workerName: str
    percent: float = Field(ge=0, le=100, default=0)
    payType: str = "percent"
    # P1-10: фикс мастера — деньги от персонала, поэтому только неотрицательный
    # и в тех же пределах, что прочие денежные поля записи.
    fixedAmount: int | None = Field(default=None, ge=0, le=10_000_000)


class BookingServiceItem(BaseModel):
    name: str
    serviceId: str
    price: float
    duration: int


class AdditionalServiceWorkerPayload(BaseModel):
    workerId: str
    workerName: str
    percent: int = Field(ge=0, le=100, default=0)
    payType: str = "percent"
    fixedAmount: int | None = Field(default=None, ge=0, le=10_000_000)


class AdditionalServicePayload(BaseModel):
    id: str
    serviceId: str | None = None
    name: str
    price: int
    duration: int
    status: str = "pending"
    priceMode: str = "add"
    isOutsource: bool = False
    outsourceAmount: int | None = None
    outsourcerId: str | None = None
    createdAt: datetime
    workers: list[AdditionalServiceWorkerPayload] = Field(default_factory=list)


class AddAdditionalServiceRequest(BaseModel):
    serviceId: str | None = None
    name: str
    price: int = Field(ge=0)
    duration: int
    priceMode: Literal["add", "subtract"] = "add"
    isOutsource: bool = False
    outsourceAmount: int | None = Field(default=None, ge=0)
    outsourcerId: str | None = None
    workers: list[AdditionalServiceWorkerPayload] = Field(default_factory=list)


class UpdateAdditionalServiceRequest(BaseModel):
    name: str | None = None
    price: int | None = Field(default=None, ge=0)
    duration: int | None = None
    priceMode: Literal["add", "subtract"] | None = None
    isOutsource: bool | None = None
    outsourceAmount: int | None = Field(default=None, ge=0)
    outsourcerId: str | None = None
    workers: list[AdditionalServiceWorkerPayload] | None = None


class OutsourcerPayload(BaseModel):
    id: str
    name: str
    phone: str = ""
    note: str = ""
    active: bool = True


class OutsourcerCreateRequest(BaseModel):
    name: str = Field(max_length=120)
    phone: str = Field(default="", max_length=64)
    note: str = Field(default="", max_length=2000)


class OutsourcerUpdateRequest(BaseModel):
    name: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=64)
    note: str | None = Field(default=None, max_length=2000)
    active: bool | None = None


# Причины отмены / неявки. Пустая строка — причина не указана (старые записи).
CANCEL_REASON_CODES = (
    "no_show",
    "changed_mind",
    "found_cheaper",
    "rescheduled",
    "price",
    "our_fault",
    "duplicate",
    "client_cancelled",
    "other",
)


class BookingPayload(BaseModel):
    id: str
    clientId: str
    clientName: str
    clientPhone: str
    service: str
    serviceId: str
    date: str
    time: str
    duration: int
    price: int
    status: BookingStatus
    workers: list[BookingWorkerPayload]
    box: str
    paymentType: PaymentType
    paymentSettled: bool = False
    createdAt: datetime
    notes: str | None = None
    car: str | None = None
    plate: str | None = None
    plateType: str = "russian"
    services: list[BookingServiceItem] = Field(default_factory=list)
    additionalServices: list[AdditionalServicePayload] = Field(default_factory=list)
    materials: list[BookingMaterialPayload] = Field(default_factory=list)
    materialsWrittenOff: bool = False
    startedAt: datetime | None = None
    completedAt: datetime | None = None
    source: str | None = None
    referralSource: str = ""
    isRepeatVisit: bool = False
    cancelReason: str = ""
    cancelComment: str = ""
    cancelledAt: datetime | None = None
    isOutsource: bool = False
    outsourceAmount: int | None = None
    outsourcerId: str | None = None
    # База доли мастера: приходит и мастеру, без самой суммы аутсорса.
    mainBaseAmount: int | None = None


class WorkerBookingEarnings(BaseModel):
    estimated: bool
    base: int
    materialsCost: int
    subtractTotal: int
    mainEarned: int
    additionalEarned: int
    total: int


class WorkerCalendarBookingPayload(BaseModel):
    id: str
    clientName: str
    service: str
    serviceId: str
    date: str
    time: str
    duration: int
    status: BookingStatus
    box: str
    workers: list[BookingWorkerPayload]
    car: str | None = None
    plate: str | None = None
    source: str | None = None
    referralSource: str = ""
    isRepeatVisit: bool = False
    additionalServices: list[AdditionalServicePayload] = Field(default_factory=list)


class BookingAvailabilitySlotPayload(BaseModel):
    time: str
    available: bool
    freeBoxes: int = 0
    occupiedBoxes: int = 0
    rentalBox: str | None = None
    rentalPrice: int | None = None


class BookingAvailabilityPayload(BaseModel):
    date: str
    duration: int
    slots: list[BookingAvailabilitySlotPayload]


class NotificationPayload(BaseModel):
    id: str
    recipientRole: Role
    recipientId: str | None = None
    message: str
    read: bool
    createdAt: datetime


class StockCategoryPayload(BaseModel):
    id: str
    name: str
    parentId: str | None = None


class StockItemPayload(BaseModel):
    id: str
    name: str
    qty: float
    unit: str
    unitPrice: float
    category: str
    categoryId: str | None = None


class BookingMaterialPayload(BaseModel):
    id: str
    stockItemId: str | None = None
    name: str
    # P0-1: без границ и allow_inf_nan=False JSON-число 1e400 превращалось в
    # Infinity и сохранялось в БД, после чего /api/auth/session падал с 500.
    qty: float = Field(ge=0, le=1_000_000, allow_inf_nan=False)
    unit: str
    unitPrice: float = Field(ge=0, le=10_000_000, allow_inf_nan=False)


class ShiftChecklistItemPayload(BaseModel):
    stockItemId: str
    name: str
    unit: str
    startQty: float | None = None
    endQty: float | None = None
    actualQty: float = Field(ge=0)


class ShiftChecklistPayload(BaseModel):
    id: str
    workerId: str
    workerName: str
    phase: Literal["start", "end"]
    note: str = ""
    createdAt: datetime
    items: list[ShiftChecklistItemPayload] = Field(default_factory=list)


class ShiftChecklistSubmitItem(BaseModel):
    stockItemId: str
    actualQty: float = Field(ge=0)


class ShiftChecklistSubmitRequest(BaseModel):
    phase: Literal["start", "end"]
    note: str = ""
    items: list[ShiftChecklistSubmitItem] = Field(default_factory=list)


class AdminShiftInspectionSupplyPayload(BaseModel):
    stockItemId: str
    name: str
    category: str
    unit: str
    qty: float = Field(ge=0)
    checked: bool = False


class AdminShiftInspectionMasterPayload(BaseModel):
    workerId: str
    workerName: str
    checked: bool = False


class AdminShiftInspectionPayload(BaseModel):
    id: str
    adminId: str
    adminName: str
    status: Literal["pending", "approved", "rejected"]
    createdAt: datetime
    reviewedAt: datetime | None = None
    floorPhotoUrl: str
    clothsReady: bool = False
    suppliesChecked: bool = False
    note: str = ""
    issueNote: str = ""
    ownerDecisionBy: str | None = None
    supplies: list[AdminShiftInspectionSupplyPayload] = Field(default_factory=list)
    masters: list[AdminShiftInspectionMasterPayload] = Field(default_factory=list)


class AdminShiftInspectionSubmitSupply(BaseModel):
    stockItemId: str
    checked: bool = False


class AdminShiftInspectionSubmitMaster(BaseModel):
    workerId: str
    checked: bool = False


class AdminShiftInspectionSubmitRequest(BaseModel):
    floorPhotoUrl: str = Field(min_length=10)
    clothsReady: bool
    supplies: list[AdminShiftInspectionSubmitSupply] = Field(default_factory=list)
    masters: list[AdminShiftInspectionSubmitMaster] = Field(default_factory=list)
    note: str = ""


class AdminShiftInspectionReviewRequest(BaseModel):
    action: Literal["approved", "rejected"]
    issueNote: str = ""


class OwnerShiftOpeningRequest(BaseModel):
    masterIds: list[str] = Field(default_factory=list)
    note: str = ""


class ExpensePayload(BaseModel):
    id: str
    title: str
    amount: float
    category: str
    date: str
    note: str | None = None
    resourceGroup: str = "wash"
    isDebtRepayment: bool = False


class PenaltyPayload(BaseModel):
    id: str
    workerId: str
    workerName: str
    ownerId: str
    title: str
    reason: str
    createdAt: datetime
    activeUntil: datetime
    revokedAt: datetime | None = None


class TelegramLinkCodePayload(BaseModel):
    code: str
    expiresAt: datetime
    linked: bool


_SPLIT_ORDER_STEPS = ("materials", "master", "piggy", "owners")


def normalize_split_order(order: list[str] | None) -> list[str]:
    """Полный порядок из частичного: мусор и дубли выкидываются, пусто = классика,
    иначе недостающие шаги дописываются классическим хвостом (H3 — шаги не теряются)."""
    seen: list[str] = []
    for step in order or []:
        if step in _SPLIT_ORDER_STEPS and step not in seen:
            seen.append(step)
    if seen:
        for step in _SPLIT_ORDER_STEPS:
            if step not in seen:
                seen.append(step)
        return seen
    return []


class ServicePayload(BaseModel):
    id: str
    name: str
    category: str
    price: int = Field(default=0, ge=0)
    duration: int = Field(default=0, ge=0)
    resourceGroup: str = "wash"
    washType: str = ""
    desc: str = Field(default="")
    active: bool = True
    materialConsumption: int | None = None
    isFixedMaster: bool = False
    masterPayType: MasterPayType = ""
    masterPayValue: int = 0
    piggyPayType: PiggyPayType = ""
    piggyPayValue: int = 0
    ownerPayType: OwnerPayType = ""
    ownerPayValue: int = 0
    ownerSplitEnabled: bool = True
    materials: list[dict] = Field(default_factory=list)
    splitOrder: list[str] = Field(default_factory=list)
    piggyTarget: str = ""
    # Только в ответе: причина, по которой формула оставляет хвост (None — ок).
    formulaError: str | None = None

    @field_validator("materialConsumption", mode="before")
    @classmethod
    def _non_negative_consumption(cls, value: Any) -> Any:
        if value is None:
            return None
        try:
            return max(0, int(value))
        except (TypeError, ValueError):
            return None

    @model_validator(mode="after")
    def _clamp_pay_values_and_order(self) -> Self:
        # H1: граница доверия — проценты всегда 0..100, фиксы неотрицательны.
        # Раньше 500% или отрицательный фикс записывались молча и ломали сплит.
        if self.masterPayType == "percent":
            self.masterPayValue = max(0, min(100, int(self.masterPayValue or 0)))
        else:
            self.masterPayValue = max(0, min(10_000_000, int(self.masterPayValue or 0)))
        if self.piggyPayType == "percent":
            self.piggyPayValue = max(0, min(100, int(self.piggyPayValue or 0)))
        else:
            self.piggyPayValue = max(0, min(10_000_000, int(self.piggyPayValue or 0)))
        if self.ownerPayType == "percent":
            self.ownerPayValue = max(0, min(100, int(self.ownerPayValue or 0)))
        else:
            self.ownerPayValue = max(0, min(10_000_000, int(self.ownerPayValue or 0)))
        # Порядок всегда полный: частичный молча терял шаги и деньги (H3).
        # Пусто = классика; иначе недостающие дописываем классическим хвостом.
        self.splitOrder = normalize_split_order(self.splitOrder)
        return self


class SplitPreviewDopWorker(BaseModel):
    percent: float = Field(default=0, ge=0, le=100)
    payType: Literal["percent", "fixed"] = "percent"
    fixedAmount: int | None = Field(default=None, ge=0)


class SplitPreviewDop(BaseModel):
    serviceId: str | None = None
    name: str = "Доп"
    price: int = Field(default=0, ge=0)
    priceMode: Literal["add", "subtract"] = "add"
    isOutsource: bool = False
    outsourceAmount: int | None = Field(default=None, ge=0)
    workers: list[SplitPreviewDopWorker] = Field(default_factory=list, max_length=10)


class SplitPreviewRequest(BaseModel):
    """Превью сплита черновика услуги: считает бэкенд, а не дубль на фронте (O1)."""

    service: ServicePayload
    samplePrice: int = Field(default=0, ge=0)
    samplePercent: float = Field(default=30, ge=0, le=100)
    complaintPenaltyPp: float = Field(default=0, ge=0, le=100)
    dops: list[SplitPreviewDop] = Field(default_factory=list, max_length=10)
    outsourceAmount: int | None = Field(default=None, ge=0)


class SplitPreviewAsvcPiggy(BaseModel):
    name: str = ""
    resourceGroup: str = ""
    amount: int = 0


class SplitPreviewStep(BaseModel):
    step: str = ""
    name: str = ""
    amount: int = 0
    poolAfter: int = 0
    bank: str = ""


class SplitPreviewResponse(BaseModel):
    materialsCost: int = 0
    net: int = 0
    splitBase: int = 0
    masterTotal: int = 0
    piggyDeposit: int = 0
    ownersTotal: int = 0
    resourceGroup: str = "wash"
    piggyBank: str = "wash"
    hasCustom: bool = False
    totalPrice: int = 0
    asvcMaster: int = 0
    asvcOwnerExtra: int = 0
    asvcPiggy: list[SplitPreviewAsvcPiggy] = Field(default_factory=list)
    steps: list[SplitPreviewStep] = Field(default_factory=list)


class OwnerWeightItem(BaseModel):
    ownerId: str
    weight: float = Field(default=0, ge=0, le=1_000_000)


class OwnerPayoutSettings(BaseModel):
    """Веса владельцев для дележа долей. Пусто = legacy 50/50."""

    weights: list[OwnerWeightItem] = Field(default_factory=list, max_length=50)


class DetailingRequestCreateRequest(BaseModel):
    serviceId: str
    notes: str | None = None
    car: str | None = None
    plate: str | None = None
    plateType: str = "russian"

    @field_validator("car")
    @classmethod
    def validate_car(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_vehicle_name(value)

    @model_validator(mode="after")
    def validate_plate_field(self) -> DetailingRequestCreateRequest:
        if self.plate is not None:
            if not self.plate.strip():
                self.plate = None
            else:
                self.plate = normalize_plate(self.plate, self.plateType)
        return self


class BoxPayload(BaseModel):
    id: str
    name: str
    resourceGroup: str = "wash"
    pricePerHour: int
    active: bool
    description: str = ""


class SchedulePayload(BaseModel):
    dayIndex: int
    day: str
    open: str
    close: str
    active: bool


class AdminNotificationSettings(BaseModel):
    newBooking: bool
    cancelled: bool
    paymentDue: bool
    workerAssigned: bool
    reminders: bool


class AdminProfilePayload(BaseModel):
    name: str
    email: str
    phone: str
    telegramChatId: str = ""


class WorkerNotificationSettings(BaseModel):
    newTask: bool
    taskUpdate: bool
    payment: bool
    reminders: bool
    sms: bool


class WorkerProfilePayload(BaseModel):
    name: str
    phone: str
    email: str
    city: str
    experience: str
    specialty: str
    about: str
    percent: float = Field(ge=0, le=100, default=0)


class OperatingMode(str, Enum):
    open = "open"
    closed = "closed"
    maintenance = "maintenance"

class OwnerCompanyPayload(BaseModel):
    name: str
    legalName: str
    inn: str
    address: str
    phone: str
    email: str
    operatingMode: OperatingMode = OperatingMode.open


class OwnerNotificationSettings(BaseModel):
    telegramBot: bool
    emailReports: bool
    smsReminders: bool
    lowStock: bool
    dailyReport: bool
    weeklyReport: bool
    bookingReminders: bool = True
    bookingReminderHours: int = Field(default=24, ge=1, le=168)
    bookingReminderDays: int | None = Field(default=None, ge=1, le=7)

    @model_validator(mode="after")
    def _coerce_hours(self) -> OwnerNotificationSettings:
        if "bookingReminderHours" not in self.model_fields_set and "bookingReminderDays" in self.model_fields_set and self.bookingReminderDays is not None:
            self.bookingReminderHours = max(1, min(168, int(self.bookingReminderDays) * 24))
        if self.bookingReminderHours >= 24:
            self.bookingReminderDays = max(1, min(7, round(self.bookingReminderHours / 24)))
        else:
            self.bookingReminderDays = 1
        return self


class OwnerIntegrationsPayload(BaseModel):
    telegram: bool
    yookassa: bool
    amoCrm: bool
    googleCalendar: bool


class GoogleCredentialsPayload(BaseModel):
    """Учётные данные Google OAuth, вводимые владельцем через UI (без правки .env)."""

    clientId: str = ""
    clientSecret: str = ""
    redirectUri: str = ""


class GoogleInvitePayload(BaseModel):
    """Заявка на ссылку-приглашение: человек подключит свой Google-календарь."""

    label: str = Field(min_length=1, max_length=120)


class OwnerSecurityPayload(BaseModel):
    twoFactor: bool


class AuthSessionPayload(BaseModel):
    id: str
    device: str
    ipAddress: str
    createdAt: datetime
    lastSeenAt: datetime
    current: bool


class EmployeeSettingPayload(BaseModel):
    id: str
    role: EmployeeRole = "worker"
    name: str
    percent: float = Field(ge=0, le=100, default=0)
    salaryBase: int
    salaryPerShift: int = 0
    active: bool
    telegramChatId: str = ""


class WorkerCreateRequest(BaseModel):
    role: EmployeeRole = "worker"
    name: str
    login: str
    password: str = Field(max_length=128)
    percent: float = Field(default=0, ge=0, le=100)
    salaryBase: int = 0
    phone: str = ""
    email: str = ""
    telegramChatId: str = ""


class PayrollEntryCreateRequest(BaseModel):
    workerId: str
    kind: PayrollEntryKind
    # allow_inf_nan=False отсекает NaN/Infinity, которые иначе проходят валидацию
    # и ломают все денежные расчёты (int(Decimal('NaN')) → ValueError).
    amount: float = Field(allow_inf_nan=False, ge=-10_000_000, le=10_000_000)
    note: str = ""
    # Период, к которому относится операция: операция будет учтена в зарплате
    # выбранного периода (entry_date = конец периода), а не по дате создания.
    period: SalaryPeriod | None = None
    dateFrom: str | None = None
    dateTo: str | None = None
    # P2-14: сегмент расхода/дохода. Раньше операции всегда падали в «мойку»,
    # в отличие от pay-salary, который выбирает сегмент (см. main.py).
    segment: SalarySegment = "all"
    # Ключ идемпотентности (uuid из формы): повторная отправка с тем же
    # ключом не создаёт дубликат операции, а возвращает результат первой.
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("amount")
    @classmethod
    def validate_whole_rubles(cls, value: float) -> float:
        # W4-002: учёт в целых рублях (money_int/ROUND_HALF_UP везде ниже по
        # пайплайну) — дробь молча округлилась бы при чтении (100.50 → 101).
        if not float(value).is_integer():
            raise ValueError("Сумма должна быть в целых рублях (без копеек)")
        return value

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        return value.strip()


class PayrollEntryUpdateRequest(BaseModel):
    amount: int
    note: str = ""

    @field_validator("note")
    @classmethod
    def validate_note(cls, value: str) -> str:
        return value.strip()


class SettingsBundlePayload(BaseModel):
    adminProfile: AdminProfilePayload
    adminNotificationSettings: AdminNotificationSettings
    ownerCompany: OwnerCompanyPayload
    ownerNotificationSettings: OwnerNotificationSettings
    ownerIntegrations: OwnerIntegrationsPayload
    ownerSecurity: OwnerSecurityPayload
    workerNotificationSettings: dict[str, WorkerNotificationSettings]


class SessionPayload(BaseModel):
    databaseResetEnabled: bool = False
    role: Role
    actorId: str
    sessionId: str = ""
    login: str | None = None
    displayName: str
    # Предпросмотр роли создателем: интерфейс и данные отдаются от имени
    # другой роли, но сессия помечена, чтобы UI показал баннер-предупреждение.
    isPreview: bool = False
    realRole: Role | None = None
    realDisplayName: str | None = None


class SessionClientsPayload(BaseModel):
    session: SessionPayload
    clients: list[ClientSummaryPayload]
    clientCount: int
    nextAfterId: str | None = None


class SessionBookingHistoryPayload(BaseModel):
    session: SessionPayload
    bookings: list[BookingPayload]
    nextAfterId: str | None = None


class IncomePayload(BaseModel):
    id: str
    amount: float
    source: str
    note: str | None
    createdById: str
    date: str
    resourceGroup: str = "wash"
    createdAt: datetime


class BootstrapPayload(BaseModel):
    session: SessionPayload
    clientProfile: ClientProfilePayload | None = None
    staffProfile: WorkerPayload | None = None
    clients: list[ClientSummaryPayload]
    clientCount: int = 0
    clientsDeferred: bool = False
    bookings: list[BookingPayload]
    # Граница для GET /api/auth/session/booking-history?before=ДД.ММ.ГГГГ.
    bookingHistoryFrom: str | None = None
    notifications: list[NotificationPayload]
    stockItems: list[StockItemPayload]
    stockCategories: list[StockCategoryPayload]
    expenses: list[ExpensePayload]
    incomes: list[IncomePayload] = Field(default_factory=list)
    penalties: list[PenaltyPayload]
    workers: list[WorkerPayload]
    services: list[ServicePayload]
    boxes: list[BoxPayload]
    schedule: list[SchedulePayload]
    settings: SettingsBundlePayload
    rolePreview: RolePreviewState | None = None


class ClientRegisterRequest(BaseModel):
    name: str = ""
    phone: str = ""
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    registered: bool = True
    initData: str = ""
    profile: ClientProfileInput | None = None

    @model_validator(mode="before")
    @classmethod
    def lift_profile(cls, raw: Any) -> Any:
        if isinstance(raw, dict) and isinstance(raw.get("profile"), dict):
            merged = {**raw["profile"], **raw}
            merged.pop("profile", None)
            return merged
        return raw

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Имя обязательно")
        return normalize_person_name(value)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        if not value.strip():
            return ""
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> ClientRegisterRequest:
        if self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class ConsentRecordPayload(BaseModel):
    consented: bool
    consentedAt: str = ""


class ConsentCheckResponse(BaseModel):
    consented: bool


class StaffLinkRequest(BaseModel):
    login: str
    password: str = Field(max_length=128)


class SwitchRoleRequest(BaseModel):
    targetRole: StaffRole


class RolePreviewActor(BaseModel):
    """Конкретный аккаунт, от имени которого можно открыть роль."""

    id: str
    name: str
    login: str | None = None
    hint: str | None = None


class RolePreviewOption(BaseModel):
    role: Role
    label: str
    description: str = ""
    actors: list[RolePreviewActor] = Field(default_factory=list)


class RolePreviewState(BaseModel):
    """Состояние предпросмотра ролей для создателя.

    available=False для всех, кроме создателя: фронтенд просто не рисует
    переключатель, а бэкенд отклоняет любые попытки активации.
    """

    available: bool = False
    roles: list[RolePreviewOption] = Field(default_factory=list)
    activeRole: Role | None = None
    activeActorId: str | None = None
    activeActorName: str | None = None
    realRole: Role | None = None
    realActorId: str | None = None
    realActorName: str | None = None


class RolePreviewRequest(BaseModel):
    """role=None (или отсутствие actorId при недоступном аккаунте) сбрасывает предпросмотр."""

    role: Role | None = None
    actorId: str | None = None


def _normalize_booking_date(value: str) -> str:
    """Нормализует дату записи к канону ДД.ММ.ГГГГ.

    Принимает и ДД.ММ.ГГГГ, и ГГГГ-ММ-ДД (форматы, которые могут слать
    клиенты). Остальные — отклоняет, чтобы в БД не попадали «нестандартные»
    даты, из-за которых запись молча выпадает из зарплатных/отчётных периодов
    (сравнение дат в БД построено только на формате ДД.ММ.ГГГГ).
    Пустая строка разрешена (статус admin_review без даты) — календарь
    такую запись пропустит без ERROR, залогировав warning.
    """
    v = value.strip()
    if not v:
        return ""
    try:
        return parse_date_param(v).strftime("%d.%m.%Y")
    except ValueError as exc:
        raise ValueError("Укажите существующую дату в формате ДД.ММ.ГГГГ или ГГГГ-ММ-ДД") from exc


def _normalize_booking_time(value: str) -> str:
    """Normalize booking time to HH:MM (24h) canonical form. Empty allowed."""
    v = value.strip()
    if not v:
        return ""
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", v)
    if not m:
        raise ValueError("Время должно быть в формате ЧЧ:ММ")
    hh, mm = int(m.group(1)), int(m.group(2))
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError("Неверное время")
    return f"{hh:02d}:{mm:02d}"


class BookingCreateRequest(BaseModel):
    clientId: str
    clientName: str
    clientPhone: str
    service: str
    serviceId: str
    date: str
    time: str
    duration: int
    # P0-2/P1-10: у клиента цена не принимается вовсе, у персонала — в границах.
    price: int = Field(ge=0, le=10_000_000)
    status: BookingStatus
    workers: list[BookingWorkerPayload] = Field(default_factory=list)
    box: str
    paymentType: PaymentType
    paymentSettled: bool = False
    notes: str | None = None
    car: str | None = None
    plate: str | None = None
    plateType: str = "russian"
    referralSource: str | None = None
    isRepeatVisit: bool = False
    notifyWorkers: bool = False
    notifyClient: bool = False
    isOutsource: bool = False
    outsourceAmount: int | None = Field(default=None, ge=0, le=10_000_000)
    outsourcerId: str | None = None
    materials: list[BookingMaterialPayload] = Field(default_factory=list)
    # T3: ключ идемпотентности. Повтор POST с тем же ключом возвращает
    # существующую запись (replay), а не дубликат.
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        return _normalize_booking_date(value)

    @field_validator("time")
    @classmethod
    def validate_time(cls, value: str) -> str:
        return _normalize_booking_time(value)

    @field_validator("clientName")
    @classmethod
    def validate_client_name(cls, value: str) -> str:
        if not value.strip():
            return ""
        return normalize_person_name(value)

    @field_validator("clientPhone")
    @classmethod
    def validate_client_phone(cls, value: str) -> str:
        if not value.strip():
            return ""
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> BookingCreateRequest:
        if self.car is not None and self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate is not None and self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class AddBookingServiceRequest(BaseModel):
    name: str
    serviceId: str
    price: int = Field(ge=0, le=10_000_000)
    duration: int


class BookingUpdateRequest(BaseModel):
    clientName: str | None = None
    clientPhone: str | None = None
    service: str | None = None
    serviceId: str | None = None
    date: str | None = None
    time: str | None = None
    duration: int | None = None
    price: int | None = Field(default=None, ge=0, le=10_000_000)
    status: BookingStatus | None = None
    workers: list[BookingWorkerPayload] | None = None
    box: str | None = None
    paymentType: PaymentType | None = None
    paymentSettled: bool | None = None
    notes: str | None = None
    car: str | None = None
    plate: str | None = None
    plateType: str | None = None
    notifyWorkers: bool | None = None
    isOutsource: bool | None = None
    outsourceAmount: int | None = Field(default=None, ge=0, le=10_000_000)
    outsourcerId: str | None = None
    materials: list[BookingMaterialPayload] | None = None
    referralSource: str | None = None
    isRepeatVisit: bool | None = None
    cancelReason: str | None = None
    cancelComment: str | None = Field(default=None, max_length=1000)

    @field_validator("cancelReason")
    @classmethod
    def validate_cancel_reason(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if value and value not in CANCEL_REASON_CODES:
            raise ValueError("Неизвестная причина отмены")
        return value

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _normalize_booking_date(value)

    @field_validator("time")
    @classmethod
    def validate_time(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _normalize_booking_time(value)

    @field_validator("clientName")
    @classmethod
    def validate_client_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_person_name(value)

    @field_validator("clientPhone")
    @classmethod
    def validate_client_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> BookingUpdateRequest:
        if self.car is not None and not self.car.strip():
            self.car = ""
        if self.car is not None and self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate is not None and not self.plate.strip():
            self.plate = ""
        if self.plate is not None and self.plate.strip():
            plate_type = self.plateType if self.plateType else "russian"
            self.plate = normalize_plate(self.plate, plate_type)
        return self


class ClientCardUpdateRequest(BaseModel):
    name: str | None = None
    phone: str | None = None
    car: str | None = None
    plate: str | None = None
    plateType: str | None = None
    vehicles: list[ClientVehiclePayload] | None = None
    notes: str | None = None
    debtBalance: int | None = None
    adminRating: int | None = Field(default=None, ge=0, le=5)
    adminNote: str | None = None
    referralSource: str | None = None
    depositActive: bool | None = None
    depositMonthly: int | None = None
    depositStartMonth: str | None = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return normalize_person_name(value)

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return normalize_phone(value)

    @model_validator(mode="after")
    def validate_vehicle(self) -> ClientCardUpdateRequest:
        if self.car is not None and not self.car.strip():
            self.car = ""
        if self.car is not None and self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate is not None and not self.plate.strip():
            self.plate = ""
        if self.plate is not None and self.plate.strip():
            plate_type = self.plateType if self.plateType else "russian"
            self.plate = normalize_plate(self.plate, plate_type)
        return self


class NotificationCreateRequest(BaseModel):
    recipientRole: Role
    recipientId: str | None = None
    message: str
    read: bool = False


class ReadAllNotificationsRequest(BaseModel):
    role: Role


class WorkerBroadcastRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    # None/отсутствует — всем активным мастерам (групповой чат).
    # Список id — только выбранным. Пустой список запрещён (422).
    workerIds: list[str] | None = None


class WorkerBroadcastResponse(BaseModel):
    delivered: int
    telegramSent: int
    message: str
    recipientIds: list[str] = Field(default_factory=list)


class StockItemCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    qty: float = Field(ge=0, allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=16)
    unitPrice: float = Field(ge=0, allow_inf_nan=False)
    category: str = Field(default="", max_length=120)
    categoryId: str | None = None
    clientRequestId: str | None = Field(default=None, max_length=64)


class StockItemUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    qty: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    unit: str | None = Field(default=None, min_length=1, max_length=16)
    unitPrice: float | None = Field(default=None, ge=0, allow_inf_nan=False)
    category: str | None = Field(default=None, max_length=120)
    categoryId: str | None = None


class StockCategoryCreateRequest(BaseModel):
    name: str
    parentId: str | None = None


class StockCategoryUpdateRequest(BaseModel):
    name: str | None = None
    parentId: str | None = None


class StockWriteOffRequest(BaseModel):
    qty: float = Field(gt=0)


class StockWriteOffPayload(BaseModel):
    id: str
    stockItemId: str | None = None
    stockItemName: str
    qty: float
    unit: str
    unitPrice: float
    totalCost: float
    source: str
    bookingId: str | None = None
    bookingService: str | None = None
    bookingClientName: str | None = None
    bookingDate: str | None = None
    bookingWorkerNames: str | None = None
    note: str | None = None
    createdAt: str


class IncomeCreateRequest(BaseModel):
    amount: Decimal = Field(ge=1, le=10_000_000, decimal_places=2)
    source: str = Field(min_length=1, max_length=255)
    note: str | None = None
    date: str  # DD.MM.YYYY
    resourceGroup: str = Field(default="wash", pattern=r"^(wash|detailing|general)?$")
    # T3: ключ идемпотентности, см. BookingCreateRequest.clientRequestId.
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("source")
    @classmethod
    def validate_source(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("source не может быть пустым или состоять только из пробелов")
        return stripped

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        parse_dmy(value)
        return value.strip()


class ExpenseCreateRequest(BaseModel):
    title: str
    amount: Decimal = Field(ge=1, le=10_000_000, decimal_places=2)
    category: str
    date: str
    note: str | None = None
    # Пусто = бюджетный расход без копилки; wash/detailing = зеркало в копилку;
    # general = расход общей копилки (зеркала нет, пара withdraw/repay хранит движение).
    resourceGroup: str = Field(default="wash", pattern=r"^(wash|detailing|general)?$")
    # T3: ключ идемпотентности, см. BookingCreateRequest.clientRequestId.
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        parse_dmy(value)
        return value.strip()


class PenaltyCreateRequest(BaseModel):
    workerId: str
    title: str = Field(min_length=1, max_length=160)
    reason: str = Field(min_length=1, max_length=1000)


class OwnerReminderDispatchRequest(BaseModel):
    targetDate: str | None = None
    force: bool = False


class DeliveryStatus(BaseModel):
    serverless: bool
    scheduledJobsConfigured: bool
    delayedJobsEnabled: bool
    lastQueueCheck: datetime | None
    lastQueueError: datetime | None
    telegramUpdatesPending: int
    telegramUpdatesFailed: int
    telegramConfigured: bool
    ownerChats: int
    pending: int
    failed: int
    oldestPendingSeconds: int | None
    lastReminderCheck: datetime | None
    lastReminderDelaySeconds: int | None
    lastReportSuccess: datetime | None


class OwnerReminderDispatchPayload(BaseModel):
    message: str
    targetDate: str
    clientReminders: int
    workerReminders: int
    telegramDelivered: int
    telegramQueued: int = 0
    telegramFailed: int = 0


class StaffLoginRequest(BaseModel):
    login: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class ChangePasswordRequest(BaseModel):
    currentPassword: str = Field(max_length=128)
    newPassword: str = Field(max_length=128)


class OwnerDatabaseResetPreviewPayload(BaseModel):
    ownersPreserved: int
    employeesDeleted: int
    clientsDeleted: int
    bookingsDeleted: int
    notificationsDeleted: int
    stockItemsDeleted: int
    expensesDeleted: int
    penaltiesDeleted: int
    servicesReset: int
    boxesReset: int
    scheduleReset: int
    settingsReset: int
    tableCounts: dict[str, int] = Field(default_factory=dict)


class OwnerDatabaseResetStartRequest(BaseModel):
    password: str


class OwnerDatabaseResetApproveRequest(BaseModel):
    requestId: str
    creatorCode: str
    confirmationPhrase: str


class OwnerDatabaseResetExecuteRequest(BaseModel):
    requestId: str


class OwnerDatabaseResetStartPayload(BaseModel):
    requestId: str
    creatorCodeExpiresAt: datetime
    confirmationPhrase: str
    preview: OwnerDatabaseResetPreviewPayload
    warnings: list[str]
    message: str


class OwnerDatabaseResetApprovePayload(BaseModel):
    requestId: str
    finalizeAfter: datetime
    preview: OwnerDatabaseResetPreviewPayload
    warnings: list[str]
    message: str


class OwnerDatabaseResetExecutePayload(BaseModel):
    message: str
    preview: OwnerDatabaseResetPreviewPayload


class ContentAboutPayload(BaseModel):
    text: str
    features: list[str] = []
    image: str = ""


class ContentServicePayload(BaseModel):
    title: str
    subtitle: str = ""
    description: str = ""
    price: str = ""
    features: list[str] = []
    image: str = ""
    accent: str = "#2563eb"
    category: str = ""


class ContentWorksPayload(BaseModel):
    title: str
    description: str = ""
    image_url: str = ""


class ContentStatsPayload(BaseModel):
    value: str = "4.9"
    label: str = "Средний рейтинг"


class ContentTitlePayload(BaseModel):
    before: str = "Ваш автомобиль заслуживает "
    highlight: str = "лучшего"
    after: str = " ухода"

    def to_full_title(self) -> str:
        return f"{self.before}{self.highlight}{self.after}"


class ContentHeroPayload(BaseModel):
    backgroundImage: str = ""
    badgeText: str = "ATMOSFERA ДЕТЕЙЛИНГ"
    title: ContentTitlePayload = ContentTitlePayload()
    subtitle: str = "Премиум мойка и детейлинг для безупречного блеска вашего авто."
    button1Text: str = "Наши услуги"
    button1Action: str = "services"
    button2Text: str = "Записаться"
    button2Action: str = "contact"
    stats: list[ContentStatsPayload] = [
        ContentStatsPayload(value="4.9", label="Средний рейтинг"),
        ContentStatsPayload(value="15 мин", label="Экспресс-мойка"),
        ContentStatsPayload(value="100%", label="Довольных клиентов"),
    ]


class ContentPayload(BaseModel):
    hero: ContentHeroPayload = ContentHeroPayload()
    about: ContentAboutPayload = ContentAboutPayload(text="")
    services: list[ContentServicePayload] = []
    works: list[ContentWorksPayload] = []


class ContactPayload(BaseModel):
    source: Literal["crm", "training", "carwash", "showcase"] = "crm"
    clientRequestId: str | None = Field(default=None, max_length=64)
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(default="", max_length=32)
    service: str = Field(default="", max_length=120)
    message: str = Field(default="", max_length=2000)


class ContactReceipt(BaseModel):
    id: str
    message: str = "Заявка принята"


ContactDelivery = Literal["none", "pending", "sent", "failed", "partial"]


class ContactItem(BaseModel):
    id: str
    createdAt: datetime
    source: str
    name: str
    phone: str
    service: str
    message: str
    delivery: ContactDelivery


class ContactPage(BaseModel):
    items: list[ContactItem]
    before: str | None


class ResetPasswordRequest(BaseModel):
    newPassword: str = Field(max_length=128)


class GenericMessage(BaseModel):
    message: str


class TelegramDeliveryResult(BaseModel):
    owner_id: str
    success: bool
    error: str | None = None


class TelegramBroadcastPayload(BaseModel):
    results: list[TelegramDeliveryResult]
    delivered: int
    failed: int


class OwnerExportDeliveryPayload(BaseModel):
    message: str
    fileName: str
    telegramSent: bool
    telegramChatId: str | None = None


class ShiftAttendancePayload(BaseModel):
    workerId: str
    workerName: str
    shiftCount: int
    shiftDates: list[str]  # DD.MM.YYYY, отсортированный по убыванию


JsonDict = dict[str, Any]



class ExpenseUpdateRequest(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    amount: Decimal | None = Field(default=None, ge=1, le=10_000_000, decimal_places=2)
    category: str | None = Field(default=None, max_length=100)
    date: str | None = None  # DD.MM.YYYY
    note: str | None = Field(default=None, max_length=1000)
    resourceGroup: str | None = Field(default=None, pattern=r"^(wash|detailing|general)?$")

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("title не может быть пустым или состоять только из пробелов")
        return stripped

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parse_dmy(value)
        return value.strip()

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> ExpenseUpdateRequest:
        if all(v is None for v in [self.title, self.amount, self.category, self.date, self.note, self.resourceGroup]):
            raise ValueError("Необходимо передать хотя бы одно поле для обновления")
        return self


class IncomeUpdateRequest(BaseModel):
    amount: Decimal | None = Field(default=None, ge=1, le=10_000_000, decimal_places=2)
    source: str | None = Field(default=None, min_length=1, max_length=255)
    note: str | None = Field(default=None, max_length=1000)  # явный null очищает поле
    date: str | None = None  # DD.MM.YYYY
    resourceGroup: str | None = Field(default=None, pattern=r"^(wash|detailing|general)?$")

    @field_validator("source")
    @classmethod
    def validate_source(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        if not stripped:
            raise ValueError("source не может быть пустым или состоять только из пробелов")
        return stripped

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str | None) -> str | None:
        if value is None:
            return None
        parse_dmy(value)
        return value.strip()

    @model_validator(mode="after")
    def require_at_least_one_field(self) -> IncomeUpdateRequest:
        # Use model_fields_set to detect explicitly provided fields (including null).
        # This allows {"note": null} to pass as a valid "clear note" request.
        if not self.model_fields_set:
            raise ValueError("Необходимо передать хотя бы одно поле для обновления")
        return self


class PiggyBankTransactionPayload(BaseModel):
    id: str
    bookingId: str | None = None
    amount: float
    transactionType: str
    purpose: str
    materialName: str | None = None
    materialCost: float | None = None
    date: str
    resourceGroup: str = "detailing"
    createdAt: datetime
    backdatedOn: str | None = None  # День фактического ввода, если позже даты учёта.
    bookingInfo: str | None = None
    bookingClientName: str | None = None
    bookingService: str | None = None
    bookingDate: str | None = None
    bookingTime: str | None = None
    bookingCar: str | None = None
    bookingPlate: str | None = None
    bookingPrice: float | None = None
    bookingStatus: str | None = None
    spentById: str | None = None
    spentByName: str | None = None
    # Откуда деньги: piggy — движение копилки, own — расход из личных средств
    # (в копилке не отражается, компенсация начислена через ЗП).
    source: str = "piggy"
    # id начисления компенсации в зарплате (только для source="own").
    payrollEntryId: str | None = None
    # ── Недельный остаток без учёта дохода ──
    # weekStart — суббота недели операции (ДД.ММ.ГГГГ).
    # weekStartBalance — остаток копилки своей группы на утро субботы
    #   (все операции/начисления строго до субботы).
    # weeklyBalance — weekStartBalance минус расходы недели своей группы
    #   с субботы по данную операцию включительно (доходы недели игнорируются):
    #   для всех групп учитываются отрицательные движения журнала, включая
    #   прямые расходы бюджета. Начисления за смены сами копилку не меняют.
    weekStart: str | None = None
    weekStartBalance: float | None = None
    weeklyBalance: float | None = None
    weeklyWithdrawn: float | None = None


class _PiggyOperationRequest(BaseModel):
    # Один ключ на форму. Пустое поле не должно попадать в уникальный индекс.
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("clientRequestId")
    @classmethod
    def normalize_request_key(cls, value: str | None) -> str | None:
        return (value or "").strip() or None


class PiggyBankWithdrawRequest(_PiggyOperationRequest):
    # bookingId опционален: снятие можно делать без привязки к записи,
    # указав копилку напрямую (resourceGroup).
    bookingId: str | None = None
    resourceGroup: str = Field(default="", pattern=r"^(wash|detailing|general)?$")
    materialName: str = Field(min_length=1, max_length=255)
    materialCost: Decimal = Field(ge=1, le=10_000_000, decimal_places=2)
    purpose: str = ""
    date: str
    # Откуда деньги: piggy — из копилки (списание баланса, с ЗП не связано),
    # own — личные средства (копилка не трогается; расход в бюджет +
    # компенсация в ЗП тому, кто потратил).
    source: str = Field(default="piggy", pattern=r"^(piggy|own)$")
    # materials — «Снять на материалы», other — «Снять на прочие расходы»
    # (legacy двухкнопочной формы; единая форма может не передавать).
    withdrawKind: str = Field(default="materials", pattern=r"^(materials|other)$")
    # Категория расхода бюджета (например «Материалы», «Химия»). Если не задана —
    # берётся по withdrawKind (Материалы / Прочие расходы).
    expenseCategory: str | None = Field(default=None, max_length=120)
    # Кто потратил: для source=own — получатель компенсации в ЗП,
    # для source=piggy — просто «кто взял» для истории (на зарплату не влияет).
    spentById: str | None = None
    spentByName: str | None = Field(default=None, max_length=120)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        parse_dmy(value)
        return value.strip()

    @field_validator("spentByName")
    @classmethod
    def validate_spent_by_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None


class PiggyBankAdjustRequest(_PiggyOperationRequest):
    resourceGroup: str = Field(pattern=r"^(wash|detailing|general)$")
    amount: Decimal = Field(ge=-10_000_000, le=10_000_000, decimal_places=2)
    purpose: str = ""
    date: str = ""

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        stripped = value.strip()
        if stripped:
            parse_dmy(stripped)
        return stripped


class PiggyBankDepositRequest(_PiggyOperationRequest):
    """Ручное внесение денег в копилку (владелец доложил наличные/перевод).

    Отдельная операция в истории (не корректировка): увеличивает баланс
    выбранной копилки, хранит примечание и дату внесения.
    """

    # Мойка или детейлинг — общая копилка пополняется через «Изменить сумму».
    resourceGroup: str = Field(pattern=r"^(wash|detailing)$")
    amount: Decimal = Field(gt=0, le=10_000_000, decimal_places=2)
    purpose: str = ""
    date: str = ""

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        stripped = value.strip()
        if stripped:
            parse_dmy(stripped)
        return stripped


class PiggyBankRepayRequest(_PiggyOperationRequest):
    # Возврат долга копилки человеку (копилка возвращает долг за покупку
    # на свои деньги): деньги УХОДЯТ из копилки наружу к человеку.
    # Создаёт: PiggyBankTransaction debt_repayment (−) + Expense +
    # PayrollEntry payout (реальная выплата, а не начисление bonus).
    workerId: str | None = None
    spentById: str | None = None
    spentByName: str | None = Field(default=None, max_length=120)
    amount: Decimal = Field(ge=Decimal("0.01"), le=10_000_000, decimal_places=2)
    date: str = ""
    note: str = ""
    resourceGroup: str = Field(default="", pattern=r"^(wash|detailing|general)?$")

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        stripped = (value or "").strip()
        if stripped:
            parse_dmy(stripped)
        return stripped


class PiggyBankWashBreakdown(BaseModel):
    selfServiceRevenue: float = 0
    selfServiceMaster: float = 0
    selfServicePiggy: float = 0
    classicRevenue: float = 0
    classicMaster: float = 0
    classicPiggy: float = 0
    totalRevenue: float = 0
    totalMaster: float = 0
    totalPiggy: float = 0
    washNetPiggy: float = 0
    # Доп. услуги отдельно от основной (своя копилка, не вместе с основной услугой)
    additionalRevenue: float = 0
    additionalMaster: float = 0
    additionalPiggy: float = 0


class PiggyBankDetailingBreakdown(BaseModel):
    detailingRevenue: float = 0
    detailingMaster: float = 0
    deposits24Percent: float = 0
    materialWithdrawals: float = 0
    materialRepayments: float = 0
    netPiggy: float = 0
    detailingExpenses: float = 0
    detailingIncomes: float = 0
    # Доп. услуги отдельно от основной (своя копилка, не вместе с основной услугой)
    additionalRevenue: float = 0
    additionalMaster: float = 0
    additionalPiggy: float = 0


class PiggyBankOwnPurchase(BaseModel):
    id: str
    title: str
    amount: float
    date: str
    resourceGroup: str


class PiggyBankSpenderDebt(BaseModel):
    spentById: str | None = None
    spentByName: str
    totalSpent: float = 0
    count: int = 0
    purchases: list[PiggyBankOwnPurchase] = Field(default_factory=list)


class PiggyNotCountedItem(BaseModel):
    """Строка блока «Не в копилке»: деньги, которых нет в балансе копилки,
    или проводка, добавленная задним числом после последней корректировки."""

    reason: Literal["unpaid", "cancelled", "after_adjust"]
    resourceGroup: str
    amount: float = 0
    bookingId: str | None = None
    txId: str | None = None
    date: str = ""
    time: str | None = None
    service: str | None = None
    clientName: str | None = None
    car: str | None = None
    price: float | None = None
    paymentType: str | None = None
    status: str | None = None
    purpose: str | None = None
    adjustDate: str | None = None
    createdAt: datetime | None = None


class PiggyPeriodSummary(BaseModel):
    """Остатки до и после периода. Движения сохраняют знак проводки."""

    opening: float
    byType: dict[str, float]
    closing: float
    current: float  # Весь журнал группы, независимо от фильтра дат.


class PiggyBankResponse(BaseModel):
    periodSummary: dict[str, PiggyPeriodSummary] = Field(default_factory=dict)
    serviceAccruals: dict[str, int] = Field(default_factory=dict)
    balance: float = 0
    transactions: list[PiggyBankTransactionPayload] = Field(default_factory=list)
    budgetMovements: list[PiggyBankTransactionPayload] = Field(default_factory=list)
    wash: PiggyBankWashBreakdown | None = None
    detailing: PiggyBankDetailingBreakdown | None = None
    masterDailyOutputs: float = 0
    washExpenses: float = 0
    washIncomes: float = 0
    detailingExpenses: float = 0
    detailingIncomes: float = 0
    remainingInPiggyBank: float = 0
    combinedBalance: float = 0
    generalNetPiggy: float = 0
    archives: list[WeeklyArchivePayload] = Field(default_factory=list)
    ownerProfitShares: list[OwnerProfitShareItem] = Field(default_factory=list)
    ownerProfitTotal: float = 0
    ownerProfitPaid: float = 0
    ownerProfitBalance: float = 0
    spenderDebts: list[PiggyBankSpenderDebt] = Field(default_factory=list)
    # «Не в копилке»: неоплаченные завершённые, оплаченные-но-отменённые,
    # добавленные задним числом после последней корректировки группы.
    notInPiggy: list[PiggyNotCountedItem] = Field(default_factory=list)
    # Маркер версии weekly-формулы (см. WEEKLY_FORMULA_VERSION в main.py).
    weeklyFormula: str = ""
    # ── Снимок текущей недели (суббота → сейчас, без учёта заработка недели) ──
    # currentWeekStart — суббота текущей недели (ДД.ММ.ГГГГ).
    # *WeekStartBalance — остаток своей копилки на утро субботы (та же
    #   методология, что карточка баланса).
    # *WeeklyWithdrawn — расходы с субботы по сегодня включительно.
    # *WeeklyBalance — остаток без заработка на нынешний момент
    #   (weekStartBalance − weeklyWithdrawn).
    currentWeekStart: str = ""
    washWeekStart: str | None = None
    washWeekStartBalance: float | None = None
    washWeeklyWithdrawn: float | None = None
    washWeeklyBalance: float | None = None
    detailingWeekStart: str | None = None
    detailingWeekStartBalance: float | None = None
    detailingWeeklyWithdrawn: float | None = None
    detailingWeeklyBalance: float | None = None
    generalWeekStart: str | None = None
    generalWeekStartBalance: float | None = None
    generalWeeklyWithdrawn: float | None = None
    generalWeeklyBalance: float | None = None
    combinedWeeklyBalance: float | None = None


class WeeklyArchivePayload(BaseModel):
    id: int
    weekStart: str
    weekEnd: str
    totalRevenue: float = 0
    totalIncome: float = 0
    totalExpense: float = 0
    bookingCount: int = 0
    incomeCount: int = 0
    expenseCount: int = 0
    piggyBankBalance: float = 0
    createdAt: datetime


class WalletResponse(BaseModel):
    weekStart: str
    weekEnd: str
    revenue: float = 0
    totalIncome: float = 0
    totalExpense: float = 0
    outsourceTotal: float = 0
    profit: float = 0
    bookingCount: int = 0
    incomes: list[IncomePayload] = Field(default_factory=list)
    expenses: list[ExpensePayload] = Field(default_factory=list)
    piggyBankBalance: float = 0
    archives: list[WeeklyArchivePayload] = Field(default_factory=list)


# --- Owner Profit Share schemas ---


class OwnerProfitShareItem(BaseModel):
    id: str
    payoutId: str | None = None
    paidAt: datetime | None = None
    bookingId: str
    service: str = ""
    clientName: str = ""
    clientPhone: str = ""
    date: str
    time: str = ""
    price: float = 0
    amount: float
    status: str
    createdAt: datetime
    workerName: str = ""
    car: str = ""
    plate: str = ""


class OwnerProfitShareSummary(BaseModel):
    ownerId: str
    ownerName: str
    totalAccrued: float = 0
    totalPaid: float = 0
    balanceToPay: float = 0
    # True, если владелец выполняет заказы как мастер (extra_roles содержит worker).
    worksAsMaster: bool = False
    shares: list[OwnerProfitShareItem] = Field(default_factory=list)


class OwnerMasterRoleRequest(BaseModel):
    worksAsMaster: bool


class OwnerSalaryDetailResponse(BaseModel):
    owners: list[OwnerProfitShareSummary] = Field(default_factory=list)
    totalAccrued: float = 0
    totalPaid: float = 0
    totalBalanceToPay: float = 0


class PayOwnerSalaryRequest(BaseModel):
    ownerId: str
    amount: Decimal = Field(ge=Decimal("0.01"), le=10_000_000, decimal_places=2)
    note: str = ""
    # Без выбора периода выплачиваются старейшие доли за всё время.
    period: SalaryPeriod = "all"
    dateFrom: str | None = None
    dateTo: str | None = None
    # Ключ идемпотентности выплаты владельцу: повторная отправка с тем же
    # ключом не создаёт вторую выплату, а возвращает результат первой.
    clientRequestId: str | None = Field(default=None, max_length=64)


class PayOwnerSalaryResponse(BaseModel):
    message: str
    payoutId: str
    expenseId: str
    newBalance: float


class OverrideEarnedRequest(BaseModel):
    overrideEarned: int | None = Field(default=None, ge=0, le=10_000_000)


class BookingHistoryItem(BaseModel):
    id: str
    date: str
    time: str
    service: str
    clientName: str
    car: str | None = None
    plate: str | None = None
    box: str
    price: int
    status: BookingStatus
    paymentType: str
    paymentSettled: bool = False
    workers: list[BookingWorkerPayload] = Field(default_factory=list)
    createdAt: datetime
    cancelReason: str = ""
    cancelComment: str = ""


class BookingTotalsWorkerItem(BaseModel):
    workerId: str
    workerName: str
    bookingCount: int = 0
    accruedFromBookings: int = 0
    baseSalary: int = 0
    shiftPayTotal: int = 0
    shiftCount: int = 0
    bonusTotal: int = 0
    adjustmentTotal: int = 0
    advanceTotal: int = 0
    deductionTotal: int = 0
    fineTotal: int = 0
    payoutTotal: int = 0
    totalAccrued: int = 0
    totalDeducted: int = 0
    balance: int = 0


class BookingTotalsOwnerItem(BaseModel):
    ownerId: str
    ownerName: str
    totalAccrued: float = 0
    totalPaid: float = 0
    bookingCount: int = 0

class BookingTotalsPiggyItem(BaseModel):
    resourceGroup: str
    amount: int = 0
    bookingCount: int = 0


class BookingHistoryTotals(BaseModel):
    workers: list[BookingTotalsWorkerItem] = Field(default_factory=list)
    owners: list[BookingTotalsOwnerItem] = Field(default_factory=list)
    piggy: list[BookingTotalsPiggyItem] = Field(default_factory=list)


class BookingMoneySplitWorkerItem(BaseModel):
    linkId: int
    workerId: str
    workerName: str
    percent: float = 0
    payType: str = "percent"
    fixedAmount: int | None = None
    earned: int = 0
    overrideEarned: int | None = None


class BookingMoneySplitOwnerItem(BaseModel):
    ownerId: str
    ownerName: str
    amount: float = 0
    status: str = "pending"
    shareId: str | None = None


class BookingPiggyTxItem(BaseModel):
    id: str
    amount: float
    transactionType: str
    purpose: str
    resourceGroup: str = ""
    date: str = ""


class BookingAdditionalServiceItem(BaseModel):
    name: str
    price: int
    priceMode: str = "add"
    duration: int = 0
    isOutsource: bool = False
    outsourceAmount: int | None = None


class BookingAsvcPiggyItem(BaseModel):
    name: str
    resourceGroup: str = ""
    amount: int = 0


class BookingAsvcWorkerItem(BaseModel):
    linkId: int
    workerId: str
    workerName: str
    percent: float = 0
    payType: str = "percent"
    fixedAmount: int | None = None
    earned: int = 0
    additionalServiceName: str = ""


class BookingMoneySplitDetail(BaseModel):
    id: str
    clientName: str
    clientPhone: str
    service: str
    serviceId: str
    date: str
    time: str
    box: str
    price: int
    status: BookingStatus
    paymentType: str
    paymentSettled: bool = False
    resourceGroup: str = ""
    mainPrice: int = 0
    mainOutsourceAmount: int = 0
    mainOutsourcerName: str = ""
    additionalServices: list[BookingAdditionalServiceItem] = Field(default_factory=list)
    additionalTotal: int = 0
    subtractTotal: int = 0
    splitBase: int = 0
    materialsCost: int = 0
    materialsCostAuto: int = 0
    materialsCostOverride: int | None = None
    net: int = 0
    masterTotal: int = 0
    masterTotalAuto: int = 0
    masterByWorker: dict[str, int] = Field(default_factory=dict)
    mainByWorker: dict[str, int] = Field(default_factory=dict)
    asvcByWorker: dict[str, int] = Field(default_factory=dict)
    asvcMasterPayTotal: int = 0
    asvcPiggyDeposits: list[BookingAsvcPiggyItem] = Field(default_factory=list)
    asvcOwnerExtra: int = 0
    asvcWorkers: list[BookingAsvcWorkerItem] = Field(default_factory=list)
    piggyDeposit: int = 0
    piggyDepositAuto: int = 0
    # Автоматические доли в целых рублях. Ручная сумма может содержать копейки.
    ownersTotal: int | float = Field(default=0, union_mode="left_to_right")
    ownersTotalAuto: int = 0
    ownerByOwner: dict[str, float] = Field(default_factory=dict)
    ownerByOwnerAuto: dict[str, int] = Field(default_factory=dict)
    masterPayType: str = ""
    masterPayValue: int = 0
    piggyPayType: str = ""
    piggyPayValue: int = 0
    piggyTarget: str = ""
    hasCustom: bool = False
    workers: list[BookingMoneySplitWorkerItem] = Field(default_factory=list)
    piggyTransactions: list[BookingPiggyTxItem] = Field(default_factory=list)
    ownerShares: list[BookingMoneySplitOwnerItem] = Field(default_factory=list)
    canEdit: bool = True


class BookingWorkerEarnedUpdate(BaseModel):
    linkId: int
    overrideEarned: int | None = Field(default=None, ge=0, le=10_000_000)


class BookingMoneySplitOwnerUpdate(BaseModel):
    ownerId: str
    amount: Decimal = Field(ge=0, le=10_000_000, decimal_places=2)


class BookingMoneySplitUpdateRequest(BaseModel):
    workers: list[BookingWorkerEarnedUpdate] = Field(default_factory=list)
    materialsCost: int | None = Field(default=None, ge=0, le=10_000_000)
    piggyDeposit: int | None = Field(default=None, ge=0, le=10_000_000)
    owners: list[BookingMoneySplitOwnerUpdate] = Field(default_factory=list)


# --- Archive (главная библиотека и картотека) schemas ---


class ArchiveBookingWorkerItem(BaseModel):
    workerId: str
    workerName: str
    percent: float = 0
    payType: str = "percent"
    fixedAmount: float | None = None
    earned: int = 0
    additionalServiceName: str | None = None


class ArchiveAdditionalServiceItem(BaseModel):
    name: str
    price: int
    priceMode: str = "add"
    isOutsource: bool = False
    outsourceAmount: int | None = None


class ArchiveBookingItem(BaseModel):
    id: str
    date: str
    time: str
    service: str
    clientName: str
    clientPhone: str = ""
    clientId: str | None = None
    car: str | None = None
    plate: str | None = None
    box: str
    price: int
    net: int = 0
    status: BookingStatus
    paymentType: str = ""
    paymentSettled: bool = False
    resourceGroup: str = ""
    masterTotal: int = 0
    piggyDeposit: int = 0
    ownersTotal: float = 0
    materialsCost: int = 0
    workers: list[ArchiveBookingWorkerItem] = Field(default_factory=list)
    asvcWorkers: list[ArchiveBookingWorkerItem] = Field(default_factory=list)
    additionalServices: list[ArchiveAdditionalServiceItem] = Field(default_factory=list)
    createdAt: datetime


class ArchivePayrollItem(BaseModel):
    workerId: str
    workerName: str
    bookingCount: int = 0
    accruedFromBookings: int = 0
    baseSalary: int = 0
    shiftPayTotal: int = 0
    shiftCount: int = 0
    bonusTotal: int = 0
    adjustmentTotal: int = 0
    advanceTotal: int = 0
    deductionTotal: int = 0
    fineTotal: int = 0
    payoutTotal: int = 0
    totalAccrued: int = 0
    totalDeducted: int = 0
    balance: int = 0


class ArchiveOwnerItem(BaseModel):
    ownerId: str
    ownerName: str
    totalAccrued: float = 0
    totalPaid: float = 0
    bookingCount: int = 0


class ArchiveSummary(BaseModel):
    revenue: int = 0
    net: int = 0
    totalIncome: float = 0
    totalExpense: float = 0
    profit: float = 0
    masterTotal: int = 0
    piggyDeposit: int = 0
    ownersAccrued: float = 0
    ownersPaid: float = 0
    bookingCount: int = 0
    incomeCount: int = 0
    expenseCount: int = 0
    piggyTxCount: int = 0


class ArchiveResponse(BaseModel):
    dateFrom: str = ""
    dateTo: str = ""
    summary: ArchiveSummary = Field(default_factory=ArchiveSummary)
    bookings: list[ArchiveBookingItem] = Field(default_factory=list)
    incomes: list[IncomePayload] = Field(default_factory=list)
    expenses: list[ExpensePayload] = Field(default_factory=list)
    piggyTransactions: list[PiggyBankTransactionPayload] = Field(default_factory=list)
    payroll: list[ArchivePayrollItem] = Field(default_factory=list)
    owners: list[ArchiveOwnerItem] = Field(default_factory=list)


# --- Money Flow (движение денег: приход → распределение → выплаты) ---

MONEY_FLOW_KINDS = ("in", "allocation", "out", "move")


class MoneyFlowDistributionWorkerItem(BaseModel):
    workerId: str
    workerName: str
    earned: int = 0


class MoneyFlowDistributionOwnerItem(BaseModel):
    ownerId: str | None = None
    ownerName: str
    amount: float = 0
    status: str = "pending"


class MoneyFlowDistribution(BaseModel):
    """Куда распределилась сумма записи: материалы → мастера → копилка → владельцы."""
    materialsCost: int = 0
    masterTotal: int = 0
    piggyDeposit: int = 0
    ownersTotal: float = 0
    outsourceTotal: int = 0
    workers: list[MoneyFlowDistributionWorkerItem] = Field(default_factory=list)
    owners: list[MoneyFlowDistributionOwnerItem] = Field(default_factory=list)


class MoneyFlowEntry(BaseModel):
    id: str
    kind: str  # in | allocation | out | move
    type: str  # booking_payment | booking_deposit_payment | booking_unpaid | income |
    # deposit_topup | deposit_adjust | expense | payout_worker | payout_owner | advance |
    # salary_bonus | salary_deduction | salary_fine | salary_adjustment | piggy_withdrawal |
    # piggy_adjust | piggy_repayment | piggy_deposit_return
    date: str
    time: str = ""
    title: str
    amount: float = 0  # всегда положительная сумма операции
    piggyAdjustmentAmount: float | None = None  # изменение остатка копилки со знаком
    counterparty: str = ""  # от кого пришли / кому выплачено
    method: str = ""  # cash | transfer | invoice | credit
    methodLabel: str = ""
    note: str = ""
    bookingId: str | None = None
    personId: str | None = None
    distribution: MoneyFlowDistribution | None = None
    createdAt: datetime | None = None


class MoneyFlowSummary(BaseModel):
    # Приход денег за период
    totalIn: float = 0
    bookingRevenue: int = 0  # выручка по завершённым оплаченным записям (наличные/перевод/счёт)
    otherIncome: float = 0  # прочие доходы (без внутренних зеркал зарплат)
    depositTopups: float = 0  # пополнения депозитов клиентов (предоплата)
    # Выплаты и расходы из кассы за период
    totalOut: float = 0
    workerPayouts: float = 0  # выплаты мастерам (расчёт зарплаты)
    ownerPayouts: float = 0  # выплаты владельцам из долей прибыли
    advances: float = 0  # авансы (деньги выданы сразу)
    expensesTotal: float = 0  # расходы (без зеркал премий/авансов)
    # Куда распределилась выручка по записям периода
    allocatedWorkers: int = 0
    allocatedPiggy: int = 0
    allocatedOwners: float = 0
    allocatedMaterials: int = 0
    allocatedOutsource: int = 0
    bookingCount: int = 0
    entryCount: int = 0
    # Баланс кассы за период: пришло − вышло
    cashBalance: float = 0


class MoneyFlowPersonItem(BaseModel):
    personId: str
    personName: str
    role: str  # worker | owner
    accrued: float = 0  # начислено / распределено
    paid: float = 0  # фактически выплачено
    balance: float = 0  # остаток к выплате


class MoneyFlowResponse(BaseModel):
    dateFrom: str = ""
    dateTo: str = ""
    summary: MoneyFlowSummary = Field(default_factory=MoneyFlowSummary)
    people: list[MoneyFlowPersonItem] = Field(default_factory=list)
    entries: list[MoneyFlowEntry] = Field(default_factory=list)


# --- Deposit (абонентские клиенты / цех малярка) ---

DEPOSIT_PLANS = {"fee", "washes", "per_wash", "unlimited"}


class DepositSubscriptionUpdateRequest(BaseModel):
    clientId: str = Field(min_length=1, max_length=64)
    depositActive: bool | None = None
    depositMonthly: int | None = Field(default=None, ge=0, le=100_000_000)
    depositStartMonth: str = ""
    depositPlan: str = ""
    depositWashesIncluded: int | None = Field(default=None, ge=0, le=100_000)
    depositWashesCarryover: bool | None = None
    depositMinBalance: int | None = Field(default=None, ge=0, le=100_000_000)
    depositBillingDay: int | None = Field(default=None, ge=1, le=31)
    depositWashPrice: int | None = Field(default=None, ge=0, le=100_000_000)

    @field_validator("depositStartMonth")
    @classmethod
    def validate_start_month(cls, value: str) -> str:
        value = value.strip()
        if value:
            parse_date_param("01." + value)
        return value

    @field_validator("depositPlan")
    @classmethod
    def validate_plan(cls, value: str) -> str:
        value = value.strip()
        if value and value not in DEPOSIT_PLANS:
            raise ValueError("Неизвестный тип абонемента")
        return value


class DepositAmountRequest(BaseModel):
    clientId: str = Field(min_length=1, max_length=64)
    date: str = ""
    note: str = Field(default="", max_length=255)
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        value = value.strip()
        if not value:
            return ""
        if not re.fullmatch(r"\d{2}\.\d{2}\.\d{4}", value):
            raise ValueError("Дата должна быть в формате ДД.ММ.ГГГГ")
        return parse_date_param(value).strftime("%d.%m.%Y")


class DepositTopUpRequest(DepositAmountRequest):
    amount: float = Field(ge=1, le=100_000_000)


class DepositAdjustRequest(DepositAmountRequest):
    amount: float = Field(ge=-100_000_000, le=100_000_000)


class DepositWashRequest(BaseModel):
    clientRequestId: str | None = Field(default=None, max_length=64)
    customService: bool = False
    clientId: str = Field(min_length=1, max_length=64)
    car: str = ""
    plate: str = ""
    plateType: str = "russian"
    price: float = Field(ge=1, le=10_000_000)
    date: str = ""
    time: str = ""
    duration: int = Field(default=30, ge=1)
    serviceId: str = ""
    service: str = ""
    workerId: str = ""
    workerName: str = ""
    workerPercent: int = Field(default=0, ge=0, le=100)

    @field_validator("time")
    @classmethod
    def normalize_wash_time(cls, value: str) -> str:
        return _normalize_booking_time(value.strip()) if value.strip() else ""

    @field_validator("date")
    @classmethod
    def normalize_wash_date(cls, value: str) -> str:
        return parse_date_param(value.strip()).strftime("%d.%m.%Y") if value.strip() else ""

    @model_validator(mode="after")
    def validate_vehicle(self) -> DepositWashRequest:
        if not self.car.strip() and not self.plate.strip():
            raise ValueError("Укажите марку авто или гос.номер")
        if self.car.strip():
            self.car = normalize_vehicle_name(self.car)
        if self.plate.strip():
            self.plate = normalize_plate(self.plate, self.plateType)
        return self


class DepositSettleRequest(BaseModel):
    clientId: str = Field(min_length=1, max_length=64)
    month: str
    # T5: ключ идемпотентности (естественный ключ — (client, month),
    # дубликат месяца отклоняется/возвращается существующим).
    clientRequestId: str | None = Field(default=None, max_length=64)

    @field_validator("month")
    @classmethod
    def validate_month(cls, value: str) -> str:
        if not re.fullmatch(r"(?:0[1-9]|1[0-2])\.\d{4}", value.strip()):
            raise ValueError("Месяц должен быть в формате ММ.ГГГГ")
        parse_date_param("01." + value.strip())
        return value.strip()


class DepositTransactionPayload(BaseModel):
    id: str
    clientId: str
    date: str
    transaction_type: str
    amount: float
    balance_after: float
    description: str = ""
    bookingId: str | None = None
    createdById: str | None = None
    createdAt: datetime
    car: str = ""
    plate: str = ""


class DepositMonthPayload(BaseModel):
    id: str
    clientId: str
    month: str
    subscription: float = 0
    washTotal: float = 0
    balanceAfter: float = 0
    carryoverWashes: int = 0
    closedAt: datetime | None = None


class DepositStats(BaseModel):
    totalTopUps: float = 0
    totalWashDebits: float = 0
    totalAdjustments: float = 0
    totalWashCount: int = 0
    avgWashPrice: float = 0
    monthsActive: int = 0
    startMonth: str = ""


class DepositMonthBreakdown(BaseModel):
    month: str
    washTotal: float = 0
    washCount: int = 0
    subscription: float = 0
    washLimit: int | None = None
    carriedWashes: int = 0
    topUp: float = 0
    adjust: float = 0
    closed: bool = False
    balanceStart: float = 0
    balanceAfter: float = 0


class DepositOverview(BaseModel):
    clientId: str
    clientName: str
    depositActive: bool
    depositMonthly: int = 0
    depositStartMonth: str = ""
    depositPlan: str = "fee"
    depositWashesIncluded: int = 0
    depositWashesCarryover: bool = False
    depositMinBalance: int = 0
    depositBillingDay: int = 1
    depositWashPrice: int = 0
    balance: float = 0
    monthLabel: str = ""
    monthWashTotal: float = 0
    monthWashCount: int = 0
    monthSubscription: float = 0
    monthPayable: float = 0
    planWashLimit: int = 0
    washesLeft: int = 0
    carriedWashes: int = 0
    needsTopUp: bool = False
    monthPending: bool = False
    stats: DepositStats = Field(default_factory=DepositStats)
    transactions: list[DepositTransactionPayload] = Field(default_factory=list)
    closedMonths: list[DepositMonthPayload] = Field(default_factory=list)
    monthRows: list[DepositMonthBreakdown] = Field(default_factory=list)


class DepositSummaryItem(BaseModel):
    clientId: str
    clientName: str
    depositMonthly: int = 0
    balance: float = 0
    active: bool = False
    depositPlan: str = "fee"
    monthLabel: str = ""
    monthWashCount: int = 0
    planWashLimit: int = 0
    washesLeft: int = 0
    needsTopUp: bool = False
    monthPending: bool = False
    startMonth: str = ""
    owners: list[ArchiveOwnerItem] = Field(default_factory=list)


# --- Data cleanup (выборочное удаление за период + корзина 30 дней) ---

DATA_CLEANUP_ENTITIES = (
    "bookings",
    "clients",
    "incomes",
    "expenses",
    "piggy",
    "payroll",
    "writeoffs",
    "notifications",
)

DATA_CLEANUP_ENTITY_DESCRIPTIONS: dict[str, str] = {
    "bookings": "Записи клиентов: брони, визиты, статусы и привязки мастеров. Уберутся из календаря, истории и расчётов. Вместе с записями уйдут начисления копилки по ним.",
    "clients": "Клиенты: карточки, телефоны, авто и депозиты. Сами записи при этом остаются, скрывается только карточка.",
    "incomes": "Доп. доходы: ручные поступления вне записей (пополнения, прочие).",
    "expenses": "Расходы: закупки, аренда и прочие траты вне зарплаты.",
    "piggy": "Копилка: очистится всё связанное за период — начисления и траты копилки, записи клиентов (Выручка/ЗП обнулятся) и зеркальные расходы. Не трогает: ручные Доходы/Расходы и Зарплату — для полного сброса таба выберите их тоже.",
    "payroll": "Зарплата: начисления, авансы, выплаты и удержания мастеров.",
    "writeoffs": "Списания склада: расход материалов (ручные и по записям).",
    "notifications": "Уведомления: служебные сообщения клиентам, админам и владельцам.",
}


class DataCleanupRequest(BaseModel):
    entities: list[str] = Field(min_length=1)
    mode: str = Field(default="range", pattern="^(range|older_than)$")
    dateFrom: str = ""
    dateTo: str = ""
    olderThanDays: int | None = Field(default=None, ge=1, le=3650)
    password: str = Field(default="", max_length=128)

    @field_validator("entities")
    @classmethod
    def validate_entities(cls, value: list[str]) -> list[str]:
        cleaned = sorted({str(v).strip() for v in value if str(v).strip()})
        if not cleaned:
            raise ValueError("Выберите хотя бы одну сущность")
        unknown = [v for v in cleaned if v not in DATA_CLEANUP_ENTITIES]
        if unknown:
            raise ValueError(f"Неизвестные сущности: {', '.join(unknown)}")
        return cleaned


class DataCleanupPreviewItem(BaseModel):
    entity: str
    title: str
    description: str
    count: int = 0


class DataCleanupPreviewPayload(BaseModel):
    mode: str = "range"
    dateFrom: str = ""
    dateTo: str = ""
    olderThanDays: int | None = None
    cutoffDate: str = ""
    expiresAt: datetime | None = None
    items: list[DataCleanupPreviewItem] = Field(default_factory=list)
    total: int = 0


class DataCleanupExecutePayload(BaseModel):
    batchId: str
    message: str = ""
    mode: str = "range"
    dateFrom: str = ""
    dateTo: str = ""
    olderThanDays: int | None = None
    expiresAt: datetime | None = None
    counts: dict[str, int] = Field(default_factory=dict)
    total: int = 0


class DataCleanupBatchPayload(BaseModel):
    id: str
    createdAt: datetime
    createdById: str | None = None
    mode: str = "range"
    dateFrom: str = ""
    dateTo: str = ""
    olderThanDays: int | None = None
    entities: list[str] = Field(default_factory=list)
    counts: dict[str, int] = Field(default_factory=dict)
    total: int = 0
    expiresAt: datetime | None = None
    restoredAt: datetime | None = None
    purgedAt: datetime | None = None
    status: str = "active"
    activeItems: int = 0
    restoredItems: int = 0


class TrashItemPayload(BaseModel):
    id: str
    batchId: str
    entityType: str
    entityTitle: str = ""
    entityId: str
    label: str = ""
    itemDate: str = ""
    deletedAt: datetime
    expiresAt: datetime | None = None
    daysLeft: int = 0


class TrashListPayload(BaseModel):
    items: list[TrashItemPayload] = Field(default_factory=list)
    total: int = 0


class TrashRestoreRequest(BaseModel):
    batchId: str | None = None
    itemIds: list[str] = Field(default_factory=list)


class TrashPurgeRequest(BaseModel):
    batchId: str | None = None
    itemIds: list[str] = Field(default_factory=list)
    password: str = Field(default="", max_length=128)


class AuditLogPayload(BaseModel):
    id: str
    createdAt: datetime
    actorId: str = ""
    actorRole: str = ""
    actorName: str | None = None
    action: str
    objectType: str | None = None
    objectId: str | None = None
    detail: str = ""
    canRestore: bool = False
    restoredAt: datetime | None = None


class AuditLogListPayload(BaseModel):
    items: list[AuditLogPayload] = Field(default_factory=list)
    total: int = 0


class PiggyCashCountRequest(BaseModel):
    """Фактический остаток кассы копилки на конец дня (карточка «Сверка по дням»)."""

    date: str = Field(min_length=8, max_length=16)
    resourceGroup: str = Field(min_length=1, max_length=64)
    amount: float = Field(ge=0)
    note: str = Field(default="", max_length=255)
