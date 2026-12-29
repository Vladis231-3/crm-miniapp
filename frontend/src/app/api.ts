const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || '').replace(/\/$/, '');

declare global {
  interface Window {
    Telegram?: {
      WebApp?: {
        initData?: string;
        initDataUnsafe?: {
          user?: {
            id?: number;
            first_name?: string;
            last_name?: string;
            username?: string;
          };
        };
        colorScheme?: 'light' | 'dark';
        themeParams?: Record<string, string>;
        version?: string;
        platform?: string;
        isExpanded?: boolean;
        viewportHeight?: number;
        viewportStableHeight?: number;
        headerColor?: string;
        backgroundColor?: string;
        isClosingConfirmationEnabled?: boolean;
        isVerticalSwipesEnabled?: boolean;
        ready?: () => void;
        expand?: () => void;
        close?: () => void;
        openLink?: (url: string) => void;
        enableClosingConfirmation?: () => void;
        disableClosingConfirmation?: () => void;
        disableVerticalSwipes?: () => void;
        enableVerticalSwipes?: () => void;
        setHeaderColor?: (color: string) => void;
        setBackgroundColor?: (color: string) => void;
        showAlert?: (message: string, callback?: () => void) => void;
        onEvent?: (event: string, callback: () => void) => void;
        offEvent?: (event: string, callback: () => void) => void;
        HapticFeedback?: {
          impactOccurred: (style: 'light' | 'medium' | 'heavy' | 'rigid' | 'soft') => void;
          notificationOccurred: (type: 'error' | 'success' | 'warning') => void;
          selectionChanged: () => void;
        };
        MainButton?: {
          show: () => void;
          hide: () => void;
          setText: (text: string) => void;
          onClick: (callback: () => void) => void;
          offClick: (callback: () => void) => void;
          enable: () => void;
          disable: () => void;
          showProgress: () => void;
          hideProgress: () => void;
          color: string;
          textColor: string;
          isVisible: boolean;
          isActive: boolean;
        };
        BackButton?: {
          show: () => void;
          hide: () => void;
          onClick: (callback: () => void) => void;
          offClick: (callback: () => void) => void;
          isVisible: boolean;
        };
      };
    };
  }
}

type RequestOptions = {
  method?: string;
  body?: object;
  signal?: AbortSignal;
};

function getInitData(): string {
  const fromTelegram = window.Telegram?.WebApp?.initData || '';
  if (fromTelegram) return fromTelegram;
  // P0: мок только для локальной разработки. В прод-сборке (import.meta.env.PROD)
  // VITE_MOCK_INIT_DATA игнорируется, иначе любая сборка с этим env обходит Telegram-auth.
  if (import.meta.env.DEV) return import.meta.env.VITE_MOCK_INIT_DATA || '';
  return '';
}

// Строгий детерминированный ремонт mojibake: строка является UTF-8 байтами,
// ошибочно декодированными как windows-1251/windows-1252/latin-1.
// Без эвристик и маркеров-слов — только строгие encode/decode (зеркало сервера).
const MOJIBAKE_ENCODINGS = ['windows-1251', 'windows-1252', 'iso-8859-1'];

const encodeMapCache = new Map<string, Map<string, number>>();
function getEncodeMap(encoding: string): Map<string, number> {
  const cached = encodeMapCache.get(encoding);
  if (cached) return cached;
  const map = new Map<string, number>();
  try {
    const bytes = new Uint8Array(256);
    for (let i = 0; i < 256; i++) bytes[i] = i;
    const chars = new TextDecoder(encoding).decode(bytes);
    for (let i = 0; i < chars.length; i++) {
      const ch = chars[i];
      if (!map.has(ch)) map.set(ch, i);
    }
  } catch { /* Кодировка недоступна в этой версии WebView. */ }
  for (let i = 0; i < 0x80; i++) {
    const ch = String.fromCharCode(i);
    if (!map.has(ch)) map.set(ch, i);
  }
  encodeMapCache.set(encoding, map);
  return map;
}

function encodeWith(str: string, encoding: string): Uint8Array | null {
  const map = getEncodeMap(encoding);
  const out = new Uint8Array(str.length);
  let remaining = 0;
  for (let i = 0; i < str.length; i++) {
    const b = map.get(str[i]);
    if (b === undefined) return null;
    // Быстро отсеиваем невозможные UTF-8 последовательности без исключений
    // на обычных русских словах. Окончательная проверка остаётся у TextDecoder.
    if (remaining > 0) {
      if (b < 0x80 || b > 0xbf) return null;
      remaining--;
    } else if (b >= 0x80) {
      if (b < 0xc2 || b > 0xf4) return null;
      remaining = b < 0xe0 ? 1 : b < 0xf0 ? 2 : 3;
    }
    out[i] = b;
  }
  return remaining === 0 ? out : null;
}

function decodeUtf8Strict(bytes: Uint8Array): string | null {
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch {
    return null;
  }
}

function cyrCount(s: string): number {
  const m = s.match(/[\u0400-\u04FF]/g);
  return m ? m.length : 0;
}

// Результат похож на починенное mojibake, а не на мусор:
// кириллица, ₽/€/№, русская типографика (— – « » … ’ “ ”),
// символы-диинги (★ ☀ →) и эмодзи (суррогатные пары + variation selector).
// Нужно, т.к. старые строки в БД бывают только из тире/кавычек/эмодзи
// без единой кириллической буквы — прежний гейт их отбрасывал.
function looksLikeFixedMojibake(s: string): boolean {
  if (cyrCount(s) > 0) return true;
  if (s.includes('\u20BD') || s.includes('\u20AC') || s.includes('\u2116')) return true;
  if (/[‑–—―‘’‚‛“”„‟…«»\u00A0]/.test(s)) return true;
  if (/[☀-➿⬀-⯿]/.test(s)) return true;
  if (s.includes('\uFE0F')) return true; // variation selector VS16 — признак эмодзи
  if (/[\uD800-\uDBFF][\uDC00-\uDFFF]/.test(s)) return true;
  return false;
}

function repairStep(value: string): string | null {
  const variants = [value];
  // Апостроф при конвертациях искажался: байт 0x92 (’) часто превращался в '/`
  if (value.includes("'") || value.includes('`')) variants.push(value.replace(/['`]/g, '\u2019'));
  for (const text of variants) {
    for (const encoding of MOJIBAKE_ENCODINGS) {
      const bytes = encodeWith(text, encoding);
      if (!bytes) continue;
      const fixed = decodeUtf8Strict(bytes);
      if (!fixed || fixed === value) continue;
      // Результат обязан быть похож на осмысленный текст (кириллица, ₽/€/№,
      // типографика, символы, эмодзи) — иначе это ложное срабатывание.
      if (!looksLikeFixedMojibake(fixed)) continue;
      return fixed;
    }
  }
  return null;
}

function repairMojibake(value: string): string {
  if (!value || !/[\u0080-\uFFFF]/.test(value)) return value;
  let current = value;
  for (let i = 0; i < 3; i++) {
    const step = repairStep(current);
    if (step === null) break;
    current = step;
  }
  return current;
}

function repairNested<T>(value: T): T {
  // Имена и названия услуг повторяются в истории. Кэш живёт только до
  // конца обработки текущего ответа и не удерживает длинные комментарии.
  const cache = new Map<string, string>();
  function fix(text: string): string {
    if (!/[\u0080-\uFFFF]/.test(text)) return text;
    const cached = cache.get(text);
    if (cached !== undefined) return cached;
    const fixed = repairMojibake(text);
    if (cache.size < 1024 && text.length <= 256) cache.set(text, fixed);
    return fixed;
  }

  // Работаем только со свежим JSON из response.json(). Новый объект нужен
  // лишь при переименовании ключей, чтобы сохранить порядок при совпадениях.
  function visit(item: unknown): unknown {
    if (typeof item === 'string') return fix(item);
    if (Array.isArray(item)) {
      for (let i = 0; i < item.length; i++) {
        const fixed = visit(item[i]);
        if (fixed !== item[i]) item[i] = fixed;
      }
    } else if (item && typeof item === 'object') {
      const obj = item as Record<string, unknown>;
      let rename = false;
      for (const key in obj) {
        if (!Object.prototype.hasOwnProperty.call(obj, key)) continue;
        if (!rename && fix(key) !== key) rename = true;
        const fixed = visit(obj[key]);
        if (fixed !== obj[key]) obj[key] = fixed;
      }
      if (rename) return Object.fromEntries(Object.keys(obj).map(key => [fix(key), obj[key]]));
    }
    return item;
  }
  return visit(value) as T;
}

async function getErrorDetail(response: Response) {
  let detail = `Ошибка сервера (${response.status})`;
  try {
    const payload = repairNested(await response.json());
    if (typeof payload?.detail === 'string') {
      detail = repairMojibake(payload.detail);
    } else if (Array.isArray(payload?.detail)) {
      const messages = payload.detail.map((err: { loc?: string[]; msg?: string }) => {
        const field = err.loc ? err.loc.filter((p) => p !== 'body').join('  ->  ') : '';
        const msg = repairMojibake(err.msg || 'неверное значение');
        return field ? `${field}: ${msg}` : msg;
      });
      detail = messages.join('\n');
    }
  } catch {
    // Не-JSON ответ прокси. Возвращаем сообщение с HTTP-кодом.
  }
  return detail;
}

function getDownloadFileName(response: Response, fallback: string) {
  const disposition = response.headers.get('content-disposition') || '';
  const utf8Match = disposition.match(/filename\*=UTF-8''([^;]+)/i);
  if (utf8Match?.[1]) {
    try {
      return repairMojibake(decodeURIComponent(utf8Match[1].trim().replace(/^"|"$/g, '')));
    } catch {
      return repairMojibake(utf8Match[1].trim().replace(/^"|"$/g, ''));
    }
  }
  const plainMatch = disposition.match(/filename="?([^"]+)"?/i);
  if (plainMatch?.[1]) {
    const raw = plainMatch[1].trim();
    // Сервер шлёт plain filename как latin1 (байты UTF-8 кириллицы видны как mojibake).
    // Пробуем percent-decode (если %D0%...), затем чиним mojibake. ASCII остаётся как есть.
    try {
      if (/%[0-9A-Fa-f]{2}/.test(raw)) return repairMojibake(decodeURIComponent(raw));
    } catch {
      return repairMojibake(raw);
    }
    return repairMojibake(raw);
  }
  return fallback;
}

export function getTelegramWebApp() {
  return window.Telegram?.WebApp;
}

export function getTelegramInitData() {
  return window.Telegram?.WebApp?.initData || '';
}

/**
 * iPhone + Telegram Mini App: фиксация вьюпорта и отключение свайпа-закрытия.
 * - `ready()` + `expand()` — раскрывает на всю высоту
 * - `disableVerticalSwipes()` (Bot API 7.7+) — отключает свайп вниз для закрытия (именно из-за него на iPhone
 *   при скролле нижней панели или pull-to-top приложение "хочет закрыться").
 * - fallback `enableClosingConfirmation()` — показывает диалог "Закрыть?" вместо мгновенного закрытия.
 * - `setHeaderColor`/`setBackgroundColor` синхронизируют тему Telegram с приложением.
 * Вызывать один раз при монтировании App (в useEffect). Безопасно вне Telegram — no-op.
 */
export function setupTelegramWebApp() {
  const tg = window.Telegram?.WebApp;
  if (!tg) return;

  try {
    tg.ready?.();
  } catch { /* Старые клиенты Telegram могут отклонять необязательные команды. */ }
  try {
    tg.expand?.();
  } catch { /* Старые клиенты Telegram могут отклонять необязательные команды. */ }

  // Отключаем вертикальный свайп закрытия (iPhone). Если API недоступен — включаем подтверждение закрытия.
  try {
    if (typeof tg.disableVerticalSwipes === 'function') {
      tg.disableVerticalSwipes();
    } else if (typeof tg.enableClosingConfirmation === 'function') {
      tg.enableClosingConfirmation();
    }
  } catch { /* Старые клиенты Telegram могут отклонять необязательные команды. */ }

  // Синхронизация цветов шапки с темой (не критично, но приятно на iPhone)
  try {
    const isDark = tg.colorScheme === 'dark';
    tg.setHeaderColor?.(isDark ? '#131316' : '#f7f7f8');
    tg.setBackgroundColor?.(isDark ? '#131316' : '#f7f7f8');
  } catch { /* Старые клиенты Telegram могут отклонять необязательные команды. */ }
}

export function isInsideTelegram(): boolean {
  return Boolean(window.Telegram?.WebApp?.initData);
}

export class ApiError extends Error {
  constructor(public readonly status: number, message: string) {
    super(message);
  }
}

/** Сервер мог провести операцию до обрыва связи. Восстанавливаем ответ
 * отдельным запросом с теми же данными, без второй команды на запись. */
export async function recoverSubmission<T>(post: () => Promise<T>, lookup: () => Promise<T>): Promise<T> {
  try {
    return await post();
  } catch (error) {
    if (error instanceof ApiError && error.status < 500 && error.status !== 408) throw error;
    try {
      return await lookup();
    } catch (lookupError) {
      if (lookupError instanceof ApiError && lookupError.status === 404) throw error;
      if (lookupError instanceof ApiError && lookupError.status === 409) throw lookupError;
      throw new Error('Не удалось проверить сохранение. Повторите с теми же данными или проверьте историю операций.', { cause: lookupError });
    }
  }
}

export async function apiRequest<T>(path: string, options: RequestOptions = {}): Promise<T> {
  const { method = 'GET', body } = options;

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  };

  const publicContact = path === '/api/contact' && method === 'POST';
  const initData = publicContact ? '' : getInitData();
  if (initData) {
    headers.Authorization = initData;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    credentials: publicContact ? 'omit' : 'same-origin',
    signal: options.signal,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (!response.ok) {
    const detail = await getErrorDetail(response);
    if (response.status === 401) {
      // 401 от проверки пароля владельца (execute/purge очистки данных и др.)
      // раньше маскировался под «сессия устарела». Показываем серверный текст как есть.
      if (/парол/i.test(detail)) {
        throw new ApiError(response.status, detail);
      }
      throw new ApiError(response.status,
        'Сессия устарела: закройте миниапп и откройте его заново, затем повторите действие. ' +
          'Если вы долго не пользовались  -  это нормально.' +
          (detail && detail !== `Ошибка сервера (${response.status})` ? ` Детали: ${detail}` : ''),
      );
    }
    if (response.status === 403) {
      throw new ApiError(response.status,
        'Нет доступа (403): роль или сессия не позволяет выполнить действие. ' +
          'Обновите миниапп; если не помогло — войдите заново.' +
          (detail && detail !== `Ошибка сервера (${response.status})` ? ` Детали: ${detail}` : ''),
      );
    }
    throw new ApiError(response.status, detail);
  }

  const raw = (await response.json()) as T;
  return repairNested(raw) as T;
}

export async function apiDownload(path: string, fallbackFileName: string): Promise<string> {
  const headers: Record<string, string> = {};
  const initData = getInitData();
  if (initData) {
    headers.Authorization = initData;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'GET',
    headers,
  });

  if (!response.ok) {
    throw new Error(await getErrorDetail(response));
  }

  const fileName = getDownloadFileName(response, fallbackFileName);
  const blob = await response.blob();
  const objectUrl = window.URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = objectUrl;
  anchor.download = fileName;
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => window.URL.revokeObjectURL(objectUrl), 1000);
  return fileName;
}

export async function apiUploadFile(file: File): Promise<{ url: string }> {
  const initData = getInitData();
  const formData = new FormData();
  formData.append('file', file);
  const response = await fetch(`${API_BASE_URL}/api/upload`, {
    method: 'POST',
    headers: initData ? { Authorization: initData } : {},
    body: formData,
  });
  if (!response.ok) {
    throw new Error(await getErrorDetail(response));
  }
  const uploaded = repairNested((await response.json()) as { url: string });
  return uploaded;
}

export async function apiBlobUrl(path: string): Promise<string> {
  const headers: Record<string, string> = {};
  const initData = getInitData();
  if (initData) {
    headers.Authorization = initData;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    method: 'GET',
    headers,
  });

  if (!response.ok) {
    throw new Error(await getErrorDetail(response));
  }

  const blob = await response.blob();
  return window.URL.createObjectURL(blob);
}
