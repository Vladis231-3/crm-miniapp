import { EditAmountPencil } from '../../atmosfera';

export interface PiggyPeriodSummary {
  opening: number;
  byType: Record<string, number>;
  closing: number;
  current: number;
}

const movements = [
  ['Начислено за услуги', 'deposit_24percent'],
  ['Внесено вручную', 'manual_deposit'],
  ['Возврат за материалы', 'material_repayment'],
  ['Возврат моек', 'deposit_return', 'month_return'],
  ['Доходы бюджета', 'income'],
  ['Снято на материалы', 'material_withdrawal'],
  ['Снято на прочие расходы', 'other_withdrawal'],
  ['Возврат долга сотруднику', 'debt_repayment'],
  ['Расходы бюджета', 'expense', 'budget_expense'],
] as const;

const cents = (value: number) => Math.round(value * 100);
const rubles = (value: number) => (value / 100).toLocaleString('ru-RU') + ' ₽';

/** Зарплата за услуги уже вычтена при начислении. В расчёте участвуют только проводки копилки. */
export function PiggyMovementRows({
  summary, dateFrom, dateTo, onAdjust, adjustTitle, primary, sub,
}: {
  summary?: PiggyPeriodSummary;
  dateFrom?: string;
  dateTo?: string;
  onAdjust: () => void;
  adjustTitle: string;
  primary: string;
  sub: string;
}) {
  if (!summary) return <p className={`text-xs ${sub}`}>Расчёт остатка недоступен. Обновите копилку.</p>;
  const { opening, byType, closing } = summary;
  const adjustment = cents(byType.adjust ?? 0);
  const inPeriod = Boolean(dateFrom || dateTo);
  const row = (label: string, value: number, signed = true, zeroPrefix = '') => (
    <div key={label} className="flex flex-wrap items-baseline justify-between gap-x-3 py-1.5">
      <dt className={sub}>{label}</dt>
      <dd className="ml-auto whitespace-nowrap font-medium" style={{
        color: signed && value ? (value > 0 ? 'var(--status-success)' : 'var(--status-danger)') : undefined,
      }}>
        {value < 0 ? '−' : signed && value > 0 ? '+' : zeroPrefix}{rubles(Math.abs(value))}
      </dd>
    </div>
  );
  return (
    <dl aria-label="Расчёт остатка" className="border-t border-current/10 mt-2 pt-2 text-sm tabular-nums">
      {dateFrom && row('На начало периода', cents(opening), false)}
      {movements.map(([label, ...kinds]) => {
        const total = kinds.reduce((sum, kind) => sum + cents(byType[kind] ?? 0), 0);
        if (!total && kinds[0] !== 'material_withdrawal' && kinds[0] !== 'deposit_24percent') return null;
        return row(label, total, true, kinds[0] === 'material_withdrawal' ? '−' : '');
      })}
      {byType.adjust != null && <>
        {inPeriod && row('Без корректировок периода', cents(closing) - adjustment, false)}
        {row('Корректировки', adjustment)}
      </>}
      <div className="flex flex-wrap items-baseline justify-between gap-x-3 pt-3 mt-2 border-t border-current/10 font-semibold">
        <dt className="flex items-center gap-1">
          {dateTo ? `Остаток на ${dateTo}` : 'Остаток в копилке'}
          <EditAmountPencil primary={primary} title={adjustTitle} onClick={onAdjust} />
        </dt>
        <dd className="ml-auto whitespace-nowrap text-base">{rubles(cents(closing))}</dd>
      </div>
    </dl>
  );
}
