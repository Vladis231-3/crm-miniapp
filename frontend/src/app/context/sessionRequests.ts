import type { SessionInfo } from './AppContext';

type SessionResponse = {
  session: SessionInfo;
  bookingHistoryFrom?: string | null;
};

// Один экземпляр на AppProvider. Смена роли, в том числе предпросмотр,
// отделяет незавершённые запросы предыдущей сессии от новой.
export function createSessionRequests<T extends SessionResponse>(
  fetchSession: (includeHistory: boolean) => Promise<T>,
  applySession: (data: T) => void,
  applyHistory: (data: T) => void,
) {
  let active: {
    session: SessionInfo;
    partial: boolean;
    history?: Promise<void>;
    refresh?: Promise<void>;
  } | null = null;
  let restoring: Promise<void> | undefined;

  function start(data: T) {
    active = { session: data.session, partial: !!data.bookingHistoryFrom };
    applySession(data);
  }

  function restore() {
    if (restoring) return restoring;
    const request = fetchSession(false).then(data => {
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

  function checkSession(expected: SessionInfo, actual: SessionInfo) {
    if (expected.role !== actual.role || expected.actorId !== actual.actorId
      || expected.sessionId !== actual.sessionId || !!expected.isPreview !== !!actual.isPreview) {
      throw new Error('Сессия изменилась. Откройте приложение заново.');
    }
  }

  function loadBookingHistory(): Promise<void> {
    const current = active;
    if (!current?.partial) return Promise.resolve();
    if (current.history) return current.history;
    const previous = current.refresh;
    current.history = (async () => {
      if (previous) await previous.catch(() => undefined);
      if (current !== active || !current.partial) return;
      const data = await fetchSession(true);
      if (current !== active) return;
      checkSession(current.session, data.session);
      if (data.bookingHistoryFrom) throw new Error('Не удалось получить полную историю записей.');
      // Не перезаписываем несохранённые настройки при переходе в календарь.
      applyHistory(data);
      current.partial = false;
    })().finally(() => {
      current.history = undefined;
    });
    return current.history;
  }

  async function refreshBootstrap() {
    const current = active;
    if (!current) return;
    // Обновление после мутации должно увидеть её результат, даже если
    // параллельно запустили загрузку старых заказов.
    const previous = current.history;
    const request = (async () => {
      if (previous) await previous.catch(() => undefined);
      if (current !== active) return;
      const data = await fetchSession(!current.partial);
      if (current !== active || current.refresh !== request) return;
      checkSession(current.session, data.session);
      applySession(data);
      current.partial = !!data.bookingHistoryFrom;
    })();
    current.refresh = request;
    try {
      await request;
    } finally {
      if (current.refresh === request) current.refresh = undefined;
    }
  }

  return { start, clear, restore, loadBookingHistory, refreshBootstrap };
}
