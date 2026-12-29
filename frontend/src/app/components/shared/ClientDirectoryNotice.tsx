import { useEffect, useState } from 'react';
import { useApp } from '../../context/AppContext';

export function ClientDirectoryNotice({ onBack }: { onBack: () => void }) {
  const { loadClientDirectory, session } = useApp();
  const [attempt, setAttempt] = useState(0);
  const [error, setError] = useState('');
  useEffect(() => {
    let current = true;
    setError('');
    void loadClientDirectory().catch(reason => {
      if (current) setError(reason instanceof Error ? reason.message : 'Не удалось загрузить список клиентов.');
    });
    return () => { current = false; };
  }, [loadClientDirectory, session, attempt]);

  return (
    <div className="fixed inset-0 z-[200] flex items-center justify-center bg-black/40 px-6">
      <div role="dialog" aria-modal="true" aria-label="Справочник клиентов"
        className="w-full max-w-sm rounded-2xl bg-white p-5 text-center text-sm text-slate-900 dark:bg-slate-900 dark:text-white">
        {error ? <p role="alert">{error}</p> : <p role="status">Загружаем справочник клиентов…</p>}
        <div className="mt-4 flex justify-center gap-2">
          <button type="button" className="rounded-xl border px-4 py-2" onClick={onBack}>Назад</button>
          {error && <button type="button" className="rounded-xl bg-indigo-600 px-4 py-2 text-white"
            onClick={() => setAttempt(n => n + 1)}>Повторить</button>}
        </div>
      </div>
    </div>
  );
}
