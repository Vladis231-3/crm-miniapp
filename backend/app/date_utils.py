from __future__ import annotations

import os
from datetime import date, datetime, timedelta, timezone, tzinfo
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def business_timezone(name: str | None = None) -> tzinfo:
    selected = (name or os.getenv("APP_TIMEZONE") or "Europe/Moscow").strip()
    try:
        return ZoneInfo(selected)
    except (ZoneInfoNotFoundError, ValueError):
        return timezone(timedelta(hours=3))


def parse_dmy(value: str) -> date:
    """Strictly parse a real DD.MM.YYYY calendar date."""
    if not isinstance(value, str):
        raise TypeError("date must be DD.MM.YYYY")
    stripped = value.strip()
    parts = stripped.split(".")
    if len(parts) != 3 or any(not part.isdigit() for part in parts):
        raise ValueError("date must be DD.MM.YYYY")
    day, month, year = parts
    if len(day) != 2 or len(month) != 2 or len(year) != 4:
        raise ValueError("date must be DD.MM.YYYY")
    parsed = date(int(year), int(month), int(day))
    if parsed.strftime("%d.%m.%Y") != stripped:
        raise ValueError("date must be DD.MM.YYYY")
    return parsed


def parse_date_param(value: str) -> date:
    """Accept strict DD.MM.YYYY or ISO YYYY-MM-DD query dates."""
    try:
        return parse_dmy(value)
    except ValueError:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError("date must be DD.MM.YYYY or YYYY-MM-DD")
        return parsed


def parse_booking_wall_time(date_value: str, time_value: str) -> datetime | None:
    """Часы на табло филиала. Сравниваются с местным временем без смещения."""
    raw = f"{(date_value or '').strip()} {(time_value or '').strip()}"
    for fmt in ("%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(raw, fmt)  # noqa: DTZ007 — время расписания без часового пояса
        except ValueError:
            continue
    return None


def validate_range(date_from: date, date_to: date) -> None:
    if date_from > date_to:
        raise ValueError("date_from must not be after date_to")
