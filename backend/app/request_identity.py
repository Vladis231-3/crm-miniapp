"""Сопоставление повторного POST с первоначальной операцией без хранения тела запроса."""

from __future__ import annotations

import hashlib
import json
from typing import Any

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session


def request_identity(payload: BaseModel, session: dict) -> tuple[str | None, str | None]:
    raw = getattr(payload, "clientRequestId", None)
    if raw is None:
        return None, None  # совместимость со старыми версиями клиента
    key = raw.strip()
    if not key:
        raise HTTPException(422, "Пустой ключ операции")
    content = json.dumps(
        [type(payload).__name__, session["role"], session["actorId"],
         payload.model_dump(mode="json", exclude={"clientRequestId"})],
        sort_keys=True, ensure_ascii=False, separators=(",", ":"),
    )
    return key, hashlib.sha256(content.encode("utf-8")).hexdigest()


def check_replay(record: Any, fingerprint: str | None) -> None:
    # Старые операции не имеют отпечатка. Не угадываем их владельца или
    # содержимое и не создаём вторую запись при повторе такого ключа.
    if not fingerprint or record.op_fingerprint != fingerprint:
        raise HTTPException(409, "Ключ операции уже использован. Проверьте историю перед повтором.")
    if getattr(record, "deleted_at", None) is not None:
        raise HTTPException(409, "Первоначальная операция удалена. Проверьте историю.")


def lookup_saved(db: Session, model: Any, payload: BaseModel, session: dict):
    """Проверка результата после потери ответа. Запись и рассылка исключены."""
    key, fingerprint = request_identity(payload, session)
    if not key:
        raise HTTPException(422, "Не указан ключ операции.")
    current = db.scalar(select(model).where(model.op_key == key))
    if current is None:
        raise HTTPException(404, "Операция пока не найдена.")
    check_replay(current, fingerprint)
    return current
