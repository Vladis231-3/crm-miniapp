# API drift — фронт↔бэк (статика, эвристика)

Вызовов фронта: **152** (CRM, carwash, Showcase и учебный лендинг).
Роутов бэка: **181**.

## A. Вызовы без роута: 0

Для всех распознанных вызовов найден маршрут.

## B. Метод не совпал: 0

Чисто.

## C. Роуты без вызывателей фронта: 24

(живут за счёт других клиентов/тестов либо мёртвые — см. B-002)

| Method | Path | Handler |
|---|---|---|
| GET | `/api/admin/shift-inspections/{id}/photo` | get_admin_shift_inspection_photo |
| GET | `/api/auth/sessions` | get_active_sessions |
| GET | `/api/cron/google-sync` | run_google_calendar_sync_cron |
| GET | `/api/cron/outbox` | run_outbox_cron |
| GET | `/api/cron/reminders` | run_reminders_cron |
| GET | `/api/cron/reports` | run_reports_cron |
| GET | `/api/debug/db` | debug_db |
| GET | `/api/debug/mojibake-scan` | debug_mojibake_scan |
| GET | `/api/health` | health |
| GET | `/api/owner/integrations/google/callback` | google_calendar_callback |
| GET | `/api/owner/workers/{id}/shift-attendance` | get_worker_shift_attendance |
| GET | `/api/uploads/{id}` | serve_upload |
| POST | `/api/admin/maintenance/recalc-money` | recalc_money_by_formulas |
| POST | `/api/admin/maintenance/repair-owner-shares` | repair_missing_owner_shares |
| POST | `/api/admin/shift-inspections/{id}/review` | review_admin_shift_inspection |
| POST | `/api/auth/staff/login` | staff_login |
| POST | `/api/auth/telegram` | authenticate_via_telegram |
| POST | `/api/auth/telegram-owner` | authenticate_primary_owner_via_telegram |
| POST | `/api/debug/mojibake-repair` | debug_mojibake_repair |
| POST | `/api/notifications/{id}/complete` | complete_notification_task |
| POST | `/api/notifications/{id}/take-to-work` | take_notification_to_work |
| POST | `/api/telegram/webhook/sync` | resync_telegram_webhook |
| POST | `/api/upload` | upload_file |
| POST | `<settings.telegram_webhook_path>` | handle_telegram_webhook |

## D. Динамические URL (вне вердикта): 2

Метод или путь определяется во время выполнения. Нужна проверка запроса.

| Path | Где |
|---|---|
| `/api/owner/exports/{id}` | frontend/src/app/context/AppContext.tsx:1871 |
| `/api/owner/exports/{id}/telegram` | frontend/src/app/context/AppContext.tsx:1886 |
