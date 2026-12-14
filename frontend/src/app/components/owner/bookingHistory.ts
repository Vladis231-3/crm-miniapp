import type { Booking, BookingStatus } from '../../context/AppContext';
import { parseFlexibleDate } from '../../utils/date';

/** Граница включительна. У календаря проверяется первый день видимого месяца. */
export function needsEarlierBookings(historyFrom: string | null, date: string | Date) {
  if (!historyFrom) return false;
  const firstDay = parseFlexibleDate(historyFrom);
  const requested = typeof date === 'string' ? parseFlexibleDate(date) : date;
  return !firstDay || !requested || requested < firstDay;
}

export function needsStatusHistory(historyFrom: string | null, status: BookingStatus | null) {
  return !!historyFrom && (status === 'completed' || status === 'no_show' || status === 'cancelled');
}

type BookingReference = { bookingId?: string | null; resourceGroup: string };

export function hasMissingPiggyBookings(
  bookings: Pick<Booking, 'id'>[],
  tab: string,
  transactions: BookingReference[],
  notInPiggy: BookingReference[],
) {
  const ids = new Set(bookings.map(booking => booking.id));
  const missing = (item: BookingReference) =>
    (tab === 'all' || item.resourceGroup === tab) && !!item.bookingId && !ids.has(item.bookingId);
  return transactions.some(missing) || notInPiggy.some(missing);
}

export function revenueDay(bookings: Booking[], date: string) {
  const completed = bookings
    .filter(booking => booking.date === date && booking.status === 'completed')
    .sort((a, b) => a.time.localeCompare(b.time));
  return { bookings: completed, total: completed.reduce((sum, booking) => sum + booking.price, 0) };
}
