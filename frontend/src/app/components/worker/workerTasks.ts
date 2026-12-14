import type { Booking } from '../../context/AppContext';
import { searchBookings } from '../../utils/bookingSearch';
import type { WorkerCalendarBooking } from './WorkerCalendar';

export function isWorkerTask(task: Booking | WorkerCalendarBooking, workerId: string) {
  return task.workers.some(w => w.workerId === workerId) ||
    !!task.additionalServices?.some(service => service.workers?.some(w => w.workerId === workerId));
}

export function upcomingWorkerDays(bookings: Booking[], workerId: string, dates: string[]) {
  const days = new Map(dates.map(date => [date, [] as Booking[]]));
  for (const task of bookings) {
    const tasks = days.get(task.date);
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
    const date = booking.date?.trim();
    if (!date || booking.status === 'cancelled' || !isWorkerTask(booking, workerId)) continue;
    (days[date] ??= []).push(booking);
  }
  for (const tasks of Object.values(days)) {
    tasks.sort((a, b) => a.time.localeCompare(b.time));
  }
  return days;
}
