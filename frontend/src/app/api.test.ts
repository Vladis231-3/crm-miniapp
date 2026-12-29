import { afterEach, describe, expect, it, vi } from 'vitest';
import { ApiError, apiRequest, recoverSubmission } from './api';

function garble(text: string, encoding = 'windows-1251') {
  return new TextDecoder(encoding).decode(new TextEncoder().encode(text));
}

function respond(body: unknown, status = 200) {
  vi.stubGlobal('window', {});
  vi.stubGlobal('fetch', async () => new Response(JSON.stringify(body), { status }));
}

afterEach(() => vi.unstubAllGlobals());

describe('API response text', () => {
  it('preserves ordinary text and JSON data across large histories', async () => {
    const data = Array.from({ length: 1200 }, (_, i) => ({
      name: 'Клиент №' + i, car: 'Citroën', services: ['Мойка', 'Мойка', '✨ 100 ₽'],
      details: { id: 'b' + i, price: i, paid: true, note: null },
    }));
    respond(data);
    expect(await apiRequest('/test')).toEqual(data);
  });

  it('repairs repeated values, multiple layers and dynamic keys inside arrays', async () => {
    const name = 'Мойка';
    const key = garble(name);
    const price = 'Цена — 100 ₽ 🚗';
    const brokenPrice = garble(price, 'windows-1252');
    respond([{ [key]: [brokenPrice, brokenPrice, garble(key), garble('В').replace('’', "'")] }]);
    expect(await apiRequest('/test')).toEqual([{ [name]: [price, price, name, 'В'] }]);
  });

  it('keeps the last value when keys coincide after repair', async () => {
    const key = garble('Услуги');
    respond([{ [key]: 1, Услуги: 2 }, { Услуги: 3, [key]: 4 }]);
    expect(await apiRequest('/test')).toEqual([{ Услуги: 2 }, { Услуги: 4 }]);
  });

  it('decodes server error messages too', async () => {
    respond({ detail: garble('Ошибка записи') }, 422);
    await expect(apiRequest('/test')).rejects.toThrow('Ошибка записи');
  });
});


describe('recovering a lost response', () => {
  it.each([401, 403, 409, 422, 429])('keeps API error %s without a second request', async status => {
    respond({ detail: 'Не проведено' }, status);
    const lookup = vi.fn();
    await expect(recoverSubmission(() => apiRequest('/test'), lookup)).rejects.toMatchObject({ status });
    expect(lookup).not.toHaveBeenCalled();
  });

  it.each([new TypeError('offline'), new ApiError(503, 'unavailable'), new ApiError(408, 'timeout')])(
    'reads the saved result after %s without a second submit', async error => {
      const first = vi.fn().mockRejectedValue(error);
      const lookup = vi.fn().mockResolvedValue({ id: 'existing' });
      await expect(recoverSubmission(first, lookup)).resolves.toEqual({ id: 'existing' });
      expect(first).toHaveBeenCalledTimes(1);
      expect(lookup).toHaveBeenCalledTimes(1);
    },
  );

  it('distinguishes a missing entry from a conflict or an unconfirmed state', async () => {
    const first = new ApiError(500, 'не подтверждено');
    const send = async () => { throw first; };
    const fail = async (status: number) => { throw new ApiError(status, 'lookup'); };
    await expect(recoverSubmission(send, () => fail(404))).rejects.toBe(first);
    await expect(recoverSubmission(send, () => fail(409))).rejects.toMatchObject({ status: 409 });
    await expect(recoverSubmission(send, () => fail(503))).rejects.toThrow('с теми же данными');
  });
});
