import type { Booking } from '../context/AppContext';
import { parseFlexibleDate } from './date';

export interface ClientHistory {
  bookings: Booking[];
  completedCount: number;
  totalSpent: number;
  firstVisit?: Booking;
  lastVisit?: Booking;
  timedVisits: number;
  workMinutes: number;
  cancelledCount: number;
  noShowCount: number;
}

export function getClientHistories(bookings: Booking[]): Map<string, ClientHistory> {
  const histories = new Map<string, ClientHistory>();
  const dates = new Map<string, number>();
  for (const booking of bookings) {
    let history = histories.get(booking.clientId);
    if (!history) {
      history = {
        bookings: [], completedCount: 0, totalSpent: 0,
        timedVisits: 0, workMinutes: 0, cancelledCount: 0, noShowCount: 0,
      };
      histories.set(booking.clientId, history);
    }
    history.bookings.push(booking);
    if (booking.status === 'completed') {
      history.completedCount++;
      history.totalSpent += booking.price;
      if (booking.startedAt && booking.completedAt) {
        const elapsed = Date.parse(booking.completedAt) - Date.parse(booking.startedAt);
        if (elapsed > 0) {
          history.workMinutes += elapsed / 60_000;
          history.timedVisits++;
        }
      }
    }
    if (booking.status === 'cancelled') history.cancelledCount++;
    if (booking.status === 'no_show') history.noShowCount++;
    if (!dates.has(booking.date)) dates.set(booking.date, parseFlexibleDate(booking.date)?.getTime() ?? 0);
  }
  for (const history of histories.values()) {
    history.bookings.sort((a, b) => dates.get(b.date)! - dates.get(a.date)! || b.time.localeCompare(a.time));
    for (const booking of history.bookings) {
      if (booking.status !== 'completed' || !dates.get(booking.date)) continue;
      history.lastVisit ??= booking;
      history.firstVisit = booking;
    }
  }
  return histories;
}

const ACTIVE_STATUSES = new Set(['new', 'confirmed', 'scheduled', 'in_progress', 'admin_review']);

export function getNextClientBooking(bookings: Booking[], today: string): Booking | undefined {
  const startOfToday = parseFlexibleDate(today)?.getTime() ?? 0;
  for (let index = bookings.length - 1; index >= 0; index--) {
    const booking = bookings[index];
    const date = parseFlexibleDate(booking.date);
    if (ACTIVE_STATUSES.has(booking.status) && date && date.getTime() >= startOfToday) return booking;
  }
}
