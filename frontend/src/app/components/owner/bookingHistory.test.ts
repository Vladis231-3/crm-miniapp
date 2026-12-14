import { describe, expect, it } from 'vitest';
import type { Booking } from '../../context/AppContext';
import { hasMissingPiggyBookings, needsEarlierBookings, needsStatusHistory, revenueDay } from './bookingHistory';

describe('owner booking history', () => {
  const from = '27.11.2026';

  it('treats the first returned day as complete and compares dates across month boundaries', () => {
    expect(needsEarlierBookings(from, from)).toBe(false);
    expect(needsEarlierBookings(from, '26.11.2026')).toBe(true);
    expect(needsEarlierBookings(from, new Date(2026, 10, 1))).toBe(true);
    expect(needsEarlierBookings(from, new Date(2026, 11, 1))).toBe(false);
    expect(needsEarlierBookings(null, '01.01.2019')).toBe(false);
  });

  it('loads all-time status lists only for closed bookings', () => {
    for (const status of ['completed', 'no_show', 'cancelled'] as const) {
      expect(needsStatusHistory(from, status)).toBe(true);
      expect(needsStatusHistory(null, status)).toBe(false);
    }
    for (const status of ['new', 'confirmed', 'scheduled', 'in_progress', 'admin_review', null] as const) {
      expect(needsStatusHistory(from, status)).toBe(false);
    }
  });

  it('checks both sets of piggy bank links for the selected tab only', () => {
    const bookings = [{ id: 'known' }];
    const transactions = [
      { resourceGroup: 'wash', bookingId: null },
      { resourceGroup: 'wash', bookingId: 'known' },
      { resourceGroup: 'detailing', bookingId: 'old' },
    ];
    expect(hasMissingPiggyBookings(bookings, 'wash', transactions, [])).toBe(false);
    expect(hasMissingPiggyBookings(bookings, 'all', transactions, [])).toBe(true);
    expect(hasMissingPiggyBookings(bookings, 'detailing', [], transactions)).toBe(true);
  });

  it('recomputes the selected day from loaded bookings and sorts completed visits by time', () => {
    const visit = { date: '01.10.2026', status: 'completed', price: 1800, time: '10:00' } as Booking;
    const result = revenueDay([
      visit,
      { ...visit, time: '09:00', price: 200 },
      { ...visit, status: 'cancelled' },
      { ...visit, date: '02.10.2026' },
    ], visit.date);
    expect(result.total).toBe(2000);
    expect(result.bookings.map(booking => booking.time)).toEqual(['09:00', '10:00']);
  });
});
