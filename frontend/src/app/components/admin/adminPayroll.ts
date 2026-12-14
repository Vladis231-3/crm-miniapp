import type { AdminPayrollSetting, Worker } from '../../context/AppContext';
import { financePath } from '../../hooks/useFinanceQuery';

export type AdminPayrollPeriod = 'day' | 'week' | 'month' | 'all' | 'custom';
export type AdminPayrollEdit = Partial<Pick<AdminPayrollSetting, 'percent' | 'salaryBase' | 'active'>>;

// Черновик перекрывает только изменённые поля свежего расчёта. Ставка за смену
// редактируется в «Сотрудниках», поэтому здесь не передаём её при сохранении.
export function adminPayrollSetting(worker: Worker, edit?: AdminPayrollEdit): AdminPayrollSetting {
  return {
    id: worker.id,
    role: 'worker',
    name: worker.name,
    percent: edit?.percent ?? worker.defaultPercent,
    salaryBase: edit?.salaryBase ?? worker.salaryBase,
    active: edit?.active ?? worker.active,
    telegramChatId: worker.telegramChatId || '',
  };
}

// Сотрудникам нужны только итоги, в ведомости показываются четыре последние строки.
export function adminPayrollPath(period: AdminPayrollPeriod, preview: 0 | 4, from?: string, to?: string) {
  const path = financePath('/api/admin/workers/payroll', from, to, period);
  return path && `${path}&preview_limit=${preview}`;
}
