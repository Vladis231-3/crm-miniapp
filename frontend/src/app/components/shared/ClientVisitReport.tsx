import { getNextClientBooking, type ClientHistory } from '../../utils/clientHistory';
import { Money } from '../atmosfera';

function formatWorkTime(totalMinutes: number) {
  const minutes = Math.round(totalMinutes);
  if (!minutes) return 'Меньше минуты';
  const hours = Math.floor(minutes / 60);
  const remainder = minutes % 60;
  return [hours ? `${hours} ч` : '', remainder ? `${remainder} мин` : ''].filter(Boolean).join(' ');
}

export function ClientVisitReport({ history, today }: { history?: ClientHistory; today: string }) {
  const visits = history?.completedCount ?? 0;
  const next = getNextClientBooking(history?.bookings ?? [], today);
  const workTime = history?.timedVisits ? formatWorkTime(history.workMinutes) : 'Нет данных';
  const metrics = [
    { label: 'Завершённые визиты', value: visits },
    { label: 'Всего записей', value: history?.bookings.length ?? 0 },
    { label: 'Стоимость завершённых работ', value: <Money amount={history?.totalSpent ?? 0} /> },
    { label: 'Средний чек', value: visits && history ? <Money amount={Math.round(history.totalSpent / visits)} /> : '—' },
    { label: 'Отмены', value: history?.cancelledCount ?? 0 },
    { label: 'Неявки', value: history?.noShowCount ?? 0 },
    { label: 'Первый визит', value: history?.firstVisit?.date || '—' },
    { label: 'Последний визит', value: history?.lastVisit?.date || '—' },
  ];

  return (
    <section className="mb-4 border-y border-border py-3">
      <h3 className="mb-3 text-sm font-semibold">Отчёт по визитам</h3>
      <dl className="grid grid-cols-2 gap-x-4 gap-y-3">
        {metrics.map(({ label, value }) => (
          <div key={label} className="min-w-0">
            <dt className="text-xs text-[var(--fg-secondary)]">{label}</dt>
            <dd className="mt-0.5 text-sm font-semibold tabular-nums">{value}</dd>
          </div>
        ))}
        <div>
          <dt className="text-xs text-[var(--fg-secondary)]">Время в работе</dt>
          <dd className="mt-0.5 text-sm font-semibold tabular-nums">{workTime}</dd>
          {visits > 0 && (
            <dd className="text-xs text-[var(--fg-secondary)]">По {history?.timedVisits ?? 0} из {visits} визитов</dd>
          )}
        </div>
        <div className="min-w-0">
          <dt className="text-xs text-[var(--fg-secondary)]">Ближайшая запись</dt>
          <dd className="mt-0.5 text-sm font-semibold tabular-nums">
            {next ? `${next.date}${next.time && next.time !== '00:00' ? ` · ${next.time}` : ''}` : '—'}
          </dd>
        </div>
      </dl>
    </section>
  );
}
