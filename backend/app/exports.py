from __future__ import annotations

import io
import os
from dataclasses import dataclass, field, replace
from datetime import date, datetime, timedelta
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal
from xml.sax.saxutils import escape

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors

from .booking_materials import is_material_expense, report_material_cost
from .date_utils import (
    business_timezone,
    parse_booking_wall_time,
    parse_date_param,
    validate_range,
)
from .finance import money as _dec_money
from .finance import money_int, period_profit, salary_base_for_period
from .piggy_reporting import in_piggy_period, period_balances, piggy_day


def _money2(value: object) -> float:
    """Деньги до копеек через Decimal (P2-20).

    round() даёт банковское округление и копит float-дрейф при суммировании —
    в xlsx-отчётах суммы расходились с CRM на копейки.
    """
    return float(_dec_money(value))

if TYPE_CHECKING:
    from sqlalchemy.orm import Session

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    LongTable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    TableStyle,
)

from .complaints import adjusted_booking_percent, as_utc, complaint_status_for_percent
from .models import (
    Booking,
    Client,
    DepositTransaction,
    Expense,
    Income,
    PayrollEntry,
    Penalty,
    PiggyBankTransaction,
    Service,
    StaffUser,
    StockItem,
)

ExportKind = Literal["report", "pdf"]

STATUS_LABELS = {

    "scheduled": "Запланировано",

    "in_progress": "В работе",

    "completed": "Завершено",

    "cancelled": "Отменено",

    "admin_review": "На уточнении админа",

}

PAYMENT_LABELS = {

    "cash": "Наличные",

    "transfer": "Перевод",

    "invoice": "По счёту",

    "credit": "В долг (депозит)",

}

PIGGY_TYPE_LABELS = {

    "deposit_24percent": "Начисление за услугу",

    "material_withdrawal": "Снятие на материалы",

    "other_withdrawal": "Снятие на прочие расходы",

    "material_repayment": "Возврат материалов",

    "debt_repayment": "Возврат долга копилки человеку",

    "deposit_return": "Возврат депозита",

    "month_return": "Закрытие месяца (возврат)",

    "adjust": "Корректировка",

    "manual_deposit": "Внесение в копилку",

    "expense": "Расход из копилки",
    "budget_expense": "Расход бюджета",
    "income": "Доход бюджета",

}

PIGGY_GROUP_LABELS = {

    "wash": "Мойка",

    "detailing": "Детейлинг",

    "general": "Общая",

}

MONTH_NAMES_RU = (
    "Январь",
    "Февраль",
    "Март",
    "Апрель",
    "Май",
    "Июнь",
    "Июль",
    "Август",
    "Сентябрь",
    "Октябрь",
    "Ноябрь",
    "Декабрь",
)





@dataclass(frozen=True)

class ExportMetric:

    label: str

    value: str





@dataclass(frozen=True)

class OwnerExportData:

    owner_name: str

    company_name: str

    generated_at: datetime

    period_from: str

    period_to: str

    metrics: list[ExportMetric]

    service_rows: list[list[Any]]

    payroll_rows: list[list[Any]]

    client_rows: list[list[Any]]

    booking_rows: list[list[Any]]

    expense_category_rows: list[list[Any]]

    expense_rows: list[list[Any]]

    stock_rows: list[list[Any]]

    complaint_rows: list[list[Any]]

    income_rows: list[list[Any]]

    piggy_rows: list[list[Any]] = field(default_factory=list)

    referral_rows: list[list[Any]] = field(default_factory=list)





@dataclass(frozen=True)

class GeneratedExport:

    file_name: str

    media_type: str

    content: bytes

    telegram_caption: str





ReportPeriod = Literal["daily", "weekly"]

ReportSegment = Literal["wash", "detailing"]





@dataclass(frozen=True)

class OwnerSummaryReport:

    title: str

    message: str
    piggy_summary: str = ""





@dataclass(frozen=True)

class OwnerSummaryContext:

    company_name: str

    generated_at: datetime

    period: ReportPeriod

    segment: ReportSegment

    period_label: str

    segment_label: str

    title: str

    filtered: list[tuple[Booking, Service | None]]





@dataclass(frozen=True)

class OwnerSummaryExportData:

    owner_name: str

    company_name: str

    title: str

    generated_at: datetime

    period_label: str

    segment_label: str

    metrics: list[ExportMetric]

    status_rows: list[list[Any]]

    payment_rows: list[list[Any]]

    day_rows: list[list[Any]]

    box_rows: list[list[Any]]

    service_rows: list[list[Any]]

    client_rows: list[list[Any]]

    worker_rows: list[list[Any]]

    booking_rows: list[list[Any]]

    action_rows: list[list[Any]]

    referral_rows: list[list[Any]] = field(default_factory=list)





def build_owner_summary_report(

    *,

    company_name: str,

    bookings: list[Booking],

    services: list[Service],

    expenses: list[Expense] | None = None,

    incomes: list[Income] | None = None,

    piggy_transactions: list[PiggyBankTransaction] | None = None,

    period: ReportPeriod,

    segment: ReportSegment,

    now: datetime | None = None,

) -> OwnerSummaryReport:

    context = _build_owner_summary_context(

        company_name=company_name,

        bookings=bookings,

        services=services,

        period=period,

        segment=segment,

        now=now,

    )

    filtered = context.filtered

    header = _summary_header(context)

    completed = [booking for booking, _service in filtered if booking.status == "completed"]

    scheduled = [booking for booking, _service in filtered if booking.status == "scheduled"]

    in_progress = [booking for booking, _service in filtered if booking.status == "in_progress"]

    admin_review = [booking for booking, _service in filtered if booking.status == "admin_review"]

    cancelled = [booking for booking, _service in filtered if booking.status == "cancelled"]

    revenue = sum(booking.price for booking in completed)

    avg_check = round(revenue / len(completed)) if completed else 0



    # Фильтруем расходы и доходы по тому же периоду что и записи

    period_start, period_end, _ = _summary_period_bounds(period, context.generated_at)



    start = period_start.date()
    end = period_end.date() - timedelta(days=1)

    def _in_period(date_str: str) -> bool:
        return in_piggy_period(date_str, start, end)

    period_expenses = [
        e for e in (expenses or []) if e.resource_group == segment and _in_period(e.date)
        and not is_material_expense(e)
    ]
    period_incomes = [i for i in (incomes or []) if i.resource_group == segment and _in_period(i.date)]
    piggy = period_balances(piggy_transactions or [], (segment,), start, end)[segment]
    if not (filtered or period_expenses or period_incomes or piggy.by_type):
        return OwnerSummaryReport(title=context.title, message=f"{header}\nЗаписей за выбранный период нет.")

    service_rollup: dict[str, dict[str, int | str]] = {}

    for booking, service in filtered:

        service_name = service.name if service is not None else booking.service

        row = service_rollup.setdefault(service_name, {"name": service_name, "total": 0, "completed": 0, "revenue": 0})

        row["total"] = int(row["total"]) + 1

        if booking.status == "completed":

            row["completed"] = int(row["completed"]) + 1

            row["revenue"] = int(row["revenue"]) + booking.price



    lines = [

        header,

        f"Всего записей: {len(filtered)}",

        f"Завершено: {len(completed)}",

        f"Активно: {len(scheduled) + len(in_progress)}",

        f"На уточнении админа: {len(admin_review)}",

        f"Отменено: {len(cancelled)}",

        f"Выручка: {_format_money(revenue)}",

        f"Средний чек: {_format_money(avg_check)}",

    ]

    if period_expenses:

        total_expenses = sum(e.amount for e in period_expenses)

        lines.append(f"Расходы: {_format_money(total_expenses)}")

    if period_incomes:

        total_incomes = sum(i.amount for i in period_incomes)

        lines.append(f"Доп. доходы: {_format_money(total_incomes)}")

    from .main import _booking_outsource_total

    outsource_total = sum(_booking_outsource_total(booking) for booking in completed)
    service_index = {service.id: service for service in services}
    materials_total = sum(report_material_cost(b, service_index) for b in completed)
    if materials_total:
        lines.append(f"Материалы по заказам: {_format_money(materials_total)}")
    if period_expenses or period_incomes or outsource_total or materials_total:

        total_exp = sum(e.amount for e in period_expenses)

        total_inc = sum(i.amount for i in period_incomes)

        profit = period_profit(revenue - outsource_total - materials_total, total_inc, total_exp)

        lines.append(f"Прибыль: {_format_money(profit)}")



    piggy_lines = []
    if piggy.by_type:
        piggy_lines = ["Копилка", f"  На начало периода: {_format_money(piggy.opening)}"]
        labels = [
            (("deposit_24percent",), "Начислено за услуги"),
            (("manual_deposit",), "Внесено в копилку"),
            (("deposit_return", "month_return"), "Возврат депозита"),
            (("material_withdrawal",), "Снято на материалы"),
            (("other_withdrawal",), "Снято на прочие расходы"),
            (("material_repayment",), "Возврат материалов"),
            (("debt_repayment",), "Возврат долга копилки"),
            (("expense", "budget_expense"), "Расходы бюджета"),
            (("income",), "Доходы бюджета"),
        ]
        for kinds, label in labels:
            total = sum(piggy.by_type.get(kind, Decimal(0)) for kind in kinds)
            if total:
                piggy_lines.append(f"  {label}: {'+' if total > 0 else ''}{_format_money(total)}")
        if "adjust" in piggy.by_type:
            adjustment = piggy.by_type["adjust"]
            piggy_lines.append(f"  Без корректировок периода: {_format_money(piggy.closing - adjustment)}")
            piggy_lines.append(f"  Корректировки: {'+' if adjustment > 0 else ''}{_format_money(adjustment)}")
        piggy_lines.append(f"  Баланс: {_format_money(piggy.closing)}")
        lines.extend(["", *piggy_lines])

    # откуда узнали — сводка по referral_source
    referral_rollup: dict[str, dict[str, int]] = {}
    for booking, _svc in filtered:
        src = (getattr(booking, "referral_source", None) or "").strip() or "Не указано"
        rec = referral_rollup.setdefault(src, {"total": 0, "revenue": 0})
        rec["total"] += 1
        if booking.status == "completed":
            rec["revenue"] += booking.price
    if referral_rollup:
        top_referrals = sorted(referral_rollup.items(), key=lambda x: (x[1]["revenue"], x[1]["total"]), reverse=True)
        lines.append("Откуда узнали:")
        for label, rec in top_referrals[:5]:
            lines.append(f"  {label}: {rec['total']} зап., {_format_money(rec['revenue'])}")



    top_services = sorted(

        service_rollup.values(),

        key=lambda item: (int(item["revenue"]), int(item["completed"]), int(item["total"]), str(item["name"])),

        reverse=True,

    )

    if top_services:

        lines.append("Топ услуг:")

        for index, row in enumerate(top_services[:3], start=1):

            lines.append(

                f"{index}. {row['name']} - {row['completed']} заверш., {_format_money(int(row['revenue']))}"

            )



    if admin_review:

        lines.append("Требуют закрытия администратором:")

        for booking in sorted(admin_review, key=_booking_sort_key, reverse=True)[:3]:

            lines.append(f"- {booking.client_name} - {booking.date} {booking.time} - {booking.service}")



    return OwnerSummaryReport(title=context.title, message="\n".join(lines), piggy_summary="\n".join(piggy_lines))





def build_owner_summary_export(

    *,

    owner: StaffUser,

    company_name: str,

    bookings: list[Booking],

    services: list[Service],

    penalties: list[Penalty] | None = None,

    piggy_transactions: list[PiggyBankTransaction] | None = None,

    period: ReportPeriod,

    segment: ReportSegment,

    now: datetime | None = None,

    db: Session | None = None,

) -> GeneratedExport:
    data = prepare_owner_summary_export(
        company_name=company_name, bookings=bookings, services=services, penalties=penalties,
        period=period, segment=segment, now=now, db=db,
    )
    return render_owner_summary_export(data, owner, period, segment)


def prepare_owner_summary_export(
    *, company_name: str, bookings: list[Booking], services: list[Service],
    penalties: list[Penalty] | None, period: ReportPeriod, segment: ReportSegment,
    now: datetime | None, db: Session | None,
) -> OwnerSummaryExportData:
    context = _build_owner_summary_context(

        company_name=company_name,

        bookings=bookings,

        services=services,

        period=period,

        segment=segment,

        now=now,

    )

    return _build_owner_summary_export_data(

        owner_name="",

        context=context,

        penalties=penalties or [],
        services=services,

        db=db,

    )


def render_owner_summary_export(
    data: OwnerSummaryExportData, owner: StaffUser, period: ReportPeriod, segment: ReportSegment,
) -> GeneratedExport:
    data = replace(data, owner_name=owner.name.strip() or owner.login)
    slug = data.generated_at.strftime("%Y-%m-%d-%H%M")

    file_name = f"owner-summary-{period}-{segment}-{slug}.xlsx"

    metrics = {metric.label: metric.value for metric in data.metrics}

    caption = (

        f"{data.company_name}\n"

        f"{data.title}\n"

        f"Период: {data.period_label}\n"

        f"Выручка: {metrics.get('Выручка завершённых', '0 руб.')}\n"

        f"Всего записей: {metrics.get('Всего записей', '0')}\n"

        "Подробный Excel-файл во вложении."

    )

    return GeneratedExport(

        file_name=file_name,

        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

        content=_render_owner_summary_excel_report(data),

        telegram_caption=caption,

    )





def _build_owner_summary_context(

    *,

    company_name: str,

    bookings: list[Booking],

    services: list[Service],

    period: ReportPeriod,

    segment: ReportSegment,

    now: datetime | None = None,

) -> OwnerSummaryContext:

    generated_at = now or datetime.now(business_timezone())

    if generated_at.tzinfo is None:

        generated_at = generated_at.replace(tzinfo=business_timezone())

    period_start, period_end, period_title = _summary_period_bounds(period, generated_at)

    period_label = _summary_period_label(period_start, period_end)

    segment_label = "Мойка" if segment == "wash" else "Детейлинг"

    service_map = {service.id: service for service in services}



    filtered: list[tuple[Booking, Service | None]] = []

    for booking in bookings:

        booking_dt = _booking_datetime(booking)

        if booking_dt is None:

            continue

        booking_local = _as_local_datetime(booking_dt, generated_at)

        if booking_local < period_start or booking_local >= period_end:

            continue

        service = service_map.get(booking.service_id)

        if not _booking_matches_segment(booking, service, segment):

            continue

        filtered.append((booking, service))



    return OwnerSummaryContext(

        company_name=company_name.strip() or "ATMOSFERA",

        generated_at=generated_at,

        period=period,

        segment=segment,

        period_label=period_label,

        segment_label=segment_label,

        title=f"{period_title} отчёт по направлению: {segment_label}",

        filtered=filtered,

    )





def _summary_header(context: OwnerSummaryContext) -> str:

    return f"{context.company_name}\n{context.title}\nПериод: {context.period_label}"





def _build_owner_summary_export_data(

    *,

    owner_name: str,

    context: OwnerSummaryContext,
    services: list[Service] | None = None,

    penalties: list[Penalty] | None = None,

    db: Session | None = None,

) -> OwnerSummaryExportData:

    sorted_items = sorted(context.filtered, key=lambda item: _booking_sort_key(item[0]), reverse=True)

    bookings = [booking for booking, _service in sorted_items]

    completed = [booking for booking in bookings if booking.status == "completed"]

    scheduled = [booking for booking in bookings if booking.status == "scheduled"]

    in_progress = [booking for booking in bookings if booking.status == "in_progress"]

    admin_review = [booking for booking in bookings if booking.status == "admin_review"]

    cancelled = [booking for booking in bookings if booking.status == "cancelled"]

    open_value = sum(booking.price for booking in bookings if booking.status in {"scheduled", "in_progress", "admin_review"})

    revenue = sum(booking.price for booking in completed)

    avg_check = round(revenue / len(completed)) if completed else 0

    total_minutes = sum(booking.duration for booking in bookings)

    unique_clients = {

        booking.client_id or f"{booking.client_name}|{booking.client_phone}"

        for booking in bookings

    }

    unique_workers = {

        link.worker_id or link.worker_name

        for booking in bookings

        for link in booking.worker_links

    }



    # Build complaints_by_worker for adjusted percent calculation

    complaints_by_worker: dict[str, list[Penalty]] = {}

    for penalty in (penalties or []):

        complaints_by_worker.setdefault(penalty.worker_id, []).append(penalty)

    # Единый расчёт заработка мастеров (как на странице ЗП): сплит записи,
    # а не «цена × процент». Ленивый импорт — exports импортируется из main.
    earned_by_booking: dict[str, dict[str, int]] = {}
    if db is not None and completed:
        from .main import _booking_split_auto
        from .report_queries import load_split_catalog

        catalog = load_split_catalog(db, services)
        for _booking in completed:
            _split = _booking_split_auto(db, _booking, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
            earned_by_booking[_booking.id] = _split["master_by_worker"]

    unique_boxes = {booking.box.strip() for booking in bookings if booking.box.strip()}



    metrics = [

        ExportMetric("Всего записей", str(len(bookings))),

        ExportMetric("Завершено", str(len(completed))),

        ExportMetric("Запланировано", str(len(scheduled))),

        ExportMetric("В работе", str(len(in_progress))),

        ExportMetric("На уточнении админа", str(len(admin_review))),

        ExportMetric("Отменено", str(len(cancelled))),

        ExportMetric("Выручка завершённых", _format_money(revenue)),

        ExportMetric("Потенциал открытых записей", _format_money(open_value)),

        ExportMetric("Средний чек", _format_money(avg_check)),

        ExportMetric("Уникальных клиентов", str(len(unique_clients))),

        ExportMetric("Задействовано сотрудников", str(len(unique_workers))),

        ExportMetric("Задействовано боксов", str(len(unique_boxes))),

        ExportMetric("Общая загрузка, мин", str(total_minutes)),

        ExportMetric("Общая загрузка, ч", f"{round(total_minutes / 60, 1):.1f}"),

    ]



    status_rows: list[list[Any]] = []

    for status_key in ["completed", "scheduled", "in_progress", "admin_review", "cancelled"]:

        status_bookings = [booking for booking in bookings if booking.status == status_key]

        status_rows.append([

            STATUS_LABELS.get(status_key, status_key),

            len(status_bookings),

            sum(booking.price for booking in status_bookings),

            sum(booking.duration for booking in status_bookings),

            round((len(status_bookings) / len(bookings)) * 100) if bookings else 0,

        ])



    payment_rollup: dict[str, dict[str, int | str]] = {}

    for booking in bookings:

        payment_label = PAYMENT_LABELS.get(booking.payment_type, booking.payment_type or "Не указано")

        row = payment_rollup.setdefault(

            payment_label,

            {"label": payment_label, "total": 0, "completed": 0, "revenue": 0, "open_amount": 0},

        )

        row["total"] = int(row["total"]) + 1

        if booking.status == "completed":

            row["completed"] = int(row["completed"]) + 1

            row["revenue"] = int(row["revenue"]) + booking.price

        elif booking.status != "cancelled":

            row["open_amount"] = int(row["open_amount"]) + booking.price

    payment_rows = [

        [row["label"], row["total"], row["completed"], row["revenue"], row["open_amount"]]

        for row in payment_rollup.values()

    ]

    payment_rows.sort(key=lambda item: (item[3], item[1], item[0]), reverse=True)



    day_rollup: dict[str, dict[str, Any]] = {}

    box_rollup: dict[str, dict[str, Any]] = {}

    service_rollup: dict[str, dict[str, Any]] = {}

    client_rollup: dict[str, dict[str, Any]] = {}

    worker_rollup: dict[str, dict[str, Any]] = {}

    action_rows: list[list[Any]] = []

    booking_rows: list[list[Any]] = []



    for booking, service in sorted_items:

        booking_dt = _booking_datetime(booking)

        booking_key = booking.date

        booking_vehicle = " / ".join(part for part in [booking.car or "", booking.plate or ""] if part)

        service_category = (service.category if service is not None else "").strip() or "Без категории"

        worker_names = ", ".join(f"{link.worker_name} ({link.percent}%)" for link in booking.worker_links) or "Не назначены"



        day_row = day_rollup.setdefault(

            booking_key,

            {

                "date": booking.date,

                "sort_key": booking_dt or booking.created_at,

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "minutes": 0,

                "clients": set(),

                "boxes": set(),

            },

        )

        day_row["total"] += 1

        day_row["minutes"] += booking.duration

        day_row["clients"].add(booking.client_id or f"{booking.client_name}|{booking.client_phone}")

        if booking.box.strip():

            day_row["boxes"].add(booking.box.strip())

        if booking.status == "completed":

            day_row["completed"] += 1

            day_row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            day_row["active"] += 1

        elif booking.status == "admin_review":

            day_row["admin_review"] += 1

        elif booking.status == "cancelled":

            day_row["cancelled"] += 1



        box_row = box_rollup.setdefault(

            booking.box or "Не указан",

            {

                "name": booking.box or "Не указан",

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "minutes": 0,

                "last": None,

            },

        )

        box_row["total"] += 1

        box_row["minutes"] += booking.duration

        if booking.status == "completed":

            box_row["completed"] += 1

            box_row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            box_row["active"] += 1

        elif booking.status == "admin_review":

            box_row["admin_review"] += 1

        elif booking.status == "cancelled":

            box_row["cancelled"] += 1

        if booking_dt is not None and (box_row["last"] is None or booking_dt > box_row["last"]):

            box_row["last"] = booking_dt



        service_key = booking.service_id or booking.service

        service_row = service_rollup.setdefault(

            service_key,

            {

                "category": service_category,

                "name": service.name if service is not None else booking.service,

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "last": None,

            },

        )

        service_row["total"] += 1

        if booking.status == "completed":

            service_row["completed"] += 1

            service_row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            service_row["active"] += 1

        elif booking.status == "admin_review":

            service_row["admin_review"] += 1

        elif booking.status == "cancelled":

            service_row["cancelled"] += 1

        if booking_dt is not None and (service_row["last"] is None or booking_dt > service_row["last"]):

            service_row["last"] = booking_dt



        client_key = booking.client_id or f"{booking.client_name}|{booking.client_phone}"

        client_row = client_rollup.setdefault(

            client_key,

            {

                "name": booking.client_name,

                "phone": booking.client_phone,

                "vehicle": booking_vehicle,

                "referral": "",

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "first": None,

                "last": None,

            },

        )

        client_row["total"] += 1

        if booking.status == "completed":

            client_row["completed"] += 1

            client_row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            client_row["active"] += 1

        elif booking.status == "admin_review":

            client_row["admin_review"] += 1

        elif booking.status == "cancelled":

            client_row["cancelled"] += 1

        if booking_vehicle and not client_row["vehicle"]:

            client_row["vehicle"] = booking_vehicle

        _ref_src = (getattr(booking, "referral_source", None) or "").strip()

        if _ref_src and not client_row.get("referral"):

            client_row["referral"] = _ref_src

        if booking_dt is not None and (client_row["first"] is None or booking_dt < client_row["first"]):

            client_row["first"] = booking_dt

        if booking_dt is not None and (client_row["last"] is None or booking_dt > client_row["last"]):

            client_row["last"] = booking_dt



        for link in booking.worker_links:

            worker_key = link.worker_id or link.worker_name

            worker_row = worker_rollup.setdefault(

                worker_key,

                {

                    "name": link.worker_name or link.worker_id or "Не назначен",

                    "total": 0,

                    "completed": 0,

                    "active": 0,

                    "admin_review": 0,

                    "cancelled": 0,

                    "revenue": 0,

                    "earned": 0,

                    "minutes": 0,

                    "percent_total": 0,

                    "percent_count": 0,

                    "last": None,

                },

            )

            worker_row["total"] += 1

            worker_row["minutes"] += booking.duration

            worker_row["percent_total"] += link.percent

            worker_row["percent_count"] += 1

            if booking.status == "completed":

                worker_row["completed"] += 1

                worker_row["revenue"] += booking.price

                worker_earned_map = earned_by_booking.get(booking.id)

                if worker_earned_map is not None:

                    worker_row["earned"] += worker_earned_map.get(link.worker_id, 0)

                else:

                    worker_penalties = complaints_by_worker.get(link.worker_id, [])

                    percent = adjusted_booking_percent(

                        link.percent,

                        worker_penalties,

                        date_value=booking.date,

                        time_value=booking.time,

                        fallback=booking.created_at,

                    )

                    worker_row["earned"] += money_int(booking.price * percent / 100)

            elif booking.status in {"scheduled", "in_progress"}:

                worker_row["active"] += 1

            elif booking.status == "admin_review":

                worker_row["admin_review"] += 1

            elif booking.status == "cancelled":

                worker_row["cancelled"] += 1

            if booking_dt is not None and (worker_row["last"] is None or booking_dt > worker_row["last"]):

                worker_row["last"] = booking_dt



        if booking.status == "admin_review":

            action_rows.append([

                "Закрыть запись у администратора",

                STATUS_LABELS.get(booking.status, booking.status),

                booking.client_name,

                booking.service,

                f"{booking.date} {booking.time}",

                booking.box,

                worker_names,

            (getattr(booking, "referral_source", None) or "").strip() or "Не указано",

            (booking.notes or "").strip(),

            ])

        elif booking.status in {"scheduled", "in_progress"} and not booking.worker_links:

            action_rows.append([

                "Назначить мастера",

                STATUS_LABELS.get(booking.status, booking.status),

                booking.client_name,

                booking.service,

                f"{booking.date} {booking.time}",

                booking.box,

                worker_names,

                (booking.notes or "").strip(),

            ])



        booking_rows.append([

            _format_timestamp(booking.created_at),

            f"{booking.date} {booking.time}",

            STATUS_LABELS.get(booking.status, booking.status),

            booking.client_name,

            booking.client_phone,

            booking_vehicle,

            booking.service,

            service_category,

            booking.box,

            PAYMENT_LABELS.get(booking.payment_type, booking.payment_type),

            booking.duration,

            booking.price,

            worker_names,

            (booking.notes or "").strip(),

        ])



    day_rows = [

        [

            row["date"],

            row["total"],

            row["completed"],

            row["active"],

            row["admin_review"],

            row["cancelled"],

            row["revenue"],

            round(row["revenue"] / row["completed"]) if row["completed"] else 0,

            row["minutes"],

            len(row["clients"]),

            len(row["boxes"]),

        ]

        for row in day_rollup.values()

    ]

    day_rows.sort(key=lambda item: _parse_date_for_sort(item[0]))



    box_rows = [

        [

            row["name"],

            row["total"],

            row["completed"],

            row["active"],

            row["admin_review"],

            row["cancelled"],

            row["revenue"],

            round(row["revenue"] / row["completed"]) if row["completed"] else 0,

            row["minutes"],

            _format_datetime(row["last"]),

        ]

        for row in box_rollup.values()

    ]

    box_rows.sort(key=lambda item: (item[6], item[2], item[1], item[0]), reverse=True)



    service_rows = [

        [

            row["category"],

            row["name"],

            row["total"],

            row["completed"],

            row["active"],

            row["admin_review"],

            row["cancelled"],

            row["revenue"],

            round(row["revenue"] / row["completed"]) if row["completed"] else 0,

            _format_datetime(row["last"]),

        ]

        for row in service_rollup.values()

    ]

    service_rows.sort(key=lambda item: (item[7], item[3], item[2], item[1]), reverse=True)



    client_rows = [

        [

            row["name"],

            row["phone"],

            row["vehicle"],

            row.get("referral") or "Не указано",

            row["total"],

            row["completed"],

            row["active"],

            row["admin_review"],

            row["cancelled"],

            row["revenue"],

            _format_datetime(row["first"]),

            _format_datetime(row["last"]),

        ]

        for row in client_rollup.values()

    ]

    client_rows.sort(key=lambda item: (item[9], item[5], item[4], item[0]), reverse=True)



    worker_rows = [

        [

            row["name"],

            row["total"],

            row["completed"],

            row["active"],

            row["admin_review"],

            row["cancelled"],

            row["revenue"],

            row["earned"],

            round(row["percent_total"] / row["percent_count"]) if row["percent_count"] else 0,

            row["minutes"],

            _format_datetime(row["last"]),

        ]

        for row in worker_rollup.values()

    ]

    worker_rows.sort(key=lambda item: (item[7], item[6], item[1], item[0]), reverse=True)



        # referral aggregation for summary period
    referral_rollup_summary: dict[str, dict[str, Any]] = {}
    for booking, _svc in sorted_items:
        raw = (getattr(booking, "referral_source", None) or "").strip() or "Не указано"
        rec = referral_rollup_summary.setdefault(raw, {"source": raw, "total": 0, "completed": 0, "revenue": 0})
        rec["total"] += 1
        if booking.status == "completed":
            rec["completed"] += 1
            rec["revenue"] += booking.price
    referral_rows = [
        [r["source"], r["total"], r["completed"], r["revenue"], round(r["revenue"] / r["completed"]) if r["completed"] else 0]
        for r in referral_rollup_summary.values()
    ]
    referral_rows.sort(key=lambda item: (item[3], item[1], item[0]), reverse=True)

    return OwnerSummaryExportData(

        owner_name=owner_name,

        company_name=context.company_name,

        title=context.title,

        generated_at=context.generated_at,

        period_label=context.period_label,

        segment_label=context.segment_label,

        metrics=metrics,

        status_rows=status_rows,

        payment_rows=payment_rows,

        day_rows=day_rows,

        box_rows=box_rows,

        service_rows=service_rows,

        client_rows=client_rows,

        worker_rows=worker_rows,

        booking_rows=booking_rows,

        action_rows=action_rows,

        referral_rows=referral_rows,

    )





def _summary_period_bounds(period: ReportPeriod, current: datetime) -> tuple[datetime, datetime, str]:

    end_at = current.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)

    if period == "daily":

        return end_at - timedelta(days=1), end_at, "Ежедневный"

    days_since_saturday = (current.weekday() - 5) % 7

    start_at = end_at - timedelta(days=days_since_saturday + 1)

    return start_at, end_at, "Еженедельный"





def _summary_period_label(period_start: datetime, period_end: datetime) -> str:

    last_day = period_end - timedelta(days=1)

    if period_start.date() == last_day.date():

        return period_start.strftime("%d.%m.%Y")

    return f"{period_start.strftime('%d.%m.%Y')} - {last_day.strftime('%d.%m.%Y')}"





def _booking_matches_segment(booking: Booking, service: Service | None, segment: ReportSegment) -> bool:

    if service is not None and service.resource_group:
        return service.resource_group == segment
    if service is not None and service.category:

        category = service.category.strip().lower()

        if segment == "wash":

            return "мойк" in category

        return "детейл" in category



    fallback = booking.service.strip().lower()

    if segment == "wash":

        return "мойк" in fallback

    return "детейл" in fallback





def build_owner_export(

    *,

    kind: ExportKind,

    owner: StaffUser,

    company_name: str,

    bookings: list[Booking],

    expenses: list[Expense],

    penalties: list[Penalty],

    workers: list[StaffUser],

    stock_items: list[StockItem],

    services: list[Service],

    incomes: list[Income] | None = None,

    payroll_entries: list[PayrollEntry] | None = None,

    shift_pay_by_worker: dict[str, int] | None = None,

    piggy_transactions: list[PiggyBankTransaction] | None = None,
    piggy_opening: Decimal = Decimal(0),

    db: Session | None = None,

    salary_from: date | None = None,

    salary_to: date | None = None,
    include_base_salary: bool = True,

) -> GeneratedExport:

    data = _build_export_data(

        owner=owner,

        company_name=company_name,

        bookings=bookings,

        expenses=expenses,

        penalties=penalties,

        workers=workers,

        stock_items=stock_items,

        services=services,

        incomes=incomes or [],

        payroll_entries=payroll_entries or [],

        shift_pay_by_worker=shift_pay_by_worker or {},

        piggy_transactions=piggy_transactions or [],
        piggy_opening=piggy_opening,

        db=db,

        salary_from=salary_from,

        salary_to=salary_to,
        include_base_salary=include_base_salary,

    )

    slug = data.generated_at.strftime("%Y-%m-%d-%H%M")

    if kind == "report":

        return GeneratedExport(

            file_name=f"owner-report-{slug}.xlsx",

            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",

            content=_render_excel_report(data),

            telegram_caption=f"Подробный Excel-отчёт владельца {data.company_name}",

        )

    return GeneratedExport(

        file_name=f"owner-report-{slug}.pdf",

        media_type="application/pdf",

        content=_render_pdf_report(data),

        telegram_caption=f"Подробный PDF-отчёт владельца {data.company_name}",

    )



def build_piggy_bank_export(
    *,
    company_name: str,
    piggy_transactions: list[PiggyBankTransaction],
    date_from: str | None = None,
    date_to: str | None = None,
    resource_group: str | None = None,
    generated_at: datetime | None = None,
) -> GeneratedExport:
    """Отдельный Excel-отчёт по копилке.

    Листы: «Сводка» (балансы + динамика за период), «По месяцам» и «По неделям»
    (сравнительные таблицы с началом/концом периода, дельтами и балансом на конец),
    «Операции» (журнал операций с нарастающим балансом).
    resource_group — отчёт по одной копилке (wash/detailing/general), иначе по всем.
    Финансовая неделя — суббота–пятница, как в кошельке и архиве недель.
    """

    generated = generated_at or datetime.now(business_timezone())
    if generated.tzinfo is None:
        generated = generated.replace(tzinfo=business_timezone())

    bucket_filter = (resource_group or "").strip()
    if bucket_filter and bucket_filter != "all":
        piggy_transactions = [
            t for t in piggy_transactions if t.resource_group == bucket_filter
        ]
    bucket_label = PIGGY_GROUP_LABELS.get(bucket_filter, "")
    report_title = (
        f"Отчёт по копилке · {bucket_label}" if bucket_label else "Отчёт по копилке"
    )

    start_day, end_day = piggy_day(date_from), piggy_day(date_to)

    def _sort_key(tx: PiggyBankTransaction) -> tuple[date, datetime]:
        min_aware = datetime.min.replace(tzinfo=generated.tzinfo)
        tx_created = (
            _as_local_datetime(as_utc(tx.created_at), generated)
            if tx.created_at is not None
            else min_aware
        )
        return piggy_day(tx.date) or date.max, tx_created

    ordered = sorted(piggy_transactions, key=_sort_key)

    periods = period_balances(ordered, PIGGY_GROUP_LABELS, start_day, end_day)
    opening = sum((p.opening for p in periods.values()), Decimal(0))
    total_balance = sum((p.closing for p in periods.values()), Decimal(0))

    period_txs = [t for t in ordered if in_piggy_period(t.date, start_day, end_day)]

    def _period_sum(predicate: Any) -> Decimal:
        return sum((_dec_money(t.amount) for t in period_txs if predicate(t)), Decimal(0))

    deposits = _period_sum(lambda t: t.transaction_type == "deposit_24percent" and t.amount > 0)
    material_withdrawals = -_period_sum(
        lambda t: t.transaction_type == "material_withdrawal" and t.amount < 0
    )
    other_withdrawals = -_period_sum(
        lambda t: t.transaction_type == "other_withdrawal" and t.amount < 0
    )
    expense_outflows = -_period_sum(
        lambda t: t.transaction_type in ("expense", "budget_expense") and t.amount < 0
    )
    budget_incomes = _period_sum(lambda t: t.transaction_type == "income")
    repayments = _period_sum(
        lambda t: t.transaction_type == "material_repayment" and t.amount > 0
    )
    debt_repays = -_period_sum(
        lambda t: t.transaction_type == "debt_repayment" and t.amount < 0
    )
    deposit_returns = _period_sum(
        lambda t: t.transaction_type in ("deposit_return", "month_return") and t.amount > 0
    )
    adjustments = _period_sum(lambda t: t.transaction_type == "adjust")
    # Ручные внесения владельца («Внести в копилку») — отдельная строка, не корректировка.
    manual_deposits = _period_sum(
        lambda t: t.transaction_type == "manual_deposit" and t.amount > 0
    )
    period_delta = total_balance - opening

    def money(value: Decimal | float) -> str:
        return _money_text(value) + " ₽"

    def signed(value: Decimal | float) -> str:
        return ("+" if value >= 0 else "") + money(value)

    period_label = "весь период"
    if date_from and date_to:
        period_label = f"{date_from} — {date_to}"
    elif date_from:
        period_label = f"с {date_from}"
    elif date_to:
        period_label = f"по {date_to}"

    # ── Разбиение по календарным периодам (для сравнительных таблиц) ──
    period_dated = [(day, t) for t in period_txs if (day := piggy_day(t.date)) is not None]
    range_start, range_end = start_day, end_day
    if period_dated:
        if range_start is None:
            range_start = min(d for d, _ in period_dated)
        if range_end is None:
            range_end = max(d for d, _ in period_dated)

    def _month_buckets(start: date, end: date) -> list[tuple[str, date, date]]:
        buckets: list[tuple[str, date, date]] = []
        year, month = start.year, start.month
        while (year, month) <= (end.year, end.month):
            first = date(year, month, 1)
            next_first = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
            buckets.append(
                (f"{MONTH_NAMES_RU[month - 1]} {year}", first, next_first - timedelta(days=1))
            )
            year, month = next_first.year, next_first.month
        return buckets

    def _week_buckets(start: date, end: date) -> list[tuple[str, date, date]]:
        buckets: list[tuple[str, date, date]] = []
        week_start = start - timedelta(days=(start.weekday() - 5) % 7)  # суббота
        index = 1
        while week_start <= end:
            week_end = week_start + timedelta(days=6)
            buckets.append((f"Неделя {index}", week_start, week_end))
            week_start = week_end + timedelta(days=1)
            index += 1
        return buckets

    def _bucket_metrics(txs: list[PiggyBankTransaction]) -> dict[str, float]:
        metrics: dict[str, float] = {
            "count": 0,
            "deposits": 0.0,
            "repayments": 0.0,
            "deposit_returns": 0.0,
            "adjustments": 0.0,
            "manual_deposits": 0.0,
            "income": 0.0,
            "materials_out": 0.0,
            "other_out": 0.0,
            "expense_out": 0.0,
            "outcome": 0.0,
            "net": 0.0,
            "wash": 0.0,
            "detailing": 0.0,
            "rest": 0.0,
        }
        for t in txs:
            amount = float(t.amount)
            metrics["count"] += 1
            if amount >= 0:
                metrics["income"] += amount
            else:
                metrics["outcome"] += -amount
            tx_type = t.transaction_type
            if tx_type == "deposit_24percent" and amount > 0:
                metrics["deposits"] += amount
            elif tx_type == "material_repayment" and amount > 0:
                metrics["repayments"] += amount
            elif tx_type in ("deposit_return", "month_return") and amount > 0:
                metrics["deposit_returns"] += amount
            elif tx_type == "adjust":
                metrics["adjustments"] += amount
            elif tx_type == "manual_deposit" and amount > 0:
                metrics["manual_deposits"] += amount
            elif tx_type == "material_withdrawal" and amount < 0:
                metrics["materials_out"] += -amount
            elif tx_type == "other_withdrawal" and amount < 0:
                metrics["other_out"] += -amount
            elif tx_type in ("expense", "budget_expense") and amount < 0:
                metrics["expense_out"] += -amount
            metrics["net"] += amount
            if t.resource_group == "wash":
                metrics["wash"] += amount
            elif t.resource_group == "detailing":
                metrics["detailing"] += amount
            else:
                metrics["rest"] += amount
        return metrics

    def _comparison_rows(
        buckets: list[tuple[str, date, date]],
    ) -> list[list[Any]]:
        rows: list[list[Any]] = []
        previous_net: float | None = None
        # У последнего календарного месяца или недели конец может быть позже
        # выбранной даты. Остаток растёт только по видимым операциям.
        running = opening
        for label, b_start, b_end in buckets:
            bucket_txs = [t for d, t in period_dated if b_start <= d <= b_end]
            running += sum((_dec_money(t.amount) for t in bucket_txs), Decimal(0))
            m = _bucket_metrics(bucket_txs)
            delta: Any = "" if previous_net is None else _money2(m["net"] - previous_net)
            if previous_net in (None, 0):
                delta_pct = "—"
            else:
                delta_pct = (
                    f"{(m['net'] - previous_net) / abs(previous_net) * 100:+.1f}%"
                ).replace(".", ",")
            rows.append([
                label,
                b_start.strftime("%d.%m.%Y"),
                b_end.strftime("%d.%m.%Y"),
                m["count"],
                _money2(m["deposits"]),
                _money2(m["repayments"]),
                _money2(m["deposit_returns"]),
                _money2(m["adjustments"]),
                _money2(m["income"]),
                _money2(m["materials_out"]),
                _money2(m["other_out"]),
                _money2(m["expense_out"]),
                _money2(m["outcome"]),
                _money2(m["net"]),
                delta,
                delta_pct,
                _money2(running),
                _money2(m["wash"]),
                _money2(m["detailing"]),
                _money2(m["rest"]),
                (min(b_end, end_day) if end_day else b_end).strftime("%d.%m.%Y"),
            ])
            previous_net = m["net"]
        if buckets:
            grand = _bucket_metrics([t for _, t in period_dated])
            rows.append([
                "ИТОГО",
                buckets[0][1].strftime("%d.%m.%Y"),
                buckets[-1][2].strftime("%d.%m.%Y"),
                grand["count"],
                _money2(grand["deposits"]),
                _money2(grand["repayments"]),
                _money2(grand["deposit_returns"]),
                _money2(grand["adjustments"]),
                _money2(grand["income"]),
                _money2(grand["materials_out"]),
                _money2(grand["other_out"]),
                _money2(grand["expense_out"]),
                _money2(grand["outcome"]),
                _money2(grand["net"]),
                "",
                "—",
                _money2(total_balance),
                _money2(grand["wash"]),
                _money2(grand["detailing"]),
                _money2(grand["rest"]),
                (end_day or buckets[-1][2]).strftime("%d.%m.%Y"),
            ])
        return rows

    month_buckets = (
        _month_buckets(range_start, range_end)
        if range_start and range_end and range_start <= range_end
        else []
    )
    week_buckets = (
        _week_buckets(range_start, range_end)
        if range_start and range_end and range_start <= range_end
        else []
    )
    month_rows = _comparison_rows(month_buckets)
    week_rows = _comparison_rows(week_buckets)

    # Строка «ИТОГО» в сравнительных таблицах — последняя, её не учитываем
    month_net_rows = month_rows[:-1] if month_rows else []
    best_month = (
        max(month_net_rows, key=lambda row: row[13]) if month_net_rows else None
    )
    worst_month = (
        min(month_net_rows, key=lambda row: row[13]) if month_net_rows else None
    )

    summary_rows: list[list[Any]] = [
        *(
            [[f"Баланс · {bucket_label}", money(total_balance)]]
            if bucket_label
            else [
                ["Баланс · Мойка", money(periods["wash"].closing)],
                ["Баланс · Детейлинг", money(periods["detailing"].closing)],
                ["Баланс · Общая", money(periods["general"].closing)],
                ["Общий баланс копилки", money(total_balance)],
            ]
        ),
        [],
        ["— За период —", ""],
        ["Период отчёта", period_label],
        ["На начало периода", money(opening)],
        ["Операций за период", str(len(period_txs))],
        ["Начисления за услуги", f"+{money(deposits)}"],
        ["Снято на материалы", f"-{money(material_withdrawals)}"],
        ["Снято на прочие расходы", f"-{money(other_withdrawals)}"],
        ["Снято на расходы бюджета", f"-{money(expense_outflows)}"],
        ["Поступления из бюджета", signed(budget_incomes)],
        ["Возврат долга человеку", signed(-debt_repays)],
        ["Возврат материалов", f"+{money(repayments)}"],
        ["Возврат депозита", f"+{money(deposit_returns)}"],
        ["Внесения в копилку вручную", signed(manual_deposits)],
        ["Без корректировок периода", money(total_balance - adjustments)],
        ["Корректировки", signed(adjustments)],
        ["На конец периода", money(total_balance)],
        ["Сальдо периода", signed(period_delta)],
        [],
        ["— Динамика за период —", ""],
        ["Изменение · Мойка", signed(periods["wash"].net)],
        ["Изменение · Детейлинг", signed(periods["detailing"].net)],
        ["Изменение · Общая и прочие", signed(periods["general"].net)],
        [
            "Среднемесячное сальдо",
            money(period_delta / len(month_buckets)) if month_buckets else "—",
        ],
        [
            "Средняя неделя (сб–пт), сальдо",
            money(period_delta / len(week_buckets)) if week_buckets else "—",
        ],
        [
            "Лучший месяц по сальдо",
            f"{best_month[0]} · {money(best_month[13])}" if best_month else "—",
        ],
        [
            "Худший месяц по сальдо",
            f"{worst_month[0]} · {money(worst_month[13])}" if worst_month else "—",
        ],
    ]

    workbook = Workbook()

    summary = workbook.active
    summary.title = "Сводка"
    summary.merge_cells("A1:D1")
    summary["A1"] = _neutralize_xlsx_value(company_name)
    summary["A2"] = report_title
    summary["A3"] = f"Период: {period_label}"
    summary["A4"] = f"Сформирован: {generated.strftime('%d.%m.%Y %H:%M')}"
    summary["A5"] = "Неделя в отчёте: суббота — пятница (как в кошельке)"
    summary["A6"] = "Показатель"
    summary["B6"] = "Значение"
    row_index = 7
    for row in summary_rows:
        if not row:
            row_index += 1
            continue
        summary.cell(row=row_index, column=1, value=_neutralize_xlsx_value(row[0]))
        summary.cell(row=row_index, column=2, value=_neutralize_xlsx_value(row[1]))
        row_index += 1
    _style_heading(summary, "A1", "A2", "A3", "A4", "A5")
    _style_table(summary, 6, 7, row_index - 1, 2)
    _autosize(summary)

    def _comparison_headers(
        period_label_ru: str,
        start_label: str,
        end_label: str,
        delta_label: str,
    ) -> list[str]:
        return [
            period_label_ru,
            start_label,
            end_label,
            "Операций",
            "Начисления за услуги",
            "Возврат материалов",
            "Возврат депозита",
            "Корректировки",
            "Поступило всего",
            "Снятие на материалы",
            "Снятие на прочие",
            "Расходы (бюджет)",
            "Списано всего",
            "Сальдо периода",
            delta_label,
            "Δ, %",
            "Баланс на конец периода",
            "Сальдо · Мойка",
            "Сальдо · Детейлинг",
            "Сальдо · Общая и прочие",
            "Баланс рассчитан по",
        ]

    comparison_currency_cols = {5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 17, 18, 19, 20}

    def _append_comparison_sheet(title: str, headers: list[str], rows: list[list[Any]]) -> None:
        _append_sheet(workbook, title, headers, rows, currency_cols=comparison_currency_cols)
        if rows:
            sheet = workbook[title]
            for cell in sheet[sheet.max_row]:
                cell.font = Font(bold=True)

    _append_comparison_sheet(
        "По месяцам",
        _comparison_headers("Месяц", "Начало месяца", "Конец месяца", "Δ к прошлому месяцу"),
        month_rows,
    )
    _append_comparison_sheet(
        "По неделям",
        _comparison_headers(
            "Неделя", "Начало недели (сб)", "Конец недели (пт)", "Δ к прошлой неделе"
        ),
        week_rows,
    )

    operation_rows: list[list[Any]] = []
    running = opening
    for tx in period_txs:
        running += _dec_money(tx.amount)
        operation_rows.append([
            tx.date,
            PIGGY_TYPE_LABELS.get(tx.transaction_type, tx.transaction_type),
            PIGGY_GROUP_LABELS.get(tx.resource_group, tx.resource_group),
            tx.purpose or "",
            tx.material_name or "",
            float(tx.amount),
            _money2(running),
            _as_local_datetime(as_utc(tx.created_at), generated).strftime("%d.%m.%Y") if tx.created_at else "",
        ])

    _append_sheet(
        workbook,
        "Операции",
        ["Дата учёта", "Операция", "Копилка", "Назначение", "Материал / статья", "Сумма",
         "Баланс после", "Дата внесения"],
        operation_rows,
        currency_cols={6, 7},
    )

    buffer = io.BytesIO()
    workbook.save(buffer)
    slug = generated.strftime("%Y-%m-%d-%H%M")
    file_prefix = f"piggy-bank-{bucket_filter}" if bucket_label else "piggy-bank-report"
    return GeneratedExport(
        file_name=f"{file_prefix}-{slug}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        content=buffer.getvalue(),
        telegram_caption=f"{report_title} {company_name} ({period_label})",
    )





def _build_export_data(

    *,

    owner: StaffUser,

    company_name: str,

    bookings: list[Booking],

    expenses: list[Expense],

    penalties: list[Penalty],

    workers: list[StaffUser],

    stock_items: list[StockItem],

    services: list[Service],

    incomes: list[Income],

    payroll_entries: list[PayrollEntry] | None = None,

    shift_pay_by_worker: dict[str, int] | None = None,

    piggy_transactions: list[PiggyBankTransaction] | None = None,
    piggy_opening: Decimal = Decimal(0),

    db: Session | None = None,

    # Строгий период оклада: как на странице ЗП (salary_base_for_period).
    # Без диапазона — полный месячный оклад (all-time отчёты, backward compat).
    salary_from: date | None = None,

    salary_to: date | None = None,
    include_base_salary: bool = True,

) -> OwnerExportData:

    # Ленивый импорт, чтобы избежать циклического импорта с main (main импортирует exports на верхнем уровне).
    from .main import (
        _booking_outsource_total,
        _booking_split_auto,
        is_fixed_master_service,
    )

    generated_at = datetime.now(business_timezone())

    bookings = sorted(bookings, key=_booking_sort_key, reverse=True)

    completed = [item for item in bookings if item.status == "completed"]

    in_progress = [item for item in bookings if item.status == "in_progress"]

    scheduled = [item for item in bookings if item.status == "scheduled"]

    cancelled = [item for item in bookings if item.status == "cancelled"]



    revenue = sum(item.price for item in completed)

    operating_expenses = [e for e in expenses if not is_material_expense(e)]
    total_expenses = sum(item.amount for item in operating_expenses)

    total_incomes = sum(i.amount for i in incomes)

    outsource_total = sum(_booking_outsource_total(booking) for booking in completed)
    materials_total = 0

    avg_check = round(revenue / len(completed)) if completed else 0

    completion_rate = round((len(completed) / len(bookings)) * 100) if bookings else 0

    cancellation_rate = round((len(cancelled) / len(bookings)) * 100) if bookings else 0

    stock_value = sum(item.qty * float(item.unit_price) for item in stock_items)



    booking_dates = [dt for item in bookings if (dt := _booking_datetime(item)) is not None]

    period_from = min(booking_dates).strftime("%d.%m.%Y %H:%M") if booking_dates else "Нет данных"

    period_to = max(booking_dates).strftime("%d.%m.%Y %H:%M") if booking_dates else "Нет данных"



    service_map = {service.id: service for service in services}

    service_fixed_map: dict[str, bool] = {}
    for _svc in services:
        service_fixed_map[_svc.id] = bool(_svc.is_fixed_master)
        service_fixed_map[_svc.name.strip().lower()] = bool(_svc.is_fixed_master)

    def _is_fixed_booking(booking: Booking) -> bool:
        # привязка строго по названию — "подготовка к полировке" всегда фиксированная
        if is_fixed_master_service(booking.service):
            return True
        if booking.service_id in service_fixed_map:
            return service_fixed_map[booking.service_id]
        return False

    service_rollup: dict[str, dict[str, Any]] = {}

    for booking in bookings:

        service = service_map.get(booking.service_id)

        key = booking.service_id or booking.service

        row = service_rollup.setdefault(

            key,

            {

                "category": service.category if service else "Без категории",

                "name": service.name if service else booking.service,

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "last": None,

            },

        )

        row["total"] += 1

        if booking.status == "completed":

            row["completed"] += 1

            row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            row["active"] += 1

        elif booking.status == "admin_review":

            row["admin_review"] += 1

        elif booking.status == "cancelled":

            row["cancelled"] += 1

        dt = _booking_datetime(booking)

        if dt and (row["last"] is None or dt > row["last"]):

            row["last"] = dt

    service_rows = [

        [

            row["category"], row["name"], row["total"], row["completed"], row["active"], row["admin_review"], row["cancelled"],

            row["revenue"], round(row["revenue"] / row["completed"]) if row["completed"] else 0,

            _format_datetime(row["last"]),

        ]

        for row in service_rollup.values()

    ]

    service_rows.sort(key=lambda item: (item[7], item[3], item[2], item[1]), reverse=True)



    complaints_by_worker: dict[str, list[Penalty]] = {worker.id: [] for worker in workers}

    for penalty in penalties:

        complaints_by_worker.setdefault(penalty.worker_id, []).append(penalty)

    # Единый расчёт заработка мастеров (как на странице ЗП): сплит записи,
    # а не «цена × процент». Сплиты считаем один раз на запись.
    earned_by_booking: dict[str, dict[str, int]] = {}
    if db is not None and completed:
        from .report_queries import SplitCatalog

        catalog = SplitCatalog(service_map, {item.id: item for item in stock_items})
        for _booking in completed:
            _split = _booking_split_auto(db, _booking, complaints_by_worker, allocate_owner_ids=False, catalog=catalog)
            earned_by_booking[_booking.id] = _split["master_by_worker"]
            materials_total += _split["materials_cost"]
    else:
        materials_total = sum(report_material_cost(b, service_map) for b in completed)
    profit = period_profit(revenue - outsource_total - materials_total, total_incomes, total_expenses)
    margin = round((profit / _dec_money(revenue + total_incomes)) * 100) if (revenue + total_incomes) else 0

    # Группируем ручные операции по сотруднику для точного расчёта баланса

    entries_by_worker: dict[str, list[PayrollEntry]] = {worker.id: [] for worker in workers}

    for entry in (payroll_entries or []):

        if entry.worker_id in entries_by_worker:

            entries_by_worker[entry.worker_id].append(entry)



    payroll_rows: list[list[Any]] = []

    total_payroll = 0

    total_overpaid = 0

    active_assignments = scheduled + in_progress

    for worker in workers:

        worker_completed = [
            booking for booking in completed
            if any(link.worker_id == worker.id for link in booking.worker_links)
            or any(
                alink.worker_id == worker.id
                for asvc in (booking.additional_services or [])
                for alink in asvc.worker_links
            )
        ]

        worker_active = [
            booking for booking in active_assignments
            if any(link.worker_id == worker.id for link in booking.worker_links)
            or any(
                alink.worker_id == worker.id
                for asvc in (booking.additional_services or [])
                for alink in asvc.worker_links
            )
        ]

        worker_penalties = complaints_by_worker.get(worker.id, [])

        earned = 0

        for booking in worker_completed:

            # earned_by_booking — это master_by_worker из сплита: он уже учитывает
            # ручную сумму и оплату доп-услуг (P2-14).
            worker_earned_map = earned_by_booking.get(booking.id)

            earned += worker_earned_map.get(worker.id, 0) if worker_earned_map else 0

        complaint_state = complaint_status_for_percent(worker.default_percent, worker_penalties)

        complaint_effect = "Без снижения"

        if complaint_state.reduction_active and complaint_state.reduction_until is not None:

            complaint_effect = f"До {_format_timestamp(complaint_state.reduction_until)}"



        # Учитываем ручные операции (премии, авансы, удержания, выплаты, корректировки)

        worker_entries = entries_by_worker.get(worker.id, [])

        bonus_total = sum(money_int(e.amount) for e in worker_entries if e.kind == "bonus")

        advance_total = sum(money_int(e.amount) for e in worker_entries if e.kind == "advance")

        deduction_total = sum(money_int(e.amount) for e in worker_entries if e.kind in ("deduction", "fine"))

        payout_total = sum(money_int(e.amount) for e in worker_entries if e.kind == "payout")

        adjustment_total = sum(money_int(e.amount) for e in worker_entries if e.kind == "adjustment")


        # Строго как на странице ЗП: оклад пропорционален периоду отчёта,
        # а не полный месячный при фильтре по датам.
        if not include_base_salary:
            period_base_salary = 0
        elif salary_from is not None and salary_to is not None:
            try:
                period_base_salary = money_int(
                    salary_base_for_period(
                        worker.salary_base, salary_from, salary_to, period="custom"
                    )
                )
            except ValueError:
                period_base_salary = money_int(worker.salary_base or 0)
        else:
            period_base_salary = money_int(worker.salary_base or 0)

        total_accrued = (

            earned

            + period_base_salary

            + (shift_pay_by_worker or {}).get(worker.id, 0)

            + bonus_total

            + max(adjustment_total, 0)

        )

        total_deducted = (

            advance_total + deduction_total + payout_total + max(-adjustment_total, 0)

        )

        balance = total_accrued - total_deducted

        if balance >= 0:

            total_payroll += balance

        else:

            total_overpaid += abs(balance)

        payroll_rows.append([

            worker.name,

            "Да" if worker.active else "Нет",

            worker.default_percent,

            period_base_salary,

            len(worker_completed),

            len(worker_active),

            earned,

            complaint_state.active_count,

            complaint_effect,

            balance,  # баланс = начислено - удержано/выдано

        ])

    payroll_rows.sort(key=lambda item: (item[9], item[6], item[0]), reverse=True)

    client_rollup: dict[str, dict[str, Any]] = {}

    for booking in bookings:

        key = booking.client_id or f"{booking.client_name}|{booking.client_phone}"

        row = client_rollup.setdefault(

            key,

            {

                "name": booking.client_name,

                "phone": booking.client_phone,

                "vehicle": "",

                "referral": "",

                "total": 0,

                "completed": 0,

                "active": 0,

                "admin_review": 0,

                "cancelled": 0,

                "revenue": 0,

                "first": None,

                "last": None,

            },

        )

        row["total"] += 1

        if booking.status == "completed":

            row["completed"] += 1

            row["revenue"] += booking.price

        elif booking.status in {"scheduled", "in_progress"}:

            row["active"] += 1

        elif booking.status == "admin_review":

            row["admin_review"] += 1

        elif booking.status == "cancelled":

            row["cancelled"] += 1

        vehicle = " / ".join(part for part in [booking.car or "", booking.plate or ""] if part)

        if vehicle and not row["vehicle"]:

            row["vehicle"] = vehicle

        referral_src = (getattr(booking, "referral_source", None) or "").strip()

        if referral_src and not row.get("referral"):

            row["referral"] = referral_src

        dt = _booking_datetime(booking)

        if dt and (row["first"] is None or dt < row["first"]):

            row["first"] = dt

        if dt and (row["last"] is None or dt > row["last"]):

            row["last"] = dt

    client_rows = [

        [row["name"], row["phone"], row["vehicle"], row.get("referral") or "Не указано", row["total"], row["completed"], row["active"], row["admin_review"], row["cancelled"], row["revenue"], _format_datetime(row["first"]), _format_datetime(row["last"])]

        for row in client_rollup.values()

    ]

    client_rows.sort(key=lambda item: (item[9], item[4], item[0]), reverse=True)



    expense_rollup: dict[str, list[Any]] = {}

    for expense in operating_expenses:

        cat_row = expense_rollup.setdefault(expense.category, [0, 0])

        cat_row[0] += 1

        cat_row[1] += expense.amount

    expense_category_rows = [

        [category, values[0], values[1], round((values[1] / total_expenses) * 100) if total_expenses else 0]

        for category, values in expense_rollup.items()

    ]

    expense_category_rows.sort(key=lambda item: (item[2], item[1], item[0]), reverse=True)

    expense_rows = [
        [e.date, e.category, e.title, e.amount,
         ("Списание со склада. В прибыли учтено по дате заказа. " if is_material_expense(e) else "") + (e.note or "").strip()]
        for e in sorted(expenses, key=lambda item: (item.created_at, item.date), reverse=True)
    ]



    stock_rows = [[item.category, item.name, item.qty, item.unit, item.unit_price, item.qty * float(item.unit_price), "Да" if item.qty <= 5 else "Нет"] for item in stock_items]

    stock_rows.sort(key=lambda item: (item[6] == "Да", item[5], item[1]), reverse=True)



    complaint_rows = []

    now = datetime.now(business_timezone())

    for penalty in sorted(penalties, key=lambda item: item.created_at, reverse=True):

        active_until = penalty.active_until or penalty.created_at


        if penalty.revoked_at is not None:

            status = "Снята"

        elif as_utc(active_until) <= now:

            status = "Истекла"

        else:

            status = "Активна"

        complaint_rows.append([

            penalty.worker.name if penalty.worker is not None else penalty.worker_id,

            penalty.title,

            penalty.reason,

            _format_timestamp(penalty.created_at),

            _format_timestamp(active_until),

            status,

            _format_timestamp(penalty.revoked_at),

        ])



    booking_rows = [

        [

            _format_timestamp(booking.created_at),

            _format_datetime(_booking_datetime(booking)),

            STATUS_LABELS.get(booking.status, booking.status),

            booking.client_name,

            booking.client_phone,

            " / ".join(part for part in [booking.car or "", booking.plate or ""] if part),

            booking.service,

            booking.box,

            PAYMENT_LABELS.get(booking.payment_type, booking.payment_type),

            booking.duration,

            booking.price,

            ", ".join(f"{link.worker_name} ({link.percent}%)" for link in booking.worker_links) or "Не назначены",

            (getattr(booking, "referral_source", None) or "").strip() or "Не указано",

            (booking.notes or "").strip(),

        ]

        for booking in bookings

    ]

    # Агрегация по источникам откуда узнал клиент
    referral_rollup: dict[str, dict[str, Any]] = {}
    for booking in bookings:
        raw_src = (getattr(booking, "referral_source", None) or "").strip() or "Не указано"
        rec = referral_rollup.setdefault(raw_src, {"source": raw_src, "total": 0, "completed": 0, "revenue": 0})
        rec["total"] += 1
        if booking.status == "completed":
            rec["completed"] += 1
            rec["revenue"] += booking.price
    referral_rows = [
        [row["source"], row["total"], row["completed"], row["revenue"], round(row["revenue"] / row["completed"]) if row["completed"] else 0]
        for row in referral_rollup.values()
    ]
    referral_rows.sort(key=lambda item: (item[3], item[1], item[0]), reverse=True)

    income_rows: list[list[Any]] = [

        [i.date, i.source, i.amount, i.note or ""]

        for i in incomes

    ]



    # Копилка за период, от старых операций к новым
    def _piggy_sort_key(tx: PiggyBankTransaction) -> tuple[date, datetime]:
        min_aware = datetime.min.replace(tzinfo=generated_at.tzinfo)
        tx_created = _as_local_datetime(as_utc(tx.created_at), generated_at) if tx.created_at is not None else min_aware
        return _parse_date_for_sort(tx.date or ""), tx_created

    piggy_tx_sorted = sorted(
        piggy_transactions or [],
        key=_piggy_sort_key,
    )
    piggy_rows: list[list[Any]] = []
    for tx in piggy_tx_sorted:
        booking_label = ""
        if tx.booking_id:
            found_booking = next((b for b in bookings if b.id == tx.booking_id), None)
            if found_booking is not None:
                booking_label = (
                    f"{found_booking.service} — {found_booking.client_name} ({found_booking.date})"
                )
            else:
                booking_label = f"Запись {tx.booking_id}"
        piggy_rows.append([
            tx.date,
            PIGGY_TYPE_LABELS.get(tx.transaction_type, tx.transaction_type),
            PIGGY_GROUP_LABELS.get(tx.resource_group, tx.resource_group),
            tx.purpose or "",
            tx.material_name or "",
            float(tx.amount),
            booking_label,
        ])
    piggy_balance_total = sum((_dec_money(t.amount) for t in piggy_tx_sorted), piggy_opening)



    metrics = [

        ExportMetric("Выручка", _format_money(revenue)),

        ExportMetric("Расходы", _format_money(total_expenses)),
        ExportMetric("Материалы по заказам", _format_money(materials_total)),

        ExportMetric("Доп. доходы", _format_money(total_incomes)),

        ExportMetric("Прибыль", _format_money(profit)),

        ExportMetric("Маржа", f"{margin}%"),

        ExportMetric("Средний чек", _format_money(avg_check)),

        ExportMetric("Всего записей", str(len(bookings))),

        ExportMetric("Завершено", str(len(completed))),

        ExportMetric("В работе", str(len(in_progress))),

        ExportMetric("Запланировано", str(len(scheduled))),

        ExportMetric("Отменено", str(len(cancelled))),

        ExportMetric("Конверсия в завершение", f"{completion_rate}%"),

        ExportMetric("Доля отмен", f"{cancellation_rate}%"),

        ExportMetric("К выплате сотрудникам", _format_money(total_payroll)),

        ExportMetric("К возврату (переплата)", _format_money(total_overpaid)),

        ExportMetric("Склад на сумму", _format_money(round(stock_value))),

        ExportMetric("Баланс копилки", _format_money(piggy_balance_total)),

        ExportMetric("Уникальных клиентов", str(len(client_rows))),

        ExportMetric("Активных жалоб", str(sum(1 for row in complaint_rows if row[5] == "Активна"))),

    ]



    return OwnerExportData(

        owner_name=owner.name.strip() or owner.login,

        company_name=company_name.strip() or "ATMOSFERA",

        generated_at=generated_at,

        period_from=period_from,

        period_to=period_to,

        metrics=metrics,

        service_rows=service_rows,

        payroll_rows=payroll_rows,

        client_rows=client_rows,

        booking_rows=booking_rows,

        expense_category_rows=expense_category_rows,

        expense_rows=expense_rows,

        stock_rows=stock_rows,

        complaint_rows=complaint_rows,

        income_rows=income_rows,

        piggy_rows=piggy_rows,

        referral_rows=referral_rows,

    )





def _render_excel_report(data: OwnerExportData) -> bytes:

    workbook = Workbook()

    summary = workbook.active

    summary.title = "Сводка"

    summary.merge_cells("A1:D1")

    summary["A1"] = _neutralize_xlsx_value(data.company_name)

    summary["A2"] = f"Владелец: {data.owner_name}"

    summary["A3"] = f"Сформирован: {data.generated_at.strftime('%d.%m.%Y %H:%M')}"

    summary["A4"] = f"Период записей: {data.period_from} — {data.period_to}"

    summary["A6"] = "Показатель"

    summary["B6"] = "Значение"

    for row_index, metric in enumerate(data.metrics, start=7):

        summary.cell(row=row_index, column=1, value=_neutralize_xlsx_value(metric.label))

        summary.cell(row=row_index, column=2, value=_neutralize_xlsx_value(metric.value))

    _style_heading(summary, "A1", "A2", "A3", "A4")

    _style_table(summary, 6, 7, 6 + len(data.metrics), 2)

    _autosize(summary)



    _append_sheet(workbook, "Услуги", ["Категория", "Услуга", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Средний чек", "Последняя запись"], data.service_rows, currency_cols={8, 9})

    _append_sheet(workbook, "Сотрудники", ["Сотрудник", "Активен", "%", "Оклад", "Завершено", "Активных задач", "Заработано", "Активные жалобы", "Эффект", "К выплате"], data.payroll_rows, currency_cols={4, 7, 10})

    _append_sheet(workbook, "Клиенты", ["Клиент", "Телефон", "Авто / номер", "Откуда узнал", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Первая запись", "Последняя запись"], data.client_rows, currency_cols={10})

    _append_sheet(workbook, "Реестр записей", ["Создана", "Запись на", "Статус", "Клиент", "Телефон", "Авто / номер", "Услуга", "Бокс", "Оплата", "Длительность", "Стоимость", "Сотрудники", "Откуда узнал", "Комментарий"], data.booking_rows, currency_cols={12})

    _append_sheet(workbook, "Расходы", ["Категория", "Операций", "Сумма", "Доля %"], data.expense_category_rows, currency_cols={3})

    _append_sheet(workbook, "Журнал расходов", ["Дата", "Категория", "Статья", "Сумма", "Примечание"], data.expense_rows, currency_cols={4})

    _append_sheet(workbook, "Склад", ["Категория", "Позиция", "Остаток", "Ед.", "Цена за ед.", "Стоимость", "Низкий остаток"], data.stock_rows, currency_cols={5, 6})

    _append_sheet(workbook, "Жалобы", ["Сотрудник", "Заголовок", "Причина", "Создана", "Активна до", "Статус", "Снята"], data.complaint_rows)

    if data.income_rows:

        _append_sheet(workbook, "Доп. доходы", ["Дата", "Источник", "Сумма", "Примечание"], data.income_rows, currency_cols={3})

    if data.piggy_rows:

        _append_sheet(workbook, "Копилка", ["Дата", "Операция", "Копилка", "Назначение", "Материал / статья", "Сумма", "Запись"], data.piggy_rows, currency_cols={6})

    if getattr(data, "referral_rows", None):

        _append_sheet(workbook, "Источники", ["Источник", "Всего записей", "Завершено", "Выручка", "Средний чек"], data.referral_rows, currency_cols={4, 5})



    buffer = io.BytesIO()

    workbook.save(buffer)

    return buffer.getvalue()





def _render_owner_summary_excel_report(data: OwnerSummaryExportData) -> bytes:

    workbook = Workbook()

    summary = workbook.active

    summary.title = "Сводка"

    summary.merge_cells("A1:D1")

    summary["A1"] = _neutralize_xlsx_value(data.company_name)

    summary["A2"] = data.title

    summary["A3"] = f"Владелец: {data.owner_name}"

    summary["A4"] = f"Период: {data.period_label}"

    summary["A5"] = f"Направление: {data.segment_label}"

    summary["A6"] = f"Сформирован: {data.generated_at.strftime('%d.%m.%Y %H:%M')}"

    summary["A8"] = "Показатель"

    summary["B8"] = "Значение"

    for row_index, metric in enumerate(data.metrics, start=9):

        summary.cell(row=row_index, column=1, value=_neutralize_xlsx_value(metric.label))

        summary.cell(row=row_index, column=2, value=_neutralize_xlsx_value(metric.value))

    _style_heading(summary, "A1", "A2", "A3", "A4", "A5", "A6")

    _style_table(summary, 8, 9, 8 + len(data.metrics), 2)

    _autosize(summary)



    _append_sheet(

        workbook,

        "Статусы",

        ["Статус", "Количество", "Сумма записей", "Минут", "Доля %"],

        data.status_rows,

        currency_cols={3},

    )

    _append_sheet(

        workbook,

        "Оплаты",

        ["Способ оплаты", "Всего", "Завершено", "Выручка", "Открытая сумма"],

        data.payment_rows,

        currency_cols={4, 5},

    )

    _append_sheet(

        workbook,

        "По дням",

        ["Дата", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Средний чек", "Минут", "Клиентов", "Боксов"],

        data.day_rows,

        currency_cols={7, 8},

    )

    _append_sheet(

        workbook,

        "По боксам",

        ["Бокс", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Средний чек", "Минут", "Последняя запись"],

        data.box_rows,

        currency_cols={7, 8},

    )

    _append_sheet(

        workbook,

        "Услуги",

        ["Категория", "Услуга", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Средний чек", "Последняя запись"],

        data.service_rows,

        currency_cols={8, 9},

    )

    _append_sheet(

        workbook,

        "Клиенты",

        ["Клиент", "Телефон", "Авто / номер", "Откуда узнал", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Первая запись", "Последняя запись"],

        data.client_rows,

        currency_cols={10},

    )

    _append_sheet(

        workbook,

        "Сотрудники",

        ["Сотрудник", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Заработано (% от услуг)", "Средний %", "Минут", "Последняя запись"],

        data.worker_rows,

        currency_cols={7, 8},

    )

    _append_sheet(

        workbook,

        "Реестр записей",

        ["Создана", "Запись на", "Статус", "Клиент", "Телефон", "Авто / номер", "Услуга", "Категория", "Бокс", "Оплата", "Длительность", "Стоимость", "Сотрудники", "Откуда узнал", "Комментарий"],

        data.booking_rows,

        currency_cols={12},

    )

    _append_sheet(

        workbook,

        "Требуют внимания",

        ["Что сделать", "Статус", "Клиент", "Услуга", "Когда", "Бокс", "Сотрудники", "Комментарий"],

        data.action_rows,

    )

    if getattr(data, "referral_rows", None):

        _append_sheet(

            workbook,

            "Источники",

            ["Источник", "Всего записей", "Завершено", "Выручка", "Средний чек"],

            data.referral_rows,

            currency_cols={4, 5},

        )

    buffer = io.BytesIO()

    workbook.save(buffer)

    return buffer.getvalue()





# OWASP CSV/Formula Injection: Excel выполняет содержимое ячейки как формулу,
# если текст начинается с = + - @ (а также Tab/CR). Свободный текст
# (заметки брони, названия/комментарии расходов, имена) попадает в xlsx
# напрямую, поэтому нейтрализуем его в единой точке — здесь.
_XLSX_FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _neutralize_xlsx_value(value: Any) -> Any:
    if not isinstance(value, str):
        return value
    if value[:1] in _XLSX_FORMULA_PREFIXES:
        return "'" + value
    return value


def _append_sheet(workbook: Workbook, title: str, headers: list[str], rows: list[list[Any]], *, currency_cols: set[int] | None = None) -> None:

    sheet = workbook.create_sheet(title)

    sheet.append(headers)

    if rows:

        for row in rows:

            sheet.append([_neutralize_xlsx_value(cell) for cell in row])

    else:

        sheet.append(["Нет данных", *([""] * (len(headers) - 1))])

    _style_table(sheet, 1, 2, sheet.max_row, len(headers), currency_cols=currency_cols)

    _autosize(sheet)





def _render_pdf_report(data: OwnerExportData) -> bytes:

    buffer = io.BytesIO()

    font_name = _pdf_font_name()

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle("OwnerTitle", parent=styles["Heading1"], fontName=font_name, fontSize=18, leading=22, textColor=colors.HexColor("#0B1226"))

    subtitle_style = ParagraphStyle("OwnerSubtitle", parent=styles["Normal"], fontName=font_name, fontSize=9, leading=11, textColor=colors.HexColor("#5B6470"))

    section_style = ParagraphStyle("OwnerSection", parent=styles["Heading2"], fontName=font_name, fontSize=12, leading=14, textColor=colors.HexColor("#0A84FF"))



    doc = SimpleDocTemplate(

        buffer,

        pagesize=landscape(A4),

        rightMargin=10 * mm,

        leftMargin=10 * mm,

        topMargin=10 * mm,

        bottomMargin=10 * mm,

        title=f"Подробный отчёт владельца {data.company_name}",

        author=data.owner_name,

    )



    story: list[Any] = [

        Paragraph(_escape(data.company_name), title_style),

        Spacer(1, 3),

        Paragraph(_escape(f"Владелец: {data.owner_name} · Сформирован: {data.generated_at.strftime('%d.%m.%Y %H:%M')} · Период записей: {data.period_from} — {data.period_to}"), subtitle_style),

        Spacer(1, 6),

        _pdf_table([["Показатель", "Значение"], *[[item.label, item.value] for item in data.metrics]], font_name, "#0A84FF"),

        Spacer(1, 8),

    ]



    _pdf_section(story, section_style, font_name, "Услуги и выручка", ["Категория", "Услуга", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Средний чек", "Последняя запись"], _format_rows(data.service_rows, currency_cols={8, 9}))

    _pdf_section(story, section_style, font_name, "Сотрудники и выплаты", ["Сотрудник", "Активен", "%", "Оклад", "Завершено", "Активных задач", "Заработано", "Активные жалобы", "Эффект", "К выплате"], _format_rows(data.payroll_rows, currency_cols={4, 7, 10}))

    _pdf_section(story, section_style, font_name, "Клиенты", ["Клиент", "Телефон", "Авто / номер", "Откуда узнал", "Всего", "Завершено", "Активно", "На уточнении", "Отменено", "Выручка", "Первая запись", "Последняя запись"], _format_rows(data.client_rows, currency_cols={9}))

    _pdf_section(story, section_style, font_name, "Расходы по категориям", ["Категория", "Операций", "Сумма", "Доля %"], _format_rows(data.expense_category_rows, currency_cols={3}))

    _pdf_section(story, section_style, font_name, "Журнал расходов", ["Дата", "Категория", "Статья", "Сумма", "Примечание"], _format_rows(data.expense_rows, currency_cols={4}))

    _pdf_section(story, section_style, font_name, "Склад", ["Категория", "Позиция", "Остаток", "Ед.", "Цена за ед.", "Стоимость", "Низкий остаток"], _format_rows(data.stock_rows, currency_cols={5, 6}))

    _pdf_section(story, section_style, font_name, "Жалобы", ["Сотрудник", "Заголовок", "Причина", "Создана", "Активна до", "Статус", "Снята"], data.complaint_rows)

    if getattr(data, "referral_rows", None):

        _pdf_section(story, section_style, font_name, "Откуда узнали", ["Источник", "Всего", "Завершено", "Выручка", "Средний чек"], _format_rows(data.referral_rows, currency_cols={4, 5}))

    if data.income_rows:

        _pdf_section(story, section_style, font_name, "Доп. доходы", ["Дата", "Источник", "Сумма", "Примечание"], _format_rows(data.income_rows, currency_cols={3}))

    _pdf_section(story, section_style, font_name, "Полный реестр записей", ["Создана", "Запись на", "Статус", "Клиент", "Телефон", "Авто / номер", "Услуга", "Бокс", "Оплата", "Длительность", "Стоимость", "Сотрудники", "Откуда узнал", "Комментарий"], _format_rows(data.booking_rows, currency_cols={12}))



    doc.build(story)

    return buffer.getvalue()





def _pdf_section(story: list[Any], section_style: ParagraphStyle, font_name: str, title: str, headers: list[str], rows: list[list[Any]]) -> None:

    story.append(Paragraph(title, section_style))

    story.append(Spacer(1, 3))

    table_rows = [headers, *([["Нет данных", *([""] * (len(headers) - 1))]] if not rows else rows)]

    story.append(_pdf_table(table_rows, font_name))

    story.append(Spacer(1, 8))





def _pdf_table(rows: list[list[Any]], font_name: str, header_color: str = "#0E1624") -> LongTable:

    normalized = [[Paragraph(_escape(str(cell)), _pdf_cell_style(font_name)) for cell in row] for row in rows]

    table = LongTable(normalized, repeatRows=1, hAlign="LEFT")

    table.setStyle(TableStyle([

        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(header_color)),

        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),

        ("FONTNAME", (0, 0), (-1, -1), font_name),

        ("FONTSIZE", (0, 0), (-1, -1), 7.5),

        ("LEADING", (0, 0), (-1, -1), 9),

        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F6F8FB")]),

        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#D7DEE7")),

        ("LEFTPADDING", (0, 0), (-1, -1), 4),

        ("RIGHTPADDING", (0, 0), (-1, -1), 4),

        ("TOPPADDING", (0, 0), (-1, -1), 3),

        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),

        ("VALIGN", (0, 0), (-1, -1), "TOP"),

    ]))

    return table





def _format_rows(rows: list[list[Any]], *, currency_cols: set[int]) -> list[list[Any]]:

    formatted: list[list[Any]] = []

    for row in rows:

        next_row = []

        for index, value in enumerate(row, start=1):

            if index in currency_cols and isinstance(value, (int, float)):

                next_row.append(_format_money(int(value)))

            elif value is None:

                next_row.append("")

            else:

                next_row.append(value)

        formatted.append(next_row)

    return formatted





def _style_heading(sheet, *cells: str) -> None:

    if cells:

        sheet[cells[0]].font = Font(size=16, bold=True, color="0B1226")

    for cell_name in cells[1:]:

        sheet[cell_name].font = Font(size=10, color="5B6470")





def _style_table(
    sheet, header_row: int, start_row: int, end_row: int, end_col: int, *,
    currency_cols: set[int] | None = None,
) -> None:

    header_fill = PatternFill(fill_type="solid", fgColor="0A84FF")

    header_font = Font(bold=True, color="FFFFFF")

    zebra_fill = PatternFill(fill_type="solid", fgColor="F6F8FB")

    thin = Side(style="thin", color="D7DEE7")

    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_alignment = Alignment(horizontal="center", vertical="center")
    text_alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    currency_alignment = Alignment(horizontal="right", vertical="center")

    for col in range(1, end_col + 1):

        cell = sheet.cell(row=header_row, column=col)

        cell.fill = header_fill

        cell.font = header_font

        cell.alignment = header_alignment

        cell.border = border

    for row in range(start_row, end_row + 1):

        for col in range(1, end_col + 1):

            cell = sheet.cell(row=row, column=col)

            if row % 2 == 0:

                cell.fill = zebra_fill

            cell.border = border

            if currency_cols and col in currency_cols:
                cell.number_format = '#,##0 "руб."'
                cell.alignment = currency_alignment
            else:
                cell.alignment = text_alignment





def _autosize(sheet) -> None:

    for column in sheet.columns:

        letter = get_column_letter(column[0].column)

        max_length = 0

        for cell in column:

            max_length = max(max_length, len("" if cell.value is None else str(cell.value)))

        sheet.column_dimensions[letter].width = min(max(max_length + 2, 12), 36)





@lru_cache(maxsize=1)

def _pdf_font_name() -> str:

    candidates = [

        str(Path(__file__).resolve().parent / "assets" / "fonts" / "NotoSans-Regular.ttf"),

        os.getenv("OWNER_EXPORT_FONT_PATH", ""),

        "C:/Windows/Fonts/arial.ttf",

        "C:/Windows/Fonts/calibri.ttf",

        "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf",

        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",

        "/usr/share/fonts/TTF/DejaVuSans.ttf",

        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",

        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",

    ]

    for raw_path in candidates:

        if not raw_path:

            continue

        candidate = Path(raw_path)

        if candidate.is_file():

            name = "OwnerExportFont"

            if name not in pdfmetrics.getRegisteredFontNames():

                pdfmetrics.registerFont(TTFont(name, str(candidate)))

            return name

    return "Helvetica"





@lru_cache(maxsize=1)

def _pdf_cell_style(font_name: str) -> ParagraphStyle:

    return ParagraphStyle("OwnerExportCell", fontName=font_name, fontSize=7.5, leading=9, textColor=colors.HexColor("#111827"))





def _booking_datetime(booking: Booking) -> datetime | None:
    return parse_booking_wall_time(booking.date, booking.time)


def _booking_sort_key(booking: Booking) -> tuple[datetime, datetime]:

    local_now = datetime.now(business_timezone())

    booking_dt = _booking_datetime(booking)

    primary = _as_local_datetime(booking_dt, local_now) if booking_dt is not None else _as_local_datetime(as_utc(booking.created_at), local_now)

    secondary = _as_local_datetime(as_utc(booking.created_at), local_now)

    return primary, secondary





def _as_local_datetime(value: datetime, reference: datetime) -> datetime:

    target_tz = reference.tzinfo

    if value.tzinfo is None:

        return value.replace(tzinfo=target_tz)

    return value.astimezone(target_tz)





def _parse_date_for_sort(value: str) -> date:
    return piggy_day(value) or date.max


def _format_datetime(value: datetime | None) -> str:

    if value is None:

        return ""

    local = value.astimezone(business_timezone()) if value.tzinfo is not None else value
    return local.strftime("%d.%m.%Y %H:%M")


def _format_timestamp(value: datetime | None) -> str:
    """SQLite возвращает сохранённые в UTC метки без смещения."""
    return _format_datetime(as_utc(value)) if value is not None else ""





def _money_text(value: float | Decimal) -> str:
    amount = _dec_money(value)
    return (f"{amount:,.2f}" if amount % 1 else f"{amount:,.0f}").replace(",", " ")


def _format_money(value: float | Decimal) -> str:
    return _money_text(value) + " руб."


def _escape(value: str) -> str:

    return escape(value).replace("\n", "<br/>")


DEPOSIT_TYPE_LABELS = {
    "topup": "Пополнение",
    "wash_deduction": "Мойка в долг",
    "month_return": "Закрытие месяца (возврат в копилку)",
    "adjust": "Корректировка",
}


def build_deposit_export(
    db: Any,
    client: Client,
    overview: Any,
) -> GeneratedExport:
    """Excel-экспорт депозита одного клиента (сводка, движения, разбивка по месяцам)."""

    plan_label_map = {
        "fee": "Фиксированная абонплата",
        "washes": "N моек включено",
        "per_wash": "Оплата за мойку",
        "unlimited": "Безлимит",
    }
    plan_label = plan_label_map.get(overview.depositPlan or "fee", "fee")

    def money(value: float) -> str:
        return f"{_money_text(value)} ₽"

    txn_rows = [
        [
            t.date,
            DEPOSIT_TYPE_LABELS.get(t.transaction_type, t.transaction_type),
            t.description or "",
            float(t.amount),
            float(t.balance_after),
        ]
        for t in (overview.transactions or [])
    ]

    summary_rows = [
        ["Клиент", client.name],
        ["Тип абонемента", plan_label],
        ["Баланс депозита", money(overview.balance)],
        ["Абонентская плата в месяц", money(overview.depositMonthly)],
        ["Старт абонемента", overview.depositStartMonth or "—"],
        ["День биллинга", overview.depositBillingDay or 1],
        ["Мойки за месяц, ₽", money(overview.monthWashTotal)],
        ["Моек за месяц, шт", overview.monthWashCount or 0],
        ["Лимит моек, шт", overview.planWashLimit or "—"],
        ["Остаток моек, шт", overview.planWashLimit and overview.washesLeft or "—"],
        ["Перенесено моек, шт", overview.carriedWashes or "—"],
        ["К доплате за месяц", money(overview.monthPayable)],
        ["Порог низкого баланса", money(overview.depositMinBalance)],
        ["Пополнения всего", money(overview.stats.totalTopUps)],
        ["Мойки всего, ₽", money(overview.stats.totalWashDebits)],
        ["Моек всего, шт", overview.stats.totalWashCount or 0],
        ["Средний чек, ₽", _money2(float(overview.stats.avgWashPrice or 0))],
        ["Месяцев с начала абонемента", overview.stats.monthsActive or 0],
    ]

    workbook = Workbook()
    summary = workbook.active
    summary.title = "Сводка"
    summary.append(["Показатель", "Значение"])
    for row in summary_rows:
        # Сводка депозита идёт мимо _append_sheet — нейтрализуем формулы сами.
        summary.append([_neutralize_xlsx_value(cell) for cell in row])
    _style_table(summary, 1, 2, summary.max_row, 2)
    _autosize(summary)

    _append_sheet(
        workbook,
        "Движения",
        ["Дата", "Тип", "Описание", "Сумма", "Остаток"],
        txn_rows,
        currency_cols={4, 5},
    )

    month_rows = [
        [
            row.month,
            "да" if row.closed else "нет",
            row.washCount or 0,
            (row.washLimit if row.washLimit else "—"),
            (row.carriedWashes if row.carriedWashes else "—"),
            money(row.washTotal),
            money(row.topUp),
            money(row.subscription),
            money(row.balanceAfter),
        ]
        for row in (overview.monthRows or [])
    ]
    _append_sheet(
        workbook,
        "По месяцам",
        ["Месяц", "Закрыт", "Моек, шт", "Лимит", "Перенос", "Мойки", "Пополнено", "Абонплата", "Остаток"],
        month_rows,
        currency_cols={6, 7, 8, 9},
    )

    buffer = io.BytesIO()
    workbook.save(buffer)
    return GeneratedExport(
        file_name=f"deposit-{client.id}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        content=buffer.getvalue(),
        telegram_caption=f"Депозит {client.name}: баланс {money(overview.balance)}",
    )


def build_deposit_export_all(
    db: Any,
    *,
    date_from: str | None = None,
    date_to: str | None = None,
) -> GeneratedExport:
    """Excel-экспорт по всем абонентным клиентам: сводка + движения за период."""

    from sqlalchemy import select

    start = parse_date_param(date_from) if date_from else None
    end = parse_date_param(date_to) if date_to else None
    if start and end:
        validate_range(start, end)

    active = (Client.deleted_at.is_(None), Client.deposit_active.is_(True))
    clients = db.execute(
        select(Client.id, Client.name, Client.deposit_plan, Client.deposit_monthly, Client.deposit_washes_included)
        .where(*active)
        .order_by(Client.name.asc())
    ).all()

    # Баланс считаем в Decimal за всю историю. Период ограничивает только лист движений.
    balances: dict[str, Decimal] = {}
    movements: dict[str, list[list[Any]]] = {}
    transactions = (
        select(
            DepositTransaction.client_id, DepositTransaction.date, Client.name,
            DepositTransaction.transaction_type, DepositTransaction.description,
            DepositTransaction.amount, DepositTransaction.balance_after,
        )
        .join(Client, Client.id == DepositTransaction.client_id)
        .where(*active)
        .order_by(DepositTransaction.created_at.asc())
        .execution_options(yield_per=512)
    )
    for t in db.execute(transactions):
        balances[t.client_id] = balances.get(t.client_id, Decimal(0)) + t.amount
        if not in_piggy_period(t.date, start, end):
            continue
        movements.setdefault(t.client_id, []).append(
            [
                t.date,
                t.name,
                DEPOSIT_TYPE_LABELS.get(t.transaction_type, t.transaction_type),
                t.description or "",
                float(t.amount),
                float(t.balance_after),
            ]
        )

    client_rows = []
    txn_rows: list[list[Any]] = []
    plan_labels = {
        "fee": "Абонплата",
        "washes": "N моек",
        "per_wash": "За мойку",
        "unlimited": "Безлимит",
    }
    for client in clients:
        plan = plan_labels.get(
            (client.deposit_plan or "").strip() or "fee", "Абонплата"
        )
        client_rows.append(
            [
                client.name,
                plan,
                client.deposit_monthly or 0,
                client.deposit_washes_included or 0,
                balances.get(client.id, Decimal(0)),
            ]
        )
        txn_rows.extend(movements.pop(client.id, []))

    workbook = Workbook()
    summary = workbook.active
    summary.title = "Клиенты"
    summary.append(
        ["Клиент", "Тип абонемента", "Абонплата в месяц", "Моек включено, шт", "Баланс"]
    )
    for row in client_rows:
        summary.append([_neutralize_xlsx_value(cell) for cell in row])
    _style_table(summary, 1, 2, summary.max_row, 5)
    _autosize(summary)

    _append_sheet(
        workbook,
        "Движения",
        ["Дата", "Клиент", "Тип", "Описание", "Сумма", "Остаток"],
        txn_rows,
        currency_cols={5, 6},
    )

    buffer = io.BytesIO()
    workbook.save(buffer)
    return GeneratedExport(
        file_name="deposits-all.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        content=buffer.getvalue(),
        telegram_caption="Депозит: все абонентные клиенты",
    )



