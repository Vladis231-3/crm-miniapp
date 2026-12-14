import { expect, it } from 'vitest';
import type { Booking, Service, Worker } from '../../context/AppContext';
import { bookingsSince, summarizeBookings } from './bookingStats';

const services = [
  { id: 'wash', name: 'Мойка кузова' },
  { id: 'fixed', name: 'Уборка', isFixedMaster: true },
] as Service[];
const workers = [
  { id: 'a', name: 'А', role: 'worker' },
  { id: 'b', name: 'Б', role: 'owner' },
  { id: 'c', name: 'В', role: 'admin' },
  { id: 'd', name: 'Г', role: 'worker' },
] as Worker[];
const bookings = [
  {
    date: '12.12.2026', time: '10:00', status: 'completed', price: 3000, referralSource: ' Бот ',
    paymentSettled: true, paymentType: 'cash', serviceId: 'wash', service: 'Мойка кузова',
    workers: [{ workerId: 'a', percent: 40 }, { workerId: 'b', percent: 20 }, { workerId: 'a', percent: 1 }],
    additionalServices: [{ price: 300, priceMode: 'add' }, { price: 50, priceMode: 'subtract' }],
    services: [{ price: 200 }],
  },
  {
    date: '13.12.2026', time: '11:00', status: 'completed', price: 2000, referralSource: 'Бот',
    paymentSettled: false, serviceId: 'fixed', service: 'Уборка',
    workers: [{ workerId: 'a', percent: 10 }, { workerId: 'b', payType: 'fixed', fixedAmount: 750 }],
  },
  {
    date: '13.12.2026', time: '11:30', status: 'cancelled', price: 1000, serviceId: 'wash',
    paymentSettled: true, paymentType: 'transfer',
  },
  { date: '', time: '', status: 'in_progress', serviceId: 'removed', paymentSettled: false },
] as Booking[];

it('includes the start day and future dates, excluding undated bookings only for a bounded period', () => {
  expect(bookingsSince(bookings, null)).toBe(bookings);
  expect(bookingsSince(bookings, new Date(2026, 11, 12))).toEqual(bookings.slice(0, 3));
  expect(bookingsSince(bookings, new Date(2026, 11, 13))).toEqual(bookings.slice(1, 3));
});

it('counts all statuses and payments but limits revenue and worker pay estimates to completed bookings', () => {
  const result = summarizeBookings(bookings, services, workers, '12.12.2026');
  expect(result.totalRevenue).toBe(5000);
  expect(result.statusCounts).toEqual({ completed: 2, cancelled: 1, in_progress: 1 });
  expect(result.payments).toEqual({ cash: 1, transfer: 1, invoice: 0, unpaid: 2 });
  expect(result.byService).toEqual([
    { name: 'Мойка', count: 2, revenue: 3000 },
    { name: 'Уборка', count: 1, revenue: 2000 },
  ]);
  expect(result.workerStats).toEqual([
    { id: 'a', name: 'А', tasks: 2, earned: 2200 },
    { id: 'b', name: 'Б', tasks: 2, earned: 1250 },
    { id: 'd', name: 'Г', tasks: 0, earned: 0 },
  ]);
  expect(result.hourData).toEqual([{ hour: '10:00', count: 1 }]);
  expect(result.revenueByDate).toEqual(new Map([['12.12.2026', 3000], ['13.12.2026', 2000]]));
  expect(result.referralStats).toEqual([
    { name: 'Бот', value: 2, revenue: 5000 },
    { name: 'Не указано', value: 2, revenue: 0 },
  ]);
});
