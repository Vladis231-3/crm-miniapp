import type { Booking } from '../context/AppContext';
import { parseFlexibleDate } from './date';

interface ClientHistory {
  bookings: Booking[];
  completedCount: number;
  totalSpent: number;
}

export function getClientHistories(bookings: Booking[]): Map<string, ClientHistory> {
  const histories = new Map<string, ClientHistory>();
  const dates = new Map<string, number>();
  for (const booking of bookings) {
    let history = histories.get(booking.clientId);
    if (!history) {
      history = { bookings: [], completedCount: 0, totalSpent: 0 };
      histories.set(booking.clientId, history);
    }
    history.bookings.push(booking);
    if (booking.status === 'completed') {
      history.completedCount++;
      history.totalSpent += booking.price;
    }
    if (!dates.has(booking.date)) dates.set(booking.date, parseFlexibleDate(booking.date)?.getTime() ?? 0);
  }
  for (const history of histories.values()) {
    history.bookings.sort((a, b) => dates.get(b.date)! - dates.get(a.date)! || b.time.localeCompare(a.time));
  }
  return histories;
}
