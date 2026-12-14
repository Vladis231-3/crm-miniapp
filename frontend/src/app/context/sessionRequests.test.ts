import { describe, expect, it, vi } from 'vitest';
import { createSessionRequests } from './sessionRequests';

const session = { actorId: 'owner', role: 'owner' as const, sessionId: '', displayName: 'Owner' };
const recent = { session, bookingHistoryFrom: '01.02.2026' };
const full = { session, bookingHistoryFrom: null };

function setup() {
  const fetch = vi.fn(async (history: boolean) => history ? full : recent);
  const apply = vi.fn();
  const history = vi.fn();
  const requests = createSessionRequests(fetch, apply, history);
  return { fetch, apply, history, ...requests };
}

describe('session requests', () => {
  it('shares in-flight restores and history reads, keeping the expanded scope on refresh', async () => {
    const r = setup();
    await Promise.all([r.restore(), r.restore()]);
    expect(r.apply).toHaveBeenCalledTimes(1);
    await r.refreshBootstrap();
    await Promise.all([r.loadBookingHistory(), r.loadBookingHistory()]);
    await r.loadBookingHistory();
    await r.refreshBootstrap();
    expect(r.history).toHaveBeenCalledTimes(1);
    expect(r.fetch.mock.calls).toEqual([[false], [false], [true], [true]]);
  });

  it('discards late results after preview or logout', async () => {
    const r = setup();
    r.start(recent);
    const first = r.loadBookingHistory();
    r.start({ ...recent, session: { ...session, actorId: 'other' } });
    await first;
    await expect(r.loadBookingHistory()).rejects.toThrow('Сессия изменилась');
    r.start(recent);
    const second = r.loadBookingHistory();
    r.clear();
    await second;
    expect(r.history).not.toHaveBeenCalled();
  });

  it('allows retry after failure or an incomplete history response', async () => {
    const r = setup();
    r.start(recent);
    r.fetch.mockRejectedValueOnce(new Error('offline')).mockResolvedValueOnce(recent);
    await expect(r.loadBookingHistory()).rejects.toThrow('offline');
    await expect(r.loadBookingHistory()).rejects.toThrow('полную историю');
    await r.loadBookingHistory();
    expect(r.history).toHaveBeenCalledExactlyOnceWith(full);
  });

  it('keeps mutation refreshes and history ordered whichever request starts first', async () => {
    const r = setup();
    r.start(recent);
    await Promise.all([r.refreshBootstrap(), r.loadBookingHistory()]);
    r.start(recent);
    await Promise.all([r.loadBookingHistory(), r.refreshBootstrap()]);
    expect(r.fetch.mock.calls).toEqual([[false], [true], [true], [true]]);
    expect(r.apply).toHaveBeenLastCalledWith(full);
    expect(r.history).toHaveBeenCalledTimes(2);
  });
});
