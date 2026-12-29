import { afterEach, expect, it, vi } from 'vitest';
import { submitOnce } from './requestIntent';

function storage() {
  const values = new Map<string, string>();
  vi.stubGlobal('localStorage', {
    setItem: (key: string, value: string) => values.set(key, value),
    getItem: (key: string) => values.get(key) ?? null,
    removeItem: (key: string) => values.delete(key),
  });
  return values;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

it('sends one concurrent POST and allows a second intentional operation after success', async () => {
  const values = storage();
  const send = vi.fn(async (key: string) => key);
  const a = submitOnce('stock:admin', { name: 'Шампунь', qty: 5 }, send);
  const b = submitOnce('stock:admin', { qty: 5, name: 'Шампунь' }, send);
  expect(await a).toBe(await b);
  expect(send).toHaveBeenCalledTimes(1);
  expect(values.size).toBe(0);
  const next = await submitOnce('stock:admin', { qty: 5, name: 'Шампунь' }, send);
  expect(next).not.toBe(await a);
  expect(send).toHaveBeenCalledTimes(2);
});

it('recovers the key across reloads without persisting the client, amount or note', async () => {
  const values = storage();
  const draft = { clientId: 'private-client', amount: 812345, note: 'private note' };
  let saved = '';
  await expect(submitOnce('topup:owner', draft, async key => {
    saved = key;
    throw new Error('lost reply');
  })).rejects.toThrow('lost reply');
  expect(values.size).toBe(1);
  expect([...values.keys()][0]).toMatch(/^crm:pending:[0-9a-f]{64}$/);
  expect([...values.values()]).toEqual([saved]);
  vi.resetModules();
  const fresh = await import('./requestIntent');
  const same = await fresh.submitOnce('topup:owner', { note: draft.note, amount: 812345, clientId: draft.clientId }, async key => key);
  expect(same).toBe(saved);
  expect(values.size).toBe(0);
});

it('isolates other actors, actions and changed drafts even when web locks are denied', async () => {
  const values = storage();
  vi.stubGlobal('navigator', { locks: { request: async () => { throw new Error('denied'); } } });
  const draft = { amount: 800, clientId: 'client-1' };
  let saved = '';
  await expect(submitOnce('topup:owner', draft, async key => {
    saved = key;
    throw new Error('503');
  })).rejects.toThrow('503');
  const send = async (key: string) => key;
  expect(await submitOnce('topup:admin', draft, send)).not.toBe(saved);
  expect(await submitOnce('adjust:owner', draft, send)).not.toBe(saved);
  expect(await submitOnce('topup:owner', { ...draft, amount: 801 }, send)).not.toBe(saved);
  expect(await submitOnce('topup:owner', draft, send)).toBe(saved);
  expect(values.size).toBe(0);
});

it('retries in memory if the embedded browser disables storage or hashing', async () => {
  const values = storage();
  vi.stubGlobal('crypto', { subtle: { digest: async () => { throw new Error('unavailable'); } } });
  let saved = '';
  await expect(submitOnce('wash:owner', { price: 99 }, async key => {
    saved = key;
    throw new Error('503');
  })).rejects.toThrow('503');
  expect(values.size).toBe(0);
  const key = await submitOnce('wash:owner', { price: 99 }, async id => id);
  expect(key).toBe(saved);
});
