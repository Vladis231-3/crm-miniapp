import type { Booking, BookingStatus, Box, Worker } from '../../context/AppContext';
import { parseFlexibleDate } from '../../utils/date';
import { bookingOutsourceTotal } from '../../utils/moneySplit';

export function summarizeBookings(bookings: Booking[], weekStart: number, weekEnd: number, cancelStatsFrom: number | null) {
  const activeBookings: Booking[] = [];
  const cancelStatsBookings: Booking[] = [];
  const weeklyCompletedBookings: Booking[] = [];
  const weeklyCounts: Record<BookingStatus, number> = {
    new: 0, confirmed: 0, scheduled: 0, in_progress: 0, completed: 0, no_show: 0, cancelled: 0, admin_review: 0,
  };
  let adminReview = 0;
  let totalRevenue = 0;
  let totalOutsource = 0;
  const dates = new Map<string, number>();
  for (const booking of bookings) {
    const { date, status } = booking;
    // Активные и «На уточнении» в сводке охватывают все даты, в том числе записи без даты.
    if (cancelStatsFrom !== null) {
      if (status === 'admin_review') adminReview++;
      if (status === 'new' || status === 'confirmed' || status === 'scheduled' || status === 'in_progress') {
        activeBookings.push(booking);
      }
    }
    let time = dates.get(date);
    if (time === undefined) {
      time = parseFlexibleDate(date)?.getTime() ?? NaN;
      dates.set(date, time);
    }
    if (cancelStatsFrom !== null && time >= cancelStatsFrom) cancelStatsBookings.push(booking);
    if (!(time >= weekStart && time <= weekEnd)) continue;
    weeklyCounts[status]++;
    if (status === 'completed') {
      weeklyCompletedBookings.push(booking);
      totalRevenue += booking.price;
      totalOutsource += bookingOutsourceTotal(booking);
    }
  }
  return { activeBookings, adminReview, cancelStatsBookings, weeklyCompletedBookings, weeklyCounts, totalRevenue, totalOutsource };
}

type Totals = { count: number; revenue: number };

function addVisit(totals: Map<string, Totals>, key: string, price: number) {
  const total = totals.get(key);
  if (total) {
    total.count++;
    total.revenue += price;
  } else totals.set(key, { count: 1, revenue: price });
}

export function buildWeeklyReport(
  completed: Booking[],
  boxes: Pick<Box, 'name' | 'active'>[],
  workers: Pick<Worker, 'id' | 'name' | 'active'>[],
) {
  const byBox = new Map<string, Totals>();
  const byWorker = new Map<string, Totals>();
  const byReferral = new Map<string, Totals>();
  for (const booking of completed) {
    addVisit(byBox, booking.box, booking.price);
    addVisit(byReferral, booking.referralSource?.trim() || 'Не указано', booking.price);
    // Как и при проверке через some(), один заказ учитывается у каждого мастера ровно один раз.
    const ids = new Set(booking.workers.map(item => item.workerId));
    for (const id of ids) addVisit(byWorker, id, booking.price);
  }
  const reportBoxLoadData = boxes.filter(box => box.active).map(({ name }) => ({
    name, ...(byBox.get(name) ?? { count: 0, revenue: 0 }),
  }));
  const reportWorkerEfficiencyData = workers.filter(worker => worker.active).map(({ id, name }) => {
    const { count, revenue } = byWorker.get(id) ?? { count: 0, revenue: 0 };
    return { id, name, completed: count, revenue, averageCheck: count ? Math.round(revenue / count) : 0 };
  }).sort((left, right) => right.revenue - left.revenue);
  const reportReferralData = Array.from(byReferral, ([label, total]) => ({ label, ...total }))
    .sort((a, b) => b.revenue - a.revenue || b.count - a.count);
  return { reportBoxLoadData, reportWorkerEfficiencyData, reportReferralData };
}
