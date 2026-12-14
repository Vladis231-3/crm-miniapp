import { describe, expect, it, vi } from 'vitest';
import { createSessionRequests, type BookingHistoryPage } from './sessionRequests';

const session = { actorId: 'owner', role: 'owner' as const, sessionId: '', displayName: 'Owner' };
const recent = { session, bookingHistoryFrom: '01.02.2026' };
const page: BookingHistoryPage<string> = { session, bookings: ['old'], nextAfterId: null };

function setup() {
  const fetch = vi.fn(async () => recent);
  const pages = vi.fn(async (_before: string, _after: string | null) => page);
  const apply = vi.fn();
  const history = vi.fn();
  const requests = createSessionRequests(fetch, pages, apply, history);
  return { fetch, pages, apply, history, ...requests };
}

describe('session requests', () => {
  it('shares in-flight restores and page reads and applies the complete result once', async () => {
    const r = setup();
    await Promise.all([r.restore(), r.restore()]);
    expect(r.apply).toHaveBeenCalledTimes(1);
    await r.refreshBootstrap();
    expect(r.pages).not.toHaveBeenCalled();
    r.pages.mockResolvedValueOnce({ ...page, bookings: ['first'], nextAfterId: 'first' });
    await Promise.all([r.loadBookingHistory(), r.loadBookingHistory()]);
    await r.loadBookingHistory();
    expect(r.pages.mock.calls).toEqual([['01.02.2026', null], ['01.02.2026', 'first']]);
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['first', 'old']);
    await r.refreshBootstrap();
    expect(r.apply).toHaveBeenLastCalledWith(recent, ['old']);
  });

  it('discards late results after preview or logout', async () => {
    const r = setup();
    r.start(recent);
    const save = r.beginBookingChange();
    const first = r.loadBookingHistory();
    r.start({ ...recent, session: { ...session, actorId: 'other' } });
    await first;
    expect(save).toThrow('Сессия изменилась');
    await expect(r.loadBookingHistory()).rejects.toThrow('Сессия изменилась');
    r.start(recent);
    const second = r.loadBookingHistory();
    r.clear();
    await second;
    expect(r.history).not.toHaveBeenCalled();
  });

  it('discards incomplete results on failure and allows retry', async () => {
    const r = setup();
    r.start(recent);
    r.pages.mockResolvedValueOnce({ ...page, nextAfterId: 'old' }).mockRejectedValueOnce(new Error('offline'));
    await expect(r.loadBookingHistory()).rejects.toThrow('offline');
    expect(r.history).not.toHaveBeenCalled();
    await r.loadBookingHistory();
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['old']);
  });

  it('keeps refreshes and history ordered whichever request starts first', async () => {
    const r = setup();
    r.start(recent);
    await Promise.all([r.refreshBootstrap(), r.loadBookingHistory()]);
    r.start(recent);
    await Promise.all([r.loadBookingHistory(), r.refreshBootstrap()]);
    expect(r.apply).toHaveBeenLastCalledWith(recent, ['old']);
    expect(r.history).toHaveBeenCalledTimes(2);
    expect(r.pages).toHaveBeenCalledTimes(3);
  });

  it('never applies an obsolete page or session after a local booking change', async () => {
    const r = setup();
    r.start(recent);
    const refresh = r.refreshBootstrap();
    r.beginBookingChange()();
    await refresh;
    expect(r.fetch).toHaveBeenCalledTimes(2);
    r.pages.mockResolvedValueOnce({ ...page, bookings: ['deleted'] });
    const read = r.loadBookingHistory();
    r.beginBookingChange()();
    await read;
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['old']);
  });
});
