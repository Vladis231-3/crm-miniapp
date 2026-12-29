import React, { useState, useEffect, Component, useCallback, useRef, lazy, Suspense } from 'react';

class ErrorBoundary extends Component<{ children: React.ReactNode }, { error: Error | null }> {
  constructor(props: { children: React.ReactNode }) {
    super(props);
    this.state = { error: null };
  }
  static getDerivedStateFromError(error: Error) {
    return { error };
  }
  render() {
    if (this.state.error) {
      return (
        <div style={{ padding: 24, fontFamily: 'monospace', background: '#131316', color: '#ff6b6b', minHeight: '100dvh' }}>
          <h2 style={{ color: '#ff6b6b', marginBottom: 12 }}>Ошибка приложения</h2>
          <pre style={{ whiteSpace: 'pre-wrap', fontSize: 13, color: '#E4E4E7' }}>{this.state.error.message}</pre>
          <button onClick={() => window.location.reload()} style={{ marginTop: 16, padding: '8px 16px', background: '#4F46E5', color: '#fff', border: 'none', borderRadius: 8, cursor: 'pointer' }}>
            Перезагрузить
          </button>
        </div>
      );
    }
    return this.props.children;
  }
}
import { motion, AnimatePresence } from 'motion/react';
import {
Sun, Moon, Shield, X, Car, User, Hash, Eye, EyeOff,
ChevronRight, AlertCircle, LogIn, Wrench, Sparkles, CarFront,
} from 'lucide-react';
import { AppProvider, useApp } from './context/AppContext';
import { getTelegramInitData } from './api';
import { useTelegramMainButton } from './hooks/useTelegramMainButton';
import { useTelegramBackButton } from './hooks/useTelegramBackButton';
import { useTelegramSetup } from './hooks/useTelegramSetup';
import { RolePreviewSwitcher } from './components/shared/RolePreviewSwitcher';
const LandingPage = lazy(() => import('./components/landing/LandingPage').then(m => ({ default: m.LandingPage })));
const WorksPage = lazy(() => import('./components/landing/WorksPage').then(m => ({ default: m.WorksPage })));
const ConsentDialog = lazy(() => import('./components/shared/ConsentDialog'));
const ClientApp = lazy(() => import('./components/client/ClientApp').then(m => ({ default: m.ClientApp })));
const AdminApp = lazy(() => import('./components/admin/AdminApp').then(m => ({ default: m.AdminApp })));
const WorkerApp = lazy(() => import('./components/worker/WorkerApp').then(m => ({ default: m.WorkerApp })));
const OwnerApp = lazy(() => import('./components/owner/OwnerApp').then(m => ({ default: m.OwnerApp })));
import {
  normalizePersonName,
  normalizePlateInput,
  normalizeVehicleInput,
  validatePersonName,
  validatePlateValue,
  validateVehicleName,
} from './utils/validation';


function WelcomeScreen() {
  const {
    isDark,
    toggleTheme,
    loginClient,
    linkStaff,
    authLoading,
  } = useApp();

  const desktopGuest = import.meta.env.VITE_DESKTOP_BUILD === 'true' && !getTelegramInitData();
  const [step, setStep] = useState<'greeting' | 'form'>('greeting');
  const [showStaffModal, setShowStaffModal] = useState(false);
  const [staffLogin, setStaffLogin] = useState('');
  const [staffPassword, setStaffPassword] = useState('');
  const [staffError, setStaffError] = useState('');
  const [showPass, setShowPass] = useState(false);
  const [formErrors, setFormErrors] = useState<Record<string, string>>({});
  const [clientError, setClientError] = useState('');

  const [form, setForm] = useState({ name: '', car: '', plate: '' });

  const bg = isDark ? 'bg-[#131316]' : 'bg-[#F7F7F8]';
  const text = isDark ? 'text-[#E4E4E7]' : 'text-[#131316]';
  const sub = isDark ? 'text-[#A1A1AA]' : 'text-[#71717A]';
  const primary = isDark ? '#6E76F2' : '#4F46E5';
  const glass = isDark
    ? 'bg-white/5 backdrop-blur-md border border-white/10'
    : 'bg-white/80 backdrop-blur-md border border-white/60 shadow-lg';
  const inputCls = `${isDark ? 'bg-white/[.07] border-transparent text-[#E4E4E7] placeholder-zinc-500 focus:bg-white/[.09] focus:border-indigo-400/50' : 'bg-black/[.05] border-transparent text-[#131316] placeholder-zinc-400 focus:bg-white focus:border-indigo-500/50'} border rounded-2xl px-4 py-3.5 w-full text-sm outline-none focus:ring-2 focus:ring-indigo-500/20 transition-all`;

  const validate = () => {
    const errors: Record<string, string> = {};
    const nameError = validatePersonName(form.name);
    const carError = validateVehicleName(form.car);
    const plateError = validatePlateValue(form.plate);

    if (nameError) errors.name = nameError;
    if (carError) errors.car = carError;
    if (plateError) errors.plate = plateError;
    setFormErrors(errors);
    return Object.keys(errors).length === 0;
  };

  const handleClientSubmit = async () => {
    if (!validate()) return;
    try {
      setClientError('');
      await loginClient({
        name: normalizePersonName(form.name),
        car: normalizeVehicleInput(form.car),
        plate: normalizePlateInput(form.plate),
        registered: true,
      });
    } catch (nextError) {
      const message = nextError instanceof Error ? nextError.message : 'Не удалось зарегистрировать клиента';
      setClientError(message);
    }
  };

  const handleStaffLink = async () => {
    setStaffError('');
    try {
      await linkStaff(staffLogin.toLowerCase().trim(), staffPassword);
      setShowStaffModal(false);
    } catch (nextError) {
      const message = nextError instanceof Error ? nextError.message : 'Не удалось привязать сотрудника';
      setStaffError(message);
    }
  };

  const navRef = useRef({ showStaffModal, step });
  navRef.current = { showStaffModal, step };

  const handleBack = useCallback(() => {
    const { showStaffModal: ssm, step: s } = navRef.current;
    if (ssm) {
      setShowStaffModal(false);
    } else if (s === 'form') {
      setStep('greeting');
    }
  }, []);

  useTelegramBackButton(handleBack, showStaffModal || step === 'form');

  useTelegramMainButton(
    showStaffModal ? 'Привязать аккаунт' : 'Сохранить и продолжить',
    showStaffModal ? handleStaffLink : handleClientSubmit,
    showStaffModal
      ? !!staffLogin && !!staffPassword && !authLoading
      : step === 'form' && !authLoading,
    showStaffModal || step === 'form',
  );

  return (
    <div className={`${isDark ? 'dark' : ''} ${bg} ${text} min-h-screen flex flex-col relative overflow-hidden`}>
      <div className="relative z-10 flex items-center justify-between px-5 pt-5">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-2xl flex items-center justify-center text-white font-bold text-sm shadow-lg" style={{ background: primary }}>A</div>
          <span className="font-bold tracking-wide text-sm">ATMOSFERA</span>
        </div>
        <div className="flex items-center gap-2">
          <button onClick={toggleTheme} className={`p-2 rounded-xl ${glass}`}>{isDark ? <Sun size={16} strokeWidth={1.75} /> : <Moon size={16} strokeWidth={1.75} />}</button>
          {!desktopGuest && <button
            onClick={() => setShowStaffModal(true)}
            className={`flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs ${glass} ${sub} transition-all hover:opacity-80`}
          >
            <Shield size={13} strokeWidth={1.75} />
            <span>Служебный</span>
          </button>}
        </div>
      </div>

      <div className="flex-1 flex flex-col items-center justify-center px-5 py-8 relative z-10">
        <AnimatePresence mode="wait">
          {step === 'greeting' && (
            <motion.div key="greeting" initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -20 }} className="w-full max-w-sm text-center">
              <motion.div
                initial={{ scale: 0.8, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                transition={{ delay: 0.1, type: 'spring', stiffness: 200 }}
                className="w-24 h-24 rounded-[1.75rem] flex items-center justify-center mx-auto mb-6 text-white text-4xl font-bold"
                style={{ background: primary }}
              >
                A
              </motion.div>

              <motion.h1 initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="text-3xl font-bold mb-2">
                Добро пожаловать!
              </motion.h1>
              <motion.p initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.3 }} className={`text-sm ${sub} mb-8 leading-relaxed`}>
                Управляйте записями и услугами автокомплекса
                <br />
                быстро и без лишних звонков
              </motion.p>

              <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.4 }} className="grid grid-cols-3 gap-2 mb-8">
                {[
                  { Icon: Wrench, label: 'Ремонт' },
                  { Icon: Sparkles, label: 'Детейлинг' },
                  { Icon: CarFront, label: 'Мойка' },
                ].map(({ Icon, label }) => (
                  <div key={label} className="rounded-2xl border border-black/[.06] bg-white p-3 flex flex-col items-center gap-1.5 dark:border-white/10 dark:bg-white/[.04]">
                    <Icon size={20} strokeWidth={1.75} style={{ color: primary }} />
                    <span className={`text-xs ${sub}`}>{label}</span>
                  </div>
                ))}
              </motion.div>

              {desktopGuest && (
                <div className={`mb-4 rounded-2xl p-4 text-left ${glass}`}>
                  <p className="font-semibold mb-1">Вход через Telegram</p>
                  <p className="text-sm leading-relaxed">Для работы с записями откройте мини-приложение из бота студии в Telegram. В этом окне доступна публичная страница студии.</p>
                </div>
              )}
              <motion.button
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.5 }}
                whileTap={{ scale: 0.97 }}
                onClick={() => desktopGuest ? window.location.assign('/about') : setStep('form')}
                className="w-full py-4 rounded-2xl font-semibold text-white text-base shadow-lg flex items-center justify-center gap-2"
                style={{ background: primary }}
              >
                {desktopGuest ? 'Открыть страницу студии' : 'Начать'}
                <ChevronRight size={18} strokeWidth={1.75} />
              </motion.button>
            </motion.div>
          )}

          {step === 'form' && (
            <motion.div key="form" initial={{ opacity: 0, x: 40 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -40 }} className="w-full max-w-sm">
              <button onClick={() => setStep('greeting')} className={`flex items-center gap-1 text-sm ${sub} mb-5`}>
                ← Назад
              </button>

              <h2 className="text-xl font-bold mb-1">Ваши данные</h2>
              <p className={`text-sm ${sub} mb-6`}>Заполните один раз  -  они сохранятся в вашем профиле</p>

              <div className="space-y-3">
                <div>
                  <div className="relative">
                    <User size={16} strokeWidth={1.75} className={`absolute left-4 top-1/2 -translate-y-1/2 ${sub}`} />
                    <input
                      className={`${inputCls} pl-11 ${formErrors.name ? 'border-red-400 ring-red-400/20' : ''}`}
                      placeholder="Ваше имя"
                      value={form.name}
                      onChange={(e) => {
                        setForm((current) => ({ ...current, name: e.target.value }));
                        setFormErrors((current) => ({ ...current, name: '' }));
                        setClientError('');
                      }}
                    />
                  </div>
                  {formErrors.name && <p className="text-red-500 text-xs mt-1 ml-1">{formErrors.name}</p>}
                </div>

                <div>
                  <div className="relative">
                    <Car size={16} strokeWidth={1.75} className={`absolute left-4 top-1/2 -translate-y-1/2 ${sub}`} />
                    <input
                      className={`${inputCls} pl-11 ${formErrors.car ? 'border-red-400' : ''}`}
                      placeholder="Марка и модель (Lada Vesta)"
                      value={form.car}
                      onChange={(e) => {
                        setForm((current) => ({ ...current, car: e.target.value }));
                        setFormErrors((current) => ({ ...current, car: '' }));
                        setClientError('');
                      }}
                    />
                  </div>
                  {formErrors.car && <p className="text-red-500 text-xs mt-1 ml-1">{formErrors.car}</p>}
                </div>

                <div>
                  <div className="relative">
                    <Hash size={16} strokeWidth={1.75} className={`absolute left-4 top-1/2 -translate-y-1/2 ${sub}`} />
                    <input
                      className={`${inputCls} pl-11 uppercase ${formErrors.plate ? 'border-red-400' : ''}`}
                      placeholder="Гос. номер (а123вс777)"
                      maxLength={9}
                      value={form.plate}
                      onChange={(e) => {
                        setForm((current) => ({ ...current, plate: normalizePlateInput(e.target.value) }));
                        setFormErrors((current) => ({ ...current, plate: '' }));
                        setClientError('');
                      }}
                    />
                  </div>
                  {formErrors.plate && <p className="text-red-500 text-xs mt-1 ml-1">{formErrors.plate}</p>}
                </div>
              </div>

              {clientError && (
                <motion.div initial={{ opacity: 0, y: -5 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-2 text-red-500 text-xs mt-4 mb-1">
                  <AlertCircle size={13} strokeWidth={1.75} />
                  {clientError}
                </motion.div>
              )}

              <p className={`text-xs ${sub} text-center mt-4 mb-5 leading-relaxed`}>
                Данные используются только для записи на услуги и не передаются третьим лицам
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <AnimatePresence>
        {showStaffModal && (
          <>
            <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="fixed inset-0 z-50 bg-black/60 backdrop-blur-sm" onClick={() => setShowStaffModal(false)} />
            <motion.div
              initial={{ opacity: 0, scale: 0.9, y: 30 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 30 }}
              transition={{ type: 'spring', stiffness: 300, damping: 25 }}
              className="fixed inset-0 z-50 flex items-center justify-center px-5"
            >
              <div className={`${isDark ? 'bg-[#1C1C1F]' : 'bg-white'} rounded-3xl p-6 w-full max-w-sm shadow-2xl`}>
                <div className="flex items-center justify-between mb-5">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-2xl flex items-center justify-center" style={{ background: `${primary}18` }}>
                      <Shield size={18} strokeWidth={1.75} style={{ color: primary }} />
                    </div>
                    <div>
                      <div className="font-semibold">Привязка сотрудника</div>
                      <div className={`text-xs ${sub}`}>Один раз  -  и навсегда</div>
                    </div>
                  </div>
                  <button
                    onClick={() => {
                      setShowStaffModal(false);
                      setStaffError('');
                      setStaffLogin('');
                      setStaffPassword('');
                    }}
                    className={`p-1.5 rounded-xl ${glass}`}
                  >
                    <X size={16} strokeWidth={1.75} />
                  </button>
                </div>

                <div className="space-y-3 mb-4">
                  <div>
                    <label className={`text-xs ${sub} block mb-1.5`}>Логин</label>
                    <input
                      className={`${isDark ? 'bg-white/5 border-white/10 text-[#E4E4E7] placeholder-white/30' : 'bg-gray-50 border-black/10 text-[#131316] placeholder-gray-400'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none`}
                      placeholder="Логин, выданный администратором"
                      value={staffLogin}
                      onChange={(e) => {
                        setStaffLogin(e.target.value);
                        setStaffError('');
                      }}
                      onKeyDown={(e) => e.key === 'Enter' && handleStaffLink()}
                    />
                  </div>
                  <div>
                    <label className={`text-xs ${sub} block mb-1.5`}>Пароль</label>
                    <div className="relative">
                      <input
                        className={`${isDark ? 'bg-white/5 border-white/10 text-[#E4E4E7] placeholder-white/30' : 'bg-gray-50 border-black/10 text-[#131316] placeholder-gray-400'} border rounded-xl px-3 py-2.5 w-full text-sm outline-none pr-10`}
                        placeholder="Пароль"
                        type={showPass ? 'text' : 'password'}
                        value={staffPassword}
                        onChange={(e) => {
                          setStaffPassword(e.target.value);
                          setStaffError('');
                        }}
                        onKeyDown={(e) => e.key === 'Enter' && handleStaffLink()}
                      />
                      <button onClick={() => setShowPass(!showPass)} className="absolute right-3 top-1/2 -translate-y-1/2">
                        {showPass ? <EyeOff size={14} strokeWidth={1.75} className={sub} /> : <Eye size={14} strokeWidth={1.75} className={sub} />}
                      </button>
                    </div>
                  </div>
                </div>

                {staffError && (
                  <motion.div initial={{ opacity: 0, y: -5 }} animate={{ opacity: 1, y: 0 }} className="flex items-center gap-2 text-red-500 text-xs mb-3">
                    <AlertCircle size={13} strokeWidth={1.75} />
                    {staffError}
                  </motion.div>
                )}

                {import.meta.env.DEV && (
                  <div className={`${isDark ? 'bg-white/3' : 'bg-gray-50'} rounded-xl p-3 mb-4`}>
                    <div className={`text-xs ${sub} mb-1 font-medium`}>Тестовые данные (только в dev):</div>
                    <div className={`text-xs ${sub} space-y-0.5`}>
                      <div>admin / <span className="font-mono">admin</span></div>
                      <div>ivan или oleg / <span className="font-mono">master</span></div>
                      <div>owner / <span className="font-mono">owner</span></div>
                    </div>
                  </div>
                )}

                <button
                  onClick={handleStaffLink}
                  disabled={!staffLogin || !staffPassword || authLoading}
                  className="w-full py-3 rounded-2xl text-white font-semibold flex items-center justify-center gap-2 disabled:opacity-50 transition-all"
                  style={{ background: primary }}
                >
                  <LogIn size={16} strokeWidth={1.75} />
                  {authLoading ? 'Сохранение...' : 'Привязать аккаунт'}
                </button>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
}

function AppContent() {
  const { isDark, session, loading } = useApp();
  const fallback = <div className={`${isDark ? 'dark bg-[#131316] text-[#E4E4E7]' : 'bg-[#F7F7F8] text-[#131316]'} min-h-screen flex items-center justify-center text-sm`}>Загрузка...</div>;
  if (loading) return fallback;
  if (!session) return <WelcomeScreen />;

  return (
    <SignedInApp
      key={JSON.stringify([session.sessionId, session.actorId, session.role])}
      fallback={fallback}
    />
  );
}

function SignedInApp({ fallback }: { fallback: React.ReactElement }) {
  const { isDark, session, logout, checkConsent } = useApp();
  const [consented, setConsented] = useState<boolean | null>(null);

  useEffect(() => {
    let active = true;
    checkConsent()
      .then((value) => { if (active) setConsented(value); })
      .catch(() => { if (active) void logout(); });
    return () => { active = false; };
  }, [checkConsent, logout]);

  if (!session || consented === null) return fallback;
  if (!consented) {
    return <Suspense fallback={fallback}><ConsentDialog onConsent={() => setConsented(true)} /></Suspense>;
  }

  return (
    <div className={`${isDark ? 'dark' : ''} relative`}>
      {/* Переключатель предпросмотра ролей (только создатель). Монтируется
          ВНЕ ErrorBoundary приложений ролей: если просматриваемый интерфейс
          упадёт (например, панель мастера), переключатель останется доступным. */}
      <RolePreviewSwitcher />
      <Suspense
        fallback={
          <div
            className={`${
              isDark ? 'dark bg-[#131316] text-[#E4E4E7]' : 'bg-[#F7F7F8] text-[#131316]'
            } min-h-[50vh] flex items-center justify-center text-sm`}
          >
            Загрузка...
          </div>
        }
      >
        <AnimatePresence mode="wait">
          {session.role === 'client' && (
            <motion.div key="client" initial={{ opacity: 0, y: 14, scale: 0.995 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.3, ease: [0.2, 0.8, 0.2, 1] }}>
              <ErrorBoundary>
                <ClientApp />
              </ErrorBoundary>
            </motion.div>
          )}
          {session.role === 'admin' && (
            <motion.div key="admin" initial={{ opacity: 0, y: 14, scale: 0.995 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.3, ease: [0.2, 0.8, 0.2, 1] }}>
              <ErrorBoundary>
                <AdminApp />
              </ErrorBoundary>
            </motion.div>
          )}
          {session.role === 'worker' && (
            <motion.div key="worker" initial={{ opacity: 0, y: 14, scale: 0.995 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.3, ease: [0.2, 0.8, 0.2, 1] }}>
              <ErrorBoundary>
                <WorkerApp />
              </ErrorBoundary>
            </motion.div>
          )}
          {(session.role === 'owner' || session.role === 'accountant') && (
            <motion.div key="owner" initial={{ opacity: 0, y: 14, scale: 0.995 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: -10 }} transition={{ duration: 0.3, ease: [0.2, 0.8, 0.2, 1] }}>
              <ErrorBoundary>
                <OwnerApp />
              </ErrorBoundary>
            </motion.div>
          )}
        </AnimatePresence>
      </Suspense>
    </div>
  );
}

function usePath() {
  const [path, setPath] = useState(() => window.location.pathname);
  useEffect(() => {
    const onPopState = () => setPath(window.location.pathname);
    window.addEventListener('popstate', onPopState);
    return () => window.removeEventListener('popstate', onPopState);
  }, []);
  return path;
}

export default function App() {
  useTelegramSetup();
  const path = usePath();

  if (path === '/works' || path === '/about') {
    return (
      <ErrorBoundary>
        <Suspense fallback={<div className="min-h-screen grid place-items-center text-sm">Загрузка...</div>}>
          {path === '/works' ? <WorksPage /> : <div className="App"><LandingPage /></div>}
        </Suspense>
      </ErrorBoundary>
    );
  }

  return (
    <ErrorBoundary>
      <AppProvider>
        <AppContent />
      </AppProvider>
    </ErrorBoundary>
  );
}
