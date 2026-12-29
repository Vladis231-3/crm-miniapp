import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { reconcileNotifications } from './notifications';
import { submitOnce } from '../utils/requestIntent';
import { apiDownload, apiRequest, getTelegramWebApp, recoverSubmission } from '../api';
import { createSessionRequests, mergeBookingHistory, type BookingHistoryPage, type ClientDirectoryPage } from './sessionRequests';
import { formatDate, getScheduleDayIndex, getUpcomingDates, isPastTimeSlot, parseFlexibleDate } from '../utils/date';

export type Role = 'client' | 'admin' | 'worker' | 'owner' | 'accountant';
export type BookingStatus = 'new' | 'confirmed' | 'scheduled' | 'in_progress' | 'completed' | 'no_show' | 'cancelled' | 'admin_review';
export type PaymentType = 'cash' | 'transfer' | 'invoice';

export interface SessionInfo {
  databaseResetEnabled?: boolean;
  role: Role;
  actorId: string;
  sessionId: string;
  login?: string | null;
  displayName: string;
  /** true, когда интерфейс открыт «как другая роль» (предпросмотр создателя). */
  isPreview?: boolean;
  realRole?: Role | null;
  realDisplayName?: string | null;
}

/** Конкретный аккаунт, от имени которого можно посмотреть роль. */
export interface RolePreviewActor {
  id: string;
  name: string;
  login?: string | null;
  hint?: string | null;
}

export interface RolePreviewOption {
  role: Role;
  label: string;
  description: string;
  actors: RolePreviewActor[];
}

export interface RolePreviewState {
  available: boolean;
  roles: RolePreviewOption[];
  activeRole: Role | null;
  activeActorId: string | null;
  activeActorName: string | null;
  realRole: Role | null;
  realActorId: string | null;
  realActorName: string | null;
}

export interface ClientProfile {
  name: string;
  phone: string;
  car: string;
  plate: string;
  plateType?: string;
  vehicles?: Array<{ car: string; plate: string; plateType?: string; isMain?: boolean }>;
  registered: boolean;
}

export interface RegisteredClient {
  id: string;
  archivedAt?: string | null;
  name: string;
  phone: string;
  car: string;
  plate: string;
  plateType?: string;
  vehicles?: Array<{ car: string; plate: string; plateType?: string; isMain?: boolean }>;
  notes: string;
  debtBalance: number;
  adminRating: number;
  adminNote: string;
  referralSource: string;
  depositActive?: boolean;
  depositMonthly?: number;
  depositStartMonth?: string;
  depositPlan?: string;
  depositWashesIncluded?: number;
  depositWashesCarryover?: boolean;
  depositMinBalance?: number;
  depositBillingDay?: number;
  depositWashPrice?: number;
  createdAt: Date;
}

export interface ClientCreateInput {
  name: string;
  phone: string;
  car?: string;
  plate?: string;
  plateType?: string;
  notes?: string;
  referralSource?: string;
}

export interface Worker {
  id: string;
  role: 'admin' | 'worker' | 'owner' | 'accountant';
  name: string;
  experience: string;
  defaultPercent: number | '';
  salaryBase: number;
  salaryPerShift: number;
  available: boolean;
  active: boolean;
  phone: string;
  email: string;
  city: string;
  specialty: string;
  about: string;
  telegramChatId: string;
  extraRoles?: string[];
  payrollSummary?: WorkerPayrollSummary;
}

export type PayrollEntryKind = 'bonus' | 'advance' | 'deduction' | 'payout' | 'adjustment' | 'fine';

export interface PayrollEntry {
  id: string;
  workerId: string;
  kind: PayrollEntryKind;
  kindLabel?: string | null;
  amount: number;
  note: string;
  createdAt: Date;
  createdByRole: 'admin' | 'worker' | 'owner' | 'accountant';
  createdByName: string;
  /** Дата периода (DD.MM.YYYY), к которому относится операция. */
  entryDate?: string | null;
}

export interface WorkerPayrollBooking {
  bookingId: string;
  service: string;
  date: string;
  time: string;
  price: number;
  earned: number;
  percent: number | '';
  car?: string;
  plate?: string;
}

export interface WorkerPayrollSummary {
  completedBookings: number;
  completedRevenue: number;
  accruedFromBookings: number;
  baseSalary: number;
  /** Начислено за смены (shiftCount * salary_per_shift). Приходит с бэка (WorkerPayrollSummaryPayload). */
  shiftPayTotal: number;
  /** Количество смен в периоде. Приходит с бэка (WorkerPayrollSummaryPayload). */
  shiftCount: number;
  bonusTotal: number;
  adjustmentTotal: number;
  advanceTotal: number;
  deductionTotal: number;
  fineTotal?: number;
  payoutTotal: number;
  totalAccrued: number;
  totalDeducted: number;
  balance: number;
  bookingItems: WorkerPayrollBooking[];
  entries: PayrollEntry[];
}

export interface BookingServiceItem {
  name: string;
  serviceId: string;
  price: number;
  duration: number;
}

export interface AdditionalServiceWorker {
  workerId: string;
  workerName: string;
  percent: number;
  payType?: 'percent' | 'fixed';
  fixedAmount?: number;
}

export interface AdditionalService {
  id: string;
  serviceId: string | null;
  name: string;
  price: number;
  duration: number;
  status: string;
  priceMode?: 'add' | 'subtract';
  isOutsource?: boolean;
  outsourceAmount?: number;
  outsourcerId?: string | null;
  createdAt: Date;
  workers: AdditionalServiceWorker[];
}

export interface AddAdditionalServiceInput {
  serviceId?: string | null;
  name: string;
  price: number;
  duration: number;
  priceMode?: 'add' | 'subtract';
  isOutsource?: boolean;
  outsourceAmount?: number;
  outsourcerId?: string | null;
  workers: AdditionalServiceWorker[];
}

export interface Booking {
  id: string;
  clientId: string;
  clientName: string;
  clientPhone: string;
  service: string;
  serviceId: string;
  date: string;
  time: string;
  duration: number;
  price: number;
  status: BookingStatus;
  workers: { workerId: string; workerName: string; percent: number | ''; payType?: 'percent' | 'fixed'; fixedAmount?: number }[];
  box: string;
  paymentType: PaymentType;
  paymentSettled: boolean;
  isOutsource: boolean;
  outsourceAmount: number;
  outsourcerId?: string | null;
  // Цена основной услуги за вычетом аутсорса: база доли мастера.
  mainBaseAmount?: number;
  createdAt: Date;
  notes?: string;
  car?: string;
  plate?: string;
  plateType?: string;
  services: BookingServiceItem[];
  additionalServices: AdditionalService[];
  materials: BookingMaterial[];
  materialsWrittenOff: boolean;
  /** Источник записи: 'bot' | 'google' | 'manual' | null */
  source?: string | null;
  /** Откуда о нас узнал (уровень визита) */
  referralSource?: string;
  /** Повторный визит */
  isRepeatVisit?: boolean;
  /** Причина отмены / неявки (код из constants/cancelReasons) и комментарий */
  cancelReason?: string;
  cancelComment?: string;
  cancelledAt?: string | null;
  startedAt?: string | null;
  completedAt?: string | null;
}

type AvailabilityOptions = {
  durationMinutes?: number;
  serviceId?: string;
  resourceGroup?: string;
  signal?: AbortSignal;
};

export interface BookingSlotAvailability {
  time: string;
  available: boolean;
  freeBoxes: number;
  occupiedBoxes: number;
  rentalBox?: string | null;
  rentalPrice?: number | null;
}

export type BookingCreateInput = Omit<Booking, 'id' | 'createdAt' | 'services' | 'additionalServices' | 'materials' | 'materialsWrittenOff'> & {
  notifyWorkers?: boolean;
  notifyClient?: boolean;
  services?: BookingServiceItem[];
  additionalServices?: AdditionalService[];
  materials?: BookingMaterial[];
  materialsWrittenOff?: boolean;
  referralSource?: string;
  // T3: ключ идемпотентности (бэкенд возвращает существующую запись на повтор).
  clientRequestId?: string;
};

export { newClientRequestId } from '../utils/requestIntent';

export type BookingUpdateInput = Partial<Booking> & {
  notifyWorkers?: boolean;
  services?: BookingServiceItem[];
};

export interface Notification {
  id: string;
  recipientRole: Role;
  recipientId?: string;
  message: string;
  read: boolean;
  createdAt: Date;
}

export interface WorkerBroadcastResult {
  delivered: number;
  telegramSent: number;
  message: string;
  recipientIds: string[];
}

export interface StockItem {
  id: string;
  name: string;
  qty: number;
  unit: string;
  unitPrice: number;
  category: string;
  categoryId?: string;
}

export interface StockCategory {
  id: string;
  name: string;
  parentId?: string;
}

export interface BookingMaterial {
  id: string;
  stockItemId?: string;
  name: string;
  qty: number;
  unit: string;
  unitPrice: number;
}

export interface ShiftChecklistItem {
  stockItemId: string;
  name: string;
  unit: string;
  startQty?: number | null;
  endQty?: number | null;
  actualQty: number;
}

export interface ShiftChecklist {
  id: string;
  workerId: string;
  workerName: string;
  phase: 'start' | 'end';
  note: string;
  createdAt: Date;
  items: ShiftChecklistItem[];
}

export interface AdminShiftInspectionSupply {
  stockItemId: string;
  name: string;
  category: string;
  unit: string;
  qty: number;
  checked: boolean;
}

export interface AdminShiftInspectionMaster {
  workerId: string;
  workerName: string;
  checked: boolean;
}

export interface AdminShiftInspection {
  id: string;
  adminId: string;
  adminName: string;
  status: 'pending' | 'approved' | 'rejected';
  createdAt: Date;
  reviewedAt?: Date | null;
  floorPhotoUrl: string;
  clothsReady: boolean;
  suppliesChecked: boolean;
  note: string;
  issueNote: string;
  ownerDecisionBy?: string | null;
  supplies: AdminShiftInspectionSupply[];
  masters: AdminShiftInspectionMaster[];
}

export interface Expense {
  isDebtRepayment?: boolean;
  id: string;
  title: string;
  amount: number;
  category: string;
  date: string;
  note?: string;
  resourceGroup?: string;
}

export interface Income {
  id: string;
  amount: number;
  source: string;
  note?: string | null;
  createdById: string;
  date: string;
  createdAt: string;
  resourceGroup?: string;
}

export interface StockWriteOff {
  id: string;
  stockItemId?: string | null;
  stockItemName: string;
  qty: number;
  unit: string;
  unitPrice: number;
  totalCost: number;
  source: string;
  bookingId?: string | null;
  bookingService?: string | null;
  bookingClientName?: string | null;
  bookingDate?: string | null;
  bookingWorkerNames?: string | null;
  note?: string | null;
  createdAt: string;
}

export interface Penalty {
  id: string;
  workerId: string;
  workerName: string;
  ownerId: string;
  title: string;
  reason: string;
  createdAt: Date;
  activeUntil: Date;
  revokedAt?: Date | null;
}

export interface TelegramLinkCode {
  code: string;
  expiresAt: Date;
  linked: boolean;
}

export type OwnerExportKind = 'report' | 'pdf' | 'piggy-bank';
export type OwnerReportPeriod = 'daily' | 'weekly';
export type OwnerReportSegment = 'wash' | 'detailing';
export interface OwnerExportParams {
  segment?: 'all' | 'wash' | 'detailing';
  date_from?: string;
  date_to?: string;
  // Экспорт копилки: какую копилку выгружать (all — все)
  resource_group?: 'all' | 'wash' | 'detailing' | 'general';
}

export interface OwnerExportDelivery {
  message: string;
  fileName: string;
  telegramSent: boolean;
  telegramChatId?: string | null;
  /** Заполнен при HTTP 207 — доставлено не всем получателям. */
  partial?: TelegramBroadcastPayload;
}

/** Зеркало backend schemas.py: TelegramDeliveryResult. */
export interface TelegramDeliveryResult {
  owner_id: string;
  success: boolean;
  error?: string | null;
}

/** Зеркало backend schemas.py: TelegramBroadcastPayload (тело ответа HTTP 207). */
export interface TelegramBroadcastPayload {
  results: TelegramDeliveryResult[];
  delivered: number;
  failed: number;
}

export interface DepositTransactionPayload {
  id: string;
  clientId: string;
  date: string;
  transaction_type: string;
  amount: number;
  balance_after: number;
  description: string;
  bookingId?: string | null;
  createdById?: string | null;
  createdAt: Date;
  car?: string;
  plate?: string;
}

export interface DepositClosedMonth {
  id: string;
  clientId: string;
  month: string;
  subscription: number;
  washTotal: number;
  balanceAfter: number;
  carryoverWashes?: number;
  closedAt?: Date | null;
}

export interface DepositStats {
  totalTopUps: number;
  totalWashDebits: number;
  totalAdjustments: number;
  totalWashCount: number;
  avgWashPrice: number;
  monthsActive: number;
  startMonth: string;
}

export interface DepositMonthBreakdown {
  month: string;
  washTotal: number;
  washCount: number;
  subscription: number;
  washLimit: number | null;
  carriedWashes: number;
  topUp: number;
  adjust: number;
  closed: boolean;
  balanceStart: number;
  balanceAfter: number;
}

export interface DepositOverview {
  clientId: string;
  clientName: string;
  depositActive: boolean;
  depositMonthly: number;
  depositStartMonth: string;
  depositPlan: string;
  depositWashesIncluded: number;
  depositWashesCarryover: boolean;
  depositMinBalance: number;
  depositBillingDay: number;
  depositWashPrice: number;
  balance: number;
  monthLabel: string;
  monthWashTotal: number;
  monthWashCount: number;
  monthSubscription: number;
  monthPayable: number;
  planWashLimit: number;
  washesLeft: number;
  carriedWashes: number;
  needsTopUp: boolean;
  monthPending: boolean;
  stats: DepositStats;
  transactions: DepositTransactionPayload[];
  closedMonths: DepositClosedMonth[];
  monthRows: DepositMonthBreakdown[];
}

export interface DepositSummaryItem {
  clientId: string;
  clientName: string;
  depositMonthly: number;
  balance: number;
  active: boolean;
  depositPlan: string;
  monthLabel: string;
  monthWashCount: number;
  planWashLimit: number;
  washesLeft: number;
  needsTopUp: boolean;
  monthPending: boolean;
  startMonth: string;
}

export interface DepositWashInput {
  customService?: boolean;
  clientId: string;
  car: string;
  plate: string;
  plateType?: string;
  price: number;
  date?: string;
  time?: string;
  duration?: number;
  serviceId?: string;
  service?: string;
  workerId?: string;
  workerName?: string;
  workerPercent?: number;
}

export interface DepositSubscriptionPatch {
  depositActive?: boolean;
  depositMonthly?: number;
  depositStartMonth?: string;
  depositPlan?: string;
  depositWashesIncluded?: number;
  depositWashesCarryover?: boolean;
  depositMinBalance?: number;
  depositBillingDay?: number;
  depositWashPrice?: number;
}

export interface OwnerDatabaseResetPreview {
  ownersPreserved: number;
  employeesDeleted: number;
  clientsDeleted: number;
  bookingsDeleted: number;
  notificationsDeleted: number;
  stockItemsDeleted: number;
  expensesDeleted: number;
  penaltiesDeleted: number;
  servicesReset: number;
  boxesReset: number;
  scheduleReset: number;
  settingsReset: number;
  tableCounts?: Record<string, number>;
}

export interface OwnerDatabaseResetStart {
  requestId: string;
  creatorCodeExpiresAt: Date;
  confirmationPhrase: string;
  preview: OwnerDatabaseResetPreview;
  warnings: string[];
  message: string;
}

export interface OwnerDatabaseResetApproval {
  requestId: string;
  finalizeAfter: Date;
  preview: OwnerDatabaseResetPreview;
  warnings: string[];
  message: string;
}

export interface OwnerDatabaseResetResult {
  message: string;
  preview: OwnerDatabaseResetPreview;
}

export interface Service {
  id: string;
  name: string;
  category: string;
  price: number;
  duration: number;
  resourceGroup: string;
  washType: string;
  desc: string;
  active: boolean;
  materialConsumption: number | null;
  isFixedMaster: boolean;
  masterPayType?: string;
  masterPayValue?: number;
  piggyPayType?: string;
  piggyPayValue?: number;
  ownerPayType?: string;
  ownerPayValue?: number;
  ownerSplitEnabled?: boolean;
  materials?: Array<{ stockItemId: string; name: string; qty: number; unit: string }>;
  splitOrder?: string[];
  piggyTarget?: string;
}

export interface Box {
  id: string;
  name: string;
  resourceGroup: string;
  pricePerHour: number;
  active: boolean;
  description: string;
}

export interface ScheduleDay {
  dayIndex: number;
  day: string;
  open: string;
  close: string;
  active: boolean;
}

export interface AdminNotificationSettings {
  newBooking: boolean;
  cancelled: boolean;
  paymentDue: boolean;
  workerAssigned: boolean;
  reminders: boolean;
}

export interface AdminProfile {
  name: string;
  email: string;
  phone: string;
  telegramChatId: string;
}

export interface WorkerNotificationSettings {
  newTask: boolean;
  taskUpdate: boolean;
  payment: boolean;
  reminders: boolean;
  sms: boolean;
}

export interface WorkerProfile {
  name: string;
  phone: string;
  email: string;
  city: string;
  experience: string;
  specialty: string;
  about: string;
  percent: number | '';
}

export type OperatingMode = 'open' | 'closed' | 'maintenance';

export interface OwnerCompany {
  name: string;
  legalName: string;
  inn: string;
  address: string;
  phone: string;
  email: string;
  operatingMode: OperatingMode;
}

export interface OwnerNotificationSettings {
  telegramBot: boolean;
  emailReports: boolean;
  smsReminders: boolean;
  lowStock: boolean;
  dailyReport: boolean;
  weeklyReport: boolean;
  bookingReminders: boolean;
  bookingReminderHours: number;
  bookingReminderDays?: number;
}

export interface OwnerReminderDispatchResult {
  message: string;
  targetDate: string;
  clientReminders: number;
  workerReminders: number;
  telegramDelivered: number;
  telegramQueued: number;
  telegramFailed: number;
}

export interface OwnerIntegrations {
  telegram: boolean;
  yookassa: boolean;
  amoCrm: boolean;
  googleCalendar: boolean;
}

export interface OwnerSecurity {
  twoFactor: boolean;
}

export interface EmployeeSetting {
  id: string;
  role: 'admin' | 'worker' | 'accountant';
  name: string;
  percent: number | '';
  salaryBase: number;
  salaryPerShift: number;
  active: boolean;
  telegramChatId: string;
}

export type AdminPayrollSetting = Omit<EmployeeSetting, 'salaryPerShift'> & { salaryPerShift?: number };

export interface WorkerCreateInput {
  role: 'admin' | 'worker' | 'accountant';
  name: string;
  login: string;
  password: string;
  percent: number | '';
  salaryBase: number;
  phone?: string;
  email?: string;
  telegramChatId: string;
}

export interface PayrollEntryCreateInput {
  workerId: string;
  kind: PayrollEntryKind;
  amount: number;
  note: string;
  /** Период, к которому относится операция (entry_date = конец периода). */
  period?: string;
  dateFrom?: string;
  dateTo?: string;
  /** Ключ идемпотентности: повторная отправка не создаёт дубликат операции. */
  clientRequestId?: string;
}

export interface ContentStats {
  value: string;
  label: string;
}

export interface ContentHeroTitle {
  before: string;
  highlight: string;
  after: string;
}

export interface ContentHero {
  backgroundImage: string;
  badgeText: string;
  title: ContentHeroTitle;
  subtitle: string;
  button1Text: string;
  button1Action: string;
  button2Text: string;
  button2Action: string;
  stats: ContentStats[];
}

export interface ContentAbout {
  text: string;
  features: string[];
  image: string;
}

export interface ContentService {
  title: string;
  subtitle: string;
  description: string;
  price: string;
  features: string[];
  image: string;
  accent: string;
  category: string;
}

export interface ContentWorks {
  title: string;
  description: string;
  image_url: string;
}

export interface ContentData {
  hero: ContentHero;
  about: ContentAbout;
  services: ContentService[];
  works: ContentWorks[];
}

export interface SettingsBundle {
  adminProfile: AdminProfile;
  adminNotificationSettings: AdminNotificationSettings;
  ownerCompany: OwnerCompany;
  ownerNotificationSettings: OwnerNotificationSettings;
  ownerIntegrations: OwnerIntegrations;
  ownerSecurity: OwnerSecurity;
  workerNotificationSettings: Record<string, WorkerNotificationSettings>;
}

interface BootstrapPayload {
  session: SessionInfo;
  bookingHistoryFrom?: string | null;
  clientCount?: number;
  clientsDeferred?: boolean;
  clientProfile: ClientProfile | null;
  staffProfile: Worker | null;
  clients: Array<Omit<RegisteredClient, 'createdAt'> & { createdAt: string }>;
  bookings: Array<Omit<Booking, 'createdAt'> & { createdAt: string }>;
  notifications: Array<Omit<Notification, 'createdAt'> & { createdAt: string }>;
  stockItems: StockItem[];
  stockCategories: StockCategory[];
  expenses: Expense[];
  incomes?: Income[];
  penalties: Array<Omit<Penalty, 'createdAt' | 'activeUntil' | 'revokedAt'> & { createdAt: string; activeUntil: string; revokedAt?: string | null }>;
  workers: Worker[];
  services: Service[];
  boxes: Box[];
  schedule: ScheduleDay[];
  settings: SettingsBundle;
  rolePreview?: RolePreviewState | null;
}

interface AppContextType {
  loading: boolean;
  authLoading: boolean;
  error: string | null;
  session: SessionInfo | null;
  isDark: boolean;
  toggleTheme: () => void;
  /** Сбросить ручной выбор темы и вернуться к схеме Telegram. */
  resetThemeToAuto: () => void;
  logout: () => void;
  clientProfile: ClientProfile;
  staffProfile: Worker | null;
  clients: RegisteredClient[];
  clientCount: number;
  clientsDeferred: boolean;
  loadClientDirectory: () => Promise<void>;
  bookings: Booking[];
  notifications: Notification[];
  stockItems: StockItem[];
  stockCategories: StockCategory[];
  expenses: Expense[];
  incomes: Income[];
  penalties: Penalty[];
  workers: Worker[];
  services: Service[];
  boxes: Box[];
  schedule: ScheduleDay[];
  settings: SettingsBundle;
  /** Доступно только создателю: null/undefined и available=false — переключатель не рисуем. */
  rolePreview: RolePreviewState | null;
  upcomingDates: string[];
  todayLabel: string;
  tomorrowLabel: string;
  getTimeSlotsForDate: (date: string, options?: { durationMinutes?: number; boxName?: string; resourceGroup?: string }) => string[];
  getBookingAvailabilityForDate: (date: string, options?: AvailabilityOptions) => Promise<BookingSlotAvailability[]>;
  loginClient: (profile: { name: string; car?: string; plate?: string; registered?: boolean }) => Promise<Role>;
  linkStaff: (login: string, password: string) => Promise<Role>;
  switchRole: (targetRole: Role) => Promise<void>;
  /** Открыть интерфейс от имени другой роли (только создатель). */
  startRolePreview: (role: Role, actorId?: string) => Promise<void>;
  /** Вернуться в собственную роль создателя. */
  stopRolePreview: () => Promise<void>;
  updateClientProfile: (profile: Partial<ClientProfile>) => Promise<void>;
  addClient: (client: ClientCreateInput) => Promise<RegisteredClient>;
  updateClientCard: (clientId: string, updates: Partial<Pick<RegisteredClient, 'name' | 'phone' | 'car' | 'plate' | 'plateType' | 'notes' | 'debtBalance' | 'adminRating' | 'adminNote' | 'referralSource'> & { vehicles?: Array<{ car: string; plate: string; plateType?: string; isMain?: boolean }> }>) => Promise<void>;
  setClientArchived: (clientId: string, archived: boolean) => Promise<void>;
  deleteClient: (clientId: string) => Promise<void>;
  listDepositClients: () => Promise<DepositSummaryItem[]>;
  getDepositOverview: (clientId: string) => Promise<DepositOverview>;
  updateDepositSubscription: (clientId: string, patch: DepositSubscriptionPatch) => Promise<DepositOverview>;
  depositTopUp: (clientId: string, amount: number, note?: string, date?: string) => Promise<DepositTransactionPayload>;
  depositAdjust: (clientId: string, amount: number, note?: string) => Promise<DepositOverview>;
  depositRecordWash: (wash: DepositWashInput) => Promise<DepositOverview>;
  depositSettleMonth: (clientId: string, month: string) => Promise<DepositOverview>;
  downloadDepositExport: (clientId: string) => Promise<string>;
  downloadDepositExportAll: () => Promise<string>;
  sendDepositExport: (clientId: string) => Promise<OwnerExportDelivery>;
  sendDepositExportAll: () => Promise<OwnerExportDelivery>;
  addBooking: (booking: BookingCreateInput) => Promise<Booking>;
  updateBooking: (id: string, updates: BookingUpdateInput, signal?: AbortSignal) => Promise<Booking>;
  deleteBooking: (id: string) => Promise<void>;
  addBookingService: (bookingId: string, service: Omit<BookingServiceItem, 'serviceId'> & { serviceId: string }) => Promise<Booking>;
  addBookingAdditionalService: (bookingId: string, service: AddAdditionalServiceInput) => Promise<Booking>;
  updateBookingAdditionalService: (bookingId: string, additionalServiceId: string, updates: Partial<AddAdditionalServiceInput>) => Promise<Booking>;
  removeBookingAdditionalService: (bookingId: string, additionalServiceId: string) => Promise<Booking>;
  addNotification: (notification: Omit<Notification, 'id' | 'createdAt'>) => Promise<void>;
  markNotificationRead: (id: string) => Promise<void>;
  markAllNotificationsRead: (role: Role) => Promise<void>;
  refreshNotifications: (signal?: AbortSignal) => Promise<void>;
  sendWorkerBroadcast: (message: string, workerIds?: string[]) => Promise<WorkerBroadcastResult>;
  takeNotificationToWork: (id: string) => Promise<void>;
  completeNotificationTask: (id: string) => Promise<void>;
  addStockItem: (item: Omit<StockItem, 'id'>) => Promise<void>;
  updateStockItem: (id: string, updates: Partial<StockItem>) => Promise<void>;
  writeOffStock: (id: string, qty: number) => Promise<void>;
  deleteStockItem: (id: string) => Promise<void>;
  getWriteOffHistory: () => Promise<StockWriteOff[]>;
  addStockCategory: (category: Omit<StockCategory, 'id'>) => Promise<void>;
  updateStockCategory: (id: string, updates: Partial<StockCategory>) => Promise<void>;
  deleteStockCategory: (id: string) => Promise<void>;
  addExpense: (expense: Omit<Expense, 'id'> & { clientRequestId?: string }) => Promise<void>;
  addIncome: (income: { amount: number; source: string; note?: string; date: string; serviceCategory?: string; resourceGroup?: string; clientRequestId?: string }) => Promise<void>;
  updateExpense: (id: string, patch: { title?: string; amount?: number; category?: string; date?: string; note?: string | null; resourceGroup?: string }) => Promise<void>;
  updateIncome: (id: string, patch: { amount?: number; source?: string; note?: string | null; date?: string; resourceGroup?: string }) => Promise<void>;
  addPenalty: (penalty: Omit<Penalty, 'id' | 'createdAt' | 'activeUntil' | 'revokedAt' | 'workerName' | 'ownerId'>) => Promise<void>;
  revokePenalty: (penaltyId: string) => Promise<void>;
  revokeAllPenalties: (workerId: string) => Promise<void>;
  createTelegramLinkCode: () => Promise<TelegramLinkCode>;
  downloadOwnerExport: (kind: OwnerExportKind, params?: OwnerExportParams) => Promise<string>;
  sendOwnerExportToTelegram: (kind: OwnerExportKind, params?: OwnerExportParams) => Promise<OwnerExportDelivery>;
  sendOwnerSummaryReport: (period: OwnerReportPeriod, segment: OwnerReportSegment) => Promise<string>;
    dispatchOwnerReminders: (options?: { targetDate?: string; force?: boolean }) => Promise<OwnerReminderDispatchResult>;
    remindAdminAboutInactiveClients: () => Promise<string>;
  saveServices: (services: Service[]) => Promise<void>;
  saveBoxes: (boxes: Box[]) => Promise<void>;
  saveSchedule: (schedule: ScheduleDay[]) => Promise<void>;
  saveAdminProfile: (profile: AdminProfile) => Promise<void>;
  saveAdminNotificationSettings: (settings: AdminNotificationSettings) => Promise<void>;
  saveWorkerProfile: (workerId: string, profile: WorkerProfile) => Promise<void>;
  saveWorkerNotificationSettings: (workerId: string, settings: WorkerNotificationSettings) => Promise<void>;
  saveOwnerCompany: (company: OwnerCompany) => Promise<void>;
  saveOwnerNotificationSettings: (settings: OwnerNotificationSettings) => Promise<void>;
  saveOwnerIntegrations: (settings: OwnerIntegrations) => Promise<void>;
  saveOwnerSecurity: (settings: OwnerSecurity) => Promise<void>;
  saveWorkerSettings: (settings: EmployeeSetting[]) => Promise<void>;
  saveAdminWorkerPayroll: (settings: AdminPayrollSetting[], period?: { period: string; dateFrom?: string; dateTo?: string }) => Promise<void>;
  setOwnerMasterRole: (ownerId: string, worksAsMaster: boolean) => Promise<Worker>;
  saveContent: (content: ContentData) => Promise<void>;
  content: ContentData;
  createPayrollEntry: (entry: PayrollEntryCreateInput) => Promise<void>;
  listShiftChecklists: () => Promise<ShiftChecklist[]>;
  submitShiftChecklist: (payload: { phase: 'start' | 'end'; note?: string; items: Array<{ stockItemId: string; actualQty: number }> }) => Promise<ShiftChecklist>;
  listAdminShiftInspections: () => Promise<AdminShiftInspection[]>;
  submitAdminShiftInspection: (payload: {
    floorPhotoUrl: string;
    clothsReady: boolean;
    supplies: Array<{ stockItemId: string; checked: boolean }>;
    masters: Array<{ workerId: string; checked: boolean }>;
    note?: string;
  }) => Promise<AdminShiftInspection>;
  openShiftForMasters: (payload: { masterIds: string[]; note?: string }) => Promise<AdminShiftInspection>;
  hireWorker: (worker: WorkerCreateInput) => Promise<Worker>;
  fireWorker: (workerId: string) => Promise<void>;
  resetWorkerPassword: (workerId: string, newPassword: string) => Promise<void>;
  changePassword: (currentPassword: string, newPassword: string) => Promise<void>;
  requestOwnerDatabaseReset: (password: string) => Promise<OwnerDatabaseResetStart>;
  approveOwnerDatabaseReset: (requestId: string, creatorCode: string, confirmationPhrase: string) => Promise<OwnerDatabaseResetApproval>;
  executeOwnerDatabaseReset: (requestId: string) => Promise<OwnerDatabaseResetResult>;
  refreshBootstrap: () => Promise<void>;
  bookingHistoryFrom: string | null;
  loadBookingHistory: () => Promise<void>;
  checkConsent: () => Promise<boolean>;
  submitConsent: () => Promise<void>;
}

const EMPTY_CLIENT_PROFILE: ClientProfile = { name: '', phone: '', car: '', plate: '', vehicles: [], registered: false };
const EMPTY_WORKER_NOTIFICATIONS: WorkerNotificationSettings = { newTask: true, taskUpdate: true, payment: true, reminders: false, sms: false };
const EMPTY_SETTINGS: SettingsBundle = {
  adminProfile: { name: 'Администратор', email: '', phone: '', telegramChatId: '' },
  adminNotificationSettings: { newBooking: true, cancelled: true, paymentDue: false, workerAssigned: true, reminders: true },
  ownerCompany: { name: 'ATMOSFERA', legalName: '', inn: '', address: '', phone: '', email: '', operatingMode: 'open' },
  ownerNotificationSettings: { telegramBot: true, emailReports: true, smsReminders: false, lowStock: true, dailyReport: true, weeklyReport: false, bookingReminders: true, bookingReminderHours: 24, bookingReminderDays: 1 },
  ownerIntegrations: { telegram: true, yookassa: false, amoCrm: false, googleCalendar: false },
  ownerSecurity: { twoFactor: false },
  workerNotificationSettings: {},
};

export const EMPTY_CONTENT: ContentData = {
  hero: {
    backgroundImage: '',
    badgeText: 'ATMOSFERA ДЕТЕЙЛИНГ',
    title: { before: 'Ваш автомобиль заслуживает ', highlight: 'лучшего', after: ' ухода' },
    subtitle: 'Премиум мойка и детейлинг для безупречного блеска вашего авто.',
    button1Text: 'Наши услуги',
    button1Action: 'services',
    button2Text: 'Записаться',
    button2Action: 'contact',
    stats: [
      { value: '4.9', label: 'Средний рейтинг' },
      { value: '15 мин', label: 'Экспресс-мойка' },
      { value: '100%', label: 'Довольных клиентов' },
    ],
  },
  about: { text: '', features: [], image: '' },
  services: [],
  works: [],
};
const ACTIVE_BOOKING_STATUSES: BookingStatus[] = ['new', 'confirmed', 'scheduled', 'in_progress'];

function timeToMinutes(value: string): number | null {
  const [hours, minutes] = value.split(':').map(Number);
  if (!Number.isFinite(hours) || !Number.isFinite(minutes)) return null;
  if (hours < 0 || hours > 23 || minutes < 0 || minutes > 59) return null;
  return hours * 60 + minutes;
}

function minutesToTime(totalMinutes: number): string {
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;
  return `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}`;
}

function buildTimeSlots(openMinutes: number, closeMinutes: number, stepMinutes = 30): string[] {
  const slots: string[] = [];
  for (let current = openMinutes; current + stepMinutes <= closeMinutes; current += stepMinutes) {
    slots.push(minutesToTime(current));
  }
  return slots;
}

function timeRangesOverlap(startA: number, endA: number, startB: number, endB: number): boolean {
  return startA < endB && endA > startB;
}

const AppContext = createContext<AppContextType | null>(null);

function normalizeWorker(worker: Worker) {
  return {
    ...worker,
    payrollSummary: worker.payrollSummary ? {
      ...worker.payrollSummary,
      bookingItems: worker.payrollSummary.bookingItems || [],
      entries: (worker.payrollSummary.entries || []).map((entry) => ({
        ...entry,
        createdAt: new Date(entry.createdAt),
      })),
    } : undefined,
  };
}

type BookingResponse = BootstrapPayload['bookings'][number];

function normalizeBooking(booking: BookingResponse) {
  return {
    ...booking,
    createdAt: new Date(booking.createdAt),
    additionalServices: (booking.additionalServices || []).map((as) => ({
      ...as,
      createdAt: new Date(as.createdAt),
    })),
  };
}

function normalizeBootstrap(bootstrap: BootstrapPayload) {
  return {
    ...bootstrap,
    clients: bootstrap.clients.map((client) => ({ ...client, createdAt: new Date(client.createdAt) })),
    bookings: bootstrap.bookings.map(normalizeBooking),
    notifications: bootstrap.notifications.map((notification) => ({ ...notification, createdAt: new Date(notification.createdAt) })),
    penalties: bootstrap.penalties.map((penalty) => ({
      ...penalty,
      createdAt: new Date(penalty.createdAt),
      activeUntil: new Date(penalty.activeUntil),
      revokedAt: penalty.revokedAt ? new Date(penalty.revokedAt) : null,
    })),
    staffProfile: bootstrap.staffProfile ? normalizeWorker(bootstrap.staffProfile) : null,
    workers: bootstrap.workers.map((worker) => normalizeWorker(worker)),
  };
}

async function checkConsent() {
  const response = await apiRequest<{ consented: boolean }>('/api/auth/consent/check');
  return response.consented;
}

// --- Тема: persist ручного выбора (REDESIGN_PLAN.md §6.1) ---
// null = авто (следовать за Telegram); 'dark' | 'light' = ручной выбор.
const THEME_OVERRIDE_KEY = 'atmosfera-theme-override';
const readThemeOverride = (): 'dark' | 'light' | null => {
  try {
    const raw = window.localStorage.getItem(THEME_OVERRIDE_KEY);
    return raw === 'dark' || raw === 'light' ? raw : null;
  } catch {
    return null;
  }
};
const writeThemeOverride = (value: 'dark' | 'light' | null) => {
  try {
    if (value === null) window.localStorage.removeItem(THEME_OVERRIDE_KEY);
    else window.localStorage.setItem(THEME_OVERRIDE_KEY, value);
  } catch {
    /* приватный режим — выбор живёт до перезагрузки */
  }
};

async function getWriteOffHistory(): Promise<StockWriteOff[]> {
  return apiRequest<StockWriteOff[]>('/api/stock/write-off-history');
}

async function listShiftChecklists() {
  const entries = await apiRequest<Array<Omit<ShiftChecklist, 'createdAt'> & { createdAt: string }>>('/api/shift-checklists');
  return entries.map((entry) => ({ ...entry, createdAt: new Date(entry.createdAt) }));
}

async function listAdminShiftInspections() {
  const entries = await apiRequest<Array<Omit<AdminShiftInspection, 'createdAt' | 'reviewedAt'> & { createdAt: string; reviewedAt?: string | null }>>('/api/admin/shift-inspections');
  return entries.map((entry) => ({
    ...entry,
    createdAt: new Date(entry.createdAt),
    reviewedAt: entry.reviewedAt ? new Date(entry.reviewedAt) : null,
  }));
}

export function AppProvider({ children }: { children: React.ReactNode }) {
  const [loading, setLoading] = useState(true);
  const [authLoading, setAuthLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [session, setSession] = useState<SessionInfo | null>(null);
  const [rolePreview, setRolePreview] = useState<RolePreviewState | null>(null);
  const [isDark, setIsDark] = useState<boolean>(() => {
    const override = readThemeOverride();
    if (override !== null) return override === 'dark';
    return getTelegramWebApp()?.colorScheme === 'dark';
  });
  const [clientProfile, setClientProfile] = useState<ClientProfile>(EMPTY_CLIENT_PROFILE);
  const [staffProfile, setStaffProfile] = useState<Worker | null>(null);
  const [clients, setClients] = useState<RegisteredClient[]>([]);
  const [deferredClientCount, setDeferredClientCount] = useState<number | null>(null);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [bookingHistoryFrom, setBookingHistoryFrom] = useState<string | null>(null);
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [stockItems, setStockItems] = useState<StockItem[]>([]);
  const [stockCategories, setStockCategories] = useState<StockCategory[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [incomes, setIncomes] = useState<Income[]>([]);
  const [penalties, setPenalties] = useState<Penalty[]>([]);
  const [workers, setWorkers] = useState<Worker[]>([]);
  const [services, setServices] = useState<Service[]>([]);
  const [boxes, setBoxes] = useState<Box[]>([]);
  const [schedule, setSchedule] = useState<ScheduleDay[]>([]);
  const [settings, setSettings] = useState<SettingsBundle>(EMPTY_SETTINGS);
  const [content, setContent] = useState<ContentData>(EMPTY_CONTENT);

  const [upcomingDates, setUpcomingDates] = useState(() => getUpcomingDates(10));
  // Смена дня не должна зависеть от появления новых уведомлений.
  useEffect(() => {
    let timer: number;
    function syncDates() {
      window.clearTimeout(timer);
      const now = new Date();
      const nextDay = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
      setUpcomingDates(current => current[0] === formatDate(now) ? current : getUpcomingDates(10));
      timer = window.setTimeout(syncDates, nextDay.getTime() - now.getTime());
    }
    syncDates();
    document.addEventListener('visibilitychange', syncDates);
    return () => {
      window.clearTimeout(timer);
      document.removeEventListener('visibilitychange', syncDates);
    };
  }, []);
  const todayLabel = upcomingDates[0];
  const tomorrowLabel = upcomingDates[1] || upcomingDates[0];

  function applyBootstrap(bootstrap: BootstrapPayload, history?: BookingResponse[]) {
    const normalized = normalizeBootstrap(bootstrap);
    setSession(normalized.session);
    setClientProfile(normalized.clientProfile || EMPTY_CLIENT_PROFILE);
    setStaffProfile(normalized.staffProfile || null);
    setClients(normalized.clients);
    setDeferredClientCount(bootstrap.clientsDeferred ? bootstrap.clientCount ?? 0 : null);
    setBookings(history ? mergeBookingHistory(normalized.bookings, history.map(normalizeBooking)) : normalized.bookings);
    setBookingHistoryFrom(history ? null : normalized.bookingHistoryFrom ?? null);
    setNotifications(normalized.notifications);
    setStockItems(normalized.stockItems);
    setStockCategories(normalized.stockCategories || []);
    setExpenses(normalized.expenses);
    setIncomes(normalized.incomes ?? []);
    setPenalties(normalized.penalties);
    setWorkers(normalized.workers);
    setServices(normalized.services);
    setBoxes(normalized.boxes);
    setSchedule(normalized.schedule);
    setSettings({
      ...EMPTY_SETTINGS,
      ...normalized.settings,
      adminProfile: { ...EMPTY_SETTINGS.adminProfile, ...normalized.settings.adminProfile },
      adminNotificationSettings: { ...EMPTY_SETTINGS.adminNotificationSettings, ...normalized.settings.adminNotificationSettings },
      ownerCompany: { ...EMPTY_SETTINGS.ownerCompany, ...normalized.settings.ownerCompany },
      ownerNotificationSettings: { ...EMPTY_SETTINGS.ownerNotificationSettings, ...normalized.settings.ownerNotificationSettings },
      ownerIntegrations: { ...EMPTY_SETTINGS.ownerIntegrations, ...normalized.settings.ownerIntegrations },
      ownerSecurity: { ...EMPTY_SETTINGS.ownerSecurity, ...normalized.settings.ownerSecurity },
      workerNotificationSettings: normalized.settings.workerNotificationSettings || {},
    });
    setRolePreview(normalized.rolePreview ?? null);
  }

  const [sessionRequests] = useState(() => createSessionRequests<BootstrapPayload, BookingResponse, BootstrapPayload['clients'][number]>(
    () => apiRequest<BootstrapPayload>('/api/auth/session?compact=true&defer_history=true&session_version=2'),
    (before, afterId, role) => {
      const params = new URLSearchParams({ before });
      if (afterId) params.set('after_id', afterId);
      if (role === 'admin' || role === 'worker') {
        return apiRequest<BookingHistoryPage<BookingResponse>>(`/api/auth/session/staff-booking-history?${params}`);
      }
      return apiRequest<BookingHistoryPage<BookingResponse>>(`/api/auth/session/booking-history?${params}`);
    },
    applyBootstrap,
    rows => {
      const older = rows.map(normalizeBooking);
      setBookings(current => mergeBookingHistory(current, older));
      setBookingHistoryFrom(null);
    },
    {
      fetch: afterId => {
        const params = new URLSearchParams({ limit: '500' });
        if (afterId) params.set('after_id', afterId);
        return apiRequest<ClientDirectoryPage<BootstrapPayload['clients'][number]>>(`/api/auth/session/clients?${params}`);
      },
      apply: rows => {
        setClients(rows.map(row => ({ ...row, createdAt: new Date(row.createdAt) })));
        setDeferredClientCount(null);
      },
    },
  ));
  const { refreshBootstrap, loadBookingHistory } = sessionRequests;

  async function startRolePreview(targetRole: Role, actorId?: string) {
    try {
      setAuthLoading(true);
      setError(null);
      const bootstrap = await apiRequest<BootstrapPayload>('/api/auth/role-preview?compact=true&defer_history=true&session_version=2', {
        method: 'POST',
        body: { role: targetRole, actorId: actorId ?? null },
      });
      sessionRequests.start(bootstrap);
    } catch (nextError) {
      handleError(nextError);
      throw nextError;
    } finally {
      setAuthLoading(false);
    }
  }

  async function stopRolePreview() {
    try {
      setAuthLoading(true);
      setError(null);
      const bootstrap = await apiRequest<BootstrapPayload>('/api/auth/role-preview?compact=true&defer_history=true&session_version=2', {
        method: 'POST',
        body: { role: null, actorId: null },
      });
      sessionRequests.start(bootstrap);
    } catch (nextError) {
      handleError(nextError);
      throw nextError;
    } finally {
      setAuthLoading(false);
    }
  }

  function handleError(nextError: unknown) {
    const message = nextError instanceof Error ? nextError.message : 'Не удалось выполнить запрос';
    setError(message);
    throw nextError;
  }

  const restoreSession = useCallback(async () => {
    try {
      await sessionRequests.restore();
    } catch {
      setSession(null);
    } finally {
      setLoading(false);
    }
  }, [sessionRequests]);

  const applyTelegramTheme = useCallback((tg: NonNullable<ReturnType<typeof getTelegramWebApp>>) => {
    // Ручной выбор темы перекрывает Telegram до сброса («Как в Telegram» в профиле).
    if (readThemeOverride() !== null) return;
    setIsDark(tg.colorScheme === 'dark');
    const root = document.documentElement;
    const theme = tg.themeParams as Record<string, string> | undefined;
    if (theme) {
      Object.entries(theme).forEach(([key, value]) => {
        const cssVar = `--tg-${key.replace(/_/g, '-')}`;
        root.style.setProperty(cssVar, value);
      });
    }
  }, []);

  useEffect(() => {
    const tg = getTelegramWebApp();
    let onThemeChange: (() => void) | undefined;
    if (tg) {
      tg.ready?.();
      tg.expand?.();
      applyTelegramTheme(tg);
      onThemeChange = () => applyTelegramTheme(tg);
      tg.onEvent?.('themeChanged', onThemeChange);
    }
    void restoreSession();
    return () => {
      if (tg && onThemeChange) {
        tg.offEvent?.('themeChanged', onThemeChange);
      }
    };
  }, [applyTelegramTheme, restoreSession]);

  const logout = useCallback(async () => {
    sessionRequests.clear();
    try {
      await apiRequest('/api/auth/logout', { method: 'POST' });
    } catch {
      // Очищаем локальные данные даже при отсутствии сети.
    }
    setSession(null);
    setRolePreview(null);
    setClientProfile(EMPTY_CLIENT_PROFILE);
    setStaffProfile(null);
    setClients([]);
    setDeferredClientCount(null);
    setBookings([]);
    setBookingHistoryFrom(null);
    setNotifications([]);
    setStockItems([]);
    setExpenses([]);
    setIncomes([]);
    setPenalties([]);
    setWorkers([]);
    setServices([]);
    setBoxes([]);
    setSchedule([]);
    setSettings(EMPTY_SETTINGS);
    setContent(EMPTY_CONTENT);
    setError(null);
  }, [sessionRequests]);

  async function loginClient(profile: { name: string; car?: string; plate?: string; registered?: boolean }) {
    try {
      setAuthLoading(true);
      setError(null);
      const bootstrap = await apiRequest<BootstrapPayload>('/api/auth/client?compact=true', {
        method: 'POST',
        body: profile,
      });
      sessionRequests.start(bootstrap);
      return bootstrap.session.role;
    } catch (nextError) {
      handleError(nextError);
      throw nextError;
    } finally {
      setAuthLoading(false);
    }
  }

  async function linkStaff(login: string, password: string) {
    try {
      setAuthLoading(true);
      setError(null);
      const bootstrap = await apiRequest<BootstrapPayload>('/api/auth/staff/link?compact=true&defer_history=true&session_version=2', {
        method: 'POST',
        body: { login, password },
      });
      sessionRequests.start(bootstrap);
      return bootstrap.session.role;
    } catch (nextError) {
      handleError(nextError);
      throw nextError;
    } finally {
      setAuthLoading(false);
    }
  }

  async function switchRole(targetRole: Role) {
    try {
      setAuthLoading(true);
      setError(null);
      const bootstrap = await apiRequest<BootstrapPayload>('/api/auth/switch-role?compact=true&defer_history=true&session_version=2', {
        method: 'POST',
        body: { targetRole },
      });
      sessionRequests.start(bootstrap);
      window.location.reload();
    } catch (nextError) {
      handleError(nextError);
      throw nextError;
    } finally {
      setAuthLoading(false);
    }
  }

    async function updateClientProfile(profile: Partial<ClientProfile>) {
      const payload = { ...clientProfile, ...profile };
      const saved = await apiRequest<ClientProfile>('/api/clients/me', { method: 'PATCH', body: payload });
      setClientProfile(saved);
    }

  async function remindAdminAboutInactiveClients() {
      const response = await apiRequest<{ message: string }>('/api/owner/inactive-clients/remind-admin', { method: 'POST' });
      return response.message;
    }

  async function addClient(client: ClientCreateInput) {
    const commit = sessionRequests.beginChange();
    const created = await apiRequest<Omit<RegisteredClient, 'createdAt'> & { createdAt: string }>('/api/clients', { method: 'POST', body: client });
    const normalized = { ...created, createdAt: new Date(created.createdAt) };
    commit();
    setClients((current) => [normalized, ...current.filter(row => row.id !== normalized.id)]);
    return normalized;
  }

  async function updateClientCard(clientId: string, updates: Partial<Pick<RegisteredClient, 'name' | 'phone' | 'car' | 'plate' | 'plateType' | 'notes' | 'debtBalance' | 'adminRating' | 'adminNote' | 'referralSource'> & { vehicles?: Array<{ car: string; plate: string; plateType?: string; isMain?: boolean }> }>) {
    const commit = sessionRequests.beginChange();
    const saved = await apiRequest<Omit<RegisteredClient, 'createdAt'> & { createdAt: string }>(`/api/clients/${clientId}/card`, { method: 'PATCH', body: updates });
    const normalized = { ...saved, createdAt: new Date(saved.createdAt) };
    commit();
    setClients((current) => current.map((client) => (client.id === clientId ? normalized : client)));
  }

  async function setClientArchived(clientId: string, archived: boolean) {
    const commit = sessionRequests.beginChange();
    const saved = await apiRequest<Pick<RegisteredClient, 'archivedAt'>>(`/api/clients/${clientId}/archive`, {
      method: 'PATCH', body: { archived },
    });
    commit();
    setClients(items => items.map(item => item.id === clientId ? { ...item, archivedAt: saved.archivedAt } : item));
  }

  async function deleteClient(clientId: string) {
    const commit = sessionRequests.beginChange();
    await apiRequest<{ message: string }>(`/api/clients/${clientId}`, { method: 'DELETE' });
    commit();
    setClients((current) => current.filter((client) => client.id !== clientId));
  }

  async function listDepositClients() {
    const items = await apiRequest<DepositSummaryItem[]>('/api/owner/deposits');
    return items;
  }

  async function getDepositOverview(clientId: string) {
    const overview = await apiRequest<DepositOverview>(`/api/owner/deposits/${clientId}`);
    return {
      ...overview,
      transactions: overview.transactions.map((txn) => ({ ...txn, createdAt: new Date(txn.createdAt) })),
      closedMonths: overview.closedMonths.map((dm) => ({ ...dm, closedAt: dm.closedAt ? new Date(dm.closedAt) : null })),
    };
  }

  async function updateDepositSubscription(clientId: string, patch: DepositSubscriptionPatch) {
    const commit = sessionRequests.beginChange();
    const overview = await apiRequest<DepositOverview>(`/api/owner/deposits/${clientId}`, { method: 'PATCH', body: { clientId, ...patch } });
    commit();
    setClients(items => items.map(item => item.id === clientId
      ? { ...item, ...patch, depositStartMonth: overview.depositStartMonth }
      : item));
    return {
      ...overview,
      transactions: overview.transactions.map((txn) => ({ ...txn, createdAt: new Date(txn.createdAt) })),
      closedMonths: overview.closedMonths.map((dm) => ({ ...dm, closedAt: dm.closedAt ? new Date(dm.closedAt) : null })),
    };
  }

  function restoreAfterVisit(clientId: string, createdAt: number) {
    // Ответ на повтор ранее проведённой операции не должен отменять более поздний архив.
    setClients(items => items.map(item => item.id === clientId && item.archivedAt && Date.parse(item.archivedAt) <= createdAt
      ? { ...item, archivedAt: null } : item));
  }

  async function depositTopUp(clientId: string, amount: number, note?: string, date?: string) {
    const commit = sessionRequests.beginChange();
    const body = { clientId, amount, note: note ?? '', date: date ?? '' };
    const txn = await submitOnce(`topup:${session?.actorId}`, body, (clientRequestId) => {
      const request = { ...body, clientRequestId };
      return recoverSubmission(
        () => apiRequest<DepositTransactionPayload>(`/api/owner/deposits/${clientId}/topup`, { method: 'POST', body: request }),
        () => apiRequest<DepositTransactionPayload>(`/api/owner/deposits/${clientId}/topup/lookup`, { method: 'POST', body: request }),
      );
    });
    commit();
    restoreAfterVisit(clientId, new Date(txn.createdAt).getTime());
    return { ...txn, createdAt: new Date(txn.createdAt) };
  }

  async function depositAdjust(clientId: string, amount: number, note?: string) {
    const body = { clientId, amount, note: note ?? '' };
    const overview = await submitOnce(`adjust:${session?.actorId}`, body, (clientRequestId) => {
      const request = { ...body, clientRequestId };
      return recoverSubmission(
        () => apiRequest<DepositOverview>(`/api/owner/deposits/${clientId}/adjust`, { method: 'POST', body: request }),
        () => apiRequest<DepositOverview>(`/api/owner/deposits/${clientId}/adjust/lookup`, { method: 'POST', body: request }),
      );
    });
    return {
      ...overview,
      transactions: overview.transactions.map((txn) => ({ ...txn, createdAt: new Date(txn.createdAt) })),
      closedMonths: overview.closedMonths.map((dm) => ({ ...dm, closedAt: dm.closedAt ? new Date(dm.closedAt) : null })),
    };
  }

  async function depositRecordWash(wash: DepositWashInput) {
    const commit = sessionRequests.beginChange();
    const overview = await submitOnce(`wash:${session?.actorId}`, wash, (clientRequestId) => {
      const request = { ...wash, clientRequestId };
      return recoverSubmission(
        () => apiRequest<DepositOverview>(`/api/owner/deposits/${wash.clientId}/washes`, { method: 'POST', body: request }),
        () => apiRequest<DepositOverview>(`/api/owner/deposits/${wash.clientId}/washes/lookup`, { method: 'POST', body: request }),
      );
    });
    commit();
    const lastWashAt = overview.transactions.reduce((latest, txn) => txn.transaction_type === 'wash_deduction'
      ? Math.max(latest, new Date(txn.createdAt).getTime()) : latest, 0);
    restoreAfterVisit(wash.clientId, lastWashAt);
    return {
      ...overview,
      transactions: overview.transactions.map((txn) => ({ ...txn, createdAt: new Date(txn.createdAt) })),
      closedMonths: overview.closedMonths.map((dm) => ({ ...dm, closedAt: dm.closedAt ? new Date(dm.closedAt) : null })),
    };
  }

  async function depositSettleMonth(clientId: string, month: string) {
    const overview = await apiRequest<DepositOverview>(`/api/owner/deposits/${clientId}/settle-month`, { method: 'POST', body: { clientId, month } });
    return {
      ...overview,
      transactions: overview.transactions.map((txn) => ({ ...txn, createdAt: new Date(txn.createdAt) })),
      closedMonths: overview.closedMonths.map((dm) => ({ ...dm, closedAt: dm.closedAt ? new Date(dm.closedAt) : null })),
    };
  }

  /** Приводит тело ответа POST .../telegram к OwnerExportDelivery.
   *
   * 200 — OwnerExportDeliveryPayload как есть.
   * 207 — TelegramBroadcastPayload (доставлено не всем): собираем понятное
   * сообщение, полный отчёт кладём в `partial`.
   */
  function resolveOwnerExportDelivery(raw: OwnerExportDelivery & Partial<TelegramBroadcastPayload>, fileNameFallback: string): OwnerExportDelivery {
    if (typeof raw?.delivered !== 'number' || !Array.isArray(raw?.results)) return raw;
    const failedCount = typeof raw.failed === 'number' ? raw.failed : raw.results.filter((r) => !r.success).length;
    const partial: TelegramBroadcastPayload = {
      results: raw.results,
      delivered: raw.delivered,
      failed: failedCount,
    };
    return {
      message: `Отправлено в Telegram — ${partial.delivered} из ${partial.delivered + failedCount}. Ошибок отправки — ${failedCount}.`,
      fileName: fileNameFallback,
      telegramSent: partial.delivered > 0,
      telegramChatId: null,
      partial,
    };
  }

  async function downloadDepositExport(clientId: string) {
    return apiDownload(`/api/owner/deposits/${clientId}/export.xlsx`, 'deposit.xlsx');
  }

  async function downloadDepositExportAll() {
    return apiDownload('/api/owner/deposits/export-all.xlsx', 'deposits-all.xlsx');
  }

  async function sendDepositExport(clientId: string) {
    return resolveOwnerExportDelivery(await apiRequest<OwnerExportDelivery & Partial<TelegramBroadcastPayload>>(`/api/owner/deposits/${clientId}/export.xlsx/telegram`, { method: 'POST' }), 'deposit.xlsx');
  }

  async function sendDepositExportAll() {
    return resolveOwnerExportDelivery(await apiRequest<OwnerExportDelivery & Partial<TelegramBroadcastPayload>>('/api/owner/deposits/export-all.xlsx/telegram', { method: 'POST' }), 'deposits-all.xlsx');
  }

  async function addBooking(booking: BookingCreateInput) {
    const saved = sessionRequests.beginChange();
    const send = async (clientRequestId: string) => {
      const body = { ...booking, clientRequestId };
      return recoverSubmission(
        () => apiRequest<BookingResponse>('/api/bookings', { method: 'POST', body }),
        () => apiRequest<BookingResponse>('/api/bookings/lookup', { method: 'POST', body }),
      );
    };
    const created = normalizeBooking(await (booking.clientRequestId
      ? send(booking.clientRequestId)
      : submitOnce(`booking:${session?.actorId}`, booking, send)));
    saved();
    setBookings((current) => [created, ...current.filter(row => row.id !== created.id)]);
    if (created.clientId) {
      setClients((current) => {
        const existingClient = current.find((client) => client.id === created.clientId);
        if (existingClient?.archivedAt && Date.parse(existingClient.archivedAt) > created.createdAt.getTime()) return current;
        const nextClient = {
          id: created.clientId,
          archivedAt: null,
          name: created.clientName,
          phone: created.clientPhone,
          car: created.car || '',
          plate: created.plate || '',
          plateType: created.plateType || 'russian',
          vehicles: existingClient?.vehicles || [],
          notes: existingClient?.notes || '',
          debtBalance: existingClient?.debtBalance || 0,
          adminRating: existingClient?.adminRating || 0,
          adminNote: existingClient?.adminNote || '',
          referralSource: created.referralSource || existingClient?.referralSource || '',
          createdAt: existingClient?.createdAt || new Date(),
        };
        if (current.some((client) => client.id === created.clientId)) {
          return current.map((client) => (client.id === created.clientId ? { ...client, ...nextClient } : client));
        }
        return [nextClient, ...current];
      });
    }
    return created;
  }

  async function updateBooking(id: string, updates: BookingUpdateInput, signal?: AbortSignal) {
    const saved = sessionRequests.beginChange();
    const updated = normalizeBooking(await apiRequest<BookingResponse>(`/api/bookings/${id}`, { method: 'PATCH', body: updates, signal }));
    saved();
    setBookings((current) => current.map((booking) => (booking.id === id ? updated : booking)));
    if (updated.clientId) {
      setClients((current) => current.map((client) => (
        client.id === updated.clientId
          ? { ...client, name: updated.clientName, phone: updated.clientPhone, car: updated.car || '', plate: updated.plate || '' }
          : client
      )));
    }
    return updated;
  }

  async function deleteBooking(id: string) {
    const saved = sessionRequests.beginChange();
    await apiRequest<{ message: string }>(`/api/bookings/${id}`, { method: 'DELETE' });
    saved();
    setBookings((current) => current.filter((booking) => booking.id !== id));
  }

  async function addBookingService(bookingId: string, service: Omit<BookingServiceItem, 'serviceId'> & { serviceId: string }) {
    const saved = sessionRequests.beginChange();
    const updated = normalizeBooking(await apiRequest<BookingResponse>(`/api/bookings/${bookingId}/services`, { method: 'POST', body: service }));
    saved();
    setBookings((current) => current.map((booking) => (booking.id === bookingId ? updated : booking)));
    return updated;
  }

  async function addBookingAdditionalService(bookingId: string, service: AddAdditionalServiceInput) {
    const saved = sessionRequests.beginChange();
    const updated = normalizeBooking(await apiRequest<BookingResponse>(`/api/bookings/${bookingId}/additional-services`, { method: 'POST', body: service }));
    saved();
    setBookings((current) => current.map((booking) => (booking.id === bookingId ? updated : booking)));
    return updated;
  }

  async function updateBookingAdditionalService(bookingId: string, additionalServiceId: string, updates: Partial<AddAdditionalServiceInput>) {
    const saved = sessionRequests.beginChange();
    const updated = normalizeBooking(await apiRequest<BookingResponse>(`/api/bookings/${bookingId}/additional-services/${additionalServiceId}`, { method: 'PATCH', body: updates }));
    saved();
    setBookings((current) => current.map((booking) => (booking.id === bookingId ? updated : booking)));
    return updated;
  }

  async function removeBookingAdditionalService(bookingId: string, additionalServiceId: string) {
    const saved = sessionRequests.beginChange();
    const updated = normalizeBooking(await apiRequest<BookingResponse>(`/api/bookings/${bookingId}/additional-services/${additionalServiceId}`, { method: 'DELETE' }));
    saved();
    setBookings((current) => current.map((booking) => (booking.id === bookingId ? updated : booking)));
    return updated;
  }

  async function addNotification(notification: Omit<Notification, 'id' | 'createdAt'>) {
    const created = normalizeBootstrap({
      session: session as SessionInfo,
      clientProfile,
      staffProfile,
      clients: [],
      bookings: [],
      notifications: [await apiRequest<BootstrapPayload['notifications'][number]>('/api/notifications', { method: 'POST', body: notification })],
      stockItems: [],
      stockCategories: [],
      expenses: [],
      penalties: [],
      workers: [],
      services: [],
      boxes: [],
      schedule: [],
      settings,
    }).notifications[0];
    setNotifications((current) => [created, ...current]);
  }

  async function markNotificationRead(id: string) {
    await apiRequest(`/api/notifications/${id}/read`, { method: 'PATCH' });
    setNotifications((current) => current.map((notification) => (notification.id === id ? { ...notification, read: true } : notification)));
  }

  async function markAllNotificationsRead(role: Role) {
    await apiRequest('/api/notifications/read-all', { method: 'POST', body: { role } });
    setNotifications((current) => current.map((notification) => {
      if (role === 'accountant') {
        if (notification.recipientRole !== 'accountant' && notification.recipientRole !== 'admin') return notification;
      } else if (notification.recipientRole !== role) {
        return notification;
      }
      if (role === 'client' && notification.recipientId !== session?.actorId) return notification;
      if (role === 'worker' && notification.recipientId !== session?.actorId) return notification;
      return { ...notification, read: true };
    }));
  }

  async function refreshNotifications(signal?: AbortSignal) {
    const list = await apiRequest<BootstrapPayload['notifications']>('/api/notifications', { signal });
    setNotifications(current => {
      // Пока шёл запрос, пользователь мог отметить сообщения или сменить роль.
      if (current !== notifications) return current;
      return reconcileNotifications(current, list);
    });
  }

  async function sendWorkerBroadcast(message: string, workerIds?: string[]): Promise<WorkerBroadcastResult> {
    const body = workerIds && workerIds.length > 0 ? { message, workerIds } : { message };
    const result = await apiRequest<WorkerBroadcastResult>('/api/broadcasts/workers', { method: 'POST', body });
    await refreshBootstrap();
    return result;
  }

  async function takeNotificationToWork(id: string) {
    const updated = await apiRequest<Notification>('/api/notifications/' + id + '/take-to-work', { method: 'POST' });
    setNotifications((current) => current.map((notification) => (notification.id === id ? { ...updated, createdAt: new Date((updated as unknown as { createdAt: string }).createdAt) } : notification)));
  }

  async function completeNotificationTask(id: string) {
    const updated = await apiRequest<Notification>('/api/notifications/' + id + '/complete', { method: 'POST' });
    setNotifications((current) => current.map((notification) => (notification.id === id ? { ...updated, createdAt: new Date((updated as unknown as { createdAt: string }).createdAt) } : notification)));
  }

  async function addStockItem(item: Omit<StockItem, 'id'>) {
    const created = await submitOnce(`stock:${session?.actorId}`, item, (clientRequestId) => {
      const body = { ...item, clientRequestId };
      return recoverSubmission(
        () => apiRequest<StockItem>('/api/stock-items', { method: 'POST', body }),
        () => apiRequest<StockItem>('/api/stock-items/lookup', { method: 'POST', body }),
      );
    });
    setStockItems((current) => [...current.filter(row => row.id !== created.id), created]);
  }

  async function updateStockItem(id: string, updates: Partial<StockItem>) {
    const updated = await apiRequest<StockItem>(`/api/stock-items/${id}`, { method: 'PATCH', body: updates });
    setStockItems((current) => current.map((item) => (item.id === id ? updated : item)));
  }

  async function writeOffStock(id: string, qty: number) {
    const updated = await apiRequest<StockItem>(`/api/stock-items/${id}/write-off`, { method: 'POST', body: { qty } });
    setStockItems((current) => current.map((item) => (item.id === id ? updated : item)));
  }

  async function deleteStockItem(id: string) {
    await apiRequest<{ message: string }>(`/api/stock-items/${id}`, { method: 'DELETE' });
    setStockItems((current) => current.filter((item) => item.id !== id));
  }

  async function addStockCategory(category: Omit<StockCategory, 'id'>) {
    const created = await apiRequest<StockCategory>('/api/stock-categories', { method: 'POST', body: category });
    setStockCategories((current) => [...current, created]);
  }

  async function updateStockCategory(id: string, updates: Partial<StockCategory>) {
    const updated = await apiRequest<StockCategory>(`/api/stock-categories/${id}`, { method: 'PATCH', body: updates });
    setStockCategories((current) => current.map((cat) => (cat.id === id ? updated : cat)));
    setStockItems((current) => current.map((item) =>
      item.categoryId === id ? { ...item, category: updated.name } : item));
  }

  async function deleteStockCategory(id: string) {
    await apiRequest<{ message: string }>(`/api/stock-categories/${id}`, { method: 'DELETE' });
    const removed = new Set([id]);
    for (const parent of removed) {
      for (const cat of stockCategories) if (cat.parentId === parent) removed.add(cat.id);
    }
    setStockCategories(items => items.filter(cat => !removed.has(cat.id)));
    setStockItems(items => items.map(item =>
      item.categoryId && removed.has(item.categoryId) ? { ...item, categoryId: undefined, category: '' } : item));
  }

  async function addExpense(expense: Omit<Expense, 'id'>) {
    const created = await apiRequest<Expense>('/api/expenses', { method: 'POST', body: expense });
    setExpenses((current) => [created, ...current.filter(row => row.id !== created.id)]);
  }

  async function addIncome(income: { amount: number; source: string; note?: string; date: string; resourceGroup?: string }) {
    const created = await apiRequest<Income>('/api/owner/incomes', { method: 'POST', body: income });
    setIncomes((current) => [created, ...current.filter(row => row.id !== created.id)]);
  }

  async function updateExpense(id: string, patch: { title?: string; amount?: number; category?: string; date?: string; note?: string | null; resourceGroup?: string }) {
    const updated = await apiRequest<Expense>(`/api/expenses/${id}`, { method: 'PATCH', body: patch });
    setExpenses((current) => current.map((e) => (e.id === id ? updated : e)));
  }

  async function updateIncome(id: string, patch: { amount?: number; source?: string; note?: string | null; date?: string; resourceGroup?: string }) {
    const updated = await apiRequest<Income>(`/api/owner/incomes/${id}`, { method: 'PATCH', body: patch });
    setIncomes((current) => current.map((i) => (i.id === id ? updated : i)));
  }

  async function addPenalty(penalty: Omit<Penalty, 'id' | 'createdAt' | 'activeUntil' | 'revokedAt' | 'workerName' | 'ownerId'>) {
    await apiRequest<BootstrapPayload['penalties'][number]>('/api/penalties', { method: 'POST', body: penalty });
    await refreshBootstrap();
  }

  async function revokePenalty(penaltyId: string) {
    await apiRequest<BootstrapPayload['penalties'][number]>(`/api/penalties/${penaltyId}/revoke`, { method: 'POST' });
    await refreshBootstrap();
  }

  async function revokeAllPenalties(workerId: string) {
    await apiRequest(`/api/workers/${workerId}/penalties/revoke-all`, { method: 'POST' });
    await refreshBootstrap();
  }

  async function createTelegramLinkCode() {
    const created = await apiRequest<{ code: string; expiresAt: string; linked: boolean }>('/api/telegram/link-code', { method: 'POST' });
    return { ...created, expiresAt: new Date(created.expiresAt) };
  }

  async function downloadOwnerExport(kind: OwnerExportKind, params?: OwnerExportParams) {
    const fallback = kind === 'pdf' ? 'owner-report.pdf' : kind === 'piggy-bank' ? 'piggy-bank-report.xlsx' : 'owner-report.xlsx';
    let path = `/api/owner/exports/${kind}`;
    if (params) {
      const qs = new URLSearchParams();
      if (params.segment) qs.set('segment', params.segment);
      if (params.date_from) qs.set('date_from', params.date_from);
      if (params.date_to) qs.set('date_to', params.date_to);
      if (params.resource_group) qs.set('resource_group', params.resource_group);
      const qstr = qs.toString();
      if (qstr) path += '?' + qstr;
    }
    return apiDownload(path, fallback);
  }

  async function sendOwnerExportToTelegram(kind: OwnerExportKind, params?: OwnerExportParams) {
    const fallback = kind === 'pdf' ? 'owner-report.pdf' : kind === 'piggy-bank' ? 'piggy-bank-report.xlsx' : 'owner-report.xlsx';
    let path = `/api/owner/exports/${kind}/telegram`;
    if (params) {
      const qs = new URLSearchParams();
      if (params.segment) qs.set('segment', params.segment);
      if (params.date_from) qs.set('date_from', params.date_from);
      if (params.date_to) qs.set('date_to', params.date_to);
      if (params.resource_group) qs.set('resource_group', params.resource_group);
      const qstr = qs.toString();
      if (qstr) path += '?' + qstr;
    }
    return resolveOwnerExportDelivery(await apiRequest<OwnerExportDelivery & Partial<TelegramBroadcastPayload>>(path, { method: 'POST' }), fallback);
  }

  async function sendOwnerSummaryReport(period: OwnerReportPeriod, segment: OwnerReportSegment) {
    const response = await apiRequest<{ message?: string } & Partial<TelegramBroadcastPayload>>(`/api/owner/reports/${period}/${segment}/telegram`, { method: 'POST' });
    if (response.message) return response.message;
    // HTTP 207: отчёт доставлен не всем (тело — TelegramBroadcastPayload).
    if (typeof response.delivered === 'number' && Array.isArray(response.results)) {
      const failedCount = typeof response.failed === 'number' ? response.failed : response.results.filter((r) => !r.success).length;
      return `Отчётов отправлено в Telegram — ${response.delivered} из ${response.delivered + failedCount}. Ошибок отправки — ${failedCount}.`;
    }
    return 'Не удалось получить статус отправки отчёта.';
  }

  async function dispatchOwnerReminders(options: { targetDate?: string; force?: boolean } = {}) {
    return apiRequest<OwnerReminderDispatchResult>('/api/owner/reminders/dispatch', {
      method: 'POST',
      body: {
        targetDate: options.targetDate,
        force: options.force ?? true,
      },
    });
  }

  async function saveServices(nextServices: Service[]) {
    await apiRequest<Service[]>('/api/settings/services', { method: 'PUT', body: nextServices });
    await refreshBootstrap();
  }

  async function saveBoxes(nextBoxes: Box[]) {
    setBoxes(await apiRequest<Box[]>('/api/settings/boxes', { method: 'PUT', body: nextBoxes }));
  }

  async function saveSchedule(nextSchedule: ScheduleDay[]) {
    setSchedule(await apiRequest<ScheduleDay[]>('/api/settings/schedule', { method: 'PUT', body: nextSchedule }));
  }

  async function saveAdminProfile(profile: AdminProfile) {
    const saved = await apiRequest<AdminProfile>('/api/settings/admin/profile', { method: 'PUT', body: profile });
    setSettings((current) => ({ ...current, adminProfile: saved }));
  }

  async function saveAdminNotificationSettings(nextSettings: AdminNotificationSettings) {
    const saved = await apiRequest<AdminNotificationSettings>('/api/settings/admin/notifications', { method: 'PUT', body: nextSettings });
    setSettings((current) => ({ ...current, adminNotificationSettings: saved }));
  }

  async function saveWorkerProfile(workerId: string, profile: WorkerProfile) {
    const saved = await apiRequest<Worker>(`/api/settings/workers/${workerId}/profile`, { method: 'PUT', body: profile });
    const normalized = normalizeWorker(saved);
    setWorkers((current) => current.map((worker) => (worker.id === workerId ? normalized : worker)));
    if (staffProfile?.id === workerId) {
      setStaffProfile(normalized);
    }
  }

  async function saveWorkerNotificationSettings(workerId: string, nextSettings: WorkerNotificationSettings) {
    const saved = await apiRequest<WorkerNotificationSettings>(`/api/settings/workers/${workerId}/notifications`, { method: 'PUT', body: nextSettings });
    setSettings((current) => ({
      ...current,
      workerNotificationSettings: { ...current.workerNotificationSettings, [workerId]: saved },
    }));
  }

  async function saveOwnerCompany(company: OwnerCompany) {
    const saved = await apiRequest<OwnerCompany>('/api/settings/owner/company', { method: 'PUT', body: company });
    setSettings((current) => ({ ...current, ownerCompany: saved }));
  }

  async function saveOwnerNotificationSettings(nextSettings: OwnerNotificationSettings) {
    const saved = await apiRequest<OwnerNotificationSettings>('/api/settings/owner/notifications', { method: 'PUT', body: nextSettings });
    setSettings((current) => ({ ...current, ownerNotificationSettings: saved }));
  }

  async function saveOwnerIntegrations(nextSettings: OwnerIntegrations) {
    const saved = await apiRequest<OwnerIntegrations>('/api/settings/owner/integrations', { method: 'PUT', body: nextSettings });
    setSettings((current) => ({ ...current, ownerIntegrations: saved }));
  }

  async function saveOwnerSecurity(nextSettings: OwnerSecurity) {
    const saved = await apiRequest<OwnerSecurity>('/api/settings/owner/security', { method: 'PUT', body: nextSettings });
    setSettings((current) => ({ ...current, ownerSecurity: saved }));
  }

  async function saveWorkerSettings(nextSettings: EmployeeSetting[]) {
    const saved = await apiRequest<Worker[]>('/api/workers/settings', { method: 'PUT', body: nextSettings });
    setWorkers(saved.map((worker) => normalizeWorker(worker)));
  }

  async function saveAdminWorkerPayroll(nextSettings: AdminPayrollSetting[], period?: { period: string; dateFrom?: string; dateTo?: string }) {
    // После изменения workers открытый экран сам перечитает сводку за выбранный период.
    const params = new URLSearchParams({ period: period?.period || 'all', include_payroll: 'false' });
    if ((period?.period || 'all') === 'custom') {
      if (period?.dateFrom) params.set('date_from', period.dateFrom);
      if (period?.dateTo) params.set('date_to', period.dateTo);
    }
    const saved = await apiRequest<Worker[]>(`/api/admin/workers/payroll?${params.toString()}`, { method: 'PUT', body: nextSettings });
    const normalized = saved.map((worker) => normalizeWorker(worker));
    setWorkers((current) => current.map((worker) => {
      const nextWorker = normalized.find((item) => item.id === worker.id);
      return nextWorker ?? worker;
    }));
  }

  async function setOwnerMasterRole(ownerId: string, worksAsMaster: boolean) {
    const saved = await apiRequest<Worker>(`/api/owner/owners/${ownerId}/master-role`, { method: 'PATCH', body: { worksAsMaster } });
    const normalized = normalizeWorker(saved);
    setWorkers((current) => {
      const exists = current.some((worker) => worker.id === normalized.id);
      if (exists) return current.map((worker) => (worker.id === normalized.id ? normalized : worker));
      return [...current, normalized];
    });
    return normalized;
  }

  async function saveContent(nextContent: ContentData) {
    const saved = await apiRequest<ContentData>('/api/content', { method: 'PUT', body: nextContent });
    setContent(saved);
  }

  async function createPayrollEntry(entry: PayrollEntryCreateInput) {
    await apiRequest<Worker>('/api/payroll/entries', { method: 'POST', body: entry });
    await refreshBootstrap();
  }

  async function submitConsent() {
    await apiRequest<{ consented: boolean; consentedAt: string }>('/api/auth/consent', { method: 'POST' });
  }

  async function submitShiftChecklist(payload: { phase: 'start' | 'end'; note?: string; items: Array<{ stockItemId: string; actualQty: number }> }) {
    const entry = await apiRequest<Omit<ShiftChecklist, 'createdAt'> & { createdAt: string }>('/api/shift-checklists', {
      method: 'POST',
      body: payload,
    });
    return { ...entry, createdAt: new Date(entry.createdAt) };
  }

  async function submitAdminShiftInspection(payload: {
    floorPhotoUrl: string;
    clothsReady: boolean;
    supplies: Array<{ stockItemId: string; checked: boolean }>;
    masters: Array<{ workerId: string; checked: boolean }>;
    note?: string;
  }) {
    const entry = await apiRequest<Omit<AdminShiftInspection, 'createdAt' | 'reviewedAt'> & { createdAt: string; reviewedAt?: string | null }>('/api/admin/shift-inspections', {
      method: 'POST',
      body: payload,
    });
    return {
      ...entry,
      createdAt: new Date(entry.createdAt),
      reviewedAt: entry.reviewedAt ? new Date(entry.reviewedAt) : null,
    };
  }

  async function openShiftForMasters(payload: { masterIds: string[]; note?: string }) {
    const entry = await apiRequest<Omit<AdminShiftInspection, 'createdAt' | 'reviewedAt'> & { createdAt: string; reviewedAt?: string | null }>('/api/owner/shift-openings', {
      method: 'POST',
      body: payload,
    });
    return {
      ...entry,
      createdAt: new Date(entry.createdAt),
      reviewedAt: entry.reviewedAt ? new Date(entry.reviewedAt) : null,
    };
  }

  async function hireWorker(worker: WorkerCreateInput) {
    const created = await apiRequest<Worker>('/api/workers', { method: 'POST', body: worker });
    const normalized = normalizeWorker(created);
    setWorkers((current) => [...current, normalized].sort((left, right) => {
      if (left.role !== right.role) {
        return left.role.localeCompare(right.role);
      }
      return left.name.localeCompare(right.name, 'ru');
    }));
    return normalized;
  }

  async function fireWorker(workerId: string) {
    await apiRequest(`/api/workers/${workerId}`, { method: 'DELETE' });
    await refreshBootstrap();
  }

  async function resetWorkerPassword(workerId: string, newPassword: string) {
    await apiRequest(`/api/workers/${workerId}/reset-password`, {
      method: 'POST',
      body: { newPassword },
    });
  }

  async function changePassword(currentPassword: string, newPassword: string) {
    await apiRequest('/api/auth/change-password', {
      method: 'POST',
      body: { currentPassword, newPassword },
    });
  }

  async function requestOwnerDatabaseReset(password: string) {
    const response = await apiRequest<{
      requestId: string;
      creatorCodeExpiresAt: string;
      confirmationPhrase: string;
      preview: OwnerDatabaseResetPreview;
      warnings: string[];
      message: string;
    }>('/api/owner/database-reset/start', {
      method: 'POST',
      body: { password },
    });
    return {
      ...response,
      creatorCodeExpiresAt: new Date(response.creatorCodeExpiresAt),
    };
  }

  async function approveOwnerDatabaseReset(requestId: string, creatorCode: string, confirmationPhrase: string) {
    const response = await apiRequest<{
      requestId: string;
      finalizeAfter: string;
      preview: OwnerDatabaseResetPreview;
      warnings: string[];
      message: string;
    }>('/api/owner/database-reset/approve', {
      method: 'POST',
      body: { requestId, creatorCode, confirmationPhrase },
    });
    return {
      ...response,
      finalizeAfter: new Date(response.finalizeAfter),
    };
  }

  async function executeOwnerDatabaseReset(requestId: string) {
    const response = await apiRequest<OwnerDatabaseResetResult>('/api/owner/database-reset/execute', {
      method: 'POST',
      body: { requestId },
    });
    await refreshBootstrap();
    return response;
  }

  function getTimeSlotsForDate(date: string, options?: { durationMinutes?: number; boxName?: string; resourceGroup?: string }) {
    const parsedDate = parseFlexibleDate(date);
    if (!parsedDate) return [];
    const day = schedule.find((entry) => entry.dayIndex === getScheduleDayIndex(parsedDate));
    if (!day || !day.active) return [];

    const openMinutes = timeToMinutes(day.open);
    const closeMinutes = timeToMinutes(day.close);
    if (openMinutes === null || closeMinutes === null) return [];

    const durationMinutes = Math.max(1, options?.durationMinutes ?? 30);
    const scheduleSlots = buildTimeSlots(openMinutes, closeMinutes);
    const candidateBoxes = options?.boxName
      ? [options.boxName]
      : boxes
        .filter((box) => box.active && (!options?.resourceGroup || box.resourceGroup === options.resourceGroup))
        .map((box) => box.name);
    const boxNames = candidateBoxes.length > 0 ? candidateBoxes : ['Бокс 1'];
    return scheduleSlots.filter((slot) => {
      const slotStart = timeToMinutes(slot);
      if (slotStart === null) return false;
      const slotEnd = slotStart + durationMinutes;
      if (slotStart < openMinutes || slotEnd > closeMinutes || isPastTimeSlot(date, slot)) {
        return false;
      }
      return boxNames.some((boxName) => !bookings.some((booking) => {
        if (booking.date !== date || booking.box !== boxName) return false;
        if (!ACTIVE_BOOKING_STATUSES.includes(booking.status)) return false;
        const bookingStart = timeToMinutes(booking.time);
        if (bookingStart === null) return false;
        return timeRangesOverlap(slotStart, slotEnd, bookingStart, bookingStart + booking.duration);
      }));
    });
  }

  async function getBookingAvailabilityForDate(date: string, options?: AvailabilityOptions) {
    const durationMinutes = Math.max(1, options?.durationMinutes ?? 30);
    try {
      const params = new URLSearchParams({
        date,
        duration: String(durationMinutes),
      });
      if (options?.serviceId) {
        params.set('serviceId', options.serviceId);
      }
      if (options?.resourceGroup) {
        params.set('resourceGroup', options.resourceGroup);
      }
      const response = await apiRequest<{ date: string; duration: number; slots: BookingSlotAvailability[] }>(
        `/api/bookings/availability?${params.toString()}`,
        { signal: options?.signal },
      );
      return response.slots;
    } catch (error) {
      if (options?.signal?.aborted) return [];
      throw error;
    }
  }

  return (
    <AppContext.Provider value={{
      loading,
      authLoading,
      error,
      session,
      isDark,
      toggleTheme: () => setIsDark((current) => {
        const next = !current;
        writeThemeOverride(next ? 'dark' : 'light');
        return next;
      }),
      resetThemeToAuto: () => {
        writeThemeOverride(null);
        const tg = getTelegramWebApp();
        if (tg) applyTelegramTheme(tg);
        else setIsDark(false);
      },
      logout,
      clientProfile,
      staffProfile,
      clients,
      clientCount: deferredClientCount ?? clients.length,
      clientsDeferred: deferredClientCount !== null,
      loadClientDirectory: sessionRequests.loadClientDirectory,
      bookings,
      notifications,
      stockItems,
      stockCategories,
      expenses,
      incomes,
      penalties,      workers,
      services,
      boxes,
      schedule,
      settings,
      content,
      rolePreview,
      upcomingDates,
      todayLabel,
      tomorrowLabel,
      getTimeSlotsForDate,
      getBookingAvailabilityForDate,
      loginClient,
      linkStaff,
      switchRole,
      startRolePreview,
      stopRolePreview,
      updateClientProfile,
      addClient,
      updateClientCard,
      setClientArchived,
      deleteClient,
      addBooking,
      updateBooking,
      deleteBooking,
      addBookingService,
      addBookingAdditionalService,
      updateBookingAdditionalService,
      removeBookingAdditionalService,
      addNotification,
      markNotificationRead,
      markAllNotificationsRead,
      refreshNotifications,
      sendWorkerBroadcast,
      takeNotificationToWork,
      completeNotificationTask,
      addStockItem,
      updateStockItem,
      writeOffStock,
      deleteStockItem,
      getWriteOffHistory,
      addStockCategory,
      updateStockCategory,
      deleteStockCategory,
      addExpense,
      addIncome,
      updateExpense,
      updateIncome,
      addPenalty,
      revokePenalty,
      revokeAllPenalties,
      createTelegramLinkCode,
      downloadOwnerExport,
      sendOwnerExportToTelegram,
      sendOwnerSummaryReport,
        dispatchOwnerReminders,
        remindAdminAboutInactiveClients,
        saveServices,
      saveBoxes,
      saveSchedule,
      saveAdminProfile,
      saveAdminNotificationSettings,
      saveWorkerProfile,
      saveWorkerNotificationSettings,
      saveOwnerCompany,
      saveOwnerNotificationSettings,
      saveOwnerIntegrations,
      saveOwnerSecurity,
      saveWorkerSettings,
      saveAdminWorkerPayroll,
      setOwnerMasterRole,
      saveContent,
      createPayrollEntry,
      listShiftChecklists,
      submitShiftChecklist,
      listAdminShiftInspections,
      submitAdminShiftInspection,
      openShiftForMasters,
      hireWorker,
      fireWorker,
      resetWorkerPassword,
      changePassword,
      requestOwnerDatabaseReset,
      approveOwnerDatabaseReset,
      executeOwnerDatabaseReset,
      refreshBootstrap,
      bookingHistoryFrom,
      loadBookingHistory,
      checkConsent,
      submitConsent,
      listDepositClients,
      getDepositOverview,
      updateDepositSubscription,
      depositTopUp,
      depositAdjust,
      depositRecordWash,
      depositSettleMonth,
      downloadDepositExport,
      downloadDepositExportAll,
      sendDepositExport,
      sendDepositExportAll,
    }}>
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used within AppProvider');
  return ctx;
}

export function getWorkerNotificationSettings(settings: SettingsBundle, workerId: string) {
  return settings.workerNotificationSettings[workerId] || EMPTY_WORKER_NOTIFICATIONS;
}
