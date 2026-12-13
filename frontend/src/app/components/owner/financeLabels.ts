export const DEBT_REPAYMENT_NOTE = 'Возврат долга, расход учтён при покупке';

export function piggyDepositLabel(purpose: string | null | undefined): string {
  const p = (purpose || '').trim();
  if (!p) return 'Вклад в копилку';
  if (p.startsWith('Доп. услуга:')) return 'Доп. услуга';
  const pct = p.match(/(\d+(?:[.,]\d+)?)\s*%/);
  if (pct) return `${pct[1].replace('.', ',')}% по настройкам услуги`;
  if (p.startsWith('Фикс')) return 'Фикс в копилку';
  if (p.startsWith('Остаток')) return 'Остаток в копилку';
  return 'Вклад в копилку';
}

const transactionLabels: Record<string, string> = {
  material_repayment: 'Возврат материалов',
  manual_deposit: 'Внесение в копилку',
  debt_repayment: 'Возврат долга человеку',
  material_withdrawal: 'Снятие на материалы',
  other_withdrawal: 'Снятие · прочие расходы',
  expense: 'Расход из копилки',
  income: 'Доход бюджета',
  budget_expense: 'Расход бюджета',
  deposit_return: 'Возврат моек в копилку',
  custom_deposit: 'Пополнение',
  custom_withdrawal: 'Снятие',
};

export function piggyTransactionLabel(tx: { transactionType: string; purpose?: string }) {
  if (tx.transactionType === 'deposit_24percent') return piggyDepositLabel(tx.purpose);
  return transactionLabels[tx.transactionType] ?? 'Корректировка';
}
