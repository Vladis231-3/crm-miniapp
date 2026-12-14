import { afterEach, expect, it, vi } from 'vitest';
import { bookingStartTime, elapsedTime, runWhileVisible, withWorkerTimeout } from './workerTimers';

afterEach(() => {
  vi.useRealTimers();
  vi.unstubAllGlobals();
});

it('прерывает зависший запрос без повтора и освобождает таймер после успеха', async () => {
  vi.useFakeTimers();
  const request = vi.fn((signal: AbortSignal) => new Promise((_resolve, reject) => {
    signal.addEventListener('abort', () => reject(signal.reason));
  }));
  const pending = withWorkerTimeout(request);
  vi.advanceTimersByTime(30_000);
  await expect(pending).rejects.toThrow('проверьте статус записи');
  expect(request).toHaveBeenCalledTimes(1);
  await expect(withWorkerTimeout(async () => 'ok')).resolves.toBe('ok');
  expect(vi.getTimerCount()).toBe(0);
});

it('после возврата выполняет один запрос сразу и следующий через полный интервал', () => {
  vi.useFakeTimers();
  const page = Object.assign(new EventTarget(), { hidden: false });
  vi.stubGlobal('document', page);
  const tick = vi.fn();
  const stop = runWhileVisible(tick, 30_000);
  vi.advanceTimersByTime(29_000);
  page.hidden = true;
  page.dispatchEvent(new Event('visibilitychange'));
  expect(vi.getTimerCount()).toBe(0);
  vi.advanceTimersByTime(60_000);
  expect(tick).not.toHaveBeenCalled();
  page.hidden = false;
  page.dispatchEvent(new Event('visibilitychange'));
  vi.advanceTimersByTime(29_999);
  expect(tick).toHaveBeenCalledTimes(1);
  vi.advanceTimersByTime(1);
  expect(tick).toHaveBeenCalledTimes(2);
  stop();
  page.dispatchEvent(new Event('visibilitychange'));
  expect(tick).toHaveBeenCalledTimes(2);
  expect(vi.getTimerCount()).toBe(0);
});

it('считает продолжительность по времени старта с сервера, в том числе после сна', () => {
  const start = Date.UTC(2026, 11, 14, 6);
  expect(bookingStartTime('2026-12-14T06:00:00')).toBe(start);
  expect(bookingStartTime('2026-12-14T06:00:00Z')).toBe(start);
  expect(bookingStartTime('2026-12-14T09:00:00+03:00')).toBe(start);
  expect(bookingStartTime('')).toBeNull();
  expect(bookingStartTime('invalid')).toBeNull();
  expect(elapsedTime(start, start + 3_723_500)).toBe('01:02:03');
  expect(elapsedTime(start, start - 1)).toBe('00:00:00');
});
