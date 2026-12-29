import { describe, expect, it, vi } from 'vitest';
import { createSessionRequests, mergeBookingHistory, type BookingHistoryPage } from './sessionRequests';

it('keeps current bookings and sorts archive pages by day, time and creation date', () => {
  const current = { id: 'a', date: '01.02.2026', time: '12:00', createdAt: new Date(5000) };
  const older = [
    { ...current, id: 'b', date: '31.01.2026' },
    { ...current, id: 'c', date: '2026-02-01', time: '13:00' },
    { ...current, id: 'd', createdAt: new Date(4000) },
    { ...current, time: '18:00' },
  ];
  const merged = mergeBookingHistory([current], older);
  expect(merged.map(row => row.id)).toEqual(['c', 'a', 'd', 'b']);
  expect(merged[1]).toBe(current);
});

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
    expect(r.pages.mock.calls).toEqual([['01.02.2026', null, 'owner'], ['01.02.2026', 'first', 'owner']]);
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['first', 'old']);
    await r.refreshBootstrap();
    expect(r.apply).toHaveBeenLastCalledWith(recent, ['old']);
  });

  it.each(['admin', 'worker'] as const)('loads %s history on demand again after a refresh', async role => {
    const actor = { ...session, role };
    const compact = { ...recent, session: actor };
    const pages = vi.fn(async () => ({ ...page, session: actor }));
    const apply = vi.fn();
    const history = vi.fn();
    const r = createSessionRequests(async () => compact, pages, apply, history);
    await r.restore();
    expect(pages).not.toHaveBeenCalled();
    await Promise.all([r.loadBookingHistory(), r.loadBookingHistory()]);
    expect(pages).toHaveBeenCalledExactlyOnceWith(compact.bookingHistoryFrom, null, role);
    await r.refreshBootstrap();
    expect(apply).toHaveBeenLastCalledWith(compact);
    expect(pages).toHaveBeenCalledTimes(1);
    await r.loadBookingHistory();
    expect(history).toHaveBeenCalledTimes(2);
  });

  it('rejects repeated history cursors without applying a partial history', async () => {
    const r = setup();
    r.start(recent);
    for (const cursor of ['a', 'b', 'a']) {
      r.pages.mockResolvedValueOnce({ ...page, nextAfterId: cursor });
    }
    await expect(r.loadBookingHistory()).rejects.toThrow('историю');
    expect(r.history).not.toHaveBeenCalled();
    await r.loadBookingHistory();
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['old']);
  });

  it('discards late results after preview or logout', async () => {
    const r = setup();
    r.start(recent);
    const save = r.beginChange();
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
    r.beginChange()();
    await refresh;
    expect(r.fetch).toHaveBeenCalledTimes(2);
    r.pages.mockResolvedValueOnce({ ...page, bookings: ['deleted'] });
    const read = r.loadBookingHistory();
    r.beginChange()();
    await read;
    expect(r.history).toHaveBeenCalledExactlyOnceWith(['old']);
  });
});


describe('deferred client directory', () => {
  const snapshot = { session, clientsDeferred: true, clientCount: 2, clients: [] };
  const last = { session, clients: [{ id: 'b' }], clientCount: 2, nextAfterId: null as string | null };
  const first = { ...last, clients: [{ id: 'a' }], nextAfterId: 'a' };
  function directory() {
    const apply = vi.fn();
    const update = vi.fn();
    const fetch = vi.fn(async (afterId: string | null) => afterId ? last : first);
    const requests = createSessionRequests(async () => snapshot, async () => page, update, vi.fn(), { apply, fetch });
    requests.start(snapshot);
    return { ...requests, apply, update, fetch };
  }

  it('only loads when requested and keeps the full list on refresh', async () => {
    const r = directory();
    expect(r.fetch).not.toHaveBeenCalled();
    await Promise.all([r.loadClientDirectory(), r.loadClientDirectory()]);
    const clients = [{ id: 'a' }, { id: 'b' }];
    expect(r.apply).toHaveBeenCalledExactlyOnceWith(clients);
    expect(r.fetch.mock.calls).toEqual([[null], ['a']]);
    await r.refreshBootstrap();
    expect(r.update).toHaveBeenLastCalledWith({ ...snapshot, clientsDeferred: false, clients });
  });

  it('discards stale clients after a local change while a page was loading', async () => {
    const r = directory();
    r.fetch.mockResolvedValueOnce({ ...first, clients: [{ id: 'previous' }] });
    const read = r.loadClientDirectory();
    r.beginChange()();
    await read;
    expect(r.apply).toHaveBeenCalledExactlyOnceWith([{ id: 'a' }, { id: 'b' }]);
    expect(r.fetch).toHaveBeenCalledTimes(3);
  });

  it('rejects a partial result and can retry from the beginning', async () => {
    const r = directory();
    r.fetch.mockResolvedValueOnce(first).mockRejectedValueOnce(new Error('offline'));
    await expect(r.loadClientDirectory()).rejects.toThrow('offline');
    expect(r.apply).not.toHaveBeenCalled();
    await r.loadClientDirectory();
    expect(r.apply).toHaveBeenCalledExactlyOnceWith([{ id: 'a' }, { id: 'b' }]);
  });

  it('rejects duplicates, a changed session and a missing page', async () => {
    const r = directory();
    r.fetch.mockResolvedValueOnce(first).mockResolvedValueOnce(first);
    await expect(r.loadClientDirectory()).rejects.toThrow('изменился');
    r.fetch.mockResolvedValueOnce({ ...first, session: { ...session, actorId: 'other' } });
    await expect(r.loadClientDirectory()).rejects.toThrow('Сессия изменилась');
    r.fetch.mockResolvedValueOnce(last);
    await expect(r.loadClientDirectory()).rejects.toThrow('изменился');
    expect(r.apply).not.toHaveBeenCalled();
  });

  it('discards late results after logout or role preview', async () => {
    const r = directory();
    const a = r.loadClientDirectory();
    r.start({ ...snapshot, session: { ...session, actorId: 'preview' } });
    await a;
    const b = r.loadClientDirectory();
    r.clear();
    await b;
    expect(r.apply).not.toHaveBeenCalled();
  });
});
