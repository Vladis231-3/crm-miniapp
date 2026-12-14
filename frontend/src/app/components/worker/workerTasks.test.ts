import { describe, expect, it } from 'vitest';
import type { Booking } from '../../context/AppContext';
import type { WorkerCalendarBooking } from './WorkerCalendar';
import { groupWorkerCalendar, searchWorkerCalendar, upcomingWorkerDays } from './workerTasks';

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
