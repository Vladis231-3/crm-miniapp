import { useEffect, useState, useCallback, useMemo, useRef } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import {
  ArrowLeft,
  Bell, Sun, Moon, CalendarDays, LayoutGrid, User
} from 'lucide-react';
import { useApp, Booking, BookingSlotAvailability, Service } from '../../context/AppContext';
import { formatDate, getScheduleDayIndex, parseFlexibleDate } from '../../utils/date';
import { useTelegramMainButton } from '../../hooks/useTelegramMainButton';
import { useTelegramBackButton } from '../../hooks/useTelegramBackButton';
import { ProfileScreen } from './screens/ProfileScreen';
import { BookingsScreen } from './screens/BookingsScreen';
import { CatalogScreen } from './screens/CatalogScreen';
import { DetailScreen } from './screens/DetailScreen';
import { SlotsScreen } from './screens/SlotsScreen';
import { ConfirmSuccessScreen } from './screens/ConfirmSuccessScreen';
import { Button, Dialog, Money, Sheet, SummaryRows, Toaster } from '../atmosfera';

const NOOP = () => {};

const UPCOMING_STATUSES = new Set<Booking['status']>(['new', 'confirmed', 'scheduled', 'in_progress', 'admin_review']);
type Page = 'catalog' | 'detail' | 'slots' | 'confirm' | 'bookings' | 'profile';

function isBoxRentalService(service: Service | null | undefined) {
  return service?.category === 'Аренда бокса';
}

function isDetailingService(service: Service | null | undefined) {
  return service?.category === 'Детейлинг';
}

function serviceResourceGroup(service: Service | null | undefined) {
  return service?.resourceGroup || 'wash';
}

function bookingBoxesForService(service: Service | null | undefined, boxes: Array<{ name: string; resourceGroup: string; active: boolean }>) {
  return serviceResourceGroup(service) === 'detailing'
    ? boxes.filter((box) => box.active && box.resourceGroup === 'detailing')
    : boxes.filter((box) => box.active && box.resourceGroup === 'wash');
}


export function ClientApp() {
  const {
    isDark,
    toggleTheme,
    bookings,
    deleteBooking,
    notifications,
    markAllNotificationsRead,
    clientProfile,
    boxes,
    addBooking,
    upcomingDates,
    schedule,
    getBookingAvailabilityForDate,
    session,
  } = useApp();
  const [page, setPage] = useState<Page>('catalog');
  const [selectedService, setSelectedService] = useState<Service | null>(null);
  const submitting = useRef(false);
  const [saving, setSaving] = useState(false);
  const [bookingError, setBookingError] = useState('');
  const [slotError, setSlotError] = useState('');
  const [retrySlots, setRetrySlots] = useState(0);
  const [selectedSlot, setSelectedSlot] = useState<string | null>(null);
  const [selectedDate, setSelectedDate] = useState(upcomingDates[0] || '');
  const [confirmedBooking, setConfirmedBooking] = useState<Booking | null>(null);
  const [showCancelConfirm, setShowCancelConfirm] = useState<string | null>(null);
  const [showSlotModal, setShowSlotModal] = useState(false);
  const [slotAvailability, setSlotAvailability] = useState<BookingSlotAvailability[]>([]);
  const [slotsLoading, setSlotsLoading] = useState(false);
  const [boxRentalHours, setBoxRentalHours] = useState(1);
  const [selectedBookingVehicleIndex, setSelectedBookingVehicleIndex] = useState(0);
  const [detailingNote, setDetailingNote] = useState('');
  const today = new Date().setHours(0, 0, 0, 0);
  const todayStart = useMemo(() => new Date(today), [today]);

  useEffect(() => {
    if (!selectedDate && upcomingDates[0]) {
      setSelectedDate(upcomingDates[0]);
    }
  }, [selectedDate, upcomingDates]);

  useEffect(() => {
    if (!selectedDate) return;
    const parsedSelectedDate = parseFlexibleDate(selectedDate);
    if (parsedSelectedDate && parsedSelectedDate >= todayStart) return;
    const nextAvailableDate = upcomingDates.find((dateValue) => {
      const parsedDate = parseFlexibleDate(dateValue);
      return parsedDate !== null && parsedDate >= todayStart;
    });
    if (nextAvailableDate && nextAvailableDate !== selectedDate) {
      setSelectedDate(nextAvailableDate);
      setSelectedSlot(null);
    }
  }, [selectedDate, upcomingDates, todayStart]);

  useEffect(() => {
    setSelectedSlot(null);
  }, [selectedDate, selectedService?.id, boxRentalHours]);

  // AppContext пересоздаёт функцию при каждом рендере, в том числе при смене темы.
  // Актуальные слоты и тарифы запрашиваем только при изменении параметров записи.
  const availabilityRef = useRef(getBookingAvailabilityForDate);
  const slotsOpen = useRef(false);
  useEffect(() => {
    availabilityRef.current = getBookingAvailabilityForDate;
  }, [getBookingAvailabilityForDate]);

  useEffect(() => {
    if (!selectedService || !selectedDate || page !== 'slots') {
      slotsOpen.current = false;
      setSlotAvailability([]);
      setSlotsLoading(false);
      return;
    }
    const parsedSelectedDate = parseFlexibleDate(selectedDate);
    if (parsedSelectedDate && parsedSelectedDate < todayStart) {
      setSlotAvailability([]);
      setSlotsLoading(false);
      return;
    }

    const controller = new AbortController();
    const { signal } = controller;
    setSlotError('');
    setSlotsLoading(true);
    setSlotAvailability([]);
    const loadAvailability = async () => {
      try {
        const durationMinutes = isBoxRentalService(selectedService)
          ? boxRentalHours * 60
          : selectedService.duration;
        const nextSlots = await availabilityRef.current(selectedDate, {
          signal,
          durationMinutes,
          serviceId: selectedService.id,
          resourceGroup: serviceResourceGroup(selectedService),
        });
        if (!signal.aborted) {
          setSlotAvailability(nextSlots);
        }
      } catch (error) {
        if (!signal.aborted) {
          setSlotError(error instanceof Error ? error.message : 'Сервер недоступен');
        }
      } finally {
        if (!signal.aborted) {
          setSlotsLoading(false);
        }
      }
    };

    // При входе сразу запрашиваем слоты. Серия быстрых кликов по датам
    // или длительности аренды требует только последнего расчёта.
    let timer: number | undefined;
    if (slotsOpen.current) timer = window.setTimeout(loadAvailability, 150);
    else void loadAvailability();
    slotsOpen.current = true;
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [boxRentalHours, page, selectedDate, selectedService, retrySlots, todayStart]);

  useEffect(() => {
    // Сброс выбора авто для флоу записи при обновлении профиля
    // (синхронизация самой формы профиля переехала в screens/ProfileScreen.tsx)
    setSelectedBookingVehicleIndex(0);
  }, [clientProfile]);

  useEffect(() => {
    setBoxRentalHours(1);
    setDetailingNote('');
  }, [selectedService?.id]);

  const { clientBookings, upcomingCount, completedBookings, totalSpent } = useMemo(() => {
    const clientBookings = bookings.filter(booking => booking.clientId === session?.actorId);
    const completedBookings = clientBookings.filter(booking => booking.status === 'completed');
    return {
      clientBookings,
      upcomingCount: clientBookings.filter(booking => UPCOMING_STATUSES.has(booking.status)).length,
      completedBookings,
      totalSpent: completedBookings.reduce((sum, booking) => sum + booking.price, 0),
    };
  }, [bookings, session?.actorId]);
  const unreadCount = useMemo(() => notifications.filter(notification =>
    notification.recipientRole === 'client' && notification.recipientId === session?.actorId && !notification.read
  ).length, [notifications, session?.actorId]);
  const compatibleBoxes = bookingBoxesForService(selectedService, boxes);
  const defaultBoxName = compatibleBoxes[0]?.name || 'Детейлинг';

  const selectedServiceIsBoxRental = isBoxRentalService(selectedService);
  const selectedServiceIsDetailing = isDetailingService(selectedService);
  const selectedDuration = selectedService
    ? selectedServiceIsBoxRental
      ? boxRentalHours * 60
      : selectedService.duration
    : 0;
  const selectedPrice = selectedService
    ? selectedServiceIsBoxRental
      ? selectedService.price * boxRentalHours
      : selectedService.price
    : 0;
  const selectedDayDate = parseFlexibleDate(selectedDate);
  const selectedDaySchedule = selectedDayDate
    ? schedule.find((entry) => entry.dayIndex === getScheduleDayIndex(selectedDayDate)) || null
    : null;
  const selectedDayWorkingHours = selectedDaySchedule
    ? selectedDaySchedule.active
      ? `${selectedDaySchedule.open}-${selectedDaySchedule.close}`
      : 'Выходной'
    : 'Не настроено';

  const bookingVehicles = clientProfile.vehicles?.length
    ? clientProfile.vehicles.filter((vehicle) => vehicle.car || vehicle.plate)
    : (clientProfile.car || clientProfile.plate ? [{ car: clientProfile.car || '', plate: clientProfile.plate || '' }] : []);
  const selectedBookingVehicle = bookingVehicles[selectedBookingVehicleIndex] || bookingVehicles[0] || { car: clientProfile.car || '', plate: clientProfile.plate || '' };

  const glass = isDark
    ? 'bg-white/5 backdrop-blur-md border border-white/10'
    : 'bg-white/70 backdrop-blur-md border border-white/50 shadow-sm';

  const bg = isDark ? 'bg-[#131316]' : 'bg-[#F7F7F8]';
  const text = isDark ? 'text-[#E4E4E7]' : 'text-[#131316]';
  const sub = isDark ? 'text-[#A1A1AA]' : 'text-[#71717A]';
  const primary = isDark ? '#6E76F2' : '#4F46E5';
  const selectedRentalSlot = selectedServiceIsBoxRental
    ? slotAvailability.find(slot => slot.time === selectedSlot && slot.available)
    : undefined;
  const quotedPrice = selectedRentalSlot?.rentalPrice ?? selectedPrice;
  const slotCards = useMemo(() => slotAvailability.filter(slot => slot.available || slot.occupiedBoxes > 0), [slotAvailability]);
  const availableSlotCards = slotCards.filter(slot => slot.available).length;

  const handleConfirmBooking = async () => {
    if (!selectedService || !session) return;
    if (!selectedSlot || submitting.current) return;
    if (!selectedDayDate || selectedDayDate < todayStart) {
      const nextAvailableDate = upcomingDates.find((dateValue) => {
        const parsedDate = parseFlexibleDate(dateValue);
        return parsedDate !== null && parsedDate >= todayStart;
      });
      setShowSlotModal(false);
      setSelectedDate(nextAvailableDate || formatDate(todayStart));
      setSelectedSlot(null);
      return;
    }
    const primaryVehicle = selectedBookingVehicle;
    submitting.current = true;
    setSaving(true);
    setBookingError('');
    try {
      const booking = await addBooking({
        clientId: session.actorId,
        clientName: clientProfile.name,
        clientPhone: clientProfile.phone,
        service: selectedService.name,
        serviceId: selectedService.id,
        date: selectedDate,
        time: selectedSlot || '',
        duration: selectedDuration,
        price: quotedPrice,
        status: 'admin_review',
        workers: [],
        box: selectedRentalSlot?.rentalBox || defaultBoxName,
        paymentType: 'cash',
        paymentSettled: false,
        isOutsource: false,
        outsourceAmount: 0,
        car: primaryVehicle.car,
        plate: primaryVehicle.plate,
        plateType: (primaryVehicle as any).plateType || 'russian',
        notes: detailingNote.trim() || undefined,
      });
      setConfirmedBooking(booking);
      setShowSlotModal(false);
      setPage('confirm');
    } catch (error) {
      setBookingError(error instanceof Error ? error.message : 'Не удалось создать запись');
    } finally {
      submitting.current = false;
      setSaving(false);
    }
  };

  const handleCancelBooking = useCallback(async () => {
    if (!showCancelConfirm || submitting.current) return;
    submitting.current = true;
    setSaving(true);
    setBookingError('');
    try {
      await deleteBooking(showCancelConfirm);
      setShowCancelConfirm(null);
    } catch (error) {
      setBookingError(error instanceof Error ? error.message : 'Не удалось отменить запись');
    } finally {
      submitting.current = false;
      setSaving(false);
    }
  }, [showCancelConfirm, deleteBooking]);

  const mainBtnState = (() => {
    if (showSlotModal && selectedSlot) {
      return { text: 'Подтвердить запись', onClick: handleConfirmBooking, enabled: true };
    }
    if (showCancelConfirm) {
      return { text: 'Отменить запись', onClick: handleCancelBooking, enabled: true };
    }
    return null;
  })();

  useTelegramMainButton(
    mainBtnState?.text || '',
    mainBtnState?.onClick || NOOP,
    mainBtnState !== null && !saving,
    mainBtnState !== null,
  );

  const navRef = useRef({ page, showCancelConfirm, showSlotModal });
  navRef.current = { page, showCancelConfirm, showSlotModal };

  const handleBack = useCallback(() => {
    const { page: p, showCancelConfirm: scc, showSlotModal: ssm } = navRef.current;
    if (submitting.current) return;
    if (scc) { setShowCancelConfirm(null); return; }
    if (ssm) { setShowSlotModal(false); return; }
    if (p === 'detail') setPage('catalog');
    else if (p === 'slots') setPage('detail');
    else if (p === 'confirm') setPage('slots');
    else if (p === 'bookings') setPage('catalog');
    else if (p === 'profile') setPage('catalog');
  }, []);

  useTelegramBackButton(
    handleBack,
    page !== 'catalog' || showSlotModal || showCancelConfirm !== null,
  );

  return (
    <div className={`${isDark ? 'dark' : ''} atmosfera-shell ${bg} ${text} min-h-screen flex flex-col relative`}>
      {/* Header */}
      <div className={`work-header ${glass} flex items-center justify-between`}>
        <div className="flex items-center gap-2">
          {(page === 'detail' || page === 'slots' || page === 'confirm' || page === 'bookings') && (
            <button
              onClick={() => {
                if (page === 'detail') setPage('catalog');
                else if (page === 'slots') setPage('detail');
                else if (page === 'confirm') setPage('slots');
                else if (page === 'bookings') setPage('catalog');
              }}
              className={`p-2 rounded-xl ${glass} mr-1`}
            >
              <ArrowLeft size={18} strokeWidth={1.75} />
            </button>
          )}
          <div className="w-8 h-8 rounded-full flex items-center justify-center text-white text-xs font-bold" style={{ background: primary }}>
            {clientProfile.name ? clientProfile.name.charAt(0).toUpperCase() : 'A'}
          </div>
          <div className="min-w-0">
            <span className="text-base font-bold tracking-tight leading-tight block truncate">{clientProfile.name || 'ATMOSFERA'}</span>
            {clientProfile.car && page === 'catalog' && (
              <div className={`text-[11px] ${sub}`}>{clientProfile.car} · {clientProfile.plate}</div>
            )}
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => {
              markAllNotificationsRead('client');
              setPage('bookings');
            }}
            className={`p-2 rounded-xl ${glass} relative`}
          >
            <Bell size={18} strokeWidth={1.75} />
            {unreadCount > 0 && (
              <span className="absolute -top-1 -right-1 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center">{unreadCount}</span>
            )}
          </button>
          <button onClick={toggleTheme} className={`p-2 rounded-xl ${glass}`}>
            {isDark ? <Sun size={18} strokeWidth={1.75} /> : <Moon size={18} strokeWidth={1.75} />}
          </button>
        </div>
      </div>

      {/* Bottom Nav */}
      <div className="role-nav"><div className="role-nav__scroll">
        <button
          onClick={() => setPage('catalog')}
          className={`flex-1 py-3 flex flex-col items-center gap-1 transition-all`}
        >
          <LayoutGrid size={20} strokeWidth={1.75} style={{ color: page === 'catalog' ? primary : undefined }} className={page !== 'catalog' ? sub : ''} />
          <span className="text-xs" style={{ color: page === 'catalog' ? primary : undefined }}>Каталог</span>
        </button>
        <button
          onClick={() => setPage('bookings')}
          className="flex-1 py-3 flex flex-col items-center gap-1 relative"
        >
          <CalendarDays size={20} strokeWidth={1.75} style={{ color: page === 'bookings' ? primary : undefined }} className={page !== 'bookings' ? sub : ''} />
          <span className="text-xs" style={{ color: page === 'bookings' ? primary : undefined }}>Мои записи</span>
          {upcomingCount > 0 && (
            <span className="absolute top-2 right-8 w-4 h-4 bg-red-500 text-white text-[10px] rounded-full flex items-center justify-center">
              {upcomingCount}
            </span>
          )}
        </button>
        <button
          onClick={() => setPage('profile')}
          className="flex-1 py-3 flex flex-col items-center gap-1"
        >
          <User size={20} strokeWidth={1.75} style={{ color: page === 'profile' ? primary : undefined }} className={page !== 'profile' ? sub : ''} />
          <span className="text-xs" style={{ color: page === 'profile' ? primary : undefined }}>Профиль</span>
        </button>
      </div></div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto pb-24">
        <AnimatePresence mode="wait">
          {/* CATALOG PAGE */}
          {/* CATALOG */}
          {page === 'catalog' && (
            <CatalogScreen onSelectService={(service) => { setSelectedService(service); setPage('detail'); }} />
          )}

          {/* DETAIL */}
          {page === 'detail' && selectedService && (
            <DetailScreen
              serviceName={selectedService.name}
              serviceCategory={selectedService.category}
              serviceDesc={selectedService.desc || ''}
              durationMinutes={selectedDuration}
              price={selectedPrice}
              vehicles={bookingVehicles}
              vehicleIndex={selectedBookingVehicleIndex}
              onVehicleIndexChange={setSelectedBookingVehicleIndex}
              isBoxRental={selectedServiceIsBoxRental}
              isDetailing={selectedServiceIsDetailing}
              boxHours={boxRentalHours}
              onBoxHoursChange={setBoxRentalHours}
              note={detailingNote}
              onNoteChange={setDetailingNote}
              onNext={() => setPage('slots')}
            />
          )}

          {/* SLOTS PAGE */}
          {page === 'slots' && selectedService && (
            <SlotsScreen
              dates={upcomingDates}
              selectedDate={selectedDate}
              onSelectDate={setSelectedDate}
              dateLabel={selectedDate || formatDate(new Date())}
              workingHoursLabel={selectedDayWorkingHours}
              isBoxRental={selectedServiceIsBoxRental}
              boxHours={boxRentalHours}
              onBoxHoursChange={setBoxRentalHours}
              durationMinutes={selectedDuration}
              price={selectedPrice}
              availableCount={availableSlotCards}
              occupiedCount={slotCards.length - availableSlotCards}
              isDetailing={selectedServiceIsDetailing}
              slots={slotCards}
              loading={slotsLoading}
              loadError={slotError}
              onRetry={() => setRetrySlots(count => count + 1)}
              selectedSlot={selectedSlot}
              onSelectSlot={(time) => { setBookingError(''); setSelectedSlot(time); setShowSlotModal(true); }}
            />
          )}

          {page === 'confirm' && selectedService && confirmedBooking && (
            <ConfirmSuccessScreen
              serviceName={confirmedBooking.service}
              status={confirmedBooking.status}
              date={confirmedBooking.date}
              time={confirmedBooking.time}
              price={confirmedBooking.price}
              durationMinutes={confirmedBooking.duration}
              onGoHome={() => setPage('catalog')}
              onMyBookings={() => setPage('bookings')}
            />
          )}

          {/* MY BOOKINGS PAGE */}
          {page === 'bookings' && (
            <motion.div
              key="bookings"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: 20 }}
              transition={{ duration: 0.25 }}
              className="px-4 py-4"
            >
              <h2 className="text-lg font-semibold mb-4">Мои записи</h2>
              <BookingsScreen
                clientBookings={clientBookings}
                completedBookings={completedBookings}
                totalSpent={totalSpent}
                onNavigateToCatalog={() => setPage('catalog')}
                onRequestCancel={id => { setBookingError(''); setShowCancelConfirm(id); }}
              />
            </motion.div>
          )}

          {page === 'profile' && (
            <ProfileScreen upcomingCount={upcomingCount} completedCount={completedBookings.length} totalSpent={totalSpent} />
          )}
        </AnimatePresence>
      </div>

      {/* Slot confirmation  -  DS Sheet (состояние в ClientApp: TG MainButton/BackButton) */}
      <Sheet
        open={showSlotModal && Boolean(selectedService && selectedSlot)}
        onClose={() => { if (!saving) setShowSlotModal(false); }}
        title="Подтверждение записи"
        footer={
          <>
            <Button size="lg" className="flex-1" disabled={saving} onClick={() => void handleConfirmBooking()}>
              Подтвердить запись
            </Button>
          </>
        }
      >
        <SummaryRows
          rows={[
            { label: 'Услуга', value: selectedService?.name || '' },
            { label: 'Дата', value: selectedDate },
            { label: 'Время', value: selectedSlot || '' },
            { label: 'Стоимость', value: <Money amount={quotedPrice} /> },
            { label: 'Длительность', value: `${selectedDuration} мин` },
          ]}
        />
        {bookingError && <p role="alert" className="mt-3 text-red-500">{bookingError}</p>}
        <button disabled={saving} onClick={() => setShowSlotModal(false)} className="mt-4 w-full py-2 text-sm text-[var(--fg-secondary,#5A6072)]">
          Выбрать другой
        </button>
      </Sheet>

      {/* Cancel confirm  -  DS Dialog (состояние в ClientApp: TG MainButton/BackButton) */}
      <Dialog
        open={Boolean(showCancelConfirm)}
        onClose={() => { if (!saving) setShowCancelConfirm(null); }}
        title="Отменить запись?"
        footer={
          <>
            <Button variant="secondary" className="flex-1" disabled={saving} onClick={() => setShowCancelConfirm(null)}>
              Назад
            </Button>
            <Button variant="danger" className="flex-1" disabled={saving} onClick={handleCancelBooking}>
              Отменить
            </Button>
          </>
        }
      >
        Это действие нельзя отменить.
        {bookingError && <p role="alert" className="mt-3 text-red-500">{bookingError}</p>}
      </Dialog>

      <Toaster />
    </div>
  );
}

