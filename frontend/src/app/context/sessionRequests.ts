import type { SessionInfo } from './AppContext';

type SessionResponse = {
  session: SessionInfo;
  bookingHistoryFrom?: string | null;
};

export type BookingHistoryPage<Row> = {
  session: SessionInfo;
  bookings: Row[];
  nextAfterId: string | null;
};

type ActiveSession = {
  session: SessionInfo;
  from: string | null;
  revision: number;
  history?: Promise<void>;
  refresh?: Promise<void>;
};

function checkSession(expected: SessionInfo, actual: SessionInfo) {
  if (expected.role !== actual.role || expected.actorId !== actual.actorId
    || expected.sessionId !== actual.sessionId || !!expected.isPreview !== !!actual.isPreview) {
    throw new Error('Сессия изменилась. Откройте приложение заново.');
  }
}

// Один экземпляр на AppProvider. До конца последней страницы интерфейс
// не должен показывать итоги или результаты поиска по части истории.
export function createSessionRequests<T extends SessionResponse, Row>(
  fetchSession: () => Promise<T>,
  fetchPage: (before: string, afterId: string | null) => Promise<BookingHistoryPage<Row>>,
  applySession: (data: T, history?: Row[]) => void,
  applyHistory: (rows: Row[]) => void,
) {
  let active: ActiveSession | null = null;
  let restoring: Promise<void> | undefined;

  function start(data: T) {
    active = { session: data.session, from: data.bookingHistoryFrom ?? null, revision: 0 };
    applySession(data);
  }

  function restore() {
    if (restoring) return restoring;
    const request = fetchSession().then(data => {
      if (request === restoring && !active) start(data);
    }).finally(() => {
      if (request === restoring) restoring = undefined;
    });
    restoring = request;
    return request;
  }

  function clear() {
    active = null;
    restoring = undefined;
  }

  function beginBookingChange() {
    const current = active;
    return () => {
      if (!current || current !== active) throw new Error('Сессия изменилась. Обновите записи.');
      current.revision++;
    };
  }

  async function readPages(current: ActiveSession, before: string, revision: number) {
    const rows: Row[] = [];
    let afterId: string | null = null;
    do {
      const page = await fetchPage(before, afterId);
      if (active !== current || current.revision !== revision) return null;
      checkSession(current.session, page.session);
      rows.push(...page.bookings);
      if (page.nextAfterId && page.nextAfterId === afterId) throw new Error('Не удалось загрузить историю.');
      afterId = page.nextAfterId;
    } while (afterId);
    return rows;
  }

  function loadBookingHistory(): Promise<void> {
    const current = active;
    if (!current?.from) return Promise.resolve();
    if (current.history) return current.history;
    const previous = current.refresh;
    current.history = (async () => {
      if (previous) await previous.catch(() => undefined);
      while (current === active && current.from) {
        const revision = current.revision;
        const rows = await readPages(current, current.from, revision);
        if (!rows || current !== active || current.revision !== revision) continue;
        applyHistory(rows);
        current.from = null;
      }
    })().finally(() => {
      current.history = undefined;
    });
    return current.history;
  }

  async function refreshBootstrap() {
    const current = active;
    if (!current) return;
    const previous = current.history;
    const request = (async () => {
      if (previous) await previous.catch(() => undefined);
      while (current === active) {
        const revision = current.revision;
        const data = await fetchSession();
        if (current !== active || current.refresh !== request) return;
        checkSession(current.session, data.session);
        if (current.revision !== revision) continue;
        const from = data.bookingHistoryFrom;
        if (!current.from && from) {
          const rows = await readPages(current, from, revision);
          if (current !== active || current.refresh !== request) return;
          if (!rows || current.revision !== revision) continue;
          applySession(data, rows);
        } else {
          applySession(data);
          current.from = from ?? null;
        }
        return;
      }
    })();
    current.refresh = request;
    try {
      await request;
    } finally {
      if (current.refresh === request) current.refresh = undefined;
    }
  }

  return { start, clear, restore, loadBookingHistory, refreshBootstrap, beginBookingChange };
}
