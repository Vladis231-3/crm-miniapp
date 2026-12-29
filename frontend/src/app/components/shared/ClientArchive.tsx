import { useMemo, useRef, useState } from 'react';
import { Archive, ArchiveRestore, LoaderCircle } from 'lucide-react';

import { useApp, type RegisteredClient } from '../../context/AppContext';
import { toast } from '../atmosfera';

export function useClientList(clients: RegisteredClient[]) {
  const [archived, setArchived] = useState(false);
  const rows = useMemo(
    () => clients.filter(client => Boolean(client.archivedAt) === archived),
    [archived, clients],
  );
  const archivedCount = archived ? rows.length : clients.length - rows.length;
  const tabs = (
    <div className="mb-3">
      <div role="group" aria-label="Список клиентов" className="flex gap-1 rounded-xl bg-black/5 p-1 dark:bg-white/10">
        {[false, true].map(value => (
          <button
            key={String(value)}
            type="button"
            aria-pressed={archived === value}
            className={`min-h-10 flex-1 rounded-lg px-2 text-sm font-medium transition-colors ${
              archived === value ? 'bg-[var(--card)] text-foreground shadow-sm' : 'text-muted-foreground'
            }`}
            onClick={() => setArchived(value)}
          >
            {value ? 'Архив' : 'Активные'}
            <span className="ml-1.5 tabular-nums opacity-75">{value ? archivedCount : clients.length - archivedCount}</span>
          </button>
        ))}
      </div>
      {archived && (
        <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
          История, доступ и напоминания сохраняются. При новом обращении карточка вернётся в активные.
        </p>
      )}
    </div>
  );
  return { rows, archived, tabs, setArchived };
}

export function ClientArchiveAction({ client, compact }: { client: RegisteredClient; compact?: boolean }) {
  const { setClientArchived } = useApp();
  const [saving, setSaving] = useState(false);
  const pending = useRef(false);
  const archived = Boolean(client.archivedAt);
  const title = archived ? 'Вернуть из архива' : 'В архив';
  const Icon = saving ? LoaderCircle : archived ? ArchiveRestore : Archive;
  const name = client.name.trim() || client.phone || 'Клиент без имени';

  async function change() {
    if (pending.current) return;
    pending.current = true;
    setSaving(true);
    try {
      await setClientArchived(client.id, !archived);
      toast({ type: 'success', durationMs: 2000, title: archived ? 'Карточка возвращена в активные' : 'Карточка в архиве. История сохранена' });
    } catch (error) {
      toast({ type: 'error', title: error instanceof Error ? error.message : 'Не удалось изменить архив' });
    } finally {
      pending.current = false;
      setSaving(false);
    }
  }

  return (
    <button
      type="button"
      disabled={saving}
      aria-label={`${title} · ${name}`}
      title={title}
      onClick={event => { event.stopPropagation(); void change(); }}
      className={`flex min-h-10 items-center justify-center gap-2 rounded-xl bg-black/5 text-sm font-medium hover:bg-black/10 disabled:opacity-60 dark:bg-white/10 dark:hover:bg-white/15 ${
        compact ? 'w-10' : 'mb-4 w-full px-3'
      }`}
    >
      <Icon aria-hidden size={17} strokeWidth={1.75} className={saving ? 'animate-spin' : undefined} />
      {!compact && title}
    </button>
  );
}
