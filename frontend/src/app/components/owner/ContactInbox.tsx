import { useState } from 'react';
import { useFinanceQuery } from '../../hooks/useFinanceQuery';

const labels = {
  none: 'Сохранена только в CRM',
  sent: 'Доставлена в Telegram',
  partial: 'Доставлена части получателей',
  pending: 'Ожидает отправки в Telegram',
  failed: 'Не доставлена в Telegram',
};

type ContactPage = {
  items: Array<{
    id: string;
    createdAt: string;
    name: string;
    source: string;
    phone: string;
    service: string;
    message: string;
    delivery: keyof typeof labels;
  }>;
  before: string | null;
};

export function ContactInbox() {
  const [open, setOpen] = useState(false);
  const [pages, setPages] = useState<string[]>([]);
  const before = pages[pages.length - 1];
  const query = before ? '?before=' + encodeURIComponent(before) : '';
  const { data, loading, error, reload } = useFinanceQuery<ContactPage>(
    open ? '/api/owner/contact-requests' + query : null,
  );
  const next = data?.before;
  return (
    <details className="rounded-2xl border border-current/10 p-3 text-sm"
      onToggle={event => {
        setOpen(event.currentTarget.open);
        if (!event.currentTarget.open) setPages([]);
      }}>
      <summary className="cursor-pointer font-semibold">Заявки с сайта</summary>
      {open && <>
        <div className="mt-2 flex justify-between gap-2 text-xs">
          <button type="button" className="py-2 underline" disabled={loading} onClick={reload}>Обновить</button>
          {before && <button type="button" onClick={() => setPages(p => p.slice(0, -1))}>Новее</button>}
          {next && <button type="button" onClick={() => setPages(p => [...p, next])}>Старее</button>}
        </div>
        {loading ? <p role="status">Загрузка…</p> : error ? <p role="alert">{error}</p> :
          data?.items.length ? data.items.map(item => (
            <article key={item.id} className="border-t border-current/10 py-3 break-words">
              <p className="text-xs opacity-70">{new Date(item.createdAt).toLocaleString('ru-RU')} · {item.source}</p>
              <p className="font-semibold">{item.name} {item.phone}</p>
              {item.service && <p>{item.service}</p>}
              {item.message && <p className="whitespace-pre-wrap">{item.message}</p>}
              <p className="mt-1 text-xs">{labels[item.delivery]}</p>
            </article>
          )) : <p>Пока нет заявок</p>}
      </>}
    </details>
  );
}
