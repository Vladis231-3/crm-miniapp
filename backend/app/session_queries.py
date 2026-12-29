"""Bound the versioned dashboard response without changing legacy clients."""

from datetime import date, timedelta

from fastapi import HTTPException
from sqlalchemy import case, func, or_, select, tuple_
from sqlalchemy.orm import Session

from .models import Client

INLINE_CLIENTS = 100


def client_directory():
    return (
        select(Client)
        .where(Client.deleted_at.is_(None))
        .order_by(Client.updated_at.desc(), Client.created_at.desc(), Client.id.desc())
    )


def client_count(db: Session) -> int:
    return db.scalar(select(func.count(Client.id)).where(Client.deleted_at.is_(None))) or 0


def directory_page(db: Session, after_id: str | None, limit: int):
    query = client_directory()
    if after_id is not None:
        anchor = db.get(Client, after_id)
        if anchor is None or anchor.deleted_at is not None:
            raise HTTPException(409, "Список клиентов изменился. Обновите его.")
        query = query.where(
            tuple_(Client.updated_at, Client.created_at, Client.id)
            < (anchor.updated_at, anchor.created_at, anchor.id)
        )
    rows = db.scalars(query.limit(limit + 1)).all()
    return rows[:limit], rows[limit - 1].id if len(rows) > limit else None


def dashboard_budget(query, model, today: date):
    """Week totals, seven-day charts and ten most recent entries including old ones."""
    raw = func.trim(model.date)
    key = case(
        (raw.like("____-__-__"), func.replace(raw, "-", "")),
        (raw.like("__.__.____"),
         func.substr(raw, 7, 4).concat(func.substr(raw, 4, 2)).concat(func.substr(raw, 1, 2))),
        else_=None,
    )
    # DD.MM.YYYY sorts incorrectly as a string across month/year boundaries.
    query = query.order_by(None).order_by(key.desc().nullslast(), model.created_at.desc(), model.id.desc())
    latest = query.with_only_columns(model.id).limit(10).correlate(None)
    return query.where(or_(
        model.id.in_(latest),
        key.is_(None),  # Keep legacy values the frontend can still parse.
        key.between((today - timedelta(days=34)).strftime("%Y%m%d"),
                    (today + timedelta(days=14)).strftime("%Y%m%d")),
    ))
