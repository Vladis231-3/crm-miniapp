import { useEffect, useMemo, useState } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { ChevronRight, Download, Edit3, Minus, Plus, RefreshCw, Trash2, X } from 'lucide-react';
import { useApp, type Booking } from '../../../context/AppContext';
import { apiRequest } from '../../../api';
import { formatDate, parseFlexibleDate } from '../../../utils/date';
import { toast, EditAmountPencil } from '../../atmosfera';
import { piggyTransactionLabel } from '../financeLabels';
import { PiggyNotCountedCard, type PiggyNotCountedItem } from './PiggyNotCountedCard';
import { PiggyDailyReconciliation } from './PiggyDailyReconciliation';

type PiggyTab = 'all' | 'wash' | 'detailing' | 'general';

/** Структурные копии локальных интерфейсов родителя (OwnerApp.tsx:229-253, 773-781). */
interface PiggyBankTx {
  id: string; bookingId: string | null; amount: number; transactionType: string;
  purpose: string; materialName: string | null; materialCost: number | null;
  date: string; resourceGroup: string; createdAt: string; bookingInfo: string | null;
  spentById?: string | null; spentByName?: string | null;
  weekStart?: string | null; weekStartBalance?: number | null; weeklyBalance?: number | null;
  weeklyWithdrawn?: number | null;
}
interface PiggyWashBreakdown {
  selfServiceRevenue: number; selfServiceMaster: number; selfServicePiggy: number;
  classicRevenue: number; classicMaster: number; classicPiggy: number;
  totalRevenue: number; totalMaster: number; totalPiggy: number;
  additionalRevenue?: number; additionalMaster?: number; additionalPiggy?: number;
}
interface PiggyDetailingBreakdown {
  detailingRevenue: number; detailingMaster: number;
  deposits24Percent: number; materialWithdrawals: number;
  materialRepayments: number; netPiggy: number;
  additionalRevenue?: number; additionalMaster?: number; additionalPiggy?: number;
}
interface PiggySpenderDebt {
  spentById: string | null; spentByName: string; totalSpent: number; count: number;
  purchases?: Array<{ id: string; title: string; amount: number; date: string; resourceGroup: string }>;
}
interface PiggyBankScreenData {
  serviceAccruals?: Record<string, number>;
  balance: number;
  transactions: PiggyBankTx[];
  wash?: PiggyWashBreakdown;
  detailing?: PiggyDetailingBreakdown;
  masterDailyOutputs: number;
  washExpenses: number;
  washIncomes: number;
  detailingExpenses: number;
  detailingIncomes: number;
  remainingInPiggyBank: number;
  combinedBalance: number;
  generalNetPiggy?: number;
  archives?: Array<{ id: number }>;
  spenderDebts?: PiggySpenderDebt[];
  notInPiggy?: PiggyNotCountedItem[];
  weeklyFormula?: string | null;
  currentWeekStart?: string | null;
  washWeekStart?: string | null;
  washWeekStartBalance?: number | null;
  washWeeklyWithdrawn?: number | null;
  washWeeklyBalance?: number | null;
  detailingWeekStart?: string | null;
  detailingWeekStartBalance?: number | null;
  detailingWeeklyWithdrawn?: number | null;
  detailingWeeklyBalance?: number | null;
  generalWeekStartBalance?: number | null;
  generalWeeklyBalance?: number | null;
  combinedWeeklyBalance?: number | null;
}

function weekOpening(bank: PiggyBankScreenData, tab: PiggyTab) {
  const amounts = {
    wash: bank.washWeekStartBalance,
    detailing: bank.detailingWeekStartBalance,
    general: bank.generalWeekStartBalance,
  };
  if (tab !== 'all') return amounts[tab];
  if (amounts.wash == null || amounts.detailing == null || amounts.general == null) return null;
  return Math.round((amounts.wash + amounts.detailing + amounts.general) * 100) / 100;
}

interface ArchiveHighlightShape {
  target: 'worker' | 'owner' | 'piggy' | 'income' | 'expense';
  workerId?: string; ownerId?: string; txId?: string; incomeId?: string; expenseId?: string;
}

interface PiggyDeletionHistory {
  items: Array<{
    id: string; createdAt: string; actorName: string | null; detail: string;
    canRestore: boolean; restoredAt: string | null;
  }>;
  total: number;
}

const DELETION_PAGE_SIZE = 20;
const deletionTime = new Intl.DateTimeFormat('ru-RU', { dateStyle: 'short', timeStyle: 'short' });

function PiggyDeletionHistorySection({ glass, sub, piggyBank, onRestore }: {
  glass: string;
  sub: string;
  piggyBank: PiggyBankScreenData | null;
  onRestore: (id: string) => Promise<void>;
}) {
  const [open, setOpen] = useState(false);
  const [page, setPage] = useState(0);
  const [attempt, setAttempt] = useState(0);
  const [data, setData] = useState<PiggyDeletionHistory | null>(null);
  const [failed, setFailed] = useState(false);
  const [restoringId, setRestoringId] = useState<string | null>(null);
  const [restoreError, setRestoreError] = useState('');

  useEffect(() => {
    if (!open) return;
    let active = true;
    setData(null);
    setFailed(false);
    const params = new URLSearchParams({
      action: 'piggy.transaction.delete',
      limit: String(DELETION_PAGE_SIZE),
      offset: String(page * DELETION_PAGE_SIZE),
    });
    void apiRequest<PiggyDeletionHistory>(`/api/owner/audit-log?${params}`)
      .then(result => { if (active) setData(result); })
      .catch(() => { if (active) setFailed(true); });
    return () => { active = false; };
  }, [open, page, attempt, piggyBank]);

  async function restore(id: string) {
    setRestoringId(id);
    setRestoreError('');
    try {
      await onRestore(id);
      setAttempt(value => value + 1);
    } catch (error) {
      setRestoreError(error instanceof Error ? error.message : 'Не удалось восстановить операцию.');
    } finally {
      setRestoringId(null);
    }
  }

  return (
    <details className={`${glass} group mt-4 rounded-2xl`} onToggle={event => setOpen(event.currentTarget.open)}>
      <summary className="flex min-h-11 cursor-pointer list-none items-center justify-between gap-2 rounded-2xl px-4 py-3 text-sm font-medium focus-visible:outline focus-visible:outline-2 focus-visible:outline-[var(--ring)] [&::-webkit-details-marker]:hidden">
        История удалений
        <ChevronRight className={`${sub} shrink-0 group-open:rotate-90`} size={14} strokeWidth={1.75} aria-hidden />
      </summary>
      <div className="px-4 pb-4 text-sm">
        {restoreError && <p role="alert" className="pb-2 text-[var(--status-danger)]">{restoreError}</p>}
        {failed ? (
          <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
            <p role="status" className={sub}>Не удалось загрузить историю.</p>
            <button type="button" className="min-h-11 underline underline-offset-2" onClick={() => setAttempt(value => value + 1)}>Повторить</button>
          </div>
        ) : !data ? (
          <p role="status" className={sub}>Загрузка…</p>
        ) : data.items.length === 0 ? (
          <p className={sub}>Здесь появятся операции, удалённые из копилки.</p>
        ) : (
          <ul className="divide-y divide-border">
            {data.items.map(item => (
              <li key={item.id} className="break-words py-2.5">
                <p>{item.detail}</p>
                <p className={`mt-1 text-xs ${sub}`}>
                  <time dateTime={item.createdAt}>{deletionTime.format(new Date(item.createdAt))}</time>
                  {item.actorName && ` · ${item.actorName}`}
                </p>
                {item.canRestore ? (
                  <button
                    type="button"
                    className="min-h-11 rounded-md text-sm font-medium underline underline-offset-2 focus-visible:outline focus-visible:outline-2 focus-visible:outline-[var(--ring)] disabled:opacity-50"
                    disabled={restoringId !== null}
                    onClick={() => { void restore(item.id); }}
                  >
                    {restoringId === item.id ? 'Восстанавливаем…' : 'Восстановить'}
                  </button>
                ) : (
                  <p className={`mt-1 text-xs ${sub}`} role={item.restoredAt ? 'status' : undefined}>
                    {item.restoredAt ? 'Восстановлена' : 'Восстановление недоступно'}
                  </p>
                )}
              </li>
            ))}
          </ul>
        )}
        {data && data.total > DELETION_PAGE_SIZE && (
          <div className="flex items-center justify-between gap-3 border-t border-border pt-1">
            <button type="button" className="min-h-11 underline-offset-2 hover:underline disabled:opacity-40" disabled={page === 0} onClick={() => setPage(value => value - 1)}>Новее</button>
            <button type="button" className="min-h-11 underline-offset-2 hover:underline disabled:opacity-40" disabled={(page + 1) * DELETION_PAGE_SIZE >= data.total} onClick={() => setPage(value => value + 1)}>Старее</button>
          </div>
        )}
      </div>
    </details>
  );
}

/**
 * OwnerPiggyBankScreen — вырезка из OwnerApp (§6.4, Фаза 5 / вырезка №4).
 * Копилка: баланс по табам Всё/Мойка/Детейлинг, мини-сводки (суммы с бэка),
 * снятие на материалы/прочее, корректировка, история операций с running-balance,
 * кто брал из копилки. Единая кнопка «Снять на расходы» (копилка или свои деньги).
 * Данные, формы withdraw/adjust и экспорт остаются в родителе (кросснав
 * gotoPiggyBank из архива/money-flow, piggyBankBalance читают отчёты и
 * finance-panel) и приходят props.
 */
export function OwnerPiggyBankScreen({
  piggyBank,
  piggyBankBalance,
  piggyBankTxs,
  piggyBankLoading,
  piggyTab,
  setPiggyTab,
  piggyTxExpanded,
  setPiggyTxExpanded,
  dateFrom,
  dateTo,
  onClearDates,
  onReload,
  onExport,
  exportingKind,
  onOpenAdjust,
  onOpenDeposit,
  onOpenWithdraw,
  onRepayDebt,
  onOpenArchives,
  archiveHighlight,
  highlightId,
  onSelectBooking,
  onDeleteTx,
  onRestoreTx,
  deletingTxId,
  primary,
  glass,
  sub,
  isDark,
}: {
  piggyBank: PiggyBankScreenData | null;
  piggyBankBalance: number;
  piggyBankTxs: PiggyBankTx[];
  piggyBankLoading: boolean;
  piggyTab: PiggyTab;
  setPiggyTab: (tab: PiggyTab) => void;
  piggyTxExpanded: boolean;
  setPiggyTxExpanded: React.Dispatch<React.SetStateAction<boolean>>;
  dateFrom: string;
  dateTo: string;
  onClearDates: () => void;
  onReload: () => void;
  onExport: () => void;
  exportingKind: string | null;
  onOpenAdjust: (resourceGroup: Exclude<PiggyTab, 'all'>) => void;
  /** Внести деньги в копилку: мойка или детейлинг (по умолчанию — текущий таб). */
  onOpenDeposit: (resourceGroup: 'wash' | 'detailing') => void;
  onOpenWithdraw: () => void;
  onRepayDebt: (workerId: string, amount: number) => Promise<void>;
  onOpenArchives: () => void;
  archiveHighlight: ArchiveHighlightShape | null;
  highlightId: (h: ArchiveHighlightShape) => string | undefined;
  onSelectBooking: (booking: Booking) => void;
  onDeleteTx: (txId: string, label: string) => void;
  onRestoreTx: (deletionId: string) => Promise<void>;
  deletingTxId: string | null;
  primary: string;
  glass: string;
  sub: string;
  isDark: boolean;
}) {
  const { bookings } = useApp();
  const [selectedDebtorId, setSelectedDebtorId] = useState<string | null>(null);
  const [repayAmount, setRepayAmount] = useState('');
  const [repaying, setRepaying] = useState(false);
  const byPeriod = Boolean(dateFrom || dateTo);
  const filteredTxs = useMemo(() => piggyTab === 'all' ? piggyBankTxs : piggyBankTxs.filter(tx => tx.resourceGroup === piggyTab),
    [piggyTab, piggyBankTxs]);
  const bookingsById = useMemo(() => {
    const byId = new Map<string, Booking>();
    if (piggyTxExpanded) {
      for (const booking of bookings) {
        if (!byId.has(booking.id)) byId.set(booking.id, booking);
      }
    }
    return byId;
  }, [bookings, piggyTxExpanded]);
  const selectedDebt = selectedDebtorId
    ? piggyBank?.spenderDebts?.find(debt => debt.spentById === selectedDebtorId)
    : undefined;
  const repayValue = Number(repayAmount.replace(',', '.'));
  const validRepayment = selectedDebt && repayValue >= 0.01 && repayValue <= selectedDebt.totalSpent
    && Number(repayValue.toFixed(2)) === repayValue;

  const ownerStatusBadge = (status: string) => ({
    new: 'bg-indigo-500/15 text-indigo-600',
    confirmed: 'bg-cyan-500/15 text-cyan-600',
    scheduled: 'bg-blue-500/15 text-blue-600',
    in_progress: 'bg-yellow-500/15 text-yellow-600',
    completed: 'bg-green-500/15 text-green-600',
    no_show: 'bg-orange-500/15 text-orange-600',
    admin_review: 'bg-amber-500/15 text-amber-600',
    cancelled: 'bg-red-500/15 text-red-500',
  }[status] || 'bg-slate-500/15 text-slate-600');

  return (
    <motion.div key="piggy-bank" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
      {/* Header */}
      <div className="flex items-center justify-between gap-2 mb-3">
        <div className="flex items-center gap-2">
          <h2 className="font-semibold">Копилка</h2>
          {byPeriod && (
            <button onClick={onClearDates}
              className="text-xs font-medium px-2.5 py-1 rounded-xl shrink-0" style={{ background: `${primary}20`, color: primary }}>
              За весь период
            </button>
          )}
        </div>
        <div className="flex items-center gap-1.5">
          <button onClick={onExport} disabled={exportingKind !== null} title="Excel-отчёт по копилке"
            className="flex items-center gap-1 px-2.5 py-2 rounded-xl text-xs text-white disabled:opacity-60" style={{ background: 'var(--status-success)' }}>
            <Download size={14} strokeWidth={1.75} aria-hidden />{exportingKind === 'piggy-bank' ? '...' : 'Excel'}
          </button>
          <button onClick={onReload} disabled={piggyBankLoading} className={`p-2 rounded-xl ${glass}`}>
            <RefreshCw size={16} strokeWidth={1.75} aria-hidden className={piggyBankLoading ? 'animate-spin' : ''} />
          </button>
        </div>
      </div>

      {!piggyBank ? (
        piggyBankLoading ? (
          <div className="text-center py-12">
            <div className={`text-sm ${sub}`}>Загрузка...</div>
          </div>
        ) : (
          <div className="text-center py-12">
            <div className={`text-sm ${sub} mb-3`}>Не удалось загрузить данные</div>
            <button onClick={onReload} className={`px-4 py-2 rounded-xl text-sm font-medium`} style={{ background: `${primary}20`, color: primary }}>
              Повторить
            </button>
          </div>
        )
      ) : (
      <>
      {/* Balance card */}
      {(function() {
        const tabBalance = piggyTab === 'all' ? (piggyBank?.combinedBalance ?? piggyBankBalance)
          : piggyTab === 'wash' ? (piggyBank?.remainingInPiggyBank ?? 0)
          : piggyTab === 'general' ? (piggyBank?.generalNetPiggy ?? 0)
          : (piggyBank?.detailing?.netPiggy ?? 0);
        const tabLabel = piggyTab === 'all' ? 'Баланс копилки'
          : piggyTab === 'wash' ? 'Баланс · Мойка'
          : piggyTab === 'general' ? 'Баланс · Общая'
          : 'Баланс · Детейлинг';
        const weeklyNow = piggyTab === 'all' ? (piggyBank?.combinedWeeklyBalance ?? null)
          : piggyTab === 'wash' ? (piggyBank?.washWeeklyBalance ?? null)
          : piggyTab === 'general' ? (piggyBank?.generalWeeklyBalance ?? null)
          : (piggyBank?.detailingWeeklyBalance ?? null);
        // Закрытие пятницы равно остатку до первой операции субботы.
        // weeklyNow уже включает списания новой недели и для этой строки не подходит.
        const opening = weekOpening(piggyBank, piggyTab);
        const friday = parseFlexibleDate(piggyBank.currentWeekStart ?? '');
        if (friday) friday.setDate(friday.getDate() - 1);
        const change = opening == null ? null : Math.round((tabBalance - opening) * 100) / 100;
        return (
        <section aria-label="Баланс копилки" className={`${glass} rounded-2xl p-5 mb-4 text-center`}>
          <div className={`text-xs ${sub} mb-1 flex items-center justify-center gap-2`}>
            {byPeriod ? 'Изменение за период' : tabLabel}
            {piggyTab !== 'all' ? (
              <button onClick={() => onOpenAdjust(piggyTab)} className="p-1 rounded-lg hover:brightness-125 transition active:scale-95"
                style={{ background: `${primary}20`, color: primary }} title="Изменить сумму">
                <Edit3 size={12} strokeWidth={1.75} aria-hidden />
              </button>
            ) : (
              <span className="inline-flex items-center gap-1">
                <EditAmountPencil primary={primary} title="Изменить сумму · 🚗 Мойка" onClick={() => onOpenAdjust('wash')} />
                <EditAmountPencil primary={primary} title="Изменить сумму · ✨ Детейлинг" onClick={() => onOpenAdjust('detailing')} />
              </span>
            )}
          </div>
          <div className="font-bold text-3xl tabular-nums" style={{ color: tabBalance >= 0 ? 'var(--status-success)' : 'var(--status-danger)' }}>
            {!byPeriod && <span className={`text-xs font-medium ${sub}`}>Сейчас </span>}
            {tabBalance.toLocaleString('ru')} ₽
          </div>
          {byPeriod ? (
            <div className={`text-xs ${sub} mt-2`}>{[dateFrom, dateTo].filter(Boolean).join(' — ')}</div>
          ) : (
            <div className="mt-3 space-y-2 border-t border-current/10 pt-3 text-left text-xs tabular-nums">
              {friday && opening != null && change != null && <>
                <div className="flex items-baseline justify-between gap-2">
                  <span className={sub}>На конец пятницы, {formatDate(friday)}</span>{' '}
                  <span className="shrink-0 font-semibold">{opening.toLocaleString('ru')} ₽</span>
                </div>
                <div className="flex items-baseline justify-between gap-2">
                  <span className={sub}>Изменение с {piggyBank.currentWeekStart}</span>{' '}
                  <span className="shrink-0 font-semibold">{change > 0 ? '+' : ''}{change.toLocaleString('ru')} ₽</span>
                </div>
              </>}
              {weeklyNow != null && <>
                <div className="flex items-baseline justify-between gap-2" title="Остаток на конец пятницы за вычетом расходов с субботы">
                  <span className={sub}>Без поступлений недели</span>{' '}
                  <span className="shrink-0 font-semibold">{weeklyNow.toLocaleString('ru')} ₽</span>
                </div>
                {weeklyNow < 0 && <p className={sub}>Расходы с субботы превысили остаток пятницы на {Math.abs(weeklyNow).toLocaleString('ru')} ₽.</p>}
              </>}
            </div>
          )}
        </section>
        );
      })()}

      {/* Tabs */}
      <div className="flex gap-1 mb-4 bg-white/5 rounded-xl p-1">
        {[
          { id: 'all' as const, label: 'Всё' },
          { id: 'wash' as const, label: '🚗 Мойка' },
          { id: 'detailing' as const, label: '✨ Детейлинг' },
          { id: 'general' as const, label: '📦 Общая' },
        ].map(tab => (
          <button key={tab.id} onClick={() => setPiggyTab(tab.id)}
            className={`flex-1 py-2 text-sm font-medium rounded-lg transition-colors ${piggyTab === tab.id ? 'bg-white/10 text-white' : sub}`}
            style={piggyTab === tab.id ? { background: `${primary}20`, color: primary } : {}}>
            {tab.label}
          </button>
        ))}
      </div>

      {/* ── TAB: ALL ── */}
      {piggyTab === 'all' && (
        <>

          <div className={`${glass} rounded-2xl p-4 mb-4 overflow-x-auto`}>
            <table className="w-full text-sm tabular-nums">
              <thead className={`text-xs ${sub}`}>
                <tr><th scope="col" className="pb-2 text-left">Копилка</th>
                  <th scope="col" className="pb-2 text-right">За услуги, ₽</th>
                  <th scope="col" className="pb-2 text-right">{byPeriod ? 'Изменение' : 'Сейчас'}</th></tr>
              </thead>
              <tbody>
                {([
                  ['wash', 'Мойка', piggyBank.remainingInPiggyBank],
                  ['detailing', 'Детейлинг', piggyBank.detailing?.netPiggy],
                  ['general', 'Общая', piggyBank.generalNetPiggy],
                ] as const).map(([group, name, balance]) => (
                  <tr key={group} className="border-t border-current/10">
                    <th scope="row" className="text-left font-medium">
                      <button className="py-3" onClick={() => setPiggyTab(group)}>{name}</button>
                    </th>
                    <td className="text-right">{piggyBank.serviceAccruals?.[group]?.toLocaleString('ru') ?? '—'}</td>
                    <td className="text-right font-semibold">{(balance ?? 0).toLocaleString('ru')} ₽</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Deposit / Withdraw buttons */}
          <div className="grid grid-cols-1 gap-2 mb-4">
            <button onClick={() => onOpenDeposit('detailing')} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: primary }}>
              <Plus size={16} strokeWidth={2} className="inline mr-1" aria-hidden />Внести в копилку
            </button>
            <button onClick={() => onOpenWithdraw()} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: 'var(--status-success)' }}>
              <Minus size={16} strokeWidth={1.75} className="inline mr-1" aria-hidden />Снять на расходы
            </button>
          </div>
        </>
      )}

      {/* ── TAB: WASH ── */}
      {piggyTab === 'wash' && piggyBank?.wash && (
        <div className={`${glass} rounded-2xl p-4 mb-4`}>
          <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>🚗 КОПИЛКА · МОЙКА</div>
          {/* Self-service */}
          <div className="mb-3">
            <div className={`text-xs font-medium ${sub} mb-2`}>▸ Самообслуживание / Аренда бокса</div>
            <div className="flex justify-between py-1.5 text-sm">
              <span className={sub}>Выручка</span><span className="font-semibold tabular-nums">{piggyBank.wash.selfServiceRevenue.toLocaleString('ru')} ₽</span>
            </div>
            <div className="flex justify-between py-1.5 text-sm">
              <span className={sub}>ЗП мастера</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{piggyBank.wash.selfServiceMaster.toLocaleString('ru')} ₽</span>
            </div>
            <div className="flex justify-between py-1.5 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
              <span className={sub}>В копилку</span><span className="font-semibold tabular-nums" style={{ color: 'var(--status-success)' }}>+{piggyBank.wash.selfServicePiggy.toLocaleString('ru')} ₽</span>
            </div>
          </div>
          {/* Classic */}
          <div className="mb-3">
            <div className={`text-xs font-medium ${sub} mb-2`}>▸ Классическая мойка</div>
            <div className="flex justify-between py-1.5 text-sm">
              <span className={sub}>Выручка</span><span className="font-semibold tabular-nums">{piggyBank.wash.classicRevenue.toLocaleString('ru')} ₽</span>
            </div>
            <div className="flex justify-between py-1.5 text-sm">
              <span className={sub}>ЗП мастера</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{piggyBank.wash.classicMaster.toLocaleString('ru')} ₽</span>
            </div>
            <div className="flex justify-between py-1.5 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
              <span className={sub}>В копилку</span><span className="font-semibold tabular-nums" style={{ color: 'var(--status-success)' }}>+{piggyBank.wash.classicPiggy.toLocaleString('ru')} ₽</span>
            </div>
          </div>
          {/* Totals */}
          <div className="flex justify-between py-2 text-sm font-semibold">
            <span>Всего в копилку</span><span className="tabular-nums" style={{ color: 'var(--status-success)' }}>+{piggyBank.wash.totalPiggy.toLocaleString('ru')} ₽</span>
          </div>
          {(piggyBank.wash.additionalRevenue ?? 0) > 0 && (
            <div className="mb-2 rounded-xl p-2.5 text-xs" style={{ background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
              <div className={`font-medium ${sub} mb-1`}>▸ Доп. услуги отдельно (своя копилка)</div>
              <div className="flex justify-between py-0.5"><span className={sub}>Выручка допов</span><span className="tabular-nums">+{(piggyBank.wash.additionalRevenue ?? 0).toLocaleString('ru')} ₽</span></div>
              <div className="flex justify-between py-0.5"><span className={sub}>Мастерам за допы</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{(piggyBank.wash.additionalMaster ?? 0).toLocaleString('ru')} ₽</span></div>
              <div className="flex justify-between py-0.5"><span className={sub}>Допы в копилку</span><span className="tabular-nums" style={{ color: 'var(--status-success)' }}>+{(piggyBank.wash.additionalPiggy ?? 0).toLocaleString('ru')} ₽</span></div>
            </div>
          )}
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Выручка</span><span className="font-semibold tabular-nums">{piggyBank.wash.totalRevenue.toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>ЗП мастеров всего</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{piggyBank.wash.totalMaster.toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Расходы на мойку</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{(piggyBank.washExpenses ?? 0).toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Доп. доходы</span><span className="font-semibold tabular-nums" style={{ color: primary }}>+{(piggyBank.washIncomes ?? 0).toLocaleString('ru')} ₽</span>
          </div>
          {!byPeriod && piggyBank.washWeekStartBalance != null && (
            <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
              <span className={sub}>На начало недели{(piggyBank.washWeekStart ?? piggyBank.currentWeekStart) ? ` (с ${piggyBank.washWeekStart ?? piggyBank.currentWeekStart})` : ''}</span><span className="font-semibold tabular-nums">{(piggyBank.washWeekStartBalance ?? 0).toLocaleString('ru')} ₽</span>
            </div>
          )}
          <div className="flex justify-between py-3 text-base font-bold border-t mt-2" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)' }}>
            <span className="flex items-center gap-1.5">🏦 {byPeriod ? 'Изменение за период' : 'Остаток в копилке'}
              <EditAmountPencil primary={primary} title="Изменить сумму · 🚗 Мойка" onClick={() => onOpenAdjust('wash')} />
            </span>
            <span className="tabular-nums" style={{ color: (piggyBank.remainingInPiggyBank ?? 0) >= 0 ? 'var(--status-success)' : 'var(--status-danger)' }}>
              {(piggyBank.remainingInPiggyBank ?? 0) >= 0 ? '' : '−'}{Math.abs(piggyBank.remainingInPiggyBank ?? 0).toLocaleString('ru')} ₽
            </span>
          </div>
          <div className="grid grid-cols-1 gap-2 mt-4">
            <button onClick={() => onOpenDeposit('wash')} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: primary }}>
              <Plus size={16} strokeWidth={2} className="inline mr-1" aria-hidden />Внести в копилку
            </button>
            <button onClick={onOpenWithdraw} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: 'var(--status-success)' }}>
              <Minus size={16} strokeWidth={1.75} className="inline mr-1" aria-hidden />Снять на расходы
            </button>
          </div>
        </div>
      )}

      {piggyTab === 'detailing' && piggyBank?.detailing && (
        <div className={`${glass} rounded-2xl p-4 mb-4`}>
          <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>✨ КОПИЛКА · ДЕТЕЙЛИНГ</div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Выручка</span><span className="font-semibold tabular-nums">{piggyBank.detailing.detailingRevenue.toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>ЗП мастеров</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{piggyBank.detailing.detailingMaster.toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
            <span className={sub}>Начислено в копилку</span><span className="tabular-nums" style={{ color: 'var(--status-success)' }}>+{piggyBank.detailing.deposits24Percent.toLocaleString('ru')} ₽</span>
          </div>
          {(piggyBank.detailing.additionalRevenue ?? 0) > 0 && (
            <div className="my-2 rounded-xl p-2.5 text-xs" style={{ background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
              <div className={`font-medium ${sub} mb-1`}>▸ Доп. услуги отдельно (своя копилка)</div>
              <div className="flex justify-between py-0.5"><span className={sub}>Выручка допов</span><span className="tabular-nums">+{(piggyBank.detailing.additionalRevenue ?? 0).toLocaleString('ru')} ₽</span></div>
              <div className="flex justify-between py-0.5"><span className={sub}>Мастерам за допы</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{(piggyBank.detailing.additionalMaster ?? 0).toLocaleString('ru')} ₽</span></div>
              <div className="flex justify-between py-0.5"><span className={sub}>Допы в копилку</span><span className="tabular-nums" style={{ color: 'var(--status-success)' }}>+{(piggyBank.detailing.additionalPiggy ?? 0).toLocaleString('ru')} ₽</span></div>
            </div>
          )}
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Снято на материалы</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{piggyBank.detailing.materialWithdrawals.toLocaleString('ru')} ₽</span>
          </div>
          {(() => {
            const otherWd = piggyBankTxs
              .filter(tx => tx.resourceGroup === 'detailing' && tx.transactionType === 'other_withdrawal')
              .reduce((sum, tx) => sum + Math.abs(tx.amount), 0);
            if (!otherWd) return null;
            return (
              <div className="flex justify-between py-2 text-sm">
                <span className={sub}>Снято на прочие расходы</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{otherWd.toLocaleString('ru')} ₽</span>
              </div>
            );
          })()}
          <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
            <span className={sub}>Возврат материалов</span><span className="tabular-nums" style={{ color: 'var(--status-success)' }}>+{piggyBank.detailing.materialRepayments.toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>Расходы на детейлинг</span><span className="tabular-nums" style={{ color: 'var(--status-danger)' }}>−{(piggyBank.detailingExpenses ?? 0).toLocaleString('ru')} ₽</span>
          </div>
          <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
            <span className={sub}>Доп. доходы</span><span className="font-semibold tabular-nums" style={{ color: primary }}>+{(piggyBank.detailingIncomes ?? 0).toLocaleString('ru')} ₽</span>
          </div>
          {!byPeriod && piggyBank.detailingWeekStartBalance != null && (
            <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
              <span className={sub}>На начало недели{(piggyBank.detailingWeekStart ?? piggyBank.currentWeekStart) ? ` (с ${piggyBank.detailingWeekStart ?? piggyBank.currentWeekStart})` : ''}</span><span className="font-semibold tabular-nums">{(piggyBank.detailingWeekStartBalance ?? 0).toLocaleString('ru')} ₽</span>
            </div>
          )}
          <div className="flex justify-between py-3 text-base font-bold border-t mt-2" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)' }}>
            <span className="flex items-center gap-1.5">🏦 {byPeriod ? 'Изменение за период' : 'Остаток в копилке'}
              <EditAmountPencil primary={primary} title="Изменить сумму · ✨ Детейлинг" onClick={() => onOpenAdjust('detailing')} />
            </span>
            <span className="tabular-nums" style={{ color: (piggyBank.detailing.netPiggy ?? 0) >= 0 ? 'var(--status-success)' : 'var(--status-danger)' }}>
              {(piggyBank.detailing.netPiggy ?? 0) >= 0 ? '' : '−'}{Math.abs(piggyBank.detailing.netPiggy ?? 0).toLocaleString('ru')} ₽
            </span>
          </div>
          <div className="grid grid-cols-1 gap-2 mt-4">
            <button onClick={() => onOpenDeposit('detailing')} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: primary }}>
              <Plus size={16} strokeWidth={2} className="inline mr-1" aria-hidden />Внести в копилку
            </button>
            <button onClick={() => onOpenWithdraw()} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: 'var(--status-success)' }}>
              <Minus size={16} strokeWidth={1.75} className="inline mr-1" aria-hidden />Снять на расходы
            </button>
          </div>
        </div>
      )}

      {piggyTab === 'general' && (
        <div className={`${glass} rounded-2xl p-4 mb-4`}>
          <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>📦 КОПИЛКА · ОБЩАЯ</div>
          <div className="flex justify-between py-2 text-sm">
            <span className={sub}>За услуги</span><span className="tabular-nums">{piggyBank.serviceAccruals?.general?.toLocaleString('ru') ?? '—'} ₽</span>
          </div>
          <div className="flex justify-between py-3 text-base font-bold border-t mt-2" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)' }}>
            <span className="flex items-center gap-1.5">🏦 {byPeriod ? 'Изменение за период' : 'Остаток в копилке'}
              <EditAmountPencil primary={primary} title="Изменить сумму · 📦 Общая" onClick={() => onOpenAdjust('general')} />
            </span>
            <span className="tabular-nums" style={{ color: (piggyBank?.generalNetPiggy ?? 0) >= 0 ? 'var(--status-success)' : 'var(--status-danger)' }}>
              {(piggyBank?.generalNetPiggy ?? 0) >= 0 ? '' : '−'}{Math.abs(piggyBank?.generalNetPiggy ?? 0).toLocaleString('ru')} ₽
            </span>
          </div>
          <div className="grid grid-cols-1 gap-2 mt-4">
            <button onClick={() => onOpenWithdraw()} className="w-full py-3 rounded-xl text-white font-medium text-sm" style={{ background: 'var(--status-success)' }}>
              <Minus size={16} strokeWidth={1.75} className="inline mr-1" aria-hidden />Снять на расходы
            </button>
          </div>
        </div>
      )}

      {/* Сверка по дням: расчётный остаток vs факт кассы */}
      <PiggyDailyReconciliation
        piggyTab={piggyTab}
        ledger={piggyBank}
        glass={glass}
        sub={sub}
        isDark={isDark}
        primary={primary}
      />

      {/* «Не в копилке»: сверка с кассой по текущему табу */}
      <PiggyNotCountedCard
        items={(piggyBank?.notInPiggy ?? []).filter(i => piggyTab === 'all' || i.resourceGroup === piggyTab)}
        showGroup={piggyTab === 'all'}
        bookings={bookings}
        onSelectBooking={onSelectBooking}
        glass={glass}
        sub={sub}
        isDark={isDark}
      />


      {piggyBank?.spenderDebts && piggyBank.spenderDebts.length > 0 && (
        <div className={`${glass} rounded-2xl p-4 mb-4`}>
          <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3 flex items-center justify-between`}>
            <span>Кому копилка должна</span>
            <span className={`text-[10px] ${sub}`}>нажми для деталей</span>
          </div>
          <div className="space-y-2">
            {piggyBank.spenderDebts.map(d => (
              <button key={d.spentById || d.spentByName} onClick={() => { setSelectedDebtorId(d.spentById); setRepayAmount(String(d.totalSpent)); }}
                className="w-full flex justify-between items-center py-2.5 px-3 rounded-xl text-left transition active:scale-[0.98] hover:brightness-110 border last:border-0"
                style={{ borderColor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)', background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
                <div className="flex flex-col text-left">
                  <span className="text-sm font-medium flex items-center gap-1.5">{d.spentByName}
                    <span className="text-[10px] px-1.5 py-0.5 rounded-full" style={{ background: 'var(--status-danger)', color: 'white', opacity: 0.9 }}>{d.count}</span>
                  </span>
                  <span className={`text-[11px] ${sub}`}>{d.count} покупок за свои деньги</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-bold text-sm tabular-nums" style={{ color: 'var(--status-danger)' }}>−{d.totalSpent.toLocaleString('ru')} ₽</span>
                  <ChevronRight size={14} strokeWidth={1.75} className={sub} />
                </div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Debt detail sheet */}
      <AnimatePresence>
        {selectedDebt && (
            <>
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-black/40" onClick={() => setSelectedDebtorId(null)} />
              <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                className={`fixed bottom-0 left-0 right-0 z-50 ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[82vh] overflow-y-auto`}>
                <div className="p-4 border-b sticky top-0 flex justify-between items-center" style={{ background: isDark ? '#1C1C1F' : '#fff', borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                  <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto absolute left-1/2 -translate-x-1/2 top-2" />
                  <div className="mt-2">
                    <h3 className="font-semibold text-base flex items-center gap-2">👤 {selectedDebt.spentByName}
                    </h3>
                    <div className={`text-xs ${sub} mt-1`}>Осталось вернуть {selectedDebt.totalSpent.toLocaleString('ru')} ₽</div>
                  </div>
                  <button onClick={() => setSelectedDebtorId(null)} className={`p-2 rounded-xl ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className="p-4 space-y-3">
                  {selectedDebt.purchases?.map(purchase => (
                    <div key={purchase.id} className={`${glass} rounded-xl p-3 flex justify-between gap-3`}>
                      <div>
                        <div className="font-medium text-sm">{purchase.title}</div>
                        <div className={`text-xs ${sub} mt-1`}>{purchase.date} · {purchase.resourceGroup === 'wash' ? 'Мойка' : purchase.resourceGroup === 'detailing' ? 'Детейлинг' : 'Общая'}</div>
                      </div>
                      <span className="text-sm font-bold tabular-nums shrink-0">{purchase.amount.toLocaleString('ru')} ₽</span>
                    </div>
                  ))}
                  {selectedDebt.spentById && (
                    <div className="flex items-end gap-2">
                      <label className={`flex-1 text-xs ${sub}`}>
                        Сумма возврата, ₽
                        <input className={`${glass} block w-full mt-1 rounded-xl p-2.5 text-sm`} inputMode="decimal" value={repayAmount} onChange={event => setRepayAmount(event.target.value)} />
                      </label>
                      <button type="button" className="rounded-xl px-4 py-2.5 text-sm font-medium text-white disabled:opacity-40"
                        style={{ background: primary }} disabled={!validRepayment || repaying} onClick={async () => {
                          if (!selectedDebt.spentById || !validRepayment) return;
                          setRepaying(true);
                          try {
                            await onRepayDebt(selectedDebt.spentById, repayValue);
                          } finally {
                            setRepaying(false);
                          }
                        }}>Погасить</button>
                    </div>
                  )}
                </div>
              </motion.div>
            </>
        )}
      </AnimatePresence>

      {/* Transaction history */}
      <button onClick={() => setPiggyTxExpanded(v => !v)} className="w-full flex items-center justify-between mb-3">
        <h3 className={`text-xs font-medium ${sub} uppercase tracking-wider`}>История операций{piggyBank?.weeklyFormula ? ` · ${piggyBank.weeklyFormula}` : ''}</h3>
        <div className="flex items-center gap-2">
          {!piggyTxExpanded && (
            <span className={`text-[11px] ${sub}`}>{filteredTxs.length} операций</span>
          )}
          <ChevronRight size={14} strokeWidth={1.75} aria-hidden className={`${sub} transition-transform ${piggyTxExpanded ? 'rotate-90' : ''}`} />
        </div>
      </button>
      {piggyTxExpanded && (() => {
        if (filteredTxs.length === 0) {
          return <div className={`text-center py-8 text-sm ${sub}`}>Пока нет операций</div>;
        }
        // Legacy fallback (если бэк ещё не отдал weeklyBalance, например фильтр по заказу).
        let legacyRunning = piggyTab === 'wash' ? piggyBank.remainingInPiggyBank
          : piggyTab === 'detailing' ? (piggyBank.detailing?.netPiggy ?? 0)
          : piggyTab === 'general' ? (piggyBank.generalNetPiggy ?? 0)
          : (piggyBank.combinedBalance ?? piggyBankBalance);
        const legacyById = new Map<string, number>();
        for (const t of filteredTxs) {
          legacyById.set(t.id, legacyRunning);
          legacyRunning -= t.amount;
        }
        return (
          <div className="space-y-2">
            {filteredTxs.map(tx => {
              const isDeposit = tx.amount > 0;
              const txLabel = piggyTransactionLabel(tx);
              const booking = tx.bookingId ? bookingsById.get(tx.bookingId) : null;
              const handleClick = () => {
                if (booking) {
                  onSelectBooking(booking);
                } else if (tx.bookingId) {
                  toast({ type: 'error', title: 'Заказ не найден (возможно, удалён)' });
                }
              };
              const Wrapper = tx.bookingId ? 'button' : 'div';
              // Недельный остаток без учёта дохода: суббота − снятия недели.
              // В субботу равен балансу копилки своей группы.
              const txRunningBalance = (tx.weeklyBalance ?? null) !== null
                ? (tx.weeklyBalance as number)
                : (legacyById.get(tx.id) ?? 0);
              const canDelete = ['adjust', 'manual_deposit', 'material_withdrawal', 'other_withdrawal', 'material_repayment', 'debt_repayment', 'expense'].includes(tx.transactionType);
              const deleteLabel = `${txLabel} ${tx.amount.toLocaleString('ru')} ₽ · ${tx.date}${tx.purpose ? ` · ${tx.purpose}` : ''}${tx.materialName ? ` · ${tx.materialName}` : ''}`;
              return (
                <Wrapper key={tx.id} onClick={handleClick}
                  id={archiveHighlight?.target === 'piggy' && archiveHighlight.txId === tx.id ? highlightId(archiveHighlight) : undefined}
                  className={`${glass} rounded-xl p-3 w-full text-left transition active:scale-[0.98] ${tx.bookingId ? 'cursor-pointer hover:brightness-110' : ''}`}
                  style={archiveHighlight?.target === 'piggy' && archiveHighlight.txId === tx.id ? { boxShadow: '0 0 0 2px var(--status-warning)' } : undefined}>
                  <div className="flex justify-between items-start gap-2">
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        <div className={`w-2 h-2 rounded-full ${isDeposit ? 'bg-[var(--status-success)]' : 'bg-[var(--status-danger)]'}`} />
                        <span className="text-sm font-medium">{txLabel}</span>
                        <span className={`text-[10px] px-1.5 py-0.5 rounded ${sub}`} style={{ background: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.05)' }}>
                          {tx.resourceGroup === 'detailing' ? '✨ детейлинг' : tx.resourceGroup === 'wash' ? '🚗 мойка' : 'общая'}
                        </span>
                        {booking && (
                          <span className={`text-[10px] px-1.5 py-0.5 rounded ${ownerStatusBadge(booking.status)}`}>
                            {booking.status === 'completed' ? 'Выполнен' : booking.status === 'cancelled' ? 'Отменён' : booking.status === 'no_show' ? 'Не пришёл' : booking.status === 'new' ? 'Новый' : booking.status === 'confirmed' ? 'Подтверждён' : booking.status === 'in_progress' ? 'В работе' : booking.status}
                          </span>
                        )}
                        {canDelete && (
                          <button
                            type="button"
                            title="Удалить операцию (вернёт сумму в баланс)"
                            disabled={deletingTxId === tx.id}
                            onClick={(e) => { e.stopPropagation(); onDeleteTx(tx.id, deleteLabel); }}
                            onMouseDown={(e) => e.stopPropagation()}
                            onTouchStart={(e) => e.stopPropagation()}
                            className={`p-1 rounded-lg transition active:scale-95 disabled:opacity-50 ${sub} hover:brightness-125`}
                            style={{ color: 'var(--status-danger)' }}
                          >
                            <Trash2 size={13} strokeWidth={1.75} aria-hidden />
                          </button>
                        )}
                      </div>
                      <div className={`text-[11px] ${sub} mt-0.5`}>{tx.date}</div>
                      {booking && (
                        <div className="flex flex-wrap items-center gap-x-3 gap-y-0.5 mt-1 text-xs">
                          <span style={{ color: 'var(--status-success)' }}>{booking.clientName}</span>
                          <span className={sub}>{booking.service}</span>
                          <span className={sub}>{booking.date} {booking.time}</span>
                        </div>
                      )}
                      {!booking && tx.bookingInfo && (
                        <div className="text-xs mt-0.5"><span className={sub}>Заказ:</span> {tx.bookingInfo}</div>
                      )}
                      {booking && (booking.car || booking.plate) && (
                        <div className="text-[11px] mt-0.5">
                          <span className={sub}>{booking.car || ''}{booking.car && booking.plate ? ' · ' : ''}{booking.plate || ''}</span>
                        </div>
                      )}
                      {tx.materialName && (
                        <div className="flex items-center gap-1 text-[11px] mt-1">
                          <span className={sub}>🧴</span>
                          <span>{tx.materialName}</span>
                          <span className={sub}>({(tx.materialCost ?? 0).toLocaleString('ru')} ₽)</span>
                        </div>
                      )}
                      {tx.purpose && !tx.materialName && (
                        <div className="text-[11px] mt-0.5 opacity-70">{tx.purpose}</div>
                      )}
                      {tx.spentByName && (
                        <div className="flex items-center gap-1 text-[11px] mt-1">
                          <span className={sub}>👤</span>
                          <span>Взял: {tx.spentByName}</span>
                        </div>
                      )}
                      {tx.bookingId && !booking && (
                        <div className="text-[11px] mt-0.5 opacity-50 italic">Заказ удалён</div>
                      )}
                    </div>
                    <div className="flex flex-col items-end shrink-0">
                      <div className={`font-bold text-sm tabular-nums ${isDeposit ? 'text-[var(--status-success)]' : 'text-[var(--status-danger)]'}`}>
                        {isDeposit ? '+' : ''}{tx.amount.toLocaleString('ru')} ₽
                      </div>
                      {booking && (
                        <div className={`text-[10px] tabular-nums ${sub}`}>
                          {booking.price.toLocaleString('ru')} ₽
                        </div>
                      )}
                      <div className={`text-[10px] mt-1 tabular-nums ${sub}`} title={tx.weekStart ? `Неделя с ${tx.weekStart} · начало ${(tx.weekStartBalance ?? 0).toLocaleString('ru')} · расходы ${(tx.weeklyWithdrawn ?? 0).toLocaleString('ru')}` : 'Остаток по операциям выбранного периода'}>
                        {tx.weeklyBalance == null ? 'После операции' : 'Без дохода недели'} {txRunningBalance.toLocaleString('ru')} ₽
                      </div>
                      {tx.weekStart && (
                        <div className={`text-[9px] tabular-nums ${sub} opacity-70`}>
                          с {tx.weekStart} · нач {(tx.weekStartBalance ?? 0).toLocaleString('ru')} · расх {(tx.weeklyWithdrawn ?? 0).toLocaleString('ru')}
                        </div>
                      )}
                      {tx.bookingId && (
                        <ChevronRight size={12} strokeWidth={1.75} aria-hidden className={`mt-0.5 ${sub}`} />
                      )}
                    </div>
                  </div>
                </Wrapper>
              );
            })}
          </div>
        );
      })()}

      <PiggyDeletionHistorySection glass={glass} sub={sub} piggyBank={piggyBank} onRestore={onRestoreTx} />

      {/* Archives — collapsed by default */}
      {piggyBank?.archives && piggyBank.archives.length > 0 && (
        <div className={`${glass} rounded-2xl p-4 mb-4 mt-4`}>
          <button onClick={onOpenArchives} className="w-full flex items-center justify-between">
            <div className={`text-xs font-medium ${sub} uppercase tracking-wider`}>Архив недель</div>
            <div className="flex items-center gap-1.5">
              <span className={`text-[10px] ${sub}`}>{piggyBank.archives.length} шт.</span>
              <ChevronRight size={14} strokeWidth={1.75} aria-hidden className={sub} />
            </div>
          </button>
        </div>
      )}
      </>
      )}
    </motion.div>
  );
}
