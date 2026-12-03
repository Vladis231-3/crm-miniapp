import { describe, expect, it } from 'vitest';
import type { Booking } from '../context/AppContext';
import { searchBookings } from './bookingSearch';
import { getClientHistories, getNextClientBooking } from './clientHistory';

describe('booking search', () => {
  const booking = {
    id: 'order-42', clientName: 'Фёдор Иванов', clientPhone: '+7 (999) 333-44-55',
    car: 'Lada Vesta', plate: 'А123ВС777', date: '25.11.2026', time: '10:00',
    service: 'Мойка', additionalServices: [{ name: 'Защита кузова' }],
  };

  it.each(['a 123 bc-777', '8 (999) 333-44-55', 'ФЕДОР vesta', 'кузова 25.11.2026', 'order-42'])(
    'matches a booking by %s',
    (query) => expect(searchBookings([booking], query)).toEqual([booking]),
  );

  it('requires all query words to match', () => {
    expect(searchBookings([booking], 'мойка BMW')).toEqual([]);
  });
});

describe('client visits', () => {
  it('counts completed visits and uses recorded durations without estimating legacy visits', () => {
    const makeBooking = (date: string, status: Booking['status'], rest: Partial<Booking> = {}) => ({
      clientId: 'client', date, status, time: '10:00', price: 1800, ...rest,
    } as Booking);
    const history = getClientHistories([
      makeBooking('01.10.2026', 'completed'),
      makeBooking('25.11.2026', 'completed', {
        startedAt: '2026-11-25T10:00:00Z', completedAt: '2026-11-25T11:35:00Z',
      }),
      makeBooking('28.11.2026', 'cancelled'),
      makeBooking('29.11.2026', 'no_show'),
      makeBooking('30.11.2026', 'confirmed'),
      makeBooking('05.12.2026', 'confirmed'),
      makeBooking('03.12.2026', 'scheduled'),
    ]).get('client')!;

    expect(history).toMatchObject({
      completedCount: 2, totalSpent: 3600, timedVisits: 1, workMinutes: 95,
      cancelledCount: 1, noShowCount: 1,
      firstVisit: { date: '01.10.2026' }, lastVisit: { date: '25.11.2026' },
    });
    expect(getNextClientBooking(history.bookings, '01.12.2026')?.date).toBe('03.12.2026');
  });
});
