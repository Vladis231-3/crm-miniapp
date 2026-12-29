"""Обратимый архив справочника. Доступ, напоминания и расчёты от него не зависят."""
from __future__ import annotations

import re
from datetime import UTC

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from .audit_log import log_action
from .models import Client, utc_now
from .record_integrity import lock_money_record
from .schemas import normalize_phone_digits


def change_archive(
    db: Session, client: Client, archived: bool, source: str, actor: dict | None = None,
) -> bool:
    """Атомарный переход с аудитом. Не меняем порядок карточек в справочнике."""
    if bool(client.archived_at) == archived:
        return False
    transition = update(Client).where(
        Client.id == client.id, Client.deleted_at.is_(None),
        Client.archived_at.is_(None) if archived else Client.archived_at == client.archived_at,
    )
    # Пока проверяли входящее обращение, сотрудник мог исправить привязку.
    if source == "contact":
        transition = transition.where(Client.phone == client.phone)
    if source == "telegram":
        transition = transition.where(Client.telegram_id == client.telegram_id)
    result = db.execute(
        transition.values(
            archived_at=utc_now() if archived else None, updated_at=Client.updated_at,
        ).execution_options(synchronize_session=False)
    )
    db.expire(client, ["archived_at"])
    if result.rowcount != 1:
        return False
    log_action(
        db, action="client.archive" if archived else "client.restore",
        session_data=actor, actor_role="system", object_type="client", object_id=client.id,
        detail=source,
    )
    return True


def _matches_number(value: str, digits: str) -> bool:
    try:
        return normalize_phone_digits(value) == digits
    except ValueError:
        return False


def phone_candidates(db: Session, phone: str, *, selected: Client | None = None) -> list[str]:
    """Достаточно двух разных карточек, чтобы отказаться от автоматической привязки."""
    try:
        target = normalize_phone_digits(phone)
    except ValueError:
        return []
    # Явный выбор сотрудника или уже проверенная привязка Telegram однозначны.
    if selected and selected.deleted_at is None and _matches_number(selected.phone, target):
        return [selected.id]
    matches: list[str] = []
    query = select(Client.id, Client.phone).where(
        Client.deleted_at.is_(None), Client.phone != "",
    ).execution_options(yield_per=500)
    with db.execute(query) as rows:
        for key, raw in rows:
            if _matches_number(raw, target):
                matches.append(key)
                if len(matches) == 2:
                    break
    return matches


def unique_phone_match(
    db: Session, phone: str, *, candidates: list[str] | None = None,
) -> Client | None:
    """Перед привязкой перечитываем карточку уже под блокировкой."""
    matches = candidates if candidates is not None else phone_candidates(db, phone)
    if len(matches) != 1:
        return None
    lock_money_record(db, Client, matches[0], allow_references=True)
    client = db.get(Client, matches[0], populate_existing=True)
    if client is None or client.deleted_at is not None or not _matches_number(client.phone, normalize_phone_digits(phone)):
        return None
    return client


def restore_contact(db: Session, phone: str) -> None:
    # Не привязываем номер и не выдаём посетителю сведения о карточке.
    if not re.fullmatch(r"\+?[0-9()\s.\-–—]+", phone):
        return
    if db.scalar(select(Client.id).where(
        Client.archived_at.is_not(None), Client.deleted_at.is_(None),
    ).limit(1)) is None:
        return
    client = unique_phone_match(db, phone)
    if client is not None:
        change_archive(db, client, False, "contact")


def restore_telegram(db: Session, event: dict) -> None:
    """Только новое входящее личное сообщение от уже привязанного Telegram."""
    message = event.get("message")
    if not isinstance(message, dict):
        return
    chat, sender = message.get("chat"), message.get("from")
    if not isinstance(chat, dict) or not isinstance(sender, dict):
        return
    if (
        chat.get("type") != "private" or not chat.get("id")
        or sender.get("id") != chat["id"] or sender.get("is_bot")
    ):
        return
    client = db.scalar(select(Client).where(
        Client.telegram_id == str(chat["id"]), Client.deleted_at.is_(None), Client.archived_at.is_not(None),
    ))
    if client is None:
        return
    stamp = message.get("date")
    archived = client.archived_at
    if stamp is not None and not isinstance(stamp, int):
        return
    if stamp is not None and archived is not None:
        archived = archived if archived.tzinfo else archived.replace(tzinfo=UTC)
        if stamp < int(archived.timestamp()):
            return
    change_archive(db, client, False, "telegram")
