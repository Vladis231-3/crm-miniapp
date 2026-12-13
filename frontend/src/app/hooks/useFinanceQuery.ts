import { useEffect, useReducer, useState } from 'react';
import { apiRequest } from '../api';

export function financePath(endpoint: string, from?: string, to?: string, period?: string, segment?: string) {
  if (period === 'custom' && (!from || !to)) return null;
  const params = new URLSearchParams();
  if (period) params.set('period', period);
  if (segment) params.set('segment', segment);
  if (!period || period === 'custom') {
    if (from) params.set('date_from', from);
    if (to) params.set('date_to', to);
  }
  return params.size ? endpoint + '?' + params : endpoint;
}

/** После записи перечитываем активный период. Опоздавшие ответы старого периода игнорируем. */
export function useFinanceQuery<T>(path: string | null, source?: object) {
  const [revision, reload] = useReducer((n: number) => n + 1, 0);
  const [reply, setReply] = useState<{
    path: string; source?: object; revision: number; data?: T; error?: string;
  } | null>(null);

  useEffect(() => {
    if (!path) {
      setReply(null);
      return;
    }
    let active = true;
    apiRequest<T>(path).then(data => {
      if (active) setReply({ path, source, revision, data });
    }).catch(error => {
      if (active) setReply({ path, source, revision, error: error instanceof Error ? error.message : 'Ошибка загрузки данных' });
    });
    return () => { active = false; };
  }, [path, source, revision]);

  const current = reply?.path === path && reply.source === source ? reply : null;
  return {
    data: current?.data ?? null,
    error: current?.error ?? null,
    loading: !!path && current?.revision !== revision,
    reload,
  };
}
