// Strict money-split previews mirroring backend/app/main.py.
//
// Backend is the source of truth for money movement (complete / pay-salary /
// withdraw all run server-side). These helpers keep booking-card and draft
// previews from diverging on cases the backend handles explicitly:
// fixed-amount clamps and the master pool (masterPayType). Materials,
// subtract-dops and complaint adjustments stay backend-only — the exact
// per-booking amounts come from salary-detail / money-split endpoints.

export interface SplitWorkerLink {
  workerId: string;
  percent?: number | string | null;
  payType?: string;
  fixedAmount?: number | null;
  overrideEarned?: number | null;
}

export interface SplitServiceSettings {
  masterPayType?: string | null;
  masterPayValue?: number | null;
  legacyFixedAmount?: number;
}

function num(value: unknown): number {
  if (value === '' || value == null) return 0;
  const n = Number(value);
  return Number.isFinite(n) ? n : 0;
}

type DopWorker = Pick<SplitWorkerLink, 'payType' | 'fixedAmount' | 'percent'>;

/** The rounded shares of a dop are limited by its remaining price. */
export function dopWorkerEarned(asvcPrice: number, worker: DopWorker, workers: DopWorker[] = [worker]): number {
  const price = Math.max(0, Math.round(num(asvcPrice)));
  let remaining = price;
  for (const link of workers) {
    const proposed = link.payType === 'fixed'
      ? Math.round(num(link.fixedAmount))
      : Math.round(price * num(link.percent) / 100);
    const earned = Math.max(0, Math.min(proposed, remaining));
    if (link === worker) return earned;
    remaining -= earned;
  }
  return 0;
}

/** Preview the same budget priority as the classic server split. */
export function mainWorkerEarned(
  base: number,
  service: SplitServiceSettings | undefined,
  workers: SplitWorkerLink[],
  workerId: string,
): number {
  const safeBase = Math.max(0, Math.round(num(base)));
  const earned = new Map<string, number>();
  let remaining = safeBase;
  for (const link of workers) {
    if (link.overrideEarned == null) continue;
    const amount = Math.round(num(link.overrideEarned));
    earned.set(link.workerId, (earned.get(link.workerId) ?? 0) + amount);
    remaining = Math.max(0, remaining - amount);
  }
  for (const link of workers) {
    if (link.overrideEarned != null || link.payType !== 'fixed') continue;
    const amount = Math.max(0, Math.min(Math.round(num(link.fixedAmount)), remaining));
    earned.set(link.workerId, (earned.get(link.workerId) ?? 0) + amount);
    remaining -= amount;
  }
  const percentWorkers = workers.filter(link => link.overrideEarned == null && link.payType !== 'fixed');
  if (!service?.masterPayType) {
    for (const link of percentWorkers) {
      const proposed = service?.legacyFixedAmount ?? Math.round(safeBase * num(link.percent) / 100);
      const amount = Math.max(0, Math.min(proposed, remaining));
      earned.set(link.workerId, (earned.get(link.workerId) ?? 0) + amount);
      remaining -= amount;
    }
    return earned.get(workerId) ?? 0;
  }
  if (!percentWorkers.length || remaining <= 0) return earned.get(workerId) ?? 0;

  const value = num(service.masterPayValue);
  const proposedPool = service.masterPayType === 'fixed' ? Math.round(value)
    : service.masterPayType === 'percent' ? Math.round(safeBase * value / 100) : 0;
  const pool = Math.max(0, Math.min(proposedPool, remaining));
  const weights = percentWorkers.map(link => Math.max(0, Math.trunc(num(link.percent))));
  const weightSum = weights.reduce((a, b) => a + b, 0);
  let unallocated = pool;
  percentWorkers.forEach((link, index) => {
    let amount: number;
    if (weightSum <= 0) {
      amount = Math.floor(pool / weights.length) + (index < pool % weights.length ? 1 : 0);
    } else if (index === weights.length - 1) {
      amount = unallocated;
    } else {
      amount = Math.min(unallocated, Math.round(pool * weights[index] / weightSum));
    }
    earned.set(link.workerId, (earned.get(link.workerId) ?? 0) + amount);
    unallocated -= amount;
  });
  return earned.get(workerId) ?? 0;
}

export interface SplitFormulaSettings {
  piggyPayType?: string | null;
  piggyPayValue?: number | null;
  ownerPayType?: string | null;
  ownerPayValue?: number | null;
  ownerSplitEnabled?: boolean | null;
}

/**
 * Mirror of backend money_formula.formula_tail_error: формула обязана иметь
 * шаг, забирающий весь остаток (владельцы без % / 100% или копилка «остаток»
 * / 100%). Иначе хвост никому не уходит — сохранение блокируется.
 */
export function formulaTailError(svc: SplitFormulaSettings): string | null {
  const ownersEnabled = svc.ownerSplitEnabled !== false;
  const ownerType = svc.ownerPayType || '';
  const ownerValue = Math.trunc(num(svc.ownerPayValue));
  const piggyType = svc.piggyPayType || '';
  if (ownersEnabled && (ownerType === '' || (ownerType === 'percent' && ownerValue >= 100))) return null;
  if (piggyType === 'rest' || (piggyType === 'percent' && Math.trunc(num(svc.piggyPayValue)) >= 100)) return null;
  if (!ownersEnabled) {
    return 'владельцы выключены, а копилка не забирает остаток — часть денег никому не уйдёт. Включите владельцев или поставьте копилке «Весь остаток».';
  }
  return `владельцам ${ownerValue}% остатка, а копилка не забирает остаток — ${100 - ownerValue}% остатка никому не уйдёт. Поставьте владельцам «Весь остаток» или копилке «Весь остаток».`;
}

// Всё, что запись отдаёт аутсорсерам: основная услуга и допы. Это не наша прибыль.
export function bookingOutsourceTotal(booking: {
  isOutsource?: boolean;
  outsourceAmount?: number | null;
  additionalServices?: Array<{ isOutsource?: boolean; outsourceAmount?: number | null }>;
}): number {
  return bookingMainOutsource(booking) + (booking.additionalServices || []).reduce(
    (sum, item) => sum + (item.isOutsource ? Math.max(0, Number(item.outsourceAmount) || 0) : 0), 0,
  );
}

// Сумма аутсорса основной услуги: снимается с цены до деления остатка.
export function bookingMainOutsource(booking: { isOutsource?: boolean; outsourceAmount?: number | null }): number {
  return booking.isOutsource ? Math.max(0, Number(booking.outsourceAmount) || 0) : 0;
}
