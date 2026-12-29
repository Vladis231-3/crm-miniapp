import { useFinanceQuery } from '../../hooks/useFinanceQuery';

type Status = {
  serverless: boolean;
  scheduledJobsConfigured: boolean;
  delayedJobsEnabled: boolean;
  lastQueueCheck: string | null;
  lastQueueError: string | null;
  telegramUpdatesPending: number;
  telegramUpdatesFailed: number;
  telegramConfigured: boolean;
  ownerChats: number;
  pending: number;
  failed: number;
  oldestPendingSeconds: number | null;
  lastReminderCheck: string | null;
  lastReminderDelaySeconds: number | null;
  lastReportSuccess: string | null;
};

function stamp(value: string | null) {
  return value ? new Date(value).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' }) : 'нет данных';
}

export function DeliveryStatus() {
  const { data, loading, error, reload } = useFinanceQuery<Status>('/api/owner/delivery-status');
  return (
    <section className="mb-4 rounded-2xl border border-current/10 p-4 text-xs leading-relaxed">
      <div className="mb-2 flex items-center justify-between gap-2">
        <h3 className="font-semibold">Состояние доставки</h3>
        <button type="button" className="underline" disabled={loading} onClick={reload}>Обновить</button>
      </div>
      {error ? <p role="alert">{error}</p> : !data ? <p role="status">Загрузка…</p> : (
        <>
          <p>Telegram {data.telegramConfigured ? 'настроен' : 'не настроен'} · Чатов владельцев {data.ownerChats}</p>
          <p>В очереди {data.pending} · Ошибок доставки {data.failed}</p>
          {(data.telegramUpdatesPending > 0 || data.telegramUpdatesFailed > 0) && (
            <p>Входящие Telegram · Ожидают {data.telegramUpdatesPending} · Требуют проверки {data.telegramUpdatesFailed}</p>
          )}
          {data.oldestPendingSeconds !== null && <p>Самое старое задание ожидает {Math.floor(data.oldestPendingSeconds / 60)} мин.</p>}
          {data.serverless && (
            <>
              {!data.scheduledJobsConfigured && <p role="alert">Ежедневные задания отключены. Настройте CRON_SECRET на сервере.</p>}
              {data.delayedJobsEnabled
                ? <p>Последний запуск Vercel Queues · {stamp(data.lastQueueCheck)}</p>
                : <p>Отложенные задания отключены. Ежедневной проверки может не хватить для напоминаний за несколько часов.</p>}
              {data.lastQueueError && (
                <p>Последняя ошибка планирования · {stamp(data.lastQueueError)}</p>
              )}
            </>
          )}
          <p>Проверка напоминаний · {stamp(data.lastReminderCheck)}</p>
          {data.lastReminderDelaySeconds !== null && <p>Задержка последней серии до {Math.ceil(data.lastReminderDelaySeconds / 60)} мин.</p>}
          <p>Последняя успешная рассылка отчётов · {stamp(data.lastReportSuccess)}</p>
        </>
      )}
    </section>
  );
}
