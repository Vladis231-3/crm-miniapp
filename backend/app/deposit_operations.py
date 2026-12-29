"""Общие проверки и фиксация депозитных операций."""

from __future__ import annotations

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Client, DepositTransaction, Service
from .record_integrity import lock_money_record
from .request_identity import check_replay
from .schemas import DepositWashRequest


def lock_client(db: Session, client_id: str, body_client_id: str) -> Client:
    if client_id != body_client_id:
        raise HTTPException(422, "Клиент в запросе не совпадает с выбранным абонентом.")
    lock_money_record(db, Client, client_id)
    client = db.get(Client, client_id, populate_existing=True)
    if client is None or client.deleted_at is not None:
        raise HTTPException(404, "Клиент не найден")
    return client


def require_active(client: Client) -> None:
    if not client.deposit_active:
        raise HTTPException(400, "Клиент не является абонентом депозита")


def replay_transaction(
    db: Session, key: str | None, fingerprint: str | None,
) -> DepositTransaction | None:
    if not key:
        return None
    txn = db.scalar(select(DepositTransaction).where(DepositTransaction.op_key == key))
    if txn is not None:
        check_replay(txn, fingerprint)
    return txn


def flush_transaction(db: Session, txn: DepositTransaction) -> DepositTransaction:
    """Конфликт одного ключа для разных клиентов возможен и после блокировки."""
    key, fingerprint = txn.op_key, txn.op_fingerprint
    try:
        db.flush()
    except IntegrityError:
        db.rollback()
        previous = replay_transaction(db, key, fingerprint)
        if previous is None:
            raise
        return previous
    return txn


def resolve_wash_service(db: Session, payload: DepositWashRequest) -> tuple[str, str]:
    name = payload.service.strip()
    if payload.serviceId:
        item = db.get(Service, payload.serviceId)
        if item is None or not item.active:
            raise HTTPException(422, "Выбранная услуга недоступна. Обновите список услуг.")
        return item.name, item.id
    if name and not payload.customService:
        # Старые клиенты отправляли только название. Unicode casefold нужен
        # для кириллицы и одинаково работает на SQLite и PostgreSQL.
        matches = [
            (title, key) for key, title in db.execute(
                select(Service.id, Service.name).where(Service.active.is_(True))
            ) if title.strip().casefold() == name.casefold()
        ]
        if len(matches) > 1:
            raise HTTPException(422, "Есть несколько услуг с таким названием. Выберите услугу из списка.")
        if matches:
            return matches[0]
    return name or "Мойка", ""
