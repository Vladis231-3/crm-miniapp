import type { Booking } from '../../context/AppContext';
import { parseFlexibleDate } from '../../utils/date';
import { searchBookings } from '../../utils/bookingSearch';
import type { WorkerCalendarBooking } from './WorkerCalendar';

export function workerMonthKey(month: Date) {
  // Используем календарную дату клиента. toISOString() сдвигает 1-е число на предыдущий месяц в Москве.
  return `${month.getFullYear()}-${String(month.getMonth() + 1).padStart(2, '0')}`;
}

export function needsCalendarHistory(month: Date, historyFrom: string | null) {
  if (!historyFrom) return false;
  const firstLoadedDay = parseFlexibleDate(historyFrom);
  return !firstLoadedDay || new Date(month.getFullYear(), month.getMonth(), 1) < firstLoadedDay;
}

type CalendarSource = {
  workerId: string;
  monthKey: string;
  bookings: Booking[];
  bookingHistoryFrom: string | null;
};

// При добавлении архива AppContext оставляет загруженные карточки неизменными.
// Данные выбранного месяца уже включают старые записи. Правки требуют нового GET.
export function isCalendarHistoryMerge(previous: CalendarSource, current: CalendarSource) {
  if (!previous.bookingHistoryFrom || current.bookingHistoryFrom ||
      previous.monthKey !== current.monthKey || previous.workerId !== current.workerId) return false;
  const rows = new Set(current.bookings);
  return previous.bookings.every(row => rows.has(row));
}

function dayLabel(date: string) {
  return date?.trim().replace(/^(\d{4})-(\d{2})-(\d{2})$/, '$3.$2.$1');
}

export function isWorkerTask(task: Booking | WorkerCalendarBooking, workerId: string) {
  return task.workers.some(w => w.workerId === workerId) ||
    !!task.additionalServices?.some(service => service.workers?.some(w => w.workerId === workerId));
}

export function upcomingWorkerDays(bookings: Booking[], workerId: string, dates: string[]) {
  const days = new Map(dates.map(date => [date, [] as Booking[]]));
  for (const task of bookings) {
    const tasks = days.get(dayLabel(task.date));
    if (tasks && isWorkerTask(task, workerId)) tasks.push(task);
  }
  return Array.from(days, ([date, tasks]) => ({ date, tasks }));
}

export function searchWorkerCalendar(calendar: WorkerCalendarBooking[], bookings: Booking[], workerId: string, query: string) {
  if (!query.trim() || !calendar.length) return calendar;
  // В полной записи есть дополнительные поля поиска, например телефон клиента.
  const matches = new Set(searchBookings(calendar, query).map(task => task.id));
  const missing = new Set(calendar.filter(task => !matches.has(task.id)).map(task => task.id));
  if (!missing.size) return calendar;
  const candidates = bookings.filter(task => missing.has(task.id) && isWorkerTask(task, workerId));
  for (const task of searchBookings(candidates, query)) matches.add(task.id);
  return calendar.filter(task => matches.has(task.id));
}

export function groupWorkerCalendar(bookings: WorkerCalendarBooking[], workerId: string) {
  const days: Record<string, WorkerCalendarBooking[]> = Object.create(null);
  for (const booking of bookings) {
    const date = dayLabel(booking.date);
    if (!date || booking.status === 'cancelled' || !isWorkerTask(booking, workerId)) continue;
    (days[date] ??= []).push(booking);
  }
  for (const tasks of Object.values(days)) {
    tasks.sort((a, b) => a.time.localeCompare(b.time));
  }
  return days;
}
