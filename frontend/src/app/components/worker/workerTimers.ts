// Ограничиваем ожидание, не повторяя изменения статуса автоматически.
export async function withWorkerTimeout<T>(request: (signal: AbortSignal) => Promise<T>): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 30_000);
  try {
    return await request(controller.signal);
  } catch (error) {
    if (controller.signal.aborted) {
      throw new Error('Сервер не ответил вовремя. Перед повтором обновите данные и проверьте статус записи.', { cause: error });
    }
    throw error;
  } finally {
    clearTimeout(timer);
  }
}

// При возвращении обновляем сразу и отсчитываем следующий интервал заново.
export function runWhileVisible(tick: () => void, delay: number) {
  let interval: ReturnType<typeof setInterval> | undefined;
  const onVisibilityChange = () => {
    clearInterval(interval);
    if (document.hidden) return;
    tick();
    interval = setInterval(tick, delay);
  };
  if (!document.hidden) interval = setInterval(tick, delay);
  document.addEventListener('visibilitychange', onVisibilityChange);
  return () => {
    clearInterval(interval);
    document.removeEventListener('visibilitychange', onVisibilityChange);
  };
}

export function bookingStartTime(value?: string | null) {
  if (!value) return null;
  // Бэкенд пишет UTC, SQLite может вернуть дату без смещения.
  const time = Date.parse(/(?:Z|[+-]\d\d:?\d\d)$/i.test(value) ? value : value + 'Z');
  return Number.isFinite(time) ? time : null;
}

export function elapsedTime(start: number, now: number) {
  const seconds = Math.max(0, Math.floor((now - start) / 1000));
  return [Math.floor(seconds / 3600), Math.floor(seconds / 60) % 60, seconds % 60]
    .map(part => String(part).padStart(2, '0')).join(':');
}
