import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiRequest } from './api';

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
