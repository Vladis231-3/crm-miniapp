"""Приём входящих заявок. Сохранение и постановка в очередь атомарны."""

from __future__ import annotations

import html
from datetime import UTC
from uuid import uuid4

from fastapi import HTTPException
from sqlalchemy import and_, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .client_archive import restore_contact
from .models import ContactRequest, Notification, Outbox
from .outbox import STATUS_PENDING, STATUS_SENT, enqueue_tg_message
from .request_identity import check_replay, request_identity
from .schemas import (
    ContactDelivery,
    ContactItem,
    ContactPage,
    ContactPayload,
    ContactReceipt,
)


def _telegram_text(row: ContactRequest) -> str:
    lines = ["✉️ <b>Заявка с сайта</b>"]
    for field, value in (("Имя", row.name), ("Телефон", row.phone), ("Услуга", row.service)):
        if value:
            lines.append(f"<b>{field}:</b> {html.escape(value, quote=False)}")
    if row.message:
        # Не разрываем HTML-сущности при усечении. В CRM всегда есть полный текст.
        content = html.escape(row.message, quote=False)
        if len(content) + sum(map(len, lines)) > 3400:
            content = html.escape(row.message[:320], quote=False) + "… (полный текст в CRM)"
        lines.append("<b>Сообщение:</b> " + content)
    return "\n".join(lines)


def save_contact(
    db: Session, payload: ContactPayload, chat_ids: list[str],
) -> tuple[ContactReceipt, tuple[str, ...]]:
    if not payload.name.strip() or not (payload.phone.strip() or payload.message.strip()):
        raise HTTPException(422, "Укажите имя и телефон или сообщение.")
    key, fingerprint = request_identity(payload, {"role": "public", "actorId": "contact"})

    def replay() -> ContactReceipt | None:
        if not key:
            return None
        row = db.scalar(select(ContactRequest).where(ContactRequest.op_key == key))
        if row is None:
            return None
        check_replay(row, fingerprint)
        return ContactReceipt(id=row.id)

    if existing := replay():
        return existing, ()
    row = ContactRequest(
        id=f"lead-{uuid4().hex}", op_key=key, op_fingerprint=fingerprint,
        source=payload.source, name=payload.name.strip(), phone=payload.phone.strip(),
        service=payload.service.strip(), message=payload.message.strip(),
    )
    try:
        db.add(row)
        db.flush()
        restore_contact(db, row.phone)
        db.add(Notification(
            id=f"nt-{uuid4().hex}", recipient_role="owner", recipient_id=None,
            message=f"Новая заявка с сайта · {row.name}. Откройте «Заявки с сайта» в уведомлениях.",
        ))
        text = _telegram_text(row)
        jobs = tuple(
            job.id for chat_id in dict.fromkeys((value or "").strip() for value in chat_ids)
            if (job := enqueue_tg_message(db, chat_id, text, html=True)) is not None
        )
        row.delivery_ids = list(jobs)
        receipt = ContactReceipt(id=row.id)
        db.commit()
        return receipt, jobs
    except IntegrityError:
        db.rollback()
        if existing := replay():
            return existing, ()
        raise


def contact_page(db: Session, before: str | None, size: int = 25) -> ContactPage:
    query = select(ContactRequest)
    if before:
        anchor = db.get(ContactRequest, before)
        if anchor is None:
            raise HTTPException(404, "Страница больше недоступна.")
        query = query.where(or_(
            ContactRequest.created_at < anchor.created_at,
            and_(ContactRequest.created_at == anchor.created_at, ContactRequest.id < anchor.id),
        ))
    rows = db.scalars(query.order_by(
        ContactRequest.created_at.desc(), ContactRequest.id.desc(),
    ).limit(size + 1)).all()
    ids = {key for row in rows[:size] for key in row.delivery_ids}
    statuses = {
        job: value for job, value in db.execute(select(Outbox.id, Outbox.status).where(Outbox.id.in_(ids)))
    } if ids else {}

    items: list[ContactItem] = []
    for row in rows[:size]:
        states = {statuses.get(key) for key in row.delivery_ids}
        delivery: ContactDelivery
        if not states:
            delivery = "none"
        elif states == {STATUS_SENT}:
            delivery = "sent"
        elif STATUS_SENT in states:
            delivery = "partial"
        elif STATUS_PENDING in states:
            delivery = "pending"
        else:
            delivery = "failed"
        created = row.created_at
        items.append(ContactItem(
            id=row.id, createdAt=created if created.tzinfo else created.replace(tzinfo=UTC),
            name=row.name, source=row.source, phone=row.phone, service=row.service,
            message=row.message, delivery=delivery,
        ))
    return ContactPage(items=items, before=items[-1].id if len(rows) > size else None)
