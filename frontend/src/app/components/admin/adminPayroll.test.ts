import { describe, expect, it } from 'vitest';
import type { Worker } from '../../context/AppContext';
import { adminPayrollPath, adminPayrollSetting } from './adminPayroll';

describe('admin payroll settings', () => {
  const worker: Worker = {
    id: 'w1', role: 'worker', name: 'Мастер', defaultPercent: 35, salaryBase: 1200, salaryPerShift: 700,
    active: true, available: true, experience: '', phone: '', email: '', city: '', specialty: '', about: '', telegramChatId: '',
  };

  it('uses the fetched rates without writing the shift rate from the employees screen', () => {
    const setting = adminPayrollSetting(worker);
    expect(setting).toMatchObject({ id: 'w1', percent: 35, salaryBase: 1200, active: true });
    expect(setting).not.toHaveProperty('salaryPerShift');
  });

  it('keeps only edited fields over fresh rates after switching the period', () => {
    const draft = { percent: 0, active: false };
    expect(adminPayrollSetting({ ...worker, salaryBase: 1500 }, draft))
      .toMatchObject({ percent: 0, salaryBase: 1500, active: false });
    expect(adminPayrollSetting(worker, { percent: '', salaryBase: 0 }))
      .toMatchObject({ percent: '', salaryBase: 0 });
  });
});

describe('admin payroll requests', () => {
  it('loads employee totals for all dates without booking details', () => {
    expect(adminPayrollPath('all', 0)).toBe('/api/admin/workers/payroll?period=all&preview_limit=0');
  });

  it('limits only preview rows and excludes stale dates after changing the period', () => {
    expect(adminPayrollPath('month', 4, '2026-01-01', '2026-01-31'))
      .toBe('/api/admin/workers/payroll?period=month&preview_limit=4');
  });

  it('waits for both dates before loading a custom range', () => {
    expect(adminPayrollPath('custom', 4, '2026-01-01', '')).toBeNull();
    expect(adminPayrollPath('custom', 4, '2026-01-01', '2026-01-31'))
      .toBe('/api/admin/workers/payroll?period=custom&date_from=2026-01-01&date_to=2026-01-31&preview_limit=4');
  });
});
