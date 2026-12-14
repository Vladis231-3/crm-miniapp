from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

WORKER_MAX_PERCENT = 100
COMPLAINT_THRESHOLD = 3
COMPLAINT_PERCENT_DEDUCTION = 10
COMPLAINT_DURATION_DAYS = 7
LOCAL_TIMEZONE = datetime.now().astimezone().tzinfo or UTC


@dataclass(frozen=True)
class ComplaintStatus:
    active_count: int
    reduction_active: bool
    reduction_until: datetime | None
    effective_percent: float


def as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def clamp_worker_percent(value: float) -> float:
    return max(0, min(float(value), WORKER_MAX_PERCENT))


def complaint_active_until(created_at: datetime) -> datetime:
    return as_utc(created_at) + timedelta(days=COMPLAINT_DURATION_DAYS)


def complaint_end_at(complaint: Any) -> datetime:
    revoked_at = getattr(complaint, "revoked_at", None)
    if revoked_at is not None:
        return as_utc(revoked_at)
    active_until = getattr(complaint, "active_until", None)
    if active_until is not None:
        return as_utc(active_until)
    return complaint_active_until(complaint.created_at)


def complaint_is_active_at(complaint: Any, at: datetime | None = None) -> bool:
    current = as_utc(at or datetime.now(UTC))
    starts_at = as_utc(complaint.created_at)
    ends_at = complaint_end_at(complaint)
    return starts_at <= current < ends_at


def complaint_status_for_percent(
    base_percent: float,
    complaints: Iterable[Any],
    *,
    at: datetime | None = None,
) -> ComplaintStatus:
    current = as_utc(at or datetime.now(UTC))
    active_end_times = sorted(
        complaint_end_at(item)
        for item in complaints
        if complaint_is_active_at(item, current)
    )
    active_count = len(active_end_times)
    reduction_active = active_count >= COMPLAINT_THRESHOLD
    reduction_until = active_end_times[active_count - COMPLAINT_THRESHOLD] if reduction_active else None
    effective_percent = clamp_worker_percent(base_percent)
    if reduction_active:
        effective_percent = max(0, effective_percent - COMPLAINT_PERCENT_DEDUCTION)
    return ComplaintStatus(
        active_count=active_count,
        reduction_active=reduction_active,
        reduction_until=reduction_until,
        effective_percent=effective_percent,
    )


def parse_booking_datetime(date_value: str, time_value: str) -> datetime | None:
    try:
        parsed = datetime.strptime(f"{date_value} {time_value}", "%d.%m.%Y %H:%M")
    except ValueError:
        return None
    return parsed.replace(tzinfo=LOCAL_TIMEZONE).astimezone(UTC)


def adjusted_booking_percent(
    assigned_percent: float,
    complaints: Iterable[Any],
    *,
    date_value: str,
    time_value: str,
    fallback: datetime | None = None,
) -> float:
    # Даже если все жалобы действовали в день визита, порог не достигнут.
    # Одноразовые итераторы не разворачиваем ради проверки длины.
    if isinstance(complaints, (list, tuple)) and len(complaints) < COMPLAINT_THRESHOLD:
        return clamp_worker_percent(assigned_percent)
    booking_at = parse_booking_datetime(date_value, time_value)
    effective_at = booking_at or as_utc(fallback or datetime.now(UTC))
    return complaint_status_for_percent(assigned_percent, complaints, at=effective_at).effective_percent
