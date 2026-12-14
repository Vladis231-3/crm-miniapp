import { describe, expect, it } from 'vitest';
import type { Booking } from '../../context/AppContext';
import { buildWeeklyReport, summarizeBookings } from './bookingMetrics';

const start = new Date(2026, 11, 12).getTime();
const end = new Date(2026, 11, 18, 23, 59, 59, 999).getTime();
const from = new Date(2026, 10, 15).getTime();

describe('owner booking metrics', () => {
  it('keeps undated and old pending visits separate from weekly counts and the 30-day sample', () => {
    const bookings = [
      { date: '', status: 'admin_review' },
      { date: '14.11.2026', status: 'confirmed' },
      { date: '15.11.2026', status: 'cancelled' },
      { date: '12.12.2026', status: 'confirmed' },
      { date: '18.12.2026', status: 'no_show' },
      { date: '19.12.2026', status: 'scheduled' },
      { date: 'invalid', status: 'new' },
    ] as Booking[];
    const result = summarizeBookings(bookings, start, end, from);
    expect(result.adminReview).toBe(1);
    expect(result.activeBookings).toEqual([bookings[1], bookings[3], bookings[5], bookings[6]]);
    expect(result.cancelStatsBookings).toEqual(bookings.slice(2, 6));
    expect(result.weeklyCounts).toEqual({
      new: 0, confirmed: 1, scheduled: 0, in_progress: 0, completed: 0, no_show: 1, cancelled: 0, admin_review: 0,
    });
  });

  it('includes both week boundaries, completed visits only and outsourcing for extra services', () => {
    const visit = { date: '2026-12-12', status: 'completed', price: 250, isOutsource: true, outsourceAmount: 120,
      additionalServices: [{ isOutsource: true, outsourceAmount: 20 }] } as Booking;
    const friday = { ...visit, date: '18.12.2026', price: 150, isOutsource: false };
    const bookings = [visit, friday, { ...visit, date: '11.12.2026' }, { ...visit, date: '19.12.2026' },
      { ...visit, status: 'cancelled' as const }];
    for (const range of [from, null]) {
      const result = summarizeBookings(bookings, start, end, range);
      expect(result.weeklyCompletedBookings).toEqual([visit, friday]);
      expect(result.totalRevenue).toBe(400);
      expect(result.totalOutsource).toBe(160);
    }
  });

  it('credits each worker once per visit and keeps active boxes and workers without visits', () => {
    const bookings = [
      { box: 'A', price: 151, referralSource: ' bot ', workers: [{ workerId: 'w' }, { workerId: 'w' }, { workerId: 'v' }] },
      { box: 'C', price: 100, referralSource: 'bot', workers: [{ workerId: 'w' }] },
      { box: 'A', price: 251, referralSource: ' ', workers: [] },
    ] as Booking[];
    const report = buildWeeklyReport(bookings,
      ['A', 'B', 'C'].map(name => ({ name, active: name !== 'C' })),
      ['v', 'w', 'x', 'y'].map(id => ({ id, name: id, active: id !== 'y' })),
    );
    expect(report.reportBoxLoadData).toEqual([{ name: 'A', count: 2, revenue: 402 }, { name: 'B', count: 0, revenue: 0 }]);
    expect(report.reportWorkerEfficiencyData).toEqual([
      { id: 'w', name: 'w', completed: 2, revenue: 251, averageCheck: 126 },
      { id: 'v', name: 'v', completed: 1, revenue: 151, averageCheck: 151 },
      { id: 'x', name: 'x', completed: 0, revenue: 0, averageCheck: 0 },
    ]);
    expect(report.reportReferralData).toEqual([
      { label: 'bot', count: 2, revenue: 251 },
      { label: 'Не указано', count: 1, revenue: 251 },
    ]);
  });
});
