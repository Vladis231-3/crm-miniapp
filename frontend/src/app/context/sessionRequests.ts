import type { SessionInfo } from './AppContext';
import { parseFlexibleDate } from '../utils/date';

type DatedBooking = { id: string; date: string; time: string; createdAt: Date };

export function mergeBookingHistory<T extends DatedBooking>(current: T[], older: T[]): T[] {
  // При смене статуса запись может попасть и в сессию, и в архив.
  const rows = new Map(current.map(row => [row.id, row]));
  for (const row of older) {
    if (!rows.has(row.id)) rows.set(row.id, row);
  }
  // Такой же порядок, как при входе. Преобразуем дату один раз на день.
  const days = new Map<string, number>();
  const day = (value: string) => {
    if (!days.has(value)) days.set(value, parseFlexibleDate(value)?.getTime() ?? 0);
    return days.get(value)!;
  };
  return [...rows.values()].sort((a, b) => day(b.date) - day(a.date)
    || b.time.localeCompare(a.time) || b.createdAt.getTime() - a.createdAt.getTime());
}

type SessionResponse = {
  session: SessionInfo;
  bookingHistoryFrom?: string | null;
  clientsDeferred?: boolean;
};

export type BookingHistoryPage<Row> = {
  session: SessionInfo;
  bookings: Row[];
  nextAfterId: string | null;
};

export type ClientDirectoryPage<Row> = {
  session: SessionInfo;
  clients: Row[];
  clientCount: number;
  nextAfterId: string | null;
};

type ActiveSession = {
  directoryPending: boolean;
  directory?: Promise<void>;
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
export function createSessionRequests<T extends SessionResponse, Row, ClientRow extends { id: string } = { id: string }>(
  fetchSession: () => Promise<T>,
  fetchPage: (before: string, afterId: string | null, role: SessionInfo['role']) => Promise<BookingHistoryPage<Row>>,
  applySession: (data: T, history?: Row[]) => void,
  applyHistory: (rows: Row[]) => void,
  directory?: {
    fetch: (afterId: string | null) => Promise<ClientDirectoryPage<ClientRow>>;
    apply: (rows: ClientRow[]) => void;
  },
) {
  let active: ActiveSession | null = null;
  let restoring: Promise<void> | undefined;

  function start(data: T) {
    active = {
      session: data.session, from: data.bookingHistoryFrom ?? null, revision: 0,
      directoryPending: !!data.clientsDeferred,
    };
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

  function beginChange() {
    const current = active;
    return () => {
      if (!current || current !== active) throw new Error('Сессия изменилась. Обновите записи.');
      current.revision++;
    };
  }

  async function readPages(current: ActiveSession, before: string, revision: number) {
    const rows: Row[] = [];
    const cursors = new Set<string>();
    let afterId: string | null = null;
    do {
      const page = await fetchPage(before, afterId, current.session.role);
      if (active !== current || current.revision !== revision) return null;
      checkSession(current.session, page.session);
      rows.push(...page.bookings);
      if (page.nextAfterId) {
        if (cursors.has(page.nextAfterId) || !page.bookings.length) throw new Error('Не удалось загрузить историю.');
        cursors.add(page.nextAfterId);
      }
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

  async function readDirectory(current: ActiveSession, revision: number) {
    if (!directory) throw new Error('Справочник недоступен.');
    const rows = new Map<string, ClientRow>();
    const cursors = new Set<string>();
    let cursor: string | null = null;
    let count: number | undefined;
    const changed = () => new Error('Список клиентов изменился. Загрузите его ещё раз.');
    do {
      const page = await directory.fetch(cursor);
      if (current !== active || current.revision !== revision) return null;
      checkSession(current.session, page.session);
      count ??= page.clientCount;
      if (count !== page.clientCount) throw changed();
      for (const row of page.clients) {
        if (rows.has(row.id)) throw changed();
        rows.set(row.id, row);
      }
      cursor = page.nextAfterId;
      if (cursor && (cursors.has(cursor) || !page.clients.length)) throw changed();
      if (cursor) cursors.add(cursor);
    } while (cursor);
    if (rows.size !== count) throw changed();
    return [...rows.values()];
  }

  function loadClientDirectory(): Promise<void> {
    const current = active;
    if (!current?.directoryPending) return Promise.resolve();
    if (current.directory) return current.directory;
    const previous = current.refresh;
    current.directory = (async () => {
      if (previous) await previous.catch(() => undefined);
      while (current === active && current.directoryPending) {
        const revision = current.revision;
        const rows = await readDirectory(current, revision);
        if (!rows || current !== active || current.revision !== revision) continue;
        directory!.apply(rows);
        current.directoryPending = false;
      }
    })().finally(() => { current.directory = undefined; });
    return current.directory;
  }

  async function refreshBootstrap() {
    const current = active;
    if (!current) return;
    const previous = current.history || current.directory
      ? Promise.allSettled([current.history, current.directory]) : undefined;
    const request = (async () => {
      if (previous) await previous.catch(() => undefined);
      while (current === active) {
        const revision = current.revision;
        let data = await fetchSession();
        if (current !== active || current.refresh !== request) return;
        checkSession(current.session, data.session);
        if (current.revision !== revision) continue;
        // Сохраняем заполненные формы, пока обновляется уже открытый справочник.
        if (data.clientsDeferred && !current.directoryPending) {
          const clients = await readDirectory(current, revision);
          if (current !== active || current.refresh !== request) return;
          if (!clients || current.revision !== revision) continue;
          data = { ...data, clients, clientCount: clients.length, clientsDeferred: false };
        }
        const from = data.bookingHistoryFrom;
        // Экраны администратора и мастера запрашивают архив только пока он
        // нужен. Сохранение зарплаты или профиля не должно скачивать его снова.
        const keepFullHistory = current.session.role === 'owner' || current.session.role === 'accountant';
        if (keepFullHistory && !current.from && from) {
          const rows = await readPages(current, from, revision);
          if (current !== active || current.refresh !== request) return;
          if (!rows || current.revision !== revision) continue;
          applySession(data, rows);
        } else {
          applySession(data);
          current.from = from ?? null;
        }
        current.directoryPending = !!data.clientsDeferred;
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

  return { start, clear, restore, loadBookingHistory, loadClientDirectory, refreshBootstrap, beginChange };
}
