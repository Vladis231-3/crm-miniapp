import { describe, expect, it } from 'vitest';
import type { Booking } from '../../context/AppContext';
import type { WorkerCalendarBooking } from './WorkerCalendar';
import { groupWorkerCalendar, isCalendarHistoryMerge, needsCalendarHistory, searchWorkerCalendar, upcomingWorkerDays, workerMonthKey } from './workerTasks';

const worker = { workerId: 'w1', workerName: 'А', percent: 40 };
const other = { ...worker, workerId: 'w2' };
const today = '14.12.2026';
const tomorrow = '15.12.2026';
const task = {
  id: 'a', date: today, time: '10:00', clientPhone: '+7 000 111-22-33', service: 'Мойка',
  status: 'confirmed', workers: [worker],
} as Booking;
const extra = {
  ...task, id: 'b', time: '09:00', workers: [other], clientPhone: '',
  additionalServices: [{ id: 's1', name: 'Воск', workers: [worker] }],
} as Booking;
const foreign = { ...task, id: 'c', workers: [other] };

describe('расписание мастера', () => {
  it('передаёт локальный месяц и проверяет начало периода, включая переход года', () => {
    const january = new Date(2027, 0, 1);
    const december = new Date(2027, -1, 31);
    expect(workerMonthKey(january)).toBe('2027-01');
    expect(workerMonthKey(december)).toBe('2026-12');
    expect(needsCalendarHistory(january, '01.01.2027')).toBe(false);
    expect(needsCalendarHistory(january, '02.01.2027')).toBe(true);
    expect(needsCalendarHistory(december, '31.12.2026')).toBe(true);
    expect(needsCalendarHistory(december, null)).toBe(false);
  });

  it('относит записи со старой ISO-датой к тому же дню', () => {
    const iso = { ...task, date: '2026-12-14' };
    expect(groupWorkerCalendar([iso], 'w1')[today]).toEqual([iso]);
    expect(upcomingWorkerDays([iso], 'w1', [today])).toEqual([{ date: today, tasks: [iso] }]);
  });

  it('переиспользует месяц после подгрузки истории, но не после правок или смены мастера', () => {
    const before = { monthKey: '2026-11', workerId: 'w1', bookings: [task], bookingHistoryFrom: '10.11.2026' };
    const after = { ...before, bookings: [extra, task], bookingHistoryFrom: null };
    expect(isCalendarHistoryMerge(before, after)).toBe(true);
    expect(isCalendarHistoryMerge(before, { ...after, bookings: [extra, { ...task, time: '11:00' }] })).toBe(false);
    expect(isCalendarHistoryMerge(before, { ...after, workerId: 'w2' })).toBe(false);
    expect(isCalendarHistoryMerge(before, { ...after, monthKey: '2026-12' })).toBe(false);
    expect(isCalendarHistoryMerge(after, { ...after, bookings: [extra] })).toBe(false);
  });

  it('сохраняет порядок записей и пустые дни, учитывает работу по допуслуге', () => {
    const records = [task, foreign, extra, { ...task, date: '20.12.2026' }];
    expect(upcomingWorkerDays(records, 'w1', [today, tomorrow])).toEqual([
      { date: today, tasks: [task, extra] },
      { date: tomorrow, tasks: [] },
    ]);
    expect(upcomingWorkerDays(records, 'w2', [today])[0].tasks).toEqual([foreign, extra]);
    expect(upcomingWorkerDays([{ ...task, date: tomorrow }], 'w1', [today])[0].tasks).toEqual([]);
  });

  it('сортирует свои записи по времени в календаре и пропускает отменённые', () => {
    const records: WorkerCalendarBooking[] = [
      task, foreign, extra, { ...task, date: ' ' }, { ...task, status: 'cancelled' },
    ];
    expect(groupWorkerCalendar(records, 'w1')).toEqual({ [today]: [extra, task] });
    expect(records[0]).toBe(task);
  });

  it('ищет по полям календаря и полной записи, исключает чужие телефоны', () => {
    const records = [task, extra, foreign];
    const calendar = records.map(({ clientPhone: _, ...row }) => row);
    expect(searchWorkerCalendar(calendar, records, 'w1', '  ')).toBe(calendar);
    expect(searchWorkerCalendar(calendar, records, 'w1', '1112233')).toEqual([calendar[0]]);
    expect(searchWorkerCalendar(calendar, [], 'w1', 'воск')).toEqual([calendar[1]]);
    expect(searchWorkerCalendar([], records, 'w1', 'воск')).toEqual([]);
  });
});
