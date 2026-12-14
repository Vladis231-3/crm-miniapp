import { expect, it } from 'vitest';
import { reconcileNotifications } from './notifications';

const row = {
  id: 'n1', recipientId: 'w1', recipientRole: 'worker' as const,
  message: 'Новая запись', read: false, createdAt: '2026-01-02T10:00:00Z',
};
const incoming = [row, { ...row, id: 'n2' }];
const current = reconcileNotifications([], incoming);

it('preserves the notifications reference when polling returns the same data', () => {
  const copy = incoming.map(item => ({ ...item, createdAt: '2026-01-02T13:00:00+03:00' }));
  expect(reconcileNotifications(current, copy)).toBe(current);
});

it('applies changes to notifications, their order and recipients', () => {
  for (const change of [
    { read: true }, { message: 'Отменена' }, { recipientId: 'w2' }, { createdAt: '2026-01-02T10:05:00Z' },
  ]) {
    const updated = reconcileNotifications(current, [{ ...row, ...change }, incoming[1]]);
    expect(updated).not.toBe(current);
    expect(updated[0].createdAt).toBeInstanceOf(Date);
  }
  expect(reconcileNotifications(current, [...incoming].reverse())[0].id).toBe('n2');
  expect(reconcileNotifications(current, [])).toEqual([]);
});
