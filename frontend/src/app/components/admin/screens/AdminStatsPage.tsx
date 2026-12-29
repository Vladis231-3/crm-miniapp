import { useMemo, useState } from 'react';
import { motion } from 'motion/react';
import {
  Bar, BarChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer,
  Tooltip as RTooltip, XAxis, YAxis,
} from 'recharts';
import { useApp } from '../../../context/AppContext';
import { formatDate, getLastNDates, parseFlexibleDate } from '../../../utils/date';
import { bookingsSince, summarizeBookings } from '../bookingStats';
import { AdminBookingHistory } from '../shared/AdminBookingHistory';
import { Money, StatTile } from '../../atmosfera';
import { CancellationStatsCard } from '../../shared/CancellationStatsCard';

type Period = 'day' | 'week' | 'month' | 'all';

const STATUS_COLORS: Record<string, string> = {
  new: 'var(--primary-500)',
  confirmed: 'var(--status-info)',
  scheduled: 'var(--primary-300)',
  in_progress: 'var(--status-warning)',
  completed: 'var(--status-success)',
  admin_review: 'var(--chart-5)',
  no_show: 'var(--chart-2)',
  cancelled: 'var(--status-danger)',
};

const STATUS_LABELS_SHORT: Record<string, string> = {
  new: 'Новые',
  confirmed: 'Подтверждены',
  scheduled: 'Запланировано',
  in_progress: 'В работе',
  completed: 'Завершено',
  admin_review: 'На уточнении',
  no_show: 'Не приехал',
  cancelled: 'Отменено',
};

function periodStart(period: Period, now = new Date()): Date | null {
  now.setHours(0, 0, 0, 0);
  if (period === 'day') return now;
  if (period === 'week') {
    const d = new Date(now);
    d.setDate(d.getDate() - 6);
    return d;
  }
  if (period === 'month') {
    const d = new Date(now);
    d.setDate(d.getDate() - 29);
    return d;
  }
  return null;
}

/**
 * AdminStatsPage — вырезка из AdminApp (§6.2).
 * Периоды (день/неделя/месяц/всё) + реанимированные «мёртвые» вычисления
 * (byService/byStatus/byPayment/workerStats/revenueData/hourData — считались,
 * но никогда не рендерились). Графики recharts на токенах DS.
 */
export function AdminStatsPage() {
  const { bookingHistoryFrom } = useApp();
  const [period, setPeriod] = useState<Period>('month');
  const start = periodStart(period);
  const firstLoaded = bookingHistoryFrom ? parseFlexibleDate(bookingHistoryFrom) : null;
  return (
    <motion.div key="stats" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="space-y-4 px-4 py-4">
      <div className="flex gap-1 rounded-xl border border-border bg-[var(--sunken,#EEEFF3)] p-1 dark:bg-white/5">
        {(['day', 'week', 'month', 'all'] as const).map((p) => (
          <button
            key={p}
            onClick={() => setPeriod(p)}
            className={`flex-1 rounded-lg py-2 text-xs font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)] ${
              period === p ? 'bg-[var(--card-raised,var(--card))] text-foreground shadow-sm' : 'text-[var(--fg-secondary,#5A6072)]'
            }`}
          >
            {p === 'day' ? 'День' : p === 'week' ? 'Неделя' : p === 'month' ? 'Месяц' : 'Всё'}
          </button>
        ))}
      </div>
      <AdminBookingHistory required={!start || !firstLoaded || start < firstLoaded}>
        <AdminPeriodStats period={period} />
      </AdminBookingHistory>
    </motion.div>
  );
}

function AdminPeriodStats({ period }: { period: Period }) {
  const { bookings, services, workers } = useApp();

  const todayLabel = formatDate(new Date());
  const filtered = useMemo(() => bookingsSince(bookings, periodStart(period, parseFlexibleDate(todayLabel) ?? new Date())), [bookings, period, todayLabel]);
  const todayCount = useMemo(() => bookings.filter((b) => b.date === todayLabel).length, [bookings, todayLabel]);
  const hoursDate = period === 'day' ? todayLabel : undefined;
  const { statusCounts, payments, totalRevenue, byService, workerStats, referralStats, revenueByDate, hourData } = useMemo(
    () => summarizeBookings(filtered, services, workers, hoursDate),
    [filtered, services, workers, hoursDate],
  );
  const completed = statusCounts.completed ?? 0;
  const avgCheck = completed > 0 ? Math.round(totalRevenue / completed) : 0;
  const conversionRate = filtered.length > 0 ? Math.round((completed / filtered.length) * 100) : 0;

  const byStatus = useMemo(() => Object.entries(STATUS_LABELS_SHORT)
    .map(([key, name]) => ({ name, key, value: statusCounts[key] ?? 0 }))
    .filter((status) => status.value > 0), [statusCounts]);
  const byPayment = useMemo(() => [
    { name: 'Наличные', value: payments.cash, color: 'var(--status-success)' },
    { name: 'Перевод', value: payments.transfer, color: 'var(--primary-600)' },
    { name: 'По счёту', value: payments.invoice, color: 'var(--primary-800)' },
    { name: 'Не оплачено', value: payments.unpaid, color: 'var(--status-danger)' },
  ].filter((payment) => payment.value > 0), [payments]);

  const revenueData = useMemo(() => {
    if (period === 'day') return [];
    return getLastNDates(period === 'week' ? 7 : 30, parseFlexibleDate(todayLabel) ?? new Date()).map((date) => ({
      day: date.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit' }),
      revenue: revenueByDate.get(formatDate(date)) ?? 0,
    }));
  }, [revenueByDate, period, todayLabel]);

  const glass = 'border border-border bg-[var(--card)]';
  const sub = 'text-[var(--fg-secondary,#5A6072)]';
  const tooltipStyle = {
    background: 'var(--card-raised,var(--card))',
    border: '1px solid var(--border)',
    borderRadius: 12,
    color: 'var(--foreground)',
    fontSize: 12,
  };

  return (
    <>
      {/* KPI */}
      <div className="grid grid-cols-2 gap-3">
        <StatTile label="Всего записей" value={<span className="text-[var(--primary-600)]">{filtered.length}</span>} />
        <StatTile label="Выручка" value={<Money amount={totalRevenue} />} />
        <StatTile label="Средний чек" value={<Money amount={avgCheck} />} />
        <StatTile label="Конверсия" value={`${conversionRate}%`} />
        <StatTile label="Завершено" value={String(completed)} />
        <StatTile label="Отменено" value={String(statusCounts.cancelled ?? 0)} />
        <StatTile label="На сегодня" value={String(todayCount)} />
        <StatTile label="В работе" value={String(statusCounts.in_progress ?? 0)} />
      </div>

      <CancellationStatsCard bookings={filtered} />

      {/* Выручка по дням */}
      {period !== 'day' && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Выручка по дням</div>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={revenueData} margin={{ top: 4, right: 4, left: -18, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
              <XAxis dataKey="day" tick={{ fontSize: 10, fill: 'var(--fg-muted)' }} axisLine={false} tickLine={false} interval="preserveStartEnd" />
              <YAxis tick={{ fontSize: 10, fill: 'var(--fg-muted)' }} axisLine={false} tickLine={false} width={44} />
              <RTooltip contentStyle={tooltipStyle} formatter={(v: any) => [`${Number(v).toLocaleString('ru')} ₽`, 'Выручка']} />
              <Bar dataKey="revenue" fill="var(--primary-600)" radius={[6, 6, 0, 0]} maxBarSize={28} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Статусы */}
      {byStatus.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Статусы записей</div>
          <div className="flex items-center gap-4">
            <ResponsiveContainer width="45%" height={150}>
              <PieChart>
                <Pie data={byStatus} dataKey="value" innerRadius={40} outerRadius={65} paddingAngle={2} strokeWidth={0}>
                  {byStatus.map((entry) => (
                    <Cell key={entry.key} fill={STATUS_COLORS[entry.key] ?? 'var(--primary-500)'} />
                  ))}
                </Pie>
                <RTooltip contentStyle={tooltipStyle} />
              </PieChart>
            </ResponsiveContainer>
            <div className="min-w-0 flex-1 space-y-1">
              {byStatus.map((entry) => (
                <div key={entry.key} className="flex items-center justify-between gap-2 text-xs">
                  <span className="flex min-w-0 items-center gap-1.5">
                    <span className="size-2 shrink-0 rounded-full" style={{ background: STATUS_COLORS[entry.key] }} aria-hidden />
                    <span className={`truncate ${sub}`}>{STATUS_LABELS_SHORT[entry.key]}</span>
                  </span>
                  <span className="shrink-0 font-semibold tabular-nums">{entry.value}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Топ услуг */}
      {byService.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Топ услуг</div>
          <div className="space-y-1.5">
            {byService.slice(0, 5).map((service, i) => {
              const maxRevenue = byService[0]?.revenue || 1;
              return (
                <div key={service.name} className="text-xs">
                  <div className="mb-1 flex items-center justify-between gap-2">
                    <span className="truncate font-medium">{i + 1}. {service.name}</span>
                    <span className="shrink-0 tabular-nums"><Money amount={service.revenue} /></span>
                  </div>
                  <div className="h-1.5 rounded-full bg-[var(--sunken,#EEEFF3)] dark:bg-white/5">
                    <div
                      className="h-1.5 rounded-full bg-[var(--primary-600)]"
                      style={{ width: `${Math.max(6, Math.round((service.revenue / maxRevenue) * 100))}%` }}
                    />
                  </div>
                  <div className={`mt-0.5 ${sub}`}>{service.count} записей</div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Способы оплаты */}
      {byPayment.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Оплаты</div>
          <div className="grid grid-cols-2 gap-2">
            {byPayment.map((p) => (
              <div key={p.name} className="rounded-xl bg-[var(--sunken,#EEEFF3)] p-2.5 text-center dark:bg-white/5">
                <div className="text-sm font-bold tabular-nums" style={{ color: p.color }}>{p.value}</div>
                <div className={`text-[11px] ${sub}`}>{p.name}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Откуда узнали */}
      {referralStats.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Откуда узнали</div>
          <div className="flex items-center gap-4">
            <ResponsiveContainer width="45%" height={150}>
              <PieChart>
                <Pie data={referralStats} dataKey="value" innerRadius={40} outerRadius={65} paddingAngle={2} strokeWidth={0}>
                  {referralStats.map((entry, idx) => {
                    const palette = ['#0EA5E9', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#6366F1', '#EC4899', '#71717A'];
                    return <Cell key={entry.name} fill={palette[idx % palette.length]} />;
                  })}
                </Pie>
                <RTooltip contentStyle={tooltipStyle} formatter={(v: any, _n: any, p: any) => [`${v} зап. · ${Number(p.payload.revenue).toLocaleString('ru')} ₽`, p.payload.name]} />
              </PieChart>
            </ResponsiveContainer>
            <div className="min-w-0 flex-1 space-y-1">
              {referralStats.map((entry, idx) => {
                const palette = ['#0EA5E9', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#6366F1', '#EC4899', '#71717A'];
                const total = filtered.length;
                const pct = total > 0 ? Math.round((entry.value / total) * 100) : 0;
                return (
                  <div key={entry.name} className="flex items-center justify-between gap-2 text-xs">
                    <span className="flex min-w-0 items-center gap-1.5">
                      <span className="size-2 shrink-0 rounded-full" style={{ background: palette[idx % palette.length] }} aria-hidden />
                      <span className={`truncate ${sub}`}>{entry.name}</span>
                      <span className="shrink-0 tabular-nums">· {pct}%</span>
                    </span>
                    <span className="shrink-0 font-semibold tabular-nums">{entry.value} · {entry.revenue.toLocaleString('ru')} ₽</span>
                  </div>
                );
              })}
            </div>
          </div>
          <div className={`mt-2 text-[11px] ${sub}`}>Считаются все записи за выбранный период. Выручка  -  только по завершённым.</div>
        </div>
      )}

      {/* Загрузка по часам (день) */}
      {hourData.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Записи по часам</div>
          <ResponsiveContainer width="100%" height={150}>
            <BarChart data={hourData} margin={{ top: 4, right: 4, left: -28, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
              <XAxis dataKey="hour" tick={{ fontSize: 10, fill: 'var(--fg-muted)' }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fontSize: 10, fill: 'var(--fg-muted)' }} axisLine={false} tickLine={false} allowDecimals={false} width={36} />
              <RTooltip contentStyle={tooltipStyle} formatter={(v: any) => [String(v), 'Записей']} />
              <Bar dataKey="count" fill="var(--chart-2)" radius={[6, 6, 0, 0]} maxBarSize={24} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Мастера */}
      {workerStats.length > 0 && (
        <div className={`${glass} rounded-2xl p-3`}>
          <div className={`section-kicker mb-2`}>Эффективность мастеров</div>
          <div className="space-y-1.5">
            {workerStats.map((w) => (
              <div key={w.id} className="flex items-center justify-between gap-2 rounded-xl px-1 py-1 text-xs">
                <span className="min-w-0 truncate font-medium">{w.name}</span>
                <span className={`shrink-0 ${sub}`}>{w.tasks} задач ·</span>
                <span className="shrink-0 font-semibold tabular-nums" style={{ color: 'var(--status-success)' }}>
                  <Money amount={w.earned} />
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </>
  );
}
