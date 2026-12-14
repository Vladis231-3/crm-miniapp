import type { Booking, BookingStatus, Service, Worker } from '../../context/AppContext';
import { parseFlexibleDate } from '../../utils/date';
import { FIXED_MASTER_EARNED, isFixedMasterService } from '../ui/utils';

export function bookingsSince(bookings: Booking[], start: Date | null) {
  if (!start) return bookings;
  const dates = new Map<string, boolean>();
  return bookings.filter(({ date }) => {
    if (!dates.has(date)) {
      const parsed = parseFlexibleDate(date);
      dates.set(date, parsed !== null && parsed >= start);
    }
    return dates.get(date);
  });
}

// Оценка для графика. Точная зарплата рассчитывается на сервере.
function payoutBase(booking: Booking) {
  const extras = (booking.additionalServices ?? []).reduce(
    (sum, item) => sum + (item.priceMode === 'subtract' ? 0 : item.price), 0,
  );
  const legacy = (booking.services ?? []).reduce((sum, item) => sum + item.price, 0);
  return Math.max(0, booking.price - extras - legacy);
}

export function summarizeBookings(bookings: Booking[], services: Service[], workers: Worker[], hoursDate?: string) {
  const statusCounts: Partial<Record<BookingStatus, number>> = {};
  const payments = { cash: 0, transfer: 0, invoice: 0, unpaid: 0 };
  const serviceTotals = new Map<string, { count: number; revenue: number }>();
  const workerTotals = new Map<string, { tasks: number; earned: number }>();
  const referrals = new Map<string, { name: string; value: number; revenue: number }>();
  const revenueByDate = new Map<string, number>();
  const hours = new Map<string, number>();
  const fixedServices = new Map<string, boolean>();
  let totalRevenue = 0;

  for (const booking of bookings) {
    const { status, serviceId, price, date } = booking;
    statusCounts[status] = (statusCounts[status] ?? 0) + 1;
    if (!booking.paymentSettled) payments.unpaid++;
    else payments[booking.paymentType]++;
    if (!hoursDate || date === hoursDate) {
      const hour = booking.time.slice(0, 2);
      hours.set(hour, (hours.get(hour) ?? 0) + 1);
    }

    const service = serviceTotals.get(serviceId) ?? { count: 0, revenue: 0 };
    service.count++;
    serviceTotals.set(serviceId, service);
    const name = booking.referralSource?.trim() || 'Не указано';
    const referral = referrals.get(name) ?? { name, value: 0, revenue: 0 };
    referral.value++;
    referrals.set(name, referral);

    if (status !== 'completed') continue;
    totalRevenue += price;
    service.revenue += price;
    referral.revenue += price;
    revenueByDate.set(date, (revenueByDate.get(date) ?? 0) + price);
    if (!booking.workers.length) continue;

    const key = serviceId + '\0' + booking.service;
    if (!fixedServices.has(key)) {
      fixedServices.set(key, isFixedMasterService(services, serviceId, booking.service));
    }
    const fixed = fixedServices.get(key);
    const base = fixed ? 0 : payoutBase(booking);
    const seen = new Set<string>();
    for (const worker of booking.workers) {
      if (seen.has(worker.workerId)) continue;
      seen.add(worker.workerId);
      const totals = workerTotals.get(worker.workerId) ?? { tasks: 0, earned: 0 };
      totals.tasks++;
      if (worker.payType === 'fixed') {
        totals.earned += worker.fixedAmount || 0;
      } else if (fixed) totals.earned += FIXED_MASTER_EARNED;
      else totals.earned += Math.round(base * (worker.percent || 0) / 100);
      workerTotals.set(worker.workerId, totals);
    }
  }

  const byService = services.flatMap(({ id, name }) => {
    const totals = serviceTotals.get(id);
    return totals ? [{ name: name.split(' ')[0], ...totals }] : [];
  }).sort((a, b) => b.revenue - a.revenue);
  const workerStats = workers
    .filter((worker) => worker.role === 'worker' || worker.role === 'owner')
    .map(({ id, name }) => ({ id, name, ...(workerTotals.get(id) ?? { tasks: 0, earned: 0 }) }))
    .sort((a, b) => b.earned - a.earned);
  const referralStats = Array.from(referrals.values()).sort((a, b) => b.value - a.value);
  const hourData = Array.from(hours.keys()).sort().map((hour) => {
    let count = hours.get(hour)!;
    // У старых записей время бывает пустым или неполным. Сохраняем подсчёт по префиксу.
    if (hour.length < 2) {
      for (const [prefix, value] of hours) {
        if (prefix !== hour && prefix.startsWith(hour)) count += value;
      }
    }
    return { hour: `${hour}:00`, count };
  });
  return { statusCounts, payments, totalRevenue, byService, workerStats, referralStats, revenueByDate, hourData };
}
