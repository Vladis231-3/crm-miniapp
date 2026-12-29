/** Повтор незавершённого запроса использует тот же ключ, в том числе после
 * перезагрузки. В хранилище попадают только отпечаток и случайный ключ. */
const pending = new Map<string, string>();
const sending = new Map<string, Promise<unknown>>();

export function newClientRequestId(): string {
  return globalThis.crypto?.randomUUID?.() ??
    `${Date.now().toString(36)}-${Math.random().toString(36).slice(2)}`;
}

async function storageKey(serialized: string) {
  if (globalThis.crypto?.subtle) {
    try {
      const bytes = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(serialized));
      const digest = Array.from(new Uint8Array(bytes), x => x.toString(16).padStart(2, '0')).join('');
      return { name: `crm:pending:${digest}`, persist: true };
    } catch { /* некоторые WebView не дают доступ к Web Crypto */ }
  }
  return { name: serialized, persist: false };
}

async function sendWithKey<T>(serialized: string, send: (key: string) => Promise<T>): Promise<T> {
  const { name, persist } = await storageKey(serialized);
  const acquire = () => {
    let key = pending.get(name);
    if (!key && persist) {
      try { key = localStorage.getItem(name) ?? undefined; } catch { /* private WebView */ }
    }
    key ||= newClientRequestId();
    pending.set(name, key);
    if (persist) {
      try { localStorage.setItem(name, key); } catch { /* используется память вкладки */ }
    }
    return key;
  };
  let key: string;
  try {
    key = persist && globalThis.navigator?.locks
      ? await navigator.locks.request(name, acquire)
      : acquire();
  } catch {
    // Web Locks может существовать, но быть запрещён политикой WebView.
    key = acquire();
  }
  const result = await send(key);
  if (pending.get(name) === key) pending.delete(name);
  if (persist) {
    try {
      if (localStorage.getItem(name) === key) localStorage.removeItem(name);
    } catch { /* используется память вкладки */ }
  }
  return result;
}

export function submitOnce<T>(
  scope: string,
  draft: unknown,
  send: (key: string) => Promise<T>,
): Promise<T> {
  const serialized = JSON.stringify([scope, draft], (_name, value) =>
    value && typeof value === 'object' && !Array.isArray(value)
      ? Object.fromEntries(Object.keys(value).sort().map(key => [key, value[key]]))
      : value);
  const inFlight = sending.get(serialized);
  if (inFlight) return inFlight as Promise<T>;
  const request = sendWithKey(serialized, send).finally(() => sending.delete(serialized));
  sending.set(serialized, request);
  return request;
}
