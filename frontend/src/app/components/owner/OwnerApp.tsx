import React, { lazy, Suspense, useCallback, useMemo, useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { useRef } from 'react';
import {
  Bell, Plus, X, Check, TrendingUp, Users, Box,
  Settings, BarChart3, ChevronRight, Download, DollarSign, Package,
  AlertCircle, FileText, ArrowLeft, Building2, Sliders, Shield,
  Globe, Save, Eye, EyeOff, CalendarDays, RefreshCw, Phone, Wallet, Edit3, Trash2, ChevronLeft, PiggyBank, Clock, Search, History, ChevronUp, ChevronDown, Archive, ExternalLink, XCircle,
  LayoutDashboard, UsersRound, Settings2, FileChartColumn,
  ArrowLeftRight, TrendingDown, Crown, Split
} from 'lucide-react';
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, CartesianGrid
} from 'recharts';
import { apiRequest } from '../../api';
import { DEBT_REPAYMENT_NOTE, piggyDepositLabel, piggyTransactionLabel } from './financeLabels';
import { hasMissingPiggyBookings, needsEarlierBookings, needsStatusHistory, revenueDay } from './bookingHistory';
import { financePath, useFinanceQuery } from '../../hooks/useFinanceQuery';
import { useApp, type AdditionalService, type AdminShiftInspection, type Booking, type BookingStatus, type EmployeeSetting, type Expense, type Income, type OwnerDatabaseResetPreview, type OwnerExportParams, type PayrollEntry, type RegisteredClient, type Role, type ScheduleDay, type Service, type ShiftChecklist, type Worker } from '../../context/AppContext';
import { BookingSearchField } from '../shared/BookingSearchField';
import { searchBookings } from '../../utils/bookingSearch';
import { ServiceSearchSelect } from '../shared/ServiceSearchSelect';
import { SourceBadge } from '../shared/SourceBadge';
import type { PiggyNotCountedItem } from './screens/PiggyNotCountedCard';
import { Toaster } from '../atmosfera';
import { EditAmountPencil } from '../atmosfera/EditAmountPencil';
import { COMPLAINT_THRESHOLD, getComplaintPenaltyState, isComplaintActive } from '../../utils/complaints';
import { formatDate, getLastNDates, getScheduleDayIndex, parseFlexibleDate } from '../../utils/date';
import {
  normalizePersonName,
  normalizePlateInput,
  normalizeVehicleInput,
  validatePersonName,
  validatePhoneValue,
  validatePlateValue,
  validateVehicleName,
  type PlateType,
} from '../../utils/validation';
import { useVisualViewport } from '../../utils/useVisualViewport';
import { bookingMainOutsource, bookingOutsourceTotal, dopWorkerEarned, formulaTailError, mainWorkerEarned } from '../../utils/moneySplit';
import { BookingOutsourceEditor, OutsourcerFields, useOutsourcers } from '../shared/OutsourcerFields';
import { formatFixedMasterAmount, isFixedMasterService } from '../ui/utils';
import { REFERRAL_SOURCES } from '../../constants/referralSources';
import { BookingReferralSourceSelect } from '../shared/BookingReferralSourceSelect';
import { BookingClientNote } from '../shared/BookingClientNote';
import { findBookingClient, resolveBookingNote, type BookingNoteEdit } from '../../utils/bookingClient';
import { cancelReasonLabel, isRefusalStatus } from '../../constants/cancelReasons';
import { useCancelGuardedUpdate } from '../shared/CancelReasonDialog';
import { CancellationStatsCard } from '../shared/CancellationStatsCard';

const ContentEditor = lazy(() => import('../admin/ContentEditor').then(m => ({ default: m.ContentEditor })));
const DepositPanel = lazy(() => import('./DepositPanel').then(m => ({ default: m.DepositPanel })));
const OwnerCleanupSection = lazy(() => import('./OwnerCleanupSection').then(m => ({ default: m.OwnerCleanupSection })));
const OwnerStockPage = lazy(() => import('./screens/OwnerStockPage').then(m => ({ default: m.OwnerStockPage })));
const OwnerClientsScreen = lazy(() => import('./screens/OwnerClientsScreen').then(m => ({ default: m.OwnerClientsScreen })));
const OwnerWalletScreen = lazy(() => import('./screens/OwnerWalletScreen').then(m => ({ default: m.OwnerWalletScreen })));
const OwnerPiggyBankScreen = lazy(() => import('./screens/OwnerPiggyBankScreen').then(m => ({ default: m.OwnerPiggyBankScreen })));
const OutsourcersPage = lazy(() => import('./OutsourcersPage').then(m => ({ default: m.OutsourcersPage })));
const MoneyRecalcCard = lazy(() => import('./MoneyRecalcCard').then(m => ({ default: m.MoneyRecalcCard })));

// Helper for unlimited category nesting  -  returns categoryId + all descendant ids
function stockCategoryIdsWithDescendants(rootId: string, categories: { id: string; parentId?: string }[]): string[] {
  const map = new Map<string, string[]>();
  categories.forEach((c) => { if (!c.parentId) return; if (!map.has(c.parentId)) map.set(c.parentId, []); map.get(c.parentId)!.push(c.id); });
  const result: string[] = [rootId];
  const queue = [rootId];
  const visited = new Set<string>();
  while (queue.length) { const cur = queue.shift()!; if (visited.has(cur)) continue; visited.add(cur); const children = map.get(cur) || []; children.forEach((childId) => { result.push(childId); queue.push(childId); }); }
  return result;
}

type OwnerPage = 'dashboard' | 'calendar' | 'payroll' | 'salary-detail' | 'stock' | 'reports' | 'settings' | 'piggy-bank' | 'clients' | 'wallet' | 'outsourcers';
type SettingsSection = null | 'company' | 'schedule' | 'boxes' | 'services' | 'employees' | 'clients' | 'notifications' | 'integrations' | 'security' | 'finance' | 'content' | 'wallet' | 'reports' | 'bookings-history' | 'archive' | 'money-flow' | 'deposit' | 'shift' | 'cleanup';
type OwnerExportKind = 'report' | 'pdf' | 'piggy-bank';
type KpiServiceItem = { name: string; revenue: number; count: number };
type KpiModalData =
  | { kind: 'bookings'; title: string; color: string; totalLabel: string; total: number; isMoney?: boolean; bookings: Booking[]; revenueDate?: string }
  | { kind: 'expenses'; title: string; color: string; total: number; expenses: Expense[] }
  | { kind: 'services'; title: string; color: string; services: KpiServiceItem[] }
  | { kind: 'finance'; title: string; color: string; revenue: number; incomes: number; expenses: number; outsource: number; profit: number };

function BookingHistoryNotice({ onBack }: { onBack: () => void }) {
  const { loadBookingHistory, session } = useApp();
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let active = true;
    setFailed(false);
    void loadBookingHistory().catch(() => { if (active) setFailed(true); });
    return () => { active = false; };
  }, [loadBookingHistory, session, attempt]);

  return (
    <div className="p-5 text-center text-sm">
      {failed ? (
        <p role="alert">Не удалось загрузить историю записей.</p>
      ) : (
        <p role="status">Загружаем историю записей…</p>
      )}
      <div className="mt-3 flex justify-center gap-2">
        <button type="button" className="rounded-xl border px-4 py-2" onClick={onBack}>Назад</button>
        {failed && (
          <button type="button" className="rounded-xl bg-indigo-600 px-4 py-2 text-white"
            onClick={() => setAttempt(value => value + 1)}>
            Повторить
          </button>
        )}
      </div>
    </div>
  );
}

function sumDayRevenue(bookings: Booking[]) {
  const amounts = { total: 0, cash: 0, cardOrTransfer: 0 };
  for (const booking of bookings) {
    if (booking.status !== 'completed') continue;
    amounts.total += booking.price;
    if (!booking.paymentSettled) continue;
    if (booking.paymentType === 'cash') amounts.cash += booking.price;
    if (booking.paymentType === 'transfer') amounts.cardOrTransfer += booking.price;
  }
  return amounts;
}

function RevenuePaymentBreakdown({ cash, cardOrTransfer }: { cash: number; cardOrTransfer: number }) {
  return (
    <dl className="space-y-1">
      <div className="flex flex-wrap justify-between gap-x-2">
        <dt>Наличными</dt>
        <dd className="font-semibold tabular-nums">{cash.toLocaleString('ru')} ₽</dd>
      </div>
      <div className="flex flex-wrap justify-between gap-x-2">
        <dt>Карта / перевод</dt>
        <dd className="font-semibold tabular-nums">{cardOrTransfer.toLocaleString('ru')} ₽</dd>
      </div>
    </dl>
  );
}

interface GoogleSetupStatus {
  configured: boolean;
  source: 'env' | 'db' | null;
  redirectUri: string;
  hasDbCredentials: boolean;
}

interface GoogleSyncResult {
  created?: number;
  updated?: number;
  cancelled?: number;
  skipped?: boolean;
  error?: string | null;
  errorDetails?: string | null;
  lastSyncAt?: string | null;
}

interface SalaryBookingItem {
  id: string; date: string; time: string; service: string; serviceId?: string | null;
  box: string;
  price: number; earned: number; mainEarned: number; asvcEarned: number; percent: number; resourceGroup: string;
  linkId?: number; overrideEarned?: number | null; payType?: string;
  car?: string; plate?: string;
  clientName?: string | null; clientPhone?: string | null;
  paymentType?: string | null; paymentSettled?: boolean | null;
  notes?: string | null;
  additionalServices?: Array<{ name: string; price: number; priceMode?: string; duration?: number; isOutsource?: boolean; outsourceAmount?: number | null }>;
}
interface SalaryPayoutItem {
  id: string; amount: number; note: string; createdAt: string; createdBy: string;
}
interface SalaryDetailResponse {
  workerId: string; workerName: string; salaryBase: number; salaryPerShift: number;
  defaultPercent: number; active: boolean;
  totalEarned: number; totalMainEarned: number; totalAsvcEarned: number; totalPaid: number; balanceToPay: number;
  completedBookingsCount: number; shiftCount: number; shiftDates: string[];
  bookings: SalaryBookingItem[]; payouts: SalaryPayoutItem[];
  entries: PayrollEntry[];
}

interface BookingHistoryWorkerItem {
  workerId: string; workerName: string; percent: number; payType: string; fixedAmount?: number | null;
}
interface BookingHistoryItem {
  id: string; date: string; time: string; service: string; clientName: string;
  car?: string | null; plate?: string | null; box: string; price: number;
  status: string; paymentType: string; paymentSettled?: boolean;
  workers: BookingHistoryWorkerItem[]; createdAt: string;
}
interface BookingTotalsWorkerItem {
  workerId: string; workerName: string; bookingCount: number;
  accruedFromBookings: number; baseSalary: number; shiftPayTotal: number; shiftCount: number;
  bonusTotal: number; adjustmentTotal: number; advanceTotal: number;
  deductionTotal: number; fineTotal?: number; payoutTotal: number;
  totalAccrued: number; totalDeducted: number; balance: number;
}
interface BookingTotalsOwnerItem { ownerId: string; ownerName: string; totalAccrued: number; totalPaid: number; bookingCount: number; }
interface BookingTotalsPiggyItem { resourceGroup: string; amount: number; bookingCount: number; }
interface BookingHistoryTotals {
  workers: BookingTotalsWorkerItem[]; owners: BookingTotalsOwnerItem[]; piggy: BookingTotalsPiggyItem[];
}
interface MoneySplitWorkerItem {
  linkId: number; workerId: string; workerName: string; percent: number;
  payType: string; fixedAmount?: number | null; earned: number; overrideEarned?: number | null;
}
interface MoneySplitOwnerItem { ownerId: string; ownerName: string; amount: number; status: string; shareId?: string; }
interface PiggyTxItem { id: string; amount: number; transactionType: string; purpose: string; resourceGroup: string; date: string; bookingId?: string | null; bookingInfo?: string | null; createdAt?: string; weekStart?: string | null; weekStartBalance?: number | null; weeklyBalance?: number | null; weeklyWithdrawn?: number | null; }
interface AdditionalServiceItem { name: string; price: number; priceMode: string; duration: number; isOutsource?: boolean; outsourceAmount?: number; }
interface AsvcPiggyItem { name: string; resourceGroup: string; amount: number; }
interface AsvcWorkerItem {
  linkId: number; workerId: string; workerName: string; percent: number;
  payType: string; fixedAmount?: number | null; earned: number; additionalServiceName: string;
}
interface MoneySplitDetail {
  id: string; clientName: string; clientPhone: string; service: string; serviceId: string;
  date: string; time: string; box: string; price: number; status: string;
  paymentType: string; paymentSettled?: boolean; resourceGroup: string;
  mainPrice: number; mainOutsourceAmount?: number; mainOutsourcerName?: string; additionalServices: AdditionalServiceItem[];
  additionalTotal: number; subtractTotal: number; splitBase: number;
  materialsCost: number; materialsCostAuto: number; materialsCostOverride?: number | null;
  net: number; masterTotal: number; masterTotalAuto: number;
  masterByWorker: Record<string, number>;
  mainByWorker: Record<string, number>;
  asvcByWorker: Record<string, number>;
  asvcMasterPayTotal: number;
  asvcOwnerExtra: number;
  asvcPiggyDeposits: AsvcPiggyItem[];
  asvcWorkers: AsvcWorkerItem[];
  piggyDeposit: number; piggyDepositAuto: number;
  ownersTotal: number; ownersTotalAuto: number;
  ownerByOwner: Record<string, number>; ownerByOwnerAuto: Record<string, number>;
  masterPayType: string; masterPayValue: number;
  piggyPayType: string; piggyPayValue: number;
  piggyTarget: string; hasCustom: boolean;
  workers: MoneySplitWorkerItem[]; piggyTransactions: PiggyTxItem[];
  ownerShares: MoneySplitOwnerItem[]; canEdit: boolean;
}

// В старых ответах earned включает оплату допов. Они показаны отдельными строками.
function mainServicePay(detail: MoneySplitDetail, worker: MoneySplitWorkerItem) {
  const extra = detail.asvcByWorker?.[worker.workerId] ?? detail.asvcWorkers
    .filter(row => row.workerId === worker.workerId).reduce((sum, row) => sum + row.earned, 0);
  return detail.mainByWorker?.[worker.workerId] ?? worker.earned - extra;
}

function piggyDepositDraft(detail: MoneySplitDetail) {
  // Пустое поле при сохранении означает автоматический перерасчёт.
  // Фактический нулевой вклад оплаченной записи также нужно сохранять.
  return detail.piggyDeposit > 0 || (detail.paymentSettled && detail.paymentType !== 'credit')
    ? String(detail.piggyDeposit) : '';
}

function editableOwnerShares(shares: MoneySplitOwnerItem[]) {
  // При частичной выплате для владельца есть и paid, и pending. Обе строки
  // остаются в истории, но менять распределение этого владельца уже нельзя.
  const paid = new Set(shares.filter(s => s.status === 'paid').map(s => s.ownerId));
  const pending = new Map<string, MoneySplitOwnerItem>();
  for (const share of shares) {
    if (share.status !== 'pending' || paid.has(share.ownerId)) continue;
    const previous = pending.get(share.ownerId);
    pending.set(share.ownerId, { ...share, amount: share.amount + (previous?.amount ?? 0) });
  }
  return [...pending.values()].map(share => ({ ...share, amount: String(share.amount) }));
}

interface ArchiveBookingWorkerItem {
  workerId: string; workerName: string; percent: number; payType: string;
  fixedAmount?: number | null; earned: number; additionalServiceName?: string | null;
}
interface ArchiveAdditionalServiceItem { name: string; price: number; priceMode: string; isOutsource?: boolean; outsourceAmount?: number | null; }
interface ArchiveBookingItem {
  id: string; date: string; time: string; service: string; clientName: string;
  clientPhone?: string; clientId?: string | null; car?: string | null; plate?: string | null; box: string;
  price: number; net: number; status: string; paymentType?: string; paymentSettled?: boolean;
  resourceGroup?: string; masterTotal: number; piggyDeposit: number; ownersTotal: number;
  materialsCost: number; workers: ArchiveBookingWorkerItem[];
  asvcWorkers: ArchiveBookingWorkerItem[]; additionalServices: ArchiveAdditionalServiceItem[];
  createdAt: string;
}
interface ArchivePayrollItem {
  workerId: string; workerName: string; bookingCount: number; accruedFromBookings: number;
  baseSalary: number; shiftPayTotal: number; shiftCount: number; bonusTotal: number;
  adjustmentTotal: number; advanceTotal: number; deductionTotal: number; fineTotal?: number; payoutTotal: number;
  totalAccrued: number; totalDeducted: number; balance: number;
}
interface ArchiveOwnerItem { ownerId: string; ownerName: string; totalAccrued: number; totalPaid: number; bookingCount: number; }
interface ArchiveSummary {
  revenue: number; net: number; totalIncome: number; totalExpense: number; profit: number;
  masterTotal: number; piggyDeposit: number; ownersAccrued: number; ownersPaid: number;
  bookingCount: number; incomeCount: number; expenseCount: number; piggyTxCount: number;
}
interface ArchiveResponse {
  dateFrom: string; dateTo: string; summary: ArchiveSummary;
  bookings: ArchiveBookingItem[]; incomes: Income[];
  expenses: Expense[]; piggyTransactions: PiggyTxItem[];
  payroll: ArchivePayrollItem[]; owners: ArchiveOwnerItem[];
}
type ArchiveTab = 'bookings' | 'incomes' | 'expenses' | 'piggy' | 'payroll' | 'owners';
interface ArchiveHighlight {
  target: 'worker' | 'owner' | 'piggy' | 'income' | 'expense';
  workerId?: string; ownerId?: string; txId?: string; incomeId?: string; expenseId?: string;
}

// ── Движение денег (money flow) ──
interface MoneyFlowDistWorker { workerId: string; workerName: string; earned: number; }
interface MoneyFlowDistOwner { ownerId?: string | null; ownerName: string; amount: number; status: string; }
interface MoneyFlowDistribution {
  materialsCost: number; masterTotal: number; piggyDeposit: number;
  ownersTotal: number; outsourceTotal: number;
  workers: MoneyFlowDistWorker[]; owners: MoneyFlowDistOwner[];
}
interface MoneyFlowEntry {
  id: string;
  kind: 'in' | 'allocation' | 'out' | 'move';
  type: string;
  date: string; time: string;
  title: string; amount: number;
  piggyAdjustmentAmount?: number | null;
  counterparty: string;
  method: string; methodLabel: string;
  note: string;
  bookingId?: string | null;
  personId?: string | null;
  distribution?: MoneyFlowDistribution | null;
}
interface MoneyFlowSummary {
  totalIn: number; bookingRevenue: number; otherIncome: number; depositTopups: number;
  totalOut: number; workerPayouts: number; ownerPayouts: number; advances: number; expensesTotal: number;
  allocatedWorkers: number; allocatedPiggy: number; allocatedOwners: number;
  allocatedMaterials: number; allocatedOutsource: number;
  bookingCount: number; entryCount: number; cashBalance: number;
}
interface MoneyFlowPerson {
  personId: string; personName: string; role: 'worker' | 'owner';
  accrued: number; paid: number; balance: number;
}
interface MoneyFlowResponse {
  dateFrom: string; dateTo: string;
  summary: MoneyFlowSummary;
  people: MoneyFlowPerson[];
  entries: MoneyFlowEntry[];
}

interface OwnerProfitShareItem {
  id: string; bookingId: string; service: string; clientName: string; clientPhone: string;
  date: string; time: string; price: number; amount: number; status: string;
  workerName: string; car: string; plate: string;
}
interface OwnerProfitSummary {
  ownerId: string; ownerName: string;
  totalAccrued: number; totalPaid: number; balanceToPay: number;
  worksAsMaster?: boolean;
  shares: OwnerProfitShareItem[];
}
interface OwnerSalaryData {
  owners: OwnerProfitSummary[];
  totalAccrued: number; totalPaid: number; totalBalanceToPay: number;
}
interface OutsourcePayrollRow {
  name: string; count: number; total: number;
}
interface OutsourcePayrollData {
  name: string; total: number; rows: OutsourcePayrollRow[];
}

interface PiggyBankWashBreakdown {
  selfServiceRevenue: number; selfServiceMaster: number; selfServicePiggy: number;
  classicRevenue: number; classicMaster: number; classicPiggy: number;
  totalRevenue: number; totalMaster: number; totalPiggy: number;
  washNetPiggy: number;
  additionalRevenue?: number; additionalMaster?: number; additionalPiggy?: number;
}
interface PiggyBankDetailingBreakdown {
  detailingRevenue: number; detailingMaster: number;
  deposits24Percent: number; materialWithdrawals: number;
  materialRepayments: number; netPiggy: number;
  detailingExpenses: number; detailingIncomes: number;
  additionalRevenue?: number; additionalMaster?: number; additionalPiggy?: number;
}
interface PiggyBankTxGlobal {
  id: string; bookingId: string | null; amount: number; transactionType: string;
  purpose: string; materialName: string | null; materialCost: number | null;
  date: string; resourceGroup: string; createdAt: string; bookingInfo: string | null;
  spentById?: string | null; spentByName?: string | null;
  weekStart?: string | null; weekStartBalance?: number | null; weeklyBalance?: number | null;
  weeklyWithdrawn?: number | null;
}
interface PiggySpenderDebt { spentById: string | null; spentByName: string; totalSpent: number; count: number; }
interface PiggyBankData {
  balance: number;
  transactions: PiggyBankTxGlobal[];
  budgetMovements?: PiggyBankTxGlobal[];
  wash?: PiggyBankWashBreakdown;
  detailing?: PiggyBankDetailingBreakdown;
  masterDailyOutputs: number;
  washExpenses: number;
  washIncomes: number;
  detailingExpenses: number;
  detailingIncomes: number;
  remainingInPiggyBank: number;
  combinedBalance: number;
  generalNetPiggy?: number;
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
  /** Архивы недель. Приходят с бэка (GET /api/owner/piggy-bank → archives). */
  archives?: WeeklyArchiveInfo[];
}

interface WeeklyArchiveInfo {
  id: number;
  weekStart: string;
  weekEnd: string;
  totalRevenue: number;
  totalIncome: number;
  totalExpense: number;
  bookingCount: number;
  incomeCount: number;
  expenseCount: number;
  piggyBankBalance: number;
  createdAt: Date;
}
interface WalletData {
  weekStart: string;
  weekEnd: string;
  revenue: number;
  totalIncome: number;
  totalExpense: number;
  profit: number;
  bookingCount: number;
  incomes: Income[];
  expenses: Expense[];
  piggyBankBalance: number;
  archives: WeeklyArchiveInfo[];
}

const EXPENSE_CATEGORIES = ['Автомойка', 'Детейлинг', 'Расходные материалы', 'Аренда', 'Коммунальные', 'Зарплаты', 'Оборудование', 'Прочее'];
const NOTIF_CHANNEL_ROWS: { key: 'telegramBot' | 'emailReports' | 'smsReminders'; label: string; desc: string }[] = [
  { key: 'telegramBot', label: 'Telegram Bot', desc: '@atmosfera_bot' },
  { key: 'emailReports', label: 'Email отчёты', desc: 'owner@atmosfera.ru' },
  { key: 'smsReminders', label: 'SMS напоминания', desc: 'Для клиентов' },
];
const NOTIF_REPORT_ROWS: { key: 'lowStock' | 'dailyReport' | 'weeklyReport'; label: string; desc: string }[] = [
  { key: 'lowStock', label: 'Низкий остаток склада', desc: 'При снижении до 5 единиц' },
  { key: 'dailyReport', label: 'Ежедневный отчёт', desc: 'В 21:00 каждый день' },
  { key: 'weeklyReport', label: 'Еженедельный отчёт', desc: 'По понедельникам в 9:00' },
];
const STOCK_UNITS = ['л', 'кг', 'шт', 'фл', 'м', 'п.м', 'уп'];
const SERVICE_TYPE_OPTIONS = [
  { value: 'Мойка', label: 'Мойка', resourceGroup: 'wash' },
  { value: 'Детейлинг', label: 'Детейлинг', resourceGroup: 'detailing' },
  { value: 'Аренда бокса', label: 'Аренда бокса', resourceGroup: 'wash' },
] as const;
const OWNER_BOOKING_STATUS_OPTIONS: Array<{ value: BookingStatus; label: string }> = [
  { value: 'confirmed', label: 'Подтверждена' },
  { value: 'scheduled', label: 'Запланирована' },
  { value: 'completed', label: 'Прошлая завершённая' },
  { value: 'admin_review', label: 'На уточнении' },
];
function ownerBookingStatusRequiresScheduledSlot(status: BookingStatus) {
  return ['new', 'confirmed', 'scheduled', 'in_progress'].includes(status);
}
function employeeRoleLabel(role: 'admin' | 'worker' | 'accountant') {
  if (role === 'admin') return 'Администратор';
  if (role === 'accountant') return 'Бухгалтер';
  return 'Мастер';
}

function ownerServiceResourceGroup(serviceId: string, services: Array<{ id: string; resourceGroup?: string }>) {
  return services.find((service) => service.id === serviceId)?.resourceGroup || 'wash';
}

function ownerBookingBoxes(
  _serviceId: string,
  _services: Array<{ id: string; resourceGroup?: string }>,
  boxes: Array<{ id: string; name: string; resourceGroup: string; active: boolean; pricePerHour: number; description: string }>,
) {
  return boxes.filter((box) => box.active);
}

function ownerLocationLabel(_serviceId: string, _services: Array<{ id: string; resourceGroup?: string }>) {
  return 'Помещение';
}

function parseOwnerBookingMinutes(value: string): number | null {
  const match = value.match(/^(\d{1,2}):(\d{2})$/);
  if (!match) return null;
  const hours = Number(match[1]);
  const minutes = Number(match[2]);
  if (!Number.isInteger(hours) || !Number.isInteger(minutes) || hours > 23 || minutes > 59) return null;
  return hours * 60 + minutes;
}

function formatSlotMinutesLabel(totalMinutes: number): string {
  const safe = Math.max(0, Math.round(totalMinutes));
  const dayShift = Math.floor(safe / (24 * 60));
  const minutesOfDay = safe % (24 * 60);
  const label = `${String(Math.floor(minutesOfDay / 60)).padStart(2, '0')}:${String(minutesOfDay % 60).padStart(2, '0')}`;
  return dayShift > 0 ? `${label} (+${dayShift} дн.)` : label;
}

const OWNER_CALENDAR_WEEKDAYS = ['Сб', 'Вс', 'Пн', 'Вт', 'Ср', 'Чт', 'Пт'];
const OWNER_CALENDAR_MONTHS = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь',
];
const OWNER_CALENDAR_DEFAULT_OPEN = 9 * 60;
const OWNER_CALENDAR_DEFAULT_CLOSE = 19 * 60;

function ownerScheduleTimeToMinutes(value: string): number | null {
  return parseOwnerBookingMinutes(value);
}

function ownerMonthTitle(monthDate: Date): string {
  return `${OWNER_CALENDAR_MONTHS[monthDate.getMonth()]} ${monthDate.getFullYear()}`;
}

function ownerBuildMonthCells(monthDate: Date): Array<{ date: Date | null; dateLabel: string }> {
  const year = monthDate.getFullYear();
  const month = monthDate.getMonth();
  const first = new Date(year, month, 1);
  const offset = (first.getDay() + 1) % 7;
  const daysInMonth = new Date(year, month + 1, 0).getDate();
  const cells: Array<{ date: Date | null; dateLabel: string }> = [];
  for (let index = 0; index < offset; index += 1) {
    cells.push({ date: null, dateLabel: '' });
  }
  for (let day = 1; day <= daysInMonth; day += 1) {
    const date = new Date(year, month, day);
    cells.push({ date, dateLabel: formatDate(date) });
  }
  while (cells.length % 7 !== 0) {
    cells.push({ date: null, dateLabel: '' });
  }
  return cells;
}

function ownerCalendarDayHours(schedule: ScheduleDay[], dateLabel: string): { open: number; close: number; active: boolean } {
  const parsedDate = parseFlexibleDate(dateLabel);
  if (!parsedDate) {
    return { open: OWNER_CALENDAR_DEFAULT_OPEN, close: OWNER_CALENDAR_DEFAULT_CLOSE, active: true };
  }
  const daySchedule = schedule.find((entry) => entry.dayIndex === getScheduleDayIndex(parsedDate));
  if (!daySchedule || !daySchedule.active) {
    return { open: OWNER_CALENDAR_DEFAULT_OPEN, close: OWNER_CALENDAR_DEFAULT_CLOSE, active: false };
  }
  const open = ownerScheduleTimeToMinutes(daySchedule.open) ?? OWNER_CALENDAR_DEFAULT_OPEN;
  const close = ownerScheduleTimeToMinutes(daySchedule.close) ?? OWNER_CALENDAR_DEFAULT_CLOSE;
  return { open, close: Math.max(open + 60, close), active: true };
}

const OWNER_CALENDAR_LOAD_COLORS = {
  empty: '#22C55E',
  medium: '#EAB308',
  heavy: '#EF4444',
} as const;

function ownerCalendarLoadTone(count: number, maxCount: number): keyof typeof OWNER_CALENDAR_LOAD_COLORS {
  if (count <= 0) return 'empty';
  const ratio = count / Math.max(1, maxCount);
  if (ratio >= 0.55) return 'heavy';
  return 'medium';
}

type OwnerCalendarHourSlot = {
  hourLabel: string;
  bookings: Booking[];
};

function ownerGroupBookingsByHour(
  bookings: Booking[],
  openMinutes: number,
  closeMinutes: number,
): OwnerCalendarHourSlot[] {
  const timed = bookings.filter((booking) => parseOwnerBookingMinutes(booking.time) !== null);
  const slots: OwnerCalendarHourSlot[] = [];
  for (let slotStart = openMinutes; slotStart < closeMinutes; slotStart += 60) {
    const hourLabel = `${String(Math.floor(slotStart / 60)).padStart(2, '0')}:00`;
    const slotEnd = slotStart + 60;
    const slotBookings = timed
      .filter((booking) => {
        const start = parseOwnerBookingMinutes(booking.time);
        if (start === null) return false;
        return start >= slotStart && start < slotEnd;
      })
      .sort((left, right) => left.time.localeCompare(right.time));
    if (slotBookings.length > 0) {
      slots.push({ hourLabel, bookings: slotBookings });
    }
  }
  return slots;
}

function ownerOpenBookingDetail(
  booking: Booking,
  setSelectedBooking: (booking: Booking) => void,
  setShowBookingDetail: (value: boolean) => void,
) {
  setSelectedBooking(booking);
  setShowBookingDetail(true);
}

function ownerBookingBlocksBox(booking: Booking, date: string, time: string, duration: number, boxName: string) {
  if (!['new', 'confirmed', 'scheduled', 'in_progress'].includes(booking.status)) return false;
  if (booking.date !== date || booking.box !== boxName) return false;
  const nextStart = parseOwnerBookingMinutes(time);
  const existingStart = parseOwnerBookingMinutes(booking.time);
  if (nextStart === null || existingStart === null) return false;
  const nextEnd = nextStart + Math.max(1, duration);
  const existingEnd = existingStart + Math.max(1, booking.duration);
  return nextStart < existingEnd && nextEnd > existingStart;
}

function ownerPickDefaultBookingBox(
  serviceId: string,
  services: Array<{ id: string; resourceGroup?: string }>,
  boxes: Array<{ id: string; name: string; resourceGroup: string; active: boolean }>,
  bookings: Booking[],
  date: string,
  time: string,
  duration: number,
) {
  const resourceGroup = ownerServiceResourceGroup(serviceId, services);
  const preferred = boxes.filter((box) => box.active && box.resourceGroup === resourceGroup);
  const fallback = boxes.filter((box) => box.active && !preferred.some((preferredBox) => preferredBox.id === box.id));
  const candidates = [...preferred, ...fallback];
  if (!date.trim() || !time.trim()) return candidates[0]?.name || '';
  return candidates.find((box) => !bookings.some((booking) => ownerBookingBlocksBox(booking, date, time, duration, box.name)))?.name || candidates[0]?.name || '';
}

function serviceResourceGroupForCategory(category: string) {
  return SERVICE_TYPE_OPTIONS.find((option) => option.value === category)?.resourceGroup || 'wash';
}

function numberInputValue(value: number) {
  return value === 0 ? '' : String(value);
}

type MoneyServiceDraft = {
  masterPayType?: string; masterPayValue?: number;
  piggyPayType?: string; piggyPayValue?: number;
  ownerPayType?: string; ownerPayValue?: number;
  ownerSplitEnabled?: boolean;
  materials?: Array<{ stockItemId: string; name: string; qty: number; unit: string }>;
  splitOrder?: string[];
  piggyTarget?: string;
  resourceGroup?: string;
  category?: string;
};

function defaultPiggyGroup(service: MoneyServiceDraft): string {
  const rg = (service.resourceGroup || '').trim().toLowerCase();
  if (rg === 'wash' || rg === 'detailing' || rg === 'general') return rg;
  return '';
}

const ORDER_STEPS = [
  { id: 'materials', label: 'Материалы' },
  { id: 'master', label: 'Мастера' },
  { id: 'piggy', label: 'Копилка' },
  { id: 'owners', label: 'Владельцы' },
];

// Пресеты раздела денег: одним нажатием заполняют форму (не сохраняют сами).
const SERVICE_SPLIT_PRESETS: Array<{ key: string; label: string; desc: string; patch: Partial<Service> }> = [
  { key: 'standard', label: 'Стандарт', desc: '24% / % из профиля / остаток', patch: { masterPayType: '', masterPayValue: 0, piggyPayType: '', piggyPayValue: 0, piggyTarget: '', ownerPayType: '', ownerPayValue: 0, ownerSplitEnabled: true, splitOrder: [] } },
  { key: 'no-piggy', label: 'Без копилки', desc: 'всё мимо копилки', patch: { piggyPayType: 'none', piggyPayValue: 0 } },
  { key: 'piggy-percent', label: 'Копилка 10%', desc: '% от базы', patch: { piggyPayType: 'percent', piggyPayValue: 10 } },
  { key: 'piggy-fixed', label: 'Копилка фикс', desc: '1000 ₽', patch: { piggyPayType: 'fixed', piggyPayValue: 1000 } },
  { key: 'piggy-rest', label: 'Всё в копилку', desc: 'весь остаток', patch: { piggyPayType: 'rest', piggyPayValue: 0 } },
  { key: 'master-pool', label: 'Котёл мастеров 30%', desc: 'общий процент', patch: { masterPayType: 'percent', masterPayValue: 30 } },
  { key: 'master-fixed', label: 'Котёл мастеров фикс', desc: '2000 ₽ на всех', patch: { masterPayType: 'fixed', masterPayValue: 2000 } },
  { key: 'piggy-general', label: 'Копилка → общая', desc: 'редирект вклада', patch: { piggyTarget: 'general' } },
  { key: 'piggy-first', label: 'Копилка до мастеров', desc: 'конвейер', patch: { splitOrder: ['materials', 'piggy', 'master', 'owners'] } },
  { key: 'owners-percent', label: 'Владельцам 50% остатка', desc: 'остальное — в копилку', patch: { ownerSplitEnabled: true, ownerPayType: 'percent', ownerPayValue: 50, piggyPayType: 'rest', piggyPayValue: 0, splitOrder: ['materials', 'master', 'owners', 'piggy'] } },
  { key: 'no-owners', label: 'Без долей владельцам', desc: 'остаток — в копилку', patch: { ownerSplitEnabled: false, piggyPayType: 'rest', piggyPayValue: 0 } },
];

function serviceMoneySummary(service: MoneyServiceDraft) {
  const piggyTargetLabel = service.piggyTarget === 'wash' ? ' → мойка'
    : service.piggyTarget === 'detailing' ? ' → детейлинг'
      : service.piggyTarget === 'general' ? ' → общая'
        : '';
  const master = service.masterPayType === 'fixed'
    ? `мастер: фикс ${service.masterPayValue ?? 0} ₽`
    : service.masterPayType === 'percent'
      ? `мастер: ${service.masterPayValue ?? 0}%`
      : 'мастер: % из профиля';
  const piggy = service.piggyPayType === 'fixed'
    ? `копилка: ${service.piggyPayValue ?? 0} ₽${piggyTargetLabel}`
    : service.piggyPayType === 'percent'
      ? `копилка: ${service.piggyPayValue ?? 0}%${piggyTargetLabel}`
      : service.piggyPayType === 'rest'
        ? `копилка: весь остаток${piggyTargetLabel}`
        : service.piggyPayType === 'none'
          ? 'копилка: нет'
          : (defaultPiggyGroup(service) === 'general' || defaultPiggyGroup(service) === ''
            ? `копилка: нет (стандарт 24% только для мойки/детейлинга)${piggyTargetLabel}`
            : `копилка: стандартные 24%${piggyTargetLabel}`);
  const owners = service.ownerSplitEnabled === false
    ? 'владельцы: нет'
    : service.ownerPayType === 'percent'
      ? `владельцы: ${service.ownerPayValue ?? 0}% остатка`
      : 'владельцы: остаток';
  return [master, piggy, owners];
}

function previewServiceSplit(
  service: MoneyServiceDraft & { materialConsumption?: number | null },
  samplePrice: number,
  samplePercent: number,
) {
  const materials = Math.max(0, service.materialConsumption ?? 0);
  const net = Math.max(0, samplePrice - materials);
  const order = (service.splitOrder ?? []).filter(s => ['materials', 'master', 'piggy', 'owners'].includes(s));
  const pipeline = order.length > 0 && order.join(',') !== 'materials,master,piggy,owners';
  const piggyType = service.piggyPayType || '';
  let master = 0;
  let masterLabel: string;
  let piggy = 0;
  let piggyLabel: string;
  let owners = 0;
  let ownersLabel: string;
  const computeMaster = (base: number) => {
    // Как бэкенд: котёл мастеров не больше базы.
    const cap = Math.max(0, base);
    if (service.masterPayType === 'fixed') {
      return { total: Math.min(Math.max(0, service.masterPayValue ?? 0), cap), label: 'фикс' };
    }
    if (service.masterPayType === 'percent') {
      return { total: Math.min(Math.round(base * (service.masterPayValue ?? 0) / 100), cap), label: `${service.masterPayValue ?? 0}%` };
    }
    return { total: Math.round(base * samplePercent / 100), label: `${samplePercent}% (из профиля)` };
  };
  const computePiggy = (base: number) => {
    if (piggyType === 'fixed') return { total: Math.min(service.piggyPayValue ?? 0, Math.max(0, base)), label: 'фикс' };
    if (piggyType === 'percent') return { total: Math.round(base * (service.piggyPayValue ?? 0) / 100), label: `${service.piggyPayValue ?? 0}%` };
    if (piggyType === 'rest') return { total: base, label: 'весь остаток' };
    if (piggyType === 'none') return { total: 0, label: 'нет' };
    const grp = defaultPiggyGroup(service);
    // У стандартного детейлинга перестановка шагов меняет доступный остаток,
    // но не базу 24%. Направление вклада не меняет группу самой услуги.
    if (grp === 'detailing') return { total: Math.round(net * 24 / 100), label: '24% от базы до выплаты мастеру' };
    if (grp === 'wash') return { total: Math.round(base * 24 / 100), label: '24%' };
    return { total: 0, label: 'нет (general без %)' };
  };
  if (!pipeline) {
    const m = computeMaster(net);
    master = m.total; masterLabel = m.label;
    const p = piggyType === 'rest'
      ? { total: Math.max(0, net - master), label: 'весь остаток' }
      : computePiggy(net);
    // Кламп как в бэкенде: мастер + копилка не превышают базу (кроме rest — уже остаток).
    piggy = piggyType === 'rest' ? p.total : Math.max(0, Math.min(p.total, Math.max(0, net - master))); piggyLabel = p.label;
    const afterMasterPiggy = Math.max(0, net - master - piggy);
    if (service.ownerSplitEnabled !== false && afterMasterPiggy > 0) {
      if (service.ownerPayType === 'percent') {
        owners = Math.round(afterMasterPiggy * (service.ownerPayValue ?? 0) / 100);
        ownersLabel = `${service.ownerPayValue ?? 0}% остатка`;
      } else {
        owners = afterMasterPiggy;
        ownersLabel = 'остаток';
      }
    } else {
      owners = 0;
      ownersLabel = service.ownerSplitEnabled === false ? 'выключено' : '0';
    }
  } else {
    let pool = samplePrice;
    order.forEach((step) => {
      if (step === 'materials') {
        pool = Math.max(0, pool - materials);
      } else if (step === 'master') {
        const m = computeMaster(pool);
        master = m.total; masterLabel = m.label;
        pool = Math.max(0, pool - master);
      } else if (step === 'piggy') {
        const p = computePiggy(pool);
        piggy = Math.min(p.total, pool); piggyLabel = p.label;
        pool = Math.max(0, pool - piggy);
      } else if (step === 'owners') {
        // Владельцы без % = весь текущий остаток в любой позиции (как бэкенд).
        const claimed = service.ownerPayType === 'percent'
          ? Math.round(pool * (service.ownerPayValue ?? 0) / 100)
          : pool;
        if (service.ownerSplitEnabled !== false && claimed > 0) {
          owners = Math.min(claimed, pool);
          ownersLabel = service.ownerPayType === 'percent'
            ? `${service.ownerPayValue ?? 0}% остатка`
            : 'остаток';
        } else {
          owners = 0;
          ownersLabel = service.ownerSplitEnabled === false ? 'выключено' : '0';
        }
        pool = Math.max(0, pool - owners);
      }
    });
  }
  return { materials, net, master, masterLabel, piggy, piggyLabel, owners, ownersLabel };
}

/** Режим поиска клиентов OWNER-кодом больше не используется (поиск живёт в OwnerClientsScreen). */
type OwnerClientSearchMode = 'phone' | 'name' | 'plate';

/** Подключённый Google-календарь человека (мультиподключение). */
interface GoogleConnectionInfo { id: string; name: string; email: string; createdAt: string }


function numberFromInput(value: string) {
  return value === '' ? 0 : Number(value);
}

// Десятичный ввод в русской локали: запятая как разделитель («1234,56»)
function parseDecimalInput(value: string) {
  const normalized = String(value).trim().replace(/\s/g, '').replace(',', '.');
  const parsed = Number(normalized);
  return Number.isFinite(parsed) ? parsed : NaN;
}

function isValidAmountInput(value: string) {
  const n = parseDecimalInput(value);
  return Number.isFinite(n) && n > 0;
}

function toISODate(value: string) {
  const parsed = parseFlexibleDate(value);
  if (!parsed) return '';
  const y = parsed.getFullYear();
  const m = String(parsed.getMonth() + 1).padStart(2, '0');
  const d = String(parsed.getDate()).padStart(2, '0');
  return `${y}-${m}-${d}`;
}

const TIME_SLOTS = Array.from({ length: 48 }, (_, i) => {
  const h = String(Math.floor(i / 2)).padStart(2, '0');
  const m = String((i % 2) * 30).padStart(2, '0');
  return `${h}:${m}`;
});

type PercentValue = number | '';


type OwnerPayoutSettings = { weights: Array<{ ownerId: string; weight: number }> };

function OwnerPayoutSection({ owners, glass, inputCls, sub, primary, controls, children, highlightId }: {
  owners: OwnerProfitSummary[];
  glass: string; inputCls: string; sub: string; primary: string;
  controls: React.ReactNode;
  children: (owner: OwnerProfitSummary) => React.ReactNode;
  highlightId?: string;
}) {
  const { data, error, loading, reload } = useFinanceQuery<OwnerPayoutSettings>('/api/settings/owner/payout');
  const [saved, setSaved] = useState<OwnerPayoutSettings | null>(null);
  const [draft, setDraft] = useState<Record<string, string> | null>(null);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState('');
  const [expanded, setExpanded] = useState<boolean | null>(null);
  const confirmed = saved ?? data;
  // Карточки зависят только от подтверждённых весов. Черновик меняет лишь предпросмотр.
  const selected = new Set(confirmed?.weights.filter(w => w.weight > 0).map(w => w.ownerId));
  const recipients = owners.filter(o => !selected.size || selected.has(o.ownerId));
  const others = owners.filter(o => selected.size && !selected.has(o.ownerId));
  const showOthers = expanded ?? others.some(o => o.ownerId === highlightId);
  const weights = draft ?? Object.fromEntries((confirmed?.weights ?? []).map(w => [w.ownerId, String(w.weight)]));
  useEffect(() => {
    if (highlightId && !loading && owners.length) {
      document.getElementById(`archive-hl-owner-${highlightId}`)?.scrollIntoView({ block: 'center' });
    }
  }, [highlightId, loading, owners]);
  const total = owners.reduce((s, o) => s + Math.max(0, Number(weights[o.ownerId]) || 0), 0);
  const save = async () => {
    setSaving(true);
    setMsg('');
    try {
      const body = {
        weights: owners
          .map(o => ({ ownerId: o.ownerId, weight: Number(weights[o.ownerId]) || 0 }))
          .filter(w => w.weight > 0),
      };
      const result = await apiRequest<OwnerPayoutSettings>('/api/settings/owner/payout', { method: 'PUT', body });
      setSaved(result);
      setDraft(null);
      setExpanded(null);
      setMsg(result.weights.length > 0 ? 'Веса сохранены' : 'Веса сброшены. Новые доли делятся поровну.');
    } catch {
      setMsg('Не сохранилось — проверьте соединение');
    } finally {
      setSaving(false);
    }
  };
  return (
    <>
    <div className={`${glass} rounded-2xl p-4 mb-3`}>
      <div className="font-semibold text-sm mb-1">Делёж долей владельцев</div>
      <div className={`text-xs ${sub} mb-3`}>
        Новые доли распределяются пропорционально положительным весам.
        Если все веса пустые или нулевые, доли делятся поровну. Старые начисления сохраняются.
      </div>
      {loading && <div className={`text-xs ${sub} py-2 text-center`}>Загрузка весов...</div>}
      {error && <div role="alert" className="text-sm">
        Веса не загружены. Показаны все владельцы.
        <button type="button" className="block underline mt-2" onClick={reload}>Повторить загрузку весов</button>
      </div>}
      {confirmed && owners.length === 0 && (
        <div className={`text-xs ${sub}`}>Нет владельцев в ведомости за период — веса появятся здесь.</div>
      )}
      {confirmed && owners.map(o => {
        const w = Math.max(0, Number(weights[o.ownerId]) || 0);
        const share = total > 0 ? Math.round((w / total) * 100) : null;
        return (
          <div key={o.ownerId} className="flex items-center gap-2 mb-2">
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium truncate">{o.ownerName || 'Владелец'}</div>
              <div className={`text-[11px] ${sub}`}>{share === null ? 'Поровну' : `${share}% доли`}</div>
            </div>
            <div className="w-24 shrink-0">
              <input
                type="number" inputMode="decimal" min={0}
                placeholder="0"
                aria-label={`Вес доли: ${o.ownerName || 'Владелец'}`}
                disabled={saving}
                value={weights[o.ownerId] ?? ''}
                onChange={e => {
                  setMsg('');
                  setDraft({ ...weights, [o.ownerId]: e.target.value });
                }}
                className={`${inputCls} text-right rounded-xl text-sm`}
              />
            </div>
          </div>
        );
      })}
      {confirmed && owners.length > 0 && (
        <button onClick={() => void save()} disabled={saving}
          className="w-full py-2.5 rounded-xl text-sm font-semibold text-white disabled:opacity-50"
          style={{ background: primary }}>
          {saving ? 'Сохранение...' : 'Сохранить веса'}
        </button>
      )}
      {msg && <div className={`text-xs mt-2 ${sub}`}>{msg}</div>}
    </div>
    {controls}
    {!loading && recipients.map(children)}
    {!loading && others.length > 0 && (
      <>
        <button type="button" aria-expanded={showOthers} onClick={() => setExpanded(!showOthers)}
          className={`flex items-center gap-2 text-sm font-medium mb-3 ${sub}`}>
          <ChevronRight size={14} className={showOthers ? 'rotate-90' : ''} />
          Другие владельцы ({others.length})
        </button>
        {showOthers && others.map(children)}
      </>
    )}
    </>
  );
}


export function OwnerApp() {
  const {
    session,
    isDark,
    bookings,
    bookingHistoryFrom,
    schedule,
    clients,
    expenses,
    addExpense,
    incomes,
    addIncome,
    updateExpense,
    updateIncome,
    stockItems,
    stockCategories,
    notifications,
    markAllNotificationsRead,
    markNotificationRead,
    sendWorkerBroadcast,
    addBooking,
    updateBooking: rawUpdateBooking,
    addBookingAdditionalService,
    updateBookingAdditionalService,
    removeBookingAdditionalService,
    addClient,
    deleteClient,
    addNotification,    penalties,
    addPenalty,
    revokePenalty,
    revokeAllPenalties,
    workers,
    services: liveServices,
    boxes: liveBoxes,
    settings,
    saveOwnerCompany,
    saveSchedule,
    saveBoxes,
    saveServices,
    saveWorkerSettings,
    createPayrollEntry,
    saveOwnerNotificationSettings,
    saveOwnerIntegrations,
    saveOwnerSecurity,
    saveContent,
    content,
    updateClientCard,
    changePassword,
    requestOwnerDatabaseReset,
    approveOwnerDatabaseReset,
    executeOwnerDatabaseReset,
    hireWorker,
    fireWorker,
    resetWorkerPassword,
    staffProfile,
    switchRole,
    setOwnerMasterRole,
    refreshBootstrap,
    downloadOwnerExport,
      sendOwnerExportToTelegram,
      sendOwnerSummaryReport,
      dispatchOwnerReminders,
      remindAdminAboutInactiveClients,
      listAdminShiftInspections,
      listShiftChecklists,
      openShiftForMasters,
      todayLabel,
      tomorrowLabel,
  } = useApp();
  // Любая отмена / «не приехал» сначала спрашивает причину.
  const { updateBooking, askCancelReason, cancelReasonDialog } = useCancelGuardedUpdate(bookings, rawUpdateBooking);
  const isAccountant = session?.role === 'accountant';
  const modalMaxHeight = useVisualViewport();
  const financeRoleTitle = isAccountant ? 'Бухгалтер' : 'Владелец';
  const financeNotificationRole = isAccountant ? 'accountant' : 'owner';

  const [page, setPage] = useState<OwnerPage>('dashboard');
  const [settingsSection, setSettingsSection] = useState<SettingsSection>(null);
  const [showNotifications, setShowNotifications] = useState(false);
  const [broadcastText, setBroadcastText] = useState('');
  const [broadcastSending, setBroadcastSending] = useState(false);
  const [broadcastError, setBroadcastError] = useState<string | null>(null);
  const [broadcastMode, setBroadcastMode] = useState<'all' | 'selected'>('all');
  const [selectedMasterIds, setSelectedMasterIds] = useState<string[]>([]);
  const [showAddExpense, setShowAddExpense] = useState(false);
  const [showFinancePanel, setShowFinancePanel] = useState(false);
  const [showAddIncome, setShowAddIncome] = useState(false);
  const [showCreateBooking, setShowCreateBooking] = useState(false);
  const [showClientSearch, setShowClientSearch] = useState(false);
  const [showCreateClient, setShowCreateClient] = useState(false);
  const [selectedBooking, setSelectedBooking] = useState<Booking | null>(null);
  const [showBookingDetail, setShowBookingDetail] = useState(false);
  // Движение денег в карточке записи (видно и из копилки при клике на операцию).
  const [piggyBookingSplit, setPiggyBookingSplit] = useState<MoneySplitDetail | null>(null);
  const [piggyBookingSplitLoading, setPiggyBookingSplitLoading] = useState(false);
  const [showStatusList, setShowStatusList] = useState<BookingStatus | null>(null);
  const [kpiSelection, setKpiModal] = useState<KpiModalData | { kind: 'revenue'; date: string } | null>(null);
  const [kpiBookingQuery, setKpiBookingQuery] = useState('');
  useEffect(() => { if (!kpiSelection) setKpiBookingQuery(''); }, [kpiSelection]);
  const [expenseAdded, setExpenseAdded] = useState(false);
  const [exportSuccess, setExportSuccess] = useState<{ title: string; subtitle: string } | null>(null);
  const [exportingKind, setExportingKind] = useState<OwnerExportKind | null>(null);
  const [sendingSummaryReport, setSendingSummaryReport] = useState<string | null>(null);
  const [bottomToast, setBottomToast] = useState<string | null>(null);
  const [settingsSaved, setSettingsSaved] = useState(false);
  const [securitySaved, setSecuritySaved] = useState(false);
  const [securityError, setSecurityError] = useState<string | null>(null);
  const [resetPassword, setResetPassword] = useState('');
  const [resetCreatorCode, setResetCreatorCode] = useState('');
  const [resetConfirmationPhrase, setResetConfirmationPhrase] = useState('');
  const [resetRequestId, setResetRequestId] = useState<string | null>(null);
  const [resetPreview, setResetPreview] = useState<OwnerDatabaseResetPreview | null>(null);
  const [resetWarnings, setResetWarnings] = useState<string[]>([]);
  const [resetRequiredPhrase, setResetRequiredPhrase] = useState('');
  const [resetCodeExpiresAt, setResetCodeExpiresAt] = useState<Date | null>(null);
  const [resetFinalizeAfter, setResetFinalizeAfter] = useState<Date | null>(null);
  const [resetCountdown, setResetCountdown] = useState(0);
  const [resetStage, setResetStage] = useState<'idle' | 'code' | 'armed'>('idle');
  const [resetLoadingStep, setResetLoadingStep] = useState<'start' | 'approve' | 'execute' | null>(null);
  const [resetError, setResetError] = useState<string | null>(null);
  const [resetInfo, setResetInfo] = useState<string | null>(null);

  const [piggyTxExpanded, setPiggyTxExpanded] = useState(false);
  const [piggyTab, setPiggyTab] = useState<'all' | 'wash' | 'detailing' | 'general'>('all');
  const [piggyDateFrom, setPiggyDateFrom] = useState('');
  const [piggyDateTo, setPiggyDateTo] = useState('');
  const [walletDateFrom, setWalletDateFrom] = useState('');
  const [walletDateTo, setWalletDateTo] = useState('');
  const [showPiggyWithdraw, setShowPiggyWithdraw] = useState(false);
  const [showPiggyAdjust, setShowPiggyAdjust] = useState(false);
  // Внести деньги в копилку (ручное пополнение мойки/детейлинга): не корректировка,
  // а отдельная операция в истории — с примечанием и датой внесения.
  const [showPiggyDeposit, setShowPiggyDeposit] = useState(false);
  const [piggyDepositForm, setPiggyDepositForm] = useState<{ target: 'wash' | 'detailing'; amount: string; purpose: string; date: string }>({ target: 'detailing', amount: '', purpose: '', date: todayLabel });
  const [piggyDepositSubmitting, setPiggyDepositSubmitting] = useState(false);
  const [piggyAdjustResourceGroup, setPiggyAdjustResourceGroup] = useState<'wash' | 'detailing' | 'general'>('wash');
  const [piggyAdjustSnapshot, setPiggyAdjustSnapshot] = useState<{ balance: number } | { error: string } | null>(null);
  const [piggyAdjustForm, setPiggyAdjustForm] = useState<{ newBalance: string | null; date: string }>({ newBalance: null, date: todayLabel });
  const piggyAdjustDateValid = /^\d{2}\.\d{2}\.\d{4}$/.test(piggyAdjustForm.date) && parseFlexibleDate(piggyAdjustForm.date) !== null;
  const piggyAdjustBalance = piggyAdjustSnapshot && 'balance' in piggyAdjustSnapshot ? piggyAdjustSnapshot.balance : null;
  const piggyAdjustBalanceLabel = piggyAdjustBalance?.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const piggyAdjustNewBalance = piggyAdjustForm.newBalance ?? piggyAdjustBalance?.toString() ?? '';
  const piggyAdjustPurpose = piggyAdjustBalanceLabel === undefined
    ? ''
    : `Коррекция суммы на ${piggyAdjustForm.date.slice(0, 5)}. Была в копилке ${piggyAdjustBalanceLabel} ₽`;
  const [showArchivesModal, setShowArchivesModal] = useState(false);
  const [selectedArchive, setSelectedArchive] = useState<WeeklyArchiveInfo | null>(null);

  // Current week bounds (Saturday - Friday) for weekly KPI filtering
  const now = new Date();
  const dayOfWeek = now.getDay();
  const diffToSaturday = (dayOfWeek + 1) % 7;
  const weekSaturday = new Date(now);
  weekSaturday.setDate(now.getDate() - diffToSaturday);
  weekSaturday.setHours(0, 0, 0, 0);
  const weekFriday = new Date(weekSaturday);
  weekFriday.setDate(weekSaturday.getDate() + 6);
  weekFriday.setHours(23, 59, 59, 999);
  const weekStart = weekSaturday.getTime();
  const weekEnd = weekFriday.getTime();
  const reportDateFrom = formatDate(weekSaturday);
  const reportDateTo = formatDate(weekFriday);

  // Export wizard state
  const [showExportModal, setShowExportModal] = useState(false);
  const [exportModalKind, setExportModalKind] = useState<'report' | 'pdf' | 'piggy-bank'>('report');
  const [exportModalStep, setExportModalStep] = useState<'segment' | 'period' | 'date'>('segment');
  const [exportModalSegment, setExportModalSegment] = useState<'all' | 'wash' | 'detailing' | 'general'>('all');
  const [exportModalPeriod, setExportModalPeriod] = useState<'daily' | 'weekly' | 'monthly' | 'custom'>('daily');
  const [exportModalDateFrom, setExportModalDateFrom] = useState('');
  const [exportModalDateTo, setExportModalDateTo] = useState('');

  // Ключ идемпотентности (объявлен до первого использования — иначе TDZ
  // "Cannot access ... before initialization" на первом рендере OwnerApp).
  const newPayRequestId = () => (crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`);
  // Единая форма «Снять на расходы»: piggy — из копилки (без ЗП),
  // own — покупка за свои деньги с возвратом из копилки.
  const [piggyWithdrawSource, setPiggyWithdrawSource] = useState<'piggy' | 'own'>('piggy');
  const [piggyWithdrawCategory, setPiggyWithdrawCategory] = useState('');
  const [piggyWithdrawForm, setPiggyWithdrawForm] = useState<{ target: 'detailing' | 'wash' | 'general'; name: string; amount: string; purpose: string; date: string; spentById: string; spentByName: string }>({ target: 'detailing', name: '', amount: '', purpose: '', date: todayLabel, spentById: '', spentByName: '' });
  // Защита от дабл-клика при плохом интернете: кнопка дизейблится на время
  // запроса + идемпотентный ключ (бэкенд вернёт первую операцию при повторе).
  const [piggyWithdrawSubmitting, setPiggyWithdrawSubmitting] = useState(false);
  const piggyWithdrawRequestIdRef = useRef(newPayRequestId());
  const [piggyAdjustSubmitting, setPiggyAdjustSubmitting] = useState(false);
  const piggyAdjustRequestIdRef = useRef(newPayRequestId());
  const piggyDepositRequestIdRef = useRef(newPayRequestId());
  const [pendingPiggyDelete, setPendingPiggyDelete] = useState<{ id: string; label: string } | null>(null);
  const [piggyDeleting, setPiggyDeleting] = useState(false);

  // Wallet state
  const [budgetSaving, setBudgetSaving] = useState(false);
  const expenseRequestId = useRef(newPayRequestId());
  const incomeRequestId = useRef(newPayRequestId());

  const [expenseForm, setExpenseForm] = useState({ title: '', amount: '', category: EXPENSE_CATEGORIES[0], resourceGroup: '' as '' | 'wash' | 'detailing' | 'general', note: '', date: todayLabel });
  const [incomeForm, setIncomeForm] = useState({ amount: '', source: '', note: '', date: todayLabel, resourceGroup: '' as '' | 'wash' | 'detailing' | 'general' });
  const [bookingForm, setBookingForm] = useState({
    clientId: '',
    clientName: '',
    clientPhone: '',
    noteEdit: undefined as BookingNoteEdit | undefined,
    car: '',
    plate: '',
    plateType: 'russian' as PlateType,
    service: liveServices[0]?.id || '',
    date: todayLabel,
    time: '10:00',
    box: liveBoxes[0]?.name || 'Бокс 1',
    status: 'admin_review' as BookingStatus,
    paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
    paymentSettled: false,
    price: 0,
    duration: 30,
    referralSource: undefined as string | undefined,
    isRepeatVisit: false,
    isOutsource: false,
    outsourceAmount: 0,
    outsourcerId: '',
  });
  const [notifyBookingWorkers, setNotifyBookingWorkers] = useState(true);
  const [bookingWorkers, setBookingWorkers] = useState<{ id: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[]>([]);
  const [createClientSaving, setCreateClientSaving] = useState(false);
  const [createClientErrors, setCreateClientErrors] = useState<{ name?: string; phone?: string; car?: string; plate?: string; general?: string }>({});
  const [createClientForm, setCreateClientForm] = useState({ name: '', phone: '', car: '', plate: '', plateType: 'russian' as PlateType, notes: '', referralSource: '' });
  const [selectedSalaryWorkerId, setSelectedSalaryWorkerId] = useState<string | null>(null);
  const [salaryWorkerSearch, setSalaryWorkerSearch] = useState('');
  const [salarySegment, setSalarySegment] = useState<'all' | 'wash' | 'detailing'>('all');
  const [salaryBookingQuery, setSalaryBookingQuery] = useState('');
  const [salaryBookingDetail, setSalaryBookingDetail] = useState<SalaryBookingItem | null>(null);
  /** Кликабельные плитки сводки в salary-detail: какая расшифровка открыта. */
  const [salaryBreakdown, setSalaryBreakdown] = useState<'earned' | 'paid' | 'balance' | null>(null);
  const [salaryPayAmount, setSalaryPayAmount] = useState('');
  const [salaryPayNote, setSalaryPayNote] = useState('');
  // Ключ идемпотентности: генерируется один раз на форму выплаты, меняется
  // после успешной выплаты. Повторный клик/ретрай отправит тот же ключ —
  // бэкенд вернёт результат первой выплаты вместо создания дубликата.
  // (сам хелпер newPayRequestId объявлен выше, перед piggy-формой).
  const [salaryPayRequestId, setSalaryPayRequestId] = useState(newPayRequestId);
  const bonusRequestId = useRef(newPayRequestId());
  const fineRequestId = useRef(newPayRequestId());
  const deductionRequestId = useRef(newPayRequestId());
  const repayRequestId = useRef(newPayRequestId());
  // Идемпотентность выплаты владельцу: ключ меняется после успешной выплаты.
  const [ownerPayRequestId, setOwnerPayRequestId] = useState(newPayRequestId);
  const [salaryPaying, setSalaryPaying] = useState(false);
  const [editingOverrideLinkId, setEditingOverrideLinkId] = useState<number | null>(null);
  const [editingOverrideValue, setEditingOverrideValue] = useState('');
  const [bonusAmount, setBonusAmount] = useState('');
  const [bonusNote, setBonusNote] = useState('');
  const [fineAmount, setFineAmount] = useState('');
  const [fineNote, setFineNote] = useState('');
  const [writeOffAmount, setWriteOffAmount] = useState('');
  const [writeOffNote, setWriteOffNote] = useState('');
  const [editingEntryId, setEditingEntryId] = useState<string | null>(null);
  const [editAmount, setEditAmount] = useState('');
  const [editNote, setEditNote] = useState('');
  const [salaryHistoryFilter, setSalaryHistoryFilter] = useState<'all' | 'payout'>('all');
  const salaryBookingsRef = useRef<HTMLDivElement | null>(null);
  const salaryPayoutRef = useRef<HTMLDivElement | null>(null);
  const salaryHistoryRef = useRef<HTMLDivElement | null>(null);
  /** Карандаш итога: закрыть расшифровку, промотать к нужной форме, подсветить и поставить фокус в сумму. */
  const flashSalaryForm = (id: string) => {
    setSalaryBreakdown(null);
    requestAnimationFrame(() => {
      const el = document.getElementById(id);
      if (!el) return;
      el.scrollIntoView({ behavior: 'smooth', block: 'center' });
      const input = el.querySelector('input');
      if (input) setTimeout(() => (input as HTMLInputElement).focus({ preventScroll: true }), 400);
      el.style.transition = 'box-shadow 0.3s';
      el.style.boxShadow = '0 0 0 2px var(--primary-600)';
      setTimeout(() => { el.style.boxShadow = ''; }, 1800);
    });
  };
  const [payrollPeriod, setPayrollPeriod] = useState<'day' | 'week' | 'month' | 'all' | 'custom'>('month');
  const [payrollDateFrom, setPayrollDateFrom] = useState('');
  const [payrollDateTo, setPayrollDateTo] = useState('');
  const outsourcersApi = useOutsourcers();
  const [outsourcersBackPage, setOutsourcersBackPage] = useState<OwnerPage>('payroll');
  const [ownerSalaryPeriod, setOwnerSalaryPeriod] = useState<'day' | 'week' | 'month' | 'all' | 'custom'>('month');
  const [ownerSalaryDateFrom, setOwnerSalaryDateFrom] = useState('');
  const [ownerSalaryDateTo, setOwnerSalaryDateTo] = useState('');
  const [ownerPaying, setOwnerPaying] = useState(false);
  const payrollPath = (endpoint: string, segment?: string) =>
    financePath(endpoint, payrollDateFrom, payrollDateTo, payrollPeriod, segment);
  const { data: payrollData, loading: payrollLoading, error: payrollError, reload: loadPayrollData } =
    useFinanceQuery<Worker[]>(page === 'payroll' ? payrollPath('/api/admin/workers/payroll') : null);
  const { data: outsourcePayroll, error: outsourceError } = useFinanceQuery<OutsourcePayrollData>(
    page === 'payroll' ? payrollPath('/api/owner/outsource/payroll') : null,
  );
  const { data: ownerSalaryData, loading: ownerSalaryFetching, error: ownerSalaryError, reload: reloadOwnerSalary } =
    useFinanceQuery<OwnerSalaryData>(page === 'payroll' && !isAccountant
      ? financePath('/api/owner/owners/salary-detail', ownerSalaryDateFrom, ownerSalaryDateTo, ownerSalaryPeriod)
      : null);
  const ownerSalaryLoading = ownerSalaryFetching || ownerPaying;
  const { data: salaryDetail, loading: salaryFetching, error: salaryError, reload: refreshSalaryDetail } =
    useFinanceQuery<SalaryDetailResponse>(page === 'salary-detail' && selectedSalaryWorkerId
      ? payrollPath(`/api/owner/workers/${selectedSalaryWorkerId}/salary-detail`, salarySegment)
      : null);
  const salaryLoading = salaryFetching || salaryPaying;
  const visibleSalaryBookings = useMemo(() => searchBookings(salaryDetail?.bookings ?? [], salaryBookingQuery), [salaryDetail, salaryBookingQuery]);
  const [masterRoleLoading, setMasterRoleLoading] = useState<string | null>(null);
  const [ownerPayTarget, setOwnerPayTarget] = useState<string | null>(null);
  const [ownerPayAmount, setOwnerPayAmount] = useState('');
  const [ownerPayNote, setOwnerPayNote] = useState('');
  const [selectedShareDetail, setSelectedShareDetail] = useState<OwnerProfitShareItem | null>(null);
  const [expandedOwnerShares, setExpandedOwnerShares] = useState<Record<string, boolean>>({});
  const [repayAmounts, setRepayAmounts] = useState<Record<string, string>>({});
  const [repayDetailAmount, setRepayDetailAmount] = useState('');

  // Reset ALL booking-editing states on any page change so salary detail
  // always opens in view mode, no matter how the user navigated away.
  // Also close the booking detail sheet and its edit modes: they are rendered
  // globally (outside page blocks) and used to stay open across navigation,
  // looking like an auto-opened order edit in the salary menu (especially for 11.08).
  useEffect(() => {
    setEditingOverrideLinkId(null);
    setEditingOverrideValue('');
    setShowBookingDetail(false);
    setOwnerBookingEditMode(null);
    setOwnerBookingEditError(null);
    setShowOwnerAddService(false);
    setSelectedBooking(null);
    setOwnerEditAsvcId(null);
  }, [page]);

  // Bookings history state
  const [historyItems, setHistoryItems] = useState<BookingHistoryItem[]>([]);
  const [historyTotals, setHistoryTotals] = useState<BookingHistoryTotals | null>(null);
  const [historyLoading, setHistoryLoading] = useState(false);
  const [historyPeriod, setHistoryPeriod] = useState<'day' | 'week' | 'month' | 'all' | 'custom'>('month');
  const [historyDateFrom, setHistoryDateFrom] = useState('');
  const [historyDateTo, setHistoryDateTo] = useState('');
  const [historyStatusFilter, setHistoryStatusFilter] = useState('');
  const [historyQuery, setHistoryQuery] = useState('');
  const historyRequestId = useRef(0);
  const [selectedHistoryBookingId, setSelectedHistoryBookingId] = useState<string | null>(null);
  const [splitDetail, setSplitDetail] = useState<MoneySplitDetail | null>(null);
  const [splitLoading, setSplitLoading] = useState(false);
  const [splitSaving, setSplitSaving] = useState(false);
  const [splitWorkersDraft, setSplitWorkersDraft] = useState<MoneySplitWorkerItem[]>([]);
  const [splitMaterialsDraft, setSplitMaterialsDraft] = useState('');
  const [splitPiggyDraft, setSplitPiggyDraft] = useState('');
  const [splitOwnersDraft, setSplitOwnersDraft] = useState<ReturnType<typeof editableOwnerShares>>([]);

  // Archive state
  const [archiveBookingQuery, setArchiveBookingQuery] = useState('');
  const [calendarBookingQuery, setCalendarBookingQuery] = useState('');
  const [todayBookingQuery, setTodayBookingQuery] = useState('');
  const [archiveData, setArchiveData] = useState<ArchiveResponse | null>(null);
  const [archiveLoading, setArchiveLoading] = useState(false);
  const [archivePeriod, setArchivePeriod] = useState<'day' | 'week' | 'month' | 'year' | 'all' | 'custom'>('month');
  const [archiveDateFrom, setArchiveDateFrom] = useState('');
  const [archiveDateTo, setArchiveDateTo] = useState('');
  const [archiveTab, setArchiveTab] = useState<ArchiveTab>('bookings');
  const [archiveCalendarOpen, setArchiveCalendarOpen] = useState(false);
  const [archiveCalendarStep, setArchiveCalendarStep] = useState<'year' | 'month' | 'week'>('year');
  const [archiveCalendarYear, setArchiveCalendarYear] = useState(() => new Date().getFullYear());
  const [archiveCalendarMonth, setArchiveCalendarMonth] = useState(() => new Date().getMonth());
  const [archiveHighlight, setArchiveHighlight] = useState<ArchiveHighlight | null>(null);

  // Money flow state (движение денег)
  const [moneyFlowData, setMoneyFlowData] = useState<MoneyFlowResponse | null>(null);
  const [moneyFlowLoading, setMoneyFlowLoading] = useState(false);
  const [moneyFlowPeriod, setMoneyFlowPeriod] = useState<'day' | 'week' | 'month' | 'year' | 'all' | 'custom'>('month');
  const [moneyFlowDateFrom, setMoneyFlowDateFrom] = useState('');
  const [moneyFlowDateTo, setMoneyFlowDateTo] = useState('');
  const [moneyFlowFilter, setMoneyFlowFilter] = useState<'all' | 'in' | 'allocation' | 'out'>('all');
  const [expandedFlowIds, setExpandedFlowIds] = useState<Set<string>>(new Set());

  // Settings state
  const [company, setCompany] = useState(settings.ownerCompany);
  const [boxes, setBoxes] = useState(liveBoxes);
  const [services, setServicesState] = useState(liveServices);
  const [scheduleState, setScheduleState] = useState(schedule);
  const [employeeSettings, setEmployeeSettings] = useState<EmployeeSetting[]>(
    workers.map(worker => ({
      id: worker.id,
      role: worker.role === 'admin' || worker.role === 'accountant' ? worker.role : 'worker',
      name: worker.name,
      percent: worker.defaultPercent,
      salaryBase: worker.salaryBase,
      salaryPerShift: worker.salaryPerShift || 0,
      active: worker.active,
      telegramChatId: worker.telegramChatId,
    })),
  );
  const [notifSettings, setNotifSettings] = useState(settings.ownerNotificationSettings);
  const [integrations, setIntegrations] = useState(settings.ownerIntegrations);
  const [googleConnectLoading, setGoogleConnectLoading] = useState(false);
  const [googleConnectError, setGoogleConnectError] = useState<string | null>(null);
  const [googleSyncing, setGoogleSyncing] = useState(false);
  const [googleSyncResult, setGoogleSyncResult] = useState<GoogleSyncResult | null>(null);
  const [googleSyncError, setGoogleSyncError] = useState<string | null>(null);
  const [googleSetupOpen, setGoogleSetupOpen] = useState(false);
  const [googleSetupStatus, setGoogleSetupStatus] = useState<GoogleSetupStatus | null>(null);
  const [googleClientId, setGoogleClientId] = useState('');
  const [googleClientSecret, setGoogleClientSecret] = useState('');
  const [googleSavingKeys, setGoogleSavingKeys] = useState(false);
  const [googleCopiedUri, setGoogleCopiedUri] = useState(false);
  const [googleJsonFile, setGoogleJsonFile] = useState<string | null>(null);
  const [googleJsonError, setGoogleJsonError] = useState<string | null>(null);
  // Мультиподключение: календари нескольких людей.
  const [googleConnections, setGoogleConnections] = useState<GoogleConnectionInfo[]>([]);
  const [googleInviteOpen, setGoogleInviteOpen] = useState(false);
  const [googleInviteName, setGoogleInviteName] = useState('');
  const [googleInviteLink, setGoogleInviteLink] = useState('');
  const [googleInviteLoading, setGoogleInviteLoading] = useState(false);
  const [googleCopiedLink, setGoogleCopiedLink] = useState(false);
  const [showPass, setShowPass] = useState(false);
  const [password, setPassword] = useState({ current: '', new_: '', confirm: '' });
  const [twoFactor, setTwoFactor] = useState(settings.ownerSecurity.twoFactor);
  const [penaltyForm, setPenaltyForm] = useState({ workerId: workers[0]?.id || '', title: '', reason: '' });
  const [showComplaintsWorkerId, setShowComplaintsWorkerId] = useState<string | null>(null);
  const [newEmployee, setNewEmployee] = useState({
    role: 'worker' as 'admin' | 'worker' | 'accountant',
    name: '',
    login: '',
    password: '',
    percent: 0 as PercentValue,
    salaryBase: 0,
    phone: '',
    email: '',
    telegramChatId: '',
  });
  const [employeeActionLoading, setEmployeeActionLoading] = useState<null | { type: 'hire' | 'fire' | 'reset-password'; workerId?: string }>(null);
  const [resetPasswordTarget, setResetPasswordTarget] = useState<EmployeeSetting | null>(null);
  const [resetPasswordValue, setResetPasswordValue] = useState('');
  const [resetPasswordConfirm, setResetPasswordConfirm] = useState('');
  const [resetPasswordError, setResetPasswordError] = useState('');
  const [selectedCalendarDate, setSelectedCalendarDate] = useState(todayLabel);
  const [ownerCalendarMonth, setOwnerCalendarMonth] = useState(() => {
    const today = parseFlexibleDate(todayLabel) || new Date();
    return new Date(today.getFullYear(), today.getMonth(), 1);
  });
  const [ownerCalendarView, setOwnerCalendarView] = useState<'month' | 'day'>('month');
  const [clientSearch, setClientSearch] = useState('');
  const [settingsClientId, setSettingsClientId] = useState<string | null>(null);
  const [settingsClientSearchMode, setSettingsClientSearchMode] = useState<OwnerClientSearchMode>('phone');
  const [settingsClientSearchQuery, setSettingsClientSearchQuery] = useState('');
  const [servicesSearchQuery, setServicesSearchQuery] = useState('');
  const [showServiceSettings, setShowServiceSettings] = useState(false);
  const [editingServiceId, setEditingServiceId] = useState<string | null>(null);
  const [serviceEditDraft, setServiceEditDraft] = useState<{ id: string; name: string; category: string; price: number; duration: number; desc: string; sourceBookingId: string } | null>(null);
  const [serviceEditSearchQuery, setServiceEditSearchQuery] = useState('');
  const [showServiceMaterialPicker, setShowServiceMaterialPicker] = useState(false);
  const [serviceMaterialPickerCategory, setServiceMaterialPickerCategory] = useState<string | null>(null);
  const [serviceSettingsSaving, setServiceSettingsSaving] = useState(false);
  // O1: каноническое превью считает бэкенд (тот же _booking_money_split).
  // Локальный расчёт — мгновенный фолбэк, пока серверный не приехал.
  interface CanonicalSplitPreview {
    materialsCost: number; net: number; splitBase: number; masterTotal: number;
    piggyDeposit: number; ownersTotal: number; resourceGroup: string;
    piggyBank: string; hasCustom: boolean; totalPrice: number;
    asvcMaster: number; asvcOwnerExtra: number;
    asvcPiggy: Array<{ name: string; resourceGroup: string; amount: number }>;
    steps: Array<{ step: string; name: string; amount: number; poolAfter: number; bank: string }>;
  }
  type PreviewSlot = { key: string; data: CanonicalSplitPreview } | null;
  const [canonicalPreview, setCanonicalPreview] = useState<PreviewSlot>(null);
  const [simResult, setSimResult] = useState<PreviewSlot>(null);
  const previewDraftRef = useRef<{ key: string; body: unknown } | null>(null);
  const simDraftRef = useRef<{ key: string; body: unknown } | null>(null);
  // Симулятор «что если»: пусто = как в услуге.
  const [simPrice, setSimPrice] = useState('');
  const [simPercent, setSimPercent] = useState('');
  const [simCredit, setSimCredit] = useState(false);
  const [simComplaintPp, setSimComplaintPp] = useState('');
  const [simOutsource, setSimOutsource] = useState('');
  interface SimDopRow {
    key: string; serviceId: string; name: string; price: string;
    mode: 'add' | 'subtract'; payType: 'percent' | 'fixed'; percent: string;
    fixed: string; outsourceAmount: string;
  }
  const [simDops, setSimDops] = useState<SimDopRow[]>([]);
  const addSimDop = () => setSimDops(p => [...p, {
    key: `${Date.now()}-${p.length}`, serviceId: '', name: `Доп ${p.length + 1}`,
    price: '', mode: 'add', payType: 'percent', percent: '50', fixed: '',
    outsourceAmount: '',
  }]);
  const patchSimDop = (key: string, patch: Partial<SimDopRow>) =>
    setSimDops(p => p.map(r => (r.key === key ? { ...r, ...patch } : r)));
  const removeSimDop = (key: string) => setSimDops(p => p.filter(r => r.key !== key));
  useEffect(() => {
    const jobs: Array<{ key: string; body: unknown; cur: PreviewSlot; apply: (d: CanonicalSplitPreview) => void; live: () => { key: string; body: unknown } | null }> = [];
    const pd = previewDraftRef.current;
    if (pd && (!canonicalPreview || canonicalPreview.key !== pd.key)) {
      jobs.push({ key: pd.key, body: pd.body, cur: canonicalPreview, live: () => previewDraftRef.current,
        apply: d => { const cur = previewDraftRef.current; if (cur && cur.key === pd.key) setCanonicalPreview({ key: pd.key, data: d }); } });
    }
    const sd = simDraftRef.current;
    if (sd && (!simResult || simResult.key !== sd.key)) {
      jobs.push({ key: sd.key, body: sd.body, cur: simResult, live: () => simDraftRef.current,
        apply: d => { const cur = simDraftRef.current; if (cur && cur.key === sd.key) setSimResult({ key: sd.key, data: d }); } });
    }
    if (jobs.length === 0) return;
    const t = setTimeout(() => {
      jobs.forEach(j => {
        apiRequest<CanonicalSplitPreview>('/api/settings/services/split-preview', { method: 'POST', body: j.body })
          .then(d => j.apply(d))
          .catch(() => {});
      });
    }, 350);
    return () => clearTimeout(t);
  });
  const [editingSettingsClientCard, setEditingSettingsClientCard] = useState(false);
  const [clientCardDrafts, setClientCardDrafts] = useState<Record<string, { name: string; phone: string; car: string; plate: string; plateType: string; notes: string; debtBalance: string; adminRating: number; adminNote: string; referralSource: string }>>({});
  const [savingClientId, setSavingClientId] = useState<string | null>(null);
  const [clientHistoryQuery, setClientHistoryQuery] = useState<string>('');
  const [draftVehicles, setDraftVehicles] = useState<Record<string, Array<{ car: string; plate: string; plateType?: string; isMain?: boolean }>>>({});
  const [sendingReminders, setSendingReminders] = useState(false);
  const [sendingInactiveReminder, setSendingInactiveReminder] = useState(false);
  const [shiftChecklists, setShiftChecklists] = useState<ShiftChecklist[]>([]);
  const [adminShiftInspections, setAdminShiftInspections] = useState<AdminShiftInspection[]>([]);
  const [shiftOpenMasterIds, setShiftOpenMasterIds] = useState<string[]>([]);
  const [shiftBookingQuery, setShiftBookingQuery] = useState('');
  const [shiftOpenNote, setShiftOpenNote] = useState('');
  const [shiftOpenSubmitting, setShiftOpenSubmitting] = useState(false);
  const [shiftOpenError, setShiftOpenError] = useState<string | null>(null);
  const [shiftOpenSuccess, setShiftOpenSuccess] = useState(false);

  // Quick booking modal state (task 9.1)
  const [showOwnerNewBooking, setShowOwnerNewBooking] = useState(false);
  const [showOwnerClientSearch, setShowOwnerClientSearch] = useState(false);
  const [ownerNewBookingForm, setOwnerNewBookingForm] = useState({
    clientId: '',
    clientName: '',
    clientPhone: '',
    service: '',
    serviceId: '',
    date: '',
    time: '',
    box: '',
    price: 0,
    duration: 30,
    car: '',
    plate: '',
    plateType: 'russian' as PlateType,
    noteEdit: undefined as BookingNoteEdit | undefined,
    status: 'admin_review' as BookingStatus,
    paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
    paymentSettled: false,
      isOutsource: false,
      outsourceAmount: 0,
      outsourcerId: '',
      referralSource: undefined as string | undefined,
      isRepeatVisit: false,
    });
  const [ownerNewBookingWorkers, setOwnerNewBookingWorkers] = useState<{ id: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[]>([]);
  const [ownerNewBookingMaterials, setOwnerNewBookingMaterials] = useState<{ stockItemId?: string; name: string; qty: number | string; unit: string; unitPrice: number }[]>([]);
  const [showOwnerMaterialPicker, setShowOwnerMaterialPicker] = useState(false);
  const [ownerMaterialPickerCategory, setOwnerMaterialPickerCategory] = useState<string | null>(null);
  const [ownerNewBookingSaving, setOwnerNewBookingSaving] = useState(false);
  const [ownerNewBookingErrors, setOwnerNewBookingErrors] = useState<{ clientName?: string; clientPhone?: string; car?: string; plate?: string; date?: string; time?: string; general?: string }>({});
  const [ownerNewBookingSaveSuccess, setOwnerNewBookingSaveSuccess] = useState<'notify' | 'silent' | null>(null);

  // Owner booking detail edit state
  const [ownerBookingEditMode, setOwnerBookingEditMode] = useState<null | 'status' | 'price' | 'workers' | 'datetime' | 'full' | 'materials'>(null);
  const [ownerBookingEditStatus, setOwnerBookingEditStatus] = useState<BookingStatus>('confirmed');
  const [ownerBookingEditPrice, setOwnerBookingEditPrice] = useState('');
  const [ownerBookingEditDate, setOwnerBookingEditDate] = useState('');
  const [ownerBookingEditTime, setOwnerBookingEditTime] = useState('');
  const [ownerBookingEditWorkers, setOwnerBookingEditWorkers] = useState<{ id: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[]>([]);
  const [ownerBookingEditMaterials, setOwnerBookingEditMaterials] = useState<{ stockItemId?: string; name: string; qty: number | string; unit: string; unitPrice: number }[]>([]);
  const [showOwnerEditMaterialPicker, setShowOwnerEditMaterialPicker] = useState(false);
  const [ownerEditMaterialPickerCategory, setOwnerEditMaterialPickerCategory] = useState<string | null>(null);
  const [ownerBookingEditSaving, setOwnerBookingEditSaving] = useState(false);
  const [ownerBookingEditError, setOwnerBookingEditError] = useState<string | null>(null);
  const [ownerBookingEditFull, setOwnerBookingEditFull] = useState({
    status: 'confirmed' as BookingStatus,
    date: '',
    time: '',
    box: '',
    notes: '',
    car: '',
    plate: '',
    plateType: 'russian' as PlateType,
    clientName: '',
    clientPhone: '',
    paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
    paymentSettled: false,
    serviceId: '',
    price: 0,
    duration: 30,
    referralSource: '',
  });

  // Add additional service state
  const [showOwnerAddService, setShowOwnerAddService] = useState(false);
  const [ownerAddServiceDraft, setOwnerAddServiceDraft] = useState({ serviceId: '', price: 0, duration: 30, priceMode: 'add' as 'add' | 'subtract', isOutsource: false, outsourceAmount: 0, outsourcerId: '' });
  const [ownerAddServiceWorkers, setOwnerAddServiceWorkers] = useState<{ id: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[]>([]);
  const [ownerAddServiceSaving, setOwnerAddServiceSaving] = useState(false);
  const [ownerAddServiceError, setOwnerAddServiceError] = useState<string | null>(null);

  // Edit additional service state
  const [ownerEditAsvcId, setOwnerEditAsvcId] = useState<string | null>(null);
  const [ownerEditAsvcDraft, setOwnerEditAsvcDraft] = useState({ price: 0, duration: 30, priceMode: 'add' as 'add' | 'subtract', isOutsource: false, outsourceAmount: 0, outsourcerId: '' });
  const [ownerEditAsvcWorkers, setOwnerEditAsvcWorkers] = useState<{ id: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[]>([]);
  const [ownerEditAsvcSaving, setOwnerEditAsvcSaving] = useState(false);
  const [ownerEditAsvcError, setOwnerEditAsvcError] = useState<string | null>(null);

  // Edit expense state (tasks 5.1 - 5.3)
  const [editingExpense, setEditingExpense] = useState<Expense | null>(null);
  const [editExpenseForm, setEditExpenseForm] = useState({ title: '', amount: '', category: '', date: '', note: '', resourceGroup: '' as '' | 'wash' | 'detailing' | 'general' });

  // Edit income state (tasks 6.1 - 6.3)
  const [editingIncome, setEditingIncome] = useState<Income | null>(null);
  const [editIncomeForm, setEditIncomeForm] = useState({ amount: '', source: '', note: '', date: '', resourceGroup: '' as '' | 'wash' | 'detailing' | 'general' });
  const [editFinanceLoading, setEditFinanceLoading] = useState(false);
  const [editFinanceError, setEditFinanceError] = useState<string | null>(null);

  const clearOwnerResetFlow = () => {
    setResetPassword('');
    setResetCreatorCode('');
    setResetConfirmationPhrase('');
    setResetRequestId(null);
    setResetPreview(null);
    setResetWarnings([]);
    setResetRequiredPhrase('');
    setResetCodeExpiresAt(null);
    setResetFinalizeAfter(null);
    setResetCountdown(0);
    setResetStage('idle');
    setResetLoadingStep(null);
    setResetError(null);
    setResetInfo(null);
  };

  useEffect(() => setCompany(settings.ownerCompany), [settings.ownerCompany]);
  useEffect(() => setBoxes(liveBoxes), [liveBoxes]);
  useEffect(() => setServicesState(liveServices), [liveServices]);
  useEffect(() => setScheduleState(schedule), [schedule]);
  useEffect(() => {
    if (!bookingForm.service) return;
    const nextBoxes = ownerBookingBoxes(bookingForm.service, liveServices, liveBoxes);
    setBookingForm((current) => ({
      ...current,
      box: nextBoxes.find((box) => box.name === current.box)?.name || nextBoxes[0]?.name || current.box,
    }));
  }, [bookingForm.service, liveBoxes, liveServices]);

  useEffect(() => {
    setEmployeeSettings(
      workers.map(worker => ({
        id: worker.id,
        role: worker.role === 'admin' || worker.role === 'accountant' ? worker.role : 'worker',
        name: worker.name,
        percent: worker.defaultPercent,
        salaryBase: worker.salaryBase,
        salaryPerShift: worker.salaryPerShift || 0,
        active: worker.active,
        telegramChatId: worker.telegramChatId,
      })),
    );
    setPenaltyForm(current => ({
      ...current,
      workerId: workers.some((worker) => worker.id === current.workerId) ? current.workerId : workers[0]?.id || '',
    }));
  }, [workers]);
  useEffect(() => {
    if (!selectedSalaryWorkerId) setSalaryHistoryFilter('all');
    setEditingOverrideLinkId(null);
    setEditingOverrideValue('');
  }, [selectedSalaryWorkerId, payrollPeriod, salarySegment, payrollDateFrom, payrollDateTo]);
  useEffect(() => {
    setOwnerPayAmount('');
    setOwnerPayNote('');
    setOwnerPayTarget(null);
  }, [ownerSalaryPeriod, ownerSalaryDateFrom, ownerSalaryDateTo]);
  useEffect(() => setNotifSettings(settings.ownerNotificationSettings), [settings.ownerNotificationSettings]);
  useEffect(() => setIntegrations(settings.ownerIntegrations), [settings.ownerIntegrations]);
  useEffect(() => setTwoFactor(settings.ownerSecurity.twoFactor), [settings.ownerSecurity.twoFactor]);
  const handlePayOwnerSalary = async (ownerId: string) => {
    const amount = Number(ownerPayAmount.replace(',', '.'));
    if (ownerSalaryLoading || !Number.isFinite(amount) || amount < 0.01 || Number(amount.toFixed(2)) !== amount) {
      setBottomToast('Введите сумму выплаты с точностью до копейки');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    try {
      setOwnerPaying(true);
      await apiRequest<{ newBalance: number }>('/api/owner/owners/pay-salary', {
        method: 'POST',
        body: {
          ownerId,
          amount,
          period: ownerSalaryPeriod,
          ...(ownerSalaryPeriod === 'custom' ? { dateFrom: ownerSalaryDateFrom, dateTo: ownerSalaryDateTo } : {}),
          note: ownerPayNote.trim() || 'Выплата дохода владельцу',
          clientRequestId: ownerPayRequestId,
        },
      });
      setOwnerPayRequestId(newPayRequestId());
      setOwnerPayAmount('');
      setOwnerPayNote('');
      setOwnerPayTarget(null);
      setBottomToast(`Выплата ${amount.toLocaleString('ru')} ₽ владельцу проведена`);
      setTimeout(() => setBottomToast(null), 3000);
      reloadOwnerSalary();
      reloadBudgetAfterTransaction();
    } catch (e) {
      setBottomToast(e instanceof Error ? e.message : 'Ошибка выплаты');
      setTimeout(() => setBottomToast(null), 4000);
    } finally { setOwnerPaying(false); }
  };

  const handleToggleOwnerMasterRole = async (ownerId: string, ownerName: string, next: boolean) => {
    try {
      setMasterRoleLoading(ownerId);
      await setOwnerMasterRole(ownerId, next);
      await refreshBootstrap();
      reloadOwnerSalary();
      loadPayrollData();
      setBottomToast(next ? `${ownerName}: теперь работает как мастер` : `${ownerName}: роль мастера снята`);
      setTimeout(() => setBottomToast(null), 3000);
    } catch (e) {
      setBottomToast(e instanceof Error ? e.message : 'Не удалось переключить роль мастера');
      setTimeout(() => setBottomToast(null), 4000);
    } finally { setMasterRoleLoading(null); }
  };

  const piggyVisible = page === 'piggy-bank' || page === 'payroll' || page === 'salary-detail'
    || page === 'reports' || showFinancePanel || showArchivesModal
    || (page === 'settings' && (settingsSection === 'finance' || settingsSection === 'archive'));
  const piggyFrom = page === 'piggy-bank' ? piggyDateFrom : page === 'reports' ? reportDateFrom : '';
  const piggyTo = page === 'piggy-bank' ? piggyDateTo : page === 'reports' ? reportDateTo : '';
  const { data: piggyBank, loading: piggyBankLoading, error: piggyError, reload: loadPiggyBank } =
    useFinanceQuery<PiggyBankData>(piggyVisible ? financePath('/api/owner/piggy-bank', piggyFrom, piggyTo) : null);
  const piggyBankBalance = piggyBank?.balance ?? 0;
  const piggyBankTxs = useMemo(() => [
    ...(piggyBank?.transactions ?? []), ...(piggyBank?.budgetMovements ?? []),
  ].sort((a, b) => Date.parse(b.createdAt) - Date.parse(a.createdAt)), [piggyBank]);

  const walletOpen = page === 'wallet' || (page === 'settings' && settingsSection === 'wallet');
  const { data: walletData, loading: walletLoading, error: walletError, reload: loadWallet } =
    useFinanceQuery<WalletData>(walletOpen ? financePath('/api/owner/wallet', walletDateFrom, walletDateTo) : null);

  // Все три экрана используют текущие фильтры, включая переходы из архива.
  function reloadFinance() {
    loadPiggyBank();
    loadWallet();
    if (page === 'settings' && settingsSection === 'money-flow') void fetchMoneyFlow();
  }

  function reloadBudgetAfterTransaction() {
    reloadFinance();
    void refreshBootstrap().catch(error => {
      setBottomToast(`Операция проведена. Обновите сводку. ${error.message}`);
      setTimeout(() => setBottomToast(null), 5000);
    });
  }

  async function handlePiggyWithdraw() {
    const f = piggyWithdrawForm;
    if (!f.name || !f.amount) return;
    if (piggyWithdrawSubmitting) return;
    const amount = parseDecimalInput(f.amount);
    if (!Number.isFinite(amount) || amount <= 0) return;
    setPiggyWithdrawSubmitting(true);
    try {
      const body: Record<string, unknown> = {
        resourceGroup: f.target,
        source: piggyWithdrawSource,
        materialName: f.name,
        materialCost: amount,
        purpose: f.purpose,
        date: f.date,
        clientRequestId: piggyWithdrawRequestIdRef.current,
      };
      // Категория расхода бюджета (необязательно)
      if (piggyWithdrawCategory.trim()) {
        body.expenseCategory = piggyWithdrawCategory.trim();
      }
      // Покупатель для возврата долга или участник для истории списания.
      if (f.spentById && f.spentById !== '__custom') {
        body.spentById = f.spentById;
      } else if (f.spentByName.trim()) {
        body.spentByName = f.spentByName.trim();
      }
      await apiRequest('/api/owner/piggy-bank/withdraw', {
        method: 'POST',
        body,
      });
      setShowPiggyWithdraw(false);
      setPiggyWithdrawForm({ target: f.target, name: '', amount: '', purpose: '', date: todayLabel, spentById: '', spentByName: '' });
      setPiggyWithdrawCategory('');
      piggyWithdrawRequestIdRef.current = newPayRequestId();
      const buyerLabel = f.spentById && f.spentById !== '__custom'
        ? (workers.find(w => w.id === f.spentById)?.name || f.spentByName || '')
        : (f.spentByName.trim() || '');
      const segmentLabel = { wash: 'Мойка', detailing: 'Детейлинг', general: 'Общая' }[f.target];
      const toastMsg = piggyWithdrawSource === 'own'
        ? `Расход ${amount.toLocaleString('ru')} ₽ (${segmentLabel}) проведён${buyerLabel ? ` · к возврату: ${buyerLabel}` : ''}`
        : `Снято ${amount.toLocaleString('ru')} ₽ из копилки «${segmentLabel}»`;
      setBottomToast(toastMsg);
      setTimeout(() => setBottomToast(null), 3000);
      reloadBudgetAfterTransaction();
    } catch (e: unknown) {
      setBottomToast(e instanceof Error ? e.message : 'Ошибка');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setPiggyWithdrawSubmitting(false);
    }
  }

  const openPiggyWithdraw = () => {
    setPiggyWithdrawSource('piggy');
    setPiggyWithdrawForm(previous => ({
      ...previous, target: piggyTab === 'all' ? previous.target : piggyTab, date: todayLabel,
    }));
    setPiggyWithdrawCategory('');
    piggyWithdrawRequestIdRef.current = newPayRequestId();
    setShowPiggyWithdraw(true);
  };

  const handlePiggyBankExport = () => {
    // Экспорт копилки: выбор копилки и периода в модалке (как у отчётов).
    openExportModal('piggy-bank');
    // Если на экране копилки стоит фильтр по датам — подставляем его в «Свой график».
    if (piggyFrom || piggyTo) {
      setExportModalPeriod('custom');
      setExportModalDateFrom(piggyFrom);
      setExportModalDateTo(piggyTo);
    }
  };

  useEffect(() => {
    if (!showPiggyAdjust || !piggyAdjustDateValid) return;
    let active = true;
    const params = new URLSearchParams({ date_to: piggyAdjustForm.date });
    void apiRequest<PiggyBankData>(`/api/owner/piggy-bank?${params}`).then(data => {
      if (!active) return;
      const balances = {
        wash: data.remainingInPiggyBank,
        detailing: data.detailing?.netPiggy,
        general: data.generalNetPiggy,
      };
      setPiggyAdjustSnapshot({ balance: balances[piggyAdjustResourceGroup] ?? 0 });
    }).catch(() => {
      if (active) setPiggyAdjustSnapshot({ error: 'Не удалось загрузить баланс на эту дату' });
    });
    return () => { active = false; };
  }, [showPiggyAdjust, piggyAdjustDateValid, piggyAdjustForm.date, piggyAdjustResourceGroup]);

  const openPiggyAdjust = (resourceGroup: 'wash' | 'detailing' | 'general') => {
    setPiggyAdjustResourceGroup(resourceGroup);
    setPiggyAdjustSnapshot(null);
    setPiggyAdjustForm({ newBalance: null, date: todayLabel });
    piggyAdjustRequestIdRef.current = newPayRequestId();
    setShowPiggyAdjust(true);
  };

  async function handlePiggyAdjust() {
    const newBalance = parseDecimalInput(piggyAdjustNewBalance);
    if (!Number.isFinite(newBalance) || !piggyAdjustDateValid || piggyAdjustBalance === null) return;
    if (piggyAdjustSubmitting) return;
    const delta = Math.round((newBalance - piggyAdjustBalance) * 100) / 100;
    if (delta === 0) {
      setShowPiggyAdjust(false);
      setBottomToast('Сумма не изменилась');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    setPiggyAdjustSubmitting(true);
    try {
      await apiRequest('/api/owner/piggy-bank/adjust', {
        method: 'POST',
        body: {
          resourceGroup: piggyAdjustResourceGroup,
          amount: delta,
          purpose: piggyAdjustPurpose,
          date: piggyAdjustForm.date,
          clientRequestId: piggyAdjustRequestIdRef.current,
        },
      });
      setShowPiggyAdjust(false);
      piggyAdjustRequestIdRef.current = newPayRequestId();
      reloadFinance();
      setBottomToast('Сумма копилки обновлена');
      setTimeout(() => setBottomToast(null), 3000);
    } catch (e: unknown) {
      setBottomToast(e instanceof Error ? e.message : 'Ошибка');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setPiggyAdjustSubmitting(false);
    }
  }

  // ── Внести в копилку (ручное пополнение мойки/детейлинга) ──
  // Отдельная операция «Внесение в копилку» с примечанием и датой: баланс
  // растёт прошлым числом, история и недельный остаток подхватывают её сами.
  const openPiggyDeposit = (resourceGroup: 'wash' | 'detailing') => {
    setPiggyDepositForm({ target: resourceGroup, amount: '', purpose: '', date: todayLabel });
    piggyDepositRequestIdRef.current = newPayRequestId();
    setShowPiggyDeposit(true);
  };

  async function handlePiggyDeposit() {
    const amount = parseDecimalInput(piggyDepositForm.amount);
    if (!Number.isFinite(amount) || amount <= 0) return;
    if (piggyDepositSubmitting) return;
    const target = piggyDepositForm.target;
    setPiggyDepositSubmitting(true);
    try {
      await apiRequest('/api/owner/piggy-bank/deposit', {
        method: 'POST',
        body: {
          resourceGroup: target,
          amount,
          purpose: piggyDepositForm.purpose,
          date: piggyDepositForm.date,
          clientRequestId: piggyDepositRequestIdRef.current,
        },
      });
      setShowPiggyDeposit(false);
      setPiggyDepositForm({ target, amount: '', purpose: '', date: todayLabel });
      piggyDepositRequestIdRef.current = newPayRequestId();
      reloadFinance();
      setBottomToast(`Внесено ${amount.toLocaleString('ru')} ₽ в копилку «${target === 'wash' ? 'Мойка' : 'Детейлинг'}»`);
      setTimeout(() => setBottomToast(null), 3000);
    } catch (e: unknown) {
      setBottomToast(e instanceof Error ? e.message : 'Ошибка');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setPiggyDepositSubmitting(false);
    }
  }

  async function handlePiggyDeleteTx() {
    if (!pendingPiggyDelete || piggyDeleting) return;
    setPiggyDeleting(true);
    try {
      await apiRequest(`/api/owner/piggy-bank/transactions/${pendingPiggyDelete.id}`, {
        method: 'DELETE',
      });
      setPendingPiggyDelete(null);
      setBottomToast('Операция удалена из копилки');
      setTimeout(() => setBottomToast(null), 3000);
      reloadBudgetAfterTransaction();
    } catch (e: unknown) {
      setBottomToast(e instanceof Error ? e.message : 'Не удалось удалить');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setPiggyDeleting(false);
    }
  }

  async function handlePiggyRestoreTx(deletionId: string) {
    await apiRequest(`/api/owner/piggy-bank/deletions/${encodeURIComponent(deletionId)}/restore`, {
      method: 'POST',
    });
    reloadBudgetAfterTransaction();
  }

  useEffect(() => {
    setClientCardDrafts(
      Object.fromEntries(
        clients.map((client) => [
          client.id,
          {
            name: client.name || '',
            phone: client.phone || '',
            car: client.car || '',
            plate: client.plate || '',
            plateType: client.plateType || 'russian',
            notes: client.notes || '',
            debtBalance: String(client.debtBalance || 0),
            adminRating: client.adminRating ?? 0,
            adminNote: client.adminNote || '',
            referralSource: client.referralSource || '',
          },
        ]),
      ),
    );
  }, [clients]);
  useEffect(() => {
    setEditingSettingsClientCard(false);
  }, [settingsClientId]);
  useEffect(() => {
    if (settingsSection !== 'security') {
      setSecurityError(null);
      setSecuritySaved(false);
      clearOwnerResetFlow();
    }
  }, [settingsSection]);
  useEffect(() => {
    if (!resetFinalizeAfter) {
      setResetCountdown(0);
      return;
    }

    const syncCountdown = () => {
      const diffMs = resetFinalizeAfter.getTime() - Date.now();
      setResetCountdown(Math.max(0, Math.ceil(diffMs / 1000)));
    };

    syncCountdown();
    const intervalId = window.setInterval(syncCountdown, 250);
    return () => window.clearInterval(intervalId);
  }, [resetFinalizeAfter]);
  useEffect(() => {
    if (!selectedCalendarDate) {
      setSelectedCalendarDate(todayLabel);
    }
  }, [selectedCalendarDate, todayLabel]);
  useEffect(() => {
    if (page === 'stock') {
      void listShiftChecklists().then(setShiftChecklists);
      if (isAccountant) {
        setAdminShiftInspections([]);
      } else {
        void listAdminShiftInspections().then(setAdminShiftInspections);
      }
    }
  }, [isAccountant, page]);
  useEffect(() => {
    if (isAccountant && page === 'settings') {
      setPage('payroll');
      setSettingsSection(null);
    }
  }, [isAccountant, page]);
  useEffect(() => {
    if (page === 'settings' && settingsSection === 'shift' && !isAccountant) {
      void listAdminShiftInspections().then(setAdminShiftInspections);
    }
  }, [isAccountant, page, settingsSection]);

  const handleOpenShiftForMasters = async () => {
    setShiftOpenError(null);
    setShiftOpenSuccess(false);
    if (shiftOpenMasterIds.length === 0) {
      setShiftOpenError('Отметьте мастеров, которые вышли в смену');
      return;
    }
    setShiftOpenSubmitting(true);
    try {
      const saved = await openShiftForMasters({
        masterIds: shiftOpenMasterIds,
        note: shiftOpenNote.trim() || undefined,
      });
      setAdminShiftInspections((current) => [saved, ...current]);
      setShiftOpenMasterIds([]);
      setShiftOpenNote('');
      setShiftOpenSuccess(true);
      window.setTimeout(() => setShiftOpenSuccess(false), 3000);
    } catch (error) {
      setShiftOpenError(error instanceof Error ? error.message : 'Не удалось открыть смену');
    } finally {
      setShiftOpenSubmitting(false);
    }
  };

  const ownerNotifications = notifications.filter((notification) => notification.recipientRole === financeNotificationRole);
  const unreadCount = ownerNotifications.filter(n => !n.read).length;
  const completedBookings = useMemo(() => bookings.filter(b => b.status === 'completed'), [bookings]);
  const todayBookings = useMemo(() => bookings.filter(b => b.date === todayLabel).sort((a, b) => a.time.localeCompare(b.time)), [bookings, todayLabel]);
  // Активные мастера для блока «Мастера сегодня» (Настройки -> Смена)
  const activeMasters = workers
    .filter((worker) => worker.role === 'worker' && worker.active)
    .sort((a, b) => a.name.localeCompare(b.name, 'ru'));
  // Получатели рассылки: активные мастера + владельцы с ролью мастера (как на бэкенде).
  const broadcastTargets = workers
    .filter((worker) => worker.active && (worker.role === 'worker' || (worker.role === 'owner' && (worker.extraRoles?.length ?? 0) > 0)))
    .sort((a, b) => a.name.localeCompare(b.name, 'ru'));
  // Выход мастера сегодня: отмечен (checked) в осмотре/открытии смены за сегодняшнюю дату.
  // Та же логика, что у бэкенд-подсчёта выходов (_compute_shift_attendance).
  const masterCameOutTodayAt = (workerId: string): string | null => {
    const times = adminShiftInspections
      .filter((inspection) => formatDate(inspection.createdAt) === todayLabel)
      .filter((inspection) => inspection.masters.some((m) => m.workerId === workerId && m.checked))
      .map((inspection) => inspection.createdAt.getTime())
      .sort((a, b) => a - b);
    return times.length > 0
      ? new Date(times[0]).toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })
      : null;
  };
  const mastersCameOutToday = activeMasters.filter((master) => masterCameOutTodayAt(master.id) !== null).length;

  // Auto-scroll active field into view when visualViewport resizes (mobile keyboard opens)
  useEffect(() => {
    const vv = window.visualViewport;
    if (!vv) return;
    const handler = () => {
      const el = document.activeElement as HTMLElement | null;
      el?.scrollIntoView?.({ block: 'nearest', behavior: 'smooth' });
    };
    vv.addEventListener('resize', handler);
    return () => vv.removeEventListener('resize', handler);
  }, []);

  const bookingFormBoxes = ownerBookingBoxes(bookingForm.service, services, boxes);
  const bookingFormLocationLabel = ownerLocationLabel(bookingForm.service, services);
  const editBookingLocationLabel = selectedBooking ? ownerLocationLabel(selectedBooking.serviceId, services) : 'Помещение';
  const todayRevenue = sumDayRevenue(todayBookings);

  const isDateInWeek = useCallback((dateStr: string) => {
    const d = parseFlexibleDate(dateStr);
    return d !== null && d.getTime() >= weekStart && d.getTime() <= weekEnd;
  }, [weekStart, weekEnd]);
  const weeklyBookings = useMemo(() => bookings.filter((b) => isDateInWeek(b.date)), [bookings, isDateInWeek]);
  const weeklyCompletedBookings = useMemo(() => weeklyBookings.filter((b) => b.status === 'completed'), [weeklyBookings]);
  // Возврат долга влияет на остаток копилки. В бюджете учтена сама покупка.
  const budgetExpenses = useMemo(() => expenses.filter(e => !e.isDebtRepayment), [expenses]);
  const weeklyExpenses = useMemo(() => budgetExpenses.filter((e) => isDateInWeek(e.date)), [budgetExpenses, isDateInWeek]);
  const weeklyIncomes = useMemo(() => incomes.filter((i) => isDateInWeek(i.date)), [incomes, isDateInWeek]);
  const totalRevenue = weeklyCompletedBookings.reduce((s, b) => s + b.price, 0);
  const totalExpenses = weeklyExpenses.reduce((s, e) => s + e.amount, 0);
  const totalIncomes = weeklyIncomes.reduce((s, i) => s + i.amount, 0);
  const totalOutsource = weeklyCompletedBookings.reduce((s, b) => s + bookingOutsourceTotal(b), 0);
  const profit = totalRevenue + totalIncomes - totalExpenses - totalOutsource;
  const averageCheck = weeklyCompletedBookings.length > 0 ? Math.round(totalRevenue / weeklyCompletedBookings.length) : 0;
  const activeBookings = bookings.filter((booking) => ['new', 'confirmed', 'scheduled', 'in_progress'].includes(booking.status));
  const pipelineCounts = {
    adminReview: bookings.filter((booking) => booking.status === 'admin_review').length,
    confirmed: weeklyBookings.filter((booking) => booking.status === 'confirmed').length,
    scheduled: weeklyBookings.filter((booking) => booking.status === 'scheduled').length,
    inProgress: weeklyBookings.filter((booking) => booking.status === 'in_progress').length,
    noShow: weeklyBookings.filter((booking) => booking.status === 'no_show').length,
  };
  const waitingForStatus = needsStatusHistory(bookingHistoryFrom, showStatusList);
  const statusListItems = showStatusList && !waitingForStatus
    ? bookings.filter((booking) => booking.status === showStatusList)
      .slice()
      .sort((left, right) => (left.date || '').localeCompare(right.date || '') || left.time.localeCompare(right.time))
    : [];
  const totalStockValue = stockItems.reduce((s, i) => s + i.qty * i.unitPrice, 0);

  const resourceGroupLabel = (cat?: string) => {
    if (cat === 'wash') return 'Автомойка';
    if (cat === 'detailing') return 'Детейлинг';
    return cat === 'general' ? 'Общая копилка' : 'Без копилки';
  };
  const payrollRows = (payrollData ?? []).map(worker => {
    const workerPenalties = penalties.filter((penalty) => penalty.workerId === worker.id && isComplaintActive(penalty));
    const complaintState = getComplaintPenaltyState(worker.defaultPercent || 0, workerPenalties);
    return {
      worker,
      payrollSummary: worker.payrollSummary,
      complaintState,
      recentPenalties: workerPenalties.slice(0, 3),
    };
  });
  const payrollTotal = payrollRows.reduce((sum, row) => sum + (row.payrollSummary?.balance || 0), 0);
  // Детализация «Общего фонда выплат»: сумма всех «К выплате» + из чего состоит.
  // Фонд = Начислено - Удержано. Считается за выбранный payrollPeriod (см. /api/admin/workers/payroll).
  const fundBreakdown = payrollRows.reduce((acc, row) => {
    const s = row.payrollSummary;
    if (!s) return acc;
    const adj = s.adjustmentTotal || 0;
    acc.totalAccrued += s.totalAccrued || 0;
    acc.totalDeducted += s.totalDeducted || 0;
    acc.accruedFromBookings += s.accruedFromBookings || 0;
    acc.baseSalary += s.baseSalary || 0;
    acc.shiftPayTotal += s.shiftPayTotal || 0;
    acc.shiftCount += s.shiftCount || 0;
    acc.bonusTotal += s.bonusTotal || 0;
    if (adj > 0) acc.adjPos += adj; else acc.adjNeg += -adj;
    acc.advanceTotal += s.advanceTotal || 0;
    acc.payoutTotal += s.payoutTotal || 0;
    acc.deductionTotal += s.deductionTotal || 0;
    acc.fineTotal += s.fineTotal || 0;
    acc.completedBookings += s.completedBookings || 0;
    acc.completedRevenue += s.completedRevenue || 0;
    return acc;
  }, {
    totalAccrued: 0, totalDeducted: 0,
    accruedFromBookings: 0, baseSalary: 0, shiftPayTotal: 0, shiftCount: 0,
    bonusTotal: 0, adjPos: 0, adjNeg: 0,
    advanceTotal: 0, payoutTotal: 0, deductionTotal: 0, fineTotal: 0,
    completedBookings: 0, completedRevenue: 0,
  });
  const fundOwnerMastersCount = payrollRows.filter(row => row.worker.role === 'owner').length;
  const fundPeriodLabel = payrollPeriod === 'day' ? 'День' : payrollPeriod === 'week' ? 'Неделя' : payrollPeriod === 'month' ? 'Месяц' : payrollPeriod === 'all' ? 'Всё время' : `Своё: ${payrollDateFrom || '—'} — ${payrollDateTo || '—'}`;
  const formatComplaintDate = (value: Date) => value.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' });
  const resetPreviewRows = resetPreview ? [
    { label: 'Сохранятся владельцы', value: resetPreview.ownersPreserved },
    { label: 'Удалятся сотрудники', value: resetPreview.employeesDeleted },
    { label: 'Удалятся клиенты', value: resetPreview.clientsDeleted },
    { label: 'Удалятся записи', value: resetPreview.bookingsDeleted },
    { label: 'Удалятся уведомления', value: resetPreview.notificationsDeleted },
    { label: 'Удалятся позиции склада', value: resetPreview.stockItemsDeleted },
    { label: 'Удалятся расходы', value: resetPreview.expensesDeleted },
    { label: 'Удалятся жалобы', value: resetPreview.penaltiesDeleted },
    { label: 'Сбросятся услуги', value: resetPreview.servicesReset },
    { label: 'Сбросятся боксы', value: resetPreview.boxesReset },
    { label: 'Сбросится график', value: resetPreview.scheduleReset },
    { label: 'Пересоздадутся настройки', value: resetPreview.settingsReset },
  ] : [];
  const resetExecuteLocked = resetStage !== 'armed' || !resetRequestId || resetCountdown > 0 || resetLoadingStep === 'execute';

  const glass = isDark ? 'bg-white/5 backdrop-blur-md border border-white/10' : 'bg-white/70 backdrop-blur-md border border-white/50 shadow-sm';
  const bg = isDark ? 'bg-[#131316]' : 'bg-[#F7F7F8]';
  const text = isDark ? 'text-[#E4E4E7]' : 'text-[#131316]';
  const sub = isDark ? 'text-[#A1A1AA]' : 'text-[#71717A]';
  // muted — тот же приглушённый цвет, но как hex для inline style.color
  // (класс text-[...] в style.color — невалидный CSS и игнорируется браузером,
  // из-за чего кнопки сегмент-контролов периода теряли цвет текста).
  const muted = isDark ? '#A1A1AA' : '#71717A';
  const segTrack = { background: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.05)' } as const;
  const primary = isDark ? '#6E76F2' : '#4F46E5';
  const accent = isDark ? '#34D399' : '#10B981';
  const surface = isDark ? '#1C1C1F' : '#ffffff';
  const inputCls = `${isDark ? 'bg-white/[.07] border-transparent text-[#E4E4E7] placeholder-zinc-500 focus:border-indigo-400/50 focus:ring-2 focus:ring-indigo-400/25 focus:bg-white/[.09]' : 'bg-black/[.05] border-transparent text-[#131316] placeholder-zinc-400 focus:bg-white focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none`;
  const selectCls = `${isDark ? 'bg-white/[.07] border-transparent text-[#E4E4E7] focus:border-indigo-400/50 focus:ring-2 focus:ring-indigo-400/25 focus:bg-white/[.09]' : 'bg-black/[.05] border-transparent text-[#131316] focus:bg-white focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none`;
  const tooltipStyle = { background: surface, border: `1px solid ${isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)'}`, borderRadius: 12, color: text };
  const createDraftId = (prefix: string) => `${prefix}-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;

  const handleAddBoxDraft = () => {
    setBoxes((current) => [
      ...current,
      {
        id: createDraftId('box'),
        name: `Бокс ${current.length + 1}`,
        resourceGroup: 'wash',
        pricePerHour: 0,
        active: true,
        description: '',
      },
    ]);
  };

  const handleRemoveBoxDraft = (boxId: string) => {
    setBoxes((current) => current.filter((box) => box.id !== boxId));
  };

  const handleAddServiceDraft = (initialName?: string) => {
    const draftName = initialName?.trim() || 'Новая услуга';
    const newId = createDraftId('service');
    setServicesState((current) => [
      {
        id: newId,
        name: draftName,
        category: 'Мойка',
        resourceGroup: 'wash',
        washType: '',
        price: 0,
        duration: 30,
        desc: '',
        active: true,
        materialConsumption: null,
        isFixedMaster: false,
        masterPayType: '',
        masterPayValue: 0,
        piggyPayType: '',
        piggyPayValue: 0,
        ownerPayType: '',
        ownerPayValue: 0,
        ownerSplitEnabled: true,
        materials: [],
        splitOrder: [],
        piggyTarget: '',
      },
      ...current,
    ]);
    return newId;
  };

  /** CTA для ServiceSearchSelect: создаёт черновик услуги с именем из поиска и перенаправляет на форму услуг */
  const handleCreateServiceFromQuery = (queryName: string) => {
    const name = queryName.trim().slice(0, 80) || 'Новая услуга';
    // закрыть модалки создания записей, чтобы пользователь увидел форму услуг
    setShowCreateBooking(false);
    setShowOwnerAddService(false);
    setShowBookingDetail(false);
    setOwnerBookingEditMode(null);
    const newId = handleAddServiceDraft(name);
    setPage('settings');
    setSettingsSection('services');
    setServicesSearchQuery('');
    // открыть тонкую настройку для новой услуги
    setTimeout(() => {
      setEditingServiceId(newId);
      setShowServiceSettings(true);
    }, 80);
    setBottomToast(`Создайте услугу "${name}" и сохраните изменения`);
    setTimeout(() => setBottomToast(null), 3500);
  };

  const handleRemoveServiceDraft = (serviceId: string) => {
    setServicesState((current) => current.filter((service) => service.id !== serviceId));
  };

  const handleHireWorker = async () => {
    const name = newEmployee.name.trim();
    const login = newEmployee.login.trim();
    const password = newEmployee.password.trim();
    const employeeLabel = employeeRoleLabel(newEmployee.role);

    if (!name || !login || !password) {
      setBottomToast('\u0417\u0430\u043f\u043e\u043b\u043d\u0438\u0442\u0435 \u0438\u043c\u044f, \u043b\u043e\u0433\u0438\u043d \u0438 \u043f\u0430\u0440\u043e\u043b\u044c \u0441\u043e\u0442\u0440\u0443\u0434\u043d\u0438\u043a\u0430');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }

    try {
      setEmployeeActionLoading({ type: 'hire' });
      await hireWorker({
        role: newEmployee.role,
        name,
        login,
        password,
        percent: newEmployee.percent === '' ? 0 : newEmployee.percent,
        salaryBase: newEmployee.salaryBase,
        phone: newEmployee.phone.trim(),
        email: newEmployee.email.trim(),
        telegramChatId: newEmployee.telegramChatId.trim(),
      });

      setNewEmployee({
        role: 'worker',
        name: '',
        login: '',
        password: '',
        percent: 50,
        salaryBase: 0,
        phone: '',
        email: '',
        telegramChatId: '',
      });
      setBottomToast(`${employeeLabel} ${name} \u0434\u043e\u0431\u0430\u0432\u043b\u0435\u043d. \u041b\u043e\u0433\u0438\u043d: ${login}`);
      setTimeout(() => setBottomToast(null), 4000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : `\u041d\u0435 \u0443\u0434\u0430\u043b\u043e\u0441\u044c \u0434\u043e\u0431\u0430\u0432\u0438\u0442\u044c ${employeeLabel.toLowerCase()}`);
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setEmployeeActionLoading(null);
    }
  };

  const handleSaveSettings = async () => {
    if (settingsSection === 'security') {
      const wantsPasswordChange = Boolean(password.current || password.new_ || password.confirm);
      setSecurityError(null);
      setSecuritySaved(false);

      if (wantsPasswordChange) {
        if (!password.current || !password.new_ || !password.confirm) {
          setSecurityError('Заполните все поля для смены пароля');
          return;
        }
        if (password.new_.length < 8) {
          setSecurityError('Новый пароль должен содержать минимум 8 символов');
          return;
        }
        if (password.new_ !== password.confirm) {
          setSecurityError('Подтверждение пароля не совпадает');
          return;
        }
      }

      try {
        await saveOwnerSecurity({ twoFactor });
        if (wantsPasswordChange) {
          await changePassword(password.current, password.new_);
          setPassword({ current: '', new_: '', confirm: '' });
        }
        setSecuritySaved(true);
        setTimeout(() => setSecuritySaved(false), 2000);
      } catch (error) {
        setSecurityError(error instanceof Error ? error.message : 'Не удалось сохранить настройки безопасности');
      }
      return;
    }

    try {
      if (settingsSection === 'company') await saveOwnerCompany(company);
      if (settingsSection === 'schedule') await saveSchedule(scheduleState);
      if (settingsSection === 'boxes') await saveBoxes(boxes);
      if (settingsSection === 'services') await saveServices(services);
      if (settingsSection === 'employees') await saveWorkerSettings(employeeSettings);
      if (settingsSection === 'notifications') await saveOwnerNotificationSettings(notifSettings);
      if (settingsSection === 'integrations') await saveOwnerIntegrations(integrations);
      setSettingsSaved(true);
      setTimeout(() => setSettingsSaved(false), 2000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сохранить настройки');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  // «Готово» в модалке настройки услуги: сохраняет услуги сразу, чтобы не листать список до кнопки «Сохранить».
  const handleServiceSettingsDone = async () => {
    setServiceSettingsSaving(true);
    try {
      await saveServices(services);
      setShowServiceSettings(false);
      setSettingsSaved(true);
      setTimeout(() => setSettingsSaved(false), 2000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сохранить услугу');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setServiceSettingsSaving(false);
    }
  };

  const handleGoogleConnect = async () => {
    setGoogleConnectLoading(true);
    setGoogleConnectError(null);
    try {
      const status = await apiRequest<GoogleSetupStatus>(
        '/api/owner/integrations/google/status'
      );
      if (!status.configured) {
        // Сервер не настроен: показываем мастер подключения с инструкцией.
        setGoogleSetupStatus(status);
        setGoogleSetupOpen(true);
        setGoogleConnectLoading(false);
        return;
      }
      const { authUrl } = await apiRequest<{ authUrl: string }>('/api/owner/integrations/google/auth-url');
      window.location.href = authUrl;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Не удалось начать подключение Google Календаря';
      setGoogleConnectError(message);
      setGoogleConnectLoading(false);
      window.Telegram?.WebApp?.showAlert?.(message);
    }
  };

  const handleGoogleSaveKeys = async () => {
    setGoogleSavingKeys(true);
    setGoogleConnectError(null);
    try {
      await apiRequest('/api/owner/integrations/google/credentials', {
        method: 'PUT',
        body: { clientId: googleClientId, clientSecret: googleClientSecret },
      });
      // Ключи сохранены — сразу переходим к OAuth-авторизации Google.
      const { authUrl } = await apiRequest<{ authUrl: string }>('/api/owner/integrations/google/auth-url');
      window.location.href = authUrl;
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Не удалось сохранить ключи Google Календаря';
      setGoogleConnectError(message);
      setGoogleSavingKeys(false);
      window.Telegram?.WebApp?.showAlert?.(message);
    }
  };

  const handleGoogleCopyUri = async () => {
    if (!googleSetupStatus?.redirectUri) return;
    try {
      await navigator.clipboard.writeText(googleSetupStatus.redirectUri);
      setGoogleCopiedUri(true);
      setTimeout(() => setGoogleCopiedUri(false), 2000);
    } catch {
      // Clipboard недоступен — оставляем URI видимым для ручного копирования.
    }
  };

  const openExternal = (url: string) => {
    // В Telegram открываем во внешнем браузере: во встроенном Google
    // блокирует консоль и OAuth (частые «URL not found» и пустые страницы).
    const webApp = window.Telegram?.WebApp;
    if (webApp && typeof webApp.openLink === 'function') {
      webApp.openLink(url);
    } else {
      window.open(url, '_blank', 'noopener');
    }
  };

  const handleGoogleLoadJson = (file: File) => {
    setGoogleJsonError(null);
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result ?? ''));
        // Файл client_secret_*.json из Google Cloud Console: {"web": {...}} или {"installed": {...}}
        const source = parsed?.web || parsed?.installed || parsed;
        const clientId = typeof source?.client_id === 'string' ? source.client_id.trim() : '';
        const clientSecret = typeof source?.client_secret === 'string' ? source.client_secret.trim() : '';
        if (!clientId || !clientSecret) {
          setGoogleJsonError('Это не файл настроек Google. Скачайте JSON в консоли (Download JSON) рядом с созданным OAuth-клиентом.');
          setGoogleJsonFile(null);
          return;
        }
        setGoogleClientId(clientId);
        setGoogleClientSecret(clientSecret);
        setGoogleJsonFile(file.name || 'client_secret.json');
      } catch {
        setGoogleJsonError('Не удалось прочитать файл. Скачайте JSON в Google Cloud Console и повторите.');
        setGoogleJsonFile(null);
      }
    };
    reader.onerror = () => {
      setGoogleJsonError('Не удалось прочитать файл.');
      setGoogleJsonFile(null);
    };
    reader.readAsText(file);
  };

  const handleGoogleDisconnect = async () => {
    setGoogleConnectError(null);
    setGoogleSyncError(null);
    setGoogleSyncResult(null);
    try {
      await apiRequest('/api/owner/integrations/google/disconnect', { method: 'POST' });
      setIntegrations(p => ({ ...p, googleCalendar: false }));
    } catch (error) {
      setGoogleConnectError(error instanceof Error ? error.message : 'Не удалось отключить Google Календарь');
    }
  };

  const handleGoogleEditKeys = async () => {
    // Удалить сохранённые ключи OAuth-клиента — снова покажется мастер
    // с инструкцией «откуда брать ключ и куда ставить» и загрузкой .json.
    setGoogleConnectError(null);
    try {
      await apiRequest('/api/owner/integrations/google/credentials', { method: 'DELETE' });
      const status = await apiRequest<GoogleSetupStatus>(
        '/api/owner/integrations/google/status'
      );
      setGoogleSetupStatus(status);
      setGoogleSetupOpen(true);
      setIntegrations(p => ({ ...p, googleCalendar: false }));
    } catch (error) {
      setGoogleConnectError(error instanceof Error ? error.message : 'Не удалось удалить ключи Google Календаря');
    }
  };

  const handleGoogleSyncNow = async () => {
    setGoogleSyncing(true);
    setGoogleSyncError(null);
    setGoogleSyncResult(null);
    try {
      const result = await apiRequest<GoogleSyncResult>(
        '/api/owner/integrations/google/sync',
        { method: 'POST' }
      );
      setGoogleSyncResult(result);
    } catch (error) {
      setGoogleSyncError(error instanceof Error ? error.message : 'Не удалось выполнить синхронизацию');
    } finally {
      setGoogleSyncing(false);
    }
  };

  const handleGoogleCreateInvite = async () => {
    const label = googleInviteName.trim();
    if (!label) return;
    setGoogleInviteLoading(true);
    setGoogleConnectError(null);
    try {
      const res = await apiRequest<{ inviteUrl: string; label: string }>(
        '/api/owner/integrations/google/invites',
        { method: 'POST', body: { label } }
      );
      setGoogleInviteLink(res.inviteUrl);
    } catch (error) {
      setGoogleConnectError(error instanceof Error ? error.message : 'Не удалось создать ссылку-приглашение');
    } finally {
      setGoogleInviteLoading(false);
    }
  };

  const handleGoogleCopyLink = async () => {
    if (!googleInviteLink) return;
    try {
      await navigator.clipboard.writeText(googleInviteLink);
      setGoogleCopiedLink(true);
      setTimeout(() => setGoogleCopiedLink(false), 2000);
    } catch {
      // Clipboard недоступен — ссылка остаётся видимой для ручного копирования.
    }
  };

  const handleGoogleRemoveConnection = async (connectionId: string) => {
    setGoogleConnectError(null);
    try {
      const res = await apiRequest<{ ok: boolean; connectionsCount: number }>(
        `/api/owner/integrations/google/connections/${connectionId}`,
        { method: 'DELETE' }
      );
      setGoogleConnections(prev => prev.filter(c => c.id !== connectionId));
      if (res.connectionsCount === 0) {
        setIntegrations(p => ({ ...p, googleCalendar: false }));
      }
    } catch (error) {
      setGoogleConnectError(error instanceof Error ? error.message : 'Не удалось отключить календарь');
    }
  };

  // Список подключённых календарей загружаем при открытии раздела интеграций.
  const googleIntegrationsOpen = page === 'settings' && settingsSection === 'integrations';
  useEffect(() => {
    if (!googleIntegrationsOpen) return;
    let cancelled = false;
    apiRequest<{ connections?: GoogleConnectionInfo[] }>('/api/owner/integrations/google/status')
      .then(status => {
        if (!cancelled) setGoogleConnections(status.connections || []);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, [googleIntegrationsOpen]);

  const historyPeriodDates = useCallback(() => {
    const today = new Date();
    if (historyPeriod === 'day') return { dateFrom: formatDate(today), dateTo: formatDate(today) };
    if (historyPeriod === 'week') {
      // Финансовая неделя Сб–Пт (как в кошельке/копилке/ЗП): от субботы по сегодня.
      const from = new Date(today);
      const offset = (today.getDay() + 1) % 7;
      from.setDate(today.getDate() - offset);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (historyPeriod === 'month') {
      const from = new Date(today.getFullYear(), today.getMonth(), 1);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (historyPeriod === 'custom') return { dateFrom: historyDateFrom, dateTo: historyDateTo };
    return { dateFrom: '', dateTo: '' };
  }, [historyPeriod, historyDateFrom, historyDateTo]);

  const historyPeriodParams = useCallback(() => {
    const params = new URLSearchParams();
    const { dateFrom, dateTo } = historyPeriodDates();
    if (dateFrom) params.set('date_from', dateFrom);
    if (dateTo) params.set('date_to', dateTo);
    return params;
  }, [historyPeriodDates]);

  const fetchHistoryTotals = useCallback(async () => {
    try {
      setHistoryTotals(await apiRequest<BookingHistoryTotals>(`/api/owner/bookings-history/totals?${historyPeriodParams()}`));
    } catch {
      setHistoryTotals(null);
    }
  }, [historyPeriodParams]);

  const fetchBookingsHistory = useCallback(async () => {
    const requestId = ++historyRequestId.current;
    setHistoryLoading(true);
    try {
      const params = historyPeriodParams();
      if (historyStatusFilter) params.set('status', historyStatusFilter);
      if (historyQuery.trim()) params.set('q', historyQuery.trim());
      const items = await apiRequest<BookingHistoryItem[]>(`/api/owner/bookings-history?${params}`);
      if (requestId === historyRequestId.current) setHistoryItems(items);
    } catch (error) {
      if (requestId !== historyRequestId.current) return;
      setHistoryItems([]);
      setBottomToast(error instanceof Error ? error.message : 'Не удалось загрузить историю записей');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      if (requestId === historyRequestId.current) setHistoryLoading(false);
    }
  }, [historyPeriodParams, historyStatusFilter, historyQuery]);

  const historyListOpen = page === 'settings' && settingsSection === 'bookings-history' && !selectedHistoryBookingId;

  useEffect(() => {
    if (!historyListOpen) return;
    setHistoryLoading(true);
    const timer = setTimeout(() => void fetchBookingsHistory(), historyQuery.trim() ? 250 : 0);
    return () => {
      clearTimeout(timer);
      historyRequestId.current++;
    };
  }, [historyListOpen, fetchBookingsHistory, historyQuery]);

  useEffect(() => {
    if (historyListOpen) void fetchHistoryTotals();
  }, [historyListOpen, fetchHistoryTotals]);

  const archivePeriodDates = () => {
    const today = new Date();
    if (archivePeriod === 'day') return { dateFrom: formatDate(today), dateTo: formatDate(today) };
    if (archivePeriod === 'week') {
      // Финансовая неделя Сб–Пт (как в кошельке/копилке/ЗП): от субботы по сегодня.
      const from = new Date(today);
      const offset = (today.getDay() + 1) % 7;
      from.setDate(today.getDate() - offset);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (archivePeriod === 'month') {
      const from = new Date(today.getFullYear(), today.getMonth(), 1);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (archivePeriod === 'year') {
      return {
        dateFrom: formatDate(new Date(today.getFullYear(), 0, 1)),
        dateTo: formatDate(new Date(today.getFullYear(), 11, 31)),
      };
    }
    if (archivePeriod === 'custom') return { dateFrom: archiveDateFrom, dateTo: archiveDateTo };
    return { dateFrom: '', dateTo: '' };
  };

  const getWeeksOfMonth = (year: number, month: number) => {
    const weeks: { start: Date; end: Date }[] = [];
    const daysInMonth = new Date(year, month + 1, 0).getDate();
    const seen = new Set<string>();
    for (let d = 1; d <= daysInMonth; d++) {
      const day = new Date(year, month, d);
      // Финансовая неделя Сб–Пт (как в кошельке/копилке/ЗП).
      const offset = (day.getDay() + 1) % 7;
      const start = new Date(year, month, d - offset);
      const key = start.toDateString();
      if (seen.has(key)) continue;
      seen.add(key);
      const end = new Date(start);
      end.setDate(start.getDate() + 6);
      weeks.push({ start, end });
    }
    return weeks;
  };

  const fetchArchive = useCallback(async () => {
    setArchiveLoading(true);
    try {
      const params = new URLSearchParams();
      const { dateFrom, dateTo } = archivePeriodDates();
      if (dateFrom) params.set('date_from', dateFrom);
      if (dateTo) params.set('date_to', dateTo);
      const data = await apiRequest<ArchiveResponse>(`/api/owner/archive?${params.toString()}`);
      setArchiveData(data);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось загрузить архив');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setArchiveLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [archivePeriod, archiveDateFrom, archiveDateTo]);

  useEffect(() => {
    if (page === 'settings' && settingsSection === 'archive' && !selectedHistoryBookingId) {
      void fetchArchive();

    }
  }, [page, settingsSection, selectedHistoryBookingId, fetchArchive]);

  // ── Money flow: движение денег ──
  const moneyFlowPeriodDates = () => {
    const today = new Date();
    if (moneyFlowPeriod === 'day') return { dateFrom: formatDate(today), dateTo: formatDate(today) };
    if (moneyFlowPeriod === 'week') {
      // Финансовая неделя Сб–Пт (как в кошельке/копилке/ЗП): от субботы по сегодня.
      const from = new Date(today);
      const offset = (today.getDay() + 1) % 7;
      from.setDate(today.getDate() - offset);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (moneyFlowPeriod === 'month') {
      const from = new Date(today.getFullYear(), today.getMonth(), 1);
      return { dateFrom: formatDate(from), dateTo: formatDate(today) };
    }
    if (moneyFlowPeriod === 'year') {
      return {
        dateFrom: formatDate(new Date(today.getFullYear(), 0, 1)),
        dateTo: formatDate(new Date(today.getFullYear(), 11, 31)),
      };
    }
    if (moneyFlowPeriod === 'custom') return { dateFrom: moneyFlowDateFrom, dateTo: moneyFlowDateTo };
    return { dateFrom: '', dateTo: '' };
  };

  const fetchMoneyFlow = useCallback(async () => {
    setMoneyFlowLoading(true);
    try {
      const params = new URLSearchParams();
      const { dateFrom, dateTo } = moneyFlowPeriodDates();
      if (dateFrom) params.set('date_from', dateFrom);
      if (dateTo) params.set('date_to', dateTo);
      const data = await apiRequest<MoneyFlowResponse>(`/api/owner/money-flow?${params.toString()}`);
      setMoneyFlowData(data);
      setExpandedFlowIds(new Set());
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось загрузить движение денег');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setMoneyFlowLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [moneyFlowPeriod, moneyFlowDateFrom, moneyFlowDateTo]);

  useEffect(() => {
    if (page === 'settings' && settingsSection === 'money-flow' && !selectedHistoryBookingId) {
      void fetchMoneyFlow();
    }
  }, [page, settingsSection, selectedHistoryBookingId, fetchMoneyFlow]);

  const toggleFlowExpanded = (id: string) => {
    setExpandedFlowIds(prev => {
      const next = new Set(prev);
      if (next.has(id)) next.delete(id); else next.add(id);
      return next;
    });
  };

  const archiveHighlightId = (h: ArchiveHighlight) => {
    if (h.target === 'worker') return `archive-hl-worker-${h.workerId}`;
    if (h.target === 'owner') return `archive-hl-owner-${h.ownerId}`;
    if (h.target === 'piggy') return `archive-hl-piggy-${h.txId}`;
    if (h.target === 'income') return `archive-hl-income-${h.incomeId}`;
    if (h.target === 'expense') return `archive-hl-expense-${h.expenseId}`;
    return '';
  };

  useEffect(() => {
    if (!archiveHighlight) return;
    const id = archiveHighlightId(archiveHighlight);
    const timer = setTimeout(() => {
      document.getElementById(id)?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }, 250);
    return () => clearTimeout(timer);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [archiveHighlight]);

  const currentNavRange = () => {
    const source = settingsSection === 'archive' ? archivePeriodDates() : historyPeriodDates();
    return { dateFrom: source.dateFrom, dateTo: source.dateTo };
  };

  const gotoWorkerSalary = (workerId: string) => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('salary-detail');
    setSettingsSection(null);
    setSelectedSalaryWorkerId(workerId);
    setPayrollPeriod(dateFrom ? 'custom' : 'all');
    setPayrollDateFrom(dateFrom);
    setPayrollDateTo(dateTo);
    setSalarySegment('all');
    setEditingOverrideLinkId(null);
    setEditingOverrideValue('');
    setSalaryBreakdown(null);
    setArchiveHighlight({ target: 'worker', workerId });
  };

  const gotoOwnerSalary = (ownerId: string) => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('payroll');
    setSettingsSection(null);
    setSelectedSalaryWorkerId(null);
    setOwnerSalaryPeriod(dateFrom ? 'custom' : 'all');
    setOwnerSalaryDateFrom(dateFrom);
    setOwnerSalaryDateTo(dateTo);
    setArchiveHighlight({ target: 'owner', ownerId });
  };

  const gotoPiggyBank = (txId?: string) => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('piggy-bank');
    setSettingsSection(null);
    setPiggyDateFrom(dateFrom);
    setPiggyDateTo(dateTo);
    setArchiveHighlight({ target: 'piggy', txId });
  };

  const gotoWalletItem = (kind: 'income' | 'expense', id: string) => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('wallet');
    setSettingsSection(null);
    setWalletDateFrom(dateFrom);
    setWalletDateTo(dateTo);
    setArchiveHighlight({ target: kind, incomeId: kind === 'income' ? id : undefined, expenseId: kind === 'expense' ? id : undefined });
  };

  const gotoHistory = () => {
    const { dateFrom, dateTo } = currentNavRange();
    setSettingsSection('bookings-history');
    setHistoryPeriod(dateFrom ? 'custom' : 'all');
    setHistoryDateFrom(dateFrom);
    setHistoryDateTo(dateTo);
    setArchiveHighlight(null);
  };

  const gotoPayroll = () => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('payroll');
    setSettingsSection(null);
    setPayrollPeriod(dateFrom ? 'custom' : 'all');
    setPayrollDateFrom(dateFrom);
    setPayrollDateTo(dateTo);
    setArchiveHighlight(null);
  };

  const gotoWallet = () => {
    const { dateFrom, dateTo } = currentNavRange();
    setPage('wallet');
    setSettingsSection(null);
    setWalletDateFrom(dateFrom);
    setWalletDateTo(dateTo);
    setArchiveHighlight(null);
  };

  const gotoClient = (clientId: string | null | undefined, clientPhone: string) => {
    setPage('settings');
    setSettingsSection('clients');
    setArchiveHighlight(null);
    if (clientId) {
      setSettingsClientId(clientId);
      setClientHistoryQuery('');
    } else {
      setSettingsClientId(null);
      setSettingsClientSearchQuery(clientPhone || '');
    }
  };

  const loadSplitDetail = useCallback(async (bookingId: string) => {
    setSplitLoading(true);
    try {
      const detail = await apiRequest<MoneySplitDetail>(`/api/owner/bookings/${bookingId}/money-split`);
      setSplitDetail(detail);
      setSplitWorkersDraft(detail.workers.map(w => ({ ...w, overrideEarned: w.overrideEarned ?? null })));
      setSplitMaterialsDraft(detail.materialsCostOverride !== null && detail.materialsCostOverride !== undefined
        ? String(detail.materialsCostOverride)
        : '');
      setSplitPiggyDraft(piggyDepositDraft(detail));
      setSplitOwnersDraft(editableOwnerShares(detail.ownerShares));
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось загрузить распределение');
      setTimeout(() => setBottomToast(null), 4000);
      setSelectedHistoryBookingId(null);
    } finally {
      setSplitLoading(false);
    }
  }, []);

  const openHistoryBooking = (bookingId: string) => {
    setSelectedHistoryBookingId(bookingId);
    setSplitDetail(null);
    void loadSplitDetail(bookingId);
  };

  // Движение денег в карточке записи (для копилки и остальных мест).
  // Грузим money-split при открытии модалки, чтобы рядом с карточкой услуги
  // было видно распределение: материалы → мастера (+доп) → копилка (по банкам) → владельцы.
  useEffect(() => {
    if (!showBookingDetail || !selectedBooking) return;
    const bookingId = selectedBooking.id;
    setPiggyBookingSplit(null);
    setPiggyBookingSplitLoading(true);
    let cancelled = false;
    (async () => {
      try {
        const detail = await apiRequest<MoneySplitDetail>(`/api/owner/bookings/${bookingId}/money-split`);
        if (!cancelled) setPiggyBookingSplit(detail);
      } catch {
        if (!cancelled) setPiggyBookingSplit(null);
      } finally {
        if (!cancelled) setPiggyBookingSplitLoading(false);
      }
    })();
    return () => { cancelled = true; };
  }, [showBookingDetail, selectedBooking?.id]);

  const closeHistoryBooking = () => {
    setSelectedHistoryBookingId(null);
    setSplitDetail(null);
    setArchiveHighlight(null);
  };

  const handleSaveMoneySplit = async () => {
    if (!splitDetail) return;
    setSplitSaving(true);
    try {
      const updated = await apiRequest<MoneySplitDetail>(`/api/owner/bookings/${splitDetail.id}/money-split`, {
        method: 'PUT',
        body: {
          workers: splitWorkersDraft.map(w => ({
            linkId: w.linkId,
            overrideEarned: w.overrideEarned !== null && w.overrideEarned !== undefined ? Math.round(w.overrideEarned) : null,
          })),
          materialsCost: splitMaterialsDraft.trim() === '' ? null : Math.round(Number(splitMaterialsDraft) || 0),
          piggyDeposit: splitPiggyDraft.trim() === '' ? null : Math.round(Number(splitPiggyDraft) || 0),
          owners: splitOwnersDraft.map(o => ({ ownerId: o.ownerId, amount: Number(o.amount) })),
        },
      });
      setSplitDetail(updated);
      setSplitWorkersDraft(updated.workers.map(w => ({ ...w, overrideEarned: w.overrideEarned ?? null })));
      setSplitMaterialsDraft(updated.materialsCostOverride !== null && updated.materialsCostOverride !== undefined
        ? String(updated.materialsCostOverride)
        : '');
      setSplitPiggyDraft(piggyDepositDraft(updated));
      setSplitOwnersDraft(editableOwnerShares(updated.ownerShares));
      setBottomToast('Распределение сохранено');
      setTimeout(() => setBottomToast(null), 3000);
      void fetchBookingsHistory();
      void fetchHistoryTotals();
      reloadBudgetAfterTransaction();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сохранить распределение');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setSplitSaving(false);
    }
  };

  const handleResetMoneySplit = async () => {
    if (!splitDetail) return;
    setSplitSaving(true);
    try {
      const updated = await apiRequest<MoneySplitDetail>(`/api/owner/bookings/${splitDetail.id}/money-split`, {
        method: 'PUT',
        body: { workers: splitDetail.workers.map(w => ({ linkId: w.linkId, overrideEarned: null })), materialsCost: null, piggyDeposit: null, owners: [] },
      });
      setSplitDetail(updated);
      setSplitWorkersDraft(updated.workers.map(w => ({ ...w, overrideEarned: null })));
      setSplitMaterialsDraft('');
      setSplitPiggyDraft('');
      setSplitOwnersDraft(editableOwnerShares(updated.ownerShares));
      setBottomToast('Сброшено к автоматическому расчёту');
      setTimeout(() => setBottomToast(null), 3000);
      void fetchBookingsHistory();
      void fetchHistoryTotals();
      reloadBudgetAfterTransaction();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сбросить распределение');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setSplitSaving(false);
    }
  };

  const handleStartOwnerReset = async () => {
    if (!resetPassword.trim()) {
      setResetError('Введите текущий пароль владельца, чтобы запросить код создателя.');
      return;
    }

    try {
      setResetLoadingStep('start');
      setResetError(null);
      setResetInfo(null);
      const response = await requestOwnerDatabaseReset(resetPassword.trim());
      setResetStage('code');
      setResetRequestId(response.requestId);
      setResetPreview(response.preview);
      setResetWarnings(response.warnings);
      setResetRequiredPhrase(response.confirmationPhrase);
      setResetCodeExpiresAt(response.creatorCodeExpiresAt);
      setResetFinalizeAfter(null);
      setResetCreatorCode('');
      setResetConfirmationPhrase('');
      setResetPassword('');
      setResetInfo(response.message);
    } catch (error) {
      setResetError(error instanceof Error ? error.message : 'Не удалось запросить код подтверждения.');
    } finally {
      setResetLoadingStep(null);
    }
  };

  const handleApproveOwnerReset = async () => {
    if (!resetRequestId) {
      setResetError('Сначала заново запросите код создателя.');
      return;
    }
    if (!resetCreatorCode.trim()) {
      setResetError('Введите код, который пришёл создателю в Telegram.');
      return;
    }
    if (!resetConfirmationPhrase.trim()) {
      setResetError('Введите контрольную фразу подтверждения.');
      return;
    }

    try {
      setResetLoadingStep('approve');
      setResetError(null);
      setResetInfo(null);
      const response = await approveOwnerDatabaseReset(resetRequestId, resetCreatorCode.trim(), resetConfirmationPhrase);
      setResetStage('armed');
      setResetPreview(response.preview);
      setResetWarnings(response.warnings);
      setResetFinalizeAfter(response.finalizeAfter);
      setResetCodeExpiresAt(null);
      setResetCreatorCode('');
      setResetInfo(response.message);
    } catch (error) {
      setResetError(error instanceof Error ? error.message : 'Не удалось подтвердить очистку.');
    } finally {
      setResetLoadingStep(null);
    }
  };

  const handleExecuteOwnerReset = async () => {
    if (!resetRequestId) {
      setResetError('Запрос на очистку потерян. Начните заново.');
      return;
    }

    try {
      setResetLoadingStep('execute');
      setResetError(null);
      const response = await executeOwnerDatabaseReset(resetRequestId);
      clearOwnerResetFlow();
      setBottomToast(response.message);
      setTimeout(() => setBottomToast(null), 5000);
    } catch (error) {
      setResetError(error instanceof Error ? error.message : 'Не удалось выполнить очистку CRM.');
    } finally {
      setResetLoadingStep(null);
    }
  };

  const handleAddExpense = async () => {
    if (budgetSaving || expenseAdded || !expenseForm.title.trim() || !expenseForm.amount) return;
    const dateValid = /^\d{2}\.\d{2}\.\d{4}$/.test(expenseForm.date) && parseFlexibleDate(expenseForm.date) !== null;
    if (!dateValid) return;
    const title = expenseForm.title;
    const amount = Number(expenseForm.amount);
    setBudgetSaving(true);
    try {
      await addExpense({ ...expenseForm, amount, clientRequestId: expenseRequestId.current });
      expenseRequestId.current = newPayRequestId();
      reloadFinance();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось добавить расход');
      setTimeout(() => setBottomToast(null), 4000);
      return;
    } finally {
      setBudgetSaving(false);
    }
    setExpenseAdded(true);
    setTimeout(() => {
      setExpenseAdded(false);
      setShowAddExpense(false);
      setExpenseForm({ title: '', amount: '', category: EXPENSE_CATEGORIES[0], resourceGroup: '', note: '', date: todayLabel });
      setBottomToast(`Расход "${title}" добавлен на сумму ${amount.toLocaleString('ru')} ₽`);
      setTimeout(() => setBottomToast(null), 4000);
    }, 1800);
  };

  // Task 5.1  -  open edit expense form
  const openEditExpense = (expense: Expense) => {
    setEditingExpense(expense);
    setEditExpenseForm({
      title: expense.title,
      amount: String(expense.amount),
      category: expense.category,
      date: expense.date,
      note: expense.note ?? '',
      resourceGroup: (expense.resourceGroup || '') as '' | 'wash' | 'detailing' | 'general',
    });
    setEditFinanceError(null);
  };

  // Task 5.1  -  save edited expense
  const handleSaveExpense = async () => {
    if (!editingExpense) return;
    const title = editExpenseForm.title.trim();
    if (!title) { setEditFinanceError('Название не может быть пустым'); return; }
    const amount = Number(editExpenseForm.amount);
    if (!Number.isFinite(amount) || amount < 1 || amount > 10_000_000) {
      setEditFinanceError('Сумма должна быть от 1 до 10 000 000');
      return;
    }
    if (!/^\d{2}\.\d{2}\.\d{4}$/.test(editExpenseForm.date)) {
      setEditFinanceError('Дата должна быть в формате ДД.ММ.ГГГГ');
      return;
    }
    setEditFinanceLoading(true);
    setEditFinanceError(null);
    try {
      await updateExpense(editingExpense.id, {
        title,
        amount,
        category: editExpenseForm.category,
        date: editExpenseForm.date,
        note: editExpenseForm.note || null,
        resourceGroup: editExpenseForm.resourceGroup,
      });
      setEditingExpense(null);
      reloadFinance();
      setBottomToast('Расход обновлён');
      setTimeout(() => setBottomToast(null), 3500);
    } catch (err) {
      if (err instanceof Error) {
        const msg = err.message;
        if (msg.includes('422') || msg.toLowerCase().includes('validation')) {
          setEditFinanceError('Ошибка валидации. Проверьте введённые данные.');
        } else if (msg.includes('404')) {
          setEditFinanceError('Запись не найдена. Возможно, она была удалена.');
        } else if (msg.includes('500')) {
          setEditFinanceError('Не удалось сохранить изменения. Попробуйте ещё раз.');
        } else if (msg.toLowerCase().includes('network') || msg.toLowerCase().includes('fetch')) {
          setEditFinanceError('Нет соединения с сервером.');
        } else {
          setEditFinanceError(msg || 'Не удалось сохранить изменения. Попробуйте ещё раз.');
        }
      } else {
        setEditFinanceError('Не удалось сохранить изменения. Попробуйте ещё раз.');
      }
    } finally {
      setEditFinanceLoading(false);
    }
  };

  // Task 6.1  -  open edit income form
  const openEditIncome = (income: Income) => {
    setEditingIncome(income);
    setEditIncomeForm({
      amount: String(income.amount),
      source: income.source,
      note: income.note ?? '',
      date: income.date,
      resourceGroup: (income.resourceGroup || '') as '' | 'wash' | 'detailing' | 'general',
    });
    setEditFinanceError(null);
  };

  // Task 6.1  -  save edited income
  const handleSaveIncome = async () => {
    if (!editingIncome) return;
    const source = editIncomeForm.source.trim();
    if (!source) { setEditFinanceError('Источник не может быть пустым'); return; }
    const amount = Number(editIncomeForm.amount);
    if (!Number.isFinite(amount) || amount < 1 || amount > 10_000_000) {
      setEditFinanceError('Сумма должна быть от 1 до 10 000 000');
      return;
    }
    if (!/^\d{2}\.\d{2}\.\d{4}$/.test(editIncomeForm.date)) {
      setEditFinanceError('Дата должна быть в формате ДД.ММ.ГГГГ');
      return;
    }
    setEditFinanceLoading(true);
    setEditFinanceError(null);
    try {
      await updateIncome(editingIncome.id, {
        amount,
        source,
        note: editIncomeForm.note || null,
        date: editIncomeForm.date,
        resourceGroup: editIncomeForm.resourceGroup,
      });
      setEditingIncome(null);
      reloadFinance();
      setBottomToast('Доход обновлён');
      setTimeout(() => setBottomToast(null), 3500);
    } catch (err) {
      if (err instanceof Error) {
        const msg = err.message;
        if (msg.includes('422') || msg.toLowerCase().includes('validation')) {
          setEditFinanceError('Ошибка валидации. Проверьте введённые данные.');
        } else if (msg.includes('404')) {
          setEditFinanceError('Запись не найдена. Возможно, она была удалена.');
        } else if (msg.includes('500')) {
          setEditFinanceError('Не удалось сохранить изменения. Попробуйте ещё раз.');
        } else if (msg.toLowerCase().includes('network') || msg.toLowerCase().includes('fetch')) {
          setEditFinanceError('Нет соединения с сервером.');
        } else {
          setEditFinanceError(msg || 'Не удалось сохранить изменения. Попробуйте ещё раз.');
        }
      } else {
        setEditFinanceError('Не удалось сохранить изменения. Попробуйте ещё раз.');
      }
    } finally {
      setEditFinanceLoading(false);
    }
  };

  const handleExport = async (kind: OwnerExportKind, params?: OwnerExportParams) => {
    const labels = {
      report: { noun: 'Excel-файл' },
      pdf: { noun: 'PDF' },
      'piggy-bank': { noun: 'Отчёт по копилке' },
    } as const;

    try {
      setExportingKind(kind);
      const fileName = await downloadOwnerExport(kind, params);
      let subtitle = `Файл ${fileName} скачан`;

      try {
        const delivery = await sendOwnerExportToTelegram(kind, params);
        subtitle = `${subtitle} и отправлен в Telegram`;
        setBottomToast(delivery.message);
        setTimeout(() => setBottomToast(null), 5000);
      } catch (deliveryError) {
        const deliveryMessage = deliveryError instanceof Error ? deliveryError.message : 'Не удалось отправить файл в Telegram';
        setBottomToast(`${labels[kind].noun} скачан, но отправка в Telegram не удалась: ${deliveryMessage}`);
        setTimeout(() => setBottomToast(null), 5000);
      }

      setExportSuccess({
        title: `${labels[kind].noun} экспортирован`,
        subtitle,
      });
      setTimeout(() => setExportSuccess(null), 3200);
    } catch (nextError) {
      const message = nextError instanceof Error ? nextError.message : 'Не удалось сформировать экспорт';
      setBottomToast(message);
      setTimeout(() => setBottomToast(null), 5000);
    } finally {
      setExportingKind(null);
    }
  };

  const openExportModal = (kind: 'report' | 'pdf' | 'piggy-bank') => {
    setExportModalKind(kind);
    setExportModalStep('segment');
    setExportModalSegment('all');
    setExportModalPeriod('daily');
    setExportModalDateFrom('');
    setExportModalDateTo('');
    setShowExportModal(true);
  };

  const handleExportWithParams = async () => {
    setShowExportModal(false);
    const kind = exportModalKind;
    const params: OwnerExportParams = {};
    const now = new Date();
    if (kind === 'piggy-bank') {
      // Копилка: выбор конкретной копилки + день / неделя (сб–пт) / месяц / свой график
      if (exportModalSegment !== 'all') {
        params.resource_group = exportModalSegment as 'wash' | 'detailing' | 'general';
      }
      if (exportModalPeriod === 'custom') {
        params.date_from = exportModalDateFrom;
        params.date_to = exportModalDateTo;
      } else if (exportModalPeriod === 'daily') {
        params.date_from = formatDate(now);
        params.date_to = formatDate(now);
      } else if (exportModalPeriod === 'weekly') {
        const daysSinceSaturday = (now.getDay() + 1) % 7;
        const weekStart = new Date(now);
        weekStart.setDate(now.getDate() - daysSinceSaturday);
        const weekEnd = new Date(weekStart);
        weekEnd.setDate(weekStart.getDate() + 6);
        params.date_from = formatDate(weekStart);
        params.date_to = formatDate(weekEnd);
      } else {
        const monthStart = new Date(now.getFullYear(), now.getMonth(), 1);
        const monthEnd = new Date(now.getFullYear(), now.getMonth() + 1, 0);
        params.date_from = formatDate(monthStart);
        params.date_to = formatDate(monthEnd);
      }
      await handleExport(kind, params);
      return;
    }
    params.segment = exportModalSegment as 'all' | 'wash' | 'detailing';
    if (exportModalPeriod === 'custom') {
      params.date_from = exportModalDateFrom;
      params.date_to = exportModalDateTo;
    } else {
      if (exportModalPeriod === 'daily') {
        params.date_from = formatDate(now);
        params.date_to = formatDate(now);
      } else {
        const weekAgo = new Date(now);
        weekAgo.setDate(now.getDate() - 6);
        params.date_from = formatDate(weekAgo);
        params.date_to = formatDate(now);
      }
    }
    await handleExport(kind, params);
  };

  const handleSummaryReport = async (period: 'daily' | 'weekly', segment: 'wash' | 'detailing') => {
    const key = `${period}-${segment}`;
    try {
      setSendingSummaryReport(key);
      const message = await sendOwnerSummaryReport(period, segment);
      setBottomToast(message);
      setTimeout(() => setBottomToast(null), 5000);
    } catch (nextError) {
      const message = nextError instanceof Error ? nextError.message : 'Не удалось отправить сводный отчёт';
      setBottomToast(message);
      setTimeout(() => setBottomToast(null), 5000);
    } finally {
      setSendingSummaryReport(null);
    }
  };

  const handleDeleteSettingsClient = async (clientId: string, clientName: string) => {
    const confirmed = window.confirm(`Удалить клиента "${clientName}"? Профиль и доступ в Mini App будут удалены, история записей останется.`);
    if (!confirmed) return;
    try {
      await deleteClient(clientId);
      if (settingsClientId === clientId) setSettingsClientId(null);
      setBottomToast('Клиент удалён');
      setTimeout(() => setBottomToast(null), 3000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось удалить клиента');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleSaveClientCard = async (clientId: string, options?: { adminOnly?: boolean }) => {
    const draft = clientCardDrafts[clientId];
    if (!draft) return;
    try {
      setSavingClientId(clientId);
      const draftHasCar = Object.prototype.hasOwnProperty.call(draft, 'car');
      const draftHasPlate = Object.prototype.hasOwnProperty.call(draft, 'plate');
      const draftHasPlateType = Object.prototype.hasOwnProperty.call(draft, 'plateType');
      const draftPlateType = ((draft.plateType || 'russian') as PlateType);
      const draftPlate = draftHasPlate ? normalizePlateInput(draft.plate ?? '', draftPlateType) : undefined;
      let vehicles = draftVehicles[clientId] ?? ownerClientVehicles(clientId);
      if (vehicles && vehicles.length > 0) {
        vehicles = vehicles.map((v, i) => ({ ...v, isMain: v.isMain ?? i === 0 }));
        const mainIdx = Math.max(vehicles.findIndex((v) => v.isMain), 0);
        vehicles = vehicles.map((v, i) =>
          i === mainIdx
            ? {
                ...v,
                car: draftHasCar ? (draft.car ?? '') : (v.car ?? ''),
                plate: draftHasPlate ? draftPlate ?? '' : (v.plate ?? ''),
                plateType: draftHasPlateType ? (draft.plateType || 'russian') : (v.plateType || 'russian'),
              }
            : v,
        );
      }
      await updateClientCard(clientId, options?.adminOnly
        ? { adminRating: draft.adminRating, adminNote: draft.adminNote, referralSource: draft.referralSource }
        : {
          name: draft.name,
          phone: draft.phone,
          car: draftHasCar ? draft.car : undefined,
          plate: draftPlate,
          plateType: draftHasPlateType ? draft.plateType : undefined,
          notes: draft.notes,
          debtBalance: Number(draft.debtBalance || 0),
          adminRating: draft.adminRating,
          adminNote: draft.adminNote,
          referralSource: draft.referralSource,
          ...(vehicles && vehicles.length > 0 ? { vehicles } : {}),
        });
      if (vehicles && vehicles.length > 0) {
        setDraftVehicles((prev) => {
          const next = { ...prev };
          delete next[clientId];
          return next;
        });
      }
      setEditingSettingsClientCard(false);
      setBottomToast('Карточка клиента сохранена');
      setTimeout(() => setBottomToast(null), 3000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сохранить карточку клиента');
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setSavingClientId(null);
    }
  };

  const handleSavePayrollSettings = async () => {
    try {
      await saveWorkerSettings(employeeSettings);
      loadPayrollData();
      setBottomToast('Настройки зарплат сохранены');
      setTimeout(() => setBottomToast(null), 3000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось сохранить зарплаты');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleSaveOverrideEarned = async (linkId: number) => {
    if (!linkId) return;
    const value = editingOverrideValue.trim();
    if (value === '') return;
    const num = Math.round(Number(value));
    if (isNaN(num) || num < 0) return;
    try {
      await apiRequest(`/api/payroll/booking-workers/${linkId}/override-earned`, {
        method: 'PUT',
        body: { overrideEarned: num },
      });
      setEditingOverrideLinkId(null);
      setEditingOverrideValue('');
      refreshSalaryDetail();
      reloadFinance();
    } catch {
      setBottomToast('Ошибка при сохранении');
    }
  };

  const handleCancelOverrideEarned = () => {
    setEditingOverrideLinkId(null);
    setEditingOverrideValue('');
  };

  const handleOpenServiceQuickEdit = (svc: Service, sourceBookingId: string) => {
    setServiceEditDraft({ id: svc.id, name: svc.name, category: svc.category, price: svc.price, duration: svc.duration, desc: svc.desc || '', sourceBookingId });
  };

  const handleSaveServiceQuickEdit = async () => {
    if (!serviceEditDraft) return;
    const draft = serviceEditDraft;
    const next = services.map(s => s.id === draft.id
      ? {
          ...s,
          name: draft.name.trim() || s.name,
          category: draft.category,
          resourceGroup: draft.category !== s.category ? serviceResourceGroupForCategory(draft.category) : s.resourceGroup,
          price: Math.max(0, Number(draft.price) || 0),
          duration: Math.max(1, Number(draft.duration) || 1),
          desc: draft.desc,
        }
      : s);
    setServicesState(next);
    try {
      await saveServices(next);
      setServiceEditDraft(null);
      refreshSalaryDetail();
      setBottomToast('Услуга сохранена');
      setTimeout(() => setBottomToast(null), 3000);
    } catch (e) {
      setBottomToast(e instanceof Error ? e.message : 'Не удалось сохранить услугу');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleAddBonus = async () => {
    if (!selectedSalaryWorkerId || !salaryDetail) return;
    const amount = Number(bonusAmount);
    if (!Number.isFinite(amount) || amount < 1) {
      setBottomToast('Укажите сумму премии');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    try {
      await createPayrollEntry({
        workerId: selectedSalaryWorkerId,
        kind: 'bonus',
        amount: Math.round(amount),
        note: bonusNote.trim() || 'Премия',
        period: payrollPeriod,
        clientRequestId: bonusRequestId.current,
        ...(payrollPeriod === 'custom' ? { dateFrom: payrollDateFrom, dateTo: payrollDateTo } : {}),
      });
      bonusRequestId.current = newPayRequestId();
      setBonusAmount('');
      setBonusNote('');
      setBottomToast(`Премия ${Math.round(amount).toLocaleString('ru')} ₽ для ${salaryDetail.workerName} начислена`);
      setTimeout(() => setBottomToast(null), 3000);
      refreshSalaryDetail();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось начислить премию');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleAddFine = async () => {
    if (!selectedSalaryWorkerId || !salaryDetail) return;
    const amount = Number(fineAmount);
    if (!Number.isFinite(amount) || amount < 1) {
      setBottomToast('Укажите сумму штрафа');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    try {
      await createPayrollEntry({
        workerId: selectedSalaryWorkerId,
        kind: 'fine',
        amount: Math.round(amount),
        note: fineNote.trim() || 'Штраф',
        period: payrollPeriod,
        clientRequestId: fineRequestId.current,
        ...(payrollPeriod === 'custom' ? { dateFrom: payrollDateFrom, dateTo: payrollDateTo } : {}),
      });
      fineRequestId.current = newPayRequestId();
      setFineAmount('');
      setFineNote('');
      setBottomToast(`Штраф ${Math.round(amount).toLocaleString('ru')} ₽ для ${salaryDetail.workerName} выписан`);
      setTimeout(() => setBottomToast(null), 3000);
      refreshSalaryDetail();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось выписать штраф');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleAddWriteOff = async () => {
    if (!selectedSalaryWorkerId || !salaryDetail) return;
    const amount = Number(writeOffAmount);
    if (!Number.isFinite(amount) || amount < 1) {
      setBottomToast('Укажите сумму списания');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    // kind="deduction" общий для штрафа и списания — мастер различает их
    // по примечанию (см. isWriteOffNote ниже). Поэтому произвольный текст
    // всегда отправляем с префиксом "Списание: ", иначе у мастера
    // операция отобразится как "Штраф".
    const rawWriteOffNote = writeOffNote.trim();
    const writeOffNoteToSend = !rawWriteOffNote
      ? 'Списание'
      : rawWriteOffNote.toLowerCase().startsWith('списан')
        ? rawWriteOffNote
        : `Списание: ${rawWriteOffNote}`;
    try {
      await createPayrollEntry({
        workerId: selectedSalaryWorkerId,
        kind: 'deduction',
        amount: Math.round(amount),
        note: writeOffNoteToSend,
        period: payrollPeriod,
        clientRequestId: deductionRequestId.current,
        ...(payrollPeriod === 'custom' ? { dateFrom: payrollDateFrom, dateTo: payrollDateTo } : {}),
      });
      deductionRequestId.current = newPayRequestId();
      setWriteOffAmount('');
      setWriteOffNote('');
      setBottomToast(`Списание ${Math.round(amount).toLocaleString('ru')} ₽ для ${salaryDetail.workerName} проведено`);
      setTimeout(() => setBottomToast(null), 3000);
      refreshSalaryDetail();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось провести списание');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleRepayPiggyDebt = async (workerId: string, amount: number) => {
    if (!workerId || !amount || amount <= 0) return;
    const workerName = workers.find(w => w.id === workerId)?.name || 'сотрудника';
    const ok = window.confirm(`Вернуть долг копилки ${amount.toLocaleString('ru')} ₽ для ${workerName}? Деньги уйдут из копилки человеку (выплата наружу), долг и баланс уменьшатся.`);
    if (!ok) return;
    try {
      await apiRequest('/api/owner/piggy-bank/repay', {
        method: 'POST',
        body: {
          workerId,
          amount,
          note: 'Погашение долга по копилке',
          clientRequestId: repayRequestId.current,
        },
      });
      repayRequestId.current = newPayRequestId();
      setBottomToast(`Долг ${amount.toLocaleString('ru')} ₽ погашен для ${workerName}`);
      setTimeout(() => setBottomToast(null), 3000);
      setRepayAmounts(p => {
        const n = { ...p };
        delete n[workerId];
        return n;
      });
      if (selectedSalaryWorkerId === workerId) setRepayDetailAmount('');
      reloadBudgetAfterTransaction();
      if (selectedSalaryWorkerId === workerId) {
        refreshSalaryDetail();
      }
      loadPayrollData();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось погасить долг');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleUpdateEntry = async () => {
    if (!editingEntryId || !selectedSalaryWorkerId) return;
    const amount = Number(editAmount);
    if (!Number.isFinite(amount) || amount < 0) {
      setBottomToast('Укажите корректную сумму');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    try {
      await apiRequest(`/api/payroll/entries/${editingEntryId}`, {
        method: 'PUT',
        body: { amount: Math.round(amount), note: editNote.trim() },
      });
      setEditingEntryId(null);
      setEditAmount('');
      setEditNote('');
      setBottomToast('Операция обновлена');
      setTimeout(() => setBottomToast(null), 3000);
      refreshSalaryDetail();
      reloadBudgetAfterTransaction();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Ошибка обновления');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleDeleteEntry = async () => {
    if (!editingEntryId || !selectedSalaryWorkerId) return;
    const confirmed = window.confirm('Удалить операцию? Связанная запись бюджета будет удалена тоже.');
    if (!confirmed) return;
    try {
      await apiRequest(`/api/payroll/entries/${editingEntryId}`, { method: 'DELETE' });
      setEditingEntryId(null);
      setEditAmount('');
      setEditNote('');
      setBottomToast('Операция удалена');
      setTimeout(() => setBottomToast(null), 3000);
      refreshSalaryDetail();
      reloadBudgetAfterTransaction();
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Ошибка удаления');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  const handleDispatchReminders = async () => {
    try {
      setSendingReminders(true);
      const response = await dispatchOwnerReminders({ targetDate: tomorrowLabel, force: true });
      setBottomToast(
        `${response.message} Клиентам: ${response.clientReminders}, мастерам: ${response.workerReminders}, Telegram: ${response.telegramDelivered}.`,
      );
      setTimeout(() => setBottomToast(null), 5000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось отправить напоминания');
      setTimeout(() => setBottomToast(null), 5000);
    } finally {
      setSendingReminders(false);
    }
  };

  const handleInactiveClientsReminder = async () => {
    try {
      setSendingInactiveReminder(true);
      const message = await remindAdminAboutInactiveClients();
      setBottomToast(message);
      setTimeout(() => setBottomToast(null), 5000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось отправить задачу админу');
      setTimeout(() => setBottomToast(null), 5000);
    } finally {
      setSendingInactiveReminder(false);
    }
  };

  const handleAddPenalty = async () => {
    if (!penaltyForm.workerId || !penaltyForm.title || !penaltyForm.reason) return;
    await addPenalty({
      workerId: penaltyForm.workerId,
      title: penaltyForm.title,
      reason: penaltyForm.reason,
    });
    const workerName = workers.find((worker) => worker.id === penaltyForm.workerId)?.name || 'мастер';
    setPenaltyForm({ workerId: penaltyForm.workerId, title: '', reason: '' });
    setBottomToast(`Жалоба сохранена для ${workerName}`);
    setTimeout(() => setBottomToast(null), 3000);
  };

  const handleRevokePenalty = async (penaltyId: string, workerName: string) => {
    await revokePenalty(penaltyId);
    setBottomToast(`Жалоба снята досрочно для ${workerName}`);
    setTimeout(() => setBottomToast(null), 3000);
  };

  const handleRevokeAllPenalties = async (workerId: string, workerName: string) => {
    const confirmed = window.confirm(`Снять все активные жалобы у мастера "${workerName}"?`);
    if (!confirmed) return;
    await revokeAllPenalties(workerId);
    setBottomToast(`Все активные жалобы сняты для ${workerName}`);
    setTimeout(() => setBottomToast(null), 3000);
  };

  const handleFireWorker = async (workerId: string, workerName: string) => {
    const employee = employeeSettings.find((item) => item.id === workerId);
    const employeeTitle = employee ? employeeRoleLabel(employee.role) : 'Сотрудник';
    const confirmed = window.confirm(`\u0423\u0432\u043e\u043b\u0438\u0442\u044c \u0441\u043e\u0442\u0440\u0443\u0434\u043d\u0438\u043a\u0430 "${workerName}"? \u0414\u043e\u0441\u0442\u0443\u043f \u0431\u0443\u0434\u0435\u0442 \u043e\u0442\u043a\u043b\u044e\u0447\u0451\u043d, \u0430 \u0431\u0443\u0434\u0443\u0449\u0438\u0435 \u0437\u0430\u043f\u0438\u0441\u0438 \u0441\u043d\u0438\u043c\u0443\u0442\u0441\u044f \u0441 \u0441\u043e\u0442\u0440\u0443\u0434\u043d\u0438\u043a\u0430.`);
    if (!confirmed) return;

    try {
      setEmployeeActionLoading({ type: 'fire', workerId });
      await fireWorker(workerId);
      setBottomToast(`${employeeTitle} ${workerName} \u0443\u0432\u043e\u043b\u0435\u043d`);
      setTimeout(() => setBottomToast(null), 3000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : `\u041d\u0435 \u0443\u0434\u0430\u043b\u043e\u0441\u044c \u0443\u0432\u043e\u043b\u0438\u0442\u044c ${employeeTitle.toLowerCase()}`);
      setTimeout(() => setBottomToast(null), 4000);
    } finally {
      setEmployeeActionLoading(null);
    }
  };

  const handleResetPassword = async () => {
    if (!resetPasswordTarget) return;
    if (resetPasswordValue.length < 8) {
      setResetPasswordError('Пароль должен содержать минимум 8 символов');
      return;
    }
    if (resetPasswordValue !== resetPasswordConfirm) {
      setResetPasswordError('Пароли не совпадают');
      return;
    }
    try {
      setEmployeeActionLoading({ type: 'reset-password', workerId: resetPasswordTarget.id });
      await resetWorkerPassword(resetPasswordTarget.id, resetPasswordValue);
      setResetPasswordTarget(null);
      setResetPasswordValue('');
      setResetPasswordConfirm('');
      setResetPasswordError('');
      setBottomToast(`Пароль сброшен для ${resetPasswordTarget.name}`);
      setTimeout(() => setBottomToast(null), 3000);
    } catch (error) {
      setResetPasswordError(error instanceof Error ? error.message : 'Не удалось сбросить пароль');
    } finally {
      setEmployeeActionLoading(null);
    }
  };

  const resetBookingForm = () => {
    setBookingWorkers([]);
    setNotifyBookingWorkers(true);
    const firstSvc = services[0];
    setBookingForm({
      clientId: '',
      clientName: '',
      clientPhone: '',
      noteEdit: undefined,
      car: '',
      plate: '',
      plateType: 'russian' as PlateType,
      service: firstSvc?.id || 's1',
      date: todayLabel,
      time: '10:00',
      box: '',
      status: 'admin_review',
      paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
      paymentSettled: false,
      price: firstSvc?.price || 0,
      duration: firstSvc?.duration || 30,
      referralSource: undefined,
      isRepeatVisit: false,
      isOutsource: false,
      outsourceAmount: 0,
      outsourcerId: '',
    });
  };

  const openBookingForClient = (client: RegisteredClient, status: BookingStatus = 'admin_review') => {
    const historyDate = new Date();
    historyDate.setDate(historyDate.getDate() - 1);
    const firstServiceId = services[0]?.id || 's1';
    const firstSvc = services[0];
    const availableBoxes = ownerBookingBoxes(firstServiceId, services, boxes);
    const defaultBox = availableBoxes[0]?.name || '';
    const clientVehicles = draftVehicles[client.id] ?? (client.vehicles?.length
      ? client.vehicles
      : [{ car: client.car || '', plate: client.plate || '', plateType: client.plateType || 'russian' }]);
    const mainVehicle = clientVehicles.find((v) => v.isMain) ?? clientVehicles[0] ?? { car: '', plate: '', plateType: '' };
    setBookingWorkers([]);
    setNotifyBookingWorkers(true);
    setBookingForm({
      clientId: client.id,
      clientName: client.name,
      clientPhone: client.phone,
      noteEdit: undefined,
      car: mainVehicle.car || client.car || '',
      plate: mainVehicle.plate || client.plate || '',
      plateType: ((mainVehicle.plateType || client.plateType) as PlateType) || 'russian',
      service: firstServiceId,
      date: status === 'completed' ? formatDate(historyDate) : todayLabel,
      time: '10:00',
      box: status !== 'completed' ? defaultBox : '',
      status,
      paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
      paymentSettled: false,
      price: firstSvc?.price || 0,
      duration: firstSvc?.duration || 30,
      referralSource: undefined,
      isRepeatVisit: false,
      isOutsource: false,
      outsourceAmount: 0,
      outsourcerId: '',
    });
    setShowCreateBooking(true);
  };

  const ownerClientVehicles = (clientId: string) => {
    const client = clients.find((c) => c.id === clientId);
    if (!client) return [];
    const source = draftVehicles[client.id] ?? (client.vehicles?.length ? client.vehicles : [{ car: client.car, plate: client.plate, plateType: client.plateType }]);
    return source.filter((vehicle) => vehicle.car || vehicle.plate);
  };
  const ownerClientMainVehicle = (clientId: string) => {
    const vehicles = ownerClientVehicles(clientId);
    return vehicles.find((vehicle) => vehicle.isMain) ?? vehicles[0];
  };
  const ownerNewBookingClient = findBookingClient(clients, ownerNewBookingForm);
  const bookingFormClient = findBookingClient(clients, bookingForm);
  const ownerNewBookingNote = resolveBookingNote(ownerNewBookingClient, ownerNewBookingForm.noteEdit);
  const bookingFormNote = resolveBookingNote(bookingFormClient, bookingForm.noteEdit);
  const ownerNewBookingClientVehicles = ownerClientVehicles(ownerNewBookingForm.clientId);
  const bookingFormClientVehicles = ownerClientVehicles(bookingForm.clientId);

  const handleCreateClient = async () => {
    const nextErrors: { name?: string; phone?: string; car?: string; plate?: string; general?: string } = {};
    const nameError = validatePersonName(createClientForm.name);
    if (nameError) nextErrors.name = nameError;
    // Телефон необязателен — валидируем только если введён
    if (createClientForm.phone.trim()) {
      const phoneError = validatePhoneValue(createClientForm.phone);
      if (phoneError) nextErrors.phone = phoneError;
    }
    if (normalizeVehicleInput(createClientForm.car)) {
      const carError = validateVehicleName(createClientForm.car);
      if (carError) nextErrors.car = carError;
    }
    if (normalizePlateInput(createClientForm.plate, createClientForm.plateType)) {
      const plateError = validatePlateValue(createClientForm.plate, createClientForm.plateType);
      if (plateError) nextErrors.plate = plateError;
    }
    setCreateClientErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) return;

    try {
      setCreateClientSaving(true);
      const created = await addClient({
        name: normalizePersonName(createClientForm.name),
        phone: createClientForm.phone.trim(),
        car: normalizeVehicleInput(createClientForm.car),
        plate: normalizePlateInput(createClientForm.plate, createClientForm.plateType),
        plateType: createClientForm.plateType,
        notes: createClientForm.notes.trim(),
        referralSource: createClientForm.referralSource,
      });
      setCreateClientForm({ name: '', phone: '', car: '', plate: '', plateType: 'russian', notes: '', referralSource: '' });
      setCreateClientErrors({});
      setShowCreateClient(false);
      setBottomToast('Клиент создан. Можно добавить прошлую запись в его историю.');
      setTimeout(() => setBottomToast(null), 3500);
      openBookingForClient(created);
    } catch (error) {
      setCreateClientErrors({
        general: error instanceof Error ? error.message : 'Не удалось создать клиента',
      });
    } finally {
      setCreateClientSaving(false);
    }
  };

  const handleCreateBooking = async () => {
    const svc = services.find((service) => service.id === bookingForm.service);
    const clientName = normalizePersonName(bookingForm.clientName);
    const clientPhone = bookingForm.clientPhone.trim();
    const normalizedCar = normalizeVehicleInput(bookingForm.car);
    const normalizedPlate = normalizePlateInput(bookingForm.plate, bookingForm.plateType);
    if (!clientName) {
      setBottomToast('Укажите имя клиента');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    const requiresScheduledSlot = ['new', 'confirmed', 'scheduled', 'in_progress'].includes(bookingForm.status);
    if (requiresScheduledSlot && !bookingForm.box.trim()) {
      setBottomToast('Для записи на это время укажите помещение');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    if (requiresScheduledSlot && !bookingForm.date.trim()) {
      setBottomToast('Укажите дату записи');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    if (requiresScheduledSlot && !bookingForm.time.trim()) {
      setBottomToast('Укажите время записи');
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }

    const outsourceProblem = (bookingForm.isOutsource
      ? !bookingForm.outsourcerId
        ? 'Выберите аутсорсера'
        : bookingForm.outsourceAmount <= 0
          ? 'Укажите сумму аутсорсеру'
          : bookingForm.outsourceAmount > bookingForm.price
            ? 'Сумма аутсорсеру больше цены услуги'
            : null
      : null);
    if (outsourceProblem) {
      setBottomToast(outsourceProblem);
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }

    const selectedWorkers: { workerId: string; workerName: string; percent: number; payType: 'percent' | 'fixed'; fixedAmount?: number }[] = [];
    bookingWorkers.forEach((item) => {
      const worker = workers.find((candidate) => candidate.id === item.id);
      if (worker) selectedWorkers.push({ workerId: worker.id, workerName: worker.name, percent: item.percent === '' ? 0 : item.percent, payType: item.payType || 'percent', fixedAmount: item.fixedAmount });
    });
    // Мягкое напоминание: услуга выбрана, но мастер не назначен — не блокируем сохранение
    const withoutMasterReminder = !bookingForm.isOutsource && Boolean(bookingForm.service) && selectedWorkers.length === 0;

    try {
      const booking = await addBooking({
        clientId: bookingForm.clientId || bookingFormClient?.id || '',
        clientName,
        clientPhone,
        service: svc?.name || bookingForm.service,
        serviceId: bookingForm.service,
        date: bookingForm.date.trim(),
        time: bookingForm.time.trim(),
        duration: bookingForm.duration || svc?.duration || 30,
        price: bookingForm.price,
        status: bookingForm.status,        workers: selectedWorkers,
        box: bookingForm.box.trim(),
        paymentType: bookingForm.paymentType,
        paymentSettled: bookingForm.paymentSettled,
        isOutsource: bookingForm.isOutsource,
        outsourceAmount: bookingForm.outsourceAmount,
        outsourcerId: bookingForm.isOutsource ? bookingForm.outsourcerId : undefined,
        car: normalizedCar,
        plate: normalizedPlate,
        plateType: bookingForm.plateType,
        notes: bookingFormNote,
        referralSource: bookingForm.referralSource,
        isRepeatVisit: bookingForm.isRepeatVisit,
        notifyWorkers: notifyBookingWorkers && selectedWorkers.length > 0 && bookingForm.status !== 'completed',
      });
      if (bookingForm.status !== 'completed') {
        await addNotification({ recipientRole: 'client', recipientId: booking.clientId, message: `Создана запись на ${svc?.name || bookingForm.service}  -  ${bookingForm.date} в ${bookingForm.time}`, read: false });
        await addNotification({ recipientRole: 'admin', message: `Новая запись: ${clientName}  -  ${bookingForm.date} в ${bookingForm.time}`, read: false });
      }
      setShowCreateBooking(false);
      resetBookingForm();
      setBottomToast(withoutMasterReminder ? 'Запись создана без мастера — услуга назначена, не забудьте выбрать исполнителя' : bookingForm.status === 'completed' ? 'Прошлая запись добавлена в историю клиента' : 'Запись создана и клиент уведомлён');
      setTimeout(() => setBottomToast(null), 4000);
    } catch (error) {
      setBottomToast(error instanceof Error ? error.message : 'Не удалось создать запись');
      setTimeout(() => setBottomToast(null), 4000);
    }
  };

  // Quick booking modal helpers (task 9.1)
  const ownerNewBookingMasterWorkers = workers.filter((worker) => worker.role === 'worker' || worker.role === 'owner');
  const ownerNewBookingLocationLabel = ownerLocationLabel(ownerNewBookingForm.serviceId, services);
  const totalOwnerNewBookingPercent = ownerNewBookingWorkers.reduce((sum, worker) => sum + (worker.percent === '' ? 0 : worker.percent), 0);

  const resetOwnerNewBookingDraft = () => {
    setOwnerNewBookingSaveSuccess(null);
    setOwnerNewBookingSaving(false);
    setOwnerNewBookingErrors({});
setOwnerNewBookingWorkers([]);
    setOwnerNewBookingMaterials([]);
    setOwnerNewBookingForm({
      clientId: '',
      clientName: '',
      clientPhone: '',
      service: '',
      serviceId: '',
      date: '',
      time: '',
      box: '',
      price: 0,
      duration: 30,
      car: '',
      plate: '',
      plateType: 'russian' as PlateType,
      noteEdit: undefined,
      status: 'admin_review',
      paymentType: 'cash' as 'cash' | 'transfer' | 'invoice',
paymentSettled: false,
      isOutsource: false,
      outsourceAmount: 0,
      outsourcerId: '',
      referralSource: undefined,
      isRepeatVisit: false,
    });
  };

  const closeOwnerNewBookingModal = () => {
    setShowOwnerNewBooking(false);
    resetOwnerNewBookingDraft();
  };

  const validateOwnerNewBookingForm = () => {
    const nextErrors: { clientName?: string; clientPhone?: string; car?: string; plate?: string; date?: string; time?: string; general?: string } = {};
    if (normalizePersonName(ownerNewBookingForm.clientName)) {
      const nameError = validatePersonName(ownerNewBookingForm.clientName);
      if (nameError) nextErrors.clientName = nameError;
    }
    if (ownerNewBookingForm.clientPhone.trim()) {
      const phoneError = validatePhoneValue(ownerNewBookingForm.clientPhone);
      if (phoneError) nextErrors.clientPhone = phoneError;
    }
    if (normalizeVehicleInput(ownerNewBookingForm.car)) {
      const carError = validateVehicleName(ownerNewBookingForm.car);
      if (carError) nextErrors.car = carError;
    }
    if (normalizePlateInput(ownerNewBookingForm.plate, ownerNewBookingForm.plateType)) {
      const plateError = validatePlateValue(ownerNewBookingForm.plate, ownerNewBookingForm.plateType);
      if (plateError) nextErrors.plate = plateError;
    }
    const hasDate = Boolean(ownerNewBookingForm.date.trim());
    const hasTime = Boolean(ownerNewBookingForm.time.trim());
    const requiresScheduledSlot = ['new', 'confirmed', 'scheduled', 'in_progress'].includes(ownerNewBookingForm.status);
    if (requiresScheduledSlot) {
      if (!hasDate) nextErrors.date = 'Укажите дату записи';
      if (!hasTime) nextErrors.time = 'Укажите время записи';
    } else if (ownerNewBookingForm.status !== 'completed' && (hasDate || hasTime)) {
      if (!hasDate) nextErrors.date = 'Укажите дату или очистите дату и время';
      else if (!hasTime) nextErrors.time = 'Укажите время или очистите дату и время';
    }
    if (requiresScheduledSlot && !ownerNewBookingForm.box.trim()) nextErrors.general = 'Укажите помещение для записи';
    setOwnerNewBookingErrors(nextErrors);
    return Object.keys(nextErrors).length === 0;
  };

  const handleSaveOwnerNewBooking = async (notify: boolean) => {
    setOwnerNewBookingErrors({});
    if (!validateOwnerNewBookingForm()) return;
    const svc = services.find((s) => s.id === ownerNewBookingForm.serviceId);
    const normalizedClientName = normalizePersonName(ownerNewBookingForm.clientName);
    const normalizedCar = normalizeVehicleInput(ownerNewBookingForm.car);
    const normalizedPlate = normalizePlateInput(ownerNewBookingForm.plate, ownerNewBookingForm.plateType);
    const hasDateTime = Boolean(ownerNewBookingForm.date.trim() && ownerNewBookingForm.time.trim());
    const parsedDate = hasDateTime ? parseFlexibleDate(ownerNewBookingForm.date.trim()) : null;
    if (hasDateTime && !parsedDate) {
      setOwnerNewBookingErrors({ date: 'Укажите дату в формате ДД.ММ.ГГГГ' });
      return;
    }
    const clientLabel = normalizedClientName || 'Клиент без имени';
    const carLabel = [normalizedCar, normalizedPlate].filter(Boolean).join(', ') || 'Авто не указано';
    const createdWorkers: { workerId: string; workerName: string; percent: number; payType: 'percent' | 'fixed'; fixedAmount?: number }[] = ownerNewBookingWorkers.map((item) => {
      const worker = ownerNewBookingMasterWorkers.find((candidate) => candidate.id === item.id);
      return { workerId: item.id, workerName: worker?.name || '', percent: item.percent === '' ? 0 : item.percent, payType: item.payType || 'percent', fixedAmount: item.fixedAmount };
    });
    // Мягкое напоминание: услуга назначена, но мастер забыт — не блокируем сохранение
    const outsourceProblem = (ownerNewBookingForm.isOutsource
      ? !ownerNewBookingForm.outsourcerId
        ? 'Выберите аутсорсера'
        : ownerNewBookingForm.outsourceAmount <= 0
          ? 'Укажите сумму аутсорсеру'
          : ownerNewBookingForm.outsourceAmount > ownerNewBookingForm.price
            ? 'Сумма аутсорсеру больше цены услуги'
            : null
      : null);
    if (outsourceProblem) {
      setBottomToast(outsourceProblem);
      setTimeout(() => setBottomToast(null), 3000);
      return;
    }
    const withoutMasterReminder = !ownerNewBookingForm.isOutsource && Boolean(ownerNewBookingForm.serviceId) && createdWorkers.length === 0;
    const normalizedDate = parsedDate ? formatDate(parsedDate) : '';
    try {
      setOwnerNewBookingSaving(true);
      await addBooking({
        clientId: ownerNewBookingForm.clientId || ownerNewBookingClient?.id || '',
        clientName: normalizedClientName,
        clientPhone: ownerNewBookingForm.clientPhone.trim(),
        service: svc?.name || ownerNewBookingForm.service,
        serviceId: ownerNewBookingForm.serviceId,
        date: normalizedDate,
        time: ownerNewBookingForm.time.trim(),
        duration: ownerNewBookingForm.duration || svc?.duration || 30,
        price: ownerNewBookingForm.price,
        status: ownerNewBookingForm.status,
        workers: createdWorkers,
        box: ownerNewBookingForm.box.trim() || 'По согласованию',
        paymentType: ownerNewBookingForm.paymentType,
        paymentSettled: ownerNewBookingForm.paymentSettled,
        isOutsource: ownerNewBookingForm.isOutsource,
        outsourceAmount: ownerNewBookingForm.outsourceAmount,
        outsourcerId: ownerNewBookingForm.isOutsource ? ownerNewBookingForm.outsourcerId : undefined,
        car: normalizedCar,
        plate: normalizedPlate,
        plateType: ownerNewBookingForm.plateType,
        notes: ownerNewBookingNote,
        referralSource: ownerNewBookingForm.referralSource,
        isRepeatVisit: ownerNewBookingForm.isRepeatVisit,
        notifyWorkers: notify,
        materials: ownerNewBookingMaterials.map(m => ({
          ...m,
          qty: typeof m.qty === 'string' ? (parseFloat(m.qty) || 0) : m.qty,
          id: '',
        })),
      });
      const requestScheduleLabel = hasDateTime
        ? `${normalizedDate} ${ownerNewBookingForm.time.trim()}`
        : 'без даты и времени';
      await addNotification({ recipientRole: 'owner', message: `${clientLabel} вЂў ${carLabel} вЂў ${requestScheduleLabel}`, read: false });
      await addNotification({ recipientRole: 'admin', message: `Новая запись: ${clientLabel} • ${requestScheduleLabel}`, read: false });
      setOwnerNewBookingSaveSuccess(notify ? 'notify' : 'silent');
      if (withoutMasterReminder) {
        setBottomToast('Запись сохранена без мастера — услуга назначена, не забудьте выбрать исполнителя');
        setTimeout(() => setBottomToast(null), 4000);
      }
      setTimeout(() => {
        closeOwnerNewBookingModal();
      }, 1800);
    } catch (error) {
      setOwnerNewBookingErrors({
        general: error instanceof Error ? error.message : 'Не удалось сохранить запись',
      });
    } finally {
      setOwnerNewBookingSaving(false);
    }
  };

  const validateOwnerEditSlot = (
    dateValue: string,
    timeValue: string,
    durationMinutes: number,
    // График работы проверяем только для активных статусов: завершённую/отменённую
    // запись можно сохранить на любое время и с любой длительностью.
    checkSchedule = true,
  ): { date?: string; time?: string } => {
    const nextErrors: { date?: string; time?: string } = {};
    const parsedDate = parseFlexibleDate(dateValue.trim());
    if (!parsedDate) {
      nextErrors.date = 'Укажите дату в формате ДД.ММ.ГГГГ';
      return nextErrors;
    }
    const scheduleDay = schedule.find((entry) => entry.dayIndex === getScheduleDayIndex(parsedDate));
    if (checkSchedule && (!scheduleDay || !scheduleDay.active)) {
      nextErrors.date = 'На выбранную дату запись недоступна';
    }
    const slotStart = parseOwnerBookingMinutes(timeValue.trim());
    if (slotStart === null) {
      nextErrors.time = 'Укажите время в формате ЧЧ:ММ';
      return nextErrors;
    }
    if (checkSchedule && !nextErrors.date && scheduleDay) {
      const openMinutes = parseOwnerBookingMinutes(scheduleDay.open);
      const closeMinutes = parseOwnerBookingMinutes(scheduleDay.close);
      const slotEnd = slotStart + Math.max(1, durationMinutes);
      if (openMinutes === null || closeMinutes === null) {
        nextErrors.time = 'Для этого дня не настроены часы работы';
      } else if (slotStart < openMinutes || slotEnd > closeMinutes) {
        const startTimeLabel = timeValue.trim();
        nextErrors.time = slotStart < openMinutes
          ? `Время начала ${startTimeLabel} раньше открытия ${scheduleDay.open} (рабочее время ${scheduleDay.open}-${scheduleDay.close})`
          : `Запись на ${startTimeLabel} с длительностью ${durationMinutes} мин заканчивается в ${formatSlotMinutesLabel(slotEnd)}, позже закрытия ${scheduleDay.close} (рабочее время ${scheduleDay.open}-${scheduleDay.close})`;
      }
    }
    return nextErrors;
  };

  const openOwnerFullEditMode = (initialStatus?: BookingStatus) => {
    if (!selectedBooking) return;
    setOwnerBookingEditMode('full');
    setOwnerBookingEditError(null);
    setOwnerBookingEditFull({
      status: initialStatus || selectedBooking.status,
      date: selectedBooking.date || todayLabel,
      time: selectedBooking.time || '10:00',
      box: selectedBooking.box || boxes[0]?.name || 'Бокс 1',
      notes: selectedBooking.notes || '',
      car: selectedBooking.car || '',
      plate: selectedBooking.plate || '',
      plateType: (selectedBooking.plateType as PlateType) || 'russian',
      clientName: selectedBooking.clientName || '',
      clientPhone: selectedBooking.clientPhone || '',
      paymentType: selectedBooking.paymentType || 'cash',
      paymentSettled: selectedBooking.paymentSettled ?? false,
      serviceId: selectedBooking.serviceId || '',
      price: Math.max(0, selectedBooking.price - (selectedBooking.additionalServices || []).reduce((s, as) => s + (as.priceMode === 'subtract' ? 0 : as.price), 0) - (selectedBooking.services || []).reduce((s, svc) => s + svc.price, 0)),
      duration: selectedBooking.duration,
      referralSource: (selectedBooking as any).referralSource || '',
    });
  };

  const handleSaveOwnerBookingEdit = async () => {
    if (!selectedBooking || !ownerBookingEditMode) return;
    setOwnerBookingEditSaving(true);
    setOwnerBookingEditError(null);
    try {
      let patch: Record<string, unknown> = {};
      if (ownerBookingEditMode === 'full') {
        const editServiceId = ownerBookingEditFull.serviceId || selectedBooking.serviceId;
        const svc = services.find(s => s.id === editServiceId);
        const isDetailing = svc?.category === 'Детейлинг';
        const requiresScheduledSlot = !isDetailing || ownerBookingEditFull.status !== 'admin_review';
        const slotChanged = ownerBookingEditFull.date !== selectedBooking.date
          || ownerBookingEditFull.time !== selectedBooking.time
          || ownerBookingEditFull.duration !== selectedBooking.duration;
        const statusNeedsSlot = ['new', 'confirmed', 'scheduled', 'in_progress'].includes(ownerBookingEditFull.status);
        if (slotChanged || statusNeedsSlot) {
          const slotErrors = validateOwnerEditSlot(ownerBookingEditFull.date, ownerBookingEditFull.time, ownerBookingEditFull.duration, statusNeedsSlot);
          if (slotErrors.date || slotErrors.time) {
            setOwnerBookingEditError(slotErrors.date || slotErrors.time || 'Проверьте дату и время');
            return;
          }
        }
        if (requiresScheduledSlot && !ownerBookingEditFull.box.trim()) {
          setOwnerBookingEditError('Укажите бокс для записи');
          return;
        }
        patch = {
          status: ownerBookingEditFull.status,
          date: requiresScheduledSlot ? ownerBookingEditFull.date.trim() : (ownerBookingEditFull.date.trim() || selectedBooking.date),
          time: requiresScheduledSlot ? ownerBookingEditFull.time.trim() : (ownerBookingEditFull.time.trim() || selectedBooking.time || '00:00'),
          box: requiresScheduledSlot ? ownerBookingEditFull.box.trim() : (ownerBookingEditFull.box.trim() || 'По согласованию'),
          notes: ownerBookingEditFull.notes.trim() || undefined,
          car: ownerBookingEditFull.car.trim() || undefined,
          plate: normalizePlateInput(ownerBookingEditFull.plate, ownerBookingEditFull.plateType) || undefined,
          plateType: ownerBookingEditFull.plateType,
          clientName: ownerBookingEditFull.clientName.trim() || undefined,
          clientPhone: ownerBookingEditFull.clientPhone.trim() || undefined,
          paymentType: ownerBookingEditFull.paymentType,
          paymentSettled: ownerBookingEditFull.paymentSettled,
          serviceId: ownerBookingEditFull.serviceId || undefined,
          referralSource: ownerBookingEditFull.referralSource || '',
          price: Math.max(0, (ownerBookingEditFull.price || 0) + (selectedBooking.additionalServices || []).reduce((s, as) => s + (as.priceMode === 'subtract' ? 0 : as.price), 0) + (selectedBooking.services || []).reduce((s, svc) => s + svc.price, 0)),
        };
      } else if (ownerBookingEditMode === 'status') {
        const statusNeedsSlot = ['new', 'confirmed', 'scheduled', 'in_progress'].includes(ownerBookingEditStatus);
        if (statusNeedsSlot && (!selectedBooking.date || !selectedBooking.time)) {
          setOwnerBookingEditError('Для этого статуса нужны дата и время  -  укажите их в режиме «Полное»');
          openOwnerFullEditMode(ownerBookingEditStatus);
          return;
        }
        patch = { status: ownerBookingEditStatus, ...(ownerBookingEditStatus === 'completed' ? { paymentSettled: true } : {}) };
      } else if (ownerBookingEditMode === 'price') {
        const price = Number(ownerBookingEditPrice);
        if (isNaN(price) || price < 0) {
          setOwnerBookingEditError('Введите корректную цену');
          return;
        }
        patch = { price };
      } else if (ownerBookingEditMode === 'workers') {
        patch = {
          workers: ownerBookingEditWorkers.map(w => {
            const worker = workers.find(wk => wk.id === w.id);
            return { workerId: w.id, workerName: worker?.name || '', percent: w.percent === '' ? 0 : w.percent, payType: w.payType || 'percent', fixedAmount: w.fixedAmount };
          }),
        };
      } else if (ownerBookingEditMode === 'datetime') {
        if (!ownerBookingEditDate || !parseFlexibleDate(ownerBookingEditDate)) {
          setOwnerBookingEditError('Введите корректную дату');
          return;
        }
        const slotChanged = ownerBookingEditDate !== selectedBooking.date || ownerBookingEditTime !== selectedBooking.time;
        const statusNeedsSlot = ['new', 'confirmed', 'scheduled', 'in_progress'].includes(selectedBooking.status);
        if (slotChanged || statusNeedsSlot) {
          const slotErrors = validateOwnerEditSlot(ownerBookingEditDate, ownerBookingEditTime, selectedBooking.duration, statusNeedsSlot);
          if (slotErrors.date || slotErrors.time) {
            setOwnerBookingEditError(slotErrors.date || slotErrors.time || 'Проверьте дату и время');
            return;
          }
        }
        patch = { date: ownerBookingEditDate, time: ownerBookingEditTime };
      } else if (ownerBookingEditMode === 'materials') {
        const normalized = ownerBookingEditMaterials.map(m => ({
          id: '',
          stockItemId: m.stockItemId || null,
          name: m.name,
          qty: typeof m.qty === 'string' ? (parseFloat(m.qty) || 0) : m.qty,
          unit: m.unit,
          unitPrice: m.unitPrice,
        })).filter(m => m.qty > 0 && m.name.trim());
        // allow empty list to clear materials
        patch = { materials: normalized } as any;
      }
      await updateBooking(selectedBooking.id, patch as any);
      setSelectedBooking(prev => prev ? {
        ...prev,
        ...patch,
        ...(patch as any).materials ? { materials: (patch as any).materials.map((m: any, i: number) => ({ id: `tmp-${i}-${m.stockItemId || m.name}`, stockItemId: m.stockItemId, name: m.name, qty: m.qty, unit: m.unit, unitPrice: m.unitPrice })) } : {},
        service: (patch as any).serviceId ? (services.find(s => s.id === (patch as any).serviceId)?.name || prev.service) : prev.service,
        price: (patch as any).serviceId ? Math.max(0, (ownerBookingEditFull.price || 0) + (selectedBooking.additionalServices || []).reduce((s, as) => s + (as.priceMode === 'subtract' ? 0 : as.price), 0) + (selectedBooking.services || []).reduce((s, svc) => s + svc.price, 0)) : prev.price,
        duration: (patch as any).serviceId ? (ownerBookingEditFull.duration || prev.duration) : prev.duration,
      } as typeof prev : null);
      setOwnerBookingEditMode(null);
    } catch (error) {
      setOwnerBookingEditError(error instanceof Error ? error.message : 'Не удалось сохранить изменения');
    } finally {
      setOwnerBookingEditSaving(false);
    }
  };

  const handleCancelOwnerBooking = async () => {
    if (!selectedBooking) return;
    if (selectedBooking.status === 'cancelled') return;
    const name = selectedBooking.clientName || `запись #${selectedBooking.id.slice(0, 6)}`;
    const picked = await askCancelReason('cancelled', name);
    if (!picked) return;
    try {
      await updateBooking(selectedBooking.id, { status: 'cancelled', ...picked });
      setSelectedBooking((current) => (current ? { ...current, status: 'cancelled' } : null));
      setOwnerBookingEditMode(null);
      setOwnerBookingEditError(null);
    } catch (error) {
      setOwnerBookingEditError(error instanceof Error ? error.message : 'Не удалось отменить запись');
    }
  };

  const handleOpenOwnerAddService = () => {
    setOwnerAddServiceDraft({ serviceId: '', price: 0, duration: 30, priceMode: 'add', isOutsource: false, outsourceAmount: 0, outsourcerId: '' });
    setOwnerAddServiceWorkers([]);
    setOwnerAddServiceError(null);
    setOwnerAddServiceSaving(false);
    setShowOwnerAddService(true);
  };

  const handleAddOwnerService = async () => {
    if (!selectedBooking) return;
    setOwnerAddServiceSaving(true);
    setOwnerAddServiceError(null);
    try {
      if (ownerAddServiceDraft.isOutsource && !ownerAddServiceDraft.outsourcerId) throw new Error('Выберите аутсорсера');
      const svc = liveServices.find(s => s.id === ownerAddServiceDraft.serviceId);
      const workersList = ownerAddServiceWorkers.map(w => {
        const worker = workers.find(wk => wk.id === w.id);
        return { workerId: w.id, workerName: worker?.name || '', percent: w.percent === '' ? 0 : w.percent as number, payType: w.payType || 'percent', fixedAmount: w.fixedAmount };
      });
      const updatedBooking = await addBookingAdditionalService(selectedBooking.id, {
        serviceId: ownerAddServiceDraft.serviceId,
        name: svc?.name || 'Доп. услуга',
        price: ownerAddServiceDraft.price,
        duration: ownerAddServiceDraft.duration,
        priceMode: ownerAddServiceDraft.priceMode,
        isOutsource: ownerAddServiceDraft.isOutsource,
        outsourceAmount: ownerAddServiceDraft.isOutsource ? ownerAddServiceDraft.outsourceAmount : 0,
        outsourcerId: ownerAddServiceDraft.isOutsource ? ownerAddServiceDraft.outsourcerId : undefined,
        workers: ownerAddServiceDraft.isOutsource ? [] : workersList,
      });
      setSelectedBooking(updatedBooking);
      setShowOwnerAddService(false);
    } catch (err: any) {
      setOwnerAddServiceError(err?.detail || err?.message || 'Ошибка при добавлении услуги');
    } finally {
      setOwnerAddServiceSaving(false);
    }
  };

  const handleOpenOwnerEditAsvc = (asvc: AdditionalService) => {
    setOwnerEditAsvcId(asvc.id);
    setOwnerEditAsvcDraft({ price: asvc.price, duration: asvc.duration, priceMode: asvc.priceMode || 'add', isOutsource: !!asvc.isOutsource, outsourceAmount: asvc.outsourceAmount || 0, outsourcerId: asvc.outsourcerId || '' });
    setOwnerEditAsvcWorkers(asvc.workers.map(w => ({ id: w.workerId, percent: w.percent, payType: w.payType || 'percent', fixedAmount: w.fixedAmount })));
    setOwnerEditAsvcError(null);
    setOwnerEditAsvcSaving(false);
  };

  const handleSaveOwnerEditAsvc = async () => {
    if (!selectedBooking || !ownerEditAsvcId) return;
    setOwnerEditAsvcSaving(true);
    setOwnerEditAsvcError(null);
    try {
      if (ownerEditAsvcDraft.isOutsource && !ownerEditAsvcDraft.outsourcerId) throw new Error('Выберите аутсорсера');
      const workersList = ownerEditAsvcWorkers.map(w => {
        const worker = workers.find(wk => wk.id === w.id);
        return { workerId: w.id, workerName: worker?.name || '', percent: w.percent === '' ? 0 : w.percent as number, payType: w.payType || 'percent', fixedAmount: w.fixedAmount };
      });
      const updatedBooking = await updateBookingAdditionalService(selectedBooking.id, ownerEditAsvcId, {
        price: ownerEditAsvcDraft.price,
        duration: ownerEditAsvcDraft.duration,
        priceMode: ownerEditAsvcDraft.priceMode,
        isOutsource: ownerEditAsvcDraft.isOutsource,
        outsourceAmount: ownerEditAsvcDraft.isOutsource ? ownerEditAsvcDraft.outsourceAmount : 0,
        outsourcerId: ownerEditAsvcDraft.isOutsource ? ownerEditAsvcDraft.outsourcerId : undefined,
        workers: ownerEditAsvcDraft.isOutsource ? [] : workersList,
      });
      setSelectedBooking(updatedBooking);
      setOwnerEditAsvcId(null);
    } catch (err: any) {
      setOwnerEditAsvcError(err?.detail || err?.message || 'Ошибка при сохранении услуги');
    } finally {
      setOwnerEditAsvcSaving(false);
    }
  };

  // Храним выбранную дату, чтобы после загрузки истории пересчитать и сумму, и список.
  const openRevenueDay = (date: string) => setKpiModal({ kind: 'revenue', date });
  const kpiModal = useMemo((): KpiModalData | { kind: 'loading'; title: string } | null => {
    if (kpiSelection?.kind !== 'revenue') return kpiSelection;
    const dateLabel = kpiSelection.date;
    if (needsEarlierBookings(bookingHistoryFrom, dateLabel)) return { kind: 'loading', title: `Выручка ${dateLabel}` };
    const yesterday = parseFlexibleDate(todayLabel);
    yesterday?.setDate(yesterday.getDate() - 1);
    const title = dateLabel === todayLabel
      ? 'Выручка сегодня'
      : yesterday && dateLabel === formatDate(yesterday)
        ? 'Выручка вчера'
        : `Выручка ${dateLabel}`;
    return {
      kind: 'bookings',
      title,
      color: primary,
      totalLabel: 'завершено',
      ...revenueDay(bookings, dateLabel),
      revenueDate: dateLabel,
    };
  }, [kpiSelection, bookingHistoryFrom, bookings, primary, todayLabel]);
  const visibleKpiBookings = kpiModal?.kind === 'bookings' ? searchBookings(kpiModal.bookings, kpiBookingQuery) : [];
  const isFutureDay = (day: Date) => {
    const today = parseFlexibleDate(todayLabel);
    return today ? day > today : false;
  };
  const shiftRevenueDay = (dateLabel: string, delta: number) => {
    const next = parseFlexibleDate(dateLabel);
    if (!next) return;
    next.setDate(next.getDate() + delta);
    if (!isFutureDay(next)) openRevenueDay(formatDate(next));
  };

  const kpiCards = [
    {
      label: 'Выручка сегодня',
      value: `${todayRevenue.total.toLocaleString('ru')} ₽`,
      paymentBreakdown: todayRevenue,
      icon: TrendingUp,
      color: primary,
      action: () => openRevenueDay(todayLabel),
    },
    {
      label: 'Расходы за неделю',
      value: `${totalExpenses.toLocaleString('ru')} ₽`,
      icon: DollarSign,
      color: '#FF6B6B',
      action: () => setKpiModal({
        kind: 'expenses',
        title: 'Расходы за неделю',
        color: '#FF6B6B',
        total: totalExpenses,
        expenses: [...weeklyExpenses].sort((a, b) => b.date.localeCompare(a.date)),
      }),
    },
    {
      label: 'Прибыль за неделю',
      value: `${Math.abs(profit).toLocaleString('ru')} ₽${profit < 0 ? ' (убыток)' : ''}`,
      icon: BarChart3,
      color: profit >= 0 ? accent : '#FF6B6B',
      action: () => setKpiModal({
        kind: 'finance',
        title: 'Прибыль за неделю',
        color: profit >= 0 ? accent : '#FF6B6B',
        revenue: totalRevenue,
        incomes: totalIncomes,
        expenses: totalExpenses,
        outsource: totalOutsource,
        profit,
      }),
    },
    {
      label: 'На уточнении',
      value: pipelineCounts.adminReview,
      icon: Users,
      color: '#F59E0B',
      action: () => setShowStatusList('admin_review'),
    },
  ];

  const byService = useMemo(() => {
    const totals = new Map<string, { count: number; revenue: number }>();
    for (const booking of weeklyCompletedBookings) {
      const total = totals.get(booking.serviceId);
      if (total) {
        total.count++;
        total.revenue += booking.price;
      } else totals.set(booking.serviceId, { count: 1, revenue: booking.price });
    }
    return services.flatMap(service => {
      const total = totals.get(service.id);
      return total ? [{ name: service.name.split(' ')[0], ...total }] : [];
    });
  }, [services, weeklyCompletedBookings]);
  const dayLabel = formatDate(new Date());
  const revenueWeek = useMemo(() => {
    const days = new Map(getLastNDates(7).map(date => [
      formatDate(date), {
        day: date.toLocaleDateString('ru-RU', { weekday: 'short' }).replace('.', ''),
        revenue: 0,
        expenses: 0,
      },
    ]));
    for (const booking of completedBookings) {
      const day = days.get(booking.date);
      if (day) day.revenue += booking.price;
    }
    for (const expense of budgetExpenses) {
      const day = days.get(expense.date);
      if (day) day.expenses += expense.amount;
    }
    return Array.from(days.values());
  }, [completedBookings, budgetExpenses, dayLabel]);
  const statusData = [
    { name: 'Новые', status: 'new' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'new').length, color: '#6366F1' },
    { name: 'Подтверждены', status: 'confirmed' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'confirmed').length, color: '#06B6D4' },
    { name: 'Запланировано', status: 'scheduled' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'scheduled').length, color: '#3B82F6' },
    { name: 'В работе', status: 'in_progress' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'in_progress').length, color: '#EAB308' },
    { name: 'Завершено', status: 'completed' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'completed').length, color: '#22C55E' },
    { name: 'Не приехал', status: 'no_show' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'no_show').length, color: '#F97316' },
    { name: 'Отменено', status: 'cancelled' as BookingStatus, value: weeklyBookings.filter(b => b.status === 'cancelled').length, color: '#EF4444' },
  ].filter(s => s.value > 0);
  // Статистика отказов — за последние 30 дней.
  const cancelStatsBookings = useMemo(() => {
    const from = new Date();
    from.setHours(0, 0, 0, 0);
    from.setDate(from.getDate() - 29);
    return bookings.filter(booking => {
      const parsed = parseFlexibleDate(booking.date);
      return parsed !== null && parsed >= from;
    });
  }, [bookings, dayLabel]);
  const topServiceName = [...byService].sort((left, right) => right.revenue - left.revenue)[0]?.name || 'Нет данных';
  const waitingForCalendar = page === 'calendar' && !!bookingHistoryFrom && (
    !!calendarBookingQuery.trim() ||
    needsEarlierBookings(bookingHistoryFrom, ownerCalendarView === 'month' ? ownerCalendarMonth : selectedCalendarDate)
  );
  const { ownerCalendarBookingsByDate, ownerCalendarUndatedBookings } = useMemo(() => {
    const byDate: Record<string, Booking[]> = Object.create(null);
    const undated: Booking[] = [];
    if (page === 'calendar' && !waitingForCalendar) {
      for (const booking of bookings) {
        if (booking.status === 'cancelled') continue;
        const date = booking.date?.trim();
        if (date) (byDate[date] ??= []).push(booking);
        else undated.push(booking);
      }
      for (const day of Object.values(byDate)) day.sort((a, b) => a.time.localeCompare(b.time));
    }
    return { ownerCalendarBookingsByDate: byDate, ownerCalendarUndatedBookings: undated };
  }, [bookings, page, waitingForCalendar]);
  const visibleCalendarBookings = page === 'calendar' && !waitingForCalendar && calendarBookingQuery.trim() ? searchBookings(bookings, calendarBookingQuery) : [];
  const visibleTodayBookings = page === 'dashboard' ? searchBookings(todayBookings, todayBookingQuery) : [];
  const visibleArchiveBookings = useMemo(() => searchBookings(archiveData?.bookings ?? [], archiveBookingQuery), [archiveData, archiveBookingQuery]);
  const ownerCalendarMonthCells = ownerBuildMonthCells(ownerCalendarMonth);
  const ownerCalendarMonthLabel = ownerMonthTitle(ownerCalendarMonth);
  const ownerCalendarMonthLoads = ownerCalendarMonthCells
    .filter((cell) => cell.dateLabel)
    .map((cell) => ownerCalendarBookingsByDate[cell.dateLabel]?.length || 0);
  const ownerCalendarMonthMaxLoad = Math.max(1, ...ownerCalendarMonthLoads, 0);
  const calendarBookings = ownerCalendarBookingsByDate[selectedCalendarDate] ?? [];
  const ownerCalendarSelectedDayHours = ownerCalendarDayHours(schedule, selectedCalendarDate);
  const ownerCalendarHourSlots = ownerGroupBookingsByHour(
    calendarBookings,
    ownerCalendarSelectedDayHours.open,
    ownerCalendarSelectedDayHours.close,
  );
  const ownerCalendarUntimedBookings = calendarBookings.filter((booking) => parseOwnerBookingMinutes(booking.time) === null);
  const ownerCalendarSelectedDayTitle = parseFlexibleDate(selectedCalendarDate)?.toLocaleDateString('ru-RU', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
  }) || selectedCalendarDate;
  const ownerCalendarLoadColors = OWNER_CALENDAR_LOAD_COLORS;
  const waitingForPiggy = useMemo(() => page === 'piggy-bank' && !!bookingHistoryFrom && !!piggyBank &&
    hasMissingPiggyBookings(bookings, piggyTab, piggyBankTxs, piggyBank.notInPiggy ?? []),
  [page, bookingHistoryFrom, bookings, piggyTab, piggyBankTxs, piggyBank]);
  const waitingForClients = !!bookingHistoryFrom && !isAccountant && page === 'settings' && settingsSection === 'clients';
  const reportsOpen = page === 'reports' && !bookingHistoryFrom;
  const clientInsights = useMemo(() => {
    if (!reportsOpen) return [];
    const byClient = new Map<string, Booking[]>();
    for (const booking of bookings) {
      const history = byClient.get(booking.clientId);
      if (history) history.push(booking);
      else byClient.set(booking.clientId, [booking]);
    }
    return clients.map((client) => {
      const clientBookings = byClient.get(client.id) ?? [];
      const clientCompleted = clientBookings.filter((booking) => booking.status === 'completed');
      const favoriteServiceEntry = Object.entries(
        clientCompleted.reduce<Record<string, number>>((acc, booking) => {
          acc[booking.service] = (acc[booking.service] || 0) + 1;
          return acc;
        }, {}),
      ).sort((left, right) => right[1] - left[1])[0];
      return {
        ...client,
        visits: clientCompleted.length,
        totalSpent: clientCompleted.reduce((sum, booking) => sum + booking.price, 0),
        activeCount: clientBookings.filter((booking) => ['new', 'confirmed', 'scheduled', 'in_progress'].includes(booking.status)).length,
        favoriteService: favoriteServiceEntry?.[0] || 'Нет данных',
        lastVisit: clientCompleted[0]?.date || clientBookings[0]?.date || 'Пока нет',
      };
    }).sort((left, right) => right.totalSpent - left.totalSpent);
  }, [reportsOpen, clients, bookings]);
  const clientQuery = clientSearch.trim().toLowerCase();
  const filteredClientInsights = clientQuery ? clientInsights.filter((client) => {
    return [client.name, client.phone, client.car, client.plate, client.favoriteService].some((value) =>
      value.toLowerCase().includes(clientQuery),
    );
  }) : clientInsights;

  const ownerStatusLabel = (status: string) => ({
    new: 'Новая',
    confirmed: 'Подтв.',
    scheduled: 'Запл.',
    in_progress: 'В работе',
    completed: 'Завершено',
    no_show: 'Не приехал',
    admin_review: 'Уточнение',
    cancelled: 'Отменена',
  }[status] || status);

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

  const ownerStatusColor = (status: string) => ({
    new: 'bg-indigo-500',
    confirmed: 'bg-cyan-500',
    scheduled: 'bg-blue-500',
    in_progress: 'bg-yellow-500',
    completed: 'bg-green-500',
    no_show: 'bg-orange-500',
    admin_review: 'bg-amber-500',
    cancelled: 'bg-red-500',
  }[status] || 'bg-slate-500');

  const piggyBankLabel = (key: string) => ({
    wash: 'копилка мойки',
    detailing: 'копилка детейлинга',
    self_service: 'копилка самообслуживания',
    general: 'общая копилка',
  }[key] || (key ? `копилка «${key}»` : 'копилка'));

  const SwitchToggle = ({ value, onChange }: { value: boolean; onChange: () => void }) => (
    <button onClick={onChange} className="w-11 h-6 rounded-full relative transition-all shrink-0"
      style={{ background: value ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
      <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${value ? 'left-6' : 'left-1'}`} />
    </button>
  );

  // Подпись источника записи: «Бот» / «Google» / «Вручную» (общий компонент SourceBadge).

  const SettingRow = ({ label, desc, value, onChange }: { label: string; desc?: string; value: boolean; onChange: () => void }) => (
    <div className={`${glass} rounded-xl p-4 mb-2 flex items-center justify-between`}>
      <div className="flex-1 mr-3">
        <div className="text-sm font-medium">{label}</div>
        {desc && <div className={`text-xs ${sub}`}>{desc}</div>}
      </div>
      <SwitchToggle value={value} onChange={onChange} />
    </div>
  );

  return (
    <div className={`${isDark ? 'dark' : ''} atmosfera-shell ${bg} ${text} min-h-screen flex flex-col`} data-owner-build="2026-04-03-5">
      {cancelReasonDialog}
      {/* Header */}
      <div className={`work-header ${glass} flex items-center justify-between`}>
        <div className="min-w-0">
          <div className="text-[16px] font-bold tracking-tight leading-tight">{financeRoleTitle}</div>
          <div className={`text-[11px] uppercase tracking-[.14em] ${sub}`}>ATMOSFERA</div>
        </div>
        <div className="flex items-center gap-1.5">
          {staffProfile?.extraRoles && staffProfile.extraRoles.length > 0 && (
            <div className="relative">
              <button onClick={() => {
                const nextRole = staffProfile.extraRoles?.find(r => r !== session?.role) || staffProfile.role;
                if (nextRole && nextRole !== session?.role) {
                  void switchRole(nextRole as Role);
                }
              }} className={`px-2 py-1.5 rounded-xl text-xs font-medium ${glass}`} style={{ color: primary }}>
                {session?.role === 'owner' ? 'Владелец  →  Админ' : session?.role === 'admin' ? 'Админ  →  Владелец' : 'Сменить роль'}
              </button>
            </div>
          )}
          <button onClick={() => { setShowNotifications(true); markAllNotificationsRead(financeNotificationRole); }} className={`p-2 rounded-xl ${glass} relative`}>
            <Bell size={18} strokeWidth={1.75} />
            {unreadCount > 0 && <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center">{unreadCount}</span>}
          </button>
          <button onClick={() => { setShowFinancePanel(true); loadPiggyBank(); }} className={`p-2 rounded-xl ${glass}`}><Wallet size={18} strokeWidth={1.75} /></button>
          <button onClick={() => setShowOwnerNewBooking(true)} className="p-2 rounded-xl text-white" style={{ background: primary }}><Plus size={18} strokeWidth={1.75} /></button>
        </div>
      </div>

      {(piggyError || walletError) && (
        <div role="alert" className="px-4 py-2 text-sm text-red-500">{piggyError || walletError}</div>
      )}
      {/* Content */}
      <div className="flex-1 overflow-y-auto pb-20">
        <Suspense fallback={<div role="status" className="p-4 text-sm">Загрузка...</div>}>
        <AnimatePresence mode="wait">
          {(waitingForClients || waitingForPiggy || (page === 'reports' && bookingHistoryFrom)) && (
            <BookingHistoryNotice key="booking-history" onBack={() => { setSettingsSection(null); setPage('dashboard'); }} />
          )}

          {/* в”Ђв”Ђ CALENDAR в”Ђв”Ђ */}
          {page === 'calendar' && (
            <motion.div key="calendar" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <div className="mb-4">
                <BookingSearchField value={calendarBookingQuery} onChange={setCalendarBookingQuery} />
              </div>
              {waitingForCalendar ? (
                <BookingHistoryNotice onBack={() => {
                  setCalendarBookingQuery('');
                  const today = parseFlexibleDate(todayLabel) || new Date();
                  setOwnerCalendarMonth(new Date(today.getFullYear(), today.getMonth(), 1));
                  setSelectedCalendarDate(todayLabel);
                  setOwnerCalendarView('month');
                }} />
              ) : calendarBookingQuery.trim() ? (
                <div className="space-y-2">
                  {visibleCalendarBookings.length === 0 && <p className={`text-sm ${sub}`}>По этому запросу записей нет</p>}
                  {visibleCalendarBookings.map((booking) => (
                    <button
                      key={booking.id}
                      type="button"
                      onClick={() => ownerOpenBookingDetail(booking, setSelectedBooking, setShowBookingDetail)}
                      className={`${glass} block w-full rounded-xl p-3 text-left`}
                    >
                      <span className="block text-sm font-medium">{booking.clientName} · {booking.service}</span>
                      <span className={`block text-xs ${sub}`}>
                        {[booking.date, booking.time, booking.car, booking.plate].filter(Boolean).join(' · ')}
                      </span>
                    </button>
                  ))}
                </div>
              ) : ownerCalendarView === 'month' ? (
                <>
                  <div className={`${glass} rounded-2xl p-4 mb-4`}>
                    <div className="flex items-center justify-between gap-2 mb-4">
                      <button
                        type="button"
                        onClick={() => setOwnerCalendarMonth((current) => new Date(current.getFullYear(), current.getMonth() - 1, 1))}
                        className={`p-2 rounded-xl ${isDark ? 'bg-white/6' : 'bg-black/5'}`}
                        aria-label="Предыдущий месяц"
                      >
                        <ChevronLeft size={18} strokeWidth={1.75} />
                      </button>
                      <div className="text-center min-w-0">
                        <div className="font-semibold">{ownerCalendarMonthLabel}</div>
                        <div className={`text-xs ${sub} mt-0.5`}>Нажмите на день, чтобы открыть расписание по часам</div>
                      </div>
                      <button
                        type="button"
                        onClick={() => setOwnerCalendarMonth((current) => new Date(current.getFullYear(), current.getMonth() + 1, 1))}
                        className={`p-2 rounded-xl ${isDark ? 'bg-white/6' : 'bg-black/5'}`}
                        aria-label="Следующий месяц"
                      >
                        <ChevronRight size={18} strokeWidth={1.75} />
                      </button>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        const today = parseFlexibleDate(todayLabel) || new Date();
                        setOwnerCalendarMonth(new Date(today.getFullYear(), today.getMonth(), 1));
                        setSelectedCalendarDate(todayLabel);
                        setOwnerCalendarView('day');
                      }}
                      className="w-full mb-4 py-2.5 rounded-xl text-sm font-medium"
                      style={{ background: `${primary}18`, color: primary }}
                    >
                      Сегодня · {todayLabel}
                    </button>
                    <div className="grid grid-cols-7 gap-1 mb-1">
                      {OWNER_CALENDAR_WEEKDAYS.map((weekday) => (
                        <div key={weekday} className={`text-center text-[11px] font-medium ${sub} py-1`}>{weekday}</div>
                      ))}
                    </div>
                    <div className="grid grid-cols-7 gap-1">
                      {ownerCalendarMonthCells.map((cell, index) => {
                        if (!cell.date || !cell.dateLabel) {
                          return <div key={`empty-${index}`} className="aspect-square" />;
                        }
                        const dayBookings = ownerCalendarBookingsByDate[cell.dateLabel] || [];
                        const loadTone = ownerCalendarLoadTone(dayBookings.length, ownerCalendarMonthMaxLoad);
                        const loadWidth = dayBookings.length > 0
                          ? `${Math.max(24, Math.round((dayBookings.length / ownerCalendarMonthMaxLoad) * 100))}%`
                          : '100%';
                        const isToday = cell.dateLabel === todayLabel;
                        return (
                          <button
                            key={cell.dateLabel}
                            type="button"
                            onClick={() => {
                              setSelectedCalendarDate(cell.dateLabel);
                              setOwnerCalendarView('day');
                            }}
                            className={`aspect-square rounded-xl p-1.5 flex flex-col items-stretch text-left transition-transform active:scale-[0.98] border ${
                              isToday ? 'border-2' : 'border-transparent'
                            }`}
                            style={{
                              background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.04)',
                              borderColor: isToday ? primary : 'transparent',
                            }}
                          >
                            <div className="flex items-start justify-between gap-1">
                              <span className={`text-sm font-semibold ${isToday ? '' : ''}`} style={isToday ? { color: primary } : undefined}>
                                {cell.date.getDate()}
                              </span>
                              {dayBookings.length > 0 && (
                                <span
                                  className="text-[10px] font-semibold px-1.5 py-0.5 rounded-full text-white min-w-[18px] text-center"
                                  style={{ background: ownerCalendarLoadColors[loadTone] }}
                                >
                                  {dayBookings.length}
                                </span>
                              )}
                            </div>
                            <div className="mt-auto pt-2">
                              <div
                                className="h-1.5 rounded-full transition-all"
                                style={{
                                  width: loadWidth,
                                  background: ownerCalendarLoadColors[loadTone],
                                }}
                              />
                            </div>
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>Загруженность</div>
                    <div className="flex flex-wrap gap-3 text-xs">
                      {[
                        { tone: 'empty' as const, label: 'Нет нагрузки' },
                        { tone: 'medium' as const, label: 'Средняя' },
                        { tone: 'heavy' as const, label: 'Высокая' },
                      ].map((item) => (
                        <div key={item.tone} className="flex items-center gap-2">
                          <span className="w-8 h-2 rounded-full" style={{ background: ownerCalendarLoadColors[item.tone] }} />
                          <span className={sub}>{item.label}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                  {ownerCalendarUndatedBookings.length > 0 && (
                    <div className={`${glass} rounded-2xl p-4 mt-4`}>
                      <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>Без даты  -  требует уточнения</div>
                      <div className="space-y-2">
                        {ownerCalendarUndatedBookings.map((booking) => (
                          <button
                            key={booking.id}
                            type="button"
                            onClick={() => ownerOpenBookingDetail(booking, setSelectedBooking, setShowBookingDetail)}
                            className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3 w-full text-left`}
                          >
                            <div className="flex items-start gap-2">
                              <div className="flex items-center gap-1.5 min-w-0 overflow-hidden">
                                <div className="font-medium text-sm truncate">{booking.clientName || 'Без имени'}</div>
                                <SourceBadge source={booking.source} />
                              </div>
                              <span className={`text-[10px] px-1.5 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(booking.status)}`}>
                                {ownerStatusLabel(booking.status)}
                              </span>
                            </div>
                            <div className={`text-xs ${sub} mt-1 truncate`}>{booking.service} · {booking.box}</div>
                            {(booking.car || booking.plate) && (
                              <div className={`text-xs ${sub} mt-0.5 truncate`}>
                                {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                              </div>
                            )}
                            <div className={`text-xs ${sub} mt-1`}>{booking.price.toLocaleString('ru')} ₽</div>
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              ) : (
                <>
                  <div className="flex items-center gap-2 mb-4">
                    <button
                      type="button"
                      onClick={() => setOwnerCalendarView('month')}
                      className={`flex items-center gap-2 px-3 py-2 rounded-xl text-sm ${isDark ? 'bg-white/6' : 'bg-black/5'}`}
                    >
                      <ArrowLeft size={16} strokeWidth={1.75} />
                      Месяц
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setSelectedCalendarDate(todayLabel);
                        const today = parseFlexibleDate(todayLabel) || new Date();
                        setOwnerCalendarMonth(new Date(today.getFullYear(), today.getMonth(), 1));
                      }}
                      className="px-3 py-2 rounded-xl text-sm"
                      style={{ background: `${primary}18`, color: primary }}
                    >
                      Сегодня
                    </button>
                  </div>
                  <div className={`${glass} rounded-2xl p-4 mb-4`}>
                    <div className="flex items-start justify-between gap-3 mb-1">
                      <div>
                        <h2 className="font-semibold capitalize">{ownerCalendarSelectedDayTitle}</h2>
                        <div className={`text-sm ${sub} mt-1`}>
                          {calendarBookings.length} {calendarBookings.length === 1 ? 'запись' : calendarBookings.length < 5 ? 'записи' : 'записей'}
                          {` · ${Math.floor(ownerCalendarSelectedDayHours.open / 60)}:00 - ${Math.floor(ownerCalendarSelectedDayHours.close / 60)}:00`}
                        </div>
                      </div>
                      <CalendarDays size={22} strokeWidth={1.75} style={{ color: primary }} />
                    </div>
                  </div>
                  {calendarBookings.length === 0 ? (
                    <div className={`${glass} rounded-2xl p-8 text-center`}>
                      <CalendarDays size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                      <p className={sub}>На этот день записей нет</p>
                    </div>
                  ) : (
                    <div className={`${glass} rounded-2xl p-3`}>
                      <div className="divide-y" style={{ borderColor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)' }}>
                        {ownerCalendarHourSlots.map((slot) => (
                          <div key={slot.hourLabel} className="flex gap-3 py-2 first:pt-0 last:pb-0">
                            <div className={`w-10 shrink-0 pt-0.5 text-[11px] font-medium tabular-nums ${sub}`}>
                              {slot.hourLabel}
                            </div>
                            <div className="flex-1 min-w-0 space-y-1">
                              {slot.bookings.map((booking) => (
                                <button
                                  key={booking.id}
                                  type="button"
                                  onClick={() => ownerOpenBookingDetail(booking, setSelectedBooking, setShowBookingDetail)}
                                  className={`w-full flex items-center gap-2 rounded-lg px-2 py-1.5 text-left min-w-0 ${
                                    isDark ? 'bg-white/[0.04] hover:bg-white/[0.07]' : 'bg-black/[0.03] hover:bg-black/[0.05]'
                                  }`}
                                >
                                  <span className={`w-0.5 self-stretch rounded-full shrink-0 ${ownerStatusColor(booking.status)}`} />
                                  <div className="flex-1 min-w-0 overflow-hidden">
                                    <div className="text-xs font-medium truncate">
                                      <span className="tabular-nums">{booking.time}</span>
                                      {' '}
                                      <SourceBadge source={booking.source} className="mr-1" />
                                      {booking.isRepeatVisit && (
                                        <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный</span>
                                      )}
                                      {booking.clientName || 'Без имени'}
                                    </div>
                                    <div className={`text-[11px] truncate ${sub}`}>
                                      {booking.service}
                                      {booking.box ? ` · ${booking.box}` : ''}
                                    </div>
                                    {(booking.car || booking.plate) && (
                                      <div className={`text-[11px] truncate ${sub}`}>
                                        {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                                      </div>
                                    )}
                                  </div>
                                </button>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                  {ownerCalendarUntimedBookings.length > 0 && (
                    <div className={`${glass} rounded-2xl p-4 mt-4`}>
                      <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>Без точного времени</div>
                      <div className="space-y-2">
                        {ownerCalendarUntimedBookings.map((booking) => (
                          <button
                            key={booking.id}
                            type="button"
                            onClick={() => ownerOpenBookingDetail(booking, setSelectedBooking, setShowBookingDetail)}
                            className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3 w-full text-left`}
                          >
                            <div className="flex items-start gap-2">
                              <div className="font-medium text-sm flex items-center gap-1.5 min-w-0 overflow-hidden">
                                <span className="truncate">{booking.clientName || 'Без имени'}</span>
                                <SourceBadge source={booking.source} />
                                {booking.isRepeatVisit && (
                                  <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный</span>
                                )}
                              </div>
                              <span className={`text-[10px] px-1.5 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(booking.status)}`}>
                                {ownerStatusLabel(booking.status)}
                              </span>
                            </div>
                            <div className={`text-xs ${sub} mt-1 truncate`}>{booking.service} · {booking.box}</div>
                            {(booking.car || booking.plate) && (
                              <div className={`text-xs ${sub} mt-0.5 truncate`}>
                                {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                              </div>
                            )}
                          </button>
                        ))}
                      </div>
                    </div>
                  )}
                </>
              )}
            </motion.div>
          )}


          {/* в”Ђв”Ђ DASHBOARD в”Ђв”Ђ */}
          {page === 'dashboard' && (
            <>
            <motion.div key="dashboard" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <div className="grid grid-cols-2 gap-3 mb-4">
                {kpiCards.map(card => (
                  <motion.button key={card.label} whileTap={{ scale: 0.96 }} onClick={card.action}
                    className={`${glass} rounded-2xl p-4 text-left active:opacity-80`}>
                    <div className="flex items-center gap-2 mb-2">
                      <card.icon size={15} strokeWidth={1.75} style={{ color: card.color }} />
                      <span className={`text-xs ${sub}`}>{card.label}</span>
                      <span className="ml-auto flex items-center gap-1" onClick={(e) => e.stopPropagation()}>
                        <EditAmountPencil primary={primary} size={11} title={`Изменить сумму — ${card.label} (открыть детализацию для правок)`} onClick={() => card.action()} />
                        <ChevronRight size={12} strokeWidth={1.75} className={sub} />
                      </span>
                    </div>
                    <div className="font-bold" style={{ color: card.color }}>{card.value}</div>
                    <div className={`text-[10px] ${sub} mt-1`}>
                      {card.paymentBreakdown ? <RevenuePaymentBreakdown {...card.paymentBreakdown} /> : 'Подробнее'}
                    </div>
                  </motion.button>
                ))}
              </div>
              {/* Open shift */}
              {!isAccountant && (
                <button
                  onClick={() => { setPage('settings'); setSettingsSection('shift'); }}
                  className="w-full mb-4 rounded-2xl px-4 py-4 flex items-center justify-between text-white font-semibold active:opacity-90 transition-all"
                  style={{ background: `linear-gradient(135deg, ${primary}, ${accent})` }}
                >
                  <span className="flex items-center gap-2.5">
                    <Clock size={18} strokeWidth={1.75} />
                    Открытие смены
                  </span>
                  <ChevronRight size={18} strokeWidth={1.75} />
                </button>
              )}
              {/* Today bookings */}
              <div className="mb-4">
                <div className="flex items-center justify-between mb-3">
                  <h3 className="font-semibold text-sm">Сегодня  -  {todayLabel}</h3>
                  <span className={`text-sm ${sub}`}>{todayBookings.length} записей</span>
                </div>
                {(() => {
                  const withoutMaster = todayBookings.filter((b) => !b.isOutsource && (!b.workers || b.workers.length === 0) && b.status !== 'cancelled' && b.status !== 'completed');
                  if (withoutMaster.length === 0) return null;
                  return (
                    <div className="flex items-center gap-2 text-amber-600 text-xs rounded-2xl px-3 py-2.5 mb-3" style={{ background: 'rgba(245,158,11,0.12)' }}>
                      <AlertCircle size={14} strokeWidth={1.75} className="shrink-0" />
                      <span>Напоминание: {withoutMaster.length} {withoutMaster.length === 1 ? 'запись без мастера' : 'записей без мастера'} — услуга назначена, исполнитель не выбран</span>
                    </div>
                  );
                })()}
                <div className="mb-3">
                  <BookingSearchField value={todayBookingQuery} onChange={setTodayBookingQuery} />
                </div>
                <div className="space-y-3">
                  {visibleTodayBookings.length === 0 ? (
                    <div className={`${glass} rounded-2xl p-8 text-center`}>
                      <CalendarDays size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                      <p className={sub}>{todayBookingQuery.trim() ? 'Сегодня совпадений нет' : 'Записей на сегодня нет'}</p>
                    </div>
                  ) : visibleTodayBookings.map(booking => (
                    <motion.button key={booking.id} whileTap={{ scale: 0.98 }}
                      onClick={() => { setSelectedBooking(booking); setShowBookingDetail(true); }}
                      className={`${glass} rounded-2xl p-4 w-full text-left`}>
                      <div className="flex items-start gap-3">
                        <div className={`w-1 self-stretch rounded-full ${booking.status === 'new' ? 'bg-indigo-500' : booking.status === 'confirmed' ? 'bg-cyan-500' : booking.status === 'scheduled' ? 'bg-blue-500' : booking.status === 'in_progress' ? 'bg-yellow-500' : booking.status === 'completed' ? 'bg-green-500' : booking.status === 'no_show' ? 'bg-orange-500' : 'bg-red-500'}`} />
                        <div className="flex-1">
                          <div className="flex items-start gap-2 mb-1">
                            <div className="font-semibold text-sm flex items-center gap-1.5 min-w-0 overflow-hidden">
                              <span className="truncate">{booking.time} · {booking.clientName}</span>
                              <SourceBadge source={booking.source} />
                              {booking.isRepeatVisit && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный</span>
                              )}
                            </div>
                            {booking.status === 'completed' && !booking.paymentSettled && (<span className="text-[10px] px-1.5 py-0.5 rounded-full shrink-0 bg-red-500/15 text-red-500">Не оплачено</span>)}<span className={`text-[10px] px-1.5 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(booking.status)}`}>{ownerStatusLabel(booking.status)}</span>
                          </div>
                          <div className={`text-sm ${sub}`}>{booking.service}</div>
                          {(booking.car || booking.plate) && (
                            <div className={`text-xs ${sub} mt-0.5`}>
                              {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                            </div>
                          )}
                          <div className="flex justify-between mt-2">
                            <span className={`text-xs ${sub}`}>{booking.box} · {booking.duration} мин</span>
                            <span className="text-sm font-semibold">{booking.price.toLocaleString('ru')} ₽</span>
                          </div>
                          {booking.workers.length > 0 ? (
                            <div className={`text-xs ${sub} mt-1`}>Мастера: {booking.workers.map(w => {
                              const _fixed = isFixedMasterService(services, booking.serviceId, booking.service);
                              if (_fixed) return `${w.workerName} · фикс ${formatFixedMasterAmount()}`;
                              if (w.payType === 'fixed') return `${w.workerName} · ${(w.fixedAmount || 0).toLocaleString('ru')} ₽`;
                              const _addTotal = (booking.additionalServices || []).reduce((s: number, as: any) => s + (as.priceMode === 'subtract' ? 0 : Number(as.price) || 0), 0);
                              const _legacyTotal = (booking.services || []).reduce((s: number, svc: any) => s + (Number(svc.price) || 0), 0);
                              const _base = Math.max(0, (Number(booking.price) || 0) - _addTotal - _legacyTotal - bookingMainOutsource(booking));
                              const _pct = w.percent === '' || w.percent == null ? 0 : Number(w.percent) || 0;
                              const _earned = Math.round(_base * _pct / 100);
                              return `${w.workerName} ${w.percent === '' ? 0 : w.percent}% · ${_earned.toLocaleString('ru')} ₽`;
                            }).join(', ')}</div>
                          ) : !booking.isOutsource && booking.status !== 'cancelled' ? (
                            <div className="flex items-center gap-1.5 text-amber-600 text-xs mt-1.5 font-medium">
                              <AlertCircle size={13} strokeWidth={1.75} className="shrink-0" />Мастер не назначен — нажмите, чтобы назначить
                            </div>
                          ) : null}
                        </div>
                      </div>
                    </motion.button>
                  ))}
                </div>
              </div>
              {/* Revenue chart */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs font-medium ${sub} mb-3`}>ВЫРУЧКА VS РАСХОДЫ (НЕДЕЛЯ)</div>
                <ResponsiveContainer width="100%" height={120}>
                  <BarChart data={revenueWeek} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)'} />
                    <XAxis dataKey="day" tick={{ fontSize: 9, fill: isDark ? '#A1A1AA' : '#71717A' }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fontSize: 8, fill: isDark ? '#A1A1AA' : '#71717A' }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={tooltipStyle} />
                    <Bar dataKey="revenue" fill={primary} radius={[3, 3, 0, 0]} name="Выручка" />
                    <Bar dataKey="expenses" fill="#FF6B6B" radius={[3, 3, 0, 0]} name="Расходы" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className="grid grid-cols-2 gap-3 mb-4">
                {[
                  {
                    label: 'Средний чек',
                    value: `${averageCheck.toLocaleString('ru')} ₽`,
                    color: primary,
                    action: () => setKpiModal({ kind: 'services', title: 'Услуги за неделю', color: primary, services: [...byService].sort((a, b) => b.revenue - a.revenue) }),
                  },
                  {
                    label: 'Активных записей',
                    value: activeBookings.length,
                    color: accent,
                    action: () => setKpiModal({
                      kind: 'bookings',
                      title: 'Активные записи',
                      color: accent,
                      totalLabel: 'активных записей',
                      total: activeBookings.length,
                      isMoney: false,
                      bookings: activeBookings,
                    }),
                  },
                  {
                    label: 'Топ-услуга',
                    value: topServiceName,
                    color: '#312E81',
                    action: () => setKpiModal({ kind: 'services', title: 'Услуги за неделю', color: '#312E81', services: [...byService].sort((a, b) => b.revenue - a.revenue) }),
                  },
                  {
                    label: 'Не приехали',
                    value: pipelineCounts.noShow,
                    color: '#F97316',
                    action: () => setShowStatusList('no_show'),
                  },
                ].map((card) => (
                  <motion.button key={card.label} whileTap={{ scale: 0.96 }} onClick={card.action}
                    className={`${glass} rounded-2xl p-4 text-left active:opacity-80`}>
                    <div className="flex items-center gap-1">
                      <div className={`text-xs ${sub}`}>{card.label}</div>
                      <span className="ml-auto flex items-center" onClick={(e) => e.stopPropagation()}>
                        {String(card.label).includes('чек') || String(card.label).includes('Топ') ? (
                          <EditAmountPencil primary={primary} size={11} title={`Изменить сумму — ${card.label} (цены услуг в Настройки → Услуги)`} onClick={() => { setPage('settings'); setSettingsSection('services'); }} />
                        ) : null}
                        <ChevronRight size={12} strokeWidth={1.75} className={sub} />
                      </span>
                    </div>
                    <div className="font-bold mt-2" style={{ color: card.color }}>{card.value}</div>
                    <div className={`text-[10px] ${sub} mt-1`}>Подробнее</div>
                  </motion.button>
                ))}
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="flex items-center justify-between gap-3 mb-3">
                  <div>
                    <div className={`text-xs font-medium ${sub}`}>ВОРОНКА ЗАПИСЕЙ</div>
                    <div className={`text-xs ${sub} mt-1`}>От новых заявок до выполненных визитов</div>
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  {[
                    { status: 'confirmed' as BookingStatus, label: 'Подтверждены', value: pipelineCounts.confirmed, color: '#06B6D4' },
                    { status: 'admin_review' as BookingStatus, label: 'На уточнении', value: pipelineCounts.adminReview, color: '#F59E0B' },
                    { status: 'scheduled' as BookingStatus, label: 'Запланированы', value: pipelineCounts.scheduled, color: '#3B82F6' },
                    { status: 'in_progress' as BookingStatus, label: 'В работе', value: pipelineCounts.inProgress, color: '#EAB308' },
                  ].map((item) => (
                    <motion.button key={item.status} whileTap={{ scale: 0.96 }} onClick={() => setShowStatusList(item.status)}
                      className={`${glass} rounded-xl px-3 py-3 text-left active:opacity-80`}>
                      <div className={`text-[11px] ${sub}`}>{item.label}</div>
                      <div className="text-lg font-semibold mt-1" style={{ color: item.color }}>{item.value}</div>
                    </motion.button>
                  ))}
                </div>
              </div>
              {/* Quick actions */}
              <h3 className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>Быстрые действия</h3>
              <div className="grid grid-cols-2 gap-3 mb-4">
                  {(isAccountant
                    ? [
                        { label: 'Добавить расход', icon: DollarSign, color: '#FF6B6B', action: () => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }, disabled: false },
                        { label: exportingKind === 'report' ? 'Выгрузка...' : 'Экспорт Excel', icon: Download, color: accent, action: () => { void handleExport('report'); }, disabled: exportingKind !== null },
                      ]
                    : [
                        { label: 'Создать запись', icon: Plus, color: primary, action: () => { resetBookingForm(); setShowCreateBooking(true); }, disabled: false },
                        { label: 'Новый клиент', icon: Users, color: '#06B6D4', action: () => setShowCreateClient(true), disabled: false },
                        { label: 'Добавить расход', icon: DollarSign, color: '#FF6B6B', action: () => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }, disabled: false },
                        { label: exportingKind === 'report' ? 'Выгрузка...' : 'Экспорт Excel', icon: Download, color: accent, action: () => { void handleExport('report'); }, disabled: exportingKind !== null },
                        { label: sendingReminders ? 'Отправка...' : 'Напомнить о записях', icon: RefreshCw, color: '#EC4899', action: () => { void handleDispatchReminders(); }, disabled: sendingReminders },
                        { label: sendingInactiveReminder ? 'Отправка...' : 'Обзвон 2+ недель', icon: Phone, color: '#F59E0B', action: () => { void handleInactiveClientsReminder(); }, disabled: sendingInactiveReminder },
                        { label: 'Настройки', icon: Settings, color: '#312E81', action: () => { setPage('settings'); setSettingsSection(null); }, disabled: false },
                      ]).map(a => (
                  <motion.button key={a.label} whileTap={{ scale: 0.96 }} onClick={a.action} disabled={a.disabled} className={`${glass} rounded-2xl p-4 flex flex-col items-center gap-2 text-center disabled:opacity-60`}>
                    <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: `${a.color}20` }}><a.icon size={20} strokeWidth={1.75} style={{ color: a.color }} /></div>
                    <span className="text-xs font-medium">{a.label}</span>
                  </motion.button>
                ))}
              </div>
              <CancellationStatsCard bookings={cancelStatsBookings} periodLabel="за 30 дней" className="mb-4" />
              {/* Status pie + recent */}
              <div className="grid grid-cols-2 gap-3 mb-4">
                <div className={`${glass} rounded-2xl p-3`}>
                  <div className={`text-xs ${sub} mb-2`}>Статусы</div>
                  <PieChart width={80} height={80}>
                    <Pie data={statusData} cx={35} cy={35} innerRadius={22} outerRadius={36} dataKey="value" strokeWidth={0}>
                      {statusData.map((e, i) => <Cell key={i} fill={e.color} />)}
                    </Pie>
                  </PieChart>
                  <div className="mt-2 space-y-1">
                    {statusData.map(s => (
                      <button key={s.name} type="button" onClick={() => setShowStatusList(s.status)}
                        className="flex items-center gap-1 w-full text-left rounded px-0.5 py-0.5 active:opacity-70">
                        <div className="w-2 h-2 rounded-full shrink-0" style={{ background: s.color }} />
                        <span className={`text-[10px] ${sub} truncate`}>{s.name} ({s.value})</span>
                        <ChevronRight size={10} strokeWidth={1.75} className={`ml-auto shrink-0 ${sub}`} />
                      </button>
                    ))}
                  </div>
                </div>
                <motion.button whileTap={{ scale: 0.97 }} onClick={() => setPage('stock')} className={`${glass} rounded-2xl p-3 text-left active:opacity-80`}>
                  <div className={`text-xs ${sub} mb-2 flex items-center gap-1`}>
                    Склад
                    <span className="ml-auto flex items-center" onClick={(e) => e.stopPropagation()}>
                      <EditAmountPencil primary={primary} size={11} title="Изменить суммы склада (цены/остатки)" onClick={() => setPage('stock')} />
                      <ChevronRight size={12} strokeWidth={1.75} className={sub} />
                    </span>
                  </div>
                  <div className="font-bold text-lg" style={{ color: accent }}>{totalStockValue.toLocaleString('ru')} ₽</div>
                  <div className={`text-xs ${sub} mb-2`}>{stockItems.length} позиций</div>
                  {stockItems.filter(s => s.qty <= 5).length > 0 && (
                    <div className="flex items-center gap-1 text-red-500 text-xs">
                      <AlertCircle size={11} strokeWidth={1.75} />
                      {stockItems.filter(s => s.qty <= 5).length} на исходе
                    </div>
                  )}
                </motion.button>
              </div>

              {stockItems.filter(s => s.qty <= 5).length > 0 && (
                <div className="mt-3">
                  <h3 className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>Предупреждения склада</h3>
                  {stockItems.filter(s => s.qty <= 5).map(s => (
                    <motion.button key={s.id} whileTap={{ scale: 0.98 }} onClick={() => setPage('stock')}
                      className="bg-red-500/10 border border-red-500/20 rounded-xl p-3 mb-2 flex items-center gap-2 w-full text-left active:opacity-80">
                      <AlertCircle size={15} strokeWidth={1.75} className="text-red-500 shrink-0" />
                      <span className="text-sm">Низкий остаток: <span className="font-medium">{s.name}</span> ({s.qty} {s.unit})</span>
                      <ChevronRight size={14} strokeWidth={1.75} className="ml-auto shrink-0 text-red-500/70" />
                    </motion.button>
                  ))}
                </div>
              )}

            </motion.div>
            </>
          )}

          {/* в”Ђв”Ђ PAYROLL в”Ђв”Ђ */}
          {page === 'outsourcers' && (
            <motion.div key="outsourcers" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}>
              <OutsourcersPage glass={glass} sub={sub} inputCls={inputCls} primary={primary} onBack={() => { setPage(outsourcersBackPage); outsourcersApi.reload(); }} />
            </motion.div>
          )}
          {page === 'payroll' && (
            <motion.div key="payroll" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <h2 className="font-semibold mb-1">Зарплаты мастеров</h2>
              <div className={`text-xs ${sub} mb-3`}>Мастера (без владельцев  -  владельцы ниже в едином окне)</div>

              {/* Search */}
              <div className="mb-3">
                <input type="text" placeholder="Поиск мастера по имени..." value={salaryWorkerSearch}
                  onChange={e => setSalaryWorkerSearch(e.target.value)}
                  className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
              </div>

              {/* Period selector */}
              <div className="flex gap-1 rounded-xl p-1 mb-3" style={segTrack}>
                {(['day', 'week', 'month', 'all', 'custom'] as const).map(p => (
                  <button key={p} onClick={() => setPayrollPeriod(p)} aria-pressed={payrollPeriod === p}
                    className={`flex-1 py-1.5 rounded-lg text-xs font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)] ${payrollPeriod === p ? '' : sub}`}
                    style={payrollPeriod === p ? { background: primary, color: '#fff', boxShadow: '0 1px 2px rgba(0,0,0,0.2)' } : undefined}>
                    {p === 'day' ? 'День' : p === 'week' ? 'Неделя' : p === 'month' ? 'Месяц' : p === 'all' ? 'Всё' : 'Своё'}
                  </button>
                ))}
              </div>
              {payrollPeriod === 'custom' && (
                <div className="flex gap-2 mb-3">
                  <div className="flex-1">
                    <label className={`text-[11px] ${sub} block mb-1`}>От</label>
                    <input type="date" value={payrollDateFrom} onChange={(e) => setPayrollDateFrom(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>
                  <div className="flex-1">
                    <label className={`text-[11px] ${sub} block mb-1`}>До</label>
                    <input type="date" value={payrollDateTo} onChange={(e) => setPayrollDateTo(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>
                </div>
              )}
              <div className={`text-[11px] ${sub} mb-3 px-1`}>Этот период также применяется к блоку «Работа как мастер» в карточках владельцев ниже</div>

              {payrollLoading && <div className={`text-sm ${sub}`}>Загрузка…</div>}
              {(payrollError || outsourceError) && <div role="alert">{payrollError || outsourceError}</div>}
              {!isAccountant && payrollData && <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Общий фонд выплат
                  <EditAmountPencil primary={primary} size={11} title="Фонд считается из зарплат мастеров — открыть список для правок" onClick={() => flashSalaryForm('payroll-workers-list')} />
                </div>
                <div className="font-bold text-xl" style={{ color: accent }}>{payrollTotal.toLocaleString('ru')} ₽</div>
                <div className={`text-[11px] ${sub} mt-1 leading-snug`}>За что отвечает: долг перед мастерами за период — сумма всех «К выплате». Если всё выплатить сейчас, фонд станет 0. Период: {fundPeriodLabel} · людей в фонде: {payrollRows.length}{fundOwnerMastersCount > 0 ? ` (в т.ч. владельцев как мастеров: ${fundOwnerMastersCount})` : ''} · заказов: {fundBreakdown.completedBookings}</div>
                <div className="mt-3 grid grid-cols-2 gap-2">
                  <div className="rounded-xl p-3" style={{ background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
                    <div className={`text-[11px] ${sub} mb-1`}>Начислено всего</div>
                    <div className="text-sm font-semibold">+{fundBreakdown.totalAccrued.toLocaleString('ru')} ₽</div>
                    <div className={`text-[11px] ${sub} mt-1 leading-snug`}>с заказов: +{fundBreakdown.accruedFromBookings.toLocaleString('ru')} ₽<br />оклад: +{fundBreakdown.baseSalary.toLocaleString('ru')} ₽<br />смены: +{fundBreakdown.shiftPayTotal.toLocaleString('ru')} ₽ ({fundBreakdown.shiftCount} вых.)<br />премии: +{fundBreakdown.bonusTotal.toLocaleString('ru')} ₽<br />корректировки +: +{fundBreakdown.adjPos.toLocaleString('ru')} ₽</div>
                  </div>
                  <div className="rounded-xl p-3" style={{ background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
                    <div className={`text-[11px] ${sub} mb-1`}>Удержано / выдано</div>
                    <div className="text-sm font-semibold">−{fundBreakdown.totalDeducted.toLocaleString('ru')} ₽</div>
                    <div className={`text-[11px] ${sub} mt-1 leading-snug`}>авансы: −{fundBreakdown.advanceTotal.toLocaleString('ru')} ₽<br />выплаты: −{fundBreakdown.payoutTotal.toLocaleString('ru')} ₽<br />списания: −{fundBreakdown.deductionTotal.toLocaleString('ru')} ₽<br />штрафы: −{fundBreakdown.fineTotal.toLocaleString('ru')} ₽<br />корректировки −: −{fundBreakdown.adjNeg.toLocaleString('ru')} ₽</div>
                  </div>
                </div>
                <div className={`text-[11px] ${sub} mt-2 leading-snug`}>Формула: фонд = начислено − удержано. Выручка мастеров за период: {fundBreakdown.completedRevenue.toLocaleString('ru')} ₽.</div>
                <div className={`text-[11px] ${sub} mt-1 leading-snug`}>Не входит: аутсорс (отдельная карточка) и пассивный доход владельцев (карточки владельцев ниже).</div>
              </div>}
              {outsourcePayroll && outsourcePayroll.total > 0 && <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Аутсорс за период
                  <EditAmountPencil primary={primary} size={11} title="Аутсорс правится в записи" onClick={() => setPage('calendar')} />
                </div>
                <div className="font-bold text-xl" style={{ color: '#0EA5E9' }}>{outsourcePayroll.total.toLocaleString('ru')} ₽</div>
                <div className="mt-2 space-y-1">
                  {outsourcePayroll.rows.map(row => (
                    <div key={row.name} className="flex justify-between text-xs">
                      <span className={sub}>{row.name} · {row.count}</span>
                      <span className="font-medium tabular-nums">{row.total.toLocaleString('ru')} ₽</span>
                    </div>
                  ))}
                </div>
              </div>}
              <button type="button" onClick={() => { setOutsourcersBackPage('payroll'); setPage('outsourcers'); }} className={`${glass} rounded-2xl p-4 mb-4 w-full text-left text-sm font-medium min-h-[44px]`}>Аутсорсеры: кому и сколько отдали</button>
              <button onClick={() => { void handleSavePayrollSettings(); }} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mb-4" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />Сохранить настройки зарплат
              </button>
              {!isAccountant && <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-2`}>Жалобы мастерам</div>
                <div className={`text-xs ${sub} mb-3`}>
                  3 активные жалобы снижают процент мастера на 10 п.п. на неделю.
                </div>
                <div className="grid grid-cols-2 gap-2 mb-2">
                  <select className={selectCls} value={penaltyForm.workerId} onChange={e => setPenaltyForm(p => ({ ...p, workerId: e.target.value }))}>
                    {workers.map(worker => <option key={worker.id} value={worker.id}>{worker.name}</option>)}
                  </select>
                  <input className={inputCls} placeholder="Название жалобы" value={penaltyForm.title} onChange={e => setPenaltyForm(p => ({ ...p, title: e.target.value }))} />
                </div>
                <textarea className={`${inputCls} h-20 resize-none mb-3`} placeholder="Причина или комментарий" value={penaltyForm.reason} onChange={e => setPenaltyForm(p => ({ ...p, reason: e.target.value }))} />
                <button onClick={handleAddPenalty} className="w-full py-3 rounded-2xl text-white font-semibold" style={{ background: '#EF4444' }}>
                  Выдать жалобу
                </button>
              </div>}
              {payrollRows.filter(row => row.worker.role !== 'owner').filter(row => row.worker.name.toLowerCase().includes(salaryWorkerSearch.toLowerCase())).map(({ worker, payrollSummary, complaintState, recentPenalties }) => (
                <div key={worker.id} id="payroll-workers-list" className={`${glass} rounded-2xl p-4 mb-3`}>
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedSalaryWorkerId(worker.id);
                      setEditingOverrideLinkId(null);
                      setEditingOverrideValue('');
                      setSalaryBreakdown(null);
                      setPage('salary-detail');
                    }}
                    title="Открыть зарплату мастера"
                    className="flex w-full items-center gap-3 mb-3 text-left rounded-xl cursor-pointer active:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]"
                  >
                    <div className="w-11 h-11 rounded-full flex items-center justify-center text-white font-bold shrink-0" style={{ background: primary }}>{worker.name.charAt(0)}</div>
                    <div className="flex-1 min-w-0">
                      <div className="font-semibold underline decoration-dotted underline-offset-2">{worker.name}</div>
                      <div className={`text-xs ${sub}`}>{employeeRoleLabel(worker.role === 'owner' ? 'admin' : worker.role)} · база {worker.defaultPercent}%{worker.salaryPerShift > 0 ? ` · за выход: ${worker.salaryPerShift.toLocaleString('ru')} ₽` : ''}</div>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="font-bold underline decoration-dotted underline-offset-2 flex items-center gap-1.5 justify-end" style={{ color: accent }}>{(payrollSummary?.balance || 0).toLocaleString('ru')} ₽
                        <EditAmountPencil primary={primary} size={11} title="Изменить сумму — открыть зарплату мастера" onClick={() => {
                          setSelectedSalaryWorkerId(worker.id);
                          setEditingOverrideLinkId(null);
                          setEditingOverrideValue('');
                          setSalaryBreakdown(null);
                          setPage('salary-detail');
                        }} />
                      </div>
                      <div className={`text-xs ${sub}`}>{payrollSummary?.completedBookings || 0} заказов · {complaintState.activeCount} активных жалоб</div>
                    </div>
                  </button>
                    <button
                      onClick={() => {
                        setSelectedSalaryWorkerId(worker.id);
                        setEditingOverrideLinkId(null);
                        setEditingOverrideValue('');
                        setSalaryBreakdown(null);
                        setPage('salary-detail');
                      }}
                    className="mb-3 w-full rounded-xl border px-3 py-2 text-sm font-medium"
                    style={{ borderColor: `${primary}33`, color: primary, background: isDark ? 'rgba(255,255,255,0.02)' : 'rgba(255,255,255,0.7)' }}
                  >
                    Открыть зарплату мастера
                  </button>
                  <div className="grid grid-cols-2 gap-2 mb-3">
                    <button type="button" onClick={() => {
                      setSelectedSalaryWorkerId(worker.id);
                      setEditingOverrideLinkId(null);
                      setEditingOverrideValue('');
                      setSalaryBreakdown('earned');
                      setPage('salary-detail');
                    }} title="Заработано — открыть детали" className={`${glass} rounded-xl p-3 text-center cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className="text-sm font-semibold underline decoration-dotted underline-offset-2">{(payrollSummary?.accruedFromBookings || 0).toLocaleString('ru')} ₽</div>
                      <div className={`text-[11px] ${sub}`}>Заработано с заказов</div>
                    </button>
                    <div className={`${glass} rounded-xl p-3 text-center`}>
                      <div className="text-sm font-semibold text-red-500">{complaintState.effectivePercent}%</div>
                      <div className={`text-[11px] ${sub}`}>Текущий %</div>
                    </div>
                    <div className={`${glass} rounded-xl p-3 text-center`}>
                      <div className="text-sm font-semibold">{(payrollSummary?.baseSalary ?? worker.salaryBase).toLocaleString('ru')} ₽</div>
                      <div className={`text-[11px] ${sub}`}>Оклад</div>
                    </div>
                    <div className={`${glass} rounded-xl p-3 text-center`}>
                      <div className="text-sm font-semibold">{(payrollSummary?.completedRevenue || 0).toLocaleString('ru')} ₽</div>
                      <div className={`text-[11px] ${sub}`}>Выручка по заказам</div>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 mb-3">
                    <button type="button" onClick={() => {
                      setSelectedSalaryWorkerId(worker.id);
                      setEditingOverrideLinkId(null);
                      setEditingOverrideValue('');
                      setSalaryBreakdown('balance');
                      setPage('salary-detail');
                    }} title="Начислено — открыть детали" className={`${glass} rounded-xl p-3 text-left cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className={`text-[11px] ${sub} mb-1 underline decoration-dotted underline-offset-2`}>Начислено</div>
                      <div className="text-sm font-semibold">{(payrollSummary?.totalAccrued || 0).toLocaleString('ru')} ₽</div>
                      <div className={`text-[11px] ${sub} mt-1`}>
                        {(payrollSummary && payrollSummary.shiftPayTotal > 0) && (
                          <span>За смены: +{payrollSummary.shiftPayTotal.toLocaleString('ru')} ₽ ({payrollSummary.shiftCount} вых.) · </span>
                        )}
                        Премии: {(payrollSummary?.bonusTotal || 0).toLocaleString('ru')} ₽ · Корректировки: {(payrollSummary?.adjustmentTotal || 0).toLocaleString('ru')} ₽
                      </div>
                    </button>
                    <button type="button" onClick={() => {
                      setSelectedSalaryWorkerId(worker.id);
                      setEditingOverrideLinkId(null);
                      setEditingOverrideValue('');
                      setSalaryBreakdown('paid');
                      setPage('salary-detail');
                    }} title="Удержано / выдано — открыть детали" className={`${glass} rounded-xl p-3 text-left cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className={`text-[11px] ${sub} mb-1 underline decoration-dotted underline-offset-2`}>Удержано / выдано</div>
                      <div className="text-sm font-semibold">{(payrollSummary?.totalDeducted || 0).toLocaleString('ru')} ₽</div>
                      <div className={`text-[11px] ${sub} mt-1`}>
                        Авансы: {(payrollSummary?.advanceTotal || 0).toLocaleString('ru')} ₽ · Выплаты: {(payrollSummary?.payoutTotal || 0).toLocaleString('ru')} ₽
                      </div>
                    </button>
                  </div>
                  {(() => {
                    const debt = piggyBank?.spenderDebts?.find(d => d.spentById === worker.id);
                    if (!debt || debt.totalSpent <= 0) return null;
                    const repayVal = repayAmounts[worker.id] ?? String(debt.totalSpent);
                    const repayNum = Number(repayVal.replace(',', '.'));
                    const isValid = Number.isFinite(repayNum) && repayNum >= 0.01 && repayNum <= debt.totalSpent && Number(repayNum.toFixed(2)) === repayNum;
                    return (
                      <div className={`${glass} rounded-xl p-3 mb-3 border border-amber-500/20 bg-amber-500/10`}>
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <div className={`text-xs ${sub}`}>Долг копилки</div>
                            <div className={`text-[11px] ${sub}`}>{debt.count} покупок · долг {debt.totalSpent.toLocaleString('ru')} ₽</div>
                          </div>
                          <div className="text-sm font-bold" style={{ color: '#F59E0B' }}>-{debt.totalSpent.toLocaleString('ru')} ₽</div>
                        </div>
                        <div className="flex gap-2">
                          <input type="number" inputMode="decimal" step="0.01" min={0.01} max={debt.totalSpent} value={repayVal} onChange={e => setRepayAmounts(p => ({ ...p, [worker.id]: e.target.value }))} placeholder={String(debt.totalSpent)} className={`${inputCls} flex-1 text-sm py-2 px-3 rounded-xl`} />
                          <button onClick={() => handleRepayPiggyDebt(worker.id, repayNum)} disabled={!isValid} className="px-4 rounded-xl text-xs font-medium text-white disabled:opacity-40" style={{ background: '#F59E0B' }}>Погасить</button>
                        </div>
                        {!isValid && repayVal && <div className="text-[11px] text-red-500 mt-1">Введите сумму от 0,01 до {debt.totalSpent.toLocaleString('ru')} ₽</div>}
                      </div>
                    );
                  })()}
                  {(() => {
                    const payrollDraft = employeeSettings.find((item) => item.id === worker.id);
                    if (!payrollDraft) return null;
                    return (
                      <>
                        <div className="grid grid-cols-2 gap-2 mb-3">
                          <div>
                            <label className={`text-[11px] ${sub} block mb-1`}>Процент</label>
                            <input className={inputCls} type="number" step="0.00001" min={0} max={100} value={payrollDraft.percent === '' ? '' : payrollDraft.percent} onChange={e => { const r = e.target.value; if (r === '') { setEmployeeSettings(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setEmployeeSettings(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }} onBlur={() => setEmployeeSettings(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))} />
                          </div>
                          <div>
                            <label className={`text-[11px] ${sub} block mb-1`}>Оклад</label>
                            <input className={inputCls} type="number" min={0} value={payrollDraft.salaryBase} onChange={e => setEmployeeSettings((current) => current.map((item) => item.id === worker.id ? { ...item, salaryBase: Math.max(0, Number(e.target.value) || 0) } : item))} />
                          </div>
                        </div>
                        {!isAccountant && <div className={`flex items-center justify-between rounded-xl px-3 py-3 mb-3 border ${isDark ? 'border-white/10' : 'border-black/10'}`}>
                          <div>
                            <div className="text-sm font-medium">Активность мастера</div>
                            <div className={`text-[11px] ${sub}`}>Можно временно снять мастера с новых записей</div>
                          </div>
                          <button
                            onClick={() => setEmployeeSettings((current) => current.map((item) => item.id === worker.id ? { ...item, active: !item.active } : item))}
                            className="w-11 h-6 rounded-full relative transition-all"
                            style={{ background: payrollDraft.active ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}
                          >
                            <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${payrollDraft.active ? 'left-6' : 'left-1'}`} />
                          </button>
                        </div>}
                      </>
                    );
                  })()}

                  {!isAccountant && (complaintState.reductionActive ? (
                    <div className="rounded-xl px-3 py-2 mb-3 text-xs border border-red-500/20 bg-red-500/10 text-red-500">
                      Снижение активно: -10 п.п. до {complaintState.reductionUntil ? formatComplaintDate(complaintState.reductionUntil) : 'конца недели'}.
                    </div>
                  ) : (
                    <div className={`text-xs ${sub} mb-3`}>
                      {complaintState.activeCount === 0
                        ? 'Активных жалоб нет.'
                        : `До снижения процента осталось ${Math.max(0, COMPLAINT_THRESHOLD - complaintState.activeCount)} жалобы.`}
                    </div>
                  ))}
                  {!isAccountant && complaintState.activeCount > 0 && (
                    <button
                      onClick={() => { void handleRevokeAllPenalties(worker.id, worker.name); }}
                      className="mb-3 w-full py-2.5 rounded-xl text-sm font-medium text-red-500 border border-red-500/20 bg-red-500/10"
                    >
                      Снять все жалобы
                    </button>
                  )}
                  {!isAccountant && recentPenalties.length > 0 && (
                    <div className="space-y-2 mb-3">
                      {recentPenalties.map(item => (
                        <div key={item.id} className={`${glass} rounded-xl p-3 flex items-start justify-between gap-3`}>
                          <div className="min-w-0">
                            <div className="text-sm font-medium">{item.title}</div>
                            <div className={`text-xs ${sub}`}>{item.reason}</div>
                            <div className={`text-[11px] ${sub} mt-1`}>
                              {isComplaintActive(item)
                                ? `Активна до ${formatComplaintDate(item.activeUntil)}`
                                : item.revokedAt
                                  ? `Снята ${formatComplaintDate(item.revokedAt)}`
                                  : `Истекла ${formatComplaintDate(item.activeUntil)}`}
                            </div>
                          </div>
                          {isComplaintActive(item) ? (
                            <button onClick={() => { void handleRevokePenalty(item.id, worker.name); }} className="text-xs text-red-500 shrink-0">
                              Снять
                            </button>
                          ) : (
                            <span className={`text-xs ${sub} shrink-0`}>{item.revokedAt ? 'Снята' : 'Истекла'}</span>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                  {!isAccountant && complaintState.activeCount > 0 && (
                    <button
                      onClick={() => setShowComplaintsWorkerId(worker.id)}
                      className="mb-3 w-full py-2.5 rounded-xl text-sm font-medium flex items-center justify-center gap-2"
                      style={{ borderColor: `${primary}33`, color: primary, background: isDark ? 'rgba(255,255,255,0.02)' : 'rgba(255,255,255,0.7)' }}
                    >
                      Все жалобы ({complaintState.activeCount})
                    </button>
                  )}
                </div>
              ))}

              {/* ── ВЛАДЕЛЬЦЫ  -  ЕДИНОЕ ОКНО ЗП (работа + пассив) ── */}
              {!isAccountant && (
                <div className="mt-6">
                  <h2 className="font-semibold mb-1">Владельцы  -  единое окно ЗП</h2>
                  <div className={`text-xs ${sub} mb-3`}>Для каждого владельца: ЗП за работу как мастера/администратора + пассивный доход с заказов других мастеров</div>
                  <OwnerPayoutSection
                    owners={ownerSalaryLoading ? [] : ownerSalaryData?.owners ?? []}
                    highlightId={archiveHighlight?.target === 'owner' ? archiveHighlight.ownerId : undefined}
                    glass={glass} inputCls={inputCls} sub={sub} primary={primary}
                    controls={<>
                  <div className="flex gap-1 rounded-xl p-1 mb-3 flex-wrap" style={segTrack}>
                    {(['day', 'week', 'month', 'all', 'custom'] as const).map(p => (
                      <button key={p} onClick={() => setOwnerSalaryPeriod(p)} aria-pressed={ownerSalaryPeriod === p}
                        className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-all outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)] ${ownerSalaryPeriod === p ? '' : sub}`}
                        style={ownerSalaryPeriod === p ? { background: primary, color: '#fff', boxShadow: '0 1px 2px rgba(0,0,0,0.2)' } : undefined}>
                        {{ day: 'День', week: 'Неделя', month: 'Месяц', all: 'Всё', custom: 'Свои' }[p]}
                      </button>
                    ))}
                  </div>
                  {ownerSalaryPeriod === 'custom' && (
                    <div className="flex gap-2 mb-3">
                      <input type="date" value={ownerSalaryDateFrom}
                        onChange={e => setOwnerSalaryDateFrom(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      <input type="date" value={ownerSalaryDateTo}
                        onChange={e => setOwnerSalaryDateTo(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                    </div>
                  )}
                  {ownerSalaryError && <div role="alert">{ownerSalaryError}</div>}
                  {ownerSalaryLoading && <div className={`text-xs ${sub} py-4 text-center`}>Загрузка...</div>}
                    </>}
                  >
                  {owner => {
                    const ownerDisplayName = owner.ownerName || 'Владелец';
                    return (
                    <div key={owner.ownerId}
                      id={archiveHighlight?.target === 'owner' && archiveHighlight.ownerId === owner.ownerId ? archiveHighlightId(archiveHighlight) : undefined}
                      className={`${glass} rounded-2xl p-4 mb-3`}
                      style={archiveHighlight?.target === 'owner' && archiveHighlight.ownerId === owner.ownerId ? { boxShadow: '0 0 0 2px #10B981' } : undefined}>
                      <div className="flex items-center gap-3 mb-3">
                        <div className="w-11 h-11 rounded-full flex items-center justify-center text-white font-bold" style={{ background: primary }}>
                          {ownerDisplayName.charAt(0)}
                        </div>
                        <div className="flex-1">
                          <div className="font-semibold">{ownerDisplayName}</div>
                          <div className={`text-xs ${sub}`}>Владелец  -  единое окно ЗП</div>
                        </div>
                      </div>
                      {(() => {
                        const worksAsMaster = owner.worksAsMaster ?? payrollRows.some(r => r.worker.id === owner.ownerId);
                        const toggling = masterRoleLoading === owner.ownerId;
                        return (
                          <div className="flex items-center justify-between mb-3">
                            <div>
                              <div className="text-sm font-medium">Работает как мастер</div>
                              <div className={`text-[11px] ${sub}`}>Попадает в ведомость мастеров, можно назначить на заказы и провести ЗП</div>
                            </div>
                            <button
                              role="switch"
                              aria-checked={worksAsMaster}
                              aria-label={`Работает как мастер: ${ownerDisplayName}`}
                              disabled={toggling}
                              onClick={() => { void handleToggleOwnerMasterRole(owner.ownerId, ownerDisplayName, !worksAsMaster); }}
                              className="relative h-6 w-11 shrink-0 rounded-full outline-none transition-all focus-visible:ring-2 focus-visible:ring-[var(--ring)] disabled:opacity-60"
                              style={{ background: worksAsMaster ? 'var(--primary-600)' : 'var(--switch-background, #D4D4D8)' }}
                            >
                              <span className={`absolute top-1 size-4 rounded-full bg-white transition-all ${worksAsMaster ? 'left-6' : 'left-1'}`} />
                            </button>
                          </div>
                        );
                      })()}
                      {(() => {
                        const linked = payrollRows.find(r => r.worker.id === owner.ownerId);
                        if (!linked) {
                          return <div className={`text-xs ${sub} mb-3 px-1`}>Не выполняет заказы как мастер  -  только пассивный доход ниже</div>;
                        }
                        const ps = linked.payrollSummary;
                        return (
                          <div className="mb-3">
                            <div className={`text-xs font-semibold ${sub} uppercase tracking-wide mb-2`}>ЗП за работу как мастер / администратор</div>
                            <div className="grid grid-cols-2 gap-2 mb-2">
                              <div className={`${glass} rounded-xl p-3 text-center`}>
                                <div className="text-sm font-semibold">{(ps?.accruedFromBookings || 0).toLocaleString('ru')} ₽</div>
                                <div className={`text-[11px] ${sub}`}>Заработано с заказов</div>
                              </div>
                              <div className={`${glass} rounded-xl p-3 text-center`}>
                                <div className="text-sm font-semibold" style={{ color: linked.complaintState.effectivePercent !== linked.worker.defaultPercent ? '#ef4444' : accent }}>{linked.complaintState.effectivePercent}%</div>
                                <div className={`text-[11px] ${sub}`}>Текущий % · база {linked.worker.defaultPercent}%</div>
                              </div>
                              <div className={`${glass} rounded-xl p-3 text-center`}>
                                <div className="text-sm font-semibold">{(ps?.baseSalary ?? linked.worker.salaryBase).toLocaleString('ru')} ₽</div>
                                <div className={`text-[11px] ${sub}`}>Оклад</div>
                              </div>
                              <div className={`${glass} rounded-xl p-3 text-center`}>
                                <div className="text-sm font-semibold">{(ps?.completedRevenue || 0).toLocaleString('ru')} ₽</div>
                                <div className={`text-[11px] ${sub}`}>Выручка по заказам</div>
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-2 mb-2">
                              <div className={`${glass} rounded-xl p-3`}>
                                <div className={`text-[11px] ${sub} mb-1`}>Начислено</div>
                                <div className="text-sm font-semibold">{(ps?.totalAccrued || 0).toLocaleString('ru')} ₽</div>
                                <div className={`text-[11px] ${sub} mt-1`}>{ps?.shiftPayTotal ? `Смены: +${ps.shiftPayTotal.toLocaleString('ru')} ₽ (${ps.shiftCount}) · ` : ''}Премии: {(ps?.bonusTotal || 0).toLocaleString('ru')} ₽</div>
                              </div>
                              <div className={`${glass} rounded-xl p-3`}>
                                <div className={`text-[11px] ${sub} mb-1`}>К выплате за работу</div>
                                <div className="text-sm font-semibold" style={{ color: (ps?.balance || 0) > 0 ? accent : muted }}>{(ps?.balance || 0).toLocaleString('ru')} ₽</div>
                                <div className={`text-[11px] ${sub} mt-1`}>{ps?.completedBookings || 0} заказов · {linked.complaintState.activeCount} жалоб</div>
                              </div>
                            </div>
                            <button onClick={() => { setSelectedSalaryWorkerId(linked.worker.id); setEditingOverrideLinkId(null); setEditingOverrideValue(''); setSalaryBreakdown(null); setPage('salary-detail'); }} className="w-full rounded-xl border px-3 py-2 text-sm font-medium mb-2" style={{ borderColor: `${primary}33`, color: primary, background: isDark ? 'rgba(255,255,255,0.02)' : 'rgba(255,255,255,0.7)' }}>Открыть зарплату мастера  -  детали, премии, штрафы</button>
                          </div>
                        );
                      })()}
                      {(() => {
                        const debt = piggyBank?.spenderDebts?.find(d => d.spentById === owner.ownerId);
                        if (!debt || debt.totalSpent <= 0) return null;
                        const repayId = debt.spentById || owner.ownerId;
                        const repayVal = repayAmounts[repayId] ?? String(debt.totalSpent);
                        const repayNum = Number(repayVal.replace(',', '.'));
                        const isValid = Number.isFinite(repayNum) && repayNum >= 0.01 && repayNum <= debt.totalSpent && Number(repayNum.toFixed(2)) === repayNum;
                        return (
                          <div className={`${glass} rounded-xl p-3 mb-3 border border-amber-500/20 bg-amber-500/10`}>
                            <div className="flex items-center justify-between mb-2">
                              <div>
                                <div className={`text-xs ${sub}`}>Долг копилки</div>
                                <div className={`text-[11px] ${sub}`}>{debt.count} покупок · долг {debt.totalSpent.toLocaleString('ru')} ₽</div>
                              </div>
                              <div className="text-sm font-bold" style={{ color: '#F59E0B' }}>-{debt.totalSpent.toLocaleString('ru')} ₽</div>
                            </div>
                            <div className="flex gap-2">
                              <input type="number" inputMode="decimal" step="0.01" min={0.01} max={debt.totalSpent} value={repayVal} onChange={e => setRepayAmounts(p => ({ ...p, [repayId]: e.target.value }))} placeholder={String(debt.totalSpent)} className={`${inputCls} flex-1 text-sm py-2 px-3 rounded-xl`} />
                              <button onClick={() => handleRepayPiggyDebt(repayId, repayNum)} disabled={!isValid} className="px-4 rounded-xl text-xs font-medium text-white disabled:opacity-40" style={{ background: '#F59E0B' }}>Погасить</button>
                            </div>
                            {!isValid && repayVal && <div className="text-[11px] text-red-500 mt-1">Введите сумму от 0,01 до {debt.totalSpent.toLocaleString('ru')} ₽</div>}
                          </div>
                        );
                      })()}
                      <div className={`text-xs font-semibold ${sub} uppercase tracking-wide mb-2`}>Пассивный доход  -  доля с заказов других мастеров</div>
                      <div className="grid grid-cols-3 gap-2 mb-3">
                        <button
                          type="button"
                          onClick={() => setExpandedOwnerShares((prev) => ({ ...prev, [owner.ownerId]: true }))}
                          title="Показать начисления по заказам"
                          className={`${glass} rounded-xl p-3 text-center cursor-pointer transition outline-none hover:border-[var(--primary-600)]/50 focus-visible:ring-2 focus-visible:ring-[var(--ring)] active:scale-[0.98]`}
                        >
                          <div className="text-sm font-semibold" style={{ color: accent }}>{owner.totalAccrued.toLocaleString('ru')} ₽</div>
                          <div className={`text-[11px] ${sub}`}>Начислено</div>
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            if (ownerPayTarget !== owner.ownerId) {
                              setOwnerPayAmount(owner.balanceToPay > 0 ? String(owner.balanceToPay) : '');
                            }
                            setOwnerPayTarget(owner.ownerId);
                          }}
                          title="Перейти к выплате"
                          className={`${glass} rounded-xl p-3 text-center cursor-pointer transition outline-none hover:border-[var(--primary-600)]/50 focus-visible:ring-2 focus-visible:ring-[var(--ring)] active:scale-[0.98]`}
                        >
                          <div className="text-sm font-semibold" style={{ color: '#ef4444' }}>{owner.totalPaid.toLocaleString('ru')} ₽</div>
                          <div className={`text-[11px] ${sub}`}>Выплачено</div>
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            if (ownerPayTarget !== owner.ownerId) {
                              setOwnerPayAmount(owner.balanceToPay > 0 ? String(owner.balanceToPay) : '');
                            }
                            setOwnerPayTarget(owner.ownerId);
                          }}
                          title="Перейти к выплате остатка"
                          className={`${glass} rounded-xl p-3 text-center cursor-pointer transition outline-none hover:border-[var(--primary-600)]/50 focus-visible:ring-2 focus-visible:ring-[var(--ring)] active:scale-[0.98]`}
                        >
                          <div className="text-sm font-semibold" style={{ color: owner.balanceToPay > 0 ? '#22c55e' : sub }}>{owner.balanceToPay.toLocaleString('ru')} ₽</div>
                          <div className={`text-[11px] ${sub}`}>Остаток</div>
                        </button>
                      </div>
                      {owner.shares.length > 0 && (
                        <div className="mb-3">
                          <button
                            onClick={() => setExpandedOwnerShares(prev => ({ ...prev, [owner.ownerId]: !prev[owner.ownerId] }))}
                            className="w-full flex items-center gap-1.5 text-left mb-2 active:opacity-70">
                            <ChevronRight size={14} strokeWidth={1.75} className={`${sub} transition-transform ${expandedOwnerShares[owner.ownerId] ? 'rotate-90' : ''}`} />
                            <span className={`text-xs ${sub}`}>Начисления по заказам ({owner.shares.length})</span>
                          </button>
                          {expandedOwnerShares[owner.ownerId] && owner.shares.map(share => (
                            <div key={share.id} onClick={() => setSelectedShareDetail(share)} className="flex items-center justify-between py-1.5 border-b cursor-pointer active:opacity-70" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                              <div className="min-w-0 mr-2">
                                <div className="text-xs font-medium truncate">{share.service || 'Заказ'}</div>
                                <div className={`text-[10px] ${sub}`}>
                                  {share.date}{share.time ? ` ${share.time}` : ''}
                                  {share.clientName ? ` · ${share.clientName}` : ''}
                                </div>
                                {share.price > 0 && (
                                  <div className={`text-[10px] ${sub}`}>Стоимость заказа: {share.price.toLocaleString('ru')} ₽</div>
                                )}
                              </div>
                              <div className="text-xs font-semibold shrink-0 ml-2">+{share.amount.toLocaleString('ru')} ₽</div>
                            </div>
                          ))}
                        </div>
                      )}
                      <button
                        onClick={() => {
                          setOwnerPayAmount('');
                          setOwnerPayNote('');
                          setOwnerPayTarget(ownerPayTarget === owner.ownerId ? null : owner.ownerId);
                        }}
                        className="w-full py-2.5 rounded-xl text-sm font-medium mb-2"
                        style={{ borderColor: `${primary}33`, color: primary, background: isDark ? 'rgba(255,255,255,0.02)' : 'rgba(255,255,255,0.7)', border: `1px solid ${primary}33` }}>
                        Выплатить
                      </button>
                      {ownerPayTarget === owner.ownerId && (
                        <div className={`${glass} rounded-xl p-3 mt-2`}>
                          <div className="flex gap-2 mb-2">
                            <input type="number" min={0.01} step="0.01" inputMode="decimal" placeholder="Сумма" value={ownerPayAmount}
                              onChange={e => setOwnerPayAmount(e.target.value)}
                              className={`${inputCls} flex-1 text-sm py-2 px-3 rounded-xl`} />
                            <button onClick={() => handlePayOwnerSalary(owner.ownerId)}
                              className="px-4 rounded-xl text-sm font-semibold text-white" style={{ background: primary }}>
                              {ownerSalaryLoading ? '...' : 'Выплатить'}
                            </button>
                          </div>
                          <input type="text" placeholder="Примечание (необязательно)" value={ownerPayNote}
                            onChange={e => setOwnerPayNote(e.target.value)}
                            className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                        </div>
                      )}
                    </div>
                    );
                  }}
                  </OwnerPayoutSection>
                </div>
              )}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SALARY DETAIL в”Ђв”Ђ */}
          {page === 'salary-detail' && (
            <motion.div key="salary-detail" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => { setPage('payroll'); setSelectedSalaryWorkerId(null); setEditingOverrideLinkId(null); setEditingOverrideValue(''); setArchiveHighlight(null); setSalaryBreakdown(null); }} className="flex items-center gap-1.5 text-sm mb-3" style={{ color: primary }}>
                <ArrowLeft size={16} strokeWidth={1.75} />Назад к зарплатам
              </button>

              {/* Filter bar  -  always visible when worker is selected */}
              {selectedSalaryWorkerId && (
                <div className={`${glass} rounded-2xl p-4 mb-3`}>
                  {salaryDetail && (
                    <div id={archiveHighlight?.target === 'worker' && archiveHighlight.workerId === selectedSalaryWorkerId ? archiveHighlightId(archiveHighlight) : undefined}
                      className="flex items-center gap-3 mb-2 rounded-xl"
                      style={archiveHighlight?.target === 'worker' && archiveHighlight.workerId === selectedSalaryWorkerId ? { boxShadow: '0 0 0 2px #10B981' } : undefined}>
                      <div className="w-11 h-11 rounded-full flex items-center justify-center text-white font-bold" style={{ background: primary }}>
                        {salaryDetail.workerName.charAt(0)}
                      </div>
                      <div className="flex-1">
                        <div className="font-semibold">{salaryDetail.workerName}</div>
                        <div className={`text-xs ${sub}`}>
                          База: {salaryDetail.salaryBase.toLocaleString('ru')} ₽ · %: {salaryDetail.defaultPercent}% · За смену: {salaryDetail.salaryPerShift.toLocaleString('ru')} ₽ · {salaryDetail.active ? 'Активен' : 'Неактивен'}
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Period toggles */}
                  <div className="flex gap-1 rounded-xl p-1 mb-2" style={segTrack}>
                    {(['day', 'week', 'month', 'all', 'custom'] as const).map(p => (
                      <button key={p} onClick={() => { setSalaryBreakdown(null); setPayrollPeriod(p); }} aria-pressed={payrollPeriod === p}
                        className={`flex-1 py-1.5 rounded-lg text-xs font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)] ${payrollPeriod === p ? '' : sub}`}
                        style={payrollPeriod === p ? { background: primary, color: '#fff', boxShadow: '0 1px 2px rgba(0,0,0,0.2)' } : undefined}>
                        {p === 'day' ? 'День' : p === 'week' ? 'Неделя' : p === 'month' ? 'Месяц' : p === 'all' ? 'Всё' : 'Своё'}
                      </button>
                    ))}
                  </div>
                  {/* Segment toggles */}
                  <div className="flex gap-1 rounded-xl p-1" style={segTrack}>
                    {(['all', 'wash', 'detailing'] as const).map(s => (
                      <button key={s} onClick={() => { setSalaryBreakdown(null); setSalarySegment(s); }} aria-pressed={salarySegment === s}
                        className={`flex-1 py-1.5 rounded-lg text-xs font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)] ${salarySegment === s ? '' : sub}`}
                        style={salarySegment === s ? { background: primary, color: '#fff', boxShadow: '0 1px 2px rgba(0,0,0,0.2)' } : undefined}>
                        {s === 'all' ? 'Все' : s === 'wash' ? 'Мойка' : 'Детейлинг'}
                      </button>
                    ))}
                  </div>
                  {payrollPeriod === 'custom' && (
                    <div className="flex gap-2 mt-3">
                      <div className="flex-1">
                        <label className={`text-[11px] ${sub} block mb-1`}>От</label>
                        <input type="date" value={payrollDateFrom} onChange={(e) => { setSalaryBreakdown(null); setPayrollDateFrom(e.target.value); }}
                          className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      </div>
                      <div className="flex-1">
                        <label className={`text-[11px] ${sub} block mb-1`}>До</label>
                        <input type="date" value={payrollDateTo} onChange={(e) => { setSalaryBreakdown(null); setPayrollDateTo(e.target.value); }}
                          className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      </div>
                    </div>
                  )}
                </div>
              )}

              {!salaryLoading && !salaryDetail && selectedSalaryWorkerId && salaryError && (
                <div className={`${glass} rounded-2xl p-8 text-center`}>
                  <AlertCircle size={36} strokeWidth={1.75} className={`mx-auto mb-3 text-red-400`} />
                  <p className="text-sm text-red-400 mb-2">{salaryError}</p>
                  <button onClick={refreshSalaryDetail} className="px-4 py-2 rounded-xl text-sm font-medium" style={{ background: primary, color: '#fff' }}>Повторить</button>
                </div>
              )}
              {!salaryLoading && !salaryDetail && selectedSalaryWorkerId && !salaryError && (
                <div className={`text-sm ${sub} py-10 text-center`}>Выберите период для просмотра</div>
              )}
              {salaryLoading && (
                <div className={`text-sm ${sub} py-10 text-center`}>Загрузка...</div>
              )}
              {salaryDetail && !salaryLoading && (
                <>

                  {/* Aggregate cards — кликабельны, открывают расшифровку (div, чтобы карандаш-кнопка внутри была валидной) */}
                  <div className="grid grid-cols-3 gap-2 mb-3">
                    <div role="button" tabIndex={0} onClick={() => setSalaryBreakdown('earned')} onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSalaryBreakdown('earned'); } }} title="Заработано — нажмите для деталей" className={`${glass} rounded-xl p-3 text-center cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className="text-sm font-semibold flex items-center justify-center gap-1">{salaryDetail.totalEarned.toLocaleString('ru')} ₽
                        <EditAmountPencil primary={primary} size={10} title="Изменить сумму — открыть форму премии ниже" onClick={() => flashSalaryForm('salary-actions')} />
                      </div>
                      <div className={`text-[10px] ${sub} underline decoration-dotted underline-offset-2`}>Заработано{((salaryDetail.totalAsvcEarned || 0) > 0) ? ` · осн. ${(salaryDetail.totalMainEarned ?? (salaryDetail.totalEarned - (salaryDetail.totalAsvcEarned || 0))).toLocaleString('ru')} + допы ${(salaryDetail.totalAsvcEarned || 0).toLocaleString('ru')}` : ''}</div>
                    </div>
                    <div role="button" tabIndex={0} onClick={() => setSalaryBreakdown('paid')} onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSalaryBreakdown('paid'); } }} title="Выплачено — нажмите для деталей" className={`${glass} rounded-xl p-3 text-center cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className="text-sm font-semibold flex items-center justify-center gap-1" style={{ color: '#ef4444' }}>{salaryDetail.totalPaid.toLocaleString('ru')} ₽
                        <EditAmountPencil primary={primary} size={10} title="Изменить сумму — открыть форму выплаты ниже" onClick={() => flashSalaryForm('salary-payout')} />
                      </div>
                      <div className={`text-[10px] ${sub} underline decoration-dotted underline-offset-2`}>Выплачено</div>
                    </div>
                    <div role="button" tabIndex={0} onClick={() => setSalaryBreakdown('balance')} onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSalaryBreakdown('balance'); } }} title="К выплате — нажмите для деталей" className={`${glass} rounded-xl p-3 text-center cursor-pointer transition active:opacity-70 hover:border-[var(--ring)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]`}>
                      <div className="text-sm font-semibold flex items-center justify-center gap-1" style={{ color: salaryDetail.balanceToPay > 0 ? '#22c55e' : muted }}>{salaryDetail.balanceToPay.toLocaleString('ru')} ₽
                        <EditAmountPencil primary={primary} size={10} title="Изменить сумму — открыть форму штрафа ниже" onClick={() => flashSalaryForm('salary-fine')} />
                      </div>
                      <div className={`text-[10px] ${sub} underline decoration-dotted underline-offset-2`}>К выплате</div>
                    </div>
                  </div>
                  {(() => {
                    const debt = piggyBank?.spenderDebts?.find(d => d.spentById === selectedSalaryWorkerId);
                    if (!debt || debt.totalSpent <= 0) return null;
                    const repayVal = repayDetailAmount || String(debt.totalSpent);
                    const repayNum = Number(repayVal.replace(',', '.'));
                    const isValid = Number.isFinite(repayNum) && repayNum >= 0.01 && repayNum <= debt.totalSpent && Number(repayNum.toFixed(2)) === repayNum;
                    return (
                      <div className={`${glass} rounded-xl p-3 mb-3 border border-amber-500/20 bg-amber-500/10`}>
                        <div className="flex items-center justify-between mb-2">
                          <div>
                            <div className={`text-xs ${sub}`}>Долг копилки</div>
                            <div className={`text-[11px] ${sub}`}>{debt.count} покупок · долг {debt.totalSpent.toLocaleString('ru')} ₽</div>
                          </div>
                          <div className="text-sm font-bold" style={{ color: '#F59E0B' }}>-{debt.totalSpent.toLocaleString('ru')} ₽</div>
                        </div>
                        <div className="flex gap-2">
                          <input type="number" inputMode="decimal" step="0.01" min={0.01} max={debt.totalSpent} value={repayVal} onChange={e => setRepayDetailAmount(e.target.value)} placeholder={String(debt.totalSpent)} className={`${inputCls} flex-1 text-sm py-2 px-3 rounded-xl`} />
                          <button onClick={() => handleRepayPiggyDebt(selectedSalaryWorkerId!, repayNum)} disabled={!isValid} className="px-4 rounded-xl text-xs font-medium text-white disabled:opacity-40" style={{ background: '#F59E0B' }}>Погасить</button>
                        </div>
                        {!isValid && repayVal && <div className="text-[11px] text-red-500 mt-1">Введите сумму от 0,01 до {debt.totalSpent.toLocaleString('ru')} ₽</div>}
                      </div>
                    );
                  })()}

                  {/* Bookings list */}
                  <div ref={salaryBookingsRef} className={`${glass} rounded-2xl p-4 mb-3 scroll-mt-24`}>
                    <div className="flex justify-between items-center mb-2">
                      <h3 className="font-semibold text-sm">Записи ({salaryDetail.completedBookingsCount})</h3>
                      <span className={`text-[11px] ${sub}`}>Смен: {salaryDetail.shiftCount}</span>
                    </div>
                    {salaryDetail.shiftDates && salaryDetail.shiftDates.length > 0 && (
                      <div className={`text-[11px] ${sub} mb-2`}>Выходы: {salaryDetail.shiftDates.join(', ')}</div>
                    )}
                    <div className="mb-2">
                      <BookingSearchField value={salaryBookingQuery} onChange={setSalaryBookingQuery} />
                    </div>
                    {visibleSalaryBookings.length === 0 ? (
                      <div className={`text-xs ${sub} py-3 text-center`}>
                        {salaryBookingQuery.trim() ? 'По этому запросу записей нет' : 'Нет записей за выбранный период'}
                      </div>
                    ) : (
                      visibleSalaryBookings.map(b => (
                        <div key={b.id} onClick={() => setSalaryBookingDetail(b)} className="flex items-center justify-between py-2 border-b cursor-pointer active:opacity-70" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                          <div className="flex-1 min-w-0 mr-2">
                            <div className="text-xs font-medium truncate">
                              {b.date} {b.time} ·{' '}
                              <span className="underline decoration-dotted underline-offset-2 truncate max-w-full" style={{ color: primary }} title="Подробнее об услуге">
                                {b.service}
                              </span>
                            </div>
                            <div className={`text-[10px] ${sub}`}>{b.box} · {b.payType === 'fixed' ? `фикс ${(b.mainEarned ?? b.earned).toLocaleString('ru')} ₽` : `${b.percent}%`}{(b.asvcEarned || 0) > 0 ? ` · допы +${(b.asvcEarned || 0).toLocaleString('ru')} ₽` : ''}</div>
                            {(b.car || b.plate) && (
                              <div className={`text-[10px] ${sub} mt-0.5`}>
                                {[b.car, b.plate].filter(Boolean).join(' · ')}
                              </div>
                            )}
                          </div>
                          <div className="text-right shrink-0">
                            {b.linkId && editingOverrideLinkId === b.linkId ? (
                              <div className="flex items-center gap-1" onClick={e => e.stopPropagation()}>
                                <input type="number" aria-label="Заработок за основную услугу" value={editingOverrideValue}
                                  onChange={e => setEditingOverrideValue(e.target.value)}
                                  onClick={e => e.stopPropagation()}
                                  className={`w-20 text-right text-sm rounded-lg px-2 py-1 ${inputCls}`}
                                  autoFocus onKeyDown={e => {
                                    if (e.key === 'Enter') handleSaveOverrideEarned(b.linkId!);
                                    if (e.key === 'Escape') handleCancelOverrideEarned();
                                  }} />
                                <button onClick={e => { e.stopPropagation(); handleSaveOverrideEarned(b.linkId!); }}
                                  className="text-xs px-1.5 py-0.5 rounded" style={{ background: accent, color: '#fff' }}>✓</button>
                                <button onClick={e => { e.stopPropagation(); handleCancelOverrideEarned(); }}
                                  className="text-xs px-1.5 py-0.5 rounded" style={{ background: '#666', color: '#fff' }}>✕</button>
                              </div>
                            ) : (
                              <div className="flex items-center gap-1.5">
                                <div className="text-right">
                                  <button type="button" onClick={e => { e.stopPropagation(); setSalaryBookingDetail(b); }} title="Открыть детали записи" className="text-sm font-semibold underline decoration-dotted underline-offset-2 cursor-pointer active:opacity-70">{b.earned.toLocaleString('ru')} ₽</button>
                                  {(b.asvcEarned || 0) > 0 && (
                                    <div className={`text-[10px] ${sub}`}>осн. {(b.mainEarned ?? (b.earned - (b.asvcEarned || 0))).toLocaleString('ru')} + допы {(b.asvcEarned || 0).toLocaleString('ru')}</div>
                                  )}
                                  <div className={`text-[10px] ${sub}`}>{b.resourceGroup === 'wash' ? 'Мойка' : 'Детейлинг'}</div>
                                </div>
                                {b.linkId && (
                                  <button onClick={e => {
                                    e.stopPropagation();
                                    setEditingOverrideLinkId(b.linkId!);
                                    setEditingOverrideValue(String(b.overrideEarned ?? b.mainEarned ?? (b.earned - (b.asvcEarned || 0))));
                                  }} className="text-xs opacity-50 hover:opacity-100 transition" title="Изменить заработок">✏️</button>
                                )}
                              </div>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>

                  {/* Bonus form */}
                  <div id="salary-actions" className={`${glass} rounded-2xl p-4 mb-3`}>
                    <h3 className="font-semibold text-sm mb-3" style={{ color: '#22c55e' }}>Премия мастеру</h3>
                    <div className="flex gap-2 mb-3">
                      <input type="number" placeholder="Сумма" value={bonusAmount}
                        onChange={e => setBonusAmount(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      <button onClick={handleAddBonus}
                        className="px-4 rounded-xl text-sm font-semibold text-white" style={{ background: '#22c55e' }}>
                        Начислить
                      </button>
                    </div>
                    <input type="text" placeholder="Примечание (за что премия)" value={bonusNote}
                      onChange={e => setBonusNote(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>

                  {/* Fine form */}
                  <div id="salary-fine" className={`${glass} rounded-2xl p-4 mb-3 scroll-mt-24`}>
                    <h3 className="font-semibold text-sm mb-3" style={{ color: '#ef4444' }}>Штраф мастеру</h3>
                    <div className="flex gap-2 mb-3">
                      <input type="number" placeholder="Сумма" value={fineAmount}
                        onChange={e => setFineAmount(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      <button onClick={handleAddFine}
                        className="px-4 rounded-xl text-sm font-semibold text-white" style={{ background: '#ef4444' }}>
                        Выписать штраф
                      </button>
                    </div>
                    <input type="text" placeholder="Примечание (за что штраф)" value={fineNote}
                      onChange={e => setFineNote(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>

                  {/* Write-off form */}
                  <div id="salary-writeoff" className={`${glass} rounded-2xl p-4 mb-3 scroll-mt-24`}>
                    <h3 className="font-semibold text-sm mb-3" style={{ color: '#ef4444' }}>Списание мастеру</h3>
                    <div className="flex gap-2 mb-3">
                      <input type="number" placeholder="Сумма" value={writeOffAmount}
                        onChange={e => setWriteOffAmount(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      <button onClick={handleAddWriteOff}
                        className="px-4 rounded-xl text-sm font-semibold text-white" style={{ background: '#ef4444' }}>
                        Списать
                      </button>
                    </div>
                    <input type="text" placeholder="Примечание (за что списание)" value={writeOffNote}
                      onChange={e => setWriteOffNote(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>

                  {/* Payout form */}
                  <div ref={salaryPayoutRef} id="salary-payout" className={`${glass} rounded-2xl p-4 mb-3 scroll-mt-24`}>
                    <h3 className="font-semibold text-sm mb-3">Выплата мастеру</h3>
                    <div className="flex gap-2 mb-3">
                      <input type="number" placeholder="Сумма" value={salaryPayAmount}
                        onChange={e => setSalaryPayAmount(e.target.value)}
                        className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                      <button onClick={async () => {
                        const amount = Number(salaryPayAmount);
                        if (!amount || amount < 1) return;
                        const balance = Number(salaryDetail.balanceToPay ?? 0);
                        if (amount > balance) {
                          const ok = window.confirm(
                            `Сумма ${Math.round(amount).toLocaleString('ru')} ₽ превышает доступный баланс (${balance.toLocaleString('ru')} ₽) за период. Выдать сверх баланса?`
                          );
                          if (!ok) return;
                        }
                        if (salaryLoading) return;
                        setSalaryPaying(true);
                        try {
                          const periodLabel = payrollPeriod === 'day' ? 'день' : payrollPeriod === 'week' ? 'неделю' : payrollPeriod === 'month' ? 'месяц' : payrollPeriod === 'custom' ? 'выбранный период' : 'весь период';
                          await apiRequest<{ message: string; payoutId: string; newBalance: number; expenseId: string }>(
                            `/api/owner/workers/${selectedSalaryWorkerId}/pay-salary`, {
                            method: 'POST',
                            body: {
                              period: payrollPeriod,
                              segment: salarySegment,
                              amount: Math.round(amount),
                              note: salaryPayNote.trim() || `Выплата за ${periodLabel}`,
                              clientRequestId: salaryPayRequestId,
                              ...(payrollPeriod === 'custom' ? { dateFrom: payrollDateFrom, dateTo: payrollDateTo } : {}),
                            },
                          });
                          setSalaryPayAmount('');
                          setSalaryPayNote('');
                          setSalaryPayRequestId(newPayRequestId());
                          setBottomToast(`Выплата ${Math.round(amount).toLocaleString('ru')} ₽ для ${salaryDetail.workerName} проведена`);
                          setTimeout(() => setBottomToast(null), 3000);
                          refreshSalaryDetail();
                          reloadBudgetAfterTransaction();
                        } catch (e) {
                          setBottomToast(e instanceof Error ? e.message : 'Ошибка выплаты');
                          setTimeout(() => setBottomToast(null), 4000);
                        } finally { setSalaryPaying(false); }
                      }} className="px-4 rounded-xl text-sm font-semibold text-white" style={{ background: primary }}>
                        {salaryLoading ? '...' : 'Выплатить'}
                      </button>
                    </div>
                    <input type="text" placeholder="Примечание (необязательно)" value={salaryPayNote}
                      onChange={e => setSalaryPayNote(e.target.value)}
                      className={`w-full ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  </div>

                  {/* Operations history */}
                  <div ref={salaryHistoryRef} className={`${glass} rounded-2xl p-4 mb-3 scroll-mt-24`}>
                    <div className="flex items-center justify-between gap-2 mb-2">
                      <h3 className="font-semibold text-sm">История операций</h3>
                      <div className="flex gap-1">
                        {(['all', 'payout'] as const).map((f) => (
                          <button
                            key={f}
                            type="button"
                            onClick={() => setSalaryHistoryFilter(f)}
                            className="px-2 py-1 rounded-lg text-[11px] font-medium transition-colors outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]"
                            style={{ background: salaryHistoryFilter === f ? primary : 'transparent', color: salaryHistoryFilter === f ? '#fff' : sub }}
                          >
                            {f === 'all' ? 'Все' : 'Выплаты'}
                          </button>
                        ))}
                      </div>
                    </div>
                    {(() => {
                      const visibleEntries = salaryHistoryFilter === 'payout'
                        ? salaryDetail.entries.filter((e) => e.kind === 'payout')
                        : salaryDetail.entries;
                      if (visibleEntries.length === 0) {
                        return (
                          <div>
                            <div className={`text-xs ${sub} py-3 text-center`}>
                              {salaryHistoryFilter === 'payout' ? 'Выплат за период не было' : 'Операций не было'}
                            </div>
                            {salaryHistoryFilter === 'payout' && salaryDetail.entries.length > 0 && (
                              <button
                                type="button"
                                onClick={() => setSalaryHistoryFilter('all')}
                                className="w-full py-1.5 text-xs font-medium underline underline-offset-2 outline-none focus-visible:ring-2 focus-visible:ring-[var(--ring)]"
                              >
                                Показать все операции
                              </button>
                            )}
                          </div>
                        );
                      }
                      return visibleEntries.slice(0, 20).map(e => {
                        const isEditing = editingEntryId === e.id;
                        // kind="deduction" общий для штрафа и списания:
                        // списание определяем по примечанию (форма списания
                        // всегда пишет "Списание..." — см. handleAddWriteOff).
                        const isWriteOffNote = (n?: string) => (n || '').trim().toLowerCase().startsWith('списан');
                        const getKindLabel = (kind: string, note?: string) => {
                          if (kind === 'deduction') return isWriteOffNote(note) ? 'Списание' : 'Штраф';
                          return ({ bonus: 'Премия', payout: 'Выплата', advance: 'Аванс', adjustment: 'Корректировка', fine: 'Штраф', } as Record<string, string>)[kind] || kind;
                        };
                        // Legacy: старые штрафы хранятся как deduction — различаем по примечанию
                        const resolvedKind = e.kind === 'deduction' ? (isWriteOffNote(e.note) ? 'deduction' : 'fine') : e.kind;
                        const kindColor: Record<string, string> = {
                          bonus: '#22c55e', deduction: '#ef4444', fine: '#ef4444', payout: isDark ? '#E4E4E7' : '#131316',
                          advance: '#f59e0b', adjustment: '#3b82f6',
                        };
                        const canEdit = e.kind === 'payout' || e.kind === 'deduction' || e.kind === 'fine' || e.kind === 'bonus' || e.kind === 'advance' || e.kind === 'adjustment';
                        return (
                          <div key={e.id} className="flex items-start justify-between py-2 border-b gap-2" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                            {isEditing ? (
                              <div className="flex-1 min-w-0">
                                <div className="flex gap-2 mb-1">
                                  <input type="number" value={editAmount} onChange={e2 => setEditAmount(e2.target.value)} className={`${inputCls} flex-1 text-xs py-1 px-2 rounded-lg`} />
                                  <button onClick={handleUpdateEntry} className="p-1 rounded-lg text-white" style={{ background: primary }}><Check size={14} strokeWidth={1.75} /></button>
                                  <button onClick={() => { void handleDeleteEntry(); }} title="Удалить операцию" className="p-1 rounded-lg border" style={{ borderColor: '#ef444440', color: '#ef4444' }}><Trash2 size={14} strokeWidth={1.75} /></button>
                                  <button onClick={() => setEditingEntryId(null)} className="p-1 rounded-lg border" style={{ borderColor: `${primary}40`, color: muted }}><X size={14} strokeWidth={1.75} /></button>
                                </div>
                                <input type="text" value={editNote} onChange={e2 => setEditNote(e2.target.value)} placeholder="Примечание" className={`${inputCls} w-full text-xs py-1 px-2 rounded-lg`} />
                              </div>
                            ) : (
                              <>
                                <div className="flex-1 min-w-0">
                                  <div className="text-xs font-medium">
                                    <span className="font-semibold" style={{ color: kindColor[resolvedKind] || muted }}>{e.kindLabel ?? getKindLabel(e.kind, e.note)}</span>
                                    {' · '}{e.amount.toLocaleString('ru')} ₽
                                  </div>
                                  {e.note && <div className={`text-[10px] ${sub}`}>{e.note}</div>}
                                </div>
                                <div className="text-right shrink-0 flex items-center gap-1">
                                  <div>
                                    <div className="text-[11px] font-medium">{e.entryDate || new Date(e.createdAt).toLocaleDateString('ru')}</div>
                                    <div className={`text-[10px] ${sub}`}>{e.createdByName}</div>
                                  </div>
                                  {canEdit && <button onClick={() => { setEditingEntryId(e.id); setEditAmount(String(e.amount)); setEditNote(e.note || ''); }} className="p-1 rounded hover:bg-white/10" style={{ color: muted }}><Edit3 size={12} strokeWidth={1.75} /></button>}
                                </div>
                              </>
                            )}
                          </div>
                        );
                      })
                    })()}
                  </div>
                  {/* Дубль расшифровки отключён: единый bottom-sheet SALARY SUMMARY BREAKDOWN внизу файла */}
                  {false && salaryBreakdown && (
                    <div className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50" onClick={() => setSalaryBreakdown(null)}>
                      <div
                        onClick={(e) => e.stopPropagation()}
                        className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} w-full max-w-sm rounded-t-3xl p-5 max-h-[85vh] overflow-y-auto`}
                      >
                        <div className="mx-auto mb-4 h-1 w-10 rounded-full bg-gray-300" />
                        <div className="mb-4 flex items-center justify-between gap-3">
                          <h3 className="font-semibold">
                            {salaryBreakdown === 'earned'
                              ? `Заработано${salaryDetail ? ` · ${salaryDetail.completedBookingsCount} записей` : ''}`
                              : salaryBreakdown === 'paid'
                                ? 'Выплачено · расшифровка'
                                : 'К выплате — состав'}
                          </h3>
                          <button onClick={() => setSalaryBreakdown(null)} className={`rounded-xl px-3 py-1.5 text-sm border border-border ${sub}`}>Закрыть</button>
                        </div>
                        {(!salaryDetail || salaryLoading) && (
                          <div className={`text-sm ${sub} py-6 text-center`}>Загрузка…</div>
                        )}
                        {salaryDetail && !salaryLoading && salaryBreakdown === 'earned' && (
                          <div className="space-y-1.5">
                            {salaryDetail.bookings.length === 0 && <div className={`text-sm ${sub} py-4 text-center`}>Нет записей за период</div>}
                            {salaryDetail.bookings.slice(0, 50).map((b) => (
                              <button
                                key={b.id}
                                onClick={() => { setSalaryBreakdown(null); setSalaryBookingDetail(b); }}
                                className="flex w-full items-center justify-between gap-3 rounded-xl p-3 text-left active:opacity-70"
                                style={{ background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.03)' }}
                              >
                                <div className="min-w-0">
                                  <div className="truncate text-sm font-medium tabular-nums">{b.date} {b.time} · {b.service}</div>
                                  <div className={`text-xs ${sub}`}>{[b.car, b.plate].filter(Boolean).join(' · ')}{[b.car || b.plate, b.box].filter(Boolean).length > 0 ? ' · ' : ''}{b.box || ''} · {b.payType === 'fixed' ? 'фикс' : `${b.percent}%`}</div>
                                </div>
                                <div className="shrink-0 text-sm font-semibold" style={{ color: accent }}>+{b.earned.toLocaleString('ru')} ₽</div>
                              </button>
                            ))}
                            <div className="flex justify-between pt-2 text-sm font-bold">
                              <span>Итого</span>
                              <span>{salaryDetail.totalEarned.toLocaleString('ru')} ₽</span>
                            </div>
                          </div>
                        )}
                        {salaryDetail && !salaryLoading && salaryBreakdown === 'paid' && (
                          <div className="space-y-1.5">
                            {(() => {
                              const payouts = salaryDetail.entries.filter((e) => e.kind === 'payout');
                              if (payouts.length === 0) {
                                return <div className={`text-sm ${sub} py-4 text-center`}>Выплат за период не было · всего выплачено {salaryDetail.totalPaid.toLocaleString('ru')} ₽</div>;
                              }
                              return (
                                <>
                                  {payouts.slice(0, 50).map((e) => (
                                    <div key={e.id} className="flex items-center justify-between gap-3 rounded-xl p-3" style={{ background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.03)' }}>
                                      <div className="min-w-0">
                                        <div className="text-sm font-medium">Выплата</div>
                                        <div className={`text-xs ${sub} truncate`}>{[e.note, e.createdByName].filter(Boolean).join(' · ')} · {e.entryDate || new Date(e.createdAt).toLocaleDateString('ru')}</div>
                                      </div>
                                      <div className="shrink-0 text-sm font-semibold">{e.amount.toLocaleString('ru')} ₽</div>
                                    </div>
                                  ))}
                                  <div className="flex justify-between pt-2 text-sm font-bold">
                                    <span>Итого выплачено</span>
                                    <span style={{ color: '#ef4444' }}>{salaryDetail.totalPaid.toLocaleString('ru')} ₽</span>
                                  </div>
                                </>
                              );
                            })()}
                          </div>
                        )}
                        {salaryDetail && !salaryLoading && salaryBreakdown === 'balance' && (
                          <div className="space-y-1.5 text-sm">
                            {(() => {
                              const shiftPay = salaryDetail.shiftCount * salaryDetail.salaryPerShift;
                              const bonuses = salaryDetail.entries.filter((e) => e.kind === 'bonus').reduce((s, e) => s + e.amount, 0);
                              const advances = salaryDetail.entries.filter((e) => e.kind === 'advance').reduce((s, e) => s + e.amount, 0);
                              const isLegacyFine = (e: PayrollEntry) => e.kind === 'deduction' && /штраф/i.test(e.note || '');
                              const deductions = salaryDetail.entries.filter((e) => e.kind === 'deduction' && !isLegacyFine(e)).reduce((s, e) => s + e.amount, 0);
                              const fines = salaryDetail.entries.filter((e) => e.kind === 'fine' || isLegacyFine(e)).reduce((s, e) => s + e.amount, 0);
                              const adjustments = salaryDetail.entries.filter((e) => e.kind === 'adjustment').reduce((s, e) => s + e.amount, 0);
                              return (
                                <>
                                  <div className="flex justify-between"><span className={sub}>С услуг</span><span className="font-medium">{salaryDetail.totalEarned.toLocaleString('ru')} ₽</span></div>
                                  <div className="flex justify-between"><span className={sub}>Оклад</span><span className="font-medium">{salaryDetail.salaryBase.toLocaleString('ru')} ₽</span></div>
                                  <div className="flex justify-between"><span className={sub}>За смены</span><span className="font-medium">{shiftPay.toLocaleString('ru')} ₽ <span className={`text-xs ${sub}`}>({salaryDetail.shiftCount} × {salaryDetail.salaryPerShift.toLocaleString('ru')} ₽)</span></span></div>
                                  {bonuses > 0 && <div className="flex justify-between"><span className={sub}>Бонусы</span><span className="font-medium" style={{ color: '#22c55e' }}>+{bonuses.toLocaleString('ru')} ₽</span></div>}
                                  {adjustments > 0 && <div className="flex justify-between"><span className={sub}>Корректировки +</span><span className="font-medium" style={{ color: '#22c55e' }}>+{adjustments.toLocaleString('ru')} ₽</span></div>}
                                  {advances > 0 && <div className="flex justify-between"><span className={sub}>Авансы</span><span className="font-medium" style={{ color: '#f59e0b' }}>-{advances.toLocaleString('ru')} ₽</span></div>}
                                  {deductions > 0 && <div className="flex justify-between"><span className={sub}>Списания</span><span className="font-medium" style={{ color: '#ef4444' }}>-{deductions.toLocaleString('ru')} ₽</span></div>}
                                  {fines > 0 && <div className="flex justify-between"><span className={sub}>Штрафы</span><span className="font-medium" style={{ color: '#ef4444' }}>-{fines.toLocaleString('ru')} ₽</span></div>}
                                  {adjustments < 0 && <div className="flex justify-between"><span className={sub}>Корректировки −</span><span className="font-medium" style={{ color: '#ef4444' }}>{adjustments.toLocaleString('ru')} ₽</span></div>}
                                  <div className="flex justify-between"><span className={sub}>Выплачено</span><span className="font-medium" style={{ color: '#ef4444' }}>-{salaryDetail.totalPaid.toLocaleString('ru')} ₽</span></div>
                                  <div className="mt-1.5 flex justify-between border-t pt-1.5 text-base font-bold" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }}>
                                    <span>К выплате</span>
                                    <span style={{ color: salaryDetail.balanceToPay > 0 ? '#22c55e' : muted }}>{salaryDetail.balanceToPay.toLocaleString('ru')} ₽</span>
                                  </div>
                                </>
                              );
                            })()}
                          </div>
                        )}
                      </div>
                    </div>
                  )}
                </>
              )}
            </motion.div>
          )}

          {/* в”Ђв”Ђ STOCK в”Ђв”Ђ */}
          {page === 'stock' && (
            <OwnerStockPage shiftChecklists={shiftChecklists} adminShiftInspections={adminShiftInspections} />
          )}

          {/* в”Ђв”Ђ WALLET в”Ђв”Ђ */}
          {walletOpen && (
            <OwnerWalletScreen
              walletData={walletData}
              walletLoading={walletLoading}
              onReload={loadWallet}
              dateFrom={walletDateFrom}
              onClearDates={() => { setWalletDateFrom(''); setWalletDateTo(''); }}
              isSettingsContext={page === 'settings'}
              onBack={() => setSettingsSection(null)}
              onStartAddIncome={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }}
              onStartAddExpense={() => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }}
              archiveHighlight={archiveHighlight}
              highlightId={archiveHighlightId}
              onEditIncome={openEditIncome}
              onEditExpense={openEditExpense}
              primary={primary}
              glass={glass}
              sub={sub}
              isDark={isDark}
            />
          )}

          {/* в”Ђв”Ђ PIGGY BANK / FINANCE HUB в”Ђв”Ђ */}
          {page === 'piggy-bank' && !waitingForPiggy && (
            <OwnerPiggyBankScreen
              piggyBank={piggyBank}
              piggyBankBalance={piggyBankBalance}
              piggyBankTxs={piggyBankTxs}
              piggyBankLoading={piggyBankLoading}
              piggyTab={piggyTab}
              setPiggyTab={setPiggyTab}
              piggyTxExpanded={piggyTxExpanded}
              setPiggyTxExpanded={setPiggyTxExpanded}
              dateFrom={piggyDateFrom}
              dateTo={piggyDateTo}
              onClearDates={() => { setPiggyDateFrom(''); setPiggyDateTo(''); }}
              onReload={loadPiggyBank}
              onExport={handlePiggyBankExport}
              exportingKind={exportingKind}
              onOpenAdjust={openPiggyAdjust}
              onOpenDeposit={openPiggyDeposit}
              onOpenWithdraw={openPiggyWithdraw}
              onRepayDebt={handleRepayPiggyDebt}
              onOpenArchives={() => setShowArchivesModal(true)}
              archiveHighlight={archiveHighlight}
              highlightId={archiveHighlightId}
              onSelectBooking={(booking) => { setSelectedBooking(booking); setShowBookingDetail(true); }}
              onDeleteTx={(txId, label) => setPendingPiggyDelete({ id: txId, label })}
              onRestoreTx={handlePiggyRestoreTx}
              deletingTxId={piggyDeleting ? pendingPiggyDelete?.id ?? null : null}
              primary={primary}
              glass={glass}
              sub={sub}
              isDark={isDark}
            />
          )}

          {/* в”Ђв”Ђ REPORTS в”Ђв”Ђ */}
          {reportsOpen && (
            (() => {
              // Сводка, отчёт и кошелёк используют одну неделю, с субботы по пятницу.
              const piggyMovement = (type: string) => piggyBankTxs
                .filter(tx => tx.transactionType === type)
                .reduce((sum, tx) => sum + tx.amount, 0);
              const reportByService = services.map(service => ({
                name: service.name.split(' ')[0],
                revenue: weeklyCompletedBookings.filter(booking => booking.serviceId === service.id).reduce((sum, booking) => sum + booking.price, 0),
                count: weeklyCompletedBookings.filter(booking => booking.serviceId === service.id).length,
              })).filter(service => service.count > 0);
              const reportTopServiceName = [...reportByService].sort((left, right) => right.revenue - left.revenue)[0]?.name || 'Нет данных';
              const reportBoxLoadData = boxes.filter((box) => box.active).map((box) => {
                const boxBookings = weeklyCompletedBookings.filter((booking) => booking.box === box.name);
                return {
                  name: box.name,
                  count: boxBookings.length,
                  revenue: boxBookings.reduce((sum, booking) => sum + booking.price, 0),
                };
              });
              const reportWorkerEfficiencyData = workers.filter((worker) => worker.active).map((worker) => {
                const workerBookings = weeklyCompletedBookings.filter((booking) => booking.workers.some((item) => item.workerId === worker.id));
                const workerRevenue = workerBookings.reduce((sum, booking) => sum + booking.price, 0);
                return {
                  id: worker.id,
                  name: worker.name,
                  completed: workerBookings.length,
                  revenue: workerRevenue,
                  averageCheck: workerBookings.length > 0 ? Math.round(workerRevenue / workerBookings.length) : 0,
                };
              }).sort((left, right) => right.revenue - left.revenue);
              const reportReferralData = (() => {
                const map = new Map<string, { label: string; count: number; revenue: number }>();
                weeklyCompletedBookings.forEach((b) => {
                  const src = (b.referralSource?.trim() || 'Не указано');
                  const cur = map.get(src) || { label: src, count: 0, revenue: 0 };
                  cur.count += 1;
                  cur.revenue += b.price;
                  map.set(src, cur);
                });
                return Array.from(map.values()).sort((a, b) => b.revenue - a.revenue || b.count - a.count);
              })();
              const reportReferralTotal = reportReferralData.reduce((s, r) => s + r.count, 0);
              return (
            <motion.div key="reports" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <div className="flex justify-between items-center mb-4">
                <h2 className="font-semibold">Отчёты</h2>
                <div className="flex gap-1.5">
                  <button onClick={() => { setPage('settings'); setSettingsSection('money-flow'); }} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs font-medium" style={{ background: `${primary}18`, color: primary }}>
                    <ArrowLeftRight size={12} strokeWidth={1.75} />Движение денег
                  </button>
                  <button onClick={() => openExportModal('report')} disabled={exportingKind !== null} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs text-white disabled:opacity-60" style={{ background: accent }}>
                    <Download size={12} strokeWidth={1.75} />{exportingKind === 'report' ? '...' : 'Excel'}
                  </button>
                  <button onClick={() => openExportModal('pdf')} disabled={exportingKind !== null} className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg text-xs text-white disabled:opacity-60" style={{ background: accent }}>
                    <Download size={12} strokeWidth={1.75} />{exportingKind === 'pdf' ? '...' : 'PDF'}
                  </button>
                </div>
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="text-xs text-[#71717A] mb-3">Сводные Telegram-отчёты</div>
                <div className="grid grid-cols-2 gap-2">
                  {[
                    { period: 'daily', segment: 'wash', label: 'День · мойка' },
                    { period: 'daily', segment: 'detailing', label: 'День · детейлинг' },
                    { period: 'weekly', segment: 'wash', label: 'Неделя · мойка' },
                    { period: 'weekly', segment: 'detailing', label: 'Неделя · детейлинг' },
                  ].map((item) => {
                    const key = `${item.period}-${item.segment}`;
                    return (
                      <button
                        key={key}
                        onClick={() => { void handleSummaryReport(item.period as 'daily' | 'weekly', item.segment as 'wash' | 'detailing'); }}
                        disabled={sendingSummaryReport !== null}
                        className="rounded-xl px-3 py-3 text-sm font-medium text-left disabled:opacity-60"
                        style={{ background: sendingSummaryReport === key ? `${primary}35` : `${primary}15`, color: primary }}
                      >
                        {sendingSummaryReport === key ? 'Отправка...' : item.label}
                      </button>
                    );
                  })}
                </div>
              </div>
              <div className="grid grid-cols-2 gap-3 mb-4">
                {[
                  { label: 'Средний чек', value: `${averageCheck.toLocaleString('ru')} ₽`, color: primary },
                  { label: 'Топ-услуга', value: reportTopServiceName, color: '#312E81' },
                  { label: 'Активных клиентов', value: clientInsights.filter((client) => client.activeCount > 0).length, color: accent },
                  { label: 'Долги клиентов', value: `${clientInsights.reduce((sum, client) => sum + client.debtBalance, 0).toLocaleString('ru')} ₽`, color: '#EF4444' },
                ].map((item) => (
                  <div key={item.label} className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs ${sub} flex items-center gap-1.5`}>{item.label}
                      {item.label === 'Долги клиентов' && (
                        <EditAmountPencil primary={primary} size={11} title="Изменить долги — открыть клиентов" onClick={() => { setPage('settings'); setSettingsSection('clients'); }} />
                      )}
                      {item.label === 'Средний чек' && (
                        <EditAmountPencil primary={primary} size={11} title="Средний чек считается из записей — открыть календарь" onClick={() => setPage('calendar')} />
                      )}
                    </div>
                    <div className="font-bold mt-2" style={{ color: item.color }}>{item.value}</div>
                  </div>
                ))}
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-3`}>ФИНАНСОВЫЙ ИТОГ · {reportDateFrom} — {reportDateTo}</div>
                {[
                  { label: 'Выручка', value: `${totalRevenue.toLocaleString('ru')} ₽`, color: accent },
                  { label: 'Доп. доходы', value: `${totalIncomes.toLocaleString('ru')} ₽`, color: primary },
                  { label: 'Расходы', value: `${totalExpenses.toLocaleString('ru')} ₽`, color: '#FF6B6B' },
                  { label: 'Аутсорс', value: `${totalOutsource.toLocaleString('ru')} ₽`, color: '#FF6B6B' },
                  { label: 'Прибыль', value: `${Math.abs(profit).toLocaleString('ru')} ₽${profit < 0 ? ' (убыток)' : ''}`, color: profit >= 0 ? accent : '#FF6B6B' },
                  { label: 'Маржа', value: `${totalRevenue > 0 ? Math.round((profit / totalRevenue) * 100) : 0}%`, color: '#312E81' },
                ].map(r => (
                  <div key={r.label} className="flex justify-between py-2.5 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                    <span className="text-sm flex items-center gap-1.5">{r.label}
                      {r.label === 'Доп. доходы' && (
                        <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить доход" onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                      )}
                      {r.label === 'Расходы' && (
                        <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить расход" onClick={() => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }} />
                      )}
                      {(r.label === 'Выручка' || r.label === 'Прибыль') && (
                        <EditAmountPencil primary={primary} size={11} title={`${r.label} считается автоматически — скорректировать через доход`} onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                      )}
                    </span>
                    <span className="font-semibold" style={{ color: r.color }}>{r.value}</span>
                  </div>
                ))}
              </div>

              {/* Откуда узнали */}
              {reportReferralData.length > 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-4`}>
                  <div className={`text-xs ${sub} mb-3`}>ОТКУДА УЗНАЛИ · {reportReferralTotal} завершённых записей</div>
                  <div className="flex gap-4 items-center">
                    <div className="w-[140px] h-[140px] shrink-0">
                      <ResponsiveContainer width="100%" height="100%">
                        <PieChart>
                          <Pie data={reportReferralData} dataKey="count" nameKey="label" innerRadius={36} outerRadius={62} paddingAngle={2} strokeWidth={0}>
                            {reportReferralData.map((entry, idx) => {
                              const palette = ['#0EA5E9', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#6366F1', '#EC4899', '#71717A'];
                              return <Cell key={entry.label} fill={palette[idx % palette.length]} />;
                            })}
                          </Pie>
                          <Tooltip contentStyle={tooltipStyle} formatter={(v: any, _n: any, p: any) => [`${v} зап. · ${p.payload.revenue.toLocaleString('ru')} ₽`, p.payload.label]} />
                        </PieChart>
                      </ResponsiveContainer>
                    </div>
                    <div className="flex-1 space-y-2">
                      {reportReferralData.map((row, idx) => {
                        const palette = ['#0EA5E9', '#8B5CF6', '#10B981', '#F59E0B', '#EF4444', '#6366F1', '#EC4899', '#71717A'];
                        const pct = reportReferralTotal > 0 ? Math.round((row.count / reportReferralTotal) * 100) : 0;
                        return (
                          <div key={row.label} className="flex items-center justify-between gap-2 text-xs">
                            <span className="flex items-center gap-1.5 min-w-0">
                              <span className="w-2 h-2 rounded-full shrink-0" style={{ background: palette[idx % palette.length] }} />
                              <span className="truncate font-medium">{row.label}</span>
                              <span className={sub}>· {pct}%</span>
                            </span>
                            <span className="shrink-0 tabular-nums font-semibold">{row.count} · {row.revenue.toLocaleString('ru')} ₽</span>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                  <div className={`mt-3 pt-3 border-t text-[11px] ${sub}`} style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                    Считаются только завершённые записи за выбранный период. Источник берётся из карточки записи («Откуда узнал»).
                  </div>
                </div>
              )}

              {/* Копилка в отчётах */}
              {piggyBank && (
                <div className={`${glass} rounded-2xl p-4 mb-4`}>
                  <div className="flex items-center justify-between mb-3">
                    <span className={`text-xs font-medium ${sub} uppercase tracking-wider`}>💰 КОПИЛКА</span>
                    <button onClick={handlePiggyBankExport} disabled={exportingKind !== null}
                      className="flex items-center gap-1 px-2 py-1 rounded-lg text-xs text-white disabled:opacity-60" style={{ background: accent }}>
                      <Download size={11} strokeWidth={1.75} />{exportingKind === 'piggy-bank' ? '...' : 'Excel'}
                    </button>
                  </div>
                  <div className="flex justify-between py-2 text-sm">
                    <span className={`${sub} flex items-center gap-1.5`}>Баланс за всё время
                      <EditAmountPencil primary={primary} size={11} title="Изменить сумму копилки" onClick={() => setPage('piggy-bank')} />
                    </span>
                    <span className="font-semibold" style={{ color: piggyBankBalance >= 0 ? accent : '#FF6B6B' }}>{piggyBankBalance.toLocaleString('ru')} ₽</span>
                  </div>
                  <div className="flex justify-between py-2 text-sm">
                    <span className={sub}>Изменение за неделю</span>
                    <span style={{ color: piggyBank.combinedBalance >= 0 ? accent : '#FF6B6B' }}>{piggyBank.combinedBalance.toLocaleString('ru')} ₽</span>
                  </div>
                  <div className="flex justify-between py-2 text-sm">
                    <span className={sub}>Начислено за услуги</span>
                    <span style={{ color: accent }}>+{piggyMovement('deposit_24percent').toLocaleString('ru')} ₽</span>
                  </div>
                  <div className="flex justify-between py-2 text-sm">
                    <span className={sub}>Снято на материалы</span>
                    <span style={{ color: '#FF6B6B' }}>{piggyMovement('material_withdrawal').toLocaleString('ru')} ₽</span>
                  </div>
                  <div className="flex justify-between py-2 text-sm">
                    <span className={sub}>Возврат материалов</span>
                    <span style={{ color: accent }}>+{piggyMovement('material_repayment').toLocaleString('ru')} ₽</span>
                  </div>
                </div>
              )}

              {/* Доходы */}
              {weeklyIncomes.length > 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-4`}>
                  <div className={`text-xs ${sub} mb-3 flex items-center gap-1.5`}>ДОХОДЫ
                    <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить доход" onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                  </div>
                  <div className="space-y-2">
                    {weeklyIncomes.slice(0, 10).map(inc => (
                      <div key={inc.id} className="flex justify-between items-center py-2 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <div>
                          <div className="text-sm font-medium">{inc.source}</div>
                          <div className={`text-xs ${sub}`}>{inc.date}{inc.note ? ` · ${inc.note}` : ''}</div>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <div className="font-semibold text-sm" style={{ color: primary }}>+{inc.amount.toLocaleString('ru')} ₽</div>
                          <EditAmountPencil primary={primary} size={11} title="Редактировать доход" onClick={() => openEditIncome(inc)} />
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              {/* Services chart */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-3`}>ВЫРУЧКА ПО УСЛУГАМ</div>
                <ResponsiveContainer width="100%" height={120}>
                  <BarChart data={reportByService} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
                    <CartesianGrid strokeDasharray="3 3" stroke={isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)'} />
                    <XAxis dataKey="name" tick={{ fontSize: 9, fill: isDark ? '#A1A1AA' : '#71717A' }} axisLine={false} tickLine={false} />
                    <YAxis tick={{ fontSize: 8, fill: isDark ? '#A1A1AA' : '#71717A' }} axisLine={false} tickLine={false} />
                    <Tooltip contentStyle={tooltipStyle} />
                    <Bar dataKey="revenue" fill={primary} radius={[4, 4, 0, 0]} name="Выручка" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-3`}>ЗАГРУЗКА ПО БОКСАМ</div>
                <div className="space-y-3">
                  {reportBoxLoadData.map((box) => (
                    <div key={box.name}>
                      <div className="flex justify-between items-center mb-1">
                        <span className="text-sm font-medium">{box.name}</span>
                        <span className={`text-xs ${sub}`}>{box.count} записей · {box.revenue.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="h-2 rounded-full" style={{ background: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)' }}>
                        <div className="h-2 rounded-full" style={{ width: `${Math.min(100, box.count * 18)}%`, background: primary }} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs ${sub} mb-3`}>ЭФФЕКТИВНОСТЬ МАСТЕРОВ</div>
                <div className="space-y-2">
                  {reportWorkerEfficiencyData.map((worker) => (
                    <div key={worker.id} className={`${glass} rounded-xl p-3 flex items-center justify-between gap-3`}>
                      <div className="min-w-0">
                        <div className="text-sm font-medium truncate">{worker.name}</div>
                        <div className={`text-xs ${sub}`}>{worker.completed} завершённых · средний чек {worker.averageCheck.toLocaleString('ru')} ₽</div>
                      </div>
                      <div className="text-right shrink-0">
                        <div className="font-semibold">{worker.revenue.toLocaleString('ru')} ₽</div>
                        <div className={`text-xs ${sub}`}>выручка</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="flex items-center justify-between gap-3 mb-3">
                  <div>
                    <div className={`text-xs ${sub} uppercase tracking-wider`}>Клиентские карточки</div>
                    <div className={`text-xs ${sub} mt-1`}>История визитов, траты, любимые услуги, заметки и долги</div>
                  </div>
                  <button
                    onClick={() => setShowCreateClient(true)}
                    className="px-3 py-2 rounded-xl text-xs font-medium text-white flex items-center gap-1.5"
                    style={{ background: primary }}
                  >
                    <Plus size={14} strokeWidth={1.75} />
                    Новый клиент
                  </button>
                </div>
                <input
                  className={inputCls}
                  placeholder="Поиск по имени, телефону, авто, услуге"
                  value={clientSearch}
                  onChange={(event) => setClientSearch(event.target.value)}
                />
                <div className="space-y-3 mt-3">
                  {filteredClientInsights.slice(0, 12).map((client) => {
                    const draft = clientCardDrafts[client.id] || { name: client.name || '', phone: client.phone || '', car: client.car || '', plate: client.plate || '', plateType: client.plateType || 'russian', notes: client.notes || '', debtBalance: String(client.debtBalance || 0), adminRating: client.adminRating || 0, adminNote: client.adminNote || '', referralSource: client.referralSource || '' };
                    return (
                      <div key={client.id} className={`${glass} rounded-2xl p-4`}>
                        <div className="flex flex-wrap items-start justify-between gap-3 mb-3">
                          <div>
                            <div className="font-semibold flex items-center gap-2 flex-wrap">{client.name}<span className="inline-flex items-center px-2 py-0.5 rounded-full text-[10px] font-medium" style={{ background: `${primary}14`, color: primary, border: `1px solid ${primary}22` }}>{client.referralSource?.trim() || 'Не указано'}</span></div>
                            <div className={`text-xs ${sub}`}>{client.phone} · {client.car || 'Авто не указано'} {client.plate ? `· ${client.plate}` : ''} · <span className="font-medium">Откуда: {client.referralSource?.trim() || 'Не указано'}</span></div>
                          </div>
                          <div className="text-right">
                            <div className="text-sm font-semibold">{client.totalSpent.toLocaleString('ru')} ₽</div>
                            <div className={`text-xs ${sub}`}>{client.visits} визитов · последний {client.lastVisit}</div>
                            <div className="mt-2 flex gap-3">
                              <button
                                type="button"
                                onClick={() => openBookingForClient(client, 'completed')}
                                className="text-xs font-medium"
                                style={{ color: primary }}
                              >
                                + Прошлая запись
                              </button>
                              <button
                                type="button"
                                onClick={() => openBookingForClient(client, 'confirmed')}
                                className="text-xs font-medium"
                                style={{ color: primary }}
                              >
                                + Новая запись
                              </button>
                            </div>
                          </div>
                        </div>
                        {(client.adminNote || draft.adminNote) && (
                          <div className={`rounded-xl px-3 py-2.5 mb-3 text-sm border ${isDark ? 'bg-amber-500/10 border-amber-500/20 text-amber-300' : 'bg-amber-50 border-amber-200 text-amber-800'}`}>
                            <div className={`text-xs font-medium mb-1 ${isDark ? 'text-amber-400' : 'text-amber-600'}`}>⚑ Примечание:</div>
                            {draft.adminNote || client.adminNote}
                          </div>
                        )}
                        <div className="grid grid-cols-3 gap-2 mb-3">
                          <div className={`${glass} rounded-xl px-3 py-2`}>
                            <div className={`text-[11px] ${sub}`}>Любимая услуга</div>
                            <div className="text-sm font-medium mt-1">{client.favoriteService}</div>
                          </div>
                          <div className={`${glass} rounded-xl px-3 py-2`}>
                            <div className={`text-[11px] ${sub}`}>Активных записей</div>
                            <div className="text-sm font-medium mt-1">{client.activeCount}</div>
                          </div>
                          <div className={`${glass} rounded-xl px-3 py-2`}>
                            <div className={`text-[11px] ${sub}`}>Долг</div>
                            <div className="text-sm font-medium mt-1">{client.debtBalance.toLocaleString('ru')} ₽</div>
                          </div>
                        </div>
                        <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
                          <textarea
                            className={`${inputCls} h-24 resize-none`}
                            placeholder="Заметки по клиенту"
                            value={draft.notes}
                            onChange={(event) => setClientCardDrafts((current) => ({
                              ...current,
                              [client.id]: { ...draft, notes: event.target.value },
                            }))}
                          />
                          <div className="space-y-2">
                            <input
                              className={inputCls}
                              type="number"
                              placeholder="Долг клиента"
                              value={draft.debtBalance}
                              onChange={(event) => setClientCardDrafts((current) => ({
                                ...current,
                                [client.id]: { ...draft, debtBalance: event.target.value },
                              }))}
                            />
                            <textarea
                              className={`${inputCls} h-20 resize-none`}
                              placeholder="Особое примечание (всегда видно)"
                              value={draft.adminNote}
                              onChange={(event) => setClientCardDrafts((current) => ({
                                ...current,
                                [client.id]: { ...draft, adminNote: event.target.value },
                              }))}
                            />
                            <button
                              onClick={() => { void handleSaveClientCard(client.id); }}
                              disabled={savingClientId === client.id}
                              className="w-full py-3 rounded-2xl text-white font-semibold disabled:opacity-60"
                              style={{ background: primary }}
                            >
                              {savingClientId === client.id ? 'Сохраняем...' : 'Сохранить карточку'}
                            </button>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
              <h3 className={`text-xs font-medium ${sub} mb-3`}>РАСХОДЫ</h3>
              {weeklyExpenses.map(e => (
                <div key={e.id} className={`${glass} rounded-xl p-3 mb-2 flex justify-between`}>
                  <div>
                    <div className="text-sm font-medium">{e.title}</div>
                    <div className={`text-xs ${sub}`}>{e.category} · {e.date}</div>
                  </div>
                  <div className="font-semibold text-sm" style={{ color: '#FF6B6B' }}>-{e.amount.toLocaleString('ru')} ₽</div>
                </div>
              ))}
              </motion.div>
            );
          })()
        )}

          {/* ── SETTINGS: MONEY FLOW (движение денег) ── */}
          {!isAccountant && page === 'settings' && settingsSection === 'money-flow' && !selectedHistoryBookingId && (
            <motion.div key="settings-money-flow" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-1">Движение денег</h2>
              <p className={`text-xs ${sub} mb-4`}>Каждый рубль: как пришёл, куда распределился и кому сколько выплатили.</p>

              {/* Период */}
              <div className="flex gap-1.5 mb-3 overflow-x-auto pb-1">
                {[{ id: 'day', label: 'День' }, { id: 'week', label: 'Неделя' }, { id: 'month', label: 'Месяц' }, { id: 'year', label: 'Год' }, { id: 'all', label: 'Всё' }, { id: 'custom', label: 'Свои' }].map(option => (
                  <button key={option.id} onClick={() => setMoneyFlowPeriod(option.id as typeof moneyFlowPeriod)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap ${moneyFlowPeriod === option.id ? 'text-white' : glass}`}
                    style={moneyFlowPeriod === option.id ? { background: primary } : undefined}>
                    {option.label}
                  </button>
                ))}
              </div>
              {moneyFlowPeriod === 'custom' && (
                <div className="flex gap-2 mb-3">
                  <input type="date" value={moneyFlowDateFrom} onChange={e => setMoneyFlowDateFrom(e.target.value)} className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  <input type="date" value={moneyFlowDateTo} onChange={e => setMoneyFlowDateTo(e.target.value)} className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                </div>
              )}

              {moneyFlowLoading && !moneyFlowData ? (
                <div className={`${glass} rounded-2xl p-8 text-center`}>
                  <RefreshCw size={20} className={`mx-auto mb-2 animate-spin ${sub}`} />
                  <div className={`text-sm ${sub}`}>Загрузка…</div>
                </div>
              ) : !moneyFlowData ? (
                <div className={`${glass} rounded-2xl p-8 text-center text-sm ${sub}`}>Нет данных за период</div>
              ) : (() => {
                const s = moneyFlowData.summary;
                const kindColor: Record<string, string> = { in: '#10B981', out: '#EF4444', allocation: '#8B5CF6', move: '#94A3B8' };
                const typeMeta: Record<string, { color: string; label: string }> = {
                  booking_payment: { color: '#10B981', label: 'Выручка' },
                  booking_deposit_payment: { color: '#0EA5E9', label: 'Оплата с депозита' },
                  booking_unpaid: { color: '#F59E0B', label: 'Не оплачено' },
                  income: { color: '#22C55E', label: 'Доход' },
                  deposit_topup: { color: '#0EA5E9', label: 'Пополнение депозита' },
                  deposit_adjust: { color: '#0EA5E9', label: 'Корректировка депозита' },
                  expense: { color: '#EF4444', label: 'Расход' },
                  payout_worker: { color: '#F59E0B', label: 'Выплата мастеру' },
                  payout_owner: { color: '#8B5CF6', label: 'Выплата владельцу' },
                  advance: { color: '#F97316', label: 'Аванс' },
                  salary_bonus: { color: '#22C55E', label: 'Премия' },
                  piggy_purchase_compensation: { color: '#22C55E', label: 'Долг копилки' },
                  salary_deduction: { color: '#EF4444', label: 'Списание' },
                  salary_fine: { color: '#EF4444', label: 'Штраф' },
                  salary_adjustment: { color: '#64748B', label: 'Корректировка зарплаты' },
                  piggy_withdrawal: { color: '#94A3B8', label: 'Снятие из копилки' },
                  piggy_adjust: { color: '#94A3B8', label: 'Корректировка копилки' },
                  piggy_manual_deposit: { color: '#94A3B8', label: 'Внесение в копилку' },
                  piggy_repayment: { color: '#94A3B8', label: 'Возврат в копилку' },
                  piggy_debt_repayment: { color: '#94A3B8', label: 'Возврат долга копилки' },
                  piggy_deposit_return: { color: '#94A3B8', label: 'Возврат моек в копилку' },
                };
                const fmt = (n: number) => `${n < 0 ? '-' : ''}${Math.abs(n).toLocaleString('ru-RU')} ₽`;
                const flowIcon = (entry: MoneyFlowEntry) => {
                  if (entry.type.startsWith('piggy_')) return PiggyBank;
                  if (entry.type === 'payout_owner') return Crown;
                  if (entry.kind === 'in') return TrendingUp;
                  if (entry.kind === 'out') return TrendingDown;
                  if (entry.kind === 'allocation') return Split;
                  return ArrowLeftRight;
                };
                const workersPeople = moneyFlowData.people.filter(p => p.role === 'worker');
                const ownersPeople = moneyFlowData.people.filter(p => p.role === 'owner');
                const filtered = moneyFlowData.entries.filter(e => moneyFlowFilter === 'all' || e.kind === moneyFlowFilter);
                // группировка по дням
                const dayGroups: Array<{ date: string; items: MoneyFlowEntry[]; cashIn: number; cashOut: number }> = [];
                for (const e of filtered) {
                  let g = dayGroups.find(x => x.date === e.date);
                  if (!g) { g = { date: e.date, items: [], cashIn: 0, cashOut: 0 }; dayGroups.push(g); }
                  g.items.push(e);
                  if (e.kind === 'in') g.cashIn += e.amount;
                  if (e.kind === 'out') g.cashOut += e.amount;
                }
                return (
                  <>
                    {/* Сводка */}
                    <div className={`${glass} rounded-2xl p-4 mb-3`}>
                      <div className="flex items-center justify-between mb-3">
                        <span className={`text-xs font-medium ${sub} flex items-center gap-1.5`}>КАССА ЗА ПЕРИОД
                          <EditAmountPencil primary={primary} size={11} title="Касса считается автоматически — скорректировать через доход/расход" onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                        </span>
                        <span className="text-xs font-semibold" style={{ color: s.cashBalance >= 0 ? '#10B981' : '#EF4444' }}>{fmt(s.cashBalance)}</span>
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        <button onClick={() => setMoneyFlowFilter('in')} className="rounded-xl p-3 text-left" style={{ background: `${kindColor.in}14` }}>
                          <div className={`text-[11px] ${sub} mb-1 flex items-center gap-1.5`}>Пришло
                            <span onClick={(e) => { e.stopPropagation(); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }}>
                              <EditAmountPencil primary={primary} size={10} title="Изменить сумму — добавить доход" onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                            </span>
                          </div>
                          <div className="font-semibold text-base" style={{ color: kindColor.in }}>+{s.totalIn.toLocaleString('ru-RU')} ₽</div>
                        </button>
                        <button onClick={() => setMoneyFlowFilter('out')} className="rounded-xl p-3 text-left" style={{ background: `${kindColor.out}14` }}>
                          <div className={`text-[11px] ${sub} mb-1 flex items-center gap-1.5`}>Вышло
                            <span onClick={(e) => { e.stopPropagation(); setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }}>
                              <EditAmountPencil primary={primary} size={10} title="Изменить сумму — добавить расход" onClick={() => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }} />
                            </span>
                          </div>
                          <div className="font-semibold text-base" style={{ color: kindColor.out }}>-{s.totalOut.toLocaleString('ru-RU')} ₽</div>
                        </button>
                      </div>
                      <div className="mt-3 space-y-1.5">
                        {[
                          { label: 'Выручка по записям', v: s.bookingRevenue, hint: `${s.bookingCount} зап.` },
                          { label: 'Прочие доходы', v: s.otherIncome },
                          { label: 'Пополнения депозитов (предоплата)', v: s.depositTopups },
                          { label: 'Выплаты мастерам', v: s.workerPayouts },
                          { label: 'Выплаты владельцам', v: s.ownerPayouts },
                          { label: 'Авансы', v: s.advances },
                          { label: 'Расходы', v: s.expensesTotal },
                        ].filter(r => r.v !== 0 || r.label.startsWith('Выручка')).map(r => (
                          <div key={r.label} className="flex justify-between text-xs">
                            <span className={sub}>{r.label}{r.hint ? ` · ${r.hint}` : ''}</span>
                            <span className="font-medium tabular-nums">{fmt(r.v)}</span>
                          </div>
                        ))}
                      </div>
                      <div className="mt-3 pt-3 border-t" style={{ borderColor: 'rgba(148,163,184,0.15)' }}>
                        <div className={`text-xs font-medium ${sub} mb-1.5`}>РАСПРЕДЕЛЕНО ПО ЗАПИСЯМ</div>
                        <div className="space-y-1.5">
                          {[
                            { label: 'Мастерам начислено', v: s.allocatedWorkers, c: '#F59E0B' },
                            { label: 'В копилку', v: s.allocatedPiggy, c: '#F59E0B' },
                            { label: 'Владельцам', v: s.allocatedOwners, c: '#8B5CF6' },
                            { label: 'Материалы', v: s.allocatedMaterials, c: '#EF4444' },
                            { label: 'Аутсорс', v: s.allocatedOutsource, c: '#0EA5E9' },
                          ].filter(r => r.v !== 0).map(r => (
                            <div key={r.label} className="flex justify-between text-xs">
                              <span className={sub}>{r.label}</span>
                              <span className="font-medium tabular-nums" style={{ color: r.c }}>{fmt(r.v)}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </div>

                    {/* Люди: кому сколько выплатили */}
                    {(workersPeople.length > 0 || ownersPeople.length > 0) && (
                      <div className={`${glass} rounded-2xl p-4 mb-3`}>
                        <div className={`text-xs font-medium ${sub} mb-3`}>КОМУ СКОЛЬКО ВЫПЛАТИЛИ</div>
                        <div className="space-y-2">
                          {workersPeople.map(p => (
                            <div key={p.personId} className="flex items-center gap-3">
                              <div className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0" style={{ background: '#F59E0B18' }}>
                                <Users size={14} strokeWidth={1.75} style={{ color: '#F59E0B' }} />
                              </div>
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{p.personName}</div>
                                <div className={`text-[11px] ${sub}`}>Начислено {p.accrued.toLocaleString('ru-RU')} · Выплачено {p.paid.toLocaleString('ru-RU')}</div>
                              </div>
                              <div className="text-right shrink-0">
                                <div className={`text-sm font-semibold tabular-nums`} style={{ color: p.balance > 0 ? '#10B981' : p.balance < 0 ? '#EF4444' : '#94A3B8' }}>
                                  {p.balance > 0 ? '+' : ''}{p.balance.toLocaleString('ru-RU')} ₽
                                </div>
                                {p.balance > 0 && <div className={`text-[11px] ${sub}`}>к выплате</div>}
                              </div>
                            </div>
                          ))}
                          {ownersPeople.map(p => (
                            <div key={p.personId} className="flex items-center gap-3">
                              <div className="w-8 h-8 rounded-lg flex items-center justify-center shrink-0" style={{ background: '#8B5CF618' }}>
                                <Crown size={14} strokeWidth={1.75} style={{ color: '#8B5CF6' }} />
                              </div>
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{p.personName}</div>
                                <div className={`text-[11px] ${sub}`}>Доля прибыли {p.accrued.toLocaleString('ru-RU')} · Выплачено {p.paid.toLocaleString('ru-RU')}</div>
                              </div>
                              <div className="text-right shrink-0">
                                <div className={`text-sm font-semibold tabular-nums`} style={{ color: p.balance > 0 ? '#8B5CF6' : '#94A3B8' }}>
                                  {p.balance.toLocaleString('ru-RU')} ₽
                                </div>
                                {p.balance > 0 && <div className={`text-[11px] ${sub}`}>к выплате</div>}
                              </div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Фильтр типов */}
                    <div className="flex gap-1.5 mb-3 overflow-x-auto pb-1">
                      {[{ id: 'all', label: 'Все' }, { id: 'in', label: 'Приход' }, { id: 'allocation', label: 'Распределение' }, { id: 'out', label: 'Выплаты' }].map(option => (
                        <button key={option.id} onClick={() => setMoneyFlowFilter(option.id as typeof moneyFlowFilter)}
                          className={`px-3 py-1.5 rounded-xl text-xs font-semibold whitespace-nowrap ${moneyFlowFilter === option.id ? 'text-white' : glass}`}
                          style={moneyFlowFilter === option.id ? { background: primary } : undefined}>
                          {option.label}
                        </button>
                      ))}
                    </div>

                    {/* Журнал по дням */}
                    {dayGroups.length === 0 ? (
                      <div className={`${glass} rounded-2xl p-8 text-center text-sm ${sub}`}>Операций не найдено</div>
                    ) : dayGroups.map(group => (
                      <div key={group.date} className="mb-4">
                        <div className="flex justify-between items-baseline mb-2 px-1">
                          <span className={`text-xs font-semibold ${sub}`}>{group.date}</span>
                          <span className="text-[11px] tabular-nums">
                            {group.cashIn > 0 && <span style={{ color: kindColor.in }}>+{group.cashIn.toLocaleString('ru-RU')}</span>}
                            {group.cashIn > 0 && group.cashOut > 0 && <span className={sub}> · </span>}
                            {group.cashOut > 0 && <span style={{ color: kindColor.out }}>-{group.cashOut.toLocaleString('ru-RU')}</span>}
                          </span>
                        </div>
                        {group.items.map(entry => {
                          const meta = typeMeta[entry.type] ?? { color: kindColor[entry.kind] ?? '#94A3B8', label: entry.type };
                          const expanded = expandedFlowIds.has(entry.id);
                          const d = entry.distribution;
                          const isPiggyAdjustment = entry.type === 'piggy_adjust';
                          const expandable = Boolean(d) || isPiggyAdjustment;
                          const adjustment = entry.piggyAdjustmentAmount;
                          const adjustmentLabel = adjustment == null ? null : adjustment > 0 ? 'Увеличение остатка' : adjustment < 0 ? 'Уменьшение остатка' : 'Без изменения остатка';
                          const amountLabel = isPiggyAdjustment && adjustment != null
                            ? `${adjustment > 0 ? '+' : ''}${fmt(adjustment)}`
                            : `${entry.kind === 'in' ? '+' : entry.kind === 'out' ? '-' : ''}${entry.amount.toLocaleString('ru-RU')} ₽`;
                          const counterparty = isPiggyAdjustment && entry.counterparty ? piggyBankLabel(entry.counterparty) : entry.counterparty;
                          const distSum = d ? d.materialsCost + d.masterTotal + d.piggyDeposit + d.ownersTotal + d.outsourceTotal : 0;
                          return (
                            <div key={entry.id} className={`${glass} rounded-xl mb-1.5 overflow-hidden`}>
                              <button type="button" onClick={expandable ? () => toggleFlowExpanded(entry.id) : undefined}
                                aria-expanded={expandable ? expanded : undefined}
                                className={`w-full p-3 flex items-center gap-3 text-left ${expandable ? 'cursor-pointer hover:bg-slate-500/10 focus-visible:outline focus-visible:outline-2 focus-visible:-outline-offset-2' : 'cursor-default'}`}>
                                <div className="w-9 h-9 rounded-lg flex items-center justify-center shrink-0" style={{ background: `${meta.color}18` }}>
                                  {React.createElement(flowIcon(entry), { size: 16, strokeWidth: 1.75, style: { color: meta.color } })}
                                </div>
                                <div className="flex-1 min-w-0">
                                  <div className="text-sm font-medium truncate">{entry.title}</div>
                                  <div className={`text-[11px] ${sub} truncate`}>
                                    {isPiggyAdjustment ? counterparty : <>{meta.label}{entry.methodLabel ? ` · ${entry.methodLabel}` : ''}{counterparty ? ` · ${counterparty}` : ''}</>}
                                  </div>
                                  {d && <div className={`text-[11px] mt-0.5 ${expanded ? '' : sub}`} style={{ color: expanded ? primary : undefined }}>{expanded ? '▲ Скрыть цепочку' : '▼ Показать цепочку распределения'}</div>}
                                </div>
                                <div className="text-right shrink-0">
                                  <div className="flex items-center justify-end gap-1 text-sm font-semibold tabular-nums" style={{ color: isPiggyAdjustment ? undefined : meta.color }}>
                                    {amountLabel}
                                    {isPiggyAdjustment && (expanded ? <ChevronUp size={14} aria-hidden="true" /> : <ChevronDown size={14} aria-hidden="true" />)}
                                  </div>
                                  {entry.time && <div className={`text-[11px] ${sub}`}>{entry.time}</div>}
                                </div>
                              </button>
                              {expanded && isPiggyAdjustment && (
                                <dl className="grid grid-cols-[auto_minmax(0,1fr)] gap-x-3 gap-y-1.5 border-t border-slate-400/15 px-3 py-3 text-xs">
                                  <dt className={sub}>Дата операции</dt>
                                  <dd>{entry.date}</dd>
                                  {counterparty && <><dt className={sub}>Копилка</dt><dd className="break-words">{counterparty}</dd></>}
                                  {adjustmentLabel && <><dt className={sub}>Изменение</dt><dd>{adjustmentLabel}</dd></>}
                                  <dt className={sub}>Причина</dt>
                                  <dd className="whitespace-pre-wrap break-words">{entry.note.trim() || 'Не указана'}</dd>
                                </dl>
                              )}
                              {expanded && d && (
                                <div className="px-3 pb-3 pt-1 border-t" style={{ borderColor: 'rgba(148,163,184,0.12)' }}>
                                  <div className="space-y-1.5 mt-2">
                                    {[
                                      { label: 'Материалы', v: d.materialsCost, c: '#EF4444', key: 'materials' },
                                      ...d.workers.map((w, i) => ({ label: `Мастер: ${w.workerName}`, v: w.earned, c: '#F59E0B', key: `w${i}` })),
                                      { label: 'Аутсорс', v: d.outsourceTotal, c: '#0EA5E9', key: 'outsource' },
                                      { label: 'Копилка', v: d.piggyDeposit, c: '#F59E0B', key: 'piggy' },
                                      ...d.owners.map((o, i) => ({ label: `Владелец: ${o.ownerName}${o.status === 'paid' ? ' ✓ выплачено' : ''}`, v: o.amount, c: '#8B5CF6', key: `o${i}` })),
                                    ].filter(r => r.v !== 0).map(r => (
                                      <div key={r.key} className="flex justify-between text-xs">
                                        <span className={sub}>{r.label}</span>
                                        <span className="font-medium tabular-nums" style={{ color: r.c }}>{fmt(r.v)}</span>
                                      </div>
                                    ))}
                                  </div>
                                  {distSum > 0 && (
                                    <div className="mt-2 pt-2 text-[11px] flex justify-between" style={{ borderTop: '1px solid rgba(148,163,184,0.12)' }}>
                                      <span className={sub}>Итого распределено из {entry.amount.toLocaleString('ru-RU')} ₽</span>
                                      <span className="font-semibold tabular-nums">{fmt(distSum)}</span>
                                    </div>
                                  )}
                                  {entry.bookingId && (
                                    <button onClick={() => openHistoryBooking(entry.bookingId!)} className="mt-2 w-full py-2 rounded-lg text-xs font-semibold flex items-center justify-center gap-1.5" style={{ background: `${primary}18`, color: primary }}>
                                      <Split size={13} /> Открыть полную расчётку
                                    </button>
                                  )}
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    ))}
                  </>
                );
              })()}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS MAIN в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && !settingsSection && (
            <motion.div key="settings-main" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <h2 className="font-semibold mb-4">Настройки</h2>
              {[
                { id: 'company', icon: Building2, label: 'Профиль компании', desc: company.name?.trim() || 'Название не задано', color: primary },
                { id: 'schedule', icon: Clock, label: 'Расписание работы', desc: scheduleState.filter(d => d.active).map(d => `${d.day} ${d.open}-${d.close}`).join(' · ') || 'График не задан', color: '#F59E0B' },
                { id: 'boxes', icon: Box, label: 'Управление боксами', desc: `${boxes.filter(b => b.active).length} активных бокса`, color: '#F59E0B' },
                { id: 'services', icon: Sliders, label: 'Услуги и цены', desc: `${services.filter(s => s.active).length} активных услуг`, color: '#312E81' },
                { id: 'employees', icon: Users, label: 'Сотрудники', desc: `${employeeSettings.filter(e => e.active).length} мастера`, color: accent },
                { id: 'shift', icon: Clock, label: 'Открытие смены', desc: 'Открыть смену для мастеров', color: accent },
                { id: 'clients', icon: Phone, label: 'Клиенты', desc: `${clients.length} карточек клиентов`, color: '#0EA5E9' },
                { id: 'finance', icon: BarChart3, label: 'Финансы', desc: 'Отчёт по мойке и детейлингу', color: '#22C55E' },
                { id: 'deposit', icon: Wallet, label: 'Депозит', desc: 'Абонентские клиенты, мойки в долг', color: '#F59E0B' },
                { id: 'wallet', icon: Wallet, label: 'Кошелёк', desc: 'Доходы и расходы за неделю', color: '#0EA5E9' },
                { id: 'outsourcers', icon: Users, label: 'Аутсорсеры', desc: 'Кому и сколько отдали, что осталось нам', color: '#0EA5E9' },
                { id: 'money-flow', icon: ArrowLeftRight, label: 'Движение денег', desc: 'Все приходы, распределения и выплаты', color: '#8B5CF6' },
                { id: 'bookings-history', icon: History, label: 'История записей', desc: 'Распределение денег по записям', color: '#6366F1' },
                { id: 'archive', icon: Archive, label: 'Архив', desc: 'Главная библиотека: все записи и расчёты', color: '#10B981' },
                { id: 'cleanup', icon: Trash2, label: 'Очистка данных', desc: 'Выборочное удаление за период и корзина', color: '#EF4444' },
                { id: 'notifications', icon: Bell, label: 'Уведомления', desc: [notifSettings.telegramBot && 'Telegram', notifSettings.emailReports && 'Email', notifSettings.smsReminders && 'SMS'].filter(Boolean).join(', ') || 'Все каналы выключены', color: '#EC4899' },
                { id: 'integrations', icon: Globe, label: 'Интеграции', desc: `${Object.values(integrations).filter(Boolean).length} подключено`, color: '#06B6D4' },
                { id: 'content', icon: FileText, label: 'Контент сайта', desc: 'Главный экран, о студии, портфолио', color: '#0EA5E9' },
                { id: 'reports', icon: FileText, label: 'Отчёты', desc: 'Сводные отчёты по мойке и детейлингу', color: '#F59E0B' },
                { id: 'security', icon: Shield, label: 'Безопасность', desc: twoFactor ? '2FA включена' : '2FA выключена', color: '#EF4444' },
              ].map(item => (
                <motion.button key={item.id} whileTap={{ scale: 0.98 }}
                  onClick={() => {
                    if (item.id === 'reports') { setPage('reports'); setSettingsSection(null); }
                    else if (item.id === 'outsourcers') { setOutsourcersBackPage('settings'); setPage('outsourcers'); setSettingsSection(null); }
                    else { setSettingsSection(item.id as SettingsSection); }
                  }}
                  className={`${glass} rounded-2xl p-4 w-full text-left mb-2 flex items-center gap-3`}>
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0" style={{ background: `${item.color}18` }}>
                    <item.icon size={18} strokeWidth={1.75} style={{ color: item.color }} />
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-medium">{item.label}</div>
                    <div className={`text-xs ${sub}`}>{item.desc}</div>
                  </div>
                  <ChevronRight size={16} strokeWidth={1.75} className={sub} />
                </motion.button>
              ))}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: SHIFT OPENING в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'shift' && (
            <motion.div key="settings-shift" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-1">Открытие смены</h2>
              <p className={`text-xs ${sub} mb-4`}>Отметь мастеров, которые вышли на смену. Смена сразу открыта и попадает в посещаемость  -  подтверждение не требуется.</p>

              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="font-medium mb-3">Мастера на смене</div>
                <div className="space-y-2">
                  {workers.filter((worker) => worker.role === 'worker' && worker.active).map((worker) => {
                    const checked = shiftOpenMasterIds.includes(worker.id);
                    return (
                      <button
                        key={worker.id}
                        type="button"
                        onClick={() => setShiftOpenMasterIds((current) => (checked ? current.filter((id) => id !== worker.id) : [...current, worker.id]))}
                        className={`${glass} w-full rounded-2xl p-3 text-left transition-all ${checked ? 'ring-2' : ''}`}
                        style={checked ? { outline: `2px solid ${primary}`, outlineOffset: '-2px' } : undefined}
                      >
                        <div className="flex items-center justify-between gap-3">
                          <div>
                            <div className="text-sm font-medium">{worker.name}</div>
                            <div className={`text-xs ${sub}`}>{worker.experience || 'Мастер'}</div>
                          </div>
                          <div
                            className="h-6 min-w-6 rounded-full px-2 flex items-center justify-center text-[11px] font-semibold text-white"
                            style={{ background: checked ? primary : '#9CA3AF' }}
                          >
                            {checked ? 'Есть' : 'Нет'}
                          </div>
                        </div>
                      </button>
                    );
                  })}
                </div>
                <div className={`mt-3 text-xs ${sub}`}>
                  Отметь только тех мастеров, которые реально вышли в смену.
                </div>
              </div>

              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="font-medium mb-3">Комментарий к смене</div>
                <textarea
                  className={`${inputCls} min-h-[88px] resize-none`}
                  placeholder="Комментарий (необязательно)"
                  value={shiftOpenNote}
                  onChange={(event) => setShiftOpenNote(event.target.value)}
                />
                {shiftOpenError && <div className="mt-3 text-xs text-red-500">{shiftOpenError}</div>}
                {shiftOpenSuccess && <div className="mt-3 text-xs" style={{ color: accent }}>Смена открыта для отмеченных мастеров</div>}
                <button onClick={() => { void handleOpenShiftForMasters(); }} disabled={shiftOpenSubmitting} className="mt-3 w-full py-3 rounded-2xl text-white font-semibold disabled:opacity-60" style={{ background: primary }}>
                  {shiftOpenSubmitting ? 'Открываем смену...' : 'Открыть смену'}
                </button>
              </div>

              {/* Мастера сегодня: услуги и выход */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="flex items-center justify-between gap-3 mb-1">
                  <div className="font-medium">Мастера сегодня</div>
                  <span className={`text-xs font-medium ${sub}`}>
                    Вышли: {mastersCameOutToday} из {activeMasters.length}
                  </span>
                </div>
                <div className={`text-xs ${sub} mb-3`}>
                  Услуги на {todayLabel} · выход  -  по открытым сменам и отметкам в осмотрах
                </div>
                <div className="mb-3">
                  <BookingSearchField value={shiftBookingQuery} onChange={setShiftBookingQuery} />
                </div>
                {activeMasters.length === 0 ? (
                  <div className={`text-sm ${sub}`}>Нет активных мастеров.</div>
                ) : (
                  <div className="space-y-3">
                    {activeMasters.map((master) => {
                      const cameOutAt = masterCameOutTodayAt(master.id);
                      const masterBookings = todayBookings.filter((booking) =>
                        booking.workers.some((w) => w.workerId === master.id)
                      );
                      const visibleMasterBookings = searchBookings(masterBookings, shiftBookingQuery);
                      const masterTotal = masterBookings.reduce((sum, booking) => sum + booking.price, 0);
                      return (
                        <div key={master.id} className={`${glass} rounded-2xl p-3`}>
                          <div className="flex items-center justify-between gap-3 mb-2">
                            <div className="text-sm font-medium">{master.name}</div>
                            {cameOutAt ? (
                              <span className="text-[11px] px-2.5 py-1 rounded-full font-medium bg-green-500/15 text-green-600 whitespace-nowrap">
                                Вышел в {cameOutAt}
                              </span>
                            ) : (
                              <span className="text-[11px] px-2.5 py-1 rounded-full font-medium bg-black/10 dark:bg-white/10 text-gray-500 whitespace-nowrap">
                                Не вышел
                              </span>
                            )}
                          </div>
                          {masterBookings.length === 0 ? (
                            <div className={`text-xs ${sub}`}>Нет записей на сегодня</div>
                          ) : (
                            <>
                              <div className="space-y-1.5">
                                {visibleMasterBookings.length === 0 && <p className={`text-xs ${sub}`}>По этому запросу записей нет</p>}
                                {visibleMasterBookings.map((booking) => (
                                  <div key={booking.id} className="flex items-start justify-between gap-2 text-xs">
                                    <div className="min-w-0">
                                      <span className="font-medium">{booking.time}</span>
                                      <span className={sub}> · {booking.clientName}</span>
                                      <div className={`${sub} truncate`}>{booking.service}</div>
                                    </div>
                                    <span className="font-semibold whitespace-nowrap">{booking.price.toLocaleString('ru')} ₽</span>
                                  </div>
                                ))}
                              </div>
                              <div className="flex items-center justify-between text-xs pt-1.5 mt-1.5 border-t border-black/5 dark:border-white/10">
                                <span className={sub}>Итого</span>
                                <span className="font-semibold">{masterTotal.toLocaleString('ru')} ₽</span>
                              </div>
                            </>
                          )}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>

              <div className="space-y-3">
                <div className="font-medium">Последние открытия</div>
                {adminShiftInspections.length === 0 ? (
                  <div className={`text-sm ${sub}`}>Смены ещё не открывались.</div>
                ) : (
                  adminShiftInspections.slice(0, 10).map((inspection) => (
                    <div key={inspection.id} className={`${glass} rounded-2xl p-4`}>
                      <div className="flex items-start justify-between gap-3 mb-2">
                        <div>
                          <div className="font-medium">{inspection.adminName}</div>
                          <div className={`text-xs ${sub}`}>{inspection.createdAt.toLocaleString('ru-RU', { day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit' })}</div>
                        </div>
                        <div className={`px-2.5 py-1 rounded-full text-xs font-medium ${inspection.status === 'pending' ? 'bg-amber-500/15 text-amber-600' : inspection.status === 'approved' ? 'bg-green-500/15 text-green-600' : 'bg-red-500/15 text-red-500'}`}>
                          {inspection.status === 'pending' ? 'На подтверждении' : inspection.status === 'approved' ? 'Подтверждено' : 'Отказано'}
                        </div>
                      </div>
                      <div className={`text-xs ${sub}`}>
                        Мастера: {inspection.masters.filter((item) => item.checked).map((item) => item.workerName).join(', ') || 'Не выбраны'}
                      </div>
                      {inspection.note && <div className={`text-xs ${sub} mt-1`}>{inspection.note}</div>}
                      {inspection.issueNote && <div className="mt-2 text-xs text-red-500">Проблема: {inspection.issueNote}</div>}
                    </div>
                  ))
                )}
              </div>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: BOOKINGS HISTORY в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'bookings-history' && !selectedHistoryBookingId && (
            <motion.div key="s-bookings-history" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">История записей</h2>

              <div className="flex flex-wrap gap-2 mb-3">
                {[
                  { id: 'day', label: 'День' },
                  { id: 'week', label: 'Неделя' },
                  { id: 'month', label: 'Месяц' },
                  { id: 'all', label: 'Всё' },
                  { id: 'custom', label: 'Свои' },
                ].map(option => (
                  <button key={option.id}
                    onClick={() => setHistoryPeriod(option.id as typeof historyPeriod)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-colors ${historyPeriod === option.id ? 'text-white' : `${glass} ${sub}`}`}
                    style={historyPeriod === option.id ? { background: primary } : undefined}>
                    {option.label}
                  </button>
                ))}
              </div>

              {historyPeriod === 'custom' && (
                <div className="flex gap-2 mb-3">
                  <input type="date" value={historyDateFrom}
                    onChange={e => setHistoryDateFrom(e.target.value)}
                    className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  <input type="date" value={historyDateTo}
                    onChange={e => setHistoryDateTo(e.target.value)}
                    className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                </div>
              )}

              <div className="flex flex-wrap gap-2 mb-3">
                {[
                  { id: '', label: 'Все' },
                  { id: 'completed', label: 'Завершено' },
                  { id: 'in_progress', label: 'В работе' },
                  { id: 'cancelled', label: 'Отменено' },
                  { id: 'no_show', label: 'Не приехал' },
                ].map(option => (
                  <button key={option.id || 'all'}
                    onClick={() => setHistoryStatusFilter(option.id)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-colors ${historyStatusFilter === option.id ? 'text-white' : `${glass} ${sub}`}`}
                    style={historyStatusFilter === option.id ? { background: '#6366F1' } : undefined}>
                    {option.label}
                  </button>
                ))}
              </div>

              <div className="mb-4">
                <BookingSearchField value={historyQuery} onChange={setHistoryQuery} />
              </div>

              {historyTotals && (historyTotals.workers.length > 0 || historyTotals.owners.length > 0 || historyTotals.piggy.length > 0) && (
                <div className="grid gap-3 mb-4">
                  {historyTotals.workers.length > 0 && (
                    <div className={`${glass} rounded-2xl p-3`}>
                      <div className={`text-xs font-semibold ${sub} mb-1.5 uppercase tracking-wide`}>Мастера · итог за период</div>
                      {historyTotals.workers.map(w => (
                        <div key={w.workerId} className={`py-1.5 ${w !== historyTotals!.workers[0] ? 'border-t' : ''}`}
                          style={{ borderColor: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(15,23,42,0.06)' }}>
                          <div className="flex items-center justify-between text-sm">
                            <span className="font-semibold">{w.workerName}</span>
                            <span className="font-bold">{w.balance.toLocaleString('ru')} ₽</span>
                          </div>
                          <div className={`text-xs mt-0.5 space-y-0.5 ${sub}`}>
                            {w.accruedFromBookings > 0 && (
                              <div className="flex justify-between"><span>по записям ({w.bookingCount})</span><span className="font-medium">+{w.accruedFromBookings.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.baseSalary > 0 && (
                              <div className="flex justify-between"><span>оклад</span><span className="font-medium">+{w.baseSalary.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.shiftPayTotal > 0 && (
                              <div className="flex justify-between"><span>смены ({w.shiftCount})</span><span className="font-medium">+{w.shiftPayTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.bonusTotal > 0 && (
                              <div className="flex justify-between"><span>бонусы</span><span className="font-medium">+{w.bonusTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.adjustmentTotal !== 0 && (
                              <div className="flex justify-between"><span>поправки</span><span className="font-medium">{w.adjustmentTotal > 0 ? '+' : ''}{w.adjustmentTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.advanceTotal > 0 && (
                              <div className="flex justify-between"><span>авансы</span><span className="font-medium">-{w.advanceTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.deductionTotal > 0 && (
                              <div className="flex justify-between"><span>списания</span><span className="font-medium">-{w.deductionTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                            {(w.fineTotal || 0) > 0 && (
                              <div className="flex justify-between"><span>штрафы</span><span className="font-medium">-{(w.fineTotal || 0).toLocaleString('ru')} ₽</span></div>
                            )}
                            {w.payoutTotal > 0 && (
                              <div className="flex justify-between"><span>выплачено</span><span className="font-medium">-{w.payoutTotal.toLocaleString('ru')} ₽</span></div>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                  {historyTotals.piggy.length > 0 && (
                    <div className={`${glass} rounded-2xl p-3`}>
                      <div className={`text-xs font-semibold ${sub} mb-1.5 uppercase tracking-wide`}>Копилка · итог за период</div>
                      {historyTotals.piggy.map(p => (
                        <div key={p.resourceGroup} className="flex items-center justify-between py-1 text-sm">
                          <span className={sub}>{piggyBankLabel(p.resourceGroup)}</span>
                          <span className="font-bold">{p.amount.toLocaleString('ru')} ₽</span>
                        </div>
                      ))}
                    </div>
                  )}
                  {historyTotals.owners.length > 0 && (
                    <div className={`${glass} rounded-2xl p-3`}>
                      <div className={`text-xs font-semibold ${sub} mb-1.5 uppercase tracking-wide`}>Владельцы · итог за период</div>
                      {historyTotals.owners.map(o => (
                        <div key={o.ownerId} className="flex items-center justify-between py-1 text-sm">
                          <span className={sub}>{o.ownerName}</span>
                          <span className="font-bold">
                            {o.totalAccrued > 0 && <span>{o.totalAccrued.toLocaleString('ru')} ₽ к выплате</span>}
                            {o.totalPaid > 0 && <span>{o.totalAccrued > 0 ? ' · ' : ''}выплачено {o.totalPaid.toLocaleString('ru')} ₽</span>}
                            {o.totalAccrued === 0 && o.totalPaid === 0 && '0 ₽'}
                          </span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}

              {historyLoading ? (
                <div className={`text-center py-10 text-sm ${sub}`}>Загрузка...</div>
              ) : historyItems.length === 0 ? (
                <div className={`text-center py-10 text-sm ${sub}`}>Записей не найдено</div>
              ) : (
                (() => {
                  const grouped = historyItems.reduce<Record<string, BookingHistoryItem[]>>((acc, item) => {
                    (acc[item.date] = acc[item.date] || []).push(item);
                    return acc;
                  }, {});
                  return Object.entries(grouped).map(([date, items]) => (
                    <div key={date} className="mb-4">
                      <div className={`text-xs font-semibold ${sub} mb-2 uppercase tracking-wide`}>{date}</div>
                      {items.map(item => (
                        <motion.button key={item.id} whileTap={{ scale: 0.98 }}
                          onClick={() => openHistoryBooking(item.id)}
                          className={`${glass} rounded-2xl p-3.5 w-full text-left mb-2`}>
                          <div className="flex items-start gap-3">
                            <div className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0 text-white text-sm font-bold" style={{ background: '#6366F1' }}>
                              {item.time}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between gap-2">
                                <div className="text-sm font-semibold truncate">{item.service}</div>
                                <div className="text-sm font-bold shrink-0">{item.price.toLocaleString('ru')} ₽</div>
                              </div>
                              <div className={`text-xs ${sub} mt-0.5 truncate`}>
                                {item.clientName}{item.car ? ` · ${item.car}` : ''}{item.plate ? `, ${item.plate}` : ''}
                              </div>
                              <div className="flex items-center justify-between gap-2 mt-1.5">
                                <div className={`text-[11px] ${sub}`}>
                                  {item.box}{item.workers.length > 0 ? ` · ${item.workers.map(w => w.workerName).join(', ')}` : ''}
                                </div>
                                <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full ${ownerStatusBadge(item.status)}`}>
                                  {ownerStatusLabel(item.status)}
                                </span>
                              </div>
                            </div>
                            <ChevronRight size={15} strokeWidth={1.75} className={`mt-1 shrink-0 ${sub}`} />
                          </div>
                        </motion.button>
                      ))}
                    </div>
                  ));
                })()
              )}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: BOOKINGS HISTORY DETAIL в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && (settingsSection === 'bookings-history' || settingsSection === 'archive' || settingsSection === 'money-flow') && selectedHistoryBookingId && (
            <motion.div key="s-booking-split" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={closeHistoryBooking} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>

              {splitLoading || !splitDetail ? (
                <div className={`text-center py-10 text-sm ${sub}`}>Загрузка...</div>
              ) : (
                <>
                  <div className={`${glass} rounded-2xl p-4 mb-3`}>
                    <div className="flex items-center justify-between gap-2 mb-2">
                      <div className="text-base font-bold truncate">{splitDetail.clientName}</div>
                      <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(splitDetail.status)}`}>
                        {ownerStatusLabel(splitDetail.status)}
                      </span>
                    </div>
                    <div className="text-sm font-medium">{splitDetail.service}</div>
                    <div className={`text-xs ${sub} mt-1 space-y-0.5`}>
                      <div>{splitDetail.date} · {splitDetail.time} · {splitDetail.box}</div>
                      {splitDetail.clientPhone && <div>{splitDetail.clientPhone}</div>}
                      <div>Мастера: {splitDetail.workers.length > 0
                        ? splitDetail.workers.map(w => w.workerName).join(', ')
                        : 'не назначен'}</div>
                      <div className="flex items-center gap-2">
                        <span>Оплата: {splitDetail.paymentType === 'cash' ? 'наличные' : splitDetail.paymentType === 'card' ? 'карта' : 'счёт'}</span>
                        {splitDetail.paymentSettled && <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-green-500/15 text-green-600">Оплачена</span>}
                      </div>
                    </div>
                    <div className="flex items-center justify-between mt-3 pt-3 border-t border-white/10">
                      <div className={`text-xs ${sub}`}>Итоговая цена</div>
                      <div className="text-lg font-bold" style={{ color: primary }}>{splitDetail.price.toLocaleString('ru')} ₽</div>
                    </div>
                    <div className="mt-2 space-y-1">
                      <div className="flex justify-between text-xs">
                        <span className={sub}>{splitDetail.service}</span>
                        <span className="font-medium">{splitDetail.mainPrice.toLocaleString('ru')} ₽</span>
                      </div>
                      {(splitDetail.mainOutsourceAmount ?? 0) > 0 && (
                        <div className="flex justify-between text-xs">
                          <span className={sub}>Аутсорс{splitDetail.mainOutsourcerName ? ` · ${splitDetail.mainOutsourcerName}` : ''}</span>
                          <span className="font-medium text-red-500">- {(splitDetail.mainOutsourceAmount ?? 0).toLocaleString('ru')} ₽</span>
                        </div>
                      )}
                      {splitDetail.additionalServices.map(a => (
                        <div key={`${a.name}-${a.price}`} className="flex justify-between text-xs">
                          <span className={sub}>+ {a.name}{a.priceMode === 'subtract' ? ' (вычет)' : ''}{a.isOutsource ? ` (аутсорс: ${(a.outsourceAmount || 0).toLocaleString('ru')} ₽)` : ''}</span>
                          <span className="font-medium">{a.priceMode === 'subtract' ? '-' : ''}{a.price.toLocaleString('ru')} ₽</span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {!splitDetail.canEdit && (
                    <div className="rounded-2xl p-3 mb-3 text-xs font-medium bg-amber-500/10 text-amber-600">
                      Распределение можно редактировать только для завершённых записей.
                    </div>
                  )}

                  <div className={`${glass} rounded-2xl p-4 mb-3`}>
                    <h3 className="font-semibold text-sm mb-3">Распределение денег</h3>

                    <div className="mb-4 rounded-xl p-3 space-y-1.5" style={{ background: isDark ? 'rgba(255,255,255,0.04)' : 'rgba(0,0,0,0.03)' }}>
                      <div className="flex justify-between text-xs"><span className={sub}>Цена записи</span><span className="font-semibold">{splitDetail.price.toLocaleString('ru')} ₽</span></div>
                      <div className="flex justify-between text-xs"><span className={sub}>Основная услуга</span><span>{splitDetail.mainPrice.toLocaleString('ru')} ₽</span></div>
                      {(splitDetail.mainOutsourceAmount ?? 0) > 0 && <div className="flex justify-between text-xs"><span className={sub}>Аутсорс{splitDetail.mainOutsourcerName ? ` · ${splitDetail.mainOutsourcerName}` : ''}</span><span className="text-red-500">- {(splitDetail.mainOutsourceAmount ?? 0).toLocaleString('ru')} ₽</span></div>}
                      {splitDetail.additionalServices.map(a => (
                        <div key={`calc-${a.name}-${a.price}`} className="flex justify-between text-xs">
                          <span className={sub}>+ {a.name}{a.priceMode === 'subtract' ? ' (вычет)' : ''}{a.isOutsource ? ` (аутсорс: ${(a.outsourceAmount || 0).toLocaleString('ru')} ₽)` : ''}</span>
                          <span>{a.priceMode === 'subtract' ? '-' : ''}{a.price.toLocaleString('ru')} ₽</span>
                        </div>
                      ))}
                      <div className="flex justify-between text-xs"><span className={sub}>- Материалы</span><span>-{splitDetail.materialsCost.toLocaleString('ru')} ₽</span></div>
                      <div className="flex justify-between text-xs"><span className={sub}>Выручка (нетто)</span><span className="font-semibold">{splitDetail.net.toLocaleString('ru')} ₽</span></div>
                      {splitDetail.subtractTotal > 0 && (
                        <div className="flex justify-between text-xs"><span className={sub}>- Доп. услуги (вычет)</span><span>-{splitDetail.subtractTotal.toLocaleString('ru')} ₽</span></div>
                      )}
                      <div className="flex justify-between text-xs border-t border-white/10 pt-1"><span className={sub}>База расчёта</span><span className="font-semibold">{splitDetail.splitBase.toLocaleString('ru')} ₽</span></div>

                      <div className={`text-[10px] font-semibold uppercase tracking-wide pt-2 ${sub}`}>Кому и куда пошло</div>

                      {splitDetail.workers.map(w => {
                        const how = w.overrideEarned !== null && w.overrideEarned !== undefined
                          ? 'вручную'
                          : w.payType === 'fixed'
                            ? `фикс ${(w.fixedAmount ?? 0).toLocaleString('ru')} ₽`
                            : `${w.percent}% от базы`;
                        return (
                          <button key={`ledger-w-${w.linkId}`} onClick={() => gotoWorkerSalary(w.workerId)}
                            className="flex justify-between text-xs w-full text-left hover:opacity-80">
                            <span className={`${sub} truncate`} title={`Мастер: ${w.workerName}`}>· {w.workerName} ({how})</span>
                            <span className="font-medium shrink-0" style={{ color: '#6366F1' }}>{mainServicePay(splitDetail, w).toLocaleString('ru')} ₽</span>
                          </button>
                        );
                      })}

                      {splitDetail.asvcWorkers.map(w => (
                        <button key={`ledger-aw-${w.linkId}`} onClick={() => gotoWorkerSalary(w.workerId)}
                          className="flex justify-between text-xs w-full text-left hover:opacity-80">
                          <span className={`${sub} truncate`} title={`Мастер доп. услуги: ${w.workerName}  -  ${w.additionalServiceName}`}>
                            · {w.workerName}  -  «{w.additionalServiceName}»{w.payType === 'fixed' ? ` (фикс ${(w.fixedAmount ?? 0).toLocaleString('ru')} ₽)` : ` (${w.percent}%)`}
                          </span>
                          <span className="font-medium shrink-0" style={{ color: '#6366F1' }}>{w.earned.toLocaleString('ru')} ₽</span>
                        </button>
                      ))}

                      {(() => {
                        const asvcPiggyTotal = splitDetail.asvcPiggyDeposits.reduce((s, d) => s + (d.amount || 0), 0);
                        const mainPiggyDeposit = Math.max(0, splitDetail.piggyDeposit - asvcPiggyTotal);
                        const piggyHow = splitDetail.piggyPayType === 'rest'
                          ? ' (весь остаток)'
                          : splitDetail.piggyPayType === 'fixed'
                            ? ` (фикс ${(splitDetail.piggyPayValue ?? 0).toLocaleString('ru')} ₽)`
                            : splitDetail.piggyPayType === 'percent'
                              ? ` (${splitDetail.piggyPayValue ?? 0}% от базы)`
                              : splitDetail.piggyPayType === 'none'
                                ? ' (нет)'
                                : ' (24%)';
                        return (
                          <>
                            <button className="flex justify-between text-xs w-full text-left hover:opacity-80"
                              onClick={() => gotoPiggyBank()}>
                              <span className={`${sub} truncate`}>· в {piggyBankLabel(splitDetail.piggyTarget)}{piggyHow}</span>
                              <span className="font-medium shrink-0" style={{ color: '#F59E0B' }}>{mainPiggyDeposit.toLocaleString('ru')} ₽</span>
                            </button>
                            {splitDetail.asvcPiggyDeposits.map(d => (
                              <div key={`ledger-ap-${d.name}-${d.amount}`} className="flex justify-between text-xs">
                                <span className={`${sub} truncate`} title={`Остаток от «${d.name}» → в ${piggyBankLabel(d.resourceGroup)}`}>
                                   · «{d.name}»{' -> '}в {piggyBankLabel(d.resourceGroup)}
                                </span>
                                <span className="font-medium">{d.amount.toLocaleString('ru')} ₽</span>
                              </div>
                            ))}
                          </>
                        );
                      })()}

                      {splitDetail.ownerShares.map(o => (
                        <button key={`ledger-o-${o.shareId ?? o.ownerId}`} onClick={() => gotoOwnerSalary(o.ownerId)}
                          className="flex justify-between text-xs w-full text-left hover:opacity-80">
                          <span className={`${sub} truncate`}>
                            · {o.ownerName}{o.status === 'paid' ? ' (выплачено)' : ' (к выплате)'}
                          </span>
                          <span className="font-medium shrink-0" style={{ color: '#312E81' }}>{o.amount.toLocaleString('ru')} ₽</span>
                        </button>
                      ))}

                      {(() => {
                        const asvcMasterPayTotal = splitDetail.asvcMasterPayTotal || 0;
                        const asvcPiggyTotal = splitDetail.asvcPiggyDeposits.reduce((s, d) => s + (d.amount || 0), 0);
                        const totalDistributed = splitDetail.masterTotal + splitDetail.piggyDeposit + splitDetail.ownersTotal;
                        const expectedTotal = splitDetail.splitBase + asvcMasterPayTotal + asvcPiggyTotal + (splitDetail.asvcOwnerExtra ?? 0);
                        const diff = totalDistributed - expectedTotal;
                        const ok = Math.abs(diff) <= 1;
                        const undistributed = Math.max(0, expectedTotal - totalDistributed);
                        return (
                          <>
                            <div className="flex justify-between text-xs border-t border-white/10 pt-1">
                              <span className={sub}>Итого распределено</span>
                              <span className="font-semibold">{totalDistributed.toLocaleString('ru')} ₽</span>
                            </div>
                            <div className="flex justify-between text-xs">
                              <span className={sub}>Сверка (база + оплаты доп. услуг)</span>
                              <span className={ok ? 'font-medium text-green-600' : 'font-medium text-amber-500'}>
                                {ok ? '✓ сходится' : `разница ${diff.toLocaleString('ru')} ₽`}
                              </span>
                            </div>
                            {!ok && undistributed > 1 && (
                              <div className="flex justify-between text-xs">
                                <span className={sub}>Не распределено</span>
                                <span className="font-medium text-red-500">{undistributed.toLocaleString('ru')} ₽</span>
                              </div>
                            )}
                          </>
                        );
                      })()}
                    </div>

                    <div className="space-y-3">
                      <div className="flex items-center gap-2">
                        <div className="flex-1 min-w-0">
                          <div className="text-sm font-medium">Материалы</div>
                          <div className={`text-[11px] ${sub}`}>авто: {splitDetail.materialsCostAuto.toLocaleString('ru')} ₽</div>
                        </div>
                        <div className="w-28 shrink-0">
                          <input
                            type="number" inputMode="numeric" min={0}
                            disabled={!splitDetail.canEdit}
                            placeholder={String(splitDetail.materialsCostAuto)}
                            value={splitMaterialsDraft}
                            onChange={e => setSplitMaterialsDraft(e.target.value)}
                            className={`${inputCls} text-right rounded-xl text-sm`}
                          />
                        </div>
                      </div>

                      <div className={`h-px ${isDark ? 'bg-white/10' : 'bg-black/5'}`} />

                      {splitWorkersDraft.map(w => {
                        const auto = mainServicePay(splitDetail, w);
                        const hasOverride = w.overrideEarned !== null && w.overrideEarned !== undefined;
                        return (
                          <div key={w.linkId} className="flex items-center gap-2">
                            <div className="flex-1 min-w-0">
                              <div className="text-sm font-medium truncate">{w.workerName}</div>
                              <div className={`text-[11px] ${sub}`}>
                                {w.payType === 'fixed'
                                  ? `Фикс: ${(w.fixedAmount ?? 0).toLocaleString('ru')} ₽`
                                  : `${w.percent}%`}
                                {hasOverride ? ` · авто: ${auto.toLocaleString('ru')} ₽` : ''}
                              </div>
                            </div>
                            <div className="w-28 shrink-0">
                              <input
                                type="number" inputMode="numeric" min={0}
                                disabled={!splitDetail.canEdit}
                                placeholder={String(auto)}
                                value={w.overrideEarned !== null && w.overrideEarned !== undefined ? String(Math.round(w.overrideEarned)) : ''}
                                onChange={e => {
                                  const raw = e.target.value;
                                  const value = raw === '' ? null : Math.max(0, Number(raw) || 0);
                                  setSplitWorkersDraft(cur => cur.map(x => x.linkId === w.linkId ? { ...x, overrideEarned: value } : x));
                                }}
                                className={`${inputCls} text-right rounded-xl text-sm`}
                              />
                            </div>
                          </div>
                        );
                      })}

                      <div className={`h-px ${isDark ? 'bg-white/10' : 'bg-black/5'}`} />

                      <div className="flex items-center gap-2">
                        <div className="flex-1 min-w-0">
                          <div className="text-sm font-medium">Копилка</div>
                          <div className={`text-[11px] ${sub}`}>
                            в {piggyBankLabel(splitDetail.piggyTarget)} · авто: {splitDetail.piggyDepositAuto.toLocaleString('ru')} ₽
                          </div>
                        </div>
                        <div className="w-28 shrink-0">
                          <input
                            type="number" inputMode="numeric" min={0}
                            disabled={!splitDetail.canEdit}
                            placeholder={String(splitDetail.piggyDepositAuto)}
                            value={splitPiggyDraft}
                            onChange={e => setSplitPiggyDraft(e.target.value)}
                            className={`${inputCls} text-right rounded-xl text-sm`}
                          />
                        </div>
                      </div>

                      <div className={`h-px ${isDark ? 'bg-white/10' : 'bg-black/5'}`} />

                      {splitOwnersDraft.map(o => {
                        const auto = splitDetail.ownerByOwnerAuto[o.ownerId] ?? 0;
                        return (
                          <div key={o.ownerId} className="flex items-center gap-2">
                            <div className="flex-1 min-w-0">
                              <div className="text-sm font-medium truncate">{o.ownerName}</div>
                              <div className={`text-[11px] ${sub}`}>
                                авто: {auto.toLocaleString('ru')} ₽
                              </div>
                            </div>
                            <div className="w-28 shrink-0">
                              <input
                                type="number" inputMode="decimal" min={0} step="0.01"
                                disabled={!splitDetail.canEdit}
                                placeholder={String(auto)}
                                value={o.amount}
                                onChange={e => {
                                  const amount = e.target.value;
                                  setSplitOwnersDraft(cur => cur.map(x => x.ownerId === o.ownerId ? { ...x, amount } : x));
                                }}
                                className={`${inputCls} text-right rounded-xl text-sm`}
                              />
                            </div>
                          </div>
                        );
                      })}
                    </div>

                    {splitDetail.piggyTransactions.length > 0 && (
                      <>
                        <div className={`h-px ${isDark ? 'bg-white/10' : 'bg-black/5'} my-3`} />
                        <h4 className="text-xs font-semibold mb-2">Движения по копилке</h4>
                        <div className="space-y-1.5">
                          {splitDetail.piggyTransactions.map(tx => {
                            const positive = tx.amount > 0;
                            const label = {
                              deposit_24percent: 'Депозит',
                              material_withdrawal: 'Списание материалов',
                              material_repayment: 'Возврат материалов',
                              debt_repayment: 'Возврат долга человеку',
                            }[tx.transactionType] || tx.transactionType;
                            return (
                              <div key={tx.id} className="flex items-start justify-between gap-2 text-xs">
                                <div className="min-w-0">
                                  <div className="truncate">{tx.purpose}</div>
                                  <div className={`${sub} text-[10px]`}>
                                    {label}{tx.date ? ` · ${tx.date}` : ''}{tx.resourceGroup ? ` · ${piggyBankLabel(tx.resourceGroup)}` : ''}
                                  </div>
                                </div>
                                <div className={`font-semibold shrink-0 ${positive ? 'text-green-600' : 'text-red-500'}`}>
                                  {positive ? '+' : ''}{tx.amount.toLocaleString('ru')} ₽
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </>
                    )}
                  </div>

                  {splitDetail.canEdit && (
                    <>
                      <button onClick={() => void handleSaveMoneySplit()}
                        disabled={splitSaving}
                        className="w-full py-3.5 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mb-3 disabled:opacity-60"
                        style={{ background: primary }}>
                        <Save size={16} strokeWidth={1.75} />{splitSaving ? 'Сохраняем...' : 'Сохранить изменения'}
                      </button>
                      {splitDetail.hasCustom && (
                        <button onClick={() => void handleResetMoneySplit()}
                          disabled={splitSaving}
                          className="w-full py-3 rounded-2xl font-semibold flex items-center justify-center gap-2 disabled:opacity-60 mb-4"
                          style={{ color: '#EF4444', border: '1px solid rgba(239,68,68,0.3)' }}>
                          <RefreshCw size={15} strokeWidth={1.75} />Сбросить к автоматическому расчёту
                        </button>
                      )}
                    </>
                  )}
                </>
              )}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: ARCHIVE в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'archive' && !selectedHistoryBookingId && (
            <motion.div key="s-archive" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => { setSettingsSection(null); setArchiveHighlight(null); }} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-1">Архив</h2>
              <div className={`text-xs ${sub} mb-4`}>Главная библиотека и картотека: все записи, доходы, расходы и расчёты за период</div>

              <div className="flex flex-wrap gap-2 mb-3">
                {[
                  { id: 'day', label: 'День' },
                  { id: 'week', label: 'Неделя' },
                  { id: 'month', label: 'Месяц' },
                  { id: 'year', label: 'Год' },
                  { id: 'all', label: 'Всё' },
                  { id: 'custom', label: 'Свои' },
                ].map(option => (
                  <button key={option.id}
                    onClick={() => setArchivePeriod(option.id as typeof archivePeriod)}
                    className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-colors ${archivePeriod === option.id ? 'text-white' : `${glass} ${sub}`}`}
                    style={archivePeriod === option.id ? { background: '#10B981' } : undefined}>
                    {option.label}
                  </button>
                ))}
                <button onClick={() => { setArchiveCalendarStep('year'); setArchiveCalendarOpen(true); }}
                  className={`px-3 py-1.5 rounded-xl text-xs font-semibold flex items-center gap-1.5 ${glass} ${sub}`}>
                  <CalendarDays size={14} strokeWidth={1.75} />Календарь
                </button>
              </div>

              {archivePeriod === 'custom' && (
                <div className="flex gap-2 mb-3">
                  <input type="date" value={archiveDateFrom}
                    onChange={e => setArchiveDateFrom(e.target.value)}
                    className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                  <input type="date" value={archiveDateTo}
                    onChange={e => setArchiveDateTo(e.target.value)}
                    className={`flex-1 ${inputCls} rounded-xl px-3 py-2 text-sm`} />
                </div>
              )}

              {archiveCalendarOpen && (
                <div className="fixed inset-0 z-50 flex items-center justify-center p-4" style={{ background: 'rgba(0,0,0,0.55)' }}
                  onClick={() => setArchiveCalendarOpen(false)}>
                  <div className={`${glass} rounded-2xl p-4 w-full max-w-sm`} onClick={e => e.stopPropagation()}>
                    <div className="flex items-center justify-between mb-3">
                      <h3 className="font-semibold text-sm">
                        {archiveCalendarStep === 'year' ? 'Выберите год'
                          : archiveCalendarStep === 'month' ? `Год ${archiveCalendarYear}`
                          : `${archiveCalendarYear} · ${['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'][archiveCalendarMonth]}`}
                      </h3>
                      <button onClick={() => setArchiveCalendarOpen(false)} className="p-1.5 rounded-lg hover:bg-white/10"><X size={16} strokeWidth={1.75} /></button>
                    </div>

                    {archiveCalendarStep === 'year' && (
                      <div className="grid grid-cols-4 gap-2">
                        {(() => {
                          const currentYear = new Date().getFullYear();
                          const years: number[] = [];
                          for (let y = currentYear - 5; y <= currentYear + 1; y++) years.push(y);
                          return years.map(y => (
                            <button key={y}
                              onClick={() => { setArchiveCalendarYear(y); setArchiveCalendarStep('month'); }}
                              className={`py-2 rounded-xl text-sm font-semibold transition-colors ${archiveCalendarYear === y ? 'text-white' : `${glass}`}`}
                              style={archiveCalendarYear === y ? { background: '#10B981' } : undefined}>
                              {y}
                            </button>
                          ));
                        })()}
                      </div>
                    )}

                    {archiveCalendarStep === 'month' && (
                      <>
                        <div className="flex items-center justify-between mb-2">
                          <button onClick={() => setArchiveCalendarYear(y => y - 1)} className={`p-1.5 rounded-lg ${glass}`}><ChevronLeft size={16} strokeWidth={1.75} /></button>
                          <span className="text-sm font-semibold">{archiveCalendarYear}</span>
                          <button onClick={() => setArchiveCalendarYear(y => y + 1)} className={`p-1.5 rounded-lg ${glass}`}><ChevronRight size={16} strokeWidth={1.75} /></button>
                        </div>
                        <div className="grid grid-cols-3 gap-2">
                          {['Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь', 'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'].map((m, idx) => (
                            <button key={m}
                              onClick={() => { setArchiveCalendarMonth(idx); setArchiveCalendarStep('week'); }}
                              className={`py-2 rounded-xl text-sm font-medium transition-colors ${archiveCalendarMonth === idx ? 'text-white' : `${glass}`}`}
                              style={archiveCalendarMonth === idx ? { background: '#10B981' } : undefined}>
                              {m.slice(0, 3)}
                            </button>
                          ))}
                        </div>
                      </>
                    )}

                    {archiveCalendarStep === 'week' && (
                      <div className="space-y-2 max-h-72 overflow-y-auto">
                        {getWeeksOfMonth(archiveCalendarYear, archiveCalendarMonth).map((w, idx) => (
                          <button key={idx}
                            onClick={() => {
                              setArchivePeriod('custom');
                              setArchiveDateFrom(formatDate(w.start));
                              setArchiveDateTo(formatDate(w.end));
                              setArchiveCalendarOpen(false);
                            }}
                            className={`w-full ${glass} rounded-xl px-3 py-2.5 text-left flex items-center justify-between`}>
                            <span className="text-sm font-medium">Неделя {idx + 1}</span>
                            <span className={`text-xs ${sub}`}>
                              {w.start.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' })}  -  {w.end.toLocaleDateString('ru-RU', { day: '2-digit', month: '2-digit', year: 'numeric' })}
                            </span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )}

              {archiveLoading ? (
                <div className={`text-center py-12 text-sm ${sub}`}>Загрузка архива...</div>
              ) : !archiveData ? (
                <div className="text-center py-12">
                  <div className={`text-sm ${sub} mb-3`}>Не удалось загрузить архив</div>
                  <button onClick={() => void fetchArchive()} className={`px-4 py-2 rounded-xl text-sm font-medium`} style={{ background: '#10B98120', color: '#10B981' }}>Повторить</button>
                </div>
              ) : (
                <>
                  <div className="grid grid-cols-2 gap-2 mb-4">
                    {[
                      { label: 'Выручка (нетто)', value: archiveData.summary.net, color: '#10B981', onClick: gotoHistory, hint: 'История записей' },
                      { label: 'Прибыль', value: archiveData.summary.profit, color: accent, onClick: gotoWallet, hint: 'Кошелёк' },
                      { label: 'Мастера', value: archiveData.summary.masterTotal, color: '#6366F1', onClick: gotoPayroll, hint: 'Зарплаты' },
                      { label: 'Владельцы', value: archiveData.summary.ownersAccrued, color: '#312E81', onClick: gotoPayroll, hint: 'Зарплаты' },
                      { label: 'Доходы', value: archiveData.summary.totalIncome, color: '#22C55E', onClick: gotoWallet, hint: 'Кошелёк' },
                      { label: 'Расходы', value: archiveData.summary.totalExpense, color: '#EF4444', onClick: gotoWallet, hint: 'Кошелёк' },
                      { label: 'Копилка', value: archiveData.summary.piggyDeposit, color: '#F59E0B', onClick: () => gotoPiggyBank(), hint: 'Копилка' },
                    ].map(card => (
                      <button key={card.label} onClick={card.onClick}
                        className={`${glass} rounded-2xl p-3 text-left transition active:scale-[0.98]`}>
                        <div className={`text-[11px] ${sub}`}>{card.label}</div>
                        <div className="font-bold text-base mt-0.5" style={{ color: card.color }}>
                          {card.value.toLocaleString('ru')} ₽
                        </div>
                        <div className={`text-[10px] mt-0.5`} style={{ color: card.color }}> → {card.hint}</div>
                      </button>
                    ))}
                  </div>

                  <div className="flex flex-wrap gap-2 mb-3">
                    {[
                      { id: 'bookings', label: 'Записи', count: archiveData.summary.bookingCount },
                      { id: 'incomes', label: 'Доходы', count: archiveData.summary.incomeCount },
                      { id: 'expenses', label: 'Расходы', count: archiveData.summary.expenseCount },
                      { id: 'piggy', label: 'Копилка', count: archiveData.summary.piggyTxCount },
                      { id: 'payroll', label: 'Зарплаты', count: archiveData.payroll.length },
                      { id: 'owners', label: 'Владельцы', count: archiveData.owners.length },
                    ].map(option => (
                      <button key={option.id}
                        onClick={() => setArchiveTab(option.id as ArchiveTab)}
                        className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-colors ${archiveTab === option.id ? 'text-white' : `${glass} ${sub}`}`}
                        style={archiveTab === option.id ? { background: '#10B981' } : undefined}>
                        {option.label}{option.count > 0 ? ` (${option.count})` : ''}
                      </button>
                    ))}
                  </div>

                  {archiveTab === 'bookings' && (
                    <div className="mb-3">
                      <BookingSearchField value={archiveBookingQuery} onChange={setArchiveBookingQuery} />
                    </div>
                  )}
                  {archiveTab === 'bookings' && (
                    visibleArchiveBookings.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>
                        {archiveBookingQuery.trim() ? 'По этому запросу записей нет' : 'За этот период нет завершённых записей'}
                      </div>
                    ) : (
                      <div className="space-y-2">
                        {visibleArchiveBookings.map(b => (
                          <div key={b.id} onClick={() => openHistoryBooking(b.id)}
                            className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98] cursor-pointer`}>
                            <div className="flex items-center justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-1.5 flex-wrap">
                                  <button onClick={(e) => { e.stopPropagation(); gotoClient(b.clientId, b.clientPhone || ''); }}
                                    className="text-sm font-semibold truncate hover:opacity-70" style={{ color: primary }}>
                                    {b.clientName}
                                  </button>
                                  <span className="text-sm font-medium truncate">· {b.service}</span>
                                </div>
                                <div className={`text-xs ${sub} mt-0.5`}>{b.date} · {b.time} · {b.box}</div>
                              </div>
                              <div className="font-bold text-sm shrink-0">{b.price.toLocaleString('ru')} ₽</div>
                            </div>
                            <div className="flex flex-wrap gap-x-3 gap-y-0.5 mt-1.5 text-[11px]">
                              {b.workers.length > 0 && (
                                <span className={sub}>Мастера:{' '}
                                  {b.workers.map((w, i) => (
                                    <button key={`${b.id}-${w.workerId}`}
                                      onClick={(e) => { e.stopPropagation(); gotoWorkerSalary(w.workerId); }}
                                      className="font-semibold hover:opacity-70" style={{ color: '#6366F1' }}>
                                      {i > 0 ? ' · ' : ''}{w.workerName} +{w.earned.toLocaleString('ru')} ₽
                                    </button>
                                  ))}
                                </span>
                              )}
                              <span className={sub}>Копилка: <b className="font-semibold" style={{ color: '#F59E0B' }}>+{b.piggyDeposit.toLocaleString('ru')} ₽</b></span>
                              <span className={sub}>Владельцы: <b className="font-semibold" style={{ color: '#312E81' }}>+{b.ownersTotal.toLocaleString('ru')} ₽</b></span>
                              <span className={sub}>Нетто: <b className="font-semibold" style={{ color: '#10B981' }}>{b.net.toLocaleString('ru')} ₽</b></span>
                            </div>
                            {b.additionalServices.map(a => (
                              <div key={`${b.id}-${a.name}`} className="flex justify-between text-[11px] mt-1">
                                <span className={sub}>+ {a.name}{a.priceMode === 'subtract' ? ' (вычет)' : ''}{a.isOutsource ? ` (аутсорс: ${(a.outsourceAmount || 0).toLocaleString('ru')} ₽)` : ''}</span>
                                <span className="font-medium">{a.priceMode === 'subtract' ? '-' : '+'}{a.price.toLocaleString('ru')} ₽</span>
                              </div>
                            ))}
                            {b.materialsCost > 0 && (
                              <div className="flex justify-between text-[11px] mt-1">
                                <span className={sub}>Материалы</span>
                                <span className="font-medium" style={{ color: '#EF4444' }}>-{b.materialsCost.toLocaleString('ru')} ₽</span>
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    )
                  )}

                  {archiveTab === 'incomes' && (
                    archiveData.incomes.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>Доходов за период нет</div>
                    ) : (
                      <div className="space-y-2">
                        {archiveData.incomes.map(i => (
                          <button key={i.id}
                            id={archiveHighlight?.target === 'income' && archiveHighlight.incomeId === i.id ? archiveHighlightId(archiveHighlight) : undefined}
                            onClick={() => gotoWalletItem('income', i.id)}
                            className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98]`}
                            style={archiveHighlight?.target === 'income' && archiveHighlight.incomeId === i.id ? { boxShadow: '0 0 0 2px #10B981' } : undefined}>
                            <div className="flex items-center justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{i.source}</div>
                                <div className={`text-xs ${sub} mt-0.5`}>{i.date}{i.note ? ` · ${i.note}` : ''}</div>
                              </div>
                              <div className="font-bold text-sm shrink-0" style={{ color: '#22C55E' }}>+{i.amount.toLocaleString('ru')} ₽</div>
                            </div>
                          </button>
                        ))}
                      </div>
                    )
                  )}

                  {archiveTab === 'expenses' && (
                    archiveData.expenses.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>Расходов за период нет</div>
                    ) : (
                      <div className="space-y-2">
                        {archiveData.expenses.map(e => (
                          <button key={e.id}
                            id={archiveHighlight?.target === 'expense' && archiveHighlight.expenseId === e.id ? archiveHighlightId(archiveHighlight) : undefined}
                            onClick={() => gotoWalletItem('expense', e.id)}
                            className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98]`}
                            style={archiveHighlight?.target === 'expense' && archiveHighlight.expenseId === e.id ? { boxShadow: '0 0 0 2px #EF4444' } : undefined}>
                            <div className="flex items-center justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{e.title}</div>
                                <div className={`text-xs ${sub} mt-0.5`}>{e.category} · {e.date}{e.resourceGroup ? ` · ${resourceGroupLabel(e.resourceGroup)}` : ''}</div>
                                {e.isDebtRepayment && <div className={`text-xs ${sub}`}>{DEBT_REPAYMENT_NOTE}</div>}
                              </div>
                              <div className="font-bold text-sm shrink-0" style={{ color: '#EF4444' }}>-{e.amount.toLocaleString('ru')} ₽</div>
                            </div>
                          </button>
                        ))}
                      </div>
                    )
                  )}

                  {archiveTab === 'piggy' && (
                    archiveData.piggyTransactions.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>Движений копилки за период нет</div>
                    ) : (
                      <div className="space-y-2">
                        {archiveData.piggyTransactions.map(tx => {
                          const isDeposit = tx.amount > 0;
                          const txLabel = piggyTransactionLabel(tx);
                          const histMatch = piggyBankTxs.find(h => h.id === tx.id);
                          const weeklyFromHistory = histMatch?.weeklyBalance ?? null;
                          const weeklyFromArchive = (tx as { weeklyBalance?: number | null }).weeklyBalance ?? null;
                          const weeklyToShow = weeklyFromArchive ?? weeklyFromHistory;
                          const weekStartToShow = (tx as { weekStart?: string | null }).weekStart
                            ?? histMatch?.weekStart ?? null;
                          const weekStartBalToShow = (tx as { weekStartBalance?: number | null }).weekStartBalance
                            ?? histMatch?.weekStartBalance ?? null;
                          const weeklyWdToShow = (tx as { weeklyWithdrawn?: number | null }).weeklyWithdrawn
                            ?? histMatch?.weeklyWithdrawn ?? null;
                          return (
                            <button key={tx.id}
                              id={archiveHighlight?.target === 'piggy' && archiveHighlight.txId === tx.id ? archiveHighlightId(archiveHighlight) : undefined}
                              onClick={() => gotoPiggyBank(tx.id)}
                              className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98]`}
                              style={archiveHighlight?.target === 'piggy' && archiveHighlight.txId === tx.id ? { boxShadow: '0 0 0 2px #F59E0B' } : undefined}>
                              <div className="flex items-center justify-between gap-2">
                                <div className="flex-1 min-w-0">
                                  <div className="flex items-center gap-1.5 flex-wrap">
                                    <span className={`w-2 h-2 rounded-full ${isDeposit ? 'bg-green-500' : 'bg-red-500'}`} />
                                    <span className="text-sm font-medium">{txLabel}</span>
                                    <span className={`text-[10px] px-1.5 py-0.5 rounded ${sub}`} style={{ background: isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.05)' }}>
                                      {resourceGroupLabel(tx.resourceGroup)}
                                    </span>
                                  </div>
                                  <div className={`text-[11px] ${sub} mt-0.5`}>
                                    {tx.date}{tx.bookingInfo ? ` · ${tx.bookingInfo}` : ''}{tx.purpose ? ` · ${tx.purpose}` : ''}
                                  </div>
                                </div>
                                <div className="font-bold text-sm shrink-0" style={{ color: isDeposit ? '#22C55E' : '#EF4444' }}>
                                  {isDeposit ? '+' : '-'}{Math.abs(tx.amount).toLocaleString('ru')} ₽
                                  {weeklyToShow != null && (
                                    <div className={`font-normal text-[10px] mt-0.5 tabular-nums ${sub}`} title={weekStartToShow ? `Неделя с ${weekStartToShow} · начало ${(weekStartBalToShow ?? 0).toLocaleString('ru')} · расходы ${(weeklyWdToShow ?? 0).toLocaleString('ru')}` : 'Остаток без дохода недели'}>
                                      = {(weeklyToShow as number).toLocaleString('ru')} ₽
                                      {weekStartToShow && (
                                        <div className={`text-[9px] tabular-nums opacity-70`}>с {weekStartToShow} · нач {(weekStartBalToShow ?? 0).toLocaleString('ru')} · расх {(weeklyWdToShow ?? 0).toLocaleString('ru')}</div>
                                      )}
                                    </div>
                                  )}
                                </div>
                              </div>
                            </button>
                          );
                        })}
                      </div>
                    )
                  )}

                  {archiveTab === 'payroll' && (
                    archiveData.payroll.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>Зарплатных данных за период нет</div>
                    ) : (
                      <div className="space-y-2">
                        {archiveData.payroll.map(w => (
                          <button key={w.workerId} onClick={() => gotoWorkerSalary(w.workerId)}
                            className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98]`}>
                            <div className="flex items-center justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{w.workerName}</div>
                                <div className={`text-[11px] ${sub} mt-0.5 space-y-0.5`}>
                                  <div>записей: {w.bookingCount} · по записям: +{w.accruedFromBookings.toLocaleString('ru')} ₽{w.baseSalary > 0 ? ` · оклад: +${w.baseSalary.toLocaleString('ru')} ₽` : ''}{w.shiftPayTotal > 0 ? ` · смены (${w.shiftCount}): +${w.shiftPayTotal.toLocaleString('ru')} ₽` : ''}</div>
                                  {(w.bonusTotal > 0 || w.adjustmentTotal !== 0) && (
                                    <div>бонусы: +{w.bonusTotal.toLocaleString('ru')} ₽ · поправки: {w.adjustmentTotal > 0 ? '+' : ''}{w.adjustmentTotal.toLocaleString('ru')} ₽</div>
                                  )}
                                  {(w.advanceTotal > 0 || w.deductionTotal > 0 || (w.fineTotal || 0) > 0 || w.payoutTotal > 0) && (
                                    <div>авансы: -{w.advanceTotal.toLocaleString('ru')} ₽ · списания: -{w.deductionTotal.toLocaleString('ru')} ₽ · штрафы: -{(w.fineTotal || 0).toLocaleString('ru')} ₽ · выплаты: -{w.payoutTotal.toLocaleString('ru')} ₽</div>
                                  )}
                                </div>
                              </div>
                              <div className="font-bold text-sm shrink-0" style={{ color: w.balance >= 0 ? '#6366F1' : '#EF4444' }}>
                                {w.balance.toLocaleString('ru')} ₽
                              </div>
                            </div>
                          </button>
                        ))}
                      </div>
                    )
                  )}

                  {archiveTab === 'owners' && (
                    archiveData.owners.length === 0 ? (
                      <div className={`text-center py-10 text-sm ${sub}`}>Долей владельцев за период нет</div>
                    ) : (
                      <div className="space-y-2">
                        {archiveData.owners.map(o => (
                          <button key={o.ownerId} onClick={() => gotoOwnerSalary(o.ownerId)}
                            className={`${glass} rounded-2xl p-3 w-full text-left transition active:scale-[0.98]`}>
                            <div className="flex items-center justify-between gap-2">
                              <div className="flex-1 min-w-0">
                                <div className="text-sm font-medium truncate">{o.ownerName}</div>
                                <div className={`text-[11px] ${sub} mt-0.5`}>{o.bookingCount} записей · начислено: +{o.totalAccrued.toLocaleString('ru')} ₽ · выплачено: -{o.totalPaid.toLocaleString('ru')} ₽</div>
                              </div>
                              <div className="font-bold text-sm shrink-0" style={{ color: '#312E81' }}>
                                {(o.totalAccrued - o.totalPaid).toLocaleString('ru')} ₽
                              </div>
                            </div>
                          </button>
                        ))}
                      </div>
                    )
                  )}
                </>
              )}
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: COMPANY в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'company' && (            <motion.div key="s-company" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Профиль компании</h2>
              <div className="flex flex-col items-center mb-5">
                <div className="w-20 h-20 rounded-2xl flex items-center justify-center text-white text-3xl font-bold mb-2" style={{ background: primary }}>A</div>
                <button className="text-xs" style={{ color: primary }}>Изменить логотип</button>
              </div>
              <div className="space-y-3">
                {[
                  { label: 'Название', key: 'name', placeholder: 'ATMOSFERA' },
                  { label: 'Юр. название', key: 'legalName', placeholder: 'ИП Иванов И.И.' },
                  { label: 'ИНН', key: 'inn', placeholder: '771234567890' },
                  { label: 'Адрес', key: 'address', placeholder: 'Москва, ул. Гаражная, 15' },
                  { label: 'Телефон', key: 'phone', placeholder: '+7 (495) 000-00-00' },
                  { label: 'Email', key: 'email', placeholder: 'info@atmosfera.ru' },
                ].map(f => (
                  <div key={f.key}>
                    <label className={`text-xs ${sub} block mb-1`}>{f.label}</label>
                    <input className={inputCls} placeholder={f.placeholder} value={(company as any)[f.key]} onChange={e => setCompany(p => ({ ...p, [f.key]: e.target.value }))} />
                  </div>
                ))}
              </div>

              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mt-4" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: SCHEDULE в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'schedule' && (
            <motion.div key="s-schedule" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Расписание работы</h2>
              {scheduleState.map((day, i) => (
                <div key={day.day} className={`${glass} rounded-2xl p-4 mb-2`}>
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-medium text-sm">{day.day}</span>
                    <button onClick={() => setScheduleState(prev => prev.map((d, j) => j === i ? { ...d, active: !d.active } : d))}
                      className="w-11 h-6 rounded-full relative transition-all" style={{ background: day.active ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
                      <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${day.active ? 'left-6' : 'left-1'}`} />
                    </button>
                  </div>
                  {day.active && (
                    <div className="grid grid-cols-2 gap-2">
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Открытие</label>
                        <input className={inputCls} type="time" value={day.open} onChange={e => setScheduleState(prev => prev.map((d, j) => j === i ? { ...d, open: e.target.value } : d))} />
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Закрытие</label>
                        <input className={inputCls} type="time" value={day.close} onChange={e => setScheduleState(prev => prev.map((d, j) => j === i ? { ...d, close: e.target.value } : d))} />
                      </div>
                    </div>
                  )}
                </div>
              ))}
              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mt-4" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: CLIENTS в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'clients' && !waitingForClients && (
            <OwnerClientsScreen
              settingsClientId={settingsClientId}
              setSettingsClientId={setSettingsClientId}
              settingsClientSearchMode={settingsClientSearchMode}
              setSettingsClientSearchMode={setSettingsClientSearchMode}
              settingsClientSearchQuery={settingsClientSearchQuery}
              setSettingsClientSearchQuery={setSettingsClientSearchQuery}
              editingSettingsClientCard={editingSettingsClientCard}
              setEditingSettingsClientCard={setEditingSettingsClientCard}
              clientHistoryQuery={clientHistoryQuery}
              setClientHistoryQuery={setClientHistoryQuery}
              clientCardDrafts={clientCardDrafts}
              setClientCardDrafts={setClientCardDrafts}
              savingClientId={savingClientId}
              draftVehicles={draftVehicles}
              setDraftVehicles={setDraftVehicles}
              onCreateClient={() => setShowCreateClient(true)}
              onDeleteClient={handleDeleteSettingsClient}
              onSaveClientCard={handleSaveClientCard}
              onOpenBookingForClient={openBookingForClient}
              onSelectBooking={(booking) => { setSelectedBooking(booking); setShowBookingDetail(true); }}
              primary={primary}
              glass={glass}
              sub={sub}
              inputCls={inputCls}
              selectCls={selectCls}
              isDark={isDark}
            />
          )}

          {/* в”Ђв”Ђ SETTINGS: DEPOSIT в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'deposit' && (
            <DepositPanel onBack={() => setSettingsSection(null)} />
          )}

          {/* в”Ђв”Ђ SETTINGS: BOXES в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'boxes' && (
            <motion.div key="s-boxes" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <div className="flex items-center justify-between gap-3 mb-4">
                <h2 className="font-semibold">Управление боксами</h2>
                <button
                  onClick={handleAddBoxDraft}
                  className="px-3 py-2 rounded-xl text-sm font-medium flex items-center gap-2"
                  style={{ background: `${primary}18`, color: primary }}
                >
                  <Plus size={15} strokeWidth={1.75} />
                  Добавить бокс
                </button>
              </div>
              {boxes.length === 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-3 text-sm ${sub}`}>
                  Боксов пока нет. Добавьте первый бокс и сохраните изменения.
                </div>
              )}
              {boxes.map((box, i) => (
                <div key={box.id} className={`${glass} rounded-2xl p-4 mb-3`}>
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <div className="w-8 h-8 rounded-xl flex items-center justify-center" style={{ background: `${primary}18` }}>
                        <Box size={14} strokeWidth={1.75} style={{ color: primary }} />
                      </div>
                      <span className="font-medium">{box.name || `Бокс ${i + 1}`}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <button onClick={() => handleRemoveBoxDraft(box.id)} className={`p-2 rounded-xl ${glass} text-red-500`}>
                        <X size={14} strokeWidth={1.75} />
                      </button>
                      <button onClick={() => setBoxes(p => p.map((b, j) => j === i ? { ...b, active: !b.active } : b))}
                        className="w-11 h-6 rounded-full relative transition-all shrink-0"
                        style={{ background: box.active ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
                        <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${box.active ? 'left-6' : 'left-1'}`} />
                      </button>
                    </div>
                  </div>
                  <div className="space-y-2">
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Название бокса</label>
                      <input className={inputCls} value={box.name} onChange={e => setBoxes(p => p.map((b, j) => j === i ? { ...b, name: e.target.value } : b))} />
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 mt-2">
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Цена (₽/час)</label>
                      <input className={inputCls} type="number" value={numberInputValue(box.pricePerHour)} onChange={e => setBoxes(p => p.map((b, j) => j === i ? { ...b, pricePerHour: numberFromInput(e.target.value) } : b))} />
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Группа ресурсов</label>
                      <select className={selectCls} value={box.resourceGroup} onChange={e => setBoxes(p => p.map((b, j) => j === i ? { ...b, resourceGroup: e.target.value } : b))}>
                        <option value="wash">Мойка</option>
                        <option value="detailing">Детейлинг</option>
                      </select>
                    </div>
                  </div>
                  <div className="mt-2">
                    <label className={`text-xs ${sub} block mb-1`}>Описание</label>
                    <input className={inputCls} value={box.description} onChange={e => setBoxes(p => p.map((b, j) => j === i ? { ...b, description: e.target.value } : b))} />
                  </div>

                </div>
              ))}
              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: SERVICES в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'services' && (
            <motion.div key="s-services" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <div className="flex items-center justify-between gap-3 mb-4">
                <h2 className="font-semibold">Услуги и цены</h2>
                <button
                  onClick={() => handleAddServiceDraft()}
                  className="px-3 py-2 rounded-xl text-sm font-medium flex items-center gap-2"
                  style={{ background: `${primary}18`, color: primary }}
                >
                  <Plus size={15} strokeWidth={1.75} />
                  Добавить услугу
                </button>
              </div>
              <div className="relative mb-3">
                <Search size={15} strokeWidth={1.75} className={`absolute left-3 top-1/2 -translate-y-1/2 ${sub}`} />
                <input className={`${inputCls} pl-9`} type="text" placeholder="Поиск услуг..." value={servicesSearchQuery} onChange={e => setServicesSearchQuery(e.target.value)} />
              </div>
              <MoneyRecalcCard glass={glass} sub={sub} primary={primary} />
              {services.length === 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-3 text-sm ${sub}`}>
                  Услуг пока нет. Добавьте первую услугу и сохраните изменения.
                </div>
              )}
              {services.map((s, idx) => ({ s, idx })).filter(({ s }) => {
                const q = servicesSearchQuery.trim().toLowerCase();
                if (!q) return true;
                return [s.name, s.category, s.desc].some((v) => v.toLowerCase().includes(q));
              }).map(({ s: service, idx: i }) => {
                const summary = serviceMoneySummary(service);
                const cardMaterialsCost = (service.materials ?? []).reduce((sum, m) => {
                  const stockItem = stockItems.find(s => s.id === m.stockItemId);
                  return sum + (stockItem ? Number(m.qty || 0) * stockItem.unitPrice : 0);
                }, 0);
                const summaryLines = (service.materials ?? []).length > 0
                  ? [`материалы: ${Math.round(cardMaterialsCost).toLocaleString('ru')} ₽`, ...summary]
                  : summary;
                return (
                <div key={service.id} className={`${glass} rounded-2xl p-4 mb-3`}>
                  <div className="flex items-center justify-between gap-2 mb-2">
                    <div className="flex items-center gap-2 min-w-0">
                      <div className="w-8 h-8 rounded-xl flex items-center justify-center shrink-0" style={{ background: `${primary}18` }}>
                        <Sliders size={14} strokeWidth={1.75} style={{ color: primary }} />
                      </div>
                      <div className="min-w-0">
                        <div className="font-medium truncate text-sm">{service.name || `Услуга ${i + 1}`}</div>
                        <div className={`text-xs ${sub} truncate`}>
                          {service.category} · {service.price ? `${service.price.toLocaleString('ru')} ₽` : 'цена не указана'} · {service.duration} мин
                        </div>
                      </div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      <button
                        onClick={() => { setEditingServiceId(service.id); setShowServiceSettings(true); }}
                        title="Настроить услугу"
                        className="p-2 rounded-xl"
                        style={{ background: `${primary}14`, color: primary }}
                      >
                        <Settings size={15} strokeWidth={1.75} />
                      </button>
                      <button onClick={() => handleRemoveServiceDraft(service.id)} className={`p-2 rounded-xl ${glass} text-red-500`}>
                        <X size={14} strokeWidth={1.75} />
                      </button>
                      <button onClick={() => setServicesState(p => p.map((item, j) => j === i ? { ...item, active: !item.active } : item))}
                        className="w-11 h-6 rounded-full relative transition-all shrink-0"
                        style={{ background: service.active ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
                        <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${service.active ? 'left-6' : 'left-1'}`} />
                      </button>
                    </div>
                  </div>
                  <div className={`${isDark ? 'bg-white/5' : 'bg-black/5'} rounded-xl px-3 py-2 text-xs space-y-0.5`}>
                    {formulaTailError(service) && (
                      <div className="text-red-500">Формула оставляет хвост: {formulaTailError(service)}</div>
                    )}
                    {summaryLines.map((line, li) => (
                      <div key={li} className={`flex items-center gap-2 ${sub}`}>
                        <span className="w-2 h-2 rounded-full shrink-0" style={{ background: [accent, '#EAB308', primary][li % 3] }} />
                        {line}
                      </div>
                    ))}
                    <button
                      onClick={() => { setEditingServiceId(service.id); setShowServiceSettings(true); }}
                      className="mt-1 text-xs font-medium flex items-center gap-1"
                      style={{ color: primary }}
                    >
                      <Settings size={11} strokeWidth={1.75} /> Тонкая настройка расчёта
                    </button>
                  </div>
                </div>
              );
              })}
              {servicesSearchQuery.trim() && services.filter((s) => [s.name, s.category, s.desc || ''].some((v) => v.toLowerCase().includes(servicesSearchQuery.trim().toLowerCase()))).length === 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-3 text-center`}>
                  <div className={`text-sm ${sub} mb-2`}>По запросу «{servicesSearchQuery.trim()}» услуг не найдено</div>
                  <button
                    onClick={() => handleCreateServiceFromQuery(servicesSearchQuery.trim())}
                    className="w-full py-2.5 rounded-xl text-sm font-semibold text-white"
                    style={{ background: primary }}
                  >
                    Возможно вы хотите создать новую? «{servicesSearchQuery.trim().slice(0, 30)}»
                  </button>
                  <div className={`text-xs ${sub} mt-2`}>Перенаправит на форму создания новой услуги</div>
                </div>
              )}
                            <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
              <p className={`text-xs ${sub} text-center mt-2`}>Изменения применяются к новым завершённым записям</p>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: EMPLOYEES в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'employees' && (
            <motion.div key="s-employees" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Сотрудники</h2>
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className="flex items-center justify-between gap-3 mb-3">
                  <div>
                    <div className="font-medium">Нанять сотрудника</div>
                    <div className={`text-xs ${sub}`}>Создайте логин и пароль для нового мастера</div>
                  </div>
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: `${accent}18` }}>
                    <Plus size={18} strokeWidth={1.75} style={{ color: accent }} />
                  </div>
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Роль</label>
                    <select
                      className={selectCls}
                      value={newEmployee.role}
                      onChange={e => setNewEmployee(p => ({ ...p, role: e.target.value as 'admin' | 'worker' | 'accountant' }))}
                    >
                      <option value="worker">Мастер</option>
                      <option value="admin">Администратор</option>
                      <option value="accountant">Бухгалтер</option>
                    </select>
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Имя</label>
                    <input className={inputCls} value={newEmployee.name} onChange={e => setNewEmployee(p => ({ ...p, name: e.target.value }))} placeholder="Иван Иванов" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Логин</label>
                    <input className={inputCls} value={newEmployee.login} onChange={e => setNewEmployee(p => ({ ...p, login: e.target.value }))} placeholder="worker_ivan" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Пароль</label>
                    <input className={inputCls} type="password" value={newEmployee.password} onChange={e => setNewEmployee(p => ({ ...p, password: e.target.value }))} placeholder="Минимум 1 символ" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Telegram chat id</label>
                    <input className={inputCls} value={newEmployee.telegramChatId} onChange={e => setNewEmployee(p => ({ ...p, telegramChatId: e.target.value }))} placeholder="Например: 123456789" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Телефон</label>
                    <input className={inputCls} value={newEmployee.phone} onChange={e => setNewEmployee(p => ({ ...p, phone: e.target.value }))} placeholder="+7 (___) ___-__-__" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Email</label>
                    <input className={inputCls} value={newEmployee.email} onChange={e => setNewEmployee(p => ({ ...p, email: e.target.value }))} placeholder="worker@atmosfera.ru" />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>% от выручки</label>
                    <input className={inputCls} type="number" step="0.00001" min={0} max={100} value={newEmployee.percent === '' ? '' : newEmployee.percent} onChange={e => { const r = e.target.value; if (r === '') { setNewEmployee(p => ({ ...p, percent: '' })); return; } const n = parseFloat(r); if (!isNaN(n)) { setNewEmployee(p => ({ ...p, percent: Math.min(100, Math.max(0, n)) })); } }} onBlur={() => setNewEmployee(p => ({ ...p, percent: p.percent === '' ? 0 : p.percent }))} />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Оклад (₽)</label>
                    <input className={inputCls} type="number" min={0} value={newEmployee.salaryBase} onChange={e => setNewEmployee(p => ({ ...p, salaryBase: Math.max(0, +e.target.value) }))} />
                  </div>
                </div>
                <button onClick={() => void handleHireWorker()} disabled={employeeActionLoading?.type === 'hire'} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mt-3 disabled:opacity-60" style={{ background: accent }}>
                  <Plus size={16} strokeWidth={1.75} />
                  Нанять сотрудника
                </button>
              </div>
              {employeeSettings.map((emp, i) => (
                <div key={emp.id} className={`${glass} rounded-2xl p-4 mb-3`}>
                  <div className="flex items-center justify-between mb-3 gap-2">
                    <div className="w-8 h-8 rounded-full flex items-center justify-center text-white font-bold shrink-0 text-sm" style={{ background: primary }}>{emp.name.charAt(0)}</div>
                    <div className="flex items-center gap-2 min-w-0 flex-1">
                      <div className="min-w-0">
                        <div className="font-medium truncate text-sm">{emp.name}</div>
                        <div className={`text-xs ${sub}`}>{employeeRoleLabel(emp.role)}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-1 shrink-0">
                      <button
                        disabled={employeeActionLoading?.type === 'fire' && employeeActionLoading.workerId === emp.id}
                        onClick={() => { void handleFireWorker(emp.id, emp.name); }}
                        className="px-2 py-1 rounded-lg text-[11px] font-medium text-red-500 border border-red-500/20 bg-red-500/10 disabled:opacity-60"
                      >
                        Уволить
                      </button>
                      <button
                        onClick={() => {
                          setResetPasswordTarget(emp);
                          setResetPasswordValue('');
                          setResetPasswordConfirm('');
                          setResetPasswordError('');
                        }}
                        className="px-2 py-1 rounded-lg text-[11px] font-medium border disabled:opacity-60"
                        style={{ color: primary, borderColor: `${primary}30`, background: `${primary}10` }}
                      >
                        Сбросить
                      </button>
                    </div>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>% от выручки</label>
                      <input className={inputCls} type="number" step="0.00001" min={0} max={100} value={emp.percent === '' ? '' : emp.percent} onChange={e => { const r = e.target.value; if (r === '') { setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, percent: '' } : em)); return; } const n = parseFloat(r); if (!isNaN(n)) { setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, percent: Math.min(100, Math.max(0, n)) } : em)); } }} onBlur={() => setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, percent: em.percent === '' ? 0 : em.percent } : em))} />
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Оклад (₽)</label>
                      <input className={inputCls} type="number" value={emp.salaryBase} onChange={e => setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, salaryBase: +e.target.value } : em))} />
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Оклад за выход (₽)</label>
                      <input className={inputCls} type="number" min={0} value={emp.salaryPerShift || 0} onChange={e => setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, salaryPerShift: Math.max(0, +e.target.value) } : em))} />
                    </div>
                  </div>
                  <div className="mt-2">
                    <label className={`text-xs ${sub} block mb-1`}>Telegram chat id</label>
                    <input className={inputCls} value={emp.telegramChatId} onChange={e => setEmployeeSettings(p => p.map((em, j) => j === i ? { ...em, telegramChatId: e.target.value } : em))} placeholder="Например: 123456789" />
                  </div>
                </div>
              ))}
              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: NOTIFICATIONS в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'notifications' && (
            <motion.div key="s-notifs" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Уведомления</h2>
              <div className={`text-xs font-medium ${sub} mb-2 uppercase tracking-wider`}>Каналы</div>
              {NOTIF_CHANNEL_ROWS.map(item => (
                <SettingRow key={item.key} label={item.label} desc={item.desc} value={notifSettings[item.key]}
                  onChange={() => setNotifSettings(p => ({ ...p, [item.key]: !p[item.key] }))} />
              ))}
              <div className={`text-xs font-medium ${sub} mb-2 mt-4 uppercase tracking-wider`}>Отчёты</div>
              {NOTIF_REPORT_ROWS.map(item => (
                <SettingRow key={item.key} label={item.label} desc={item.desc} value={notifSettings[item.key]}
                  onChange={() => setNotifSettings(p => ({ ...p, [item.key]: !p[item.key] }))} />
              ))}
              <div className={`text-xs font-medium ${sub} mb-2 mt-4 uppercase tracking-wider`}>Напоминания</div>
              <SettingRow
                label="Автонапоминания о записях"
                desc="Часовой cron Vercel отправляет напоминания за выбранный интервал, владелец может дублировать их вручную"
                value={notifSettings.bookingReminders}
                onChange={() => setNotifSettings((current) => ({ ...current, bookingReminders: !current.bookingReminders }))}
              />
              {notifSettings.bookingReminders && (
                <div className={`${glass} rounded-2xl p-4 mb-2 mt-2`}>
                  <div className="text-sm font-medium mb-2">Интервал напоминания</div>
                  <div className={`text-xs ${sub} mb-3`}>За сколько до визита придёт напоминание клиенту и мастеру (от 1 часа до 7 дней)</div>
                  <select
                    value={String((notifSettings as any).bookingReminderHours ?? 24)}
                    onChange={e => {
                      const v = Number(e.target.value);
                      setNotifSettings(p => ({ ...p, bookingReminderHours: v, bookingReminderDays: v >= 24 ? Math.round(v/24) : 1 } as any));
                    }}
                    className={selectCls}
                  >
                    <option value="1">За 1 час</option>
                    <option value="2">За 2 часа</option>
                    <option value="3">За 3 часа</option>
                    <option value="6">За 6 часов</option>
                    <option value="12">За 12 часов</option>
                    <option value="24">За 24 часа (1 день)</option>
                    <option value="48">За 48 часов (2 дня)</option>
                    <option value="72">За 72 часа (3 дня)</option>
                    <option value="96">За 96 часов (4 дня)</option>
                    <option value="120">За 120 часов (5 дней)</option>
                    <option value="168">За 168 часов (7 дней)</option>
                  </select>
                  <div className="mt-3">
                    <label className={`text-xs ${sub} block mb-1`}>Своё значение (1 - 168 часов)</label>
                    <input
                      type="number"
                      min={1}
                      max={168}
                      value={(notifSettings as any).bookingReminderHours ?? 24}
                      onChange={e => {
                        const v = Number(e.target.value);
                        if (!Number.isFinite(v)) return;
                        const clamped = Math.max(1, Math.min(168, Math.round(v)));
                        setNotifSettings(p => ({ ...p, bookingReminderHours: clamped, bookingReminderDays: clamped >= 24 ? Math.round(clamped/24) : 1 } as any));
                      }}
                      className={inputCls}
                    />
                  </div>
                  <div className={`text-xs ${sub} mt-2`}>
                    {(() => {
                      const h = (notifSettings as any).bookingReminderHours ?? 24;
                      if (h < 24) return `Напоминание придёт за ${h} ч. до записи (проверка каждый час, ±40 мин)`;
                      const d = Math.round(h/24);
                      const label = d === 1 ? 'день' : d < 5 ? 'дня' : 'дней';
                      return `Напоминание придёт за ${d} ${label} до даты записи (всей датой)`;
                    })()}
                  </div>
                </div>
              )}
              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mt-2" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: INTEGRATIONS в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'integrations' && (
            <motion.div key="s-integrations" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Интеграции</h2>
              {[
                { key: 'telegram', label: 'Telegram Bot', desc: 'Уведомления и управление через Telegram', color: '#229ED9' },
                { key: 'yookassa', label: 'ЮКасса', desc: 'Приём онлайн-платежей', color: '#7B61FF' },
                { key: 'amoCrm', label: 'amoCRM', desc: 'Синхронизация клиентской базы', color: '#E6007E' },
              ].map(item => (
                <div key={item.key} className={`${glass} rounded-2xl p-4 mb-2 flex items-center gap-3`}>
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0" style={{ background: `${item.color}18` }}>
                    <Globe size={18} strokeWidth={1.75} style={{ color: item.color }} />
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-medium">{item.label}</div>
                    <div className={`text-xs ${sub}`}>{item.desc}</div>
                  </div>
                  <button onClick={() => setIntegrations(p => ({ ...p, [item.key]: !p[item.key as keyof typeof p] }))}
                    className="w-11 h-6 rounded-full relative transition-all shrink-0"
                    style={{ background: integrations[item.key as keyof typeof integrations] ? item.color : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
                    <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${integrations[item.key as keyof typeof integrations] ? 'left-6' : 'left-1'}`} />
                  </button>
                </div>
              ))}
              <div className={`${glass} rounded-2xl p-4 mb-2`}>
                <div className="flex items-center gap-3 mb-3">
                  <div className="w-10 h-10 rounded-xl flex items-center justify-center shrink-0" style={{ background: '#4285F418' }}>
                    <Globe size={18} strokeWidth={1.75} style={{ color: '#4285F4' }} />
                  </div>
                  <div className="flex-1">
                    <div className="text-sm font-medium">Google Календарь</div>
                    <div className={`text-xs ${sub}`}>Двусторонняя синхронизация расписания</div>
                  </div>
                  {integrations.googleCalendar ? (
                    <span className="text-[11px] px-2 py-1 rounded-full shrink-0" style={{ background: '#22C55E18', color: '#22C55E' }}>Подключено</span>
                  ) : (
                    <button
                      onClick={() => { void handleGoogleConnect(); }}
                      disabled={googleConnectLoading}
                      className="text-xs px-3 py-1.5 rounded-full text-white font-medium shrink-0 disabled:opacity-50"
                      style={{ background: '#4285F4' }}>
                      {googleConnectLoading ? 'Подключение...' : 'Подключить'}
                    </button>
                  )}
                </div>
                {googleConnectError && <div className="text-xs text-red-500 mb-2">{googleConnectError}</div>}
                {googleSetupOpen && googleSetupStatus && !integrations.googleCalendar && (
                  <div className="space-y-2.5 mt-2 mb-2 rounded-xl p-3" style={{ background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.03)' }}>
                    <a
                      href="https://console.cloud.google.com/apis/credentials"
                      target="_blank"
                      rel="noreferrer"
                      onClick={e => { e.preventDefault(); openExternal('https://console.cloud.google.com/apis/credentials'); }}
                      className="flex items-center justify-center gap-1.5 py-2.5 rounded-xl text-white text-xs font-medium"
                      style={{ background: '#4285F4' }}>
                      Создать OAuth-клиент в Google <ExternalLink size={12} strokeWidth={1.75} />
                    </a>
                    <div className={`text-[11px] ${sub}`}>
                      Если Google откроет меню с проектами: создайте проект (это бесплатно),
                      затем нажмите <span className="font-medium">Включить Google Calendar API</span>  - 
                      <a
                        href="https://console.cloud.google.com/apis/library/calendar.googleapis.com"
                        target="_blank"
                        rel="noreferrer"
                        onClick={e => { e.preventDefault(); openExternal('https://console.cloud.google.com/apis/library/calendar.googleapis.com'); }}
                        className="underline"
                        style={{ color: '#4285F4' }}
                      >
                        прямая ссылка
                      </a>, после чего вернитесь на эту страницу и создайте OAuth Client ID
                      (Web application), добавив в него этот адрес:
                      <div className="flex items-center gap-1.5 mt-1">
                        <code className="flex-1 text-[11px] px-2 py-1 rounded-lg break-all" style={{ background: isDark ? 'rgba(0,0,0,0.35)' : 'rgba(0,0,0,0.06)' }}>
                          {googleSetupStatus.redirectUri}
                        </code>
                        <button
                          onClick={() => { void handleGoogleCopyUri(); }}
                          className="text-[11px] px-2 py-1 rounded-lg shrink-0 font-medium"
                          style={{ color: '#4285F4', background: '#4285F418' }}>
                          {googleCopiedUri ? 'Ок' : 'Копировать'}
                        </button>
                      </div>
                    </div>
                    <label
                      className="flex items-center justify-center gap-1.5 py-2.5 rounded-xl text-xs font-medium cursor-pointer"
                      style={{ color: googleJsonFile ? '#22C55E' : '#4285F4', background: googleJsonFile ? '#22C55E18' : '#4285F418' }}>
                      {googleJsonFile ? `✓ ${googleJsonFile}` : 'Загрузить файл настроек (.json)'}
                      <span className="hidden">
                        <input
                          type="file"
                          accept=".json,application/json"
                          onChange={e => {
                            const file = e.target.files?.[0];
                            if (file) handleGoogleLoadJson(file);
                            e.target.value = '';
                          }}
                        />
                      </span>
                    </label>
                    {googleJsonError && <div className="text-[11px] text-red-500">{googleJsonError}</div>}
                    {!googleJsonFile && (
                      <div className={`text-[11px] ${sub}`}>или вставьте вручную:</div>
                    )}
                    <input
                      className={`${inputCls}`}
                      placeholder="Client ID (вЂ¦apps.googleusercontent.com)"
                      value={googleClientId}
                      onChange={e => setGoogleClientId(e.target.value)}
                      autoComplete="off"
                    />
                    <input
                      className={`${inputCls}`}
                      type="password"
                      placeholder="Client Secret"
                      value={googleClientSecret}
                      onChange={e => setGoogleClientSecret(e.target.value)}
                      autoComplete="off"
                    />
                    <div className="flex gap-2 pt-0.5">
                      <button
                        onClick={() => { void handleGoogleSaveKeys(); }}
                        disabled={googleSavingKeys || !googleClientId.trim() || !googleClientSecret.trim()}
                        className="flex-1 py-2.5 rounded-xl text-sm font-medium text-white disabled:opacity-50"
                        style={{ background: '#4285F4' }}>
                        {googleSavingKeys ? 'Подключение...' : 'Подключить'}
                      </button>
                      <button
                        onClick={() => { setGoogleSetupOpen(false); setGoogleConnectError(null); }}
                        className="px-4 py-2.5 rounded-xl text-sm font-medium"
                        style={{ background: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.05)' }}>
                        Отмена
                      </button>
                    </div>
                    <div className={`text-[11px] ${sub} leading-relaxed`}>
                      Если Google покажет предупреждение «непроверенное приложение»  -  это нормально
                      для личного подключения: нажмите <span className="font-medium">Advanced</span>{' -> '}
                      <span className="font-medium"> Continue (unsafe)</span>. Если вместо входа появится
                      <span className="font-medium"> 403 access_denied</span> или «только тестовые
                      пользователи»  -  откройте настройки доступа и добавьте свой email в Test users
                      (или нажмите <span className="font-medium">Publish app</span>):
                      <button
                        onClick={() => openExternal('https://console.cloud.google.com/apis/credentials/consent')}
                        className="flex items-center justify-center gap-1.5 mt-1.5 w-full py-2 rounded-xl text-[11px] font-medium"
                        style={{ color: '#4285F4', background: '#4285F418' }}>
                        Открыть OAuth consent screen <ExternalLink size={11} strokeWidth={1.75} />
                      </button>
                    </div>
                  </div>
                )}
                {!integrations.googleCalendar && (
                  <div className={`text-xs ${sub}`}>
                    Подключите Google Календарь, чтобы записи из бота автоматически появлялись в календаре,
                    а события из Google  -  в расписании (отмечены как «Google»).
                  </div>
                )}
                {integrations.googleCalendar && (
                  <div className="space-y-2">
                    {googleConnections.length > 0 && (
                      <div className="space-y-1.5">
                        <div className={`text-[11px] font-semibold uppercase tracking-wide ${sub}`}>
                          Подключённые календари ({googleConnections.length})
                        </div>
                        {googleConnections.map(conn => (
                          <div
                            key={conn.id}
                            className="flex items-center gap-2 rounded-xl px-3 py-2"
                            style={{ background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.03)' }}>
                            <div className="w-7 h-7 rounded-full flex items-center justify-center shrink-0 text-[11px] font-semibold" style={{ background: '#4285F418', color: '#4285F4' }}>
                              {(conn.name || '?').slice(0, 1).toUpperCase()}
                            </div>
                            <div className="flex-1 min-w-0">
                              <div className="text-xs font-medium truncate">{conn.name || 'Без имени'}</div>
                              <div className={`text-[11px] ${sub} truncate`}>{conn.email || 'email не получен'}</div>
                            </div>
                            <button
                              onClick={() => { void handleGoogleRemoveConnection(conn.id); }}
                              title="Отключить этот календарь"
                              className="text-[11px] px-2 py-1 rounded-lg shrink-0 font-medium"
                              style={{ color: '#EF4444', background: `${isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)'}` }}>
                              Убрать
                            </button>
                          </div>
                        ))}
                      </div>
                    )}
                    <button
                      onClick={() => { void handleGoogleSyncNow(); }}
                      disabled={googleSyncing}
                      className="w-full py-2.5 rounded-xl text-sm font-medium disabled:opacity-50"
                      style={{ background: '#4285F418', color: '#4285F4' }}>
                      {googleSyncing ? 'Синхронизация...' : 'Синхронизировать сейчас'}
                    </button>
                    {googleSyncResult && (
                      <div className={`text-xs ${sub} space-y-0.5`}>
                        {googleSyncResult.skipped ? (
                          <div>Синхронизация пропущена (нет токенов или нечего делать)</div>
                        ) : googleSyncResult.created === undefined ? (
                          <div>Синхронизация завершена</div>
                        ) : (
                          <div>
                            Создано: {googleSyncResult.created} · Обновлено: {googleSyncResult.updated} · Отменено: {googleSyncResult.cancelled}
                          </div>
                        )}
                        {googleSyncResult.lastSyncAt && (
                          <div>Последняя синхронизация: {new Date(googleSyncResult.lastSyncAt).toLocaleString('ru-RU')}</div>
                        )}
                        {googleSyncResult.error && <div className="text-red-500">Ошибка: {googleSyncResult.error}</div>}
                        {googleSyncResult.errorDetails && (
                          <div className="text-[11px] leading-relaxed mt-1 text-red-500/90">{googleSyncResult.errorDetails}</div>
                        )}
                      </div>
                    )}
                    {googleSyncError && <div className="text-xs text-red-500">{googleSyncError}</div>}
                    <button
                      onClick={() => {
                        setGoogleInviteOpen(v => !v);
                        setGoogleConnectError(null);
                      }}
                      className="w-full py-2 rounded-xl text-xs font-medium"
                      style={{ color: '#4285F4', background: `${isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.05)'}` }}>
                      {googleInviteOpen ? 'Скрыть приглашение' : '+ Пригласить человека (его Google-календарь)'}
                    </button>
                    {googleInviteOpen && (
                      <div className="space-y-2 rounded-xl p-3" style={{ background: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.03)' }}>
                        {!googleInviteLink ? (
                          <>
                            <input
                              className={`${inputCls}`}
                              placeholder="Имя человека (например: Анна)"
                              value={googleInviteName}
                              onChange={e => setGoogleInviteName(e.target.value)}
                              maxLength={120}
                            />
                            <button
                              onClick={() => { void handleGoogleCreateInvite(); }}
                              disabled={googleInviteLoading || !googleInviteName.trim()}
                              className="w-full py-2.5 rounded-xl text-sm font-medium text-white disabled:opacity-50"
                              style={{ background: '#4285F4' }}>
                              {googleInviteLoading ? 'Создание ссылки...' : 'Создать ссылку-приглашение'}
                            </button>
                            <div className={`text-[11px] ${sub} leading-relaxed`}>
                              Отправьте ссылку человеку (Telegram и т.п.). Он откроет её,
                              войдёт в свой Google-аккаунт и подтвердит доступ  -  после этого
                              все записи будут появляться и в его календаре.
                            </div>
                          </>
                        ) : (
                          <>
                            <div className={`text-[11px] ${sub} leading-relaxed`}>
                              Ссылка для <span className="font-medium">{googleInviteName.trim() || 'человека'}</span>.
                              Перешлите её  -  после авторизации календарь появится в списке выше:
                            </div>
                            <div className="flex items-center gap-1.5">
                              <code className="flex-1 text-[10px] px-2 py-1.5 rounded-lg break-all" style={{ background: isDark ? 'rgba(0,0,0,0.35)' : 'rgba(0,0,0,0.06)' }}>
                                {googleInviteLink}
                              </code>
                              <button
                                onClick={() => { void handleGoogleCopyLink(); }}
                                className="text-[11px] px-2 py-1 rounded-lg shrink-0 font-medium"
                                style={{ color: '#4285F4', background: '#4285F418' }}>
                                {googleCopiedLink ? 'Ок' : 'Копировать'}
                              </button>
                            </div>
                            <button
                              onClick={() => { setGoogleInviteLink(''); setGoogleInviteName(''); }}
                              className="w-full py-2 rounded-xl text-[11px] font-medium"
                              style={{ color: '#4285F4', background: `${isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)'}` }}>
                              Создать ещё одну ссылку
                            </button>
                          </>
                        )}
                      </div>
                    )}
                    <button
                      onClick={() => { void handleGoogleDisconnect(); }}
                      className="w-full py-2 rounded-xl text-xs font-medium"
                      style={{ color: '#EF4444', background: `${isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.05)'}` }}>
                      Отключить Google Календарь
                    </button>
                    <button
                      onClick={() => { void handleGoogleEditKeys(); }}
                      className="w-full py-2 rounded-xl text-xs font-medium"
                      style={{ color: '#4285F4', background: `${isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.05)'}` }}>
                      Изменить ключи подключения
                    </button>
                  </div>
                )}
              </div>
              <button onClick={handleSaveSettings} className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 mt-2" style={{ background: primary }}>
                <Save size={16} strokeWidth={1.75} />{settingsSaved ? 'Сохранено!' : 'Сохранить'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: CONTENT в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'content' && (
            <motion.div key="s-content" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -30 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <ContentEditor
                initialContent={content}
                onSave={saveContent}
                glass={glass}
                inputCls={inputCls}
                sub={sub}
                primary={primary}
                isDark={isDark}
              />
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: SECURITY в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'security' && (
            <motion.div key="s-security" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Безопасность</h2>
              <div className={`${glass} rounded-2xl p-4 mb-3`}>
                <div className={`text-xs font-medium ${sub} mb-3`}>СМЕНА ПАРОЛЯ</div>
                <div className="space-y-3">
                  {[{ key: 'current', label: 'Текущий пароль' }, { key: 'new_', label: 'Новый пароль' }, { key: 'confirm', label: 'Повторите пароль' }].map(f => (
                    <div key={f.key}>
                      <label className={`text-xs ${sub} block mb-1`}>{f.label}</label>
                      <div className="relative">
                        <input className={inputCls} type={showPass ? 'text' : 'password'} placeholder="вЂўвЂўвЂўвЂўвЂўвЂўвЂўвЂў"
                          value={password[f.key as keyof typeof password]}
                          onChange={e => {
                            setSecurityError(null);
                            setSecuritySaved(false);
                            setPassword(p => ({ ...p, [f.key]: e.target.value }));
                          }} />
                        <button onClick={() => setShowPass(!showPass)} className="absolute right-3 top-1/2 -translate-y-1/2">
                          {showPass ? <EyeOff size={14} strokeWidth={1.75} className={sub} /> : <Eye size={14} strokeWidth={1.75} className={sub} />}
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
                {securityError && <div className="mt-3 text-xs text-red-500">{securityError}</div>}
                {securitySaved && <div className="mt-3 text-xs text-green-600">Настройки безопасности сохранены</div>}
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-3`}>
                <div className="flex items-center justify-between">
                  <div>
                    <div className="text-sm font-medium">Двухфакторная аутентификация</div>
                    <div className={`text-xs ${sub}`}>Код подтверждения приходит в Telegram владельца</div>
                  </div>
                  <button
                    onClick={() => {
                      setSecurityError(null);
                      setSecuritySaved(false);
                      setTwoFactor(!twoFactor);
                    }}
                    className="w-11 h-6 rounded-full relative transition-all shrink-0"
                    style={{ background: twoFactor ? primary : isDark ? 'rgba(255,255,255,0.15)' : '#D4D4D8' }}>
                    <div className={`absolute top-1 w-4 h-4 rounded-full bg-white transition-all ${twoFactor ? 'left-6' : 'left-1'}`} />
                  </button>
                </div>
                <div className={`text-xs ${sub} mt-3`}>
                  {staffProfile?.telegramChatId
                    ? `Telegram подключён: ${staffProfile.telegramChatId}`
                    : 'Сначала привяжите Telegram владельца, иначе 2FA не включится.'}
                </div>
              </div>
              <div className={`${glass} rounded-2xl p-4 mb-3 border ${isDark ? 'border-red-400/20' : 'border-red-200'}`}>
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 rounded-2xl flex items-center justify-center shrink-0" style={{ background: isDark ? 'rgba(239,68,68,0.16)' : '#FEE2E2', color: '#EF4444' }}>
                    <AlertCircle size={18} strokeWidth={1.75} />
                  </div>
                  <div className="min-w-0 flex-1">
                    <div className="text-sm font-semibold">Опасная зона: полная очистка CRM</div>
                    <div className={`text-xs ${sub} mt-1`}>
                      Эта операция удалит почти все рабочие данные CRM и пересоздаст систему до стартового состояния. Сохранятся только владельцы и текущая сессия инициатора.
                    </div>
                  </div>
                </div>

                <div className={`mt-4 rounded-2xl border p-3 text-xs ${isDark ? 'border-red-400/20 bg-red-500/10 text-red-100' : 'border-red-200 bg-red-50 text-red-700'}`}>
                  <div className="font-semibold">Будут удалены клиенты, записи, сотрудники, склад, расходы, жалобы, уведомления, лишние сессии и временные коды.</div>
                  <div className="mt-2">Подтверждение идёт в три шага: пароль владельца, код создателя из Telegram и точный ввод контрольной фразы.</div>
                </div>

                {resetPreviewRows.length > 0 && (
                  <div className="mt-4 grid grid-cols-2 gap-2">
                    {resetPreviewRows.map((item) => (
                      <div key={item.label} className={`${glass} rounded-xl px-3 py-2`}>
                        <div className={`text-[11px] ${sub}`}>{item.label}</div>
                        <div className="text-sm font-semibold mt-1">{item.value}</div>
                      </div>
                    ))}
                  </div>
                )}

                {resetWarnings.length > 0 && (
                  <div className="mt-4 space-y-2">
                    {resetWarnings.map((warning) => (
                      <div key={warning} className={`rounded-xl px-3 py-2 text-xs ${isDark ? 'bg-white/5 text-[#E4E4E7]' : 'bg-black/[0.03] text-[#131316]'}`}>
                        {warning}
                      </div>
                    ))}
                  </div>
                )}

                <div className="mt-4 space-y-3">
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Шаг 1. Введите пароль владельца</label>
                    <input
                      className={inputCls}
                      type="password"
                      placeholder="Текущий пароль"
                      value={resetPassword}
                      onChange={(e) => {
                        setResetError(null);
                        setResetInfo(null);
                        setResetPassword(e.target.value);
                      }}
                    />
                  </div>

                  <div className="flex flex-col gap-2 sm:flex-row">
                    <button
                      type="button"
                      onClick={() => void handleStartOwnerReset()}
                      disabled={resetLoadingStep === 'start'}
                      className="flex-1 py-3 rounded-2xl text-white font-semibold disabled:opacity-60"
                      style={{ background: '#EF4444' }}
                    >
                      {resetLoadingStep === 'start' ? 'Запрашиваем код...' : resetStage === 'idle' ? 'Запросить код создателя' : 'Запросить новый код'}
                    </button>
                    {resetStage !== 'idle' && (
                      <button
                        type="button"
                        onClick={clearOwnerResetFlow}
                        disabled={Boolean(resetLoadingStep)}
                        className={`flex-1 py-3 rounded-2xl font-semibold border ${isDark ? 'border-white/10 text-[#E4E4E7]' : 'border-black/10 text-[#131316]'} disabled:opacity-60`}
                      >
                        Сбросить сценарий
                      </button>
                    )}
                  </div>
                </div>

                {resetStage !== 'idle' && (
                  <div className="mt-4 space-y-3">
                    <div className={`text-xs ${sub}`}>
                      Шаг 2. Проверьте Telegram создателя и введите код
                      {resetCodeExpiresAt ? ` до ${resetCodeExpiresAt.toLocaleTimeString('ru-RU', { hour: '2-digit', minute: '2-digit' })}` : ''}.
                    </div>
                    <div className={`${glass} rounded-xl px-3 py-3`}>
                      <div className={`text-[11px] ${sub}`}>Контрольная фраза</div>
                      <div className="text-sm font-semibold mt-1 break-words">{resetRequiredPhrase || 'Фраза появится после запроса кода'}</div>
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Код создателя</label>
                      <input
                        className={inputCls}
                        type="text"
                        inputMode="numeric"
                        placeholder="6 цифр из Telegram"
                        value={resetCreatorCode}
                        onChange={(e) => {
                          setResetError(null);
                          setResetInfo(null);
                          setResetCreatorCode(e.target.value.replace(/\D/g, '').slice(0, 6));
                        }}
                      />
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Введите фразу подтверждения</label>
                      <input
                        className={inputCls}
                        type="text"
                        placeholder="ПОДТВЕРЖДАЮ ПОЛНУЮ ОЧИСТКУ"
                        value={resetConfirmationPhrase}
                        onChange={(e) => {
                          setResetError(null);
                          setResetInfo(null);
                          setResetConfirmationPhrase(e.target.value);
                        }}
                      />
                    </div>
                    <button
                      type="button"
                      onClick={() => void handleApproveOwnerReset()}
                      disabled={resetLoadingStep === 'approve' || resetStage === 'armed'}
                      className="w-full py-3 rounded-2xl text-white font-semibold disabled:opacity-60"
                      style={{ background: '#B91C1C' }}
                    >
                      {resetLoadingStep === 'approve' ? 'Проверяем подтверждения...' : resetStage === 'armed' ? 'Финальный шаг уже разблокирован' : 'Подтвердить и разблокировать очистку'}
                    </button>
                  </div>
                )}

                {resetStage === 'armed' && (
                  <div className={`mt-4 rounded-2xl border p-4 ${isDark ? 'border-red-400/20 bg-red-500/10' : 'border-red-200 bg-red-50'}`}>
                    <div className="text-sm font-semibold text-red-500">Финальное подтверждение</div>
                    <div className={`text-xs mt-2 ${isDark ? 'text-red-100' : 'text-red-700'}`}>
                      Будут удалены сотрудники, клиенты, все записи, склад, расходы, жалобы, уведомления, временные коды и почти все настройки CRM. Действие необратимо.
                    </div>
                    <div className={`text-xs mt-3 ${sub}`}>
                      {resetCountdown > 0
                        ? `Кнопка активируется через ${resetCountdown} сек. За это время ещё раз проверьте, что именно будет удалено.`
                        : 'Таймер завершён. Если всё верно, можно запускать полную очистку CRM.'}
                    </div>
                    <button
                      type="button"
                      onClick={() => void handleExecuteOwnerReset()}
                      disabled={resetExecuteLocked}
                      className="w-full mt-4 py-3 rounded-2xl text-white font-semibold disabled:opacity-50"
                      style={{ background: '#991B1B' }}
                    >
                      {resetLoadingStep === 'execute'
                        ? 'Удаляем данные...'
                        : resetCountdown > 0
                          ? `Кнопка активируется через ${resetCountdown} сек`
                          : 'Подтверждаю полную очистку CRM'}
                    </button>
                  </div>
                )}

                {resetError && <div className="mt-4 text-xs text-red-500">{resetError}</div>}
                {resetInfo && <div className="mt-4 text-xs text-green-600">{resetInfo}</div>}
              </div>
              {/* SESS-001: карточка сессий удалена — GET /api/auth/sessions заглушка,
                  revoke-API нет; настоящий sessions-контракт — отдельной задачей */}
              <button
                onClick={handleSaveSettings}
                disabled={Boolean(password.current || password.new_ || password.confirm) && (!password.current || !password.new_ || !password.confirm || password.new_.length < 8 || password.new_ !== password.confirm)}
                className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 disabled:opacity-50"
                style={{ background: '#EF4444' }}
              >
                <Shield size={16} strokeWidth={1.75} />{securitySaved ? 'Сохранено!' : password.current || password.new_ || password.confirm ? 'Изменить пароль' : 'Сохранить безопасность'}
              </button>
            </motion.div>
          )}

          {/* в”Ђв”Ђ SETTINGS: FINANCE в”Ђв”Ђ */}
          {!isAccountant && page === 'settings' && settingsSection === 'cleanup' && (
            <motion.div key="s-cleanup" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }}>
              <OwnerCleanupSection glass={glass} inputCls={inputCls} sub={sub} primary={primary} isDark={isDark} onBack={() => setSettingsSection(null)} />
            </motion.div>
          )}
          {!isAccountant && page === 'settings' && settingsSection === 'finance' && (
            <motion.div key="s-finance" initial={{ opacity: 0, x: 30 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0 }} className="px-4 py-4">
              <button onClick={() => setSettingsSection(null)} className={`flex items-center gap-2 ${sub} mb-4 text-sm`}><ArrowLeft size={16} strokeWidth={1.75} />Назад</button>
              <h2 className="font-semibold mb-4">Финансы</h2>

              {/* Общий итог */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>ОБЩИЙ ИТОГ</div>
                {[
                  { label: 'Выручка', value: `${totalRevenue.toLocaleString('ru')} ₽`, color: accent },
                  { label: 'Доп. доходы', value: `${totalIncomes.toLocaleString('ru')} ₽`, color: primary },
                  { label: 'Расходы', value: `${totalExpenses.toLocaleString('ru')} ₽`, color: '#FF6B6B' },
                  {
                    label: profit >= 0 ? 'Прибыль' : 'Прибыль (убыток)',
                    value: `${Math.abs(profit).toLocaleString('ru')} ₽${profit < 0 ? ' (убыток)' : ''}`,
                    color: profit >= 0 ? accent : '#FF6B6B',
                  },
                ].map(r => (
                  <div key={r.label} className="flex justify-between py-2.5 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                    <span className="text-sm flex items-center gap-1.5">{r.label}
                      {r.label === 'Доп. доходы' && (
                        <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить доход" onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                      )}
                      {r.label === 'Расходы' && (
                        <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить расход" onClick={() => { setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }} />
                      )}
                      {(r.label === 'Выручка' || r.label.startsWith('Прибыль')) && (
                        <EditAmountPencil primary={primary} size={11} title={`${r.label} считается автоматически — скорректировать через доход`} onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                      )}
                    </span>
                    <span className="font-semibold" style={{ color: r.color }}>{r.value}</span>
                  </div>
                ))}
              </div>

              {/* Копилка · Автомойка */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>🚗 КОПИЛКА · АВТОМОЙКА</div>
                {piggyBankLoading ? (
                  <div className={`text-sm ${sub} text-center py-4`}>Загрузка...</div>
                ) : piggyBank?.wash ? (
                  <>
                    {/* Самообслуживание */}
                    <div className="mb-3">
                      <div className={`text-xs font-medium ${sub} mb-2`}>▸ Самообслуживание (1 000 ₽/ч)</div>
                      <div className="flex justify-between py-1.5 text-sm">
                        <span className={sub}>Выручка</span>
                        <span className="font-semibold">{piggyBank.wash.selfServiceRevenue.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-1.5 text-sm">
                        <span className={sub}>ЗП мастера</span>
                        <span style={{ color: '#FF6B6B' }}>-{piggyBank.wash.selfServiceMaster.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-1.5 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>В копилку (90%)</span>
                        <span className="font-semibold" style={{ color: accent }}>+{piggyBank.wash.selfServicePiggy.toLocaleString('ru')} ₽</span>
                      </div>
                    </div>
                    {/* Классическая мойка */}
                    <div className="mb-3">
                      <div className={`text-xs font-medium ${sub} mb-2`}>▸ Классическая мойка</div>
                      <div className="flex justify-between py-1.5 text-sm">
                        <span className={sub}>Выручка</span>
                        <span className="font-semibold">{piggyBank.wash.classicRevenue.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-1.5 text-sm">
                        <span className={sub}>ЗП мастера</span>
                        <span style={{ color: '#FF6B6B' }}>-{piggyBank.wash.classicMaster.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-1.5 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>В копилку</span>
                        <span className="font-semibold" style={{ color: accent }}>+{piggyBank.wash.classicPiggy.toLocaleString('ru')} ₽</span>
                      </div>
                    </div>
                    {/* Итого */}
                    <div className="flex justify-between py-2 text-sm font-semibold">
                      <span>Всего в копилку</span>
                      <span style={{ color: accent }}>+{piggyBank.wash.totalPiggy.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Выручка</span>
                      <span className="font-semibold">{piggyBank.wash.totalRevenue.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>ЗП мастеров всего</span>
                      <span style={{ color: '#FF6B6B' }}>-{piggyBank.wash.totalMaster.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                      <span className={sub}>Выход мастеров (смены)</span>
                      <span style={{ color: '#FF6B6B' }}>-{(piggyBank.masterDailyOutputs ?? 0).toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Доп. доходы</span>
                      <span className="font-semibold" style={{ color: primary }}>+{(piggyBank.washIncomes ?? 0).toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Расходы на мойку</span>
                      <span style={{ color: '#FF6B6B' }}>-{(piggyBank.washExpenses ?? 0).toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-3 text-base font-bold border-t mt-2 items-center" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)' }}>
                      <span className="flex items-center gap-1.5">🏦 Остаток в копилке
                        <button onClick={() => openPiggyAdjust('wash')} className="p-1 rounded-lg hover:brightness-125 transition active:scale-95"
                          style={{ background: `${primary}20`, color: primary }} title="Изменить сумму">
                          <Edit3 size={12} strokeWidth={1.75} aria-hidden />
                        </button>
                      </span>
                      <span style={{ color: (piggyBank.remainingInPiggyBank ?? 0) >= 0 ? accent : '#FF6B6B' }}>
                        {(piggyBank.remainingInPiggyBank ?? 0) >= 0 ? '' : '-'}{Math.abs(piggyBank.remainingInPiggyBank ?? 0).toLocaleString('ru')} ₽
                      </span>
                    </div>
                  </>
                ) : (
                  <div className={`text-sm ${sub} text-center py-4`}>Нет данных</div>
                )}
              </div>

              {/* Копилка · Детейлинг */}
              <div className={`${glass} rounded-2xl p-4 mb-4`}>
                <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>✨ КОПИЛКА · ДЕТЕЙЛИНГ</div>
                {piggyBankLoading ? (
                  <div className={`text-sm ${sub} text-center py-4`}>Загрузка...</div>
                ) : piggyBank?.detailing ? (
                  <>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Выручка</span>
                      <span className="font-semibold">{piggyBank.detailing.detailingRevenue.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>ЗП мастеров</span>
                      <span style={{ color: '#FF6B6B' }}>-{piggyBank.detailing.detailingMaster.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                      <span className={sub}>Начислено за услуги</span>
                      <span className="font-semibold" style={{ color: accent }}>+{piggyBank.detailing.deposits24Percent.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Снято на материалы</span>
                      <span style={{ color: '#FF6B6B' }}>-{piggyBank.detailing.materialWithdrawals.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                      <span className={sub}>Возврат материалов</span>
                      <span className="font-semibold" style={{ color: accent }}>+{piggyBank.detailing.materialRepayments.toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm">
                      <span className={sub}>Расходы на детейлинг</span>
                      <span style={{ color: '#FF6B6B' }}>-{(piggyBank.detailingExpenses ?? 0).toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-2 text-sm border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                      <span className={sub}>Доп. доходы</span>
                      <span className="font-semibold" style={{ color: primary }}>+{(piggyBank.detailingIncomes ?? 0).toLocaleString('ru')} ₽</span>
                    </div>
                    <div className="flex justify-between py-3 text-base font-bold border-t mt-2 items-center" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.08)' }}>
                      <span className="flex items-center gap-1.5">🏦 Нетто в копилке
                        <button onClick={() => openPiggyAdjust('detailing')} className="p-1 rounded-lg hover:brightness-125 transition active:scale-95"
                          style={{ background: `${primary}20`, color: primary }} title="Изменить сумму">
                          <Edit3 size={12} strokeWidth={1.75} aria-hidden />
                        </button>
                      </span>
                      <span style={{ color: (piggyBank.detailing.netPiggy ?? 0) >= 0 ? accent : '#FF6B6B' }}>
                        {(piggyBank.detailing.netPiggy ?? 0) >= 0 ? '' : '-'}{Math.abs(piggyBank.detailing.netPiggy ?? 0).toLocaleString('ru')} ₽
                      </span>
                    </div>
                  </>
                ) : (
                  <div className={`text-sm ${sub} text-center py-4`}>Нет данных</div>
                )}
              </div>

              {/* Последние расходы */}
              {expenses.length > 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-4`}>
                  <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>ПОСЛЕДНИЕ РАСХОДЫ</div>
                  <div className="space-y-2">
                    {expenses.slice(0, 10).map(e => (
                      <div key={e.id} className="flex justify-between items-center py-2 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <button className="flex-1 text-left min-w-0 mr-2" onClick={() => openEditExpense(e)}>
                          <div className="text-sm font-medium">{e.title}</div>
                          <div className={`text-xs ${sub}`}>{e.category} · {resourceGroupLabel(e.resourceGroup)} · {e.date}</div>
                          {e.isDebtRepayment && <div className={`text-xs ${sub}`}>{DEBT_REPAYMENT_NOTE}</div>}
                        </button>
                        <div className="flex items-center gap-2 shrink-0">
                          <div className="font-semibold text-sm" style={{ color: '#FF6B6B' }}>-{e.amount.toLocaleString('ru')} ₽</div>
                          <button onClick={() => openEditExpense(e)} className={`p-1.5 rounded-lg ${glass}`} title="Редактировать">
                            <Edit3 size={13} strokeWidth={1.75} className={sub} />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Последние доходы */}
              {incomes.length > 0 && (
                <div className={`${glass} rounded-2xl p-4 mb-4`}>
                  <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>ПОСЛЕДНИЕ ДОХОДЫ</div>
                  <div className="space-y-2">
                    {incomes.slice(0, 10).map(i => (
                      <div key={i.id} className="flex justify-between items-center py-2 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <button className="flex-1 text-left min-w-0 mr-2" onClick={() => openEditIncome(i)}>
                          <div className="text-sm font-medium">{i.source}</div>
                          <div className={`text-xs ${sub}`}>{resourceGroupLabel(i.resourceGroup)} · {i.date}{i.note ? ` · ${i.note}` : ''}</div>
                        </button>
                        <div className="flex items-center gap-2 shrink-0">
                          <div className="font-semibold text-sm" style={{ color: primary }}>+{i.amount.toLocaleString('ru')} ₽</div>
                          <button onClick={() => openEditIncome(i)} className={`p-1.5 rounded-lg ${glass}`} title="Редактировать">
                            <Edit3 size={13} strokeWidth={1.75} className={sub} />
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </motion.div>
          )}
        </AnimatePresence>
        </Suspense>
      </div>

      {/* в”Ђв”Ђ MODAL: Detail Share (outside AnimatePresence) в”Ђв”Ђ */}
      {selectedShareDetail && (
        <div className="fixed inset-0 z-50 flex items-end justify-center" style={{ background: 'rgba(0,0,0,0.5)' }}
          onClick={() => setSelectedShareDetail(null)}>
          <div className="w-full max-w-md rounded-t-3xl p-5 pb-8"
            style={{ background: isDark ? '#1C1C1F' : '#fff' }}
            onClick={e => e.stopPropagation()}>
            <div className="w-10 h-1 rounded-full mx-auto mb-4" style={{ background: isDark ? 'rgba(255,255,255,0.15)' : '#E5E7EB' }} />
            <h3 className="font-bold text-lg mb-1">{selectedShareDetail.service || 'Услуга'}</h3>
            <div className={`text-xs ${sub} mb-4`}>{selectedShareDetail.date}{selectedShareDetail.time ? ` · ${selectedShareDetail.time}` : ''}</div>
            <div className="space-y-3">
              <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                <span className={`text-sm ${sub}`}>Стоимость</span>
                <span className="text-sm font-semibold">{selectedShareDetail.price.toLocaleString('ru')} ₽</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                <span className={`text-sm ${sub}`}>Доля владельца</span>
                <span className="text-sm font-semibold" style={{ color: accent }}>+{selectedShareDetail.amount.toLocaleString('ru')} ₽</span>
              </div>
              {selectedShareDetail.workerName && (
                <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                  <span className={`text-sm ${sub}`}>Мастер</span>
                  <span className="text-sm font-semibold">{selectedShareDetail.workerName}</span>
                </div>
              )}
              {selectedShareDetail.clientName && (
                <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                  <span className={`text-sm ${sub}`}>Клиент</span>
                  <span className="text-sm font-semibold">{selectedShareDetail.clientName}</span>
                </div>
              )}
              {selectedShareDetail.clientPhone && (
                <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                  <span className={`text-sm ${sub}`}>Телефон</span>
                  <a href={`tel:${selectedShareDetail.clientPhone}`} className="text-sm font-semibold" style={{ color: primary }}>{selectedShareDetail.clientPhone}</a>
                </div>
              )}
              {selectedShareDetail.car && (
                <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                  <span className={`text-sm ${sub}`}>Автомобиль</span>
                  <span className="text-sm font-semibold">{selectedShareDetail.car}</span>
                </div>
              )}
              {selectedShareDetail.plate && (
                <div className="flex items-center justify-between py-2 border-b" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                  <span className={`text-sm ${sub}`}>Гос. номер</span>
                  <span className="text-sm font-semibold">{selectedShareDetail.plate}</span>
                </div>
              )}
            </div>
            <button onClick={() => setSelectedShareDetail(null)} className="w-full mt-5 py-3 rounded-2xl text-sm font-semibold" style={{ background: isDark ? 'rgba(255,255,255,0.08)' : '#F3F4F6' }}>
              Закрыть
            </button>
          </div>
        </div>
      )}

      {/* Bottom Nav */}
      <div className={`fixed bottom-[calc(.9rem+env(safe-area-inset-bottom))] left-1/2 -translate-x-1/2 z-30 flex gap-1 rounded-full border p-1.5 shadow-lg backdrop-blur-xl max-w-[calc(100vw-1.5rem)] overflow-x-auto ${isDark ? 'bg-[#1C1C1F]/92 border-white/10' : 'bg-white/92 border-black/[.06]'}`} style={{ scrollbarWidth: 'none' }}>
        {(isAccountant
          ? [
              { id: 'dashboard', icon: LayoutDashboard, label: 'Главная' },
              { id: 'calendar', icon: CalendarDays, label: 'Календарь' },
              { id: 'payroll', icon: Wallet, label: 'Зарплаты' },
              { id: 'piggy-bank', icon: PiggyBank, label: 'Копилка' },
              { id: 'stock', icon: Package, label: 'Склад' },
              { id: 'reports', icon: FileChartColumn, label: 'Отчёты' },
            ]
          : [
              { id: 'dashboard', icon: LayoutDashboard, label: 'Главная' },
              { id: 'calendar', icon: CalendarDays, label: 'Календарь' },
              { id: 'payroll', icon: Wallet, label: 'Зарплаты' },
              { id: 'piggy-bank', icon: PiggyBank, label: 'Копилка' },
              { id: 'stock', icon: Package, label: 'Склад' },
              { id: 'clients', icon: UsersRound, label: 'Клиенты' },
              { id: 'settings', icon: Settings2, label: 'Настройки' },
            ]).map(t => {
          if (t.id === 'clients') {
            const isActive = page === 'settings' && settingsSection === 'clients';
            return (
              <button key={t.id} onClick={() => { (window as any).Telegram?.WebApp?.HapticFeedback?.impactOccurred('light'); setPage('settings'); setSettingsSection('clients'); }} className={`relative flex h-11 shrink-0 items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-colors ${isActive ? 'pl-3 pr-4' : ''}`} aria-label="Клиенты">
                {isActive && (
                  <motion.span layoutId="owner-nav-pill" transition={{ type: 'spring', stiffness: 480, damping: 38 }} className="absolute inset-0 rounded-full" style={{ background: 'var(--primary, #4F46E5)' }} />
                )}
                <t.icon size={19} strokeWidth={1.75} fill={isActive ? 'currentColor' : 'none'} className="relative" style={{ color: isActive ? '#fff' : undefined }} />
                {isActive && <span className="relative whitespace-nowrap" style={{ color: '#fff' }}>{t.label}</span>}
                {!isActive && <span className="sr-only">{t.label}</span>}
              </button>
            );
          }
          const isActive = t.id === 'settings' ? (page === 'settings' && settingsSection === null) : (page === t.id);
          return (
          <button key={t.id} onClick={() => { (window as any).Telegram?.WebApp?.HapticFeedback?.impactOccurred('light'); setPage(t.id as OwnerPage); setSettingsSection(null); }} className={`relative flex h-11 shrink-0 items-center gap-1.5 rounded-full px-3.5 text-[13px] font-medium transition-colors ${isActive ? 'pl-3 pr-4' : ''}`} aria-label={t.label}>
            {isActive && (
              <motion.span layoutId="owner-nav-pill" transition={{ type: 'spring', stiffness: 480, damping: 38 }} className="absolute inset-0 rounded-full" style={{ background: 'var(--primary, #4F46E5)' }} />
            )}
            <t.icon size={19} strokeWidth={1.75} fill={isActive ? 'currentColor' : 'none'} className="relative" style={{ color: isActive ? '#fff' : undefined }} />
            {isActive && <span className="relative whitespace-nowrap" style={{ color: '#fff' }}>{t.label}</span>}
            {!isActive && <span className="sr-only">{t.label}</span>}
          </button>
          );
        })}
      </div>

      {/* в”Ђв”Ђ EXPORT MODAL в”Ђв”Ђ */}
      <AnimatePresence>
        {showExportModal && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-40 bg-black/40" onClick={() => setShowExportModal(false)} />
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`fixed bottom-0 left-0 right-0 z-50 ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm mx-auto overflow-hidden`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">
                  {exportModalStep === 'segment'
                    ? (exportModalKind === 'piggy-bank' ? 'Какую копилку?' : 'За что отчёт?')
                    : exportModalStep === 'period' ? 'За какой период?' : 'Выберите даты'}
                </h3>
                <button onClick={() => setShowExportModal(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>

              {exportModalStep === 'segment' && (
                <div className={`grid gap-2 ${exportModalKind === 'piggy-bank' ? 'grid-cols-2' : 'grid-cols-3'}`}>
                  {(exportModalKind === 'piggy-bank'
                    ? [
                        { value: 'all', label: 'Все копилки' },
                        { value: 'wash', label: 'Мойка' },
                        { value: 'detailing', label: 'Детейлинг' },
                        { value: 'general', label: 'Общая' },
                      ]
                    : [
                        { value: 'all', label: 'Всё вместе' },
                        { value: 'wash', label: 'Мойка' },
                        { value: 'detailing', label: 'Детейлинг' },
                      ]
                  ).map(opt => (
                    <button key={opt.value} onClick={() => { setExportModalSegment(opt.value as 'all' | 'wash' | 'detailing' | 'general'); setExportModalStep('period'); }}
                      className={`rounded-xl py-3 px-2 text-sm font-medium disabled:opacity-60 ${exportModalSegment !== opt.value ? `${glass} ${sub}` : ''}`}
                      style={exportModalSegment === opt.value ? { background: `${primary}25`, color: primary } : {}}>
                      {opt.label}
                    </button>
                  ))}
                </div>
              )}

              {exportModalStep === 'period' && (
                <>
                  <div className={`grid gap-2 ${exportModalKind === 'piggy-bank' ? 'grid-cols-2' : 'grid-cols-3'}`}>
                    {(exportModalKind === 'piggy-bank'
                      ? [
                          { value: 'daily', label: 'День' },
                          { value: 'weekly', label: 'Неделя' },
                          { value: 'monthly', label: 'Месяц' },
                          { value: 'custom', label: 'Свой график' },
                        ]
                      : [
                          { value: 'daily', label: 'День' },
                          { value: 'weekly', label: 'Неделя' },
                          { value: 'custom', label: 'Своё время' },
                        ]
                    ).map(opt => (
                      <button key={opt.value} onClick={() => { setExportModalPeriod(opt.value as 'daily' | 'weekly' | 'monthly' | 'custom'); if (opt.value !== 'custom') { void handleExportWithParams(); } else { setExportModalStep('date'); } }}
                        className={`rounded-xl py-3 px-2 text-sm font-medium ${exportModalPeriod !== opt.value ? `${glass} ${sub}` : ''}`}
                        style={exportModalPeriod === opt.value ? { background: `${primary}25`, color: primary } : {}}>
                        {opt.label}
                      </button>
                    ))}
                  </div>
                  {exportModalKind === 'piggy-bank' && exportModalPeriod === 'weekly' && (
                    <p className={`mt-2 text-[11px] ${sub}`}>Неделя — с субботы по пятницу, как в кошельке</p>
                  )}
                  <button onClick={() => setExportModalStep('segment')} className={`mt-4 text-xs ${sub} flex items-center gap-1`}>
                    <ArrowLeft size={12} strokeWidth={1.75} /> Назад
                  </button>
                </>
              )}

              {exportModalStep === 'date' && (
                <>
                  <div className="flex items-center gap-2 mb-4">
                    <input type="date" value={toISODate(exportModalDateFrom)} onChange={e => {
                      const val = parseFlexibleDate(e.target.value);
                      setExportModalDateFrom(val ? formatDate(val) : '');
                    }} className={`flex-1 ${inputCls}`} />
                    <span className={`text-xs ${sub}`}> - </span>
                    <input type="date" value={toISODate(exportModalDateTo)} onChange={e => {
                      const val = parseFlexibleDate(e.target.value);
                      setExportModalDateTo(val ? formatDate(val) : '');
                    }} className={`flex-1 ${inputCls}`} />
                  </div>
                  <button onClick={() => void handleExportWithParams()} disabled={!exportModalDateFrom || !exportModalDateTo}
                    className="w-full py-3 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: accent }}>
                    Сформировать отчёт
                  </button>
                  <button onClick={() => setExportModalStep('period')} className={`mt-3 text-xs ${sub} flex items-center gap-1`}>
                    <ArrowLeft size={12} strokeWidth={1.75} /> Назад
                  </button>
                </>
              )}
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ NOTIFICATIONS в”Ђв”Ђ */}
      <AnimatePresence>
        {showNotifications && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-40 bg-black/40" onClick={() => setShowNotifications(false)} />
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`fixed bottom-0 left-0 right-0 z-50 ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[70vh] overflow-y-auto`}>
              <div className="p-4 border-b flex justify-between items-center sticky top-0" style={{ background: surface, borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto absolute left-1/2 -translate-x-1/2 top-2" />
                <h3 className="font-semibold mt-2">Уведомления</h3>
                <button onClick={() => setShowNotifications(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="p-4 space-y-2">
                {!isAccountant && (
                  <div className={`${glass} rounded-2xl p-3 mb-2`}>
                    <div className="text-sm font-semibold mb-1">Сообщение мастерам 📢</div>
                    <div className={`text-xs ${sub} mb-2`}>Как группа: текст увидят выбранные мастера в миниаппе и в Telegram. Каждый сможет нажать «Взять в работу».</div>
                    <textarea value={broadcastText} onChange={e => { setBroadcastText(e.target.value); setBroadcastError(null); }} placeholder="Например: помойте бокс после себя" rows={2} maxLength={2000} className={inputCls} />
                    <div className="flex gap-2 mt-2">
                      <button onClick={() => setBroadcastMode('all')} className={`flex-1 py-2 rounded-xl text-xs font-semibold ${broadcastMode === 'all' ? 'text-white' : glass}`} style={broadcastMode === 'all' ? { background: primary } : {}}>Всем ({broadcastTargets.length})</button>
                      <button onClick={() => { setBroadcastMode('selected'); if (selectedMasterIds.length === 0) setSelectedMasterIds(broadcastTargets.map(m => m.id)); }} className={`flex-1 py-2 rounded-xl text-xs font-semibold ${broadcastMode === 'selected' ? 'text-white' : glass}`} style={broadcastMode === 'selected' ? { background: primary } : {}}>Выбрать…</button>
                    </div>
                    {broadcastMode === 'selected' && (
                      <div className="mt-2">
                        <div className="flex justify-between items-center mb-1">
                          <span className={`text-xs ${sub}`}>Получатели: {selectedMasterIds.length}</span>
                          <div className="flex gap-2">
                            <button onClick={() => setSelectedMasterIds(broadcastTargets.map(m => m.id))} className={`text-xs ${sub} underline`}>Все</button>
                            <button onClick={() => setSelectedMasterIds([])} className={`text-xs ${sub} underline`}>Снять все</button>
                          </div>
                        </div>
                        <div className="max-h-40 overflow-y-auto space-y-1 pr-0.5">
                          {broadcastTargets.length === 0 && <div className={`text-xs ${sub} py-2 text-center`}>Нет активных мастеров</div>}
                          {broadcastTargets.map(m => {
                            const checked = selectedMasterIds.includes(m.id);
                            return (
                              <label key={m.id} className={`${glass} rounded-xl px-3 py-2 flex items-center gap-2 cursor-pointer`}>
                                <input type="checkbox" checked={checked} onChange={() => setSelectedMasterIds(prev => prev.includes(m.id) ? prev.filter(id => id !== m.id) : [...prev, m.id])} />
                                <span className="text-sm flex-1">{m.name}</span>
                                {m.role === 'owner' && <span className={`text-[11px] ${sub}`}>владелец</span>}
                              </label>
                            );
                          })}
                        </div>
                      </div>
                    )}
                    {broadcastError && <div className="text-xs mt-1" style={{ color: '#FF6B6B' }}>{broadcastError}</div>}
                    <button disabled={broadcastSending || !broadcastText.trim() || (broadcastMode === 'selected' && selectedMasterIds.length === 0)} onClick={() => {
                      const text = broadcastText.trim();
                      if (!text) { setBroadcastError('Введите текст сообщения'); return; }
                      if (broadcastMode === 'selected' && selectedMasterIds.length === 0) { setBroadcastError('Выберите хотя бы одного мастера'); return; }
                      setBroadcastSending(true); setBroadcastError(null);
                      sendWorkerBroadcast(text, broadcastMode === 'all' ? undefined : selectedMasterIds).then(res => { setBroadcastText(''); if (broadcastMode === 'selected') setSelectedMasterIds([]); setBottomToast(res.message + '. Мастера увидят в ТГ и в приложении'); }).catch(e => setBroadcastError(e instanceof Error ? e.message : 'Не удалось отправить')).finally(() => setBroadcastSending(false));
                    }} className="w-full mt-2 py-2.5 rounded-xl font-semibold text-white disabled:opacity-50 text-sm" style={{ background: primary }}>
                      {broadcastSending ? 'Отправляем...' : broadcastMode === 'all' ? `Отправить всем мастерам (${broadcastTargets.length})` : `Отправить выбранным (${selectedMasterIds.length})`}
                    </button>
                  </div>
                )}
                {ownerNotifications.length === 0 ? (
                  <p className={`text-sm ${sub} text-center py-8`}>Нет уведомлений</p>
                ) : ownerNotifications.map(n => (
                  <div key={n.id} onClick={() => markNotificationRead(n.id)} className={`${glass} rounded-xl p-3 cursor-pointer border-l-2`} style={{ borderLeftColor: n.read ? 'transparent' : primary }}>
                    <p className="text-sm">{n.message}</p>
                    <p className={`text-xs ${sub} mt-1`}>{n.createdAt.toLocaleTimeString('ru', { hour: '2-digit', minute: '2-digit' })}</p>
                  </div>
                ))}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ ADD EXPENSE в”Ђв”Ђ */}
      <AnimatePresence>
        {showAddExpense && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm relative overflow-hidden`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <AnimatePresence>
                {expenseAdded && (
                  <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -20 }}
                    className="absolute inset-0 flex items-center justify-center z-10"
                    style={{ background: isDark ? 'rgba(14,22,36,0.97)' : 'rgba(255,255,255,0.97)', borderRadius: '1.5rem 1.5rem 0 0' }}>
                    <div className="text-center">
                      <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring', stiffness: 200 }}
                        className="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-3" style={{ background: `${accent}20` }}>
                        <Check size={28} strokeWidth={1.75} style={{ color: accent }} />
                      </motion.div>
                      <div className="font-semibold">Расход добавлен!</div>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Добавить расход</h3>
                <button disabled={budgetSaving} onClick={() => setShowAddExpense(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4">
                <div><label className={`text-xs ${sub} block mb-1`}>Название</label><input className={inputCls} placeholder="Закупка химии..." value={expenseForm.title} onChange={e => setExpenseForm(p => ({ ...p, title: e.target.value }))} /></div>
                <div><label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label><input className={inputCls} type="number" placeholder="0" value={expenseForm.amount} onChange={e => setExpenseForm(p => ({ ...p, amount: e.target.value }))} /></div>
                <div><label className={`text-xs ${sub} block mb-1`}>Категория</label><select className={selectCls} value={expenseForm.category} onChange={e => setExpenseForm(p => ({ ...p, category: e.target.value }))}>{EXPENSE_CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}</select></div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория услуги</label>
                  <select className={selectCls} value={expenseForm.resourceGroup} onChange={e => setExpenseForm(p => ({ ...p, resourceGroup: e.target.value as '' | 'wash' | 'detailing' | 'general' }))}>
                    <option value="">Без копилки</option>
                    <option value="general">Общая копилка</option>
                    <option value="wash">Автомойка</option>
                    <option value="detailing">Детейлинг</option>
                  </select>
                  {expenseForm.resourceGroup && !['Зарплата', 'Зарплаты'].includes(expenseForm.category) && (
                    <p className="text-[11px] mt-1.5" style={{ color: accent }}>Списание из копилки {resourceGroupLabel(expenseForm.resourceGroup)}</p>
                  )}
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                  <input className={inputCls} type="date" value={toISODate(expenseForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setExpenseForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                  {expenseForm.date && (!/^\d{2}\.\d{2}\.\d{4}$/.test(expenseForm.date) || parseFlexibleDate(expenseForm.date) === null) && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
                <div><label className={`text-xs ${sub} block mb-1`}>Примечание</label><input className={inputCls} placeholder="Необязательно..." value={expenseForm.note} onChange={e => setExpenseForm(p => ({ ...p, note: e.target.value }))} /></div>
              </div>
              <button onClick={handleAddExpense} disabled={expenseAdded || budgetSaving || !expenseForm.title.trim() || !expenseForm.amount || !expenseForm.date || !/^\d{2}\.\d{2}\.\d{4}$/.test(expenseForm.date) || parseFlexibleDate(expenseForm.date) === null} className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: '#FF6B6B' }}>Добавить расход</button>
            </motion.div>
          </motion.div>
        )}

        {/* в”Ђв”Ђ PIGGY BANK WITHDRAW MODAL (единая форма «Снять на расходы») в”Ђв”Ђ */}
        {showPiggyWithdraw && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[92vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Снять на расходы</h3>
                <button onClick={() => setShowPiggyWithdraw(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4">
                <div>
                  <label className={`text-xs ${sub} block mb-1.5`}>Откуда взял</label>
                  <div className="grid grid-cols-2 gap-2">
                    {([
                      { value: 'piggy', label: '🏦 Из копилки' },
                      { value: 'own', label: '💰 Свои деньги' },
                    ] as const).map(opt => {
                      const active = piggyWithdrawSource === opt.value;
                      return (
                        <button key={opt.value} type="button" onClick={() => {
                            setPiggyWithdrawSource(opt.value);
                            if (opt.value === 'own') {
                              setPiggyWithdrawForm(p => p.spentById === '__custom' ? { ...p, spentById: '', spentByName: '' } : p);
                            }
                          }}
                          className={`rounded-xl py-2.5 text-sm font-medium transition-colors ${active ? '' : `${glass} ${sub}`}`}
                          style={active ? { background: `${primary}25`, color: primary } : {}}>
                          {opt.label}
                        </button>
                      );
                    })}
                  </div>
                  <div className={`text-[11px] ${sub} mt-1`}>
                    {piggyWithdrawSource === 'piggy'
                      ? 'Списание из баланса копилки · к зарплате не относится'
                      : 'Сумма покупки появится в долге копилки'}
                  </div>
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1.5`}>Копилка</label>
                  <div className="grid grid-cols-3 gap-2">
                    {([
                      { value: 'detailing', label: '✨ Детейлинг' },
                      { value: 'wash', label: '🚗 Мойка' },
                      { value: 'general', label: '📦 Общая' },
                    ] as const).map(opt => {
                      const active = piggyWithdrawForm.target === opt.value;
                      return (
                        <button key={opt.value} type="button" aria-pressed={active} onClick={() => setPiggyWithdrawForm(p => ({ ...p, target: opt.value }))}
                          className={`rounded-xl py-2.5 text-sm font-medium transition-colors ${active ? '' : `${glass} ${sub}`}`}
                          style={active ? { background: `${primary}25`, color: primary } : {}}>
                          {opt.label}
                        </button>
                      );
                    })}
                  </div>
                </div>
                {/* Кто взял (необязательно) */}
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>{piggyWithdrawSource === 'own' ? 'Кто оплатил' : 'Кто взял'}</label>
                  <select className={selectCls} value={piggyWithdrawForm.spentById} onChange={e => setPiggyWithdrawForm(p => ({ ...p, spentById: e.target.value, spentByName: e.target.value !== '__custom' ? '' : p.spentByName }))}>
                    <option value="">{piggyWithdrawSource === 'own' ? 'Я оплатил своими' : 'Не указывать'}</option>
                    {workers.map(w => (
                      <option key={w.id} value={w.id}>{w.name} · {w.role === 'worker' ? 'Мастер' : w.role === 'admin' ? 'Админ' : w.role === 'accountant' ? 'Бухгалтер' : w.role}</option>
                    ))}
                    {staffProfile && !workers.some(w => w.id === staffProfile.id) && (
                      <option value={staffProfile.id}>{staffProfile.name} · Владелец (я)</option>
                    )}
                    {piggyWithdrawSource === 'piggy' && <option value="__custom">Другой (вписать имя)</option>}
                  </select>
                  <div className={`text-[11px] ${sub} mt-1`}>
                    {piggyWithdrawSource === 'own'
                      ? 'Выбранному человеку можно будет вернуть деньги из копилки'
                      : 'Необязательно · будет видно в истории снятий'}
                  </div>
                </div>
                {piggyWithdrawForm.spentById === '__custom' && (
                  <div><label className={`text-xs ${sub} block mb-1`}>Имя</label><input className={inputCls} placeholder="Например: Иван" value={piggyWithdrawForm.spentByName} onChange={e => setPiggyWithdrawForm(p => ({ ...p, spentByName: e.target.value }))} /></div>
                )}
                {/* На что */}
                <div><label className={`text-xs ${sub} block mb-1`}>На что</label><input className={inputCls} placeholder="Например: Пленка PPF / Ремонт оборудования" value={piggyWithdrawForm.name} onChange={e => setPiggyWithdrawForm(p => ({ ...p, name: e.target.value }))} /></div>
                {/* Сумма */}
                <div><label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label><input className={inputCls} type="text" inputMode="decimal" placeholder="0" value={piggyWithdrawForm.amount} onChange={e => setPiggyWithdrawForm(p => ({ ...p, amount: e.target.value }))} /></div>
                {/* Категория (необязательно, для отчёта расходов) */}
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория</label>
                  <select className={selectCls} value={piggyWithdrawCategory} onChange={e => setPiggyWithdrawCategory(e.target.value)}>
                    <option value="">Автоматически (Материалы / Прочее)</option>
                    {EXPENSE_CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                {/* Примечание */}
                <div><label className={`text-xs ${sub} block mb-1`}>Примечание</label><input className={inputCls} placeholder="Необязательно..." value={piggyWithdrawForm.purpose} onChange={e => setPiggyWithdrawForm(p => ({ ...p, purpose: e.target.value }))} /></div>
                {/* Дата */}
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                  <input className={inputCls} type="date" value={toISODate(piggyWithdrawForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setPiggyWithdrawForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                  {piggyWithdrawForm.date && (!/^\d{2}\.\d{2}\.\d{4}$/.test(piggyWithdrawForm.date) || parseFlexibleDate(piggyWithdrawForm.date) === null) && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
              </div>
              <button onClick={handlePiggyWithdraw} disabled={!piggyWithdrawForm.name || !isValidAmountInput(piggyWithdrawForm.amount) || !piggyWithdrawForm.date || !/^\d{2}\.\d{2}\.\d{4}$/.test(piggyWithdrawForm.date) || parseFlexibleDate(piggyWithdrawForm.date) === null || (piggyWithdrawForm.spentById === '__custom' && !piggyWithdrawForm.spentByName.trim()) || piggyWithdrawSubmitting}
                className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: piggyWithdrawSource === 'own' ? accent : 'var(--status-success)' }}>
                {piggyWithdrawSubmitting ? 'Проводим…' : `${piggyWithdrawSource === 'own' ? 'Провести расход' : 'Снять'} ${isValidAmountInput(piggyWithdrawForm.amount) ? `${parseDecimalInput(piggyWithdrawForm.amount).toLocaleString('ru')} ₽` : ''}`}
              </button>
            </motion.div>
          </motion.div>
        )}

        {/* в”Ђв”Ђ PIGGY BANK ADJUST MODAL в”Ђв”Ђ */}
        {showPiggyAdjust && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">
                  Изменить сумму · {piggyBankLabel(piggyAdjustResourceGroup)}
                </h3>
                <button onClick={() => setShowPiggyAdjust(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className={`text-sm mb-4 p-3 rounded-xl ${glass} flex justify-between`}>
                <span className={sub}>Баланс на выбранную дату</span>
                <span className="font-semibold" style={{ color: piggyAdjustBalance !== null && piggyAdjustBalance < 0 ? '#FF6B6B' : accent }}>
                  {piggyAdjustBalanceLabel === undefined ? '—' : `${piggyAdjustBalanceLabel} ₽`}
                </span>
              </div>
              <div className="space-y-3 mb-4">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Новая сумма (₽)</label>
                  <input className={inputCls} type="text" inputMode="decimal" placeholder="0" value={piggyAdjustNewBalance} onChange={e => setPiggyAdjustForm(p => ({ ...p, newBalance: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                  <input className={inputCls} type="date" disabled={piggyAdjustSubmitting} value={toISODate(piggyAdjustForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    const date = val ? formatDate(val) : e.target.value;
                    if (date === piggyAdjustForm.date) return;
                    setPiggyAdjustSnapshot(null);
                    setPiggyAdjustForm(p => ({ ...p, date }));
                  }} />
                  {piggyAdjustForm.date && !piggyAdjustDateValid && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
                {piggyAdjustDateValid && piggyAdjustSnapshot === null && <p className={`text-xs ${sub}`}>Загружаем баланс…</p>}
                {piggyAdjustSnapshot && 'error' in piggyAdjustSnapshot && <p role="alert" className="text-xs" style={{ color: '#FF6B6B' }}>{piggyAdjustSnapshot.error}</p>}
                {piggyAdjustPurpose && <p className={`text-xs ${sub}`}>{piggyAdjustPurpose}</p>}
              </div>
              <button onClick={() => { void handlePiggyAdjust(); }} disabled={!piggyAdjustNewBalance || !Number.isFinite(parseDecimalInput(piggyAdjustNewBalance)) || piggyAdjustBalance === null || piggyAdjustSubmitting}
                className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: accent }}>
                {piggyAdjustSubmitting ? 'Сохраняем…' : 'Сохранить'}
              </button>
            </motion.div>
          </motion.div>
        )}
        {/* ── PIGGY BANK DEPOSIT MODAL (внести деньги в копилку) ── */}
        {showPiggyDeposit && (() => {
          const depCurrent = piggyDepositForm.target === 'wash'
            ? (piggyBank?.remainingInPiggyBank ?? 0)
            : (piggyBank?.detailing?.netPiggy ?? 0);
          const depAmount = isValidAmountInput(piggyDepositForm.amount) ? parseDecimalInput(piggyDepositForm.amount) : null;
          return (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
              <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm`}>
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
                <div className="flex justify-between items-center mb-4">
                  <h3 className="font-semibold">Внести в копилку</h3>
                  <button onClick={() => setShowPiggyDeposit(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className="space-y-3 mb-4">
                  {/* Куда внести: мойка или детейлинг */}
                  <div>
                    <label className={`text-xs ${sub} block mb-1.5`}>Куда внести</label>
                    <div className="grid grid-cols-2 gap-2">
                      {([
                        { value: 'wash', label: '🚗 Мойка' },
                        { value: 'detailing', label: '✨ Детейлинг' },
                      ] as const).map(opt => {
                        const active = piggyDepositForm.target === opt.value;
                        return (
                          <button key={opt.value} type="button" onClick={() => setPiggyDepositForm(p => ({ ...p, target: opt.value }))}
                            className={`rounded-xl py-2.5 text-sm font-medium transition-colors ${active ? '' : `${glass} ${sub}`}`}
                            style={active ? { background: `${primary}25`, color: primary } : {}}>
                            {opt.label}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                  <div className={`text-sm p-3 rounded-xl ${glass} flex justify-between`}>
                    <span className={sub}>Сейчас в копилке</span>
                    <span className="font-semibold tabular-nums" style={{ color: depCurrent >= 0 ? 'var(--status-success)' : '#FF6B6B' }}>
                      {depCurrent.toLocaleString('ru')} ₽
                    </span>
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label>
                    <input className={inputCls} type="text" inputMode="decimal" placeholder="0" value={piggyDepositForm.amount}
                      onChange={e => setPiggyDepositForm(p => ({ ...p, amount: e.target.value }))} />
                  </div>
                  <div><label className={`text-xs ${sub} block mb-1`}>Примечание</label><input className={inputCls} placeholder="Например: доложили наличные" value={piggyDepositForm.purpose} onChange={e => setPiggyDepositForm(p => ({ ...p, purpose: e.target.value }))} /></div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Дата внесения</label>
                    <input className={inputCls} type="date" value={toISODate(piggyDepositForm.date)} onChange={e => {
                      const val = parseFlexibleDate(e.target.value);
                      setPiggyDepositForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                    }} />
                    {piggyDepositForm.date && (!/^\d{2}\.\d{2}\.\d{4}$/.test(piggyDepositForm.date) || parseFlexibleDate(piggyDepositForm.date) === null) && (
                      <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                    )}
                  </div>
                </div>
                <button onClick={() => { void handlePiggyDeposit(); }}
                  disabled={!isValidAmountInput(piggyDepositForm.amount) || (depAmount ?? 0) <= 0 || !piggyDepositForm.date || !/^\d{2}\.\d{2}\.\d{4}$/.test(piggyDepositForm.date) || parseFlexibleDate(piggyDepositForm.date) === null || piggyDepositSubmitting}
                  className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: primary }}>
                  {piggyDepositSubmitting ? 'Вносим…' : `Внести${depAmount ? ` ${depAmount.toLocaleString('ru')} ₽` : ''}`}
                </button>
              </motion.div>
            </motion.div>
          );
        })()}
        {pendingPiggyDelete && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <h3 className="font-semibold mb-2">Удалить операцию?</h3>
              <div className={`text-sm ${sub} mb-1`}>{pendingPiggyDelete.label}</div>
              <div className={`text-xs ${sub} mb-4`}>Сумма вернётся в баланс копилки, связанный расход бюджета тоже удалится. Действие необратимо.</div>
              <div className="grid grid-cols-2 gap-2">
                <button onClick={() => setPendingPiggyDelete(null)} disabled={piggyDeleting} className={`py-3 rounded-2xl font-medium ${glass} disabled:opacity-50`}>Отмена</button>
                <button onClick={() => { void handlePiggyDeleteTx(); }} disabled={piggyDeleting} className="py-3 rounded-2xl font-semibold text-white disabled:opacity-50" style={{ background: 'var(--status-danger)' }}>{piggyDeleting ? 'Удаляем…' : 'Удалить'}</button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ ARCHIVES MODAL в”Ђв”Ђ */}
      <AnimatePresence>
        {showArchivesModal && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-black/40" onClick={() => { setShowArchivesModal(false); setSelectedArchive(null); }} />
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`fixed bottom-0 left-0 right-0 z-50 ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[85vh] overflow-y-auto`}>
              <div className="p-4 border-b flex justify-between items-center sticky top-0" style={{ background: isDark ? '#1C1C1F' : '#ffffff', borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto absolute left-1/2 -translate-x-1/2 top-2" />
                <h3 className="font-semibold mt-2">Архив недель</h3>
                <button onClick={() => { setShowArchivesModal(false); setSelectedArchive(null); }} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="p-4 space-y-3">
                {selectedArchive ? (
                  /* Expanded week detail */
                  <div>
                    <button onClick={() => setSelectedArchive(null)} className="flex items-center gap-1 text-sm mb-4" style={{ color: primary }}>
                      <ChevronLeft size={16} strokeWidth={1.75} /> Назад к списку
                    </button>
                    <div className={`${glass} rounded-2xl p-4`}>
                      <div className="text-sm font-medium mb-3">
                        {selectedArchive.weekStart.split('-').reverse().join('.')}  -  {selectedArchive.weekEnd.split('-').reverse().join('.')}
                      </div>
                      <div className="flex justify-between py-2.5 border-b text-sm" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>Выручка</span>
                        <span className="font-semibold" style={{ color: accent }}>+{selectedArchive.totalRevenue.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-2.5 border-b text-sm" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>Доп. доходы</span>
                        <span className="font-semibold" style={{ color: primary }}>+{selectedArchive.totalIncome.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-2.5 border-b text-sm" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>Расходы</span>
                        <span className="font-semibold" style={{ color: '#FF6B6B' }}>-{selectedArchive.totalExpense.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className="flex justify-between py-2.5 border-b text-sm" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>Чистая прибыль</span>
                        <span className="font-semibold" style={{ color: (selectedArchive.totalRevenue + selectedArchive.totalIncome - selectedArchive.totalExpense) >= 0 ? accent : '#FF6B6B' }}>
                          {(selectedArchive.totalRevenue + selectedArchive.totalIncome - selectedArchive.totalExpense).toLocaleString('ru')} ₽
                        </span>
                      </div>
                      <div className="flex justify-between py-2.5 border-b text-sm" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                        <span className={sub}>Баланс копилки</span>
                        <span className="font-semibold" style={{ color: selectedArchive.piggyBankBalance >= 0 ? accent : '#FF6B6B' }}>
                          {selectedArchive.piggyBankBalance >= 0 ? '+' : ''}{selectedArchive.piggyBankBalance.toLocaleString('ru')} ₽
                        </span>
                      </div>
                      <div className="grid grid-cols-3 gap-3 mt-4 text-center">
                        <div className={`${glass} rounded-xl p-3`}>
                          <div className="font-bold text-lg" style={{ color: accent }}>{selectedArchive.bookingCount}</div>
                          <div className={`text-[10px] ${sub}`}>Записей</div>
                        </div>
                        <div className={`${glass} rounded-xl p-3`}>
                          <div className="font-bold text-lg" style={{ color: primary }}>{selectedArchive.incomeCount}</div>
                          <div className={`text-[10px] ${sub}`}>Доходов</div>
                        </div>
                        <div className={`${glass} rounded-xl p-3`}>
                          <div className="font-bold text-lg" style={{ color: '#FF6B6B' }}>{selectedArchive.expenseCount}</div>
                          <div className={`text-[10px] ${sub}`}>Расходов</div>
                        </div>
                      </div>
                    </div>
                  </div>
                ) : (
                  /* Week list */
                  <div className="space-y-2">
                    {piggyBank?.archives && piggyBank.archives.length > 0 ? (
                      [...piggyBank.archives].reverse().map(a => {
                        const profit = a.totalRevenue + a.totalIncome - a.totalExpense;
                        return (
                          <button key={a.id} onClick={() => setSelectedArchive(a)}
                            className={`${glass} rounded-xl p-3 w-full text-left transition active:scale-[0.98] hover:brightness-110`}>
                            <div className="flex justify-between items-start mb-2">
                              <div className="text-sm font-medium">
                                {a.weekStart.split('-').reverse().join('.')}  -  {a.weekEnd.split('-').reverse().join('.')}
                              </div>
                              <ChevronRight size={14} strokeWidth={1.75} className={sub} />
                            </div>
                            <div className="grid grid-cols-4 gap-1 text-center mb-2">
                              <div>
                                <div className="text-[11px]" style={{ color: accent }}>+{a.totalRevenue.toLocaleString('ru')}</div>
                                <div className={`text-[9px] ${sub}`}>Выручка</div>
                              </div>
                              <div>
                                <div className="text-[11px]" style={{ color: primary }}>+{a.totalIncome.toLocaleString('ru')}</div>
                                <div className={`text-[9px] ${sub}`}>Доходы</div>
                              </div>
                              <div>
                                <div className="text-[11px]" style={{ color: '#FF6B6B' }}>-{a.totalExpense.toLocaleString('ru')}</div>
                                <div className={`text-[9px] ${sub}`}>Расходы</div>
                              </div>
                              <div>
                                <div className="text-[11px]" style={{ color: profit >= 0 ? accent : '#FF6B6B' }}>{profit >= 0 ? '+' : ''}{profit.toLocaleString('ru')}</div>
                                <div className={`text-[9px] ${sub}`}>Итог</div>
                              </div>
                            </div>
                            <div className="flex items-center justify-between">
                              <div className={`text-[10px] ${sub}`}>
                                {a.bookingCount} зап. · {a.incomeCount} доходов · {a.expenseCount} расх.
                              </div>
                              <div className="text-[11px] font-semibold" style={{ color: a.piggyBankBalance >= 0 ? accent : '#FF6B6B' }}>
                                🏦 {a.piggyBankBalance.toLocaleString('ru')} ₽
                              </div>
                            </div>
                          </button>
                        );
                      })
                    ) : (
                      <div className={`text-center py-8 text-sm ${sub}`}>Нет архивных записей</div>
                    )}
                  </div>
                )}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ FINANCE PANEL в”Ђв”Ђ */}
      <AnimatePresence>
        {showFinancePanel && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-black/40" onClick={() => setShowFinancePanel(false)} />
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`fixed bottom-0 left-0 right-0 z-50 ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[85vh] overflow-y-auto`}>
              <div className="p-4 border-b flex justify-between items-center sticky top-0" style={{ background: isDark ? '#1C1C1F' : '#ffffff', borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto absolute left-1/2 -translate-x-1/2 top-2" />
                <h3 className="font-semibold mt-2">Финансы</h3>
                <button onClick={() => setShowFinancePanel(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="p-4 space-y-4">
                {/* Сводка */}
                <div className="grid grid-cols-2 gap-3">
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Выручка
                      <EditAmountPencil primary={primary} size={10} title="Выручка считается из записей — скорректировать через доход" onClick={() => { setShowFinancePanel(false); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                    </div>
                    <div className="font-bold text-lg" style={{ color: accent }}>{totalRevenue.toLocaleString('ru')} ₽</div>
                  </div>
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Расходы
                      <EditAmountPencil primary={primary} size={10} title="Изменить сумму — добавить расход" onClick={() => { setShowFinancePanel(false); setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }} />
                    </div>
                    <div className="font-bold text-lg" style={{ color: '#FF6B6B' }}>{totalExpenses.toLocaleString('ru')} ₽</div>
                  </div>
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Доп. доходы
                      <EditAmountPencil primary={primary} size={10} title="Изменить сумму — добавить доход" onClick={() => { setShowFinancePanel(false); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                    </div>
                    <div className="font-bold text-lg" style={{ color: primary }}>{totalIncomes.toLocaleString('ru')} ₽</div>
                  </div>
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs ${sub} mb-1 flex items-center gap-1.5`}>Прибыль
                      <EditAmountPencil primary={primary} size={10} title="Прибыль считается автоматически — скорректировать через доход" onClick={() => { setShowFinancePanel(false); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                    </div>
                    <div className="font-bold text-lg" style={{ color: profit >= 0 ? accent : '#FF6B6B' }}>
                      {Math.abs(profit).toLocaleString('ru')} ₽{profit < 0 ? ' (убыток)' : ''}
                    </div>
                  </div>
                </div>

                {/* Копилка */}
                <div className={`${glass} rounded-2xl p-3 flex items-center justify-between cursor-pointer`} onClick={() => { setShowFinancePanel(false); setPage('piggy-bank'); }}>
                  <div className="flex items-center gap-2">
                    <PiggyBank size={18} strokeWidth={1.75} style={{ color: accent }} />
                    <span className="text-sm font-medium flex items-center gap-1.5">Копилка
                      <EditAmountPencil primary={primary} size={10} title="Изменить сумму копилки" onClick={() => { setShowFinancePanel(false); setPage('piggy-bank'); }} />
                    </span>
                  </div>
                  <div className="font-bold text-sm" style={{ color: piggyBankBalance >= 0 ? accent : '#FF6B6B' }}>
                    {piggyBank ? `${piggyBankBalance.toLocaleString('ru')} ₽` : piggyBankLoading ? '…' : 'Нет данных'}
                  </div>
                </div>

                {/* Кнопки действий */}
                <div className="grid grid-cols-2 gap-3">
                  <button onClick={() => { setShowFinancePanel(false); setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }}
                    className="flex flex-col items-center gap-2 p-4 rounded-2xl text-center"
                    style={{ background: 'rgba(255,107,107,0.12)' }}>
                    <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: 'rgba(255,107,107,0.2)' }}>
                      <DollarSign size={20} strokeWidth={1.75} style={{ color: '#FF6B6B' }} />
                    </div>
                    <span className="text-sm font-medium" style={{ color: '#FF6B6B' }}>Добавить расход</span>
                  </button>
                  <button onClick={() => { setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }}
                    className="flex flex-col items-center gap-2 p-4 rounded-2xl text-center"
                    style={{ background: `${primary}12` }}>
                    <div className="w-10 h-10 rounded-xl flex items-center justify-center" style={{ background: `${primary}20` }}>
                      <TrendingUp size={20} strokeWidth={1.75} style={{ color: primary }} />
                    </div>
                    <span className="text-sm font-medium" style={{ color: primary }}>Добавить доход</span>
                  </button>
                </div>

                {/* РАСХОДЫ */}
                {expenses.length > 0 && (
                  <div>
                    <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>РАСХОДЫ</div>
                    <div className="space-y-2">
                      {expenses.slice(0, 5).map(e => (
                        <div key={e.id} className={`${glass} rounded-xl p-3 flex justify-between items-center`}>
                          <div>
                            <div className="text-sm font-medium">{e.title}</div>
                            <div className={`text-xs ${sub}`}>{e.category} · {e.date}</div>
                            {e.isDebtRepayment && <div className={`text-xs ${sub}`}>{DEBT_REPAYMENT_NOTE}</div>}
                          </div>
                          <div className="flex items-center gap-2">
                            <div className="font-semibold text-sm" style={{ color: '#FF6B6B' }}>-{e.amount.toLocaleString('ru')} ₽</div>
                            {(session?.role === 'owner' || session?.role === 'accountant') && (
                              <button
                                onClick={() => openEditExpense(e)}
                                className={`p-1.5 rounded-lg ${glass}`}
                                title="Редактировать расход"
                              >
                                <Edit3 size={13} strokeWidth={1.75} className={sub} />
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* ДОХОДЫ */}
                {incomes.length > 0 && (
                  <div>
                    <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>ДОХОДЫ</div>
                    <div className="space-y-2">
                      {incomes.slice(0, 5).map(i => (
                        <div key={i.id} className={`${glass} rounded-xl p-3 flex justify-between items-center`}>
                          <div>
                            <div className="text-sm font-medium">{i.source}</div>
                            <div className={`text-xs ${sub}`}>{i.date}{i.note ? ` · ${i.note}` : ''}</div>
                          </div>
                          <div className="flex items-center gap-2">
                            <div className="font-semibold text-sm" style={{ color: primary }}>+{i.amount.toLocaleString('ru')} ₽</div>
                            {session?.role === 'owner' && (
                              <button
                                onClick={() => openEditIncome(i)}
                                className={`p-1.5 rounded-lg ${glass}`}
                                title="Редактировать доход"
                              >
                                <Edit3 size={13} strokeWidth={1.75} className={sub} />
                              </button>
                            )}
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ ADD INCOME в”Ђв”Ђ */}
      <AnimatePresence>
        {showAddIncome && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Добавить доход</h3>
                <button disabled={budgetSaving} onClick={() => { setShowAddIncome(false); setIncomeForm({ amount: '', source: '', note: '', date: todayLabel, resourceGroup: '' }); }} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label>
                  <input className={inputCls} type="number" placeholder="0" value={incomeForm.amount} onChange={e => setIncomeForm(p => ({ ...p, amount: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Источник / описание</label>
                  <input className={inputCls} placeholder="Аренда, продажа товара..." value={incomeForm.source} onChange={e => setIncomeForm(p => ({ ...p, source: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория услуги</label>
                  <select className={selectCls} value={incomeForm.resourceGroup} onChange={e => setIncomeForm(p => ({ ...p, resourceGroup: e.target.value as '' | 'wash' | 'detailing' | 'general' }))}>
                    <option value="">Без копилки</option>
                    <option value="general">Общая копилка</option>
                    <option value="wash">Автомойка</option>
                    <option value="detailing">Детейлинг</option>
                  </select>
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                  <input className={inputCls} type="date" value={toISODate(incomeForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setIncomeForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                  {incomeForm.date && !parseFlexibleDate(incomeForm.date) && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Примечание</label>
                  <input className={inputCls} placeholder="Необязательно" value={incomeForm.note} onChange={e => setIncomeForm(p => ({ ...p, note: e.target.value }))} />
                </div>
              </div>
              <button
                onClick={async () => {
                  if (budgetSaving || !incomeForm.amount || !incomeForm.source.trim()) return;
                  if (!incomeForm.date || !parseFlexibleDate(incomeForm.date)) return;
                  try {
                    setBudgetSaving(true);
                    await addIncome({ amount: Number(incomeForm.amount), source: incomeForm.source.trim(), note: incomeForm.note.trim() || undefined, date: incomeForm.date, resourceGroup: incomeForm.resourceGroup, clientRequestId: incomeRequestId.current });
                    incomeRequestId.current = newPayRequestId();
                    reloadFinance();
                    setShowAddIncome(false);
                    setIncomeForm({ amount: '', source: '', note: '', date: todayLabel, resourceGroup: '' });
                    setBottomToast(`Доход "${incomeForm.source.trim()}" добавлен на сумму ${Number(incomeForm.amount).toLocaleString('ru')} ₽`);
                    setTimeout(() => setBottomToast(null), 4000);
                  } catch (err) {
                    setBottomToast(err instanceof Error ? err.message : 'Не удалось добавить доход');
                    setTimeout(() => setBottomToast(null), 4000);
                  } finally { setBudgetSaving(false); }
                }}
                disabled={budgetSaving || !incomeForm.amount || !incomeForm.source.trim() || !incomeForm.date || !parseFlexibleDate(incomeForm.date)}
                className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50"
                style={{ background: primary }}
              >
                Добавить доход
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ ACTIVE COMPLAINTS в”Ђв”Ђ */}
      <AnimatePresence>
        {showComplaintsWorkerId && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[80vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Активные жалобы</h3>
                <button onClick={() => setShowComplaintsWorkerId(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3">
                {penalties.filter(p => p.workerId === showComplaintsWorkerId && isComplaintActive(p)).map(penalty => {
                  const ownerName = workers.find(w => w.id === penalty.ownerId)?.name || 'Неизвестно';
                  return (
                    <div key={penalty.id} className={`${glass} rounded-xl p-3`}>
                      <div className="font-medium text-sm">{penalty.title}</div>
                      <div className={`text-xs ${sub} mt-1`}>{penalty.reason}</div>
                      <div className={`text-[11px] ${sub} mt-2`}>
                        Выдана: {formatComplaintDate(penalty.createdAt)}
                      </div>
                      <div className={`text-[11px] ${sub}`}>
                        Кем: {ownerName}
                      </div>
                      <div className={`text-[11px] ${sub}`}>
                        Активна до: {formatComplaintDate(penalty.activeUntil)}
                      </div>
                    </div>
                  );
                })}
                {penalties.filter(p => p.workerId === showComplaintsWorkerId && isComplaintActive(p)).length === 0 && (
                  <div className={`text-sm ${sub} text-center py-6`}>Нет активных жалоб</div>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ CREATE CLIENT в”Ђв”Ђ */}
      <AnimatePresence>
        {showCreateClient && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[90vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Новый клиент</h3>
                <button
                  onClick={() => {
                    setShowCreateClient(false);
                    setCreateClientErrors({});
                  }}
                  className={`p-1.5 rounded-lg ${glass}`}
                >
                  <X size={16} strokeWidth={1.75} />
                </button>
              </div>
              <div className="space-y-3 mb-4">
                {[
                  { label: 'Имя', key: 'name', placeholder: 'Иван Иванов', type: 'text' },
                  { label: 'Телефон (необязательно)', key: 'phone', placeholder: '+7 (___) ___-__-__', type: 'tel' },
                  { label: 'Автомобиль', key: 'car', placeholder: 'Lada Vesta', type: 'text' },
                  { label: 'Госномер', key: 'plate', placeholder: 'а123вс777', type: 'text' },
                ].map((field) => (
                  <div key={field.key}>
                    <label className={`text-xs ${sub} block mb-1`}>{field.label}</label>
                    {field.key === 'plate' ? (
                      <div className="flex gap-1.5">
                        <div className="flex flex-col gap-1 shrink-0">
                          {(['russian', 'motorcycle', 'foreign'] as PlateType[]).map((t) => (
                            <button key={t} type="button"
                              className={`text-[10px] px-1.5 py-0.5 rounded ${createClientForm.plateType === t ? 'text-white font-medium' : `${sub}`}`}
                              style={createClientForm.plateType === t ? { background: primary } : {}}
                              onClick={() => setCreateClientForm(p => ({ ...p, plateType: t }))}
                            >{t === 'russian' ? 'Авто' : t === 'motorcycle' ? 'Мото' : 'Ино'}</button>
                          ))}
                        </div>
                        <input
                          className={`${inputCls} flex-1 ${createClientErrors[field.key as keyof typeof createClientErrors] ? 'border-red-400' : ''}`}
                          type={field.type}
                          placeholder={createClientForm.plateType === 'motorcycle' ? '1234ав77' : createClientForm.plateType === 'foreign' ? 'xyz1234' : 'а123вс777'}
                          maxLength={createClientForm.plateType === 'foreign' ? 15 : 9}
                          value={(createClientForm as any)[field.key]}
                          onChange={(event) => {
                            const nextValue = field.key === 'plate' ? normalizePlateInput(event.target.value, createClientForm.plateType) : event.target.value;
                            setCreateClientForm((current) => ({ ...current, [field.key]: nextValue }));
                            setCreateClientErrors((current) => ({ ...current, [field.key]: undefined, general: undefined }));
                          }}
                        />
                      </div>
                    ) : (
                      <input
                        className={`${inputCls} ${createClientErrors[field.key as keyof typeof createClientErrors] ? 'border-red-400' : ''}`}
                        type={field.type}
                        placeholder={field.placeholder}
                        value={(createClientForm as any)[field.key]}
                        onChange={(event) => {
                          const nextValue = event.target.value;
                          setCreateClientForm((current) => ({ ...current, [field.key]: nextValue }));
                          setCreateClientErrors((current) => ({ ...current, [field.key]: undefined, general: undefined }));
                        }}
                      />
                    )}
                    {(field.key === 'name' && createClientErrors.name) && <div className="mt-1 text-xs text-red-500">{createClientErrors.name}</div>}
                    {(field.key === 'phone' && createClientErrors.phone) && <div className="mt-1 text-xs text-red-500">{createClientErrors.phone}</div>}
                    {(field.key === 'car' && createClientErrors.car) && <div className="mt-1 text-xs text-red-500">{createClientErrors.car}</div>}
                    {(field.key === 'plate' && createClientErrors.plate) && <div className="mt-1 text-xs text-red-500">{createClientErrors.plate}</div>}
                  </div>
                ))}
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Заметка</label>
                  <input
                    className={inputCls}
                    placeholder="Внутренняя заметка"
                    value={createClientForm.notes}
                    onChange={(event) => setCreateClientForm((current) => ({ ...current, notes: event.target.value }))}
                  />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Как узнал о нас</label>
                  <select
                    className={selectCls}
                    value={createClientForm.referralSource}
                    onChange={(event) => setCreateClientForm((current) => ({ ...current, referralSource: event.target.value }))}
                  >
                    {REFERRAL_SOURCES.map((source) => (
                      <option key={source.value} value={source.value}>{source.label}</option>
                    ))}
                  </select>
                </div>
                <div className={`rounded-2xl px-3 py-3 text-sm ${glass}`}>
                  После создания откроется форма прошлой записи для истории клиента.
                </div>
                {createClientErrors.general && (
                  <div className="flex items-center gap-2 text-red-500 text-xs"><AlertCircle size={14} strokeWidth={1.75} />{createClientErrors.general}</div>
                )}
              </div>
              <button
                onClick={() => { void handleCreateClient(); }}
                disabled={createClientSaving}
                className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50"
                style={{ background: primary }}
              >
                {createClientSaving ? 'Сохранение...' : 'Создать клиента'}
              </button>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ CREATE BOOKING в”Ђв”Ђ */}
      <AnimatePresence>
        {showCreateBooking && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-black/50" onClick={() => setShowCreateBooking(false)} />
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`fixed inset-x-0 bottom-0 z-50 max-h-[92vh] overflow-y-auto ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-4`}
              style={{ paddingBottom: 'max(1.5rem, env(safe-area-inset-bottom))' }}
            >
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold text-base">Создать запись</h3>
                <button onClick={() => setShowCreateBooking(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4 pb-32">
                <div><label className={`text-xs ${sub} block mb-1`}>Клиент</label><div className="flex gap-1.5 items-center"><input className={`${inputCls} flex-1`} placeholder="Иван Иванов" value={bookingForm.clientName} onChange={e => setBookingForm(p => ({ ...p, clientName: e.target.value }))} /><button type="button" onClick={() => setShowClientSearch(true)} className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold shrink-0" style={{ background: `${primary}20`, color: primary }}>?</button></div></div>
                <div><label className={`text-xs ${sub} block mb-1`}>Телефон (необязательно)</label><input className={inputCls} type="tel" placeholder="+7 (___) ___-__-__" value={bookingForm.clientPhone} onChange={e => setBookingForm(p => ({ ...p, clientPhone: e.target.value }))} /></div>
                {bookingFormClientVehicles.length > 0 && (
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Авто клиента</label>
                    <div className="flex flex-wrap gap-1.5">
                      {bookingFormClientVehicles.map((vehicle, index) => {
                        const isActive = normalizeVehicleInput(vehicle.car || '') === normalizeVehicleInput(bookingForm.car)
                          && normalizePlateInput(vehicle.plate || '', (vehicle.plateType as PlateType) || 'russian') === normalizePlateInput(bookingForm.plate, bookingForm.plateType);
                        return (
                          <button key={index} type="button" onClick={() => setBookingForm(p => ({ ...p, car: vehicle.car || '', plate: vehicle.plate || '', plateType: (vehicle.plateType as PlateType) || 'russian' }))}
                            className={`text-xs px-2.5 py-1.5 rounded-xl border transition hover:opacity-80 ${isActive ? 'text-white font-medium' : `${sub}`}`}
                            style={isActive ? { background: primary, borderColor: primary } : { borderColor: isDark ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.08)' }}>
                            {[vehicle.car, vehicle.plate].filter(Boolean).join(' · ') || 'Авто'}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
                <div className="grid grid-cols-2 gap-2">
                  <div><label className={`text-xs ${sub} block mb-1`}>Автомобиль</label><input className={inputCls} placeholder="Lada Vesta" value={bookingForm.car} onChange={e => setBookingForm(p => ({ ...p, car: e.target.value }))} /></div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Госномер</label>
                    <div className="flex gap-1.5">
                      <div className="flex flex-col gap-1 shrink-0">
                        {(['russian', 'motorcycle', 'foreign'] as PlateType[]).map((t) => (
                          <button key={t} type="button"
                            className={`text-[10px] px-1.5 py-0.5 rounded ${bookingForm.plateType === t ? 'text-white font-medium' : `${sub}`}`}
                            style={bookingForm.plateType === t ? { background: primary } : {}}
                            onClick={() => setBookingForm(p => ({ ...p, plateType: t }))}
                          >{t === 'russian' ? 'Авто' : t === 'motorcycle' ? 'Мото' : 'Ино'}</button>
                        ))}
                      </div>
                      <input className={`${inputCls} flex-1`} maxLength={bookingForm.plateType === 'foreign' ? 15 : 9} placeholder={bookingForm.plateType === 'motorcycle' ? '1234ав77' : bookingForm.plateType === 'foreign' ? 'xyz1234' : 'а123вс777'} value={bookingForm.plate} onChange={e => setBookingForm(p => ({ ...p, plate: normalizePlateInput(e.target.value, p.plateType) }))} />
                    </div>
                  </div>
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Услуга</label>
                  <ServiceSearchSelect
                    value={bookingForm.service}
                    services={services}
                    selectCls={selectCls}
                    inputCls={inputCls}
                    glass={glass}
                    text={text}
                    sub={sub}
                    primary={primary}
                    isDark={isDark}
                    placeholder="Выберите услугу"
                    onCreateNew={handleCreateServiceFromQuery}
                    onChange={(serviceId) => {
                      const svc = services.find(s => s.id === serviceId);
                      setBookingForm(p => {
                        const prevSvc = services.find(s => s.id === p.service);
                        const wasDefaultPrice = p.price === 0 || (prevSvc && p.price === prevSvc.price);
                        return {
                          ...p,
                          service: serviceId,
                          price: wasDefaultPrice ? (svc?.price || 0) : p.price,
                          duration: svc?.duration || 30,
                        };
                      });
                    }}
                  />
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div><label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label><input className={inputCls} type="number" value={numberInputValue(bookingForm.price)} onChange={e => setBookingForm(p => ({ ...p, price: numberFromInput(e.target.value) }))} /></div>
                  <div><label className={`text-xs ${sub} block mb-1`}>Длит. (мин)</label><input className={inputCls} type="number" value={numberInputValue(bookingForm.duration)} onChange={e => setBookingForm(p => ({ ...p, duration: numberFromInput(e.target.value) }))} /></div>
                </div>
                <div><label className={`text-xs ${sub} block mb-1`}>Статус</label><select className={selectCls} value={bookingForm.status} onChange={e => setBookingForm(p => ({ ...p, status: e.target.value as BookingStatus }))}>
                  {OWNER_BOOKING_STATUS_OPTIONS.map((option) => (
                    <option key={option.value} value={option.value}>{option.label}</option>
                  ))}
                </select></div>
                <div className="mb-4">
                  <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                  <input className={inputCls} type="date" value={toISODate(bookingForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setBookingForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                </div>
                <div><label className={`text-xs ${sub} block mb-1`}>Время</label><select className={selectCls} value={bookingForm.time} onChange={e => setBookingForm(p => ({ ...p, time: e.target.value }))}><option value="">--:--</option>{TIME_SLOTS.map(slot => <option key={slot} value={slot}>{slot}</option>)}</select></div>

                <div><label className={`text-xs ${sub} block mb-1`}>{bookingFormLocationLabel}</label><select className={selectCls} value={bookingForm.box} onChange={e => setBookingForm(p => ({ ...p, box: e.target.value }))}>{bookingFormBoxes.map(box => <option key={box.id} value={box.name}>{box.name}</option>)}</select></div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Как узнал о нас</label>
                  <BookingReferralSourceSelect
                    className={selectCls}
                    value={bookingForm.referralSource ?? bookingFormClient?.referralSource ?? ''}
                    onChange={(referralSource) => setBookingForm((form) => ({ ...form, referralSource }))}
                  />
                </div>
                <BookingClientNote
                  inputClassName={inputCls}
                  labelClassName={`text-xs ${sub} block mb-1`}
                  value={bookingFormNote}
                  onChange={(text) => setBookingForm((form) => ({ ...form, noteEdit: { clientId: bookingFormClient?.id, text } }))}
                />
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Повторный визит</span>
                  <input
                    type="checkbox"
                    checked={bookingForm.isRepeatVisit}
                    onChange={(event) => setBookingForm((current) => ({ ...current, isRepeatVisit: event.target.checked }))}
                  />
                </label>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Способ оплаты</label>
                  <select className={selectCls} value={bookingForm.paymentType} onChange={e => setBookingForm(p => ({ ...p, paymentType: e.target.value as 'cash' | 'transfer' | 'invoice' }))}>
                    <option value="cash">Наличные</option>
                    <option value="transfer">Перевод</option>
                    <option value="invoice">По счёту</option>
                  </select>
                </div>
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Оплачено</span>
                  <input
                    type="checkbox"
                    checked={bookingForm.paymentSettled}
                    onChange={(event) => setBookingForm((current) => ({ ...current, paymentSettled: event.target.checked }))}
                  />
                </label>
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Аутсорс</span>
                  <input
                    type="checkbox"
                    checked={bookingForm.isOutsource}
                    onChange={(event) => {
                      const checked = event.target.checked;
                      setBookingForm(p => ({ ...p, isOutsource: checked }));
                    }}
                  />
                </label>
                {bookingForm.isOutsource && (
                  <OutsourcerFields
                    api={outsourcersApi}
                    outsourcerId={bookingForm.outsourcerId}
                    onOutsourcerChange={(id) => setBookingForm(p => ({ ...p, outsourcerId: id }))}
                    amount={bookingForm.outsourceAmount}
                    onAmountChange={(value) => setBookingForm(p => ({ ...p, outsourceAmount: value }))}
                    price={bookingForm.price}
                    inputCls={inputCls}
                    sub={sub}
                  />
                )}
                {(() => {
                  const _svc = services.find(s => s.id === bookingForm.service);
                  const _isFixed = isFixedMasterService(services, _svc?.id, _svc?.name);
                  return (
                <>
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className={`text-xs ${sub} block`}>Назначить мастеров</label>
                    <span className={`text-xs ${sub}`}>{_isFixed ? `Фикс ${formatFixedMasterAmount()}` : `Выбрано: ${bookingWorkers.length}`}</span>
                  </div>
                  <div className="space-y-2 max-h-56 overflow-y-auto">
                    {workers.filter(worker => worker.role === 'worker' || worker.role === 'owner').map(worker => {
                      const assigned = bookingWorkers.find(item => item.id === worker.id);
                      return (
                        <div key={worker.id} className={`${glass} rounded-xl p-3`}>
                          <div className="flex items-center justify-between gap-2">
                            <div className="min-w-0">
                              <div className="text-sm font-medium">{worker.name}</div>
                              <div className={`text-xs ${sub}`}>{worker.specialty || worker.experience || 'Мастер'}</div>
                            </div>
                            <button
                              onClick={() => assigned
                                ? setBookingWorkers(current => current.filter(item => item.id !== worker.id))
                                : setBookingWorkers(current => [...current, { id: worker.id, percent: worker.defaultPercent, payType: 'percent' }])}
                              className="px-3 py-1 rounded-lg text-xs transition-all shrink-0"
                              style={assigned ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                            >
                              {assigned ? 'Выбран' : 'Выбрать'}
                            </button>
                          </div>
                          {assigned && (
                            <div className="flex items-center gap-2 mt-2">
                              {_isFixed ? (
                                <span className={`text-xs font-medium ${sub}`}>{formatFixedMasterAmount()}</span>
                              ) : (
                                <>
                                  <button onClick={() => setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'fixed', fixedAmount: 0 } : item))}
                                    className={`text-xs px-2 py-1 rounded ${assigned.payType === 'fixed' ? 'bg-indigo-600 text-white' : glass}`}>₽</button>
                                  <button onClick={() => setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'percent', fixedAmount: undefined } : item))}
                                    className={`text-xs px-2 py-1 rounded ${assigned.payType === 'percent' ? 'bg-indigo-600 text-white' : glass}`}>%</button>
                                  {assigned.payType === 'fixed' ? (
                                    <input type="number" min={0} value={assigned.fixedAmount ?? ''}
                                      onChange={e => { const r = e.target.value; if (r === '') { setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: undefined } : item)); return; } const n = parseInt(r); if (!isNaN(n)) { setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: Math.max(0, n) } : item)); } }}
                                      className={`flex-1 ${inputCls} py-1.5`} placeholder="сумма" />
                                  ) : (
                                    <>
                                      <span className={`text-xs ${sub}`}>%</span>
                                      <input
                                        type="number"
                                        step="0.00001"
                                        min={0}
                                        max={100}
                                        value={assigned.percent === '' ? '' : assigned.percent}
                                        onChange={e => { const r = e.target.value; if (r === '') { setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }}
                                        onBlur={() => setBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))}
                                        className={`flex-1 ${inputCls} py-1.5`}
                                      />
                                    </>
                                  )}
                                </>
                              )}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
                {bookingForm.service && bookingWorkers.length === 0 && (
                  <div className="flex items-center gap-2 text-amber-600 text-xs rounded-xl px-3 py-2" style={{ background: 'rgba(245,158,11,0.12)' }}>
                    <AlertCircle size={14} strokeWidth={1.75} />Услуга выбрана, но мастер не назначен — запись сохранится без исполнителя
                  </div>
                )}
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3 ${bookingForm.status === 'completed' ? 'opacity-60' : ''}`}>
                  <span>Уведомить мастеров</span>
                  <input
                    type="checkbox"
                    checked={notifyBookingWorkers && bookingForm.status !== 'completed'}
                    disabled={bookingForm.status === 'completed'}
                    onChange={(event) => setNotifyBookingWorkers(event.target.checked)}
                  />
                </label>
                {bookingForm.status === 'completed' && (
                  <div className={`text-xs ${sub} rounded-xl px-3 py-2`}>Для прошлых записей уведомления мастерам не отправляются.</div>
                )}
                </>
                  );
                })()}
              </div>
              <button onClick={handleCreateBooking} className="w-full py-3.5 rounded-2xl font-semibold text-white" style={{ background: primary }}>
                {bookingForm.status === 'completed' ? 'Добавить в историю' : 'Создать запись'}
              </button>
            </motion.div>
          </>
        )}

      </AnimatePresence>

      {/* CLIENT SEARCH MODAL */}
      <AnimatePresence>
        {showClientSearch && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50" onClick={() => setShowClientSearch(false)}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              onClick={(e: React.MouseEvent) => e.stopPropagation()}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl w-full max-w-md max-h-[70vh] flex flex-col`}>
              <div className="p-4 border-b shrink-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="flex justify-between items-center mb-3">
                  <h3 className="font-semibold">Найденные клиенты</h3>
                  <button onClick={() => setShowClientSearch(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className={`text-xs ${sub}`}>
                  {(() => {
                    const q = bookingForm.clientName.trim().toLowerCase();
                    const matches = q ? clients.filter(c => c.name.toLowerCase().includes(q)) : [];
                    return matches.length > 0 ? `Найдено ${matches.length} клиент${matches.length === 1 ? '' : 'ов'}` : 'Введите имя для поиска';
                  })()}
                </div>
              </div>
              <div className="overflow-y-auto p-4 space-y-2">
                {(() => {
                  const q = bookingForm.clientName.trim().toLowerCase();
                  const matches = q ? clients.filter(c => c.name.toLowerCase().includes(q)) : [];
                  return matches.length > 0 ? matches.map(client => (
                    <button key={client.id} type="button" onClick={() => {
                      const mainVehicle = ownerClientMainVehicle(client.id);
                      setBookingForm(p => ({ ...p, clientId: client.id, clientName: client.name, clientPhone: client.phone, car: mainVehicle?.car || client.car || '', plate: mainVehicle?.plate || client.plate || '', plateType: ((mainVehicle?.plateType || client.plateType) as PlateType) || 'russian' }));
                      setShowClientSearch(false);
                    }}
                      className={`w-full text-left ${glass} rounded-2xl p-4 transition hover:opacity-80`}>
                      <div className="font-medium text-sm">{client.name}</div>
                      <div className={`text-xs ${sub} mt-0.5`}>{client.phone}</div>
                      {(() => {
                        const clientVehicles = ownerClientVehicles(client.id);
                        return clientVehicles.length > 0 ? (
                          <div className={`text-xs ${sub} mt-0.5`}>
                            {clientVehicles.map((vehicle, vehicleIndex) => (
                              <div key={vehicleIndex}>{[vehicle.car, vehicle.plate].filter(Boolean).join(' • ') || 'Авто'}</div>
                            ))}
                          </div>
                        ) : null;
                      })()}
                    </button>
                  )) : (
                    <div className={`text-sm ${sub} text-center py-8`}>
                      {q ? 'Ничего не найдено' : 'Начните вводить имя клиента'}
                    </div>
                  );
                })()}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* BOOKING DETAIL MODAL */}
      <AnimatePresence>
        {showBookingDetail && selectedBooking && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[85vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Запись</h3>
                <button onClick={() => { setShowBookingDetail(false); setOwnerBookingEditMode(null); setOwnerBookingEditError(null); }} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3">
                {/* Info card */}
                <div className={`${glass} rounded-2xl p-4`}>
                  <div className="flex justify-between items-start mb-2">
                    <div className="flex items-center gap-1.5 min-w-0">
                      <div className="font-medium text-sm">{selectedBooking.clientName || 'Клиент без имени'}</div>
                      <SourceBadge source={selectedBooking.source} />
                      {selectedBooking.isRepeatVisit && (
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный визит</span>
                      )}
                    </div>
                    <span className={`text-xs px-2 py-1 rounded-full ${ownerStatusBadge(selectedBooking.status)}`}>{ownerStatusLabel(selectedBooking.status)}</span>
                  </div>
                  <div className={`text-xs ${sub} mb-2`}>{selectedBooking.service} вЂў {selectedBooking.date} вЂў {selectedBooking.time}</div>
                  {selectedBooking.referralSource && (
                    <div className={`text-xs ${sub} mb-2`}>Откуда узнал: {selectedBooking.referralSource}</div>
                  )}
                  {(() => {
                    const additionalTotal = (selectedBooking.additionalServices || []).reduce((s, as) => s + (as.priceMode === 'subtract' ? 0 : as.price), 0);
                    const legacyServicesTotal = (selectedBooking.services || []).reduce((s, svc) => s + svc.price, 0);
                    const baseServicePrice = Math.max(0, selectedBooking.price - additionalTotal - legacyServicesTotal);
                    return (
                    <>
                  <div className="grid grid-cols-2 gap-2 text-sm">
                    <div className={`${isDark ? 'bg-white/5' : 'bg-white/60'} rounded-xl p-2`}>
                      <div className={`text-[11px] ${sub}`}>Услуга</div>
                      <div>{selectedBooking.service}</div>
                      <div className="font-semibold">{baseServicePrice.toLocaleString('ru')} ₽</div>
                    </div>
                    <div className={`${isDark ? 'bg-white/5' : 'bg-white/60'} rounded-xl p-2`}>
                      <div className={`text-[11px] ${sub}`}>Оплата</div>
                      <div>{selectedBooking.paymentSettled ? (selectedBooking.paymentType === 'cash' ? 'Наличные' : selectedBooking.paymentType === 'transfer' ? 'Перевод' : 'По счёту') : 'Не оплачено'}</div>
                    </div>
                    <div className={`${isDark ? 'bg-white/5' : 'bg-white/60'} rounded-xl p-2`}>
                      <div className={`text-[11px] ${sub}`}>Авто</div>
                      <div>{selectedBooking.car || 'Не указано'}</div>
                    </div>
                    <div className={`${isDark ? 'bg-white/5' : 'bg-white/60'} rounded-xl p-2`}>
                      <div className={`text-[11px] ${sub}`}>Номер</div>
                      <div>{selectedBooking.plate || 'Не указан'}</div>
                    </div>
                  </div>
                  <div className="mt-2 space-y-1 text-xs">
                    <div className={sub}>Бокс: {selectedBooking.box || 'Не выбран'}</div>
                    <div className={sub}>Длительность: {selectedBooking.duration} мин</div>
                    <div className={sub}>Мастера: {selectedBooking.workers.length ? selectedBooking.workers.map(w => {
                      const _fixed = isFixedMasterService(services, selectedBooking?.serviceId, selectedBooking?.service);
                      if (_fixed) return `${w.workerName} · фикс ${formatFixedMasterAmount()}`;
                      if (w.payType === 'fixed') return `${w.workerName} · ${(w.fixedAmount || 0).toLocaleString('ru')} ₽`;
                      const _addTotal = (selectedBooking.additionalServices || []).reduce((s: number, as: any) => s + (as.priceMode === 'subtract' ? 0 : Number(as.price) || 0), 0);
                      const _legacyTotal = (selectedBooking.services || []).reduce((s: number, svc: any) => s + (Number(svc.price) || 0), 0);
                      const _base = Math.max(0, (Number(selectedBooking.price) || 0) - _addTotal - _legacyTotal - bookingMainOutsource(selectedBooking));
                      const _svcSettings = services.find(s => s.id === selectedBooking.serviceId);
                      const _earned = mainWorkerEarned(_base, _svcSettings, selectedBooking.workers, w.workerId);
                      return `${w.workerName} ${w.percent === '' ? 0 : w.percent}% · ${_earned.toLocaleString('ru')} ₽`;
                    }).join(', ') : 'Не назначены'}</div>
                    {selectedBooking.workers.length === 0 && !selectedBooking.isOutsource && selectedBooking.status !== 'cancelled' && (
                      <div className="flex items-center gap-2 text-amber-600 text-xs rounded-xl px-3 py-2 mt-1" style={{ background: 'rgba(245,158,11,0.12)' }}>
                        <AlertCircle size={14} strokeWidth={1.75} className="shrink-0" />
                        <span>Напоминание: услуга «{selectedBooking.service}» назначена, но мастер не выбран. Назначьте исполнителя кнопкой «Мастера» ниже.</span>
                      </div>
                    )}
                    {selectedBooking.status !== 'cancelled' && (
                      <BookingOutsourceEditor
                        api={outsourcersApi}
                        booking={selectedBooking}
                        onSave={async (patch) => {
                          const updated = await updateBooking(selectedBooking.id, patch);
                          setSelectedBooking((current) => current?.id === updated.id ? updated : current);
                        }}
                        inputCls={inputCls}
                        sub={sub}
                        primary={primary}
                      />
                    )}
                    <div className={sub}>Телефон: {selectedBooking.clientPhone || 'Не указан'}</div>
                    <div className={sub}>Комментарий: {selectedBooking.notes?.trim() || 'Нет'}</div>
                    {isRefusalStatus(selectedBooking.status) && (() => {
                      const live = bookings.find((b) => b.id === selectedBooking.id) || selectedBooking;
                      return (
                        <div className="text-red-500">
                          Причина отмены: {cancelReasonLabel(live.cancelReason || (live.status === 'no_show' ? 'no_show' : ''))}
                          {live.cancelComment?.trim() ? ` — ${live.cancelComment.trim()}` : ''}
                        </div>
                      );
                    })()}
                  </div>
                  {((selectedBooking.services && selectedBooking.services.length > 0) || (selectedBooking.additionalServices && selectedBooking.additionalServices.length > 0)) && (
                    <div className="mt-3 pt-3 border-t" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }}>
                      <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>ДОП. УСЛУГИ</div>
                      {selectedBooking.additionalServices && selectedBooking.additionalServices.map(as => (
                        <div key={as.id} className="py-2 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                          <div className="flex justify-between items-center text-sm">
                            <span className="font-medium">{as.name}</span>
                            <span className={`font-semibold ${as.priceMode === 'subtract' ? 'text-red-500' : ''}`}>{as.priceMode === 'subtract' ? '- ' : ''}{as.price.toLocaleString('ru')} ₽</span>
                          </div>
                          {as.isOutsource ? (
                            <div className="flex justify-between items-center mt-1">
                              <span className={`text-xs ${sub}`}>Аутсорс · аутсорсеру</span>
                              <span className="text-xs font-medium text-red-500">- {(as.outsourceAmount || 0).toLocaleString('ru')} ₽</span>
                            </div>
                          ) : (
                            as.workers.map(w => {
                              const earned = dopWorkerEarned(as.price, w, as.workers);
                              return (
                                <div key={w.workerId} className="flex justify-between items-center mt-1">
                                  <span className={`text-xs ${sub}`}>{w.workerName} · {w.payType === 'fixed' ? `${(w.fixedAmount || 0).toLocaleString('ru')} ₽` : `${w.percent}%`}</span>
                                  <span className="text-xs font-medium text-green-500">+{earned.toLocaleString('ru')} ₽</span>
                                </div>
                              );
                            })
                          )}
                          <button onClick={async () => { try { const updated = await removeBookingAdditionalService(selectedBooking.id, as.id); setSelectedBooking(updated); } catch { setBottomToast('Не удалось удалить допуслугу'); setTimeout(() => setBottomToast(null), 4000); } }} className="text-xs text-red-500 mt-1">
                            Удалить
                          </button>
                          <button onClick={() => handleOpenOwnerEditAsvc(as)} className="text-xs mt-1 ml-2" style={{ color: primary }}>
                            Изменить
                          </button>
                        </div>
                      ))}
                      {selectedBooking.services && selectedBooking.services.filter(s => !selectedBooking.additionalServices?.find(as => as.serviceId === s.serviceId && as.name === s.name)).map((s, i) => (
                        <div key={`legacy-${i}`} className="py-2 border-b last:border-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.05)' : 'rgba(0,0,0,0.05)' }}>
                          <div className="flex justify-between items-center text-sm">
                            <span className="font-medium">{s.name}</span>
                            <span className="font-semibold">{s.price.toLocaleString('ru')} ₽</span>
                          </div>
                          {selectedBooking.workers.length > 0 && selectedBooking.workers.map(w => {
                            const earned = dopWorkerEarned(s.price, { payType: w.payType, fixedAmount: w.fixedAmount, percent: w.percent });
                            return (
                              <div key={w.workerId} className="flex justify-between items-center mt-1">
                                <span className={`text-xs ${sub}`}>{w.workerName} · {w.payType === 'fixed' ? `${(w.fixedAmount || 0).toLocaleString('ru')} ₽` : `${w.percent}%`}</span>
                                <span className="text-xs font-medium text-green-500">+{earned.toLocaleString('ru')} ₽</span>
                              </div>
                            );
                          })}
                        </div>
                      ))}
                      <div className="flex justify-between items-center pt-3 mt-1 border-t" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }}>
                        <span className="text-sm font-semibold">Итоговая сумма</span>
                        <span className="text-base font-bold" style={{ color: primary }}>{selectedBooking.price.toLocaleString('ru')} ₽</span>
                      </div>
                      <div className={`text-xs ${sub} mt-1 space-y-0.5`}>
                        <div className="flex justify-between"><span>Базовая услуга «{selectedBooking.service}»</span><span>{baseServicePrice.toLocaleString('ru')} ₽</span></div>
                        {(selectedBooking.additionalServices || []).map(as => (
                          <div key={as.id} className="flex justify-between"><span className={as.priceMode === 'subtract' ? 'text-red-500' : ''}>{as.priceMode === 'subtract' ? '- ' : '+ '}{as.name}{as.isOutsource ? ' (аутсорс)' : ''}</span><span>{as.priceMode === 'subtract' ? '- ' : ''}{as.price.toLocaleString('ru')} ₽</span></div>
                        ))}
                        {(selectedBooking.services || []).filter(s => !selectedBooking.additionalServices?.find(as => as.serviceId === s.serviceId && as.name === s.name)).map((s, i) => (
                          <div key={`legacy-${i}`} className="flex justify-between"><span>+ {s.name}</span><span>{s.price.toLocaleString('ru')} ₽</span></div>
                        ))}
                      </div>
                    </div>
                  )}
                    </>
                    );
                  })()}
                </div>

                {/* Движение денег по записи (видно и из копилки при клике на операцию) */}
                <div className={`${glass} rounded-2xl p-4`}>
                  <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-2`}>Движение денег</div>
                  {piggyBookingSplitLoading || (!piggyBookingSplit && showBookingDetail && selectedBooking) ? (
                    <div className={`text-xs ${sub}`}>{piggyBookingSplitLoading ? 'Загрузка распределения...' : 'Загрузка...'}</div>
                  ) : piggyBookingSplit ? (
                    <div className="space-y-1.5 text-xs">
                      <div className="flex justify-between"><span className={sub}>Цена записи</span><span className="font-semibold">{piggyBookingSplit.price.toLocaleString('ru')} ₽</span></div>
                      <div className="flex justify-between"><span className={sub}>Основная услуга</span><span>{piggyBookingSplit.mainPrice.toLocaleString('ru')} ₽</span></div>
                      {piggyBookingSplit.additionalServices.map(a => (
                        <div key={`bm-${a.name}-${a.price}`} className="flex justify-between">
                          <span className={sub}>+ {a.name}{a.priceMode === 'subtract' ? ' (вычет)' : ''}{a.isOutsource ? ' (аутсорс)' : ''}</span>
                          <span>{a.priceMode === 'subtract' ? '-' : ''}{a.price.toLocaleString('ru')} ₽</span>
                        </div>
                      ))}
                      <div className="flex justify-between"><span className={sub}>− Материалы</span><span>−{piggyBookingSplit.materialsCost.toLocaleString('ru')} ₽</span></div>
                      <div className="flex justify-between"><span className={sub}>Выручка (нетто)</span><span className="font-semibold">{piggyBookingSplit.net.toLocaleString('ru')} ₽</span></div>
                      {piggyBookingSplit.subtractTotal > 0 && (
                        <div className="flex justify-between"><span className={sub}>− Доп. услуги (вычет)</span><span>−{piggyBookingSplit.subtractTotal.toLocaleString('ru')} ₽</span></div>
                      )}
                      <div className="flex justify-between border-t border-white/10 pt-1"><span className={sub}>База расчёта</span><span className="font-semibold">{piggyBookingSplit.splitBase.toLocaleString('ru')} ₽</span></div>
                      <div className={`text-[10px] font-semibold uppercase tracking-wide pt-2 ${sub}`}>Кому и куда пошло</div>
                      {piggyBookingSplit.workers.map(w => {
                        const how = w.overrideEarned !== null && w.overrideEarned !== undefined
                          ? 'вручную'
                          : w.payType === 'fixed'
                            ? `фикс ${(w.fixedAmount ?? 0).toLocaleString('ru')} ₽`
                            : `${w.percent}% от базы`;
                        return (
                          <button key={`bm-w-${w.linkId}`} onClick={() => gotoWorkerSalary(w.workerId)} className="flex justify-between w-full text-left hover:opacity-80">
                            <span className={`${sub} truncate`}>· {w.workerName} ({how})</span>
                            <span className="font-medium shrink-0" style={{ color: '#6366F1' }}>{mainServicePay(piggyBookingSplit, w).toLocaleString('ru')} ₽</span>
                          </button>
                        );
                      })}
                      {piggyBookingSplit.asvcWorkers.map(w => (
                        <button key={`bm-aw-${w.linkId}`} onClick={() => gotoWorkerSalary(w.workerId)} className="flex justify-between w-full text-left hover:opacity-80">
                          <span className={`${sub} truncate`} title={`Мастер доп. услуги: ${w.workerName} — ${w.additionalServiceName}`}>
                            · {w.workerName} — «{w.additionalServiceName}»{w.payType === 'fixed' ? ` (фикс ${(w.fixedAmount ?? 0).toLocaleString('ru')} ₽)` : ` (${w.percent}%)`}
                          </span>
                          <span className="font-medium shrink-0" style={{ color: '#6366F1' }}>{w.earned.toLocaleString('ru')} ₽</span>
                        </button>
                      ))}
                      {(() => {
                        const asvcPiggyTotal = piggyBookingSplit.asvcPiggyDeposits.reduce((s, d) => s + (d.amount || 0), 0);
                        const mainPiggyDeposit = Math.max(0, piggyBookingSplit.piggyDeposit - asvcPiggyTotal);
                        const piggyHow = piggyBookingSplit.piggyPayType === 'rest'
                          ? ' (весь остаток)'
                          : piggyBookingSplit.piggyPayType === 'fixed'
                            ? ` (фикс ${(piggyBookingSplit.piggyPayValue ?? 0).toLocaleString('ru')} ₽)`
                            : piggyBookingSplit.piggyPayType === 'percent'
                              ? ` (${piggyBookingSplit.piggyPayValue ?? 0}% от базы)`
                              : piggyBookingSplit.piggyPayType === 'none'
                                ? ' (нет)'
                                : ' (24%)';
                        return (
                          <>
                            <button className="flex justify-between w-full text-left hover:opacity-80" onClick={() => gotoPiggyBank()}>
                              <span className={`${sub} truncate`}>· в {piggyBankLabel(piggyBookingSplit.piggyTarget)}{piggyHow}</span>
                              <span className="font-medium shrink-0" style={{ color: '#F59E0B' }}>{mainPiggyDeposit.toLocaleString('ru')} ₽</span>
                            </button>
                            {piggyBookingSplit.asvcPiggyDeposits.map(d => (
                              <button key={`bm-ap-${d.name}-${d.amount}`} className="flex justify-between w-full text-left hover:opacity-80" onClick={() => gotoPiggyBank()}>
                                <span className={`${sub} truncate`} title={`«${d.name}» → в ${piggyBankLabel(d.resourceGroup)}`}>
                                  · «{d.name}» → в {piggyBankLabel(d.resourceGroup)}
                                </span>
                                <span className="font-medium">{d.amount.toLocaleString('ru')} ₽</span>
                              </button>
                            ))}
                          </>
                        );
                      })()}
                      {piggyBookingSplit.ownerShares.map(o => (
                        <button key={`bm-o-${o.shareId ?? o.ownerId}`} onClick={() => gotoOwnerSalary(o.ownerId)} className="flex justify-between w-full text-left hover:opacity-80">
                          <span className={`${sub} truncate`}>· {o.ownerName}{o.status === 'paid' ? ' (выплачено)' : ' (к выплате)'}</span>
                          <span className="font-medium shrink-0" style={{ color: '#312E81' }}>{o.amount.toLocaleString('ru')} ₽</span>
                        </button>
                      ))}
                      {piggyBookingSplit.piggyTransactions.length > 0 && (
                        <div className="pt-2">
                          <div className={`text-[10px] font-semibold uppercase tracking-wide mb-1 ${sub}`}>Проводки в копилке</div>
                          {piggyBookingSplit.piggyTransactions.map(tx => (
                            <button key={`bm-tx-${tx.id}`} onClick={() => gotoPiggyBank(tx.id)} className="flex justify-between w-full text-left hover:opacity-80 py-0.5">
                              <span className={`${sub} truncate`}>· {piggyDepositLabel(tx.purpose)} · {piggyBankLabel(tx.resourceGroup)}{tx.date ? ` · ${tx.date}` : ''}</span>
                              <span className="font-medium shrink-0" style={{ color: tx.amount >= 0 ? '#22C55E' : '#EF4444' }}>{tx.amount >= 0 ? '+' : '−'}{Math.abs(tx.amount).toLocaleString('ru')} ₽</span>
                            </button>
                          ))}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className={`text-xs ${sub}`}>Не удалось загрузить распределение</div>
                  )}
                </div>

                {/* Materials card */}
                <div className={`${glass} rounded-2xl p-4`}>
                  <div className="flex items-center justify-between mb-2">
                    <div className={`text-xs font-medium ${sub} uppercase tracking-wider`}>МАТЕРИАЛЫ {selectedBooking.materialsWrittenOff ? <span className="ml-1 text-[10px] px-1.5 py-0.5 rounded-full bg-green-500/15 text-green-600">списано</span> : (selectedBooking.materials?.length ? <span className="ml-1 text-[10px] px-1.5 py-0.5 rounded-full bg-amber-500/15 text-amber-600">не списано</span> : null)}</div>
                    {selectedBooking.materialsWrittenOff && (
                      <span className={`text-[10px] ${sub}`}>редактирование возможно  -  списание уже выполнено</span>
                    )}
                  </div>
                  {selectedBooking.materials && selectedBooking.materials.length > 0 ? (
                    <div className="space-y-1.5">
                      {selectedBooking.materials.map((m: any) => (
                        <div key={m.id} className={`${isDark ? 'bg-white/5' : 'bg-white/60'} rounded-xl px-3 py-2 flex items-center justify-between gap-2`}>
                          <div className="min-w-0">
                            <div className="text-sm font-medium truncate">{m.name}</div>
                            <div className={`text-xs ${sub}`}>{m.qty} {m.unit} × {Number(m.unitPrice).toLocaleString('ru')} ₽ = {(Number(m.qty) * Number(m.unitPrice)).toLocaleString('ru')} ₽</div>
                          </div>
                        </div>
                      ))}
                      <div className={`text-xs ${sub} pt-1`}>Итого: {selectedBooking.materials.reduce((s: number, m: any) => s + Number(m.qty) * Number(m.unitPrice), 0).toLocaleString('ru')} ₽</div>
                    </div>
                  ) : (
                    <div className={`text-xs ${sub}`}>Материалы не указаны. Добавь списание через «Материалы».</div>
                  )}
                </div>

                {/* Edit buttons */}
                {/* T1.2-хвост: бухгалтер брони не правит (бэкенд даёт 403) — скрываем. */}
                {!isAccountant && (
                <div className={`${glass} rounded-2xl p-4`}>
                  <div className={`text-xs font-medium ${sub} uppercase tracking-wider mb-3`}>РЕДАКТИРОВАТЬ</div>
                  <div className="grid grid-cols-2 gap-2">
                    {[
                      { mode: 'full' as const, label: 'Полное' },
                      { mode: 'status' as const, label: 'Статус' },
                      { mode: 'price' as const, label: 'Цена' },
                      { mode: 'workers' as const, label: 'Мастера' },
                      { mode: 'datetime' as const, label: 'Дата и время' },
                      { mode: 'materials' as const, label: 'Материалы' },
                    ].map(({ mode, label }) => (
                      <button
                        key={mode}
                        onClick={() => {
                          setOwnerBookingEditMode(mode);
                          setOwnerBookingEditError(null);
                          if (mode === 'full') openOwnerFullEditMode();
                          if (mode === 'status') setOwnerBookingEditStatus(selectedBooking.status);
                          if (mode === 'price') setOwnerBookingEditPrice(String(selectedBooking.price));
                          if (mode === 'workers') setOwnerBookingEditWorkers(selectedBooking.workers.map(w => ({ id: w.workerId, percent: w.percent, payType: w.payType || 'percent', fixedAmount: w.fixedAmount })));
                          if (mode === 'materials') setOwnerBookingEditMaterials((selectedBooking.materials || []).map((m: any) => ({ stockItemId: m.stockItemId, name: m.name, qty: m.qty, unit: m.unit, unitPrice: Number(m.unitPrice) })));
                          if (mode === 'datetime') {
                            setOwnerBookingEditDate(selectedBooking.date);
                            setOwnerBookingEditTime(selectedBooking.time);
                          }
                        }}
                        className="py-2.5 rounded-xl text-sm font-medium"
                        style={ownerBookingEditMode === mode
                          ? { background: primary, color: '#fff' }
                          : { background: isDark ? 'rgba(255,255,255,0.07)' : 'rgba(0,0,0,0.05)', color: isDark ? '#E4E4E7' : '#131316' }}
                      >
                        {label}
                      </button>
                    ))}
                  </div>
                </div>
                )}

                {/* Add additional service button */}
                {!isAccountant && (
                <div className={`${glass} rounded-2xl p-4`}>
                  <button
                    onClick={handleOpenOwnerAddService}
                    className="w-full py-2.5 rounded-xl text-sm font-medium flex items-center justify-center gap-2"
                    style={{ background: `${primary}15`, color: primary }}
                  >
                    <Plus size={15} strokeWidth={1.75} />Добавить доп. услугу
                  </button>
                </div>
                )}

                {/* Edit panels */}
                {ownerBookingEditMode === 'status' && (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} mb-2`}>Изменить статус</div>
                    <select className={selectCls} value={ownerBookingEditStatus} onChange={e => setOwnerBookingEditStatus(e.target.value as BookingStatus)}>
                      {OWNER_BOOKING_STATUS_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                    <div className="flex gap-2 mt-3">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                  </div>
                )}

                {ownerBookingEditMode === 'price' && (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} mb-2`}>Изменить цену</div>
                    <input className={inputCls} type="number" min={0} value={ownerBookingEditPrice} onChange={e => setOwnerBookingEditPrice(e.target.value)} placeholder="0" />
                    <div className="flex gap-2 mt-3">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                  </div>
                )}

                {ownerBookingEditMode === 'workers' && (() => {
                  const _isFixed = isFixedMasterService(services, selectedBooking?.serviceId, selectedBooking?.service);
                  return (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} mb-2`}>Изменить мастеров {_isFixed ? `(фикс ${formatFixedMasterAmount()})` : ''}</div>
                    <div className="space-y-2 max-h-48 overflow-y-auto">
{workers.filter(w => (w.role === 'worker' || w.role === 'owner') && w.active).map(worker => {
                        const assigned = ownerBookingEditWorkers.find(item => item.id === worker.id);
                        return (
                          <div key={worker.id} className={`${glass} rounded-xl p-3`}>
                            <div className="flex items-center justify-between gap-2">
                              <span className="text-sm font-medium">{worker.name}</span>
                              <button
                                onClick={() => assigned
                                  ? setOwnerBookingEditWorkers(current => current.filter(item => item.id !== worker.id))
                                  : setOwnerBookingEditWorkers(current => [...current, { id: worker.id, percent: worker.defaultPercent, payType: 'percent' }])}
                                className="px-3 py-1 rounded-lg text-xs shrink-0"
                                style={assigned ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                              >
                                {assigned ? 'Выбран' : 'Выбрать'}
                              </button>
                            </div>
                            {assigned && (
                              <div className="flex items-center gap-2 mt-2">
                                {_isFixed ? (
                                <span className={`text-xs font-medium ${sub}`}>{formatFixedMasterAmount()}</span>
                                ) : (
                                  <>
                                    <button onClick={() => setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'fixed', fixedAmount: 0 } : item))}
                                      className={`text-xs px-2 py-1 rounded ${assigned.payType === 'fixed' ? 'bg-indigo-600 text-white' : glass}`}>₽</button>
                                    <button onClick={() => setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'percent', fixedAmount: undefined } : item))}
                                      className={`text-xs px-2 py-1 rounded ${assigned.payType === 'percent' ? 'bg-indigo-600 text-white' : glass}`}>%</button>
                                    {assigned.payType === 'fixed' ? (
                                      <input type="number" min={0} value={assigned.fixedAmount ?? ''}
                                        onChange={e => { const r = e.target.value; if (r === '') { setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: undefined } : item)); return; } const n = parseInt(r); if (!isNaN(n)) { setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: Math.max(0, n) } : item)); } }}
                                        className={`flex-1 ${inputCls} py-1.5`} placeholder="сумма" />
                                    ) : (
                                      <>
                                        <span className={`text-xs ${sub}`}>%</span>
                                        <input type="number" step="0.00001" min={0} max={100} value={assigned.percent === '' ? '' : assigned.percent}
                                          onChange={e => { const r = e.target.value; if (r === '') { setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }}
                                          onBlur={() => setOwnerBookingEditWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))}
                                          className={`flex-1 ${inputCls} py-1.5`} />
                                      </>
                                    )}
                                  </>
                                )}
                              </div>
                            )}
                          </div>
                        );
                      })}
                    </div>
                    <div className="flex gap-2 mt-3">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                  </div>
                  );
                })()}

                {ownerBookingEditMode === 'datetime' && (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} mb-2`}>Изменить дату и время</div>
                    <div className="space-y-2">
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                        <input className={inputCls} type="date" value={toISODate(ownerBookingEditDate)} onChange={e => {
                          const val = parseFlexibleDate(e.target.value);
                          setOwnerBookingEditDate(val ? formatDate(val) : e.target.value);
                        }} />
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Время</label>
                        <select className={selectCls} value={ownerBookingEditTime} onChange={e => setOwnerBookingEditTime(e.target.value)}>
                          {TIME_SLOTS.map(slot => <option key={slot} value={slot}>{slot}</option>)}
                        </select>
                      </div>
                    </div>
                    <div className="flex gap-2 mt-3">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                  </div>
                )}

                {ownerBookingEditMode === 'materials' && (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className="flex items-center justify-between mb-2">
                      <div className={`text-xs font-medium ${sub}`}>Материалы (списание)</div>
                      <button onClick={() => { setOwnerEditMaterialPickerCategory(null); setShowOwnerEditMaterialPicker(true); }}
                        className="px-3 py-1 rounded-lg text-xs shrink-0" style={{ background: `${primary}15`, color: primary }}>+ Добавить</button>
                    </div>
                    {ownerBookingEditMaterials.length > 0 ? (
                      <div className="space-y-2 mb-3">
                        {ownerBookingEditMaterials.map((mat, idx) => {
                          const parsedQty = typeof mat.qty === 'string' ? parseFloat(mat.qty) : mat.qty;
                          const safeQty = (!isNaN(parsedQty as number) && (parsedQty as number) > 0) ? (parsedQty as number) : 0;
                          return (
                            <div key={idx} className={`${glass} rounded-xl px-3 py-2 flex items-center justify-between gap-2`}>
                              <div className="min-w-0 flex-1">
                                <div className="text-sm font-medium truncate">{mat.name}</div>
                                <div className={`text-xs ${sub}`}>{safeQty} {mat.unit} × {mat.unitPrice.toLocaleString('ru')} ₽ = {(safeQty * mat.unitPrice).toLocaleString('ru')} ₽</div>
                              </div>
                              <div className="flex items-center gap-1 shrink-0">
                                <input type="text" inputMode="decimal"
                                  value={typeof mat.qty === 'string' ? mat.qty : (mat.qty === 0 ? '' : String(mat.qty))}
                                  onChange={e => {
                                    const raw = e.target.value.replace(',', '.');
                                    setOwnerBookingEditMaterials(current => current.map((m, i) => i === idx ? { ...m, qty: raw } : m));
                                  }}
                                  onBlur={() => {
                                    if (typeof mat.qty === 'string') {
                                      const val = parseFloat(mat.qty);
                                      setOwnerBookingEditMaterials(current => current.map((m, i) => i === idx ? { ...m, qty: (!isNaN(val) && val > 0) ? val : 1 } : m));
                                    }
                                  }}
                                  className="w-14 text-center text-xs py-1 rounded-lg" style={{ background: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)' }} />
                                <select value={mat.unit}
                                  onChange={e => setOwnerBookingEditMaterials(current => current.map((m, i) => i === idx ? { ...m, unit: e.target.value } : m))}
                                  className="text-xs py-1 rounded-lg px-1" style={{ background: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)' }}>
                                  {STOCK_UNITS.map(u => <option key={u} value={u}>{u}</option>)}
                                </select>
                                <button onClick={() => setOwnerBookingEditMaterials(current => current.filter((_, i) => i !== idx))}
                                  className="p-1 rounded text-red-500"><X size={14} strokeWidth={1.75} /></button>
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    ) : (
                      <div className={`text-xs ${sub} mb-3`}>Пока не выбрано. Нажми «Добавить» и выбери со склада.</div>
                    )}
                    {selectedBooking.materialsWrittenOff && (
                      <div className={`text-xs mb-3 px-2 py-1 rounded-lg ${isDark ? 'bg-amber-500/10 text-amber-400' : 'bg-amber-50 text-amber-600'}`}>Списание уже выполнено. Новые материалы будут учтены, но повторного автоматического списания со склада не будет  -  при необходимости спиши вручную через склад.</div>
                    )}
                    <div className="flex gap-2">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                    <AnimatePresence>
                      {showOwnerEditMaterialPicker && (
                        <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50"
                          onClick={() => setShowOwnerEditMaterialPicker(false)}>
                          <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                            onClick={(e) => e.stopPropagation()}
                            className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl w-full max-w-sm max-h-[60vh] flex flex-col`}>
                            <div className="p-4 border-b shrink-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                              <div className="flex justify-between items-center mb-2">
                                <h3 className="font-semibold">Выбрать материал</h3>
                                <button onClick={() => setShowOwnerEditMaterialPicker(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                              </div>
                              <div className="flex gap-1.5 flex-wrap">
                                <button onClick={() => setOwnerEditMaterialPickerCategory(null)}
                                  className={`text-xs px-2.5 py-1 rounded-full ${!ownerEditMaterialPickerCategory ? 'text-white font-medium' : glass}`}
                                  style={!ownerEditMaterialPickerCategory ? { background: primary } : {}}>Все</button>
                                {stockCategories.filter(c => !c.parentId).map(cat => (
                                  <button key={cat.id} onClick={() => setOwnerEditMaterialPickerCategory(cat.id)}
                                    className={`text-xs px-2.5 py-1 rounded-full ${ownerEditMaterialPickerCategory === cat.id ? 'text-white font-medium' : glass}`}
                                    style={ownerEditMaterialPickerCategory === cat.id ? { background: primary } : {}}>{cat.name}</button>
                                ))}
                              </div>
                            </div>
                            <div className="overflow-y-auto p-4 space-y-2">
                              {stockItems
                                .filter(item => {
                                  if (!ownerEditMaterialPickerCategory) return true;
                                  const catIds = stockCategoryIdsWithDescendants(ownerEditMaterialPickerCategory, stockCategories);
                                  return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === ownerEditMaterialPickerCategory)?.name;
                                })
                                .filter(item => item.qty > 0)
                                .map(item => (
                                  <div key={item.id} className={`${glass} rounded-xl p-3 flex items-center justify-between gap-3`}>
                                    <div className="min-w-0 flex-1">
                                      <div className="text-sm font-medium">{item.name}</div>
                                      <div className={`text-xs ${sub}`}>В наличии: {item.qty} {item.unit} · {item.unitPrice.toLocaleString('ru')} ₽/{item.unit}</div>
                                    </div>
                                    <button onClick={() => {
                                      if (!ownerBookingEditMaterials.find(m => m.stockItemId === item.id)) {
                                        setOwnerBookingEditMaterials(current => [...current, { stockItemId: item.id, name: item.name, qty: '', unit: item.unit, unitPrice: item.unitPrice }]);
                                      }
                                      setShowOwnerEditMaterialPicker(false);
                                    }}
                                      className="px-3 py-1.5 rounded-lg text-xs shrink-0 text-white"
                                      style={{ background: primary }}>Выбрать</button>
                                  </div>
                                ))}
                              {stockItems.filter(item => {
                                if (!ownerEditMaterialPickerCategory) return true;
                                const catIds = stockCategoryIdsWithDescendants(ownerEditMaterialPickerCategory, stockCategories);
                                return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === ownerEditMaterialPickerCategory)?.name;
                              }).filter(item => item.qty > 0).length === 0 && (
                                <div className={`text-sm ${sub} text-center py-6`}>Нет материалов в этой категории</div>
                              )}
                            </div>
                          </motion.div>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </div>
                )}

                {ownerBookingEditMode === 'full' && (
                  <div className={`${glass} rounded-2xl p-4`}>
                    <div className={`text-xs font-medium ${sub} mb-3`}>Полное редактирование</div>
                    <div className="space-y-3">
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Статус</label>
                        <select className={selectCls} value={ownerBookingEditFull.status} onChange={e => setOwnerBookingEditFull(p => ({ ...p, status: e.target.value as BookingStatus }))}>
                          {OWNER_BOOKING_STATUS_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
                          <option value="in_progress">В работе</option>
                          <option value="no_show">Не приехал</option>
                          <option value="cancelled">Отменено</option>
                        </select>
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Услуга</label>
                        <ServiceSearchSelect
                          value={ownerBookingEditFull.serviceId}
                          services={services}
                          selectCls={selectCls}
                          inputCls={inputCls}
                          glass={glass}
                          text={text}
                          sub={sub}
                          primary={primary}
                          isDark={isDark}
                          onCreateNew={handleCreateServiceFromQuery}
                          onChange={serviceId => {
                            const svc = services.find(s => s.id === serviceId);
                            setOwnerBookingEditFull(p => {
                              const prevSvc = services.find(s => s.id === p.serviceId);
                              const wasDefaultPrice = p.price === 0 || (prevSvc && p.price === prevSvc.price);
                              return {
                                ...p,
                                serviceId,
                                price: wasDefaultPrice ? (svc?.price || 0) : p.price,
                                duration: svc?.duration || 30,
                              };
                            });
                            setOwnerBookingEditError(null);
                          }}
                        />
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Стоимость (₽)</label>
                          <input className={inputCls} type="number" min={0} value={numberInputValue(ownerBookingEditFull.price)} onChange={e => setOwnerBookingEditFull(p => ({ ...p, price: numberFromInput(e.target.value) }))} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Длительность (мин)</label>
                          <input className={inputCls} type="number" min={1} value={numberInputValue(ownerBookingEditFull.duration)} onChange={e => setOwnerBookingEditFull(p => ({ ...p, duration: numberFromInput(e.target.value) }))} />
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Дата</label>
                          <input className={inputCls} type="date" value={toISODate(ownerBookingEditFull.date)} onChange={e => {
                            const val = parseFlexibleDate(e.target.value);
                            setOwnerBookingEditFull(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                          }} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Время</label>
                          <select className={selectCls} value={ownerBookingEditFull.time} onChange={e => setOwnerBookingEditFull(p => ({ ...p, time: e.target.value }))}>
                            {TIME_SLOTS.map(slot => <option key={slot} value={slot}>{slot}</option>)}
                          </select>
                        </div>
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>{editBookingLocationLabel}</label>
                        <select className={selectCls} value={ownerBookingEditFull.box} onChange={e => setOwnerBookingEditFull(p => ({ ...p, box: e.target.value }))}>
                          {boxes.filter(b => b.active).map(b => <option key={b.id} value={b.name}>{b.name}</option>)}
                        </select>
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Имя клиента</label>
                          <input className={inputCls} placeholder="Имя" value={ownerBookingEditFull.clientName} onChange={e => setOwnerBookingEditFull(p => ({ ...p, clientName: e.target.value }))} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Телефон</label>
                          <input className={inputCls} placeholder="+7..." value={ownerBookingEditFull.clientPhone} onChange={e => setOwnerBookingEditFull(p => ({ ...p, clientPhone: e.target.value }))} />
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Автомобиль</label>
                          <input className={inputCls} placeholder="Марка модель" value={ownerBookingEditFull.car} onChange={e => setOwnerBookingEditFull(p => ({ ...p, car: e.target.value }))} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Номер</label>
                          <div className="flex gap-1.5">
                            <div className="flex flex-col gap-1 shrink-0">
                              {(['russian', 'motorcycle', 'foreign'] as PlateType[]).map((t) => (
                                <button key={t} type="button"
                                  className={`text-[10px] px-1.5 py-0.5 rounded ${ownerBookingEditFull.plateType === t ? 'text-white font-medium' : `${sub}`}`}
                                  style={ownerBookingEditFull.plateType === t ? { background: primary } : {}}
                                  onClick={() => setOwnerBookingEditFull(p => ({ ...p, plateType: t }))}
                                >{t === 'russian' ? 'Авто' : t === 'motorcycle' ? 'Мото' : 'Ино'}</button>
                              ))}
                            </div>
                            <input className={`${inputCls} flex-1`} maxLength={ownerBookingEditFull.plateType === 'foreign' ? 15 : 9} placeholder={ownerBookingEditFull.plateType === 'motorcycle' ? '1234ав77' : ownerBookingEditFull.plateType === 'foreign' ? 'xyz1234' : 'а123вс777'} value={ownerBookingEditFull.plate} onChange={e => setOwnerBookingEditFull(p => ({ ...p, plate: normalizePlateInput(e.target.value, p.plateType) }))} />
                          </div>
                        </div>
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Примечание</label>
                        <textarea className={`${inputCls} min-h-[80px] resize-none`} placeholder="Добавить примечание..." value={ownerBookingEditFull.notes} onChange={e => setOwnerBookingEditFull(p => ({ ...p, notes: e.target.value }))} />
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Откуда о нас узнал</label>
                        <div className="flex flex-wrap gap-1.5">
                          {REFERRAL_SOURCES.map((source) => (
                            <button
                              key={source.value}
                              type="button"
                              onClick={() => setOwnerBookingEditFull((current) => ({ ...current, referralSource: source.value }))}
                              className={`text-xs px-3 py-1.5 rounded-full border transition ${ownerBookingEditFull.referralSource === source.value ? 'text-white font-medium' : glass}`}
                              style={ownerBookingEditFull.referralSource === source.value ? { background: primary, borderColor: primary } : {}}
                            >
                              {source.label}
                            </button>
                          ))}
                        </div>
                      </div>
                      <div className="grid grid-cols-2 gap-3">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Тип оплаты</label>
                          <select className={selectCls} value={ownerBookingEditFull.paymentType} onChange={e => setOwnerBookingEditFull(p => ({ ...p, paymentType: e.target.value as 'cash' | 'transfer' | 'invoice' }))}>
                            <option value="cash">Наличные</option>
                            <option value="transfer">Перевод</option>
                            <option value="invoice">По счёту</option>
                          </select>
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Оплата получена</label>
                          <label className="flex items-center gap-2 mt-2 cursor-pointer">
                            <input type="checkbox" className="w-4 h-4 accent-indigo-500" checked={ownerBookingEditFull.paymentSettled} onChange={e => setOwnerBookingEditFull(p => ({ ...p, paymentSettled: e.target.checked }))} />
                            <span className="text-sm">Подтверждена</span>
                          </label>
                        </div>
                      </div>
                    </div>
                    <div className="flex gap-2 mt-3">
                      <button onClick={() => setOwnerBookingEditMode(null)} className={`flex-1 py-2.5 rounded-xl text-sm ${glass}`}>Отмена</button>
                      <button onClick={() => void handleSaveOwnerBookingEdit()} disabled={ownerBookingEditSaving} className="flex-1 py-2.5 rounded-xl text-sm text-white disabled:opacity-50" style={{ background: primary }}>
                        {ownerBookingEditSaving ? 'Сохранение...' : 'Сохранить'}
                      </button>
                    </div>
                  </div>
                )}

                {ownerBookingEditError && (
                  <div className="flex items-center gap-2 text-red-500 text-xs px-1">
                    <AlertCircle size={14} strokeWidth={1.75} />{ownerBookingEditError}
                  </div>
                )}
                {selectedBooking?.status !== 'cancelled' && !isAccountant && (
                  <button onClick={() => { void handleCancelOwnerBooking(); }} className={`w-full py-3 rounded-xl text-sm font-medium ${glass} text-red-500 hover:bg-red-500/10 transition-colors`}>
                    <XCircle size={15} strokeWidth={1.75} className="inline mr-1.5 -mt-0.5" />Отменить запись
                  </button>
                )}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* STATUS LIST MODAL */}
      <AnimatePresence>
        {showStatusList && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50"
            onClick={(e) => { if (e.target === e.currentTarget) setShowStatusList(null); }}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[85vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">{ownerStatusLabel(showStatusList)}</h3>
                <div className="flex items-center gap-2">
                  {!waitingForStatus && <span className={`text-xs px-2 py-1 rounded-full ${ownerStatusBadge(showStatusList)}`}>{statusListItems.length} записей</span>}
                  <button onClick={() => setShowStatusList(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
              </div>
              {waitingForStatus ? (
                <BookingHistoryNotice onBack={() => setShowStatusList(null)} />
              ) : statusListItems.length === 0 ? (
                <div className={`${glass} rounded-2xl p-8 text-center`}>
                  <CalendarDays size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                  <p className={sub}>Нет записей со статусом «{ownerStatusLabel(showStatusList)}»</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {statusListItems.map(booking => (
                    <motion.button key={booking.id} whileTap={{ scale: 0.98 }}
                      onClick={() => { setSelectedBooking(booking); setShowStatusList(null); setShowBookingDetail(true); }}
                      className={`${glass} rounded-2xl p-4 w-full text-left`}>
                      <div className="flex items-start gap-3">
                        <div className={`w-1 self-stretch rounded-full ${ownerStatusColor(booking.status)}`} />
                        <div className="flex-1 min-w-0">
                          <div className="flex items-start gap-2 mb-1">
                            <div className="flex items-center gap-1.5 min-w-0 overflow-hidden">
                              <div className="font-semibold text-sm truncate">{booking.date} · {booking.time} · {booking.clientName}</div>
                              <SourceBadge source={booking.source} />
                              {booking.isRepeatVisit && (
                                <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный</span>
                              )}
                            </div>
                            {booking.status === 'completed' && !booking.paymentSettled && (<span className="text-[10px] px-1.5 py-0.5 rounded-full shrink-0 bg-red-500/15 text-red-500">Не оплачено</span>)}<span className={`text-[10px] px-1.5 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(booking.status)}`}>{ownerStatusLabel(booking.status)}</span>
                          </div>
                          <div className={`text-sm ${sub} truncate`}>{booking.service}</div>
                          {(booking.car || booking.plate) && (
                            <div className={`text-xs ${sub} mt-0.5 truncate`}>
                              {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                            </div>
                          )}
                          <div className="flex justify-between mt-2">
                            <span className={`text-xs ${sub}`}>{booking.box} · {booking.duration} мин</span>
                            <span className="text-sm font-semibold">{booking.price.toLocaleString('ru')} ₽</span>
                          </div>
                        </div>
                      </div>
                    </motion.button>
                  ))}
                </div>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* KPI DETAIL MODAL */}
      <AnimatePresence>
        {kpiModal && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50"
            onClick={(e) => { if (e.target === e.currentTarget) setKpiModal(null); }}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[85vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">{kpiModal.title}</h3>
                <div className="flex items-center gap-2">
                  {kpiModal.kind === 'bookings' && (
                    <span className="text-xs px-2 py-1 rounded-full font-semibold" style={{ background: `${kpiModal.color}18`, color: kpiModal.color }}>
                      {kpiModal.total.toLocaleString('ru')}{kpiModal.isMoney !== false ? ' ₽' : ''} · {kpiModal.bookings.length} {kpiModal.totalLabel}
                    </span>
                  )}
                  {kpiModal.kind === 'expenses' && (
                    <span className="text-xs px-2 py-1 rounded-full font-semibold" style={{ background: `${kpiModal.color}18`, color: kpiModal.color }}>
                      {kpiModal.total.toLocaleString('ru')} ₽ · {kpiModal.expenses.length} расходов
                    </span>
                  )}
                  {kpiModal.kind === 'services' && (
                    <span className="text-xs px-2 py-1 rounded-full font-semibold" style={{ background: `${kpiModal.color}18`, color: kpiModal.color }}>
                      {kpiModal.services.length} услуг
                    </span>
                  )}
                  {kpiModal.kind === 'finance' && (
                    <span className="text-xs px-2 py-1 rounded-full font-semibold" style={{ background: `${kpiModal.color}18`, color: kpiModal.color }}>
                      {kpiModal.profit >= 0 ? '+' : ''}{kpiModal.profit.toLocaleString('ru')} ₽
                    </span>
                  )}
                  <button onClick={() => setKpiModal(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
              </div>

              {kpiModal.kind === 'loading' && <BookingHistoryNotice onBack={() => setKpiModal(null)} />}
              {kpiModal.kind === 'bookings' && kpiModal.revenueDate && (() => {
                const revenueDate = kpiModal.revenueDate;
                const isToday = revenueDate === todayLabel;
                return (
                  <div className="flex items-center gap-2 mb-4">
                    <button type="button" aria-label="Предыдущий день" onClick={() => shiftRevenueDay(revenueDate, -1)} className={`p-2.5 rounded-xl shrink-0 ${glass}`}>
                      <ChevronLeft size={16} strokeWidth={1.75} />
                    </button>
                    <input
                      type="date"
                      aria-label="Выбрать день"
                      className={`flex-1 min-w-0 ${inputCls} text-center`}
                      value={toISODate(revenueDate)}
                      max={toISODate(todayLabel)}
                      onChange={(e) => {
                        const picked = parseFlexibleDate(e.target.value);
                        if (picked && !isFutureDay(picked)) openRevenueDay(formatDate(picked));
                      }}
                    />
                    <button type="button" aria-label="Следующий день" disabled={isToday} onClick={() => shiftRevenueDay(revenueDate, 1)} className={`p-2.5 rounded-xl shrink-0 ${glass} ${isToday ? 'opacity-40 cursor-not-allowed' : ''}`}>
                      <ChevronRight size={16} strokeWidth={1.75} />
                    </button>
                  </div>
                );
              })()}

              {kpiModal.kind === 'bookings' && kpiModal.revenueDate && (
                <div className={`${glass} rounded-xl px-3 py-2.5 mb-3 text-sm`}>
                  <RevenuePaymentBreakdown {...sumDayRevenue(kpiModal.bookings)} />
                </div>
              )}

              {kpiModal.kind === 'bookings' && (
                <div className="mb-3">
                  <BookingSearchField value={kpiBookingQuery} onChange={setKpiBookingQuery} />
                </div>
              )}
              {kpiModal.kind === 'bookings' && (
                visibleKpiBookings.length === 0 ? (
                  <div className={`${glass} rounded-2xl p-8 text-center`}>
                    <CalendarDays size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                    <p className={sub}>{kpiBookingQuery.trim() ? 'По этому запросу записей нет' : 'Записей пока нет'}</p>
                  </div>
                ) : (
                  <div className="space-y-3">
                    {visibleKpiBookings.map(booking => (
                      <motion.button key={booking.id} whileTap={{ scale: 0.98 }}
                        onClick={() => { setSelectedBooking(booking); setKpiModal(null); setShowBookingDetail(true); }}
                        className={`${glass} rounded-2xl p-4 w-full text-left`}>
                        <div className="flex items-start gap-3">
                          <div className={`w-1 self-stretch rounded-full ${ownerStatusColor(booking.status)}`} />
                          <div className="flex-1 min-w-0">
                            <div className="flex items-start gap-2 mb-1">
                              <div className="flex items-center gap-1.5 min-w-0 overflow-hidden">
                                <div className="font-semibold text-sm truncate">{booking.date} · {booking.time} · {booking.clientName}</div>
                                <SourceBadge source={booking.source} />
                                {booking.isRepeatVisit && (
                                  <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-violet-500/15 text-violet-600 shrink-0">Повторный</span>
                                )}
                              </div>
                              {booking.status === 'completed' && !booking.paymentSettled && (<span className="text-[10px] px-1.5 py-0.5 rounded-full shrink-0 bg-red-500/15 text-red-500">Не оплачено</span>)}<span className={`text-[10px] px-1.5 py-0.5 rounded-full shrink-0 ${ownerStatusBadge(booking.status)}`}>{ownerStatusLabel(booking.status)}</span>
                            </div>
                            <div className={`text-sm ${sub} truncate`}>{booking.service}</div>
                            {(booking.car || booking.plate) && (
                              <div className={`text-xs ${sub} mt-0.5 truncate`}>
                                {[booking.car, booking.plate].filter(Boolean).join(' · ')}
                              </div>
                            )}
                          <div className="flex justify-between mt-2">
                            <span className={`text-xs ${sub}`}>{booking.box} · {booking.duration} мин</span>
                            <span className="text-sm font-semibold flex items-center gap-1.5">{booking.price.toLocaleString('ru')} ₽
                              <EditAmountPencil primary={primary} size={11} title="Изменить сумму записи" onClick={() => { setSelectedBooking(booking); setShowBookingDetail(true); }} />
                            </span>
                          </div>
                          </div>
                        </div>
                      </motion.button>
                    ))}
                  </div>
                )
              )}

              {kpiModal.kind === 'expenses' && (
                kpiModal.expenses.length === 0 ? (
                  <div className={`${glass} rounded-2xl p-8 text-center`}>
                    <DollarSign size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                    <p className={sub}>Расходов за период нет</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    {kpiModal.expenses.map(expense => (
                      <div key={expense.id} className={`${glass} rounded-xl p-3 flex justify-between items-center`}>
                        <div className="min-w-0">
                          <div className="text-sm font-medium truncate">{expense.title}</div>
                          <div className={`text-xs ${sub}`}>{expense.category} · {expense.date}</div>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <div className="font-semibold text-sm" style={{ color: '#FF6B6B' }}>-{expense.amount.toLocaleString('ru')} ₽</div>
                          <EditAmountPencil primary={primary} size={11} title="Редактировать расход" onClick={() => { setKpiModal(null); openEditExpense(expense); }} />
                        </div>
                      </div>
                    ))}
                  </div>
                )
              )}

              {kpiModal.kind === 'services' && (
                kpiModal.services.length === 0 ? (
                  <div className={`${glass} rounded-2xl p-8 text-center`}>
                    <BarChart3 size={36} strokeWidth={1.75} className={`mx-auto mb-3 ${sub}`} />
                    <p className={sub}>Нет данных по услугам</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    {kpiModal.services.map((service, index) => (
                      <div key={service.name} className={`${glass} rounded-xl p-3 flex items-center gap-3`}>
                        <div className="w-7 h-7 rounded-lg flex items-center justify-center text-xs font-bold shrink-0" style={{ background: `${kpiModal.color}18`, color: kpiModal.color }}>
                          {index + 1}
                        </div>
                        <div className="flex-1 min-w-0">
                          <div className="text-sm font-medium truncate">{service.name}</div>
                          <div className={`text-xs ${sub}`}>{service.count} записей</div>
                        </div>
                        <div className="font-semibold text-sm shrink-0">{service.revenue.toLocaleString('ru')} ₽</div>
                      </div>
                    ))}
                  </div>
                )
              )}

              {kpiModal.kind === 'finance' && (
                <div className="space-y-2">
                  {[
                    { label: 'Выручка за неделю', value: kpiModal.revenue, color: accent },
                    { label: 'Доходы за неделю', value: kpiModal.incomes, color: '#06B6D4' },
                    { label: 'Расходы за неделю', value: -kpiModal.expenses, color: '#FF6B6B' },
                    ...(kpiModal.outsource > 0 ? [{ label: 'Аутсорс за неделю', value: -kpiModal.outsource, color: '#0EA5E9' }] : []),
                    { label: 'Прибыль за неделю', value: kpiModal.profit, color: kpiModal.color },
                  ].map(row => (
                    <div key={row.label} className={`${glass} rounded-xl p-3 flex justify-between items-center`}>
                      <div className="text-sm flex items-center gap-1.5">{row.label}
                        {row.label.includes('Доходы') && (
                          <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить доход" onClick={() => { setKpiModal(null); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                        )}
                        {row.label.includes('Расходы') && (
                          <EditAmountPencil primary={primary} size={11} title="Изменить сумму — добавить расход" onClick={() => { setKpiModal(null); setExpenseForm(p => ({ ...p, date: todayLabel })); setShowAddExpense(true); }} />
                        )}
                        {(row.label.includes('Выручка') || row.label.includes('Прибыль')) && (
                          <EditAmountPencil primary={primary} size={11} title={`${row.label} считается автоматически — скорректировать через доход`} onClick={() => { setKpiModal(null); setIncomeForm(p => ({ ...p, date: todayLabel })); setShowAddIncome(true); }} />
                        )}
                      </div>
                      <div className="font-semibold text-sm" style={{ color: row.color }}>
                        {row.value >= 0 ? '+' : ''}{row.value.toLocaleString('ru')} ₽
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* ADD SERVICE MODAL */}
      <AnimatePresence>
        {showOwnerAddService && selectedBooking && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50"
            onClick={(e) => { if (e.target === e.currentTarget) setShowOwnerAddService(false); }}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[85vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Добавить доп. услугу</h3>
                <button onClick={() => setShowOwnerAddService(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <p className={`text-xs ${sub} mb-4`}>Для: {selectedBooking.clientName} ({selectedBooking.service})</p>

              {/* ── Услуга ── */}
              <div>
                <label className={`text-xs ${sub} block mb-1`}>Услуга</label>
                <ServiceSearchSelect
                  value={ownerAddServiceDraft.serviceId}
                  services={liveServices}
                  selectCls={selectCls}
                  inputCls={inputCls}
                  glass={glass}
                  text={text}
                  sub={sub}
                  primary={primary}
                  isDark={isDark}
                  placeholder="Выберите услугу"
                  onCreateNew={handleCreateServiceFromQuery}
                  onChange={(serviceId) => {
                    const svc = liveServices.find(s => s.id === serviceId);
                    setOwnerAddServiceDraft(p => {
                      const prevSvc = liveServices.find(s => s.id === p.serviceId);
                      const wasDefaultPrice = p.price === 0 || (prevSvc && p.price === prevSvc.price);
                      return {
                        serviceId,
                        price: wasDefaultPrice ? (svc?.price || 0) : p.price,
                        duration: svc?.duration || 30,
                        priceMode: p.priceMode,
                        isOutsource: p.isOutsource,
                        outsourceAmount: p.outsourceAmount,
                        outsourcerId: p.outsourcerId,
                      };
                    });
                    setOwnerAddServiceError(null);
                  }}
                />
              </div>
              {(() => {
                const picked = liveServices.find(s => s.id === ownerAddServiceDraft.serviceId);
                if (!picked) return null;
                const [mSum, pSum, oSum] = serviceMoneySummary(picked);
                const rawOrder = (picked.splitOrder ?? []).filter(s => ORDER_STEPS.some(o => o.id === s));
                const isClassic = rawOrder.length === 0 || rawOrder.join(',') === ORDER_STEPS.map(o => o.id).join(',');
                const orderTxt = isClassic
                  ? 'классика: материалы → мастера → копилка → владельцы'
                  : `конвейер: ${rawOrder.map(id => ORDER_STEPS.find(o => o.id === id)?.label ?? id).join(' → ')}`;
                return (
                  <div className={`${glass} rounded-2xl p-3 mt-2`}>
                    <div className="text-xs font-medium mb-1">Как посчитается доп</div>
                    <div className={`text-xs ${sub}`}>{mSum} · {pSum} · {oSum}</div>
                    <div className={`text-[11px] ${sub} mt-0.5`}>Порядок: {orderTxt}</div>
                    <div className={`text-[11px] ${sub} mt-0.5`}>Остаток «цена − оплата» — по этим правилам; мастера назначаются ниже.</div>
                    <button
                      onClick={() => { setShowOwnerAddService(false); setEditingServiceId(picked.id); setShowServiceSettings(true); }}
                      className="mt-2 w-full py-2 rounded-xl text-xs font-semibold"
                      style={{ background: `${primary}15`, color: primary }}
                    >
                      Настроить раздел денег «{picked.name}»
                    </button>
                  </div>
                );
              })()}

              <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />

              {/* ── Цена и длительность ── */}
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                  <input className={inputCls} type="number" value={numberInputValue(ownerAddServiceDraft.price)} onChange={e => setOwnerAddServiceDraft(p => ({ ...p, price: numberFromInput(e.target.value) }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Длит. (мин)</label>
                  <input className={inputCls} type="number" value={numberInputValue(ownerAddServiceDraft.duration)} onChange={e => setOwnerAddServiceDraft(p => ({ ...p, duration: numberFromInput(e.target.value) }))} />
                </div>
              </div>

              <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />

              {/* ── Режим применения цены ── */}
              <div>
                <label className={`text-xs ${sub} block mb-1`}>Применить к основной услуге</label>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={() => setOwnerAddServiceDraft(p => ({ ...p, priceMode: 'add' }))}
                    className="py-2.5 rounded-xl text-sm font-semibold transition"
                    style={ownerAddServiceDraft.priceMode === 'add' ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                  >
                    + Плюс
                  </button>
                  <button
                    onClick={() => setOwnerAddServiceDraft(p => ({ ...p, priceMode: 'subtract' }))}
                    className="py-2.5 rounded-xl text-sm font-semibold transition"
                    style={ownerAddServiceDraft.priceMode === 'subtract' ? { background: '#EF4444', color: 'white' } : { background: 'rgba(239,68,68,0.12)', color: '#EF4444' }}
                  >
                    - Минус
                  </button>
                </div>
                {ownerAddServiceDraft.priceMode === 'subtract' && (
                  <p className={`text-xs ${sub} mt-1.5`}>Сумма не прибавляется к стоимости клиента и вычитается из базы расчёта зп мастеров основной услуги</p>
                )}
              </div>

              <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />

              {/* ── Аутсорс ── */}
              <div className="mb-2">
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Аутсорс</span>
                  <input
                    type="checkbox"
                    checked={ownerAddServiceDraft.isOutsource}
                    onChange={(event) => {
                      const checked = event.target.checked;
                      setOwnerAddServiceDraft(p => ({ ...p, isOutsource: checked }));
                      if (checked) setOwnerAddServiceWorkers([]);
                    }}
                  />
                </label>
                {ownerAddServiceDraft.isOutsource && (
                  <OutsourcerFields
                    api={outsourcersApi}
                    outsourcerId={ownerAddServiceDraft.outsourcerId}
                    onOutsourcerChange={(id) => setOwnerAddServiceDraft(p => ({ ...p, outsourcerId: id }))}
                    amount={ownerAddServiceDraft.outsourceAmount}
                    onAmountChange={(value) => setOwnerAddServiceDraft(p => ({ ...p, outsourceAmount: value }))}
                    price={ownerAddServiceDraft.price}
                    inputCls={inputCls}
                    sub={sub}
                  />
                )}
              </div>

              {!ownerAddServiceDraft.isOutsource && (
              <>
              {/* ── Мастера ── */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className={`text-xs font-medium ${sub} uppercase tracking-wider`}>Назначить мастеров</label>
                  {ownerAddServiceWorkers.length > 0 && (
                    <span className={`text-xs ${sub}`}>Выбрано: {ownerAddServiceWorkers.length}</span>
                  )}
                </div>
                <div className="space-y-2 max-h-40 overflow-y-auto">
                      {workers.filter(w => (w.role === 'worker' || w.role === 'owner') && w.active).map(worker => {
                    const assigned = ownerAddServiceWorkers.find(item => item.id === worker.id);
                    return (
                      <div key={worker.id} className={`${glass} rounded-xl p-3`}>
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <div className={`w-2 h-2 rounded-full ${worker.available ? 'bg-green-500' : 'bg-gray-400'}`} />
                            <span className="text-sm font-medium">{worker.name}</span>
                          </div>
                          <button
                            onClick={() => assigned
                              ? setOwnerAddServiceWorkers(current => current.filter(item => item.id !== worker.id))
                              : setOwnerAddServiceWorkers(current => [...current, { id: worker.id, percent: worker.defaultPercent, payType: 'percent' }])}
                            className="px-3 py-1 rounded-lg text-xs shrink-0"
                            style={assigned ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                          >
                            {assigned ? 'Выбран' : 'Выбрать'}
                          </button>
                        </div>
                        {assigned && (
                          <div className="flex items-center gap-2 mt-2">
                            <button onClick={() => setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'fixed', fixedAmount: 0 } : item))}
                              className={`text-xs px-2 py-1 rounded ${assigned.payType === 'fixed' ? 'bg-indigo-600 text-white' : glass}`}>₽</button>
                            <button onClick={() => setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'percent', fixedAmount: undefined } : item))}
                              className={`text-xs px-2 py-1 rounded ${assigned.payType === 'percent' ? 'bg-indigo-600 text-white' : glass}`}>%</button>
                            {assigned.payType === 'fixed' ? (
                              <input type="number" min={0} value={assigned.fixedAmount ?? ''}
                                onChange={e => { const r = e.target.value; if (r === '') { setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: undefined } : item)); return; } const n = parseInt(r); if (!isNaN(n)) { setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: Math.max(0, n) } : item)); } }}
                                className={`flex-1 ${inputCls} py-1.5`} placeholder="сумма" />
                            ) : (
                              <>
                                <span className={`text-xs ${sub}`}>%</span>
                                <input type="number" step="0.00001" min={0} max={100} value={assigned.percent === '' ? '' : assigned.percent}
                                  onChange={e => { const r = e.target.value; if (r === '') { setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }}
                                  onBlur={() => setOwnerAddServiceWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))}
                                  className={`flex-1 ${inputCls} py-1.5`} />
                              </>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
              </>
              )}

              {/* ── Итого ── */}
              {ownerAddServiceDraft.serviceId && (
                <>
                  <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />
                  <div className={`${glass} rounded-2xl p-4 space-y-2`}>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Итого</div>
                    <div className="flex justify-between items-center">
                      <span className={`text-sm ${sub}`}>Клиент заплатит</span>
                      <span className="text-sm font-semibold">{ownerAddServiceDraft.priceMode === 'subtract' ? '0 ₽ (не прибавляется)' : `+ ${ownerAddServiceDraft.price.toLocaleString('ru')} ₽`}</span>
                    </div>
                    {ownerAddServiceDraft.priceMode === 'subtract' && (
                      <div className="flex justify-between items-center">
                        <span className={`text-sm ${sub}`}>База зп мастеров основной услуги</span>
                        <span className="text-sm font-semibold text-red-500">- {ownerAddServiceDraft.price.toLocaleString('ru')} ₽</span>
                      </div>
                    )}
                    {ownerAddServiceDraft.isOutsource ? (
                      <div className="flex justify-between items-center">
                        <span className={`text-sm ${sub}`}>Аутсорсеру</span>
                        <span className="text-sm font-medium text-red-500">- {ownerAddServiceDraft.outsourceAmount.toLocaleString('ru')} ₽</span>
                      </div>
                    ) : ownerAddServiceWorkers.length > 0 && ownerAddServiceWorkers.map(item => {
                      const w = workers.find(wk => wk.id === item.id);
                      const pct = item.percent === '' ? 0 : item.percent;
                      const earned = dopWorkerEarned(ownerAddServiceDraft.price, item, ownerAddServiceWorkers);
                      const _svc = services.find(s => s.id === ownerAddServiceDraft.serviceId);
                      const _fixed = isFixedMasterService(services, _svc?.id, _svc?.name);
                      return (
                        <div key={item.id} className="flex justify-between items-center">
                          <span className={`text-sm ${sub}`}>{w?.name || 'Мастер'}{_fixed ? ` · фикс ${formatFixedMasterAmount()}` : item.payType === 'fixed' ? ` · ${(item.fixedAmount || 0).toLocaleString('ru')} ₽` : ` · ${pct}%`}</span>
                          <span className="text-sm font-medium text-green-500">{_fixed ? formatFixedMasterAmount() : `${earned.toLocaleString('ru')} ₽`}</span>
                        </div>
                      );
                    })}
                  </div>
                </>
              )}

              {ownerAddServiceError && (
                <div className="flex items-center gap-2 text-red-500 text-xs mt-2">
                  <AlertCircle size={14} strokeWidth={1.75} />{ownerAddServiceError}
                </div>
              )}

              <div className="flex gap-2 mt-4">
                <button onClick={() => setShowOwnerAddService(false)} className={`flex-1 py-3 rounded-2xl text-sm font-medium ${glass}`}>Отмена</button>
                <button onClick={() => void handleAddOwnerService()} disabled={ownerAddServiceSaving} className="flex-1 py-3 rounded-2xl text-sm font-semibold text-white disabled:opacity-50 min-h-[44px]" style={{ background: primary }}>
                  {ownerAddServiceSaving ? 'Добавление...' : 'Добавить'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* EDIT ADDITIONAL SERVICE MODAL */}
      <AnimatePresence>
        {ownerEditAsvcId && selectedBooking && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50"
            onClick={(e) => { if (e.target === e.currentTarget) setOwnerEditAsvcId(null); }}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[85vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Изменить доп. услугу</h3>
                <button onClick={() => setOwnerEditAsvcId(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <p className={`text-xs ${sub} mb-4`}>Для: {selectedBooking.clientName} ({selectedBooking.service})</p>

              {/* ── Цена и длительность ── */}
              <div className="grid grid-cols-2 gap-2">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                  <input className={inputCls} type="number" value={numberInputValue(ownerEditAsvcDraft.price)} onChange={e => setOwnerEditAsvcDraft(p => ({ ...p, price: numberFromInput(e.target.value) }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Длит. (мин)</label>
                  <input className={inputCls} type="number" value={numberInputValue(ownerEditAsvcDraft.duration)} onChange={e => setOwnerEditAsvcDraft(p => ({ ...p, duration: numberFromInput(e.target.value) }))} />
                </div>
              </div>

              <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />

              {/* ── Режим применения цены ── */}
              <div>
                <label className={`text-xs ${sub} block mb-1`}>Применить к основной услуге</label>
                <div className="grid grid-cols-2 gap-2">
                  <button
                    onClick={() => setOwnerEditAsvcDraft(p => ({ ...p, priceMode: 'add' }))}
                    className="py-2.5 rounded-xl text-sm font-semibold transition"
                    style={ownerEditAsvcDraft.priceMode === 'add' ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                  >
                    + Плюс
                  </button>
                  <button
                    onClick={() => setOwnerEditAsvcDraft(p => ({ ...p, priceMode: 'subtract' }))}
                    className="py-2.5 rounded-xl text-sm font-semibold transition"
                    style={ownerEditAsvcDraft.priceMode === 'subtract' ? { background: '#EF4444', color: 'white' } : { background: 'rgba(239,68,68,0.12)', color: '#EF4444' }}
                  >
                    - Минус
                  </button>
                </div>
                {ownerEditAsvcDraft.priceMode === 'subtract' && (
                  <p className={`text-xs ${sub} mt-1.5`}>Сумма не прибавляется к стоимости клиента и вычитается из базы расчёта зп мастеров основной услуги</p>
                )}
              </div>

              <div className="border-t my-4" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }} />

              {/* ── Аутсорс ── */}
              <div className="mb-2">
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Аутсорс</span>
                  <input
                    type="checkbox"
                    checked={ownerEditAsvcDraft.isOutsource}
                    onChange={(event) => {
                      const checked = event.target.checked;
                      setOwnerEditAsvcDraft(p => ({ ...p, isOutsource: checked }));
                      if (checked) setOwnerEditAsvcWorkers([]);
                    }}
                  />
                </label>
                {ownerEditAsvcDraft.isOutsource && (
                  <OutsourcerFields
                    api={outsourcersApi}
                    outsourcerId={ownerEditAsvcDraft.outsourcerId}
                    onOutsourcerChange={(id) => setOwnerEditAsvcDraft(p => ({ ...p, outsourcerId: id }))}
                    amount={ownerEditAsvcDraft.outsourceAmount}
                    onAmountChange={(value) => setOwnerEditAsvcDraft(p => ({ ...p, outsourceAmount: value }))}
                    price={ownerEditAsvcDraft.price}
                    inputCls={inputCls}
                    sub={sub}
                  />
                )}
              </div>

              {!ownerEditAsvcDraft.isOutsource && (
              <>
              {/* ── Мастера ── */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <label className={`text-xs font-medium ${sub} uppercase tracking-wider`}>Назначить мастеров</label>
                  {ownerEditAsvcWorkers.length > 0 && (
                    <span className={`text-xs ${sub}`}>Выбрано: {ownerEditAsvcWorkers.length}</span>
                  )}
                </div>
                <div className="space-y-2 max-h-40 overflow-y-auto">
                  {workers.filter(w => (w.role === 'worker' || w.role === 'owner') && w.active).map(worker => {
                    const assigned = ownerEditAsvcWorkers.find(item => item.id === worker.id);
                    return (
                      <div key={worker.id} className={`${glass} rounded-xl p-3`}>
                        <div className="flex items-center justify-between gap-2">
                          <div className="flex items-center gap-2">
                            <div className={`w-2 h-2 rounded-full ${worker.available ? 'bg-green-500' : 'bg-gray-400'}`} />
                            <span className="text-sm font-medium">{worker.name}</span>
                          </div>
                          <button
                            onClick={() => assigned
                              ? setOwnerEditAsvcWorkers(current => current.filter(item => item.id !== worker.id))
                              : setOwnerEditAsvcWorkers(current => [...current, { id: worker.id, percent: worker.defaultPercent, payType: 'percent' }])}
                            className="px-3 py-1 rounded-lg text-xs shrink-0"
                            style={assigned ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                          >
                            {assigned ? 'Выбран' : 'Выбрать'}
                          </button>
                        </div>
                        {assigned && (
                          <div className="flex items-center gap-2 mt-2">
                            <button onClick={() => setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'fixed', fixedAmount: 0 } : item))}
                              className={`text-xs px-2 py-1 rounded ${assigned.payType === 'fixed' ? 'bg-indigo-600 text-white' : glass}`}>₽</button>
                            <button onClick={() => setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'percent', fixedAmount: undefined } : item))}
                              className={`text-xs px-2 py-1 rounded ${assigned.payType === 'percent' ? 'bg-indigo-600 text-white' : glass}`}>%</button>
                            {assigned.payType === 'fixed' ? (
                              <input type="number" min={0} value={assigned.fixedAmount ?? ''}
                                onChange={e => { const r = e.target.value; if (r === '') { setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: undefined } : item)); return; } const n = parseInt(r); if (!isNaN(n)) { setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: Math.max(0, n) } : item)); } }}
                                className={`flex-1 ${inputCls} py-1.5`} placeholder="сумма" />
                            ) : (
                              <>
                                <span className={`text-xs ${sub}`}>%</span>
                                <input type="number" step="0.00001" min={0} max={100} value={assigned.percent === '' ? '' : assigned.percent}
                                  onChange={e => { const r = e.target.value; if (r === '') { setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }}
                                  onBlur={() => setOwnerEditAsvcWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))}
                                  className={`flex-1 ${inputCls} py-1.5`} />
                              </>
                            )}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
              </>
              )}

              {ownerEditAsvcError && (
                <div className="flex items-center gap-2 text-red-500 text-xs mt-2">
                  <AlertCircle size={14} strokeWidth={1.75} />{ownerEditAsvcError}
                </div>
              )}

              <div className="flex gap-2 mt-4">
                <button onClick={() => setOwnerEditAsvcId(null)} className={`flex-1 py-3 rounded-2xl text-sm font-medium ${glass}`}>Отмена</button>
                <button onClick={() => void handleSaveOwnerEditAsvc()} disabled={ownerEditAsvcSaving} className="flex-1 py-3 rounded-2xl text-sm font-semibold text-white disabled:opacity-50 min-h-[44px]" style={{ background: primary }}>
                  {ownerEditAsvcSaving ? 'Сохранение...' : 'Сохранить'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ OWNER NEW BOOKING MODAL в”Ђв”Ђ */}
      <AnimatePresence>
        {showOwnerNewBooking && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50"
            onClick={(e) => { if (e.target === e.currentTarget) closeOwnerNewBookingModal(); }}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl w-full max-w-sm relative flex flex-col`}>
              <div className="sticky top-0 z-10 p-4 border-b flex justify-between items-center" style={{ background: surface, borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto absolute left-1/2 -translate-x-1/2 top-2" />
                <h3 className="font-semibold mt-2">Новая запись</h3>
                <button onClick={closeOwnerNewBookingModal} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              {/* Scrollable content container */}
              <div
                className="overflow-y-auto"
                style={{ maxHeight: window.innerWidth < 768 ? `${modalMaxHeight}px` : undefined }}
              >
                <AnimatePresence>
                  {ownerNewBookingSaveSuccess && (
                    <motion.div initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }}
                      className="absolute inset-0 flex items-center justify-center z-10" style={{ background: isDark ? 'rgba(14,22,36,0.95)' : 'rgba(255,255,255,0.95)' }}>
                      <div className="text-center">
                        <motion.div initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: 'spring', stiffness: 200, delay: 0.1 }}
                          className="w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-4" style={{ background: `${primary}20` }}>
                          <Check size={28} strokeWidth={1.75} style={{ color: primary }} />
                        </motion.div>
                        <div className="font-semibold">Запись сохранена!</div>
                        <div className={`text-sm ${sub} mt-1`}>{ownerNewBookingSaveSuccess === 'notify' ? 'Мастера уведомлены' : OWNER_BOOKING_STATUS_OPTIONS.find((o) => o.value === ownerNewBookingForm.status)?.label || ownerNewBookingForm.status}</div>
                      </div>
                    </motion.div>
                  )}
                </AnimatePresence>
                <div className="p-4 space-y-3">
                {[
                  { label: 'Клиент (необязательно)', key: 'clientName', placeholder: 'Введите имя клиента', type: 'text' },
                  { label: 'Телефон (необязательно)', key: 'clientPhone', placeholder: '+7 (___) ___-__-__', type: 'tel' },
                  { label: 'Автомобиль (необязательно)', key: 'car', placeholder: 'Lada Vesta', type: 'text' },
                  { label: 'Номер (необязательно)', key: 'plate', placeholder: 'а123вс777', type: 'text' },
                ].map(f => (
                  <div key={f.key}>
                    <label className={`text-xs ${sub} block mb-1`}>{f.label}</label>
                    {f.key === 'plate' ? (
                      <div className="flex gap-1.5">
                        <div className="flex flex-col gap-1 shrink-0">
                          {(['russian', 'motorcycle', 'foreign'] as PlateType[]).map((t) => (
                            <button key={t} type="button"
                              className={`text-[10px] px-1.5 py-0.5 rounded ${ownerNewBookingForm.plateType === t ? 'text-white font-medium' : `${sub}`}`}
                              style={ownerNewBookingForm.plateType === t ? { background: primary } : {}}
                              onClick={() => setOwnerNewBookingForm(p => ({ ...p, plateType: t }))}
                            >{t === 'russian' ? 'Авто' : t === 'motorcycle' ? 'Мото' : 'Ино'}</button>
                          ))}
                        </div>
                        <input className={`${inputCls} flex-1 ${ownerNewBookingErrors[f.key as keyof typeof ownerNewBookingErrors] ? 'border-red-400' : ''}`} type={f.type}
                          placeholder={ownerNewBookingForm.plateType === 'motorcycle' ? '1234ав77' : ownerNewBookingForm.plateType === 'foreign' ? 'xyz1234' : 'а123вс777'}
                          maxLength={ownerNewBookingForm.plateType === 'foreign' ? 15 : 9}
                          value={(ownerNewBookingForm as any)[f.key]} onChange={e => {
                            const nextValue = normalizePlateInput(e.target.value, ownerNewBookingForm.plateType);
                            setOwnerNewBookingForm(p => ({ ...p, [f.key]: nextValue }));
                            if (f.key === 'clientName' || f.key === 'clientPhone' || f.key === 'car' || f.key === 'plate') {
                              setOwnerNewBookingErrors((current) => ({ ...current, [f.key]: undefined, general: undefined }));
                            }
                          }} />
                      </div>
                    ) : (
                      <div className="flex gap-1.5 items-center">
                        <input className={`${inputCls} flex-1 ${ownerNewBookingErrors[f.key as keyof typeof ownerNewBookingErrors] ? 'border-red-400' : ''}`} type={f.type} placeholder={f.placeholder}
                          value={(ownerNewBookingForm as any)[f.key]} onChange={e => {
                            const nextValue = e.target.value;
                            setOwnerNewBookingForm(p => ({ ...p, [f.key]: nextValue }));
                            if (f.key === 'clientName' || f.key === 'clientPhone' || f.key === 'car') {
                              setOwnerNewBookingErrors((current) => ({ ...current, [f.key]: undefined, general: undefined }));
                            }
                          }} />
                        {f.key === 'clientName' && (
                          <button type="button" onClick={() => setShowOwnerClientSearch(true)}
                            className="w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold shrink-0"
                            style={{ background: `${primary}20`, color: primary }}>
                            ?
                          </button>
                        )}
                      </div>
                    )}
                    {(f.key === 'clientName' && ownerNewBookingErrors.clientName) && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.clientName}</div>}
                    {(f.key === 'clientPhone' && ownerNewBookingErrors.clientPhone) && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.clientPhone}</div>}
                    {(f.key === 'car' && ownerNewBookingErrors.car) && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.car}</div>}
                    {(f.key === 'plate' && ownerNewBookingErrors.plate) && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.plate}</div>}
                  </div>
                ))}
                {ownerNewBookingClientVehicles.length > 0 && (
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Авто клиента</label>
                    <div className="flex flex-wrap gap-1.5">
                      {ownerNewBookingClientVehicles.map((vehicle, index) => {
                        const isActive = normalizeVehicleInput(vehicle.car || '') === normalizeVehicleInput(ownerNewBookingForm.car)
                          && normalizePlateInput(vehicle.plate || '', (vehicle.plateType as PlateType) || 'russian') === normalizePlateInput(ownerNewBookingForm.plate, ownerNewBookingForm.plateType);
                        return (
                          <button key={index} type="button" onClick={() => {
                            setOwnerNewBookingForm(p => ({ ...p, car: vehicle.car || '', plate: vehicle.plate || '', plateType: (vehicle.plateType as PlateType) || 'russian' }));
                            setOwnerNewBookingErrors((current) => ({ ...current, car: undefined, plate: undefined, general: undefined }));
                          }}
                            className={`text-xs px-2.5 py-1.5 rounded-xl border transition hover:opacity-80 ${isActive ? 'text-white font-medium' : `${sub}`}`}
                            style={isActive ? { background: primary, borderColor: primary } : { borderColor: isDark ? 'rgba(255,255,255,0.12)' : 'rgba(0,0,0,0.08)' }}>
                            {[vehicle.car, vehicle.plate].filter(Boolean).join(' · ') || 'Авто'}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Услуга</label>
                  <ServiceSearchSelect
                    value={ownerNewBookingForm.serviceId}
                    services={services}
                    selectCls={selectCls}
                    inputCls={inputCls}
                    glass={glass}
                    text={text}
                    sub={sub}
                    primary={primary}
                    isDark={isDark}
                    onCreateNew={handleCreateServiceFromQuery}
                    onChange={serviceId => {
                      const svc = services.find(s => s.id === serviceId);
                      setOwnerNewBookingForm(p => {
                        const prevSvc = services.find(s => s.id === p.serviceId);
                        const wasDefaultPrice = p.price === 0 || (prevSvc && p.price === prevSvc.price);
                        return {
                          ...p,
                          serviceId,
                          service: svc?.name || '',
                          price: wasDefaultPrice ? (svc?.price || 0) : p.price,
                          duration: svc?.duration || 30,
                          box: ownerPickDefaultBookingBox(serviceId, services, boxes, bookings, p.date, p.time, svc?.duration || 30),
                        };
                      });
                      setOwnerNewBookingErrors((current) => ({ ...current, general: undefined }));
                    }}
                  />
                </div>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                    <input className={inputCls} type="number" value={numberInputValue(ownerNewBookingForm.price)} onChange={e => setOwnerNewBookingForm(p => ({ ...p, price: numberFromInput(e.target.value) }))} />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Длит. (мин)</label>
                    <input className={inputCls} type="number" value={numberInputValue(ownerNewBookingForm.duration)} onChange={e => {
                      const nextDuration = numberFromInput(e.target.value);
                      setOwnerNewBookingForm(p => ({
                        ...p,
                        duration: nextDuration,
                        box: ownerPickDefaultBookingBox(p.serviceId, services, boxes, bookings, p.date, p.time, nextDuration),
                      }));
                    }} />
                  </div>
                </div>
                <div className={`rounded-2xl px-3 py-3 text-sm ${glass}`}>
                  Для базы клиентов можно выбрать статус "Прошлая завершённая": такая запись сохраняется в истории и будет видна клиенту после первого входа по этому телефону.
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Статус записи</label>
                  <select
                    className={selectCls}
                    value={ownerNewBookingForm.status}
                    onChange={(event) => {
                      const nextStatus = event.target.value as BookingStatus;
                      setOwnerNewBookingForm((current) => ({
                        ...current,
                        status: nextStatus,
                        date: nextStatus === 'admin_review' ? current.date : (current.date || todayLabel),
                        time: nextStatus === 'admin_review' ? current.time : (current.time || '10:00'),
                        box: ownerBookingStatusRequiresScheduledSlot(nextStatus)
                          ? ownerPickDefaultBookingBox(
                            current.serviceId,
                            services,
                            boxes,
                            bookings,
                            nextStatus === 'admin_review' ? current.date : (current.date || todayLabel),
                            nextStatus === 'admin_review' ? current.time : (current.time || '10:00'),
                            current.duration,
                          )
                          : current.box,
                      }));
                      setOwnerNewBookingErrors((current) => ({ ...current, date: undefined, time: undefined, general: undefined }));
                    }}
                  >
                    {OWNER_BOOKING_STATUS_OPTIONS.map((option) => (
                      <option key={option.value} value={option.value}>{option.label}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата (можно выбрать прошлую)</label>
                  <input className={inputCls} type="date" value={toISODate(ownerNewBookingForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    const nextDate = val ? formatDate(val) : e.target.value;
                    setOwnerNewBookingForm(p => ({
                      ...p,
                      date: nextDate,
                      box: ownerPickDefaultBookingBox(p.serviceId, services, boxes, bookings, nextDate, p.time, p.duration),
                    }));
                    setOwnerNewBookingErrors((current) => ({ ...current, date: undefined, general: undefined }));
                  }} />
                  {ownerNewBookingErrors.date && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.date}</div>}
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Время (выпадающий список)</label>
                  <select className={selectCls} value={ownerNewBookingForm.time} onChange={e => {
                    const nextTime = e.target.value;
                    setOwnerNewBookingForm(p => ({
                      ...p,
                      time: nextTime,
                      box: ownerPickDefaultBookingBox(p.serviceId, services, boxes, bookings, p.date, nextTime, p.duration),
                    }));
                    setOwnerNewBookingErrors((current) => ({ ...current, time: undefined, general: undefined }));
                  }}>
                    <option value="">--:--</option>
                    {TIME_SLOTS.map(slot => <option key={slot} value={slot}>{slot}</option>)}
                  </select>
                  {ownerNewBookingErrors.time && <div className="mt-1 text-xs text-red-500">{ownerNewBookingErrors.time}</div>}
                </div>
                {ownerNewBookingForm.date.trim() && ownerNewBookingForm.time.trim() ? (
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>{ownerNewBookingLocationLabel}</label>
                    <select className={selectCls} value={ownerNewBookingForm.box} onChange={e => setOwnerNewBookingForm(p => ({ ...p, box: e.target.value }))}>
                      {boxes.filter(b => b.active).map(b => <option key={b.id} value={b.name}>{b.name}</option>)}
                    </select>
                  </div>
                ) : (
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>{ownerNewBookingLocationLabel}</label>
                    <div className={`${inputCls} ${sub}`}>Помещение можно выбрать позже, когда будет согласовано время</div>
                  </div>
                )}
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Аутсорс</span>
                  <input
                    type="checkbox"
                    checked={ownerNewBookingForm.isOutsource}
                    onChange={(event) => {
                      const checked = event.target.checked;
                      setOwnerNewBookingForm(p => ({ ...p, isOutsource: checked }));
                    }}
                  />
                </label>
                {ownerNewBookingForm.isOutsource && (
                  <OutsourcerFields
                    api={outsourcersApi}
                    outsourcerId={ownerNewBookingForm.outsourcerId}
                    onOutsourcerChange={(id) => setOwnerNewBookingForm(p => ({ ...p, outsourcerId: id }))}
                    amount={ownerNewBookingForm.outsourceAmount}
                    onAmountChange={(value) => setOwnerNewBookingForm(p => ({ ...p, outsourceAmount: value }))}
                    price={ownerNewBookingForm.price}
                    inputCls={inputCls}
                    sub={sub}
                  />
                )}
                {(() => {
                  const _svc = services.find(s => s.id === ownerNewBookingForm.serviceId);
                  const _isFixed = isFixedMasterService(services, _svc?.id, _svc?.name);
                  return (
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className={`text-xs ${sub} block`}>Назначить мастеров</label>
                    <span className={`text-xs ${sub}`}>{_isFixed ? `Фикс ${formatFixedMasterAmount()}` : ownerNewBookingWorkers.some(w => w.payType === 'fixed') ? `Выбрано: ${ownerNewBookingWorkers.length}` : `Сумма: ${totalOwnerNewBookingPercent}%`}</span>
                  </div>
                  <div className="space-y-2">
                    {ownerNewBookingMasterWorkers.map(worker => {
                      const assigned = ownerNewBookingWorkers.find(item => item.id === worker.id);
                      return (
                        <div key={worker.id} className={`${glass} rounded-xl p-3`}>
                          <div className="flex items-center justify-between gap-2">
                            <div className="min-w-0">
                              <div className="flex items-center gap-2">
                                <div className={`w-2 h-2 rounded-full ${worker.available ? 'bg-green-500' : 'bg-gray-400'}`} />
                                <span className="text-sm font-medium">{worker.name}</span>
                              </div>
                              <div className={`text-xs ${sub} mt-1 truncate`}>{worker.specialty || worker.experience}</div>
                            </div>
                            <button
                              onClick={() => assigned
                                ? setOwnerNewBookingWorkers(current => current.filter(item => item.id !== worker.id))
                                : setOwnerNewBookingWorkers(current => [...current, { id: worker.id, percent: worker.defaultPercent, payType: 'percent' }])}
                              className="px-3 py-1 rounded-lg text-xs transition-all shrink-0"
                              style={assigned ? { background: primary, color: 'white' } : { background: `${primary}15`, color: primary }}
                            >
                              {assigned ? 'Выбран' : 'Выбрать'}
                            </button>
                          </div>
                          {assigned && (
                            <div className="flex items-center gap-2 mt-2">
                              {_isFixed ? (
                                <span className={`text-xs font-medium ${sub}`}>{formatFixedMasterAmount()}</span>
                              ) : (
                                <>
                                  <button onClick={() => setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'fixed', fixedAmount: 0 } : item))}
                                    className={`text-xs px-2 py-1 rounded ${assigned.payType === 'fixed' ? 'bg-indigo-600 text-white' : glass}`}>₽</button>
                                  <button onClick={() => setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, payType: 'percent', fixedAmount: undefined } : item))}
                                    className={`text-xs px-2 py-1 rounded ${assigned.payType === 'percent' ? 'bg-indigo-600 text-white' : glass}`}>%</button>
                                  {assigned.payType === 'fixed' ? (
                                    <input type="number" min={0} value={assigned.fixedAmount ?? ''}
                                      onChange={e => { const r = e.target.value; if (r === '') { setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: undefined } : item)); return; } const n = parseInt(r); if (!isNaN(n)) { setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, fixedAmount: Math.max(0, n) } : item)); } }}
                                      className={`flex-1 ${inputCls} py-1.5`} placeholder="сумма" />
                                  ) : (
                                    <>
                                      <span className={`text-xs ${sub}`}>%</span>
                                      <input
                                        type="number"
                                        step="0.00001"
                                        min={0}
                                        max={100}
                                        value={assigned.percent === '' ? '' : assigned.percent}
                                        onChange={e => { const r = e.target.value; if (r === '') { setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: '' } : item)); return; } const n = parseFloat(r); if (!isNaN(n)) { setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: Math.min(100, Math.max(0, n)) } : item)); } }}
                                        onBlur={() => setOwnerNewBookingWorkers(current => current.map(item => item.id === worker.id ? { ...item, percent: item.percent === '' ? 0 : item.percent } : item))}
                                        className={`flex-1 ${inputCls} py-1.5`}
                                      />
                                    </>
                                  )}
                                </>
                              )}
                            </div>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
                  );
                })()}
                {!ownerNewBookingForm.isOutsource && ownerNewBookingForm.serviceId && ownerNewBookingWorkers.length === 0 && (
                  <div className="flex items-center gap-2 text-amber-600 text-xs rounded-xl px-3 py-2" style={{ background: 'rgba(245,158,11,0.12)' }}>
                    <AlertCircle size={14} strokeWidth={1.75} />Услуга назначена, но мастер не выбран — не забудьте назначить исполнителя
                  </div>
                )}
                {/* Materials section */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className={`text-xs ${sub} block`}>Материалы</label>
                    <button onClick={() => { setOwnerMaterialPickerCategory(null); setShowOwnerMaterialPicker(true); }}
                      className="px-3 py-1 rounded-lg text-xs transition-all shrink-0"
                      style={{ background: `${primary}15`, color: primary }}>+ Выбрать материал</button>
                  </div>
                  {ownerNewBookingMaterials.length > 0 && (
                    <div className="space-y-2 mb-2">
                      {ownerNewBookingMaterials.map((mat, idx) => {
                        const parsedQty = typeof mat.qty === 'string' ? parseFloat(mat.qty) : mat.qty;
                        const safeQty = (!isNaN(parsedQty) && parsedQty > 0) ? parsedQty : 0;
                        return (
                        <div key={idx} className={`${glass} rounded-xl px-3 py-2 flex items-center justify-between gap-2`}>
                          <div className="min-w-0 flex-1">
                            <div className="text-sm font-medium">{mat.name}</div>
                            <div className={`text-xs ${sub}`}>{safeQty} {mat.unit} × {mat.unitPrice.toLocaleString('ru')} ₽ = {(safeQty * mat.unitPrice).toLocaleString('ru')} ₽</div>
                          </div>
                          <div className="flex items-center gap-1 shrink-0">
                            <input type="text" inputMode="decimal"
                              value={typeof mat.qty === 'string' ? mat.qty : (mat.qty === 0 ? '' : String(mat.qty))}
                              onChange={e => {
                                const raw = e.target.value.replace(',', '.');
                                setOwnerNewBookingMaterials(current => current.map((m, i) => i === idx ? { ...m, qty: raw } : m));
                              }}
                              onBlur={() => {
                                if (typeof mat.qty === 'string') {
                                  const val = parseFloat(mat.qty);
                                  setOwnerNewBookingMaterials(current => current.map((m, i) => i === idx ? { ...m, qty: (!isNaN(val) && val > 0) ? val : 1 } : m));
                                }
                              }}
                              className="w-14 text-center text-xs py-1 rounded-lg" style={{ background: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)' }} />
                            <select value={mat.unit}
                              onChange={e => setOwnerNewBookingMaterials(current => current.map((m, i) => i === idx ? { ...m, unit: e.target.value } : m))}
                              className="text-xs py-1 rounded-lg px-1" style={{ background: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.04)' }}>
                              {STOCK_UNITS.map(u => <option key={u} value={u}>{u}</option>)}
                            </select>
                            <button onClick={() => setOwnerNewBookingMaterials(current => current.filter((_, i) => i !== idx))}
                              className="p-1 rounded text-red-500"><X size={14} strokeWidth={1.75} /></button>
                          </div>
                        </div>
                        );
                      })}
                    </div>
                  )}
                  {ownerNewBookingMaterials.length === 0 && (
                    <div className={`text-xs ${sub} mb-2`}>Материалы не выбраны</div>
                  )}
                </div>
                {/* Material picker modal */}
                <AnimatePresence>
                  {showOwnerMaterialPicker && (
                    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50"
                      onClick={() => setShowOwnerMaterialPicker(false)}>
                      <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                        onClick={(e) => e.stopPropagation()}
                        className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl w-full max-w-sm max-h-[60vh] flex flex-col`}>
                        <div className="p-4 border-b shrink-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                          <div className="flex justify-between items-center mb-2">
                            <h3 className="font-semibold">Выбрать материал</h3>
                            <button onClick={() => setShowOwnerMaterialPicker(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                          </div>
                          <div className="flex gap-1.5 flex-wrap">
                            <button onClick={() => setOwnerMaterialPickerCategory(null)}
                              className={`text-xs px-2.5 py-1 rounded-full ${!ownerMaterialPickerCategory ? 'text-white font-medium' : glass}`}
                              style={!ownerMaterialPickerCategory ? { background: primary } : {}}>Все</button>
                            {stockCategories.filter(c => !c.parentId).map(cat => (
                              <button key={cat.id} onClick={() => setOwnerMaterialPickerCategory(cat.id)}
                                className={`text-xs px-2.5 py-1 rounded-full ${ownerMaterialPickerCategory === cat.id ? 'text-white font-medium' : glass}`}
                                style={ownerMaterialPickerCategory === cat.id ? { background: primary } : {}}>{cat.name}</button>
                            ))}
                          </div>
                        </div>
                        <div className="overflow-y-auto p-4 space-y-2">
                          {stockItems
                            .filter(item => {
                              if (!ownerMaterialPickerCategory) return true;
                              const catIds = stockCategoryIdsWithDescendants(ownerMaterialPickerCategory, stockCategories);
                              return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === ownerMaterialPickerCategory)?.name;
                            })
                            .filter(item => item.qty > 0)
                            .map(item => (
                              <div key={item.id} className={`${glass} rounded-xl p-3 flex items-center justify-between gap-3`}>
                                <div className="min-w-0 flex-1">
                                  <div className="text-sm font-medium">{item.name}</div>
                                  <div className={`text-xs ${sub}`}>В наличии: {item.qty} {item.unit} · {item.unitPrice.toLocaleString('ru')} ₽/{item.unit}</div>
                                </div>
                                <button onClick={() => {
                                  if (!ownerNewBookingMaterials.find(m => m.stockItemId === item.id)) {
                                    setOwnerNewBookingMaterials(current => [...current, { stockItemId: item.id, name: item.name, qty: '', unit: item.unit, unitPrice: item.unitPrice }]);
                                  }
                                  setShowOwnerMaterialPicker(false);
                                }}
                                  className="px-3 py-1.5 rounded-lg text-xs shrink-0 text-white"
                                  style={{ background: primary }}>Выбрать</button>
                              </div>
                            ))}
                          {stockItems.filter(item => {
                            if (!ownerMaterialPickerCategory) return true;
                            const catIds = stockCategoryIdsWithDescendants(ownerMaterialPickerCategory, stockCategories);
                            return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === ownerMaterialPickerCategory)?.name;
                          }).filter(item => item.qty > 0).length === 0 && (
                            <div className={`text-sm ${sub} text-center py-6`}>Нет материалов в этой категории</div>
                          )}
                        </div>
                      </motion.div>
                    </motion.div>
                  )}
                </AnimatePresence>
                {!isFixedMasterService(services, ownerNewBookingForm.service, services.find(s => s.id === ownerNewBookingForm.service)?.name) && ownerNewBookingWorkers.some(w => w.payType !== 'fixed') && totalOwnerNewBookingPercent > 100 && (
                  <div className="flex items-center gap-2 text-red-500 text-xs"><AlertCircle size={14} strokeWidth={1.75} />Сумма процентов мастеров превышает 100%</div>
                )}
                {ownerNewBookingErrors.general && (
                  <div className="flex items-center gap-2 text-red-500 text-xs"><AlertCircle size={14} strokeWidth={1.75} />{ownerNewBookingErrors.general}</div>
                )}
                <BookingClientNote
                  inputClassName={inputCls}
                  labelClassName={`text-xs ${sub} block mb-1`}
                  value={ownerNewBookingNote}
                  onChange={(text) => setOwnerNewBookingForm((form) => ({ ...form, noteEdit: { clientId: ownerNewBookingClient?.id, text } }))}
                />
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Как узнал о нас</label>
                  <BookingReferralSourceSelect
                    className={selectCls}
                    value={ownerNewBookingForm.referralSource ?? ownerNewBookingClient?.referralSource ?? ''}
                    onChange={(referralSource) => setOwnerNewBookingForm((form) => ({ ...form, referralSource }))}
                  />
                </div>
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Повторный визит</span>
                  <input
                    type="checkbox"
                    checked={ownerNewBookingForm.isRepeatVisit}
                    onChange={(event) => setOwnerNewBookingForm((current) => ({ ...current, isRepeatVisit: event.target.checked }))}
                  />
                </label>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Способ оплаты</label>
                  <select className={selectCls} value={ownerNewBookingForm.paymentType} onChange={e => setOwnerNewBookingForm(p => ({ ...p, paymentType: e.target.value as 'cash' | 'transfer' | 'invoice' }))}>
                    <option value="cash">Наличные</option>
                    <option value="transfer">Перевод</option>
                    <option value="invoice">По счёту</option>
                  </select>
                </div>
                <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                  <span>Оплачено</span>
                  <input
                    type="checkbox"
                    checked={ownerNewBookingForm.paymentSettled}
                    onChange={(event) => setOwnerNewBookingForm((current) => ({ ...current, paymentSettled: event.target.checked }))}
                  />
                </label>
              </div>
              <div className="p-4 space-y-2">
                <button onClick={() => { void handleSaveOwnerNewBooking(true); }} disabled={!ownerNewBookingForm.serviceId || (ownerNewBookingWorkers.some(w => w.payType !== 'fixed') && totalOwnerNewBookingPercent > 100) || ownerNewBookingSaving} className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-50 min-h-[44px] min-w-[44px]" style={{ background: primary }}>
                  {ownerNewBookingSaving ? 'Сохранение...' : 'Сохранить и уведомить'}
                </button>
                <button onClick={() => { void handleSaveOwnerNewBooking(false); }} disabled={!ownerNewBookingForm.serviceId || (ownerNewBookingWorkers.some(w => w.payType !== 'fixed') && totalOwnerNewBookingPercent > 100) || ownerNewBookingSaving} className={`w-full py-3 rounded-2xl font-medium ${glass} disabled:opacity-50 min-h-[44px] min-w-[44px]`}>
                  Сохранить без уведомления
                </button>
              </div>
              </div>{/* end overflow-y-auto */}
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* OWNER CLIENT SEARCH MODAL (from + button) */}
      <AnimatePresence>
        {showOwnerClientSearch && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50" onClick={() => setShowOwnerClientSearch(false)}>
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              onClick={(e: React.MouseEvent) => e.stopPropagation()}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl w-full max-w-md max-h-[70vh] flex flex-col`}>
              <div className="p-4 border-b shrink-0" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.06)' }}>
                <div className="flex justify-between items-center mb-3">
                  <h3 className="font-semibold">Найденные клиенты</h3>
                  <button onClick={() => setShowOwnerClientSearch(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className={`text-xs ${sub}`}>
                  {(() => {
                    const q = ownerNewBookingForm.clientName.trim().toLowerCase();
                    const matches = q ? clients.filter(c => c.name.toLowerCase().includes(q)) : [];
                    return matches.length > 0 ? `Найдено ${matches.length} клиент${matches.length === 1 ? '' : 'ов'}` : 'Введите имя для поиска';
                  })()}
                </div>
              </div>
              <div className="overflow-y-auto p-4 space-y-2">
                {(() => {
                  const q = ownerNewBookingForm.clientName.trim().toLowerCase();
                  const matches = q ? clients.filter(c => c.name.toLowerCase().includes(q)) : [];
                  return matches.length > 0 ? matches.map(client => (
                    <button key={client.id} type="button" onClick={() => {
                      const mainVehicle = ownerClientMainVehicle(client.id);
                      setOwnerNewBookingForm(p => ({ ...p, clientId: client.id, clientName: client.name, clientPhone: client.phone, car: mainVehicle?.car || client.car || '', plate: mainVehicle?.plate || client.plate || '', plateType: ((mainVehicle?.plateType || client.plateType) as PlateType) || 'russian' }));
                      setShowOwnerClientSearch(false);
                    }}
                      className={`w-full text-left ${glass} rounded-2xl p-4 transition hover:opacity-80`}>
                      <div className="font-medium text-sm">{client.name}</div>
                      <div className={`text-xs ${sub} mt-0.5`}>{client.phone}</div>
                      {(() => {
                        const clientVehicles = ownerClientVehicles(client.id);
                        return clientVehicles.length > 0 ? (
                          <div className={`text-xs ${sub} mt-0.5`}>
                            {clientVehicles.map((vehicle, vehicleIndex) => (
                              <div key={vehicleIndex}>{[vehicle.car, vehicle.plate].filter(Boolean).join(' • ') || 'Авто'}</div>
                            ))}
                          </div>
                        ) : null;
                      })()}
                    </button>
                  )) : (
                    <div className={`text-sm ${sub} text-center py-8`}>
                      {q ? 'Ничего не найдено' : 'Начните вводить имя клиента'}
                    </div>
                  );
                })()}
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ EXPORT TOAST в”Ђв”Ђ */}
      <AnimatePresence>
        {exportSuccess && (
          <motion.div initial={{ opacity: 0, y: -60 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -60 }}
            className="fixed top-16 left-4 right-4 z-[100] flex items-center gap-3 p-3 rounded-2xl shadow-lg"
            style={{ background: surface, border: `1px solid ${accent}40` }}>
            <div className="w-8 h-8 rounded-full flex items-center justify-center shrink-0" style={{ background: `${accent}20` }}><Check size={16} strokeWidth={1.75} style={{ color: accent }} /></div>
              <div>
                <div className="text-sm font-medium">{exportSuccess.title}</div>
                <div className={`text-xs ${sub}`}>{exportSuccess.subtitle}</div>
              </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ EDIT EXPENSE MODAL (task 5.3) в”Ђв”Ђ */}
      <AnimatePresence>
        {editingExpense && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[90vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Редактировать расход</h3>
                <button onClick={() => setEditingExpense(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Название</label>
                  <input className={inputCls} placeholder="Название расхода..." value={editExpenseForm.title} onChange={e => setEditExpenseForm(p => ({ ...p, title: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label>
                  <input className={inputCls} type="number" placeholder="0" value={editExpenseForm.amount} onChange={e => setEditExpenseForm(p => ({ ...p, amount: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория</label>
                  <select className={selectCls} value={editExpenseForm.category} onChange={e => setEditExpenseForm(p => ({ ...p, category: e.target.value }))}>
                    {EXPENSE_CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
                  </select>
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата (ДД.ММ.ГГГГ)</label>
                  <input className={inputCls} type="date" value={toISODate(editExpenseForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setEditExpenseForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                  {editExpenseForm.date && !/^\d{2}\.\d{2}\.\d{4}$/.test(editExpenseForm.date) && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Примечание</label>
                  <input className={inputCls} placeholder="Необязательно..." value={editExpenseForm.note} onChange={e => setEditExpenseForm(p => ({ ...p, note: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория услуги</label>
                  <select className={selectCls} value={editExpenseForm.resourceGroup} onChange={e => setEditExpenseForm(p => ({ ...p, resourceGroup: e.target.value as '' | 'wash' | 'detailing' | 'general' }))}>
                    <option value="">Без копилки</option>
                    <option value="general">Общая копилка</option>
                    <option value="wash">Автомойка</option>
                    <option value="detailing">Детейлинг</option>
                  </select>
                  {editExpenseForm.resourceGroup && !['Зарплата', 'Зарплаты'].includes(editExpenseForm.category) && (
                    <p className="text-[11px] mt-1.5" style={{ color: accent }}>Списание из копилки {resourceGroupLabel(editExpenseForm.resourceGroup)}</p>
                  )}
                </div>
              </div>
              {editFinanceError && (
                <div className="flex items-center gap-2 text-xs mb-3" style={{ color: '#FF6B6B' }}>
                  <AlertCircle size={13} strokeWidth={1.75} />
                  {editFinanceError}
                </div>
              )}
              <div className="flex gap-2">
                <button
                  onClick={() => setEditingExpense(null)}
                  className={`flex-1 py-3 rounded-2xl font-semibold text-sm ${glass}`}
                >
                  Отмена
                </button>
                <button
                  onClick={() => { void handleSaveExpense(); }}
                  disabled={editFinanceLoading}
                  className="flex-1 py-3 rounded-2xl font-semibold text-white text-sm disabled:opacity-50 flex items-center justify-center gap-2"
                  style={{ background: '#FF6B6B' }}
                >
                  {editFinanceLoading ? (
                    <><RefreshCw size={14} strokeWidth={1.75} className="animate-spin" /> Сохранение...</>
                  ) : 'Сохранить'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ EDIT INCOME MODAL (task 6.3) в”Ђв”Ђ */}
      <AnimatePresence>
        {editingIncome && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[70] flex items-end justify-center bg-black/50">
            <motion.div initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[90vh] overflow-y-auto`}>
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Редактировать доход</h3>
                <button onClick={() => setEditingIncome(null)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="space-y-3 mb-4">
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Сумма (₽)</label>
                  <input className={inputCls} type="number" placeholder="0" value={editIncomeForm.amount} onChange={e => setEditIncomeForm(p => ({ ...p, amount: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Источник / описание</label>
                  <input className={inputCls} placeholder="Аренда, продажа товара..." value={editIncomeForm.source} onChange={e => setEditIncomeForm(p => ({ ...p, source: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Дата (ДД.ММ.ГГГГ)</label>
                  <input className={inputCls} type="date" value={toISODate(editIncomeForm.date)} onChange={e => {
                    const val = parseFlexibleDate(e.target.value);
                    setEditIncomeForm(p => ({ ...p, date: val ? formatDate(val) : e.target.value }));
                  }} />
                  {editIncomeForm.date && !/^\d{2}\.\d{2}\.\d{4}$/.test(editIncomeForm.date) && (
                    <p className="text-xs mt-1" style={{ color: '#FF6B6B' }}>Введите дату в формате ДД.ММ.ГГГГ</p>
                  )}
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Примечание</label>
                  <input className={inputCls} placeholder="Необязательно..." value={editIncomeForm.note} onChange={e => setEditIncomeForm(p => ({ ...p, note: e.target.value }))} />
                </div>
                <div>
                  <label className={`text-xs ${sub} block mb-1`}>Категория услуги</label>
                  <select className={selectCls} value={editIncomeForm.resourceGroup} onChange={e => setEditIncomeForm(p => ({ ...p, resourceGroup: e.target.value as '' | 'wash' | 'detailing' | 'general' }))}>
                    <option value="">Без копилки</option>
                    <option value="general">Общая копилка</option>
                    <option value="wash">Автомойка</option>
                    <option value="detailing">Детейлинг</option>
                  </select>
                </div>
              </div>
              {editFinanceError && (
                <div className="flex items-center gap-2 text-xs mb-3" style={{ color: '#FF6B6B' }}>
                  <AlertCircle size={13} strokeWidth={1.75} />
                  {editFinanceError}
                </div>
              )}
              <div className="flex gap-2">
                <button
                  onClick={() => setEditingIncome(null)}
                  className={`flex-1 py-3 rounded-2xl font-semibold text-sm ${glass}`}
                >
                  Отмена
                </button>
                <button
                  onClick={() => { void handleSaveIncome(); }}
                  disabled={editFinanceLoading}
                  className="flex-1 py-3 rounded-2xl font-semibold text-white text-sm disabled:opacity-50 flex items-center justify-center gap-2"
                  style={{ background: primary }}
                >
                  {editFinanceLoading ? (
                    <><RefreshCw size={14} strokeWidth={1.75} className="animate-spin" /> Сохранение...</>
                  ) : 'Сохранить'}
                </button>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ MODAL: SERVICE SETTINGS в”Ђв”Ђ */}
      <AnimatePresence>
        {showServiceSettings && editingServiceId && (() => {
          const svcIndex = services.findIndex((s) => s.id === editingServiceId);
          const svc = svcIndex >= 0 ? services[svcIndex] : null;
          if (!svc) return null;
          const patch = (partial: Partial<Service>) =>
            setServicesState((p) => p.map((item, j) => (j === svcIndex ? { ...item, ...partial } : item)));
          const samplePrice = svc.price > 0 ? svc.price : 1000;
          const samplePercent = Number(workers.find((w) => w.active)?.defaultPercent ?? 50) || 50;
          const effectiveOrder = (() => {
            const filtered = (svc.splitOrder ?? []).filter(s => ORDER_STEPS.some(o => o.id === s));
            return filtered.length === ORDER_STEPS.length ? filtered : ORDER_STEPS.map(o => o.id);
          })();
          const svcMaterialsCost = (svc.materials ?? []).reduce((sum, m) => {
            const stockItem = stockItems.find(s => s.id === m.stockItemId);
            return sum + (stockItem ? Number(m.qty || 0) * stockItem.unitPrice : 0);
          }, 0);
          const applyMaterials = (list: Array<{ stockItemId: string; name: string; qty: number; unit: string }>) => {
            const cost = list.reduce((sum, m) => {
              const stockItem = stockItems.find(s => s.id === m.stockItemId);
              return sum + (stockItem ? Number(m.qty || 0) * stockItem.unitPrice : 0);
            }, 0);
            patch({ materials: list, materialConsumption: list.length > 0 ? Math.round(cost) : null });
          };
          const patchMaterialQty = (index: number, qty: number) => {
            const list = [...(svc.materials ?? [])];
            if (index >= list.length) return;
            list[index] = { ...list[index], qty };
            applyMaterials(list);
          };
          const removeMaterial = (index: number) => {
            const list = [...(svc.materials ?? [])];
            list.splice(index, 1);
            applyMaterials(list);
          };
          const servicePayloadForPreview = {
            id: svc.id, name: svc.name, category: svc.category, price: svc.price,
            duration: svc.duration, resourceGroup: svc.resourceGroup ?? '',
            washType: svc.washType ?? '', desc: svc.desc ?? '', active: svc.active !== false,
            materialConsumption: (svc.materials ?? []).length > 0 ? Math.round(svcMaterialsCost) : (svc.materialConsumption ?? null),
            isFixedMaster: Boolean(svc.isFixedMaster),
            masterPayType: svc.masterPayType || '', masterPayValue: svc.masterPayValue ?? 0,
            piggyPayType: svc.piggyPayType || '', piggyPayValue: svc.piggyPayValue ?? 0,
            ownerPayType: svc.ownerPayType || '', ownerPayValue: svc.ownerPayValue ?? 0,
            ownerSplitEnabled: svc.ownerSplitEnabled !== false,
            materials: svc.materials ?? [], splitOrder: svc.splitOrder ?? [],
            piggyTarget: svc.piggyTarget || '',
          };
          const previewBody = {
            service: servicePayloadForPreview,
            samplePrice, samplePercent,
          };
          const previewKey = JSON.stringify(previewBody);
          previewDraftRef.current = { key: previewKey, body: previewBody };
          // Симулятор: те же настройки, но свой сценарий (цены, кредит, жалоба, допы).
          const simPriceNum = simPrice === '' ? samplePrice : Math.max(0, numberFromInput(simPrice) || 0);
          const simPercentNum = simPercent === '' ? samplePercent : Math.max(0, Number(simPercent) || 0);
          const simComplaintNum = Math.max(0, Number(simComplaintPp) || 0);
          const simDopsBody = simDops
            .map((r, i) => {
              const rowPrice = Math.max(0, numberFromInput(r.price) || 0);
              if (rowPrice <= 0) return null;
              const rowFixed = r.payType === 'fixed' ? Math.max(0, numberFromInput(r.fixed) || 0) : null;
              const rowOutsource = r.outsourceAmount !== '';
              return {
                serviceId: r.serviceId || null,
                name: r.name.trim() || `Доп ${i + 1}`,
                price: rowPrice,
                priceMode: r.mode,
                isOutsource: rowOutsource,
                outsourceAmount: rowOutsource ? Math.max(0, numberFromInput(r.outsourceAmount) || 0) : null,
                workers: rowOutsource
                  ? []
                  : (rowFixed !== null
                    ? [{ percent: 0, payType: 'fixed', fixedAmount: rowFixed }]
                    : [{ percent: Math.max(0, Number(r.percent) || 0), payType: 'percent', fixedAmount: null }]),
              };
            })
            .filter((d): d is Exclude<typeof d, null> => d !== null);
          const simBody = {
            service: servicePayloadForPreview,
            samplePrice: simPriceNum, samplePercent: simPercentNum,
            complaintPenaltyPp: simComplaintNum, dops: simDopsBody,
            outsourceAmount: Math.max(0, Number(simOutsource) || 0) || null,
          };
          const simKey = JSON.stringify(simBody);
          simDraftRef.current = { key: simKey, body: simBody };
          const sim = simResult && simResult.key === simKey ? simResult.data : null;
          const localPreview = previewServiceSplit(
            { ...svc, materialConsumption: (svc.materials ?? []).length > 0 ? Math.round(svcMaterialsCost) : (svc.materialConsumption ?? 0) },
            samplePrice,
            samplePercent,
          );
          const canonical = canonicalPreview && canonicalPreview.key === previewKey ? canonicalPreview.data : null;
          const preview = canonical
            ? {
                ...localPreview,
                materials: canonical.materialsCost, net: canonical.net,
                master: canonical.masterTotal, piggy: canonical.piggyDeposit,
                owners: canonical.ownersTotal,
              }
            : localPreview;
          const total = Math.max(1, preview.materials + preview.master + preview.piggy + preview.owners);
          const distributed = Math.min(samplePrice, preview.materials + preview.master + preview.piggy + preview.owners);
          const formulaError = formulaTailError(svc);
          return (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[80] flex items-end justify-center bg-black/50" onClick={() => setShowServiceSettings(false)}>
              <motion.div
                initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                onClick={(e) => e.stopPropagation()}
                className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[92vh] overflow-y-auto`}
              >
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
                <div className="flex justify-between items-center mb-4">
                  <h3 className="font-semibold">Настройка услуги</h3>
                  <button onClick={() => setShowServiceSettings(false)} className={`p-1.5 rounded-lg ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className="mb-4">
                  <div className="relative">
                    <Search size={14} strokeWidth={1.75} className={`absolute left-3 top-1/2 -translate-y-1/2 ${sub}`} />
                    <input className={`${inputCls} pl-9`} type="text" placeholder="Поиск услуг..." value={serviceEditSearchQuery} onChange={e => { setServiceEditSearchQuery(e.target.value); setShowServiceMaterialPicker(false); }} />
                  </div>
                  {(() => {
                    const q = serviceEditSearchQuery.trim().toLowerCase();
                    const matches = q
                      ? services.filter(s => [s.name, s.category, s.desc].some(v => v.toLowerCase().includes(q)))
                      : [];
                    if (!q) return null;
                    return (
                      <div className={`${isDark ? 'bg-[#1C1C1F] border border-white/10' : 'bg-white border border-black/5 shadow-sm'} mt-1 rounded-2xl max-h-48 overflow-y-auto`}>
                        {matches.length === 0 ? (
                          <div className={`px-4 py-3 text-sm ${sub}`}>Ничего не найдено</div>
                        ) : (
                          matches.map((m) => {
                            const active = m.id === editingServiceId;
                            return (
                              <button
                                key={m.id}
                                type="button"
                                onClick={() => { setEditingServiceId(m.id); setServiceEditSearchQuery(''); }}
                                className={`w-full text-left px-4 py-3 text-sm transition-colors ${active ? 'font-medium' : 'hover:bg-black/5'}`}
                                style={{ color: active ? primary : undefined }}
                              >
                                <div className="flex items-center justify-between gap-2">
                                  <span className="truncate">{m.name}</span>
                                  <span className={`text-xs ${sub} shrink-0`}>{m.category}</span>
                                </div>
                              </button>
                            );
                          })
                        )}
                      </div>
                    );
                  })()}
                </div>
                <div className="space-y-4 mb-5">
                  {showServiceMaterialPicker ? (
                    <div>
                      <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Выбор материала со склада</div>
                      <div className="overflow-x-auto pb-1 flex gap-1.5 mb-2">
                        <button onClick={() => setServiceMaterialPickerCategory(null)}
                          className={`text-xs px-2.5 py-1 rounded-full ${!serviceMaterialPickerCategory ? 'text-white font-medium' : glass}`}
                          style={!serviceMaterialPickerCategory ? { background: primary } : {}}>Все</button>
                        {stockCategories.filter(c => !c.parentId).map(cat => (
                          <button key={cat.id} onClick={() => setServiceMaterialPickerCategory(cat.id)}
                            className={`text-xs px-2.5 py-1 rounded-full ${serviceMaterialPickerCategory === cat.id ? 'text-white font-medium' : glass}`}
                            style={serviceMaterialPickerCategory === cat.id ? { background: primary } : {}}>{cat.name}</button>
                        ))}
                      </div>
                      <div className="space-y-2">
                        {stockItems
                          .filter(item => {
                            if (!serviceMaterialPickerCategory) return true;
                            const catIds = stockCategoryIdsWithDescendants(serviceMaterialPickerCategory, stockCategories);
                            return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === serviceMaterialPickerCategory)?.name;
                          })
                          .filter(item => item.qty > 0)
                          .map(item => (
                            <div key={item.id} className={`${glass} rounded-xl p-3 flex items-center justify-between gap-3`}>
                              <div className="min-w-0 flex-1">
                                <div className="text-sm font-medium">{item.name}</div>
                                <div className={`text-xs ${sub}`}>В наличии: {item.qty} {item.unit} · {item.unitPrice.toLocaleString('ru')} ₽/{item.unit}</div>
                              </div>
                              <button onClick={() => {
                                if (!(svc.materials ?? []).some(m => m.stockItemId === item.id)) {
                                  applyMaterials([...(svc.materials ?? []), { stockItemId: item.id, name: item.name, qty: 0, unit: item.unit }]);
                                }
                                setShowServiceMaterialPicker(false);
                              }}
                                className="px-3 py-1.5 rounded-lg text-xs shrink-0 text-white"
                                style={{ background: primary }}>Выбрать</button>
                            </div>
                          ))}
                        {stockItems.filter(item => {
                          if (!serviceMaterialPickerCategory) return true;
                          const catIds = stockCategoryIdsWithDescendants(serviceMaterialPickerCategory, stockCategories);
                          return item.categoryId ? catIds.includes(item.categoryId) : item.category === stockCategories.find(c => c.id === serviceMaterialPickerCategory)?.name;
                        }).filter(item => item.qty > 0).length === 0 && (
                          <div className={`text-sm ${sub} text-center py-6`}>Нет материалов в этой категории</div>
                        )}
                      </div>
                      <button onClick={() => setShowServiceMaterialPicker(false)} className={`mt-3 w-full py-2.5 rounded-xl text-sm ${glass}`}>Назад к настройкам</button>
                    </div>
                  ) : (
                  <>
                  <div>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Основное</div>
                    <div className="space-y-2">
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Название</label>
                        <input className={inputCls} value={svc.name} onChange={e => patch({ name: e.target.value })} />
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Тип услуги</label>
                        <select
                          className={selectCls}
                          value={svc.category}
                          onChange={e => patch({ category: e.target.value, resourceGroup: serviceResourceGroupForCategory(e.target.value) })}
                        >
                          {SERVICE_TYPE_OPTIONS.map((option) => (
                            <option key={option.value} value={option.value}>{option.label}</option>
                          ))}
                        </select>
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                          <input className={inputCls} type="number" value={numberInputValue(svc.price)} onChange={e => patch({ price: numberFromInput(e.target.value) })} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Длительность (мин)</label>
                          <input className={inputCls} type="number" value={numberInputValue(svc.duration)} onChange={e => patch({ duration: numberFromInput(e.target.value) })} />
                        </div>
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Описание</label>
                        <input className={inputCls} value={svc.desc} onChange={e => patch({ desc: e.target.value })} />
                      </div>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Распределение денег</div>
                    <div className="space-y-2">
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Пресет (заполняет форму, не сохраняет)</label>
                        <select className={selectCls} value="" onChange={e => { const p = SERVICE_SPLIT_PRESETS.find(x => x.key === e.target.value); if (p) patch(p.patch); }}>
                          <option value="">Применить пресет...</option>
                          {SERVICE_SPLIT_PRESETS.map(p => (
                            <option key={p.key} value={p.key}>{p.label} — {p.desc}</option>
                          ))}
                        </select>
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Материалы со склада (списываются при завершении записи)</label>
                        {(svc.materials ?? []).length > 0 && (
                          <div className="space-y-1.5 mb-2">
                            {svc.materials!.map((mat, mi) => {
                              const stockItem = stockItems.find(s => s.id === mat.stockItemId);
                              const insufficient = !!stockItem && mat.qty > stockItem.qty;
                              return (
                                <div key={`${mat.stockItemId}-${mi}`} className={`${glass} rounded-xl px-3 py-2 flex items-center gap-2`}>
                                  <div className="flex-1 min-w-0">
                                    <div className="text-sm font-medium truncate">{mat.name}</div>
                                    <div className={`text-xs ${sub}`}>
                                      {stockItem ? `В наличии: ${stockItem.qty} ${stockItem.unit} · ${stockItem.unitPrice.toLocaleString('ru')} ₽/${stockItem.unit}` : 'Позиция удалена со склада'}
                                    </div>
                                    {insufficient && <div className="text-xs text-red-500">На складе только {stockItem!.qty} {stockItem!.unit}</div>}
                                  </div>
                                  <div className="flex items-center gap-1 shrink-0">
                                    <input className={`${isDark ? 'bg-white/[.07] border-transparent text-[#E4E4E7] focus:border-indigo-400/50 focus:ring-2 focus:ring-indigo-400/25 focus:bg-white/[.09]' : 'bg-black/[.05] border-transparent text-[#131316] focus:bg-white focus:border-indigo-500/50 focus:ring-2 focus:ring-indigo-500/20'} border rounded-lg px-1.5 py-1 w-14 text-right text-sm outline-none shrink-0`} type="number" min="0" step="0.1" value={numberInputValue(mat.qty)} onChange={e => patchMaterialQty(mi, e.target.value ? Number(e.target.value) : 0)} />
                                    <span className={`text-xs ${sub} shrink-0`}>{mat.unit}</span>
                                    <button onClick={() => removeMaterial(mi)} className="p-1 text-red-500 shrink-0"><X size={14} strokeWidth={1.75} /></button>
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        )}
                        <button onClick={() => setShowServiceMaterialPicker(true)} className={`w-full py-2 rounded-xl text-sm ${glass} flex items-center justify-center gap-1.5`} style={{ color: primary }}>
                          <Plus size={14} strokeWidth={1.75} /> Добавить материал
                        </button>
                        {svcMaterialsCost > 0 && (
                          <div className={`text-xs mt-1.5 flex justify-between ${sub}`}>
                            <span>Стоимость материалов (по ценам склада)</span>
                            <span className="font-medium text-slate-400">{Math.round(svcMaterialsCost).toLocaleString('ru')} ₽</span>
                          </div>
                        )}
                      </div>
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Оплата мастеру — % считается от базы (цена − материалы − вычеты)</label>
                        <select className={selectCls} value={svc.masterPayType || ''} onChange={e => patch({ masterPayType: e.target.value })}>
                          <option value="">% из профиля (как сейчас)</option>
                          <option value="percent">% от базы (общий котёл, делится между мастерами)</option>
                          <option value="fixed">Фиксированная сумма (общий котёл, ₽)</option>
                        </select>
                        <p className={`text-[11px] ${sub} mt-1`}>
                          {svc.masterPayType === 'fixed'
                            ? `Мастера получат ${svc.masterPayValue ?? 0} ₽ общей суммой (поделят по % из профиля). Если больше базы — расчёт упрётся в базу, владельцы получат 0.`
                            : svc.masterPayType === 'percent'
                              ? `Мастера получат ${svc.masterPayValue ?? 0}% от базы общей суммой.`
                              : `Мастера получат свои % из профиля от базы (пример в предпросмотре: ${samplePercent}%).`}
                        </p>
                      </div>
                      {svc.masterPayType === 'fixed' && (
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Сумма мастеру (₽)</label>
                          <input className={inputCls} type="number" value={numberInputValue(svc.masterPayValue ?? 0)} onChange={e => patch({ masterPayValue: numberFromInput(e.target.value) })} />
                        </div>
                      )}
                      {svc.masterPayType === 'percent' && (
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Процент мастеру (%)</label>
                          <input className={inputCls} type="number" value={numberInputValue(svc.masterPayValue ?? 0)} onChange={e => patch({ masterPayValue: numberFromInput(e.target.value) })} />
                        </div>
                      )}
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>В копилку</label>
                        <select className={selectCls} value={svc.piggyPayType || ''} onChange={e => patch({ piggyPayType: e.target.value })}>
                          <option value="">Стандарт: 24% для мойки/детейлинга, 0 для общей</option>
                          <option value="percent">Задать процент вручную</option>
                          <option value="fixed">Фиксированная сумма (₽)</option>
                          <option value="rest">Весь остаток после мастеров</option>
                          <option value="none">Не отчислять</option>
                        </select>
                        <p className={`text-[11px] ${sub} mt-1`}>
                          {svc.piggyPayType === 'fixed'
                            ? `В копилку уйдёт до ${svc.piggyPayValue ?? 0} ₽ в пределах доступного остатка.`
                            : svc.piggyPayType === 'percent'
                              ? `Для основной услуги ${svc.piggyPayValue ?? 0}% считаются от базы в классическом порядке и от остатка на шаге копилки при перестановке шагов.`
                              : svc.piggyPayType === 'rest'
                                ? 'В копилку уйдёт доступный остаток на её шаге.'
                                : svc.piggyPayType === 'none'
                                  ? 'В копилку ничего не уйдёт — остаток заберут владельцы (если включены).'
                                  : 'В детейлинге стандартные 24% считаются от базы до выплаты мастеру и для основной услуги, и для допуслуг. На мойке действует выбранный порядок, у общей услуги вклад по умолчанию нулевой.'}
                          {' '}Вклад ограничен доступным остатком.
                        </p>
                      </div>
                      {svc.piggyPayType && svc.piggyPayType !== 'none' && svc.piggyPayType !== 'rest' && svc.piggyPayType !== '' && (
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Значение ({svc.piggyPayType === 'fixed' ? '₽' : '%'})</label>
                          <input className={inputCls} type="number" value={numberInputValue(svc.piggyPayValue ?? 0)} onChange={e => patch({ piggyPayValue: numberFromInput(e.target.value) })} />
                        </div>
                      )}
                      <div>
                        <label className={`text-xs ${sub} block mb-1`}>Куда падает депозит</label>
                        <select className={selectCls} value={svc.piggyTarget || ''} onChange={e => patch({ piggyTarget: e.target.value })}>
                          <option value="">Авто (мойка → мойка, детейлинг → детейлинг, общая → общая)</option>
                          <option value="wash">Мойка</option>
                          <option value="detailing">Детейлинг</option>
                          <option value="general">Общая</option>
                        </select>
                        <p className={`text-[11px] ${sub} mt-1`}>Основной вклад — сюда. Вклады доп-услуг — в свой банк по их настройкам (их редирект тоже работает).</p>
                      </div>
                      <div className={`${glass} rounded-2xl p-3 space-y-2`}>
                        <label className="flex items-center justify-between gap-3 text-sm">
                          <span>Владельцы получают остаток</span>
                          <input
                            type="checkbox"
                            checked={svc.ownerSplitEnabled !== false}
                            onChange={e => patch({ ownerSplitEnabled: e.target.checked })}
                          />
                        </label>
                        {svc.ownerSplitEnabled !== false && (
                          <div>
                            <label className={`text-xs ${sub} block mb-1`}>Доля владельцев</label>
                            <select className={selectCls} value={svc.ownerPayType || ''} onChange={e => patch({ ownerPayType: e.target.value })}>
                              <option value="">Весь остаток</option>
                              <option value="percent">Процент от остатка</option>
                            </select>
                          </div>
                        )}
                        {svc.ownerSplitEnabled !== false && svc.ownerPayType === 'percent' && (
                          <div>
                            <label className={`text-xs ${sub} block mb-1`}>Процент владельцам (%)</label>
                            <input className={inputCls} type="number" value={numberInputValue(svc.ownerPayValue ?? 0)} onChange={e => patch({ ownerPayValue: numberFromInput(e.target.value) })} />
                          </div>
                        )}
                      </div>
                      <label className={`${glass} rounded-2xl px-3 py-3 text-sm flex items-center justify-between gap-3`}>
                        <span>Фикс оплата мастеру ({formatFixedMasterAmount()})</span>
                        <input
                          type="checkbox"
                          checked={Boolean(svc.isFixedMaster)}
                          onChange={(event) => patch({ isFixedMaster: event.target.checked })}
                        />
                      </label>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Порядок расчёта</div>
                    <div className={`${glass} rounded-2xl p-3 space-y-1`}>
                      {(() => {
                        // Как в бэкенде: любой непустой порядок != классики = конвейер (R4).
                        const rawOrder = (svc.splitOrder ?? []).filter(s => ORDER_STEPS.some(o => o.id === s));
                        const pipelineActive = rawOrder.length > 0 && rawOrder.join(',') !== ORDER_STEPS.map(o => o.id).join(',');
                        return pipelineActive ? (
                          <div className="text-[11px] font-medium px-2 py-1 rounded-lg mb-1 bg-emerald-500/10 text-emerald-600">
                            ✓ Изменённый порядок расчёта
                          </div>
                        ) : (
                          <div className="text-[11px] font-medium px-2 py-1 rounded-lg mb-1 bg-amber-500/10 text-amber-600">
                            Классический режим: % от полной базы (материалы{' -> '}мастера{' -> '}копилка{' -> '}владельцы). Переставьте шаги  -  включится конвейер.
                          </div>
                        );
                      })()}
                      {effectiveOrder.map((stepId, si) => {
                        const step = ORDER_STEPS.find(s => s.id === stepId)!;
                        const move = (dir: -1 | 1) => {
                          const list = [...effectiveOrder];
                          const to = si + dir;
                          if (to < 0 || to >= list.length) return;
                          [list[si], list[to]] = [list[to], list[si]];
                          patch({ splitOrder: list });
                        };
                        return (
                          <div key={step.id} className="flex items-center gap-2">
                            <button onClick={() => move(-1)} disabled={si === 0} className={`p-1 rounded-lg disabled:opacity-30 ${glass}`}><ChevronUp size={14} strokeWidth={1.75} /></button>
                            <button onClick={() => move(1)} disabled={si === effectiveOrder.length - 1} className={`p-1 rounded-lg disabled:opacity-30 ${glass}`}><ChevronDown size={14} strokeWidth={1.75} /></button>
                            <span className="flex-1 text-sm">{step.label}</span>
                          </div>
                        );
                      })}
                    </div>
                    <p className={`text-xs ${sub} mt-1.5`}>При изменении порядка заданные вручную проценты считаются от текущего остатка. Для стандартных 24% детейлинга база всегда определяется до выплаты мастеру. Владельцы без заданного процента забирают весь остаток на своём шаге.</p>
                  </div>

                  <div>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Как считается (точно как бэкенд)</div>
                    <div className={`${glass} rounded-2xl p-3 text-[11px] leading-relaxed ${sub}`}>
                      <div>1. База основной услуги равна её цене за вычетом аутсорса, материалов и вычитаемых допуслуг.</div>
                      <div>2. Мастера → копилка → владельцы (или ваш порядок). Фикс/процент упираются в остаток.</div>
                      <div>3. У каждой допуслуги свои настройки. Аутсорс вычитается сразу, оплата мастера ограничивает доступный вклад.</div>
                      <div>4. Кредит: в копилку и владельцам — 0 до закрытия месяца (вернётся через settle-month в мойку).</div>
                      <div>5. Если мастеров несколько — общий котёл делится по их % из профиля.</div>
                    </div>
                  </div>

                  <div>
                    <div className="text-xs font-medium uppercase tracking-wider mb-2" style={{ color: primary }}>Предпросмотр при цене {samplePrice.toLocaleString('ru')} ₽{canonical ? ' · точный расчёт' : ''}</div>
                    <div className={`${glass} rounded-2xl p-3 space-y-2`}>
                      <div className="h-2.5 rounded-full overflow-hidden flex">
                        {preview.materials > 0 && <div style={{ width: `${(preview.materials / total) * 100}%`, background: '#64748B' }} />}
                        {preview.master > 0 && <div style={{ width: `${(preview.master / total) * 100}%`, background: accent }} />}
                        {preview.piggy > 0 && <div style={{ width: `${(preview.piggy / total) * 100}%`, background: '#EAB308' }} />}
                        {preview.owners > 0 && <div style={{ width: `${(preview.owners / total) * 100}%`, background: primary }} />}
                      </div>
                      <div className="text-xs space-y-1">
                        <div className="flex justify-between">
                          <span className={sub}>Цена</span>
                          <span>{samplePrice.toLocaleString('ru')} ₽</span>
                        </div>
                        <div className="flex justify-between">
                          <span className={sub}>База расчёта (цена − материалы)</span>
                          <span>{preview.net.toLocaleString('ru')} ₽</span>
                        </div>
                        {preview.materials > 0 && (
                          <div className="flex justify-between">
                            <span className={sub}>Материалы</span>
                            <span className="text-slate-400">- {preview.materials.toLocaleString('ru')} ₽</span>
                          </div>
                        )}
                        <div className="flex justify-between">
                          <span className={sub}>Мастера ({preview.masterLabel})</span>
                          <span style={{ color: accent }}>{preview.master.toLocaleString('ru')} ₽</span>
                        </div>
                        <div className="flex justify-between">
                          <span className={sub}>Копилка ({preview.piggyLabel})</span>
                          <span style={{ color: '#EAB308' }}>{preview.piggy.toLocaleString('ru')} ₽</span>
                        </div>
                        <div className="flex justify-between">
                          <span className={sub}>Владельцы ({preview.ownersLabel})</span>
                          <span style={{ color: primary }}>{preview.owners.toLocaleString('ru')} ₽</span>
                        </div>
                        {preview.owners > 0 && (
                          <div className={`text-[11px] ${sub}`}>Доля делится по весам владельцев из раздела «Зарплаты». Без весов распределяется поровну.</div>
                        )}
                        <div className="border-t pt-1 flex justify-between" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' }}>
                          <span className={sub}>Итого распределено</span>
                          <span className="font-medium">{distributed.toLocaleString('ru')} ₽</span>
                        </div>
                        <div className="border-t pt-1 space-y-0.5" style={{ borderColor: isDark ? 'rgba(255,255,255,0.1)' : 'rgba(0,0,0,0.1)' }}>
                          <div className="flex justify-between">
                            <span className={sub}>Если запись в кредит (депозит)</span>
                          </div>
                          <div className="flex justify-between">
                            <span className={`${sub} pl-2`}>· мастера (зарплата начисляется)</span>
                            <span style={{ color: accent }}>{preview.master.toLocaleString('ru')} ₽</span>
                          </div>
                          <div className="flex justify-between">
                            <span className={`${sub} pl-2`}>· копилка / владельцы сейчас</span>
                            <span className="font-medium">0 ₽</span>
                          </div>
                          <div className="flex justify-between">
                            <span className={`${sub} pl-2`}>· копилка / владельцы после settle-month</span>
                            <span className="font-medium">{preview.piggy.toLocaleString('ru')} / {preview.owners.toLocaleString('ru')} ₽</span>
                          </div>
                        </div>
                        {distributed < samplePrice - 1 && (
                          <div className="flex justify-between text-xs">
                            <span className={sub}>Не распределено</span>
                            <span className="font-medium text-red-500">{(samplePrice - distributed).toLocaleString('ru')} ₽</span>
                          </div>
                        )}
                        {(!svc.piggyPayType || svc.piggyPayType === '') && defaultPiggyGroup(svc) === 'general' && (
                          <div className="text-[11px] text-amber-600">Общая услуга без настройки копилки: вклад будет 0. Выберите % или фикс, если нужны отчисления.</div>
                        )}
                        {svc.ownerSplitEnabled === false && distributed < samplePrice - 1 && (
                          <div className="text-[11px] text-amber-600">Владельцы выключены: остаток никому не уйдёт и останется нераспределённым.</div>
                        )}
                        {(svc.masterPayType === 'fixed' || svc.piggyPayType === 'fixed') && preview.owners === 0 && preview.net > 0 && (
                          <div className="text-[11px] text-amber-600">Фикс упёрся в базу: владельцы получат 0. Уменьшите фикс или поднимите цену.</div>
                        )}
                      </div>
                    </div>
                    <p className={`text-xs ${sub} mt-2`}>
                      Предпросмотр — обычная наличная запись без допов и вычетов: subtract-допы уменьшают базу, допы делятся по своим настройкам копилки, жалобы уменьшают % мастера (факт может быть меньше), кредит — см. строку выше. Точный расчёт — в карточке записи после завершения. Если мастеров несколько, сумма делится по их % из профиля.
                    </p>
                    <div className={`${glass} rounded-2xl p-3 mt-3`}>
                      <div className="text-xs font-medium uppercase tracking-wider mb-1" style={{ color: primary }}>Симулятор «что если»</div>
                      <div className={`text-[11px] ${sub} mb-2`}>Считает сервер тем же движком, что проводки. Пустое поле = как в услуге.</div>
                      <div className="grid grid-cols-2 gap-2 mb-2">
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Цена услуги (₽)</label>
                          <input className={inputCls} type="number" min={0} placeholder={String(samplePrice)} value={simPrice} onChange={e => setSimPrice(e.target.value)} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>% мастера</label>
                          <input className={inputCls} type="number" min={0} max={100} placeholder={String(samplePercent)} value={simPercent} onChange={e => setSimPercent(e.target.value)} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Жалоба −п.п.</label>
                          <input className={inputCls} type="number" min={0} max={100} placeholder="0" value={simComplaintPp} onChange={e => setSimComplaintPp(e.target.value)} />
                        </div>
                        <div>
                          <label className={`text-xs ${sub} block mb-1`}>Аутсорс (₽)</label>
                          <input className={inputCls} type="number" min={0} placeholder="0" value={simOutsource} onChange={e => setSimOutsource(e.target.value)} />
                        </div>
                        <div className="flex items-end">
                          <label className="flex items-center gap-2 text-xs pb-2">
                            <SwitchToggle value={simCredit} onChange={() => setSimCredit(v => !v)} />
                            <span>Кредит (депозит)</span>
                          </label>
                        </div>
                      </div>
                      <div className="flex items-center justify-between mb-2">
                        <div className="text-xs font-medium uppercase tracking-wider" style={{ color: primary }}>Допы сценария</div>
                        <button onClick={addSimDop} className={`text-xs px-2.5 py-1.5 rounded-xl font-medium ${glass}`} style={{ color: primary }}>
                          + Добавить доп
                        </button>
                      </div>
                      {simDops.length === 0 && (
                        <div className={`text-[11px] ${sub} mb-2`}>Без допов — добавьте, чтобы проверить вычеты, аутсорс и дележ остатка.</div>
                      )}
                      {simDops.map((row, ri) => {
                        const rowSvc = row.serviceId ? services.find(s => s.id === row.serviceId) : undefined;
                        return (
                          <div key={row.key} className={`${glass} rounded-2xl p-3 mb-2`}>
                            <div className="flex items-center gap-2 mb-2">
                              <input
                                className={`${inputCls} flex-1 min-w-0 text-sm font-medium`} placeholder={`Доп ${ri + 1}`}
                                value={row.name} onChange={e => patchSimDop(row.key, { name: e.target.value })}
                              />
                              <button onClick={() => removeSimDop(row.key)} className="p-1.5 text-red-500 shrink-0" aria-label="Убрать доп">
                                <X size={14} strokeWidth={1.75} />
                              </button>
                            </div>
                            <div>
                              <label className={`text-xs ${sub} block mb-1`}>Услуга из справочника (порядок и копилка — из её карточки)</label>
                              <select className={selectCls} value={row.serviceId} onChange={e => patchSimDop(row.key, { serviceId: e.target.value })}>
                                <option value="">Свои цифры (дефолт 24%/0)</option>
                                {services.map(s => (
                                  <option key={s.id} value={s.id}>{s.name} — {s.category}</option>
                                ))}
                              </select>
                              {rowSvc && (
                                <div className={`text-[11px] ${sub} mt-1`}>У допа: {serviceMoneySummary(rowSvc)[1]}</div>
                              )}
                            </div>
                            <div className="grid grid-cols-3 gap-2 mt-2">
                              <div>
                                <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                                <input className={inputCls} type="number" min={0} placeholder="0" value={row.price} onChange={e => patchSimDop(row.key, { price: e.target.value })} />
                              </div>
                              <div>
                                <label className={`text-xs ${sub} block mb-1`}>Режим</label>
                                <select className={selectCls} value={row.mode} onChange={e => patchSimDop(row.key, { mode: e.target.value as 'add' | 'subtract' })}>
                                  <option value="add">+ Плюс</option>
                                  <option value="subtract">− Вычет</option>
                                </select>
                              </div>
                              <div>
                                <label className={`text-xs ${sub} block mb-1`}>Мастеру</label>
                                <select className={selectCls} value={row.payType} onChange={e => patchSimDop(row.key, { payType: e.target.value as 'percent' | 'fixed' })}>
                                  <option value="percent">% цены</option>
                                  <option value="fixed">Фикс ₽</option>
                                </select>
                              </div>
                            </div>
                            <div className="grid grid-cols-2 gap-2 mt-2">
                              {row.payType === 'percent' ? (
                                <div>
                                  <label className={`text-xs ${sub} block mb-1`}>% мастеру допа</label>
                                  <input className={inputCls} type="number" min={0} max={100} placeholder="50" value={row.percent} onChange={e => patchSimDop(row.key, { percent: e.target.value })} />
                                </div>
                              ) : (
                                <div>
                                  <label className={`text-xs ${sub} block mb-1`}>Фикс мастеру (₽)</label>
                                  <input className={inputCls} type="number" min={0} placeholder="0" value={row.fixed} onChange={e => patchSimDop(row.key, { fixed: e.target.value })} />
                                </div>
                              )}
                              <div>
                                <label className={`text-xs ${sub} block mb-1`}>Аутсорс (₽)</label>
                                <input className={inputCls} type="number" min={0} placeholder="0 — свой мастер" value={row.outsourceAmount} onChange={e => patchSimDop(row.key, { outsourceAmount: e.target.value })} />
                              </div>
                            </div>
                            {row.mode === 'subtract' && (
                              <div className={`text-[11px] ${sub} mt-1.5`}>Вычет уменьшает базу основной услуги. Его сумма распределяется по настройкам допуслуги.</div>
                            )}
                          </div>
                        );
                      })}
                      {!sim && <div className={`text-xs ${sub} py-2 text-center`}>Считаю сценарий...</div>}
                      {sim && (() => {
                        const simAsvcPiggy = (sim.asvcPiggy ?? []).reduce((s, d) => s + (d.amount || 0), 0);
                        const simMainPiggy = Math.max(0, sim.piggyDeposit - simAsvcPiggy);
                        const simTotal = sim.totalPrice;
                        const simDistributed = sim.masterTotal + sim.piggyDeposit + sim.ownersTotal;
                        const simUndistributed = Math.max(0, simTotal - simDistributed);
                        return (
                          <div className="text-xs space-y-1">
                            <div className="flex justify-between">
                              <span className={sub}>Чек сценария</span>
                              <span className="font-medium">{simTotal.toLocaleString('ru')} ₽</span>
                            </div>
                            <div className="flex justify-between">
                              <span className={sub}>Мастера{sim.asvcMaster > 0 ? ` (в т.ч. доп: ${sim.asvcMaster.toLocaleString('ru')} ₽)` : ''}</span>
                              <span style={{ color: accent }}>{sim.masterTotal.toLocaleString('ru')} ₽</span>
                            </div>
                            <div className="flex justify-between">
                              <span className={`${sub} truncate`}>· в {piggyBankLabel(sim.piggyBank)}</span>
                              <span className="font-medium shrink-0" style={{ color: '#EAB308' }}>{simMainPiggy.toLocaleString('ru')} ₽</span>
                            </div>
                            {(sim.asvcPiggy ?? []).map(d => (
                              <div key={`sim-ap-${d.name}-${d.amount}`} className="flex justify-between">
                                <span className={`${sub} truncate`}>· «{d.name}» → в {piggyBankLabel(d.resourceGroup)}</span>
                                <span className="font-medium">{d.amount.toLocaleString('ru')} ₽</span>
                              </div>
                            ))}
                            {simDopsBody.length > 0 && (
                              <div className="pt-1">
                                <div className={`text-[10px] font-semibold uppercase tracking-wider mb-1 ${sub}`}>Допы построчно</div>
                                {simDopsBody.map((r, ri) => {
                                  const pays = r.isOutsource
                                    ? (r.outsourceAmount ?? 0)
                                    : r.workers.reduce((sum, worker) => sum + dopWorkerEarned(r.price, worker, r.workers), 0);
                                  const remainder = Math.max(0, r.price - pays);
                                  const rowPiggy = (sim.asvcPiggy ?? [])
                                    .filter(d => d.name === r.name)
                                    .reduce((s, d) => s + (d.amount || 0), 0);
                                  const rowOwners = Math.max(0, remainder - rowPiggy);
                                  const rowBank = (sim.asvcPiggy ?? []).find(d => d.name === r.name)?.resourceGroup ?? '';
                                  return (
                                    <div key={`sim-row-${ri}`} className="flex justify-between gap-2">
                                      <span className={`${sub} truncate`} title={`«${r.name}» (${r.price.toLocaleString('ru')} ₽${r.priceMode === 'subtract' ? ', вычет' : ''}${r.isOutsource ? ', аутсорс' : ''})`}>
                                        · «{r.name}»{r.priceMode === 'subtract' ? ' −' : ''}
                                      </span>
                                      <span className="font-medium shrink-0">
                                        {r.isOutsource
                                          ? `аутсорс ${pays.toLocaleString('ru')} ₽`
                                          : `мастеру ${pays.toLocaleString('ru')} ₽`}
                                        {rowPiggy > 0 ? ` · в ${piggyBankLabel(rowBank)} ${rowPiggy.toLocaleString('ru')} ₽` : ''}
                                        {rowOwners > 0 ? ` · влад. ${rowOwners.toLocaleString('ru')} ₽` : ''}
                                      </span>
                                    </div>
                                  );
                                })}
                              </div>
                            )}
                            <div className="flex justify-between">
                              <span className={sub}>Владельцы</span>
                              <span style={{ color: primary }}>{sim.ownersTotal.toLocaleString('ru')} ₽</span>
                            </div>
                            {simUndistributed > 1 && (
                              <div className="flex justify-between">
                                <span className={sub}>Не распределено</span>
                                <span className="font-medium text-red-500">{simUndistributed.toLocaleString('ru')} ₽</span>
                              </div>
                            )}
                            {(sim.steps ?? []).length > 0 && (
                              <div className="pt-1">
                                <div className={`text-[10px] font-semibold uppercase tracking-wide mb-1 ${sub}`}>Ход расчёта</div>
                                {(sim.steps ?? []).map((st, si) => {
                                  const stepLabel = st.step === 'start' ? 'Старт'
                                    : st.step === 'outsource' ? 'Аутсорс'
                                    : st.step === 'dop' ? `Доп «${st.name}»`
                                    : st.step === 'dop_masters' ? 'Мастера допов'
                                    : (ORDER_STEPS.find(o => o.id === st.step)?.label ?? st.step);
                                  if (st.step === 'start') {
                                    return (
                                      <div key={`sim-st-${si}`} className="flex justify-between">
                                        <span className={sub}>{stepLabel}</span>
                                        <span className="font-medium">{st.poolAfter.toLocaleString('ru')} ₽</span>
                                      </div>
                                    );
                                  }
                                  if (st.step === 'dop') {
                                    return (
                                      <div key={`sim-st-${si}`} className="flex justify-between">
                                        <span className={`${sub} truncate`}>· {stepLabel} → в {piggyBankLabel(st.bank)}</span>
                                        <span className="font-medium">+{st.amount.toLocaleString('ru')} ₽</span>
                                      </div>
                                    );
                                  }
                                  if (st.step === 'dop_masters') {
                                    return (
                                      <div key={`sim-st-${si}`} className="flex justify-between">
                                        <span className={sub}>· {stepLabel} (из цен допов)</span>
                                        <span className="font-medium">+{st.amount.toLocaleString('ru')} ₽</span>
                                      </div>
                                    );
                                  }
                                  return (
                                    <div key={`sim-st-${si}`} className="flex justify-between">
                                      <span className={sub}>· {stepLabel}</span>
                                      <span className="font-medium">−{st.amount.toLocaleString('ru')} ₽ · ост. {st.poolAfter.toLocaleString('ru')} ₽</span>
                                    </div>
                                  );
                                })}
                              </div>
                            )}
                            {simCredit && (
                              <>
                                <div className="flex justify-between">
                                  <span className={sub}>Кредит сейчас: копилка / владельцы</span>
                                  <span className="font-medium">0 ₽</span>
                                </div>
                                <div className="flex justify-between">
                                  <span className={sub}>После settle-month</span>
                                  <span className="font-medium">{sim.piggyDeposit.toLocaleString('ru')} / {sim.ownersTotal.toLocaleString('ru')} ₽</span>
                                </div>
                              </>
                            )}
                          </div>
                        );
                      })()}
                    </div>
                  </div>
                  </>
                  )}
                </div>
                {formulaError && (
                  <div className="mb-2 rounded-2xl px-3 py-2 text-xs text-red-500 bg-red-500/10">
                    Нераспределённый хвост: {formulaError}
                  </div>
                )}
                <button onClick={() => void handleServiceSettingsDone()} disabled={serviceSettingsSaving || Boolean(formulaError)} className="w-full py-3.5 rounded-2xl font-semibold text-white disabled:opacity-60" style={{ background: primary }}>
                  {serviceSettingsSaving ? 'Сохранение...' : 'Готово'}
                </button>
              </motion.div>
            </motion.div>
          );
        })()}
      </AnimatePresence>

      {/* в”Ђв”Ђ MODAL: SALARY BOOKING DETAIL в”Ђв”Ђ */}
      <AnimatePresence>
        {salaryBookingDetail && (() => {
          const b = salaryBookingDetail;
          const svc = b.serviceId ? services.find(s => s.id === b.serviceId) : undefined;
          const paymentLabel = b.paymentType === 'cash' ? 'Наличные' : b.paymentType === 'transfer' ? 'Перевод' : b.paymentType === 'invoice' ? 'По счёту' : b.paymentType || 'Не указан';
          const segmentLabel = b.resourceGroup === 'wash' ? 'Мойка' : 'Детейлинг';
          return (
            <>
              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[80] bg-black/50" onClick={() => setSalaryBookingDetail(null)} />
              <motion.div
                initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                onClick={(e) => e.stopPropagation()}
                className={`fixed bottom-0 left-0 right-0 z-[80] ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[92vh] overflow-y-auto`}
              >
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mt-2 mb-1" />
                <div className="flex justify-between items-center px-5 py-3 sticky top-0" style={{ background: surface }}>
                  <h3 className="font-semibold">Детали услуги</h3>
                  <button onClick={() => setSalaryBookingDetail(null)} className={`p-1.5 rounded-xl ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className="px-5 pb-6 space-y-3">
                  {/* Service */}
                  <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                    <div className={`text-xs ${sub} mb-1`}>Услуга</div>
                    <div className="font-semibold">{b.service}</div>
                    <div className="flex flex-wrap gap-1.5 mt-1.5">
                      <span className={`text-[10px] px-2 py-0.5 rounded-full ${b.resourceGroup === 'wash' ? 'bg-cyan-500/15 text-cyan-600' : 'bg-purple-500/15 text-purple-600'}`}>{segmentLabel}</span>
                      {svc?.duration ? <span className={`text-[10px] px-2 py-0.5 rounded-full ${glass}`}>⏱ {svc.duration} мин</span> : null}
                    </div>
                    {svc?.desc && <div className={`text-xs ${sub} mt-2`}>{svc.desc}</div>}
                  </div>

                  {/* Client */}
                  {(b.clientName || b.clientPhone) && (
                    <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                      <div className={`text-xs ${sub} mb-1`}>Клиент</div>
                      <div className="font-semibold">{b.clientName || ' - '}</div>
                      {b.clientPhone && (
                        <a href={`tel:${b.clientPhone}`} className={`text-sm flex items-center gap-1 mt-0.5`} style={{ color: primary }}>
                          <Phone size={11} strokeWidth={1.75} />{b.clientPhone}
                        </a>
                      )}
                    </div>
                  )}

                  {/* Car */}
                  {(b.car || b.plate) && (
                    <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                      <div className={`text-xs ${sub} mb-1`}>Автомобиль</div>
                      <div className="font-semibold">{b.car || ' - '}</div>
                      {b.plate && <div className={`text-sm ${sub}`}>Гос. номер: {b.plate}</div>}
                    </div>
                  )}

                  {/* Date & time */}
                  <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                    <div className={`text-xs ${sub} mb-1`}>Дата и время</div>
                    <div className="font-semibold">{b.date} · {b.time}</div>
                    {b.box && <div className={`text-sm ${sub}`}>Бокс: {b.box}</div>}
                  </div>

                  {/* Payment */}
                  <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                    <div className={`text-xs ${sub} mb-1`}>Оплата</div>
                    <div className="flex items-center justify-between">
                      <div className="font-semibold text-lg" style={{ color: accent }}>{b.price.toLocaleString('ru')} ₽</div>
                      <span className={`text-xs px-2 py-0.5 rounded-full ${b.paymentSettled ? 'bg-green-500/15 text-green-600' : 'bg-red-500/15 text-red-500'}`}>
                        {b.paymentSettled ? 'Оплачено' : 'Не оплачено'}
                      </span>
                    </div>
                    {b.paymentType && <div className={`text-sm ${sub} mt-1`}>Способ: {paymentLabel}</div>}
                  </div>

                  {/* Worker earnings */}
                  <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                    <div className={`text-xs ${sub} mb-1`}>Заработок мастера</div>
                    <div className="flex items-center justify-between">
                      <div className="font-semibold text-lg" style={{ color: primary }}>{b.earned.toLocaleString('ru')} ₽</div>
                      <div className={`text-xs ${sub}`}>
                        {b.payType === 'fixed'
                          ? `фикс ${b.earned.toLocaleString('ru')} ₽`
                          : `${b.percent}%${b.overrideEarned != null ? ' (вручную)' : ''}`}
                      </div>
                    </div>
                  </div>

                  {/* Additional services */}
                  {(b.additionalServices?.length || 0) > 0 && (
                    <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                      <div className={`text-xs ${sub} mb-1`}>Доп. услуги</div>
                      {b.additionalServices!.map((asvc, i) => (
                        <div key={i} className="flex justify-between text-sm py-0.5">
                          <span className="truncate pr-2">{asvc.name}</span>
                          <span className="shrink-0">{asvc.priceMode === 'subtract' ? '-' : '+'}{asvc.price.toLocaleString('ru')} ₽</span>
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Notes */}
                  {b.notes && (
                    <div className={`${isDark ? 'bg-white/5' : 'bg-black/3'} rounded-xl p-3`}>
                      <div className={`text-xs ${sub} mb-1`}>Комментарий</div>
                      <div className="text-sm">{b.notes}</div>
                    </div>
                  )}

                  {/* Quick edit shortcut */}
                  {svc && (
                    <button
                      onClick={() => { setSalaryBookingDetail(null); handleOpenServiceQuickEdit(svc, b.id); }}
                      className="w-full py-3 rounded-2xl font-semibold text-sm flex items-center justify-center gap-2"
                      style={{ background: `${primary}18`, color: primary }}
                    >
                      <Edit3 size={15} strokeWidth={1.75} /> Изменить услугу
                    </button>
                  )}
                </div>
              </motion.div>
            </>
          );
        })()}
      </AnimatePresence>

      {/* ── MODAL: SALARY SUMMARY BREAKDOWN (кликабельные плитки) ── */}
      <AnimatePresence>
        {salaryBreakdown && salaryDetail && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[80] bg-black/50" onClick={() => setSalaryBreakdown(null)} />
            <motion.div
              initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
              onClick={(e) => e.stopPropagation()}
              className={`fixed bottom-0 left-0 right-0 z-[80] ${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl max-h-[92vh] overflow-y-auto`}
            >
              <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mt-2 mb-1" />
              <div className="flex justify-between items-center px-5 py-3 sticky top-0" style={{ background: surface }}>
                <h3 className="font-semibold">
                  {salaryBreakdown === 'earned' ? `Заработано · ${salaryDetail.completedBookingsCount} записей` : salaryBreakdown === 'paid' ? 'Выплачено · выплаты' : 'К выплате — состав'}
                </h3>
                <button onClick={() => setSalaryBreakdown(null)} className={`p-1.5 rounded-xl ${glass}`}><X size={16} strokeWidth={1.75} /></button>
              </div>
              <div className="px-5 pb-6 space-y-2">
                {salaryBreakdown === 'earned' && (
                  salaryDetail.bookings.length === 0 ? (
                    <div className={`text-sm ${sub} py-4 text-center`}>Нет записей за период</div>
                  ) : (
                    salaryDetail.bookings.slice(0, 50).map(b => (
                      <button key={b.id} onClick={() => { setSalaryBreakdown(null); setSalaryBookingDetail(b); }} className={`w-full flex items-center justify-between gap-3 rounded-xl p-3 text-left active:opacity-70 ${isDark ? 'bg-white/5' : 'bg-black/3'}`}>
                        <div className="min-w-0">
                          <div className="text-sm font-medium truncate tabular-nums">{b.date} {b.time} · {b.service}</div>
                          <div className={`text-xs ${sub}`}>{b.box} · {b.payType === 'fixed' ? `фикс ${b.earned.toLocaleString('ru')} ₽` : `${b.percent}%`}</div>
                        </div>
                        <div className="shrink-0 text-sm font-semibold" style={{ color: accent }}>+{b.earned.toLocaleString('ru')} ₽</div>
                      </button>
                    ))
                  )
                )}
                {salaryBreakdown === 'paid' && (
                  (() => {
                    const payouts = (salaryDetail.entries || []).filter(e => e.kind === 'payout');
                    if (payouts.length === 0) return <div className={`text-sm ${sub} py-4 text-center`}>Выплат за период не было · всего {salaryDetail.totalPaid.toLocaleString('ru')} ₽</div>;
                    return payouts.slice(0, 50).map(e => (
                      <div key={e.id} className={`flex items-center justify-between gap-3 rounded-xl p-3 ${isDark ? 'bg-white/5' : 'bg-black/3'}`}>
                        <div>
                          <div className="text-sm font-medium">Выплата · {e.amount.toLocaleString('ru')} ₽</div>
                          <div className={`text-xs ${sub}`}>{e.note || e.createdByName} · {e.entryDate || new Date(e.createdAt).toLocaleDateString('ru')}</div>
                        </div>
                        <div className="font-semibold shrink-0">{e.amount.toLocaleString('ru')} ₽</div>
                      </div>
                    ));
                  })()
                )}
                {salaryBreakdown === 'balance' && (
                  (() => {
                    const entries = salaryDetail.entries || [];
                    const bonus = entries.filter(e => e.kind === 'bonus').reduce((s, e) => s + e.amount, 0);
                    const advance = entries.filter(e => e.kind === 'advance').reduce((s, e) => s + e.amount, 0);
                    const isLegacyFine = (e: any) => e.kind === 'deduction' && /штраф/i.test(e.note || '');
                    const deduction = entries.filter(e => e.kind === 'deduction' && !isLegacyFine(e)).reduce((s, e) => s + e.amount, 0);
                    const fine = entries.filter(e => e.kind === 'fine' || isLegacyFine(e)).reduce((s, e) => s + e.amount, 0);
                    const adjustment = entries.filter(e => e.kind === 'adjustment').reduce((s, e) => s + e.amount, 0);
                    const shiftPay = (salaryDetail.shiftCount || 0) * (salaryDetail.salaryPerShift || 0);
                    return (
                      <div className="space-y-1.5 text-sm">
                        <div className="flex justify-between"><span className={sub}>С услуг</span><span className="font-medium">+{salaryDetail.totalEarned.toLocaleString('ru')} ₽</span></div>
                        <div className="flex justify-between"><span className={sub}>Оклад</span><span className="font-medium">+{(salaryDetail.salaryBase || 0).toLocaleString('ru')} ₽</span></div>
                        <div className="flex justify-between"><span className={sub}>За смены ({salaryDetail.shiftCount})</span><span className="font-medium">+{shiftPay.toLocaleString('ru')} ₽</span></div>
                        {bonus > 0 && <div className="flex justify-between"><span className={sub}>Бонусы</span><span style={{ color: '#22c55e' }}>+{bonus.toLocaleString('ru')} ₽</span></div>}
                        {advance > 0 && <div className="flex justify-between"><span className={sub}>Авансы</span><span style={{ color: '#ef4444' }}>-{advance.toLocaleString('ru')} ₽</span></div>}
                        {deduction > 0 && <div className="flex justify-between"><span className={sub}>Списания</span><span style={{ color: '#ef4444' }}>-{deduction.toLocaleString('ru')} ₽</span></div>}
                        {fine > 0 && <div className="flex justify-between"><span className={sub}>Штрафы</span><span style={{ color: '#ef4444' }}>-{fine.toLocaleString('ru')} ₽</span></div>}
                        {adjustment !== 0 && <div className="flex justify-between"><span className={sub}>Корректировки</span><span>{adjustment > 0 ? '+' : ''}{adjustment.toLocaleString('ru')} ₽</span></div>}
                        <div className="flex justify-between"><span className={sub}>Выплачено</span><span style={{ color: '#ef4444' }}>-{salaryDetail.totalPaid.toLocaleString('ru')} ₽</span></div>
                        <div className="flex justify-between border-t pt-1.5 text-base font-bold" style={{ borderColor: isDark ? 'rgba(255,255,255,0.08)' : 'rgba(0,0,0,0.08)' }}><span>К выплате</span><span style={{ color: salaryDetail.balanceToPay > 0 ? '#22c55e' : muted }}>{salaryDetail.balanceToPay.toLocaleString('ru')} ₽</span></div>
                      </div>
                    );
                  })()
                )}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      {/* ── MODAL: QUICK SERVICE EDIT ── */}
      <AnimatePresence>
        {serviceEditDraft && (() => {
          const svc = services.find(s => s.id === serviceEditDraft.id);
          if (!svc) return null;
          const patchDraft = (partial: Partial<typeof serviceEditDraft>) => setServiceEditDraft(d => d && { ...d, ...partial });
          return (
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-[80] flex items-end justify-center bg-black/50" onClick={() => setServiceEditDraft(null)}>
              <motion.div
                initial={{ y: '100%' }} animate={{ y: 0 }} exit={{ y: '100%' }} transition={{ type: 'spring', stiffness: 300, damping: 30 }}
                onClick={(e) => e.stopPropagation()}
                className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-t-3xl p-5 w-full max-w-sm max-h-[92vh] overflow-y-auto`}
              >
                <div className="w-10 h-1 rounded-full bg-gray-300 mx-auto mb-4" />
                <div className="flex justify-between items-center mb-4">
                  <h3 className="font-semibold">Редактирование услуги</h3>
                  <button onClick={() => setServiceEditDraft(null)} className={`p-1.5 rounded-xl ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>
                <div className="space-y-2">
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Название</label>
                    <input className={inputCls} value={serviceEditDraft.name} onChange={e => patchDraft({ name: e.target.value })} />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Тип услуги</label>
                    <select className={selectCls} value={serviceEditDraft.category} onChange={e => patchDraft({ category: e.target.value })}>
                      {SERVICE_TYPE_OPTIONS.map((option) => (
                        <option key={option.value} value={option.value}>{option.label}</option>
                      ))}
                    </select>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Цена (₽)</label>
                      <input className={inputCls} type="number" value={numberInputValue(serviceEditDraft.price)} onChange={e => patchDraft({ price: numberFromInput(e.target.value) })} />
                    </div>
                    <div>
                      <label className={`text-xs ${sub} block mb-1`}>Длительность (мин)</label>
                      <input className={inputCls} type="number" value={numberInputValue(serviceEditDraft.duration)} onChange={e => patchDraft({ duration: numberFromInput(e.target.value) })} />
                    </div>
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1`}>Описание</label>
                    <input className={inputCls} value={serviceEditDraft.desc} onChange={e => patchDraft({ desc: e.target.value })} />
                  </div>
                </div>
                <div className="flex gap-2 mt-4">
                  <button onClick={() => setServiceEditDraft(null)} className={`flex-1 py-3 rounded-2xl font-semibold text-sm ${glass}`}>Отмена</button>
                  <button onClick={() => void handleSaveServiceQuickEdit()} className="flex-[2] py-3 rounded-2xl font-semibold text-sm text-white" style={{ background: primary }}>Сохранить</button>
                </div>
              </motion.div>
            </motion.div>
          );
        })()}
      </AnimatePresence>

      {/* в”Ђв”Ђ BOTTOM TOAST в”Ђв”Ђ */}
      <AnimatePresence>
        {bottomToast && (
          <motion.div initial={{ opacity: 0, y: 80 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: 80 }} transition={{ type: 'spring', stiffness: 300, damping: 25 }}
            className="fixed bottom-20 left-4 right-4 z-[100] flex items-center gap-3 p-3 rounded-2xl shadow-lg"
            style={{ background: surface, border: `1px solid ${accent}40` }}>
            <div className="w-7 h-7 rounded-full flex items-center justify-center shrink-0" style={{ background: `${accent}20` }}><Check size={14} strokeWidth={1.75} style={{ color: accent }} /></div>
            <div className="flex-1 text-sm whitespace-pre-line">{bottomToast}</div>
            <button onClick={() => setBottomToast(null)}><X size={14} strokeWidth={1.75} className={sub} /></button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ SETTINGS SAVED TOAST в”Ђв”Ђ */}
      <AnimatePresence>
        {settingsSaved && (
          <motion.div initial={{ opacity: 0, y: -50 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -50 }}
            className="fixed top-16 left-4 right-4 z-[100] flex items-center gap-3 p-3 rounded-2xl shadow-lg"
            style={{ background: surface, border: `1px solid ${primary}40` }}>
            <div className="w-7 h-7 rounded-full flex items-center justify-center shrink-0" style={{ background: `${primary}20` }}><Check size={14} strokeWidth={1.75} style={{ color: primary }} /></div>
            <span className="text-sm font-medium">Настройки сохранены</span>
          </motion.div>
        )}
      </AnimatePresence>

      {/* в”Ђв”Ђ RESET PASSWORD MODAL в”Ђв”Ђ */}
      <AnimatePresence>
        {resetPasswordTarget && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm"
              onClick={() => { setResetPasswordTarget(null); setResetPasswordError(''); }} />
            <motion.div initial={{ opacity: 0, scale: 0.9, y: 30 }} animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 30 }} transition={{ type: 'spring', stiffness: 300, damping: 25 }}
              className="fixed inset-0 z-50 flex items-center justify-center px-5">
              <div className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-3xl p-6 w-full max-w-sm shadow-2xl`}>
                <div className="flex items-center justify-between mb-5">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-2xl flex items-center justify-center" style={{ background: `${accent}18` }}>
                      <Shield size={18} strokeWidth={1.75} style={{ color: accent }} />
                    </div>
                    <div>
                      <div className="font-semibold">Сброс пароля</div>
                      <div className={`text-xs ${sub}`}>{resetPasswordTarget.name}</div>
                    </div>
                  </div>
                  <button onClick={() => { setResetPasswordTarget(null); setResetPasswordError(''); }}
                    className={`p-1.5 rounded-xl ${glass}`}><X size={16} strokeWidth={1.75} /></button>
                </div>

                <div className="space-y-3 mb-4">
                  <div>
                    <label className={`text-xs ${sub} block mb-1.5`}>Новый пароль</label>
                    <input
                      className={`${isDark ? 'bg-white/5 border-white/10 text-[#E4E4E7] placeholder-white/30' : 'bg-gray-50 border-black/10 text-[#131316] placeholder-gray-400'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none`}
                      type="text"
                      placeholder="Минимум 8 символов"
                      value={resetPasswordValue}
                      onChange={e => { setResetPasswordValue(e.target.value); setResetPasswordError(''); }}
                    />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1.5`}>Подтверждение</label>
                    <input
                      className={`${isDark ? 'bg-white/5 border-white/10 text-[#E4E4E7] placeholder-white/30' : 'bg-gray-50 border-black/10 text-[#131316] placeholder-gray-400'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none`}
                      type="text"
                      placeholder="Повторите пароль"
                      value={resetPasswordConfirm}
                      onChange={e => { setResetPasswordConfirm(e.target.value); setResetPasswordError(''); }}
                    />
                  </div>
                </div>

                {resetPasswordError && (
                  <motion.div initial={{ opacity: 0, y: -5 }} animate={{ opacity: 1, y: 0 }}
                    className="flex items-center gap-2 text-red-500 text-xs mb-3">
                    <AlertCircle size={13} strokeWidth={1.75} />{resetPasswordError}
                  </motion.div>
                )}

                <button
                  onClick={() => void handleResetPassword()}
                  disabled={!resetPasswordValue || !resetPasswordConfirm || employeeActionLoading?.type === 'reset-password'}
                  className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 disabled:opacity-50 transition-all"
                  style={{ background: accent }}
                >
                  {employeeActionLoading?.type === 'reset-password' ? 'Сохранение...' : 'Сбросить пароль'}
                </button>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      <Toaster />
    </div>
  );
}



