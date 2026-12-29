import { useEffect, useState } from 'react';
import { useApp, type StockWriteOff } from '../../context/AppContext';

export function useWriteOffHistory(open: boolean) {
  const { getWriteOffHistory } = useApp();
  const [rows, setRows] = useState<StockWriteOff[]>([]);
  const [status, setStatus] = useState<'loading' | 'ready' | 'failed'>('loading');
  useEffect(() => {
    if (!open) {
      setStatus('loading');
      return;
    }
    let active = true;
    void getWriteOffHistory().then(items => {
      if (active) {
        setRows(items);
        setStatus('ready');
      }
    }).catch(() => { if (active) setStatus('failed'); });
    return () => { active = false; };
  }, [getWriteOffHistory, open]);
  return { writeOffHistory: status === 'ready' ? rows : [], historyStatus: status };
}
