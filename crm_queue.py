"""Вход для Vercel Queues. При сборке модуль не должен читать базу или секреты."""

import asyncio

from vercel.queue import Message, subscribe


@subscribe(topic="crm-dispatch", consumer_group="crm-dispatch-v1", retry_after=60, max_concurrency=1, max_attempts=6)
async def dispatch(message: Message[dict[str, int]]) -> None:
    from backend.app.vercel_jobs import handle_wakeup

    await asyncio.to_thread(handle_wakeup, message.payload)
