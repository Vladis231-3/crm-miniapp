import { useEffect, useState, type ReactNode } from 'react';
import { useApp } from '../../../context/AppContext';

// Данные публикуются AppContext только после последней страницы. Пока граница
// не снята, не показываем показатели клиентов и результаты поиска за всё время.
export function AdminBookingHistory({ children, required = true }: { children: ReactNode; required?: boolean }) {
  const { bookingHistoryFrom, loadBookingHistory } = useApp();
  if (!required || !bookingHistoryFrom) return <>{children}</>;
  return <HistoryRequest key={bookingHistoryFrom} load={loadBookingHistory} />;
}

function HistoryRequest({ load }: { load: () => Promise<void> }) {
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState<string | null>(null);
  useEffect(() => {
    let active = true;
    load().catch(reason => {
      if (active) setError(reason instanceof Error && reason.message ? reason.message : 'Не удалось загрузить историю');
    });
    return () => { active = false; };
  }, [load, attempt]);

  if (!error) return <div role="status" className="p-4 text-sm">Загрузка истории записей…</div>;
  return (
    <div role="alert" className="p-4 text-sm">
      {error}
      <button type="button" className="ml-2 font-semibold underline" onClick={() => {
        setError(null);
        setAttempt(n => n + 1);
      }}>
        Повторить
      </button>
    </div>
  );
}
