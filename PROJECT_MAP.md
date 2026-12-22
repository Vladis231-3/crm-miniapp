# PROJECT_MAP — карта проекта

> Автосгенерировано 2026-12-22 09:29 UTC. **НЕ РЕДАКТИРОВАТЬ ВРУЧНУЮ.**

**Обновление:**

```
python scripts/generate_project_map.py            # один раз
scripts\watch-project-map.bat                    # фоновый вотчер (перезапускается при изменениях)
python scripts/generate_project_map.py --install-hook  # git pre-commit хук (обновляет карту при коммите)
```

## Статистика

- Файлов кода: **562**
- Строк кода: **187 274**
- По расширениям: `.js`: 3, `.mjs`: 5, `.py`: 159, `.ts`: 70, `.tsx`: 325

## Архитектура

```mermaid
graph TD
    BE["backend/ — FastAPI + SQLAlchemy"] --> DB[("SQLite: backend/data/crm.sqlite3")]
    BOT["backend/bot.py — Telegram polling-бот"] --> DB
    FE["frontend/ — CRM-минапп (React/Vite): admin/owner/worker/client"] -->|HTTP /api| BE
    CWS["carwash/ — лендинг автомойки (React)"] -->|HTTP| BE
    SHOW["Showcase/ — лендинг-витрина (React)"] -->|HTTP| BE
    API["api/ — Vercel serverless (api/index.py)"] --> BE
    EL["native/electron/ — Windows-десктоп (Electron)"] -->|HTTPS| BE
```

## Дерево каталогов

```
crm-miniapp/
├── .github/
│   └── workflows/
│       └── ci.yml
├── .postman/
│   └── resources.yaml
├── api/
│   └── index.py
├── audit/
│   ├── reports/
│   │   ├── api_drift.md
│   │   ├── bandit_full.txt
│   │   ├── baseline.json
│   │   ├── coverage_backend.txt
│   │   ├── eslint_full.txt
│   │   ├── mypy_full.txt
│   │   ├── npm_audit.json
│   │   ├── owner_audit_2026-09-08.md
│   │   ├── owner_fixes_2026-09-08.md
│   │   ├── pip_audit.txt
│   │   ├── route_matrix.md
│   │   ├── ruff_full.txt
│   │   ├── ruff_statistics.txt
│   │   ├── security_money_audit_2026-11-13.md
│   │   ├── security_money_audit_2026-11-13_fixes.md
│   │   ├── tsc_baseline.txt
│   │   ├── uncovered_routes.md
│   │   └── vulture_full.txt
│   ├── scripts/
│   │   ├── check_api_drift.py
│   │   ├── migration_idempotency.py
│   │   ├── prod_baseline.py
│   │   └── route_matrix.py
│   ├── .main-debt-parked.patch
│   └── FINDINGS.md
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── cron.py
│   │   │   └── debug.py
│   │   ├── __init__.py
│   │   ├── audit_log.py
│   │   ├── authz.py
│   │   ├── complaints.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── date_utils.py
│   │   ├── error_notifier.py
│   │   ├── exports.py
│   │   ├── finance.py
│   │   ├── finance_sync.py
│   │   ├── frontend_assets.py
│   │   ├── google_calendar.py
│   │   ├── main.py
│   │   ├── migrations_extra.py
│   │   ├── models.py
│   │   ├── money_formula.py
│   │   ├── outbox.py
│   │   ├── piggy_reporting.py
│   │   ├── piggy_rules.py
│   │   ├── piggy_weekly.py
│   │   ├── report_queries.py
│   │   ├── runtime_migrations.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── seed.py
│   │   └── telegram_linking.py
│   ├── migrations/
│   │   ├── _common.py
│   │   ├── add_materials_written_off.py
│   │   ├── add_pay_type_to_workers.py
│   │   ├── add_performance_indexes.py
│   │   ├── add_plate_type.py
│   │   ├── add_referral_source.py
│   │   ├── add_service_times.py
│   │   ├── add_stock_write_offs.py
│   │   ├── add_write_off_booking_fields.py
│   │   ├── change_int_to_float.py
│   │   ├── finance_consistency.py
│   │   ├── migrate_additional_services.py
│   │   ├── payroll_entry_dates.py
│   │   └── sync_client_schema.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_additional_service_validation.py
│   │   ├── test_archive.py
│   │   ├── test_archive_split_zp_sync.py
│   │   ├── test_attendance_endpoints.py
│   │   ├── test_audit_2026_11_13.py
│   │   ├── test_audit_log.py
│   │   ├── test_availability_queries.py
│   │   ├── test_booking_logic.py
│   │   ├── test_booking_main_outsource.py
│   │   ├── test_booking_money_split.py
│   │   ├── test_booking_outsource_guard.py
│   │   ├── test_booking_schedule_validation.py
│   │   ├── test_bot_help.py
│   │   ├── test_broadcast_edge_cases.py
│   │   ├── test_cancel_reason.py
│   │   ├── test_concurrent_booking_patch.py
│   │   ├── test_config.py
│   │   ├── test_contact_abuse.py
│   │   ├── test_content.py
│   │   ├── test_data_cleanup.py
│   │   ├── test_database_config.py
│   │   ├── test_deposit.py
│   │   ├── test_deposit_guards.py
│   │   ├── test_deposit_queries.py
│   │   ├── test_double_booking.py
│   │   ├── test_error_notifier.py
│   │   ├── test_finance_batch3.py
│   │   ├── test_finance_calculations.py
│   │   ├── test_finance_edit.py
│   │   ├── test_finance_integration_batch3.py
│   │   ├── test_finance_migration.py
│   │   ├── test_fractional_money.py
│   │   ├── test_google_calendar.py
│   │   ├── test_google_calendar_api.py
│   │   ├── test_google_calendar_pull.py
│   │   ├── test_google_calendar_queries.py
│   │   ├── test_html_and_headers.py
│   │   ├── test_idor_matrix.py
│   │   ├── test_idor_spot.py
│   │   ├── test_income_endpoints.py
│   │   ├── test_lifespan_shutdown.py
│   │   ├── test_migrations_runner.py
│   │   ├── test_mojibake_repair.py
│   │   ├── test_money_e2e_chain.py
│   │   ├── test_money_fixes.py
│   │   ├── test_money_flow.py
│   │   ├── test_money_matrix.py
│   │   ├── test_money_split_fuzz.py
│   │   ├── test_notification_queries.py
│   │   ├── test_orphan_endpoints.py
│   │   ├── test_outbox_claim.py
│   │   ├── test_outbox_delivery.py
│   │   ├── test_owner_export_stock_decimal.py
│   │   ├── test_owner_masters.py
│   │   ├── test_owner_salary_asvc_only.py
│   │   ├── test_owner_search_queries.py
│   │   ├── test_owner_summary_piggy.py
│   │   ├── test_payroll_date_migration.py
│   │   ├── test_performance_wave3.py
│   │   ├── test_period_payroll_queries.py
│   │   ├── test_phone_reclaim.py
│   │   ├── test_piggy_bank_adjust.py
│   │   ├── test_piggy_bank_deposit.py
│   │   ├── test_piggy_bank_withdraw_flex.py
│   │   ├── test_piggy_budget_integrity.py
│   │   ├── test_piggy_completed_edit_resync.py
│   │   ├── test_piggy_daily_reconciliation.py
│   │   ├── test_piggy_idempotency_delete.py
│   │   ├── test_piggy_not_counted.py
│   │   ├── test_piggy_query_budget.py
│   │   ├── test_piggy_repay.py
│   │   ├── test_piggy_self_service_box.py
│   │   ├── test_piggy_startup_migration.py
│   │   ├── test_piggy_unified_balance.py
│   │   ├── test_reminder_export_queries.py
│   │   ├── test_report_queries.py
│   │   ├── test_repro_piggy_cleanup.py
│   │   ├── test_risk_removal.py
│   │   ├── test_salary_ledger.py
│   │   ├── test_salary_segments.py
│   │   ├── test_security_hardening.py
│   │   ├── test_service_formula_strict.py
│   │   ├── test_service_resource_group_validation.py
│   │   ├── test_service_settings_guards.py
│   │   ├── test_session_queries.py
│   │   ├── test_session_read_only.py
│   │   ├── test_slot_guards.py
│   │   ├── test_subtract_fits_net.py
│   │   ├── test_upload_security.py
│   │   ├── test_v1_gaps.py
│   │   ├── test_wallet_query_budget.py
│   │   ├── test_worker_additional_services.py
│   │   ├── test_worker_broadcast.py
│   │   ├── test_worker_calendar.py
│   │   ├── test_worker_calendar_window.py
│   │   ├── test_worker_car_search.py
│   │   ├── test_worker_percent_cap.py
│   │   ├── test_worker_search_queries.py
│   │   └── test_xlsx_neutralization.py
│   ├── .env.example
│   ├── bot.py
│   ├── money_review.py
│   ├── piggy_review.py
│   ├── pyproject.toml
│   ├── requirements.txt
│   └── run.py
├── carwash/
│   ├── guidelines/
│   │   └── Guidelines.md
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── figma/
│   │   │   │   │   └── ImageWithFallback.tsx
│   │   │   │   ├── ui/
│   │   │   │   │   └── (48 shadcn/ui-файлов — не индексируются)
│   │   │   │   ├── Contact.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   ├── Hero.tsx
│   │   │   │   ├── Navbar.tsx
│   │   │   │   ├── Pricing.tsx
│   │   │   │   ├── Services.tsx
│   │   │   │   ├── ServiceSearchInput.tsx
│   │   │   │   └── Testimonials.tsx
│   │   │   ├── App.tsx
│   │   │   └── useContent.ts
│   │   ├── styles/
│   │   │   ├── fonts.css
│   │   │   ├── globals.css
│   │   │   ├── index.css
│   │   │   ├── tailwind.css
│   │   │   └── theme.css
│   │   ├── api.ts
│   │   └── main.tsx
│   ├── .gitignore
│   ├── ATTRIBUTIONS.md
│   ├── default_shadcn_theme.css
│   ├── index.html
│   ├── package.json
│   ├── pnpm-workspace.yaml
│   ├── postcss.config.mjs
│   ├── README.md
│   └── vite.config.ts
├── desktop/
│   ├── atmosfera-backend.spec
│   └── run_frozen.py
├── docs/
│   └── archive/
│       └── telegram-webapp-design.txt
├── fa/
│   ├── .figma/
│   │   └── make/
│   │       ├── analyze-routes
│   │       ├── deploy
│   │       ├── deploy-preview
│   │       ├── dev
│   │       ├── dev.json
│   │       ├── format
│   │       ├── install
│   │       ├── langserver
│   │       └── site.json
│   ├── src/
│   │   ├── App.tsx
│   │   ├── index.css
│   │   ├── main.tsx
│   │   └── vite-env.d.ts
│   ├── .gitattributes
│   ├── .gitignore
│   ├── .mise.toml
│   ├── AGENTS.md
│   ├── CLAUDE.md
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── frontend/
│   ├── guidelines/
│   │   └── Guidelines.md
│   ├── public/
│   │   └── google2855e110d983d030.html
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── admin/
│   │   │   │   │   ├── screens/
│   │   │   │   │   │   ├── AdminCalendarDayScreen.tsx
│   │   │   │   │   │   ├── AdminClientsPage.tsx
│   │   │   │   │   │   ├── AdminEmployeesPage.tsx
│   │   │   │   │   │   ├── AdminPayrollPage.tsx
│   │   │   │   │   │   ├── AdminStatsPage.tsx
│   │   │   │   │   │   └── AdminStockPage.tsx
│   │   │   │   │   ├── settings-sections/
│   │   │   │   │   │   └── AdminSettingsSections.tsx
│   │   │   │   │   ├── shared/
│   │   │   │   │   │   ├── AdminBookingHistory.tsx
│   │   │   │   │   │   └── AssignWorkersDialog.tsx
│   │   │   │   │   ├── AdminApp.tsx
│   │   │   │   │   ├── adminPayroll.test.ts
│   │   │   │   │   ├── adminPayroll.ts
│   │   │   │   │   ├── bookingStats.test.ts
│   │   │   │   │   ├── bookingStats.ts
│   │   │   │   │   └── ContentEditor.tsx
│   │   │   │   ├── atmosfera/
│   │   │   │   │   ├── Button.tsx
│   │   │   │   │   ├── Card.tsx
│   │   │   │   │   ├── Dialog.tsx
│   │   │   │   │   ├── EditAmountPencil.tsx
│   │   │   │   │   ├── FormRow.tsx
│   │   │   │   │   ├── index.ts
│   │   │   │   │   ├── Input.tsx
│   │   │   │   │   ├── Money.tsx
│   │   │   │   │   ├── SectionHeader.tsx
│   │   │   │   │   ├── Sheet.tsx
│   │   │   │   │   ├── StatTile.tsx
│   │   │   │   │   ├── StatusBadge.tsx
│   │   │   │   │   ├── statusMap.ts
│   │   │   │   │   ├── SummaryRows.tsx
│   │   │   │   │   └── Toaster.tsx
│   │   │   │   ├── client/
│   │   │   │   │   ├── screens/
│   │   │   │   │   │   ├── BookingsScreen.tsx
│   │   │   │   │   │   ├── CatalogScreen.tsx
│   │   │   │   │   │   ├── ConfirmSuccessScreen.tsx
│   │   │   │   │   │   ├── DetailScreen.tsx
│   │   │   │   │   │   ├── ProfileScreen.tsx
│   │   │   │   │   │   └── SlotsScreen.tsx
│   │   │   │   │   ├── shared/
│   │   │   │   │   │   └── BoxRentPicker.tsx
│   │   │   │   │   └── ClientApp.tsx
│   │   │   │   ├── figma/
│   │   │   │   │   └── ImageWithFallback.tsx
│   │   │   │   ├── landing/
│   │   │   │   │   ├── Contact.tsx
│   │   │   │   │   ├── Footer.tsx
│   │   │   │   │   ├── Hero.tsx
│   │   │   │   │   ├── LandingPage.tsx
│   │   │   │   │   ├── Navbar.tsx
│   │   │   │   │   ├── Pricing.tsx
│   │   │   │   │   ├── Services.tsx
│   │   │   │   │   ├── StudioInfo.tsx
│   │   │   │   │   ├── Testimonials.tsx
│   │   │   │   │   ├── Works.tsx
│   │   │   │   │   └── WorksPage.tsx
│   │   │   │   ├── owner/
│   │   │   │   │   ├── screens/
│   │   │   │   │   │   ├── OwnerClientsScreen.tsx
│   │   │   │   │   │   ├── OwnerPiggyBankScreen.tsx
│   │   │   │   │   │   ├── OwnerStockPage.tsx
│   │   │   │   │   │   ├── OwnerWalletScreen.tsx
│   │   │   │   │   │   ├── PiggyDailyReconciliation.tsx
│   │   │   │   │   │   ├── PiggyMovementRows.tsx
│   │   │   │   │   │   └── PiggyNotCountedCard.tsx
│   │   │   │   │   ├── bookingHistory.test.ts
│   │   │   │   │   ├── bookingHistory.ts
│   │   │   │   │   ├── bookingMetrics.test.ts
│   │   │   │   │   ├── bookingMetrics.ts
│   │   │   │   │   ├── DepositPanel.tsx
│   │   │   │   │   ├── financeLabels.ts
│   │   │   │   │   ├── MoneyRecalcCard.tsx
│   │   │   │   │   ├── OutsourcersPage.tsx
│   │   │   │   │   ├── OwnerApp.tsx
│   │   │   │   │   ├── OwnerChart.tsx
│   │   │   │   │   └── OwnerCleanupSection.tsx
│   │   │   │   ├── shared/
│   │   │   │   │   ├── Atmosfera.tsx
│   │   │   │   │   ├── AttendanceTable.tsx
│   │   │   │   │   ├── BookingClientNote.tsx
│   │   │   │   │   ├── BookingReferralSourceSelect.tsx
│   │   │   │   │   ├── BookingSearchField.tsx
│   │   │   │   │   ├── CancellationStatsCard.tsx
│   │   │   │   │   ├── CancelReasonDialog.tsx
│   │   │   │   │   ├── ClientVisitReport.tsx
│   │   │   │   │   ├── ConsentDialog.tsx
│   │   │   │   │   ├── EmptyState.tsx
│   │   │   │   │   ├── OutsourcerFields.tsx
│   │   │   │   │   ├── RolePreviewSwitcher.tsx
│   │   │   │   │   ├── ServiceSearchInput.tsx
│   │   │   │   │   ├── ServiceSearchSelect.tsx
│   │   │   │   │   ├── Skeleton.tsx
│   │   │   │   │   └── SourceBadge.tsx
│   │   │   │   ├── ui/
│   │   │   │   │   └── (48 shadcn/ui-файлов — не индексируются)
│   │   │   │   └── worker/
│   │   │   │       ├── screens/
│   │   │   │       │   ├── WorkerEarningsScreen.tsx
│   │   │   │       │   ├── WorkerProfileScreen.tsx
│   │   │   │       │   ├── WorkerScheduleScreen.tsx
│   │   │   │       │   └── WorkerTodayScreen.tsx
│   │   │   │       ├── shared/
│   │   │   │       │   ├── CarSearch.tsx
│   │   │   │       │   └── EarningsCalendar.tsx
│   │   │   │       ├── WorkerApp.tsx
│   │   │   │       ├── WorkerCalendar.tsx
│   │   │   │       ├── workerTasks.test.ts
│   │   │   │       ├── workerTasks.ts
│   │   │   │       ├── workerTimers.test.ts
│   │   │   │       └── workerTimers.ts
│   │   │   ├── constants/
│   │   │   │   ├── cancelReasons.ts
│   │   │   │   └── referralSources.ts
│   │   │   ├── context/
│   │   │   │   ├── AppContext.tsx
│   │   │   │   ├── notifications.test.ts
│   │   │   │   ├── notifications.ts
│   │   │   │   ├── sessionRequests.test.ts
│   │   │   │   └── sessionRequests.ts
│   │   │   ├── hooks/
│   │   │   │   ├── useFinanceQuery.ts
│   │   │   │   ├── useTelegramBackButton.ts
│   │   │   │   ├── useTelegramMainButton.ts
│   │   │   │   ├── useTelegramSetup.ts
│   │   │   │   ├── useWorkerAssignments.test.ts
│   │   │   │   └── useWorkerAssignments.ts
│   │   │   ├── utils/
│   │   │   │   ├── availableMaterials.test.ts
│   │   │   │   ├── availableMaterials.ts
│   │   │   │   ├── bookingClient.ts
│   │   │   │   ├── bookingHistory.test.ts
│   │   │   │   ├── bookingSearch.test.ts
│   │   │   │   ├── bookingSearch.ts
│   │   │   │   ├── clientHistory.ts
│   │   │   │   ├── complaints.ts
│   │   │   │   ├── date.ts
│   │   │   │   ├── moneySplit.test.ts
│   │   │   │   ├── moneySplit.ts
│   │   │   │   ├── useVisualViewport.ts
│   │   │   │   ├── validation.test.ts
│   │   │   │   └── validation.ts
│   │   │   ├── api.test.ts
│   │   │   ├── api.ts
│   │   │   └── App.tsx
│   │   ├── styles/
│   │   │   ├── fonts.css
│   │   │   ├── index.css
│   │   │   ├── tailwind.css
│   │   │   ├── theme.css
│   │   │   └── tokens.css
│   │   └── main.tsx
│   ├── tests/
│   │   └── owner_finance_browser.py
│   ├── .env.example
│   ├── ATTRIBUTIONS.md
│   ├── eslint.config.mjs
│   ├── index.html
│   ├── package.json
│   ├── postcss.config.mjs
│   ├── README.md
│   ├── tsconfig.json
│   └── vite.config.ts
├── native/
│   └── electron/
│       ├── src/
│       │   ├── main.js
│       │   └── url-policy.js
│       ├── test/
│       │   └── url-policy.test.js
│       ├── install-run.bat
│       └── package.json
├── postman/
│   ├── environments/
│   │   └── New Environment.environment.yaml
│   └── globals/
│       └── workspace.globals.yaml
├── scripts/
│   ├── assert-safe-for-tunnel.ps1
│   ├── generate_project_map.py
│   ├── install-tunnel-watchdog-task.ps1
│   ├── repair_source_mojibake.py
│   ├── run-backend-local.bat
│   ├── run-backend-local.ps1
│   ├── run-bot-polling.bat
│   ├── run-tunnel-watchdog.ps1
│   ├── start-project-map-watch.vbs
│   ├── start-tunnel-watchdog.bat
│   ├── start_localhostrun_tunnel.cmd
│   ├── start_pinggy_tunnel.cmd
│   └── watch-project-map.bat
├── Showcase/
│   ├── guidelines/
│   │   └── Guidelines.md
│   ├── src/
│   │   ├── app/
│   │   │   ├── components/
│   │   │   │   ├── figma/
│   │   │   │   │   └── ImageWithFallback.tsx
│   │   │   │   ├── ui/
│   │   │   │   │   └── (48 shadcn/ui-файлов — не индексируются)
│   │   │   │   ├── BookingSection.tsx
│   │   │   │   ├── Footer.tsx
│   │   │   │   ├── GallerySection.tsx
│   │   │   │   ├── HeroSection.tsx
│   │   │   │   ├── Navbar.tsx
│   │   │   │   ├── PricingSection.tsx
│   │   │   │   ├── ServiceSearchInput.tsx
│   │   │   │   ├── ServicesSection.tsx
│   │   │   │   └── TestimonialsSection.tsx
│   │   │   └── App.tsx
│   │   ├── styles/
│   │   │   ├── fonts.css
│   │   │   ├── globals.css
│   │   │   ├── index.css
│   │   │   ├── tailwind.css
│   │   │   └── theme.css
│   │   └── main.tsx
│   ├── ATTRIBUTIONS.md
│   ├── default_shadcn_theme.css
│   ├── index.html
│   ├── package.json
│   ├── pnpm-workspace.yaml
│   ├── postcss.config.mjs
│   ├── README.md
│   └── vite.config.ts
├── training/
│   └── frontend/
│       ├── guidelines/
│       │   └── Guidelines.md
│       ├── public/
│       │   └── google2855e110d983d030.html
│       ├── src/
│       │   ├── app/
│       │   │   ├── components/
│       │   │   │   ├── admin/
│       │   │   │   │   ├── AdminApp.tsx
│       │   │   │   │   └── ContentEditor.tsx
│       │   │   │   ├── client/
│       │   │   │   │   └── ClientApp.tsx
│       │   │   │   ├── figma/
│       │   │   │   │   └── ImageWithFallback.tsx
│       │   │   │   ├── help/
│       │   │   │   │   └── HelpDemoApp.tsx
│       │   │   │   ├── landing/
│       │   │   │   │   ├── Contact.tsx
│       │   │   │   │   ├── Footer.tsx
│       │   │   │   │   ├── Hero.tsx
│       │   │   │   │   ├── LandingPage.tsx
│       │   │   │   │   ├── Navbar.tsx
│       │   │   │   │   ├── Pricing.tsx
│       │   │   │   │   ├── Services.tsx
│       │   │   │   │   ├── StudioInfo.tsx
│       │   │   │   │   ├── Testimonials.tsx
│       │   │   │   │   ├── Works.tsx
│       │   │   │   │   └── WorksPage.tsx
│       │   │   │   ├── owner/
│       │   │   │   │   ├── _OwnerApp.work.bak.tsx
│       │   │   │   │   ├── DepositPanel.tsx
│       │   │   │   │   └── OwnerApp.tsx
│       │   │   │   ├── shared/
│       │   │   │   │   ├── TrainingAssistant/
│       │   │   │   │   │   ├── assistantScript.ts
│       │   │   │   │   │   ├── tourTypes.ts
│       │   │   │   │   │   └── TrainingAssistant.tsx
│       │   │   │   │   ├── Atmosfera.tsx
│       │   │   │   │   ├── AttendanceTable.tsx
│       │   │   │   │   ├── EmptyState.tsx
│       │   │   │   │   ├── ServiceSearchInput.tsx
│       │   │   │   │   ├── ServiceSearchSelect.tsx
│       │   │   │   │   ├── Skeleton.tsx
│       │   │   │   │   └── SourceBadge.tsx
│       │   │   │   ├── ui/
│       │   │   │   │   └── (48 shadcn/ui-файлов — не индексируются)
│       │   │   │   └── worker/
│       │   │   │       ├── WorkerApp.tsx
│       │   │   │       └── WorkerCalendar.tsx
│       │   │   ├── constants/
│       │   │   │   └── referralSources.ts
│       │   │   ├── context/
│       │   │   │   └── AppContext.tsx
│       │   │   ├── hooks/
│       │   │   │   ├── useTelegramBackButton.ts
│       │   │   │   └── useTelegramMainButton.ts
│       │   │   ├── mocks/
│       │   │   │   └── trainingStubs.ts
│       │   │   ├── utils/
│       │   │   │   ├── complaints.ts
│       │   │   │   ├── date.ts
│       │   │   │   ├── useVisualViewport.ts
│       │   │   │   └── validation.ts
│       │   │   ├── api.ts
│       │   │   └── App.tsx
│       │   ├── imports/
│       │   │   └── pasted_text/
│       │   │       └── telegram-webapp-design.txt
│       │   ├── styles/
│       │   │   ├── fonts.css
│       │   │   ├── index.css
│       │   │   ├── tailwind.css
│       │   │   └── theme.css
│       │   └── main.tsx
│       ├── .env.example
│       ├── .env.production
│       ├── .gitignore
│       ├── ATTRIBUTIONS.md
│       ├── index.html
│       ├── package.json
│       ├── postcss.config.mjs
│       ├── README.md
│       ├── vercel.json
│       └── vite.config.ts
├── .dockerignore
├── .editorconfig
├── .git
├── .gitignore
├── .pre-commit-config.yaml
├── .python-version
├── .vercelignore
├── AGENTS.md
├── amvera.yml
├── app.py
├── AUDIT_REPORT.md
├── booking.status
├── DEPLOY_AMVERA.md
├── DEPLOY_RENDER_SUPABASE.md
├── DEPLOY_VERCEL.md
├── Dockerfile
├── REDESIGN_PLAN.md
├── render.yaml
├── requirements.txt
├── start-native.bat
├── task.id
├── task.status
└── vercel.json
```

## Backend (Python)

### backend/app/__init__.py (1 строк)

### backend/app/audit_log.py (44 строк)

Классы и функции (1):

- `log_actiondef log_action( db: Session, *, action: str, session_data: dict | None = None, actor_id: str = "", actor_role: str = "", object_type: str | None = None, object_id: str | None = Non` (стр. 17)

### backend/app/authz.py (42 строк)

Классы и функции (1):

- `authorize_roledef authorize_role(session_data: dict | None, allowed: set[str], *, action: str) -> None: """Проверить роль; в permissive-режиме — только залогировать и разрешить.""" from .config ` (стр. 21)

### backend/app/complaints.py (102 строк)

Классы и функции (9):

- `class ComplaintStatus: active_count: int reduction_active: bool reduction_until: datetime | None effective_percent: floa` (стр. 16)
- `as_utcdef as_utc(value: datetime) -> datetime: if value.tzinfo is None: return value.replace(tzinfo=UTC) return value.astimezone(UTC)` (стр. 23)
- `clamp_worker_percentdef clamp_worker_percent(value: float) -> float: return max(0, min(float(value), WORKER_MAX_PERCENT))` (стр. 29)
- `complaint_active_untildef complaint_active_until(created_at: datetime) -> datetime: return as_utc(created_at) + timedelta(days=COMPLAINT_DURATION_DAYS)` (стр. 33)
- `complaint_end_atdef complaint_end_at(complaint: Any) -> datetime: revoked_at = getattr(complaint, "revoked_at", None) if revoked_at is not None: return as_utc(revoked_at) active_until = getattr(co` (стр. 37)
- `complaint_is_active_atdef complaint_is_active_at(complaint: Any, at: datetime | None = None) -> bool: current = as_utc(at or datetime.now(UTC)) starts_at = as_utc(complaint.created_at) ends_at = complai` (стр. 47)
- `complaint_status_for_percentdef complaint_status_for_percent( base_percent: float, complaints: Iterable[Any], *, at: datetime | None = None,` (стр. 54)
- `parse_booking_datetimedef parse_booking_datetime(date_value: str, time_value: str) -> datetime | None: try: parsed = datetime.strptime(f"{date_value} {time_value}", "%d.%m.%Y %H:%M") except ValueError: ` (стр. 80)
- `adjusted_booking_percentdef adjusted_booking_percent( assigned_percent: float, complaints: Iterable[Any], *, date_value: str, time_value: str, fallback: datetime | None = None,` (стр. 88)

### backend/app/config.py (316 строк)

Классы и функции (11):

- `class Settings: app_name: str environment: str is_production: bool app_secret: str telegram_bot_token: str | None webapp` (стр. 34)
- `_parse_booldef _parse_bool(raw: str | None, default: bool) -> bool: if raw is None: return default return raw.strip().lower() in {"1", "true", "yes", "on"}` (стр. 71)
- `_parse_positive_intdef _parse_positive_int(name: str, raw: str | None, default: int) -> int: try: value = int(raw) if raw is not None else default except ValueError as exc: raise RuntimeError(f"{name` (стр. 77)
- `_parse_telegram_delivery_modedef _parse_telegram_delivery_mode(raw: str | None) -> str: value = (raw or "polling").strip().lower() if value not in {"polling", "webhook"}: raise ValueError("TELEGRAM_DELIVERY_MO` (стр. 87)
- `_normalize_webhook_pathdef _normalize_webhook_path(raw: str | None) -> str: value = (raw or "/api/telegram/webhook").strip() or "/api/telegram/webhook" if not value.startswith("/"):` (стр. 94)
- `_normalize_database_urldef _normalize_database_url(raw: str) -> str: if raw.startswith("postgres://"):` (стр. 101)
- `_normalize_environmentdef _normalize_environment() -> tuple[str, bool]: raw = ( os.getenv("APP_ENV") or os.getenv("ENVIRONMENT") or os.getenv("VERCEL_ENV") or "development" ).strip().lower() aliases = {` (стр. 109)
- `_parse_cors_originsdef _parse_cors_origins(raw: str, *, strong_environment: bool) -> tuple[str, ...]: origins = tuple(dict.fromkeys(origin.strip().rstrip("/") for origin in raw.split(",") if origin.s` (стр. 126)
- `_parse_permanent_telegram_ownersdef _parse_permanent_telegram_owners(raw: str | None) -> tuple[tuple[str, str, str, str], ...]: if not raw: return () try: items = json.loads(raw) except json.JSONDecodeError as ex` (стр. 143)
- `_parse_creator_telegram_idsdef _parse_creator_telegram_ids(raw: str | None) -> tuple[str, ...]: """Разрешённые Telegram id создателя. Пустая строка -> пусто (выключено). Список намеренно вынесен в конфигурац` (стр. 186)
- `get_settingsdef get_settings() -> Settings: PERSISTENT_DATA_DIR.mkdir(parents=True, exist_ok=True) environment, is_production = _normalize_environment() strong_environment = environment in _ST` (стр. 208)

### backend/app/date_utils.py (36 строк)

Классы и функции (3):

- `parse_dmydef parse_dmy(value: str) -> date: """Strictly parse a real DD.MM.YYYY calendar date.""" if not isinstance(value, str):` (стр. 6)
- `parse_date_paramdef parse_date_param(value: str) -> date: """Accept strict DD.MM.YYYY or ISO YYYY-MM-DD query dates.""" try: return parse_dmy(value) except ValueError: parsed = date.fromisoformat(` (стр. 23)
- `validate_rangedef validate_range(date_from: date, date_to: date) -> None: if date_from > date_to: raise ValueError("date_from must not be after date_to")` (стр. 34)

### backend/app/error_notifier.py (422 строк)

Классы и функции (28):

- `_env_booldef _env_bool(name: str, default: bool) -> bool: raw = (os.getenv(name) or "").strip().lower() if not raw: return default return raw in {"1", "true", "yes", "on"}` (стр. 48)
- `_env_intdef _env_int(name: str, default: int, minimum: int) -> int: try: value = int((os.getenv(name) or "").strip()) except ValueError: return default return max(minimum, value)` (стр. 55)
- `class _NotifierState: """Общее состояние throttle'а (потокобезопасное через RLock).""" def __init__(self) -> None: self.` (стр. 63)
- `_NotifierState.__init__def __init__(self) -> None: self.lock = threading.RLock() self.last_sent_by_fingerprint: dict[str, float] = {} self.sent_timestamps: deque[float] = deque() self.no_recipient_warned` (стр. 66)
- `_reset_state_for_testsdef _reset_state_for_tests() -> None: global _state _state = _NotifierState()` (стр. 76)
- `_cooldown_secondsdef _cooldown_seconds() -> int: return _env_int("ERROR_NOTIFY_COOLDOWN_SECONDS", 600, minimum=1)` (стр. 81)
- `_max_messages_per_hourdef _max_messages_per_hour() -> int: return _env_int("ERROR_NOTIFY_MAX_PER_HOUR", 30, minimum=1)` (стр. 85)
- `_enableddef _enabled() -> bool: return _env_bool("ERROR_NOTIFY_ENABLED", True)` (стр. 89)
- `_is_own_recorddef _is_own_record(record: logging.LogRecord) -> bool: name = record.name or "" return any( name == own or name.startswith(f"{own}.") for own in _OWN_LOGGER_NAMES )` (стр. 93)
- `_fetch_owner_chat_idsdef _fetch_owner_chat_ids() -> list[str]: """Получатель ошибок: только создатель (primary owner) с привязанным Telegram.""" db = SessionLocal() try: rows = db.execute( select(Staff` (стр. 100)
- `_send_via_botdef _send_via_bot(chat_id: str, text: str) -> None: """Ленивый импорт, чтобы избежать циклического импорта с bot.py.""" try: from backend.bot import send_telegram_message except Im` (стр. 125)
- `_truncatedef _truncate(text: str, limit: int) -> str: if len(text) <= limit: return text return text[: max(limit - 20, 0)].rstrip() + "\n…[сообщение обрезано]"` (стр. 134)
- `_redact_piidef _redact_pii(text: str) -> str: """Маскирует телефоны/длинные id/токены перед отправкой в Telegram-чат и логи. Нотификатор уходит в сторонний мессенджер с историей — телефоны кл` (стр. 152)
- `_NotifierState._mask_long_digitsdef _mask_long_digits(m: re.Match) -> str: start = m.start() open_idx = redacted.rfind("[", 0, start) if open_idx != -1 and "]" not in redacted[open_idx:start]: return m.group(0) r` (стр. 168)
- `_build_messagedef _build_message( *, kind: str, context: str, error_type: str, message: str, where: str, tb_text: str,` (стр. 179)
- `_exception_wheredef _exception_where(exc: BaseException) -> str: frames = traceback.extract_tb(exc.__traceback__) if not frames: return "" last = frames[-1] filename = os.path.basename(last.filena` (стр. 209)
- `_exception_fingerprintdef _exception_fingerprint(exc: BaseException) -> str: frames = traceback.extract_tb(exc.__traceback__) site = f"{frames[-1].filename}:{frames[-1].lineno}" if frames else "unknown"` (стр. 218)
- `_log_record_fingerprintdef _log_record_fingerprint(record: logging.LogRecord) -> str: return f"log:{record.name}:{record.funcName}:{record.lineno}"` (стр. 228)
- `_dispatch_lockeddef _dispatch_locked(state: _NotifierState, text: str, fingerprint: str) -> bool: """Отправка текста владельцам. Вызывать под state.lock.""" try: chat_ids = _fetch_owner_chat_ids()` (стр. 232)
- `_throttle_check_lockeddef _throttle_check_locked(state: _NotifierState, fingerprint: str) -> str | None: """Возвращает причину подавления или None, если можно отправлять.""" now_monotonic = time.monoton` (стр. 285)
- `_submitdef _submit(*, fingerprint: str, message: str) -> bool: if not _enabled():` (стр. 301)
- `notify_exceptiondef notify_exception(exc: BaseException, *, context: str = "") -> bool: """Отправить исключение владельцам в Telegram. Никогда не бросает.""" try: frames = traceback.extract_tb(exc` (стр. 313)
- `notify_error_messagedef notify_error_message(message: str, *, context: str = "", source: str = "") -> bool: """Отправить произвольный текст ошибки владельцам в Telegram.""" try: fingerprint_source = f` (стр. 337)
- `class TelegramErrorNotifyHandler(logging.Handler):` (стр. 359)
- `TelegramErrorNotifyHandler.__init__def __init__(self, level: int = logging.ERROR) -> None: super().__init__(level=level)` (стр. 362)
- `TelegramErrorNotifyHandler.emitdef emit(self, record: logging.LogRecord) -> None: if _is_own_record(record):` (стр. 365)
- `install_error_notifyingdef install_error_notifying() -> None: """Идемпотентно подключает logging-handler к корневому логгеру. Проверка по имени класса (а не по флагу модуля): тесты выгружают и заново имп` (стр. 392)
- `unhandled_exception_handlerasync def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse: """FastAPI/Starlette handler для несловленных исключений (HTTP 500).""" notify_exception(ex` (стр. 407)

### backend/app/exports.py (3827 строк)

Классы и функции (57):

- `_money2def _money2(value: object) -> float: """Деньги до копеек через Decimal (P2-20). round() даёт банковское округление и копит float-дрейф при суммировании — в xlsx-отчётах суммы расхо` (стр. 22)
- `class ExportMetric: label: str value: str @dataclass(frozen=True)` (стр. 146)
- `class OwnerExportData: owner_name: str company_name: str generated_at: datetime period_from: str period_to: str …` (стр. 158)
- `class GeneratedExport: file_name: str media_type: str content: bytes telegram_caption: str ReportPeriod = Literal["daily` (стр. 200)
- `class OwnerSummaryReport: title: str message: str piggy_summary: str = "" @dataclass(frozen=True)` (стр. 224)
- `class OwnerSummaryContext: company_name: str generated_at: datetime period: ReportPeriod segment: ReportSegment period_l` (стр. 237)
- `class OwnerSummaryExportData: owner_name: str company_name: str title: str generated_at: datetime period_label: str …` (стр. 261)
- `build_owner_summary_reportdef build_owner_summary_report( *, company_name: str, bookings: list[Booking], services: list[Service], expenses: list[Expense] | None = None, incomes: list[Income] | None = None, ` (стр. 301)
- `OwnerSummaryExportData._in_perioddef _in_period(date_str: str) -> bool: return in_piggy_period(date_str, start, end)` (стр. 370)
- `build_owner_summary_exportdef build_owner_summary_export( *, owner: StaffUser, company_name: str, bookings: list[Booking], services: list[Service], penalties: list[Penalty] | None = None, piggy_transactions` (стр. 526)
- `prepare_owner_summary_exportdef prepare_owner_summary_export( *, company_name: str, bookings: list[Booking], services: list[Service], penalties: list[Penalty] | None, period: ReportPeriod, segment: ReportSegm` (стр. 558)
- `render_owner_summary_exportdef render_owner_summary_export( data: OwnerSummaryExportData, owner: StaffUser, period: ReportPeriod, segment: ReportSegment,` (стр. 593)
- `_build_owner_summary_contextdef _build_owner_summary_context( *, company_name: str, bookings: list[Booking], services: list[Service], period: ReportPeriod, segment: ReportSegment, now: datetime | None = None,` (стр. 635)
- `_summary_headerdef _summary_header(context: OwnerSummaryContext) -> str: return f"{context.company_name}\n{context.title}\nПериод: {context.period_label}"` (стр. 719)
- `_build_owner_summary_export_datadef _build_owner_summary_export_data( *, owner_name: str, context: OwnerSummaryContext, services: list[Service] | None = None, penalties: list[Penalty] | None = None, db: Session |` (стр. 727)
- `_summary_period_boundsdef _summary_period_bounds(period: ReportPeriod, current: datetime) -> tuple[datetime, datetime, str]: end_at = current.replace(hour=0, minute=0, second=0, microsecond=0) + timedel` (стр. 1595)
- `_summary_period_labeldef _summary_period_label(period_start: datetime, period_end: datetime) -> str: last_day = period_end - timedelta(days=1) if period_start.date() == last_day.date():` (стр. 1613)
- `_booking_matches_segmentdef _booking_matches_segment(booking: Booking, service: Service | None, segment: ReportSegment) -> bool: if service is not None and service.resource_group: return service.resource_` (стр. 1627)
- `build_owner_exportdef build_owner_export( *, kind: ExportKind, owner: StaffUser, company_name: str, bookings: list[Booking], expenses: list[Expense], penalties: list[Penalty], workers: list[StaffUse` (стр. 1655)
- `build_piggy_bank_exportdef build_piggy_bank_export( *, company_name: str, piggy_transactions: list[PiggyBankTransaction], date_from: str | None = None, date_to: str | None = None, resource_group: str | N` (стр. 1761)
- `OwnerSummaryExportData._sort_keydef _sort_key(tx: PiggyBankTransaction) -> tuple[date, datetime]: min_aware = datetime.min.replace(tzinfo=generated.tzinfo) tx_created = ( _as_local_datetime(tx.created_at, generat` (стр. 1793)
- `OwnerSummaryExportData._period_sumdef _period_sum(predicate: Any) -> Decimal: return sum((_dec_money(t.amount) for t in period_txs if predicate(t)), Decimal(0))` (стр. 1810)
- `OwnerSummaryExportData.moneydef money(value: Decimal | float) -> str: return _money_text(value) + " ₽"` (стр. 1840)
- `OwnerSummaryExportData.signeddef signed(value: Decimal | float) -> str: return ("+" if value >= 0 else "") + money(value)` (стр. 1843)
- `OwnerSummaryExportData._month_bucketsdef _month_buckets(start: date, end: date) -> list[tuple[str, date, date]]: buckets: list[tuple[str, date, date]] = [] year, month = start.year, start.month while (year, month) <= ` (стр. 1863)
- `OwnerSummaryExportData._week_bucketsdef _week_buckets(start: date, end: date) -> list[tuple[str, date, date]]: buckets: list[tuple[str, date, date]] = [] week_start = start - timedelta(days=(start.weekday() - 5) % 7)` (стр. 1875)
- `OwnerSummaryExportData._bucket_metricsdef _bucket_metrics(txs: list[PiggyBankTransaction]) -> dict[str, float]: metrics: dict[str, float] = { "count": 0, "deposits": 0.0, "repayments": 0.0, "deposit_returns": 0.0, "adj` (стр. 1886)
- `OwnerSummaryExportData._comparison_rowsdef _comparison_rows( buckets: list[tuple[str, date, date]],` (стр. 1937)
- `OwnerSummaryExportData._comparison_headersdef _comparison_headers( period_label_ru: str, start_label: str, end_label: str, delta_label: str,` (стр. 2105)
- `OwnerSummaryExportData._append_comparison_sheetdef _append_comparison_sheet(title: str, headers: list[str], rows: list[list[Any]]) -> None: _append_sheet(workbook, title, headers, rows, currency_cols=comparison_currency_cols) i` (стр. 2137)
- `_build_export_datadef _build_export_data( *, owner: StaffUser, company_name: str, bookings: list[Booking], expenses: list[Expense], penalties: list[Penalty], workers: list[StaffUser], stock_items: l` (стр. 2196)
- `OwnerSummaryExportData._is_fixed_bookingdef _is_fixed_booking(booking: Booking) -> bool: # привязка строго по названию — "подготовка к полировке" всегда фиксированная if is_fixed_master_service(booking.service):` (стр. 2289)
- `OwnerSummaryExportData._piggy_sort_keydef _piggy_sort_key(tx: PiggyBankTransaction) -> tuple[datetime, datetime]: min_aware = datetime.min.replace(tzinfo=generated_at.tzinfo) tx_created = _as_local_datetime(tx.created_` (стр. 2781)
- `_render_excel_reportdef _render_excel_report(data: OwnerExportData) -> bytes: workbook = Workbook() summary = workbook.active summary.title = "Сводка" summary.merge_cells("A1:D1") summary["A1"] = _neu` (стр. 2900)
- `_render_owner_summary_excel_reportdef _render_owner_summary_excel_report(data: OwnerSummaryExportData) -> bytes: workbook = Workbook() summary = workbook.active summary.title = "Сводка" summary.merge_cells("A1:D1")` (стр. 2976)
- `_neutralize_xlsx_valuedef _neutralize_xlsx_value(value: Any) -> Any: if not isinstance(value, str):` (стр. 3173)
- `_append_sheetdef _append_sheet(workbook: Workbook, title: str, headers: list[str], rows: list[list[Any]], *, currency_cols: set[int] | None = None) -> None: sheet = workbook.create_sheet(title)` (стр. 3181)
- `_render_pdf_reportdef _render_pdf_report(data: OwnerExportData) -> bytes: buffer = io.BytesIO() font_name = _pdf_font_name() styles = getSampleStyleSheet() title_style = ParagraphStyle("OwnerTitle",` (стр. 3205)
- `_pdf_sectiondef _pdf_section(story: list[Any], section_style: ParagraphStyle, font_name: str, title: str, headers: list[str], rows: list[list[Any]]) -> None: story.append(Paragraph(title, sect` (стр. 3295)
- `_pdf_tabledef _pdf_table(rows: list[list[Any]], font_name: str, header_color: str = "#0E1624") -> LongTable: normalized = [[Paragraph(_escape(str(cell)), _pdf_cell_style(font_name)) for cell` (стр. 3311)
- `_format_rowsdef _format_rows(rows: list[list[Any]], *, currency_cols: set[int]) -> list[list[Any]]: formatted: list[list[Any]] = [] for row in rows: next_row = [] for index, value in enumerate` (стр. 3351)
- `_style_headingdef _style_heading(sheet, *cells: str) -> None: if cells: sheet[cells[0]].font = Font(size=16, bold=True, color="0B1226") for cell_name in cells[1:]: sheet[cell_name].font = Font(s` (стр. 3381)
- `_style_tabledef _style_table( sheet, header_row: int, start_row: int, end_row: int, end_col: int, *, currency_cols: set[int] | None = None,` (стр. 3395)
- `_autosizedef _autosize(sheet) -> None: for column in sheet.columns: letter = get_column_letter(column[0].column) max_length = 0 for cell in column: max_length = max(max_length, len("" if ce` (стр. 3447)
- `_pdf_font_namedef _pdf_font_name() -> str: candidates = [ str(Path(__file__).resolve().parent / "assets" / "fonts" / "NotoSans-Regular.ttf"), os.getenv("OWNER_EXPORT_FONT_PATH", ""), "C:/Windows` (стр. 3467)
- `_pdf_cell_styledef _pdf_cell_style(font_name: str) -> ParagraphStyle: return ParagraphStyle("OwnerExportCell", fontName=font_name, fontSize=7.5, leading=9, textColor=colors.HexColor("#111827"))` (стр. 3517)
- `_booking_datetimedef _booking_datetime(booking: Booking) -> datetime | None: raw = f"{booking.date} {booking.time}".strip() for fmt in ("%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"):` (стр. 3525)
- `_booking_sort_keydef _booking_sort_key(booking: Booking) -> tuple[datetime, datetime]: local_now = datetime.now().astimezone() booking_dt = _booking_datetime(booking) primary = _as_local_datetime(b` (стр. 3545)
- `_as_local_datetimedef _as_local_datetime(value: datetime, reference: datetime) -> datetime: target_tz = reference.tzinfo if value.tzinfo is None: return value.replace(tzinfo=target_tz) return value.` (стр. 3561)
- `_parse_date_for_sortdef _parse_date_for_sort(value: str) -> datetime: for fmt in ("%d.%m.%Y", "%Y-%m-%d"):` (стр. 3575)
- `_format_datetimedef _format_datetime(value: datetime | None) -> str: if value is None: return "" return value.astimezone().strftime("%d.%m.%Y %H:%M") if value.tzinfo is not None else value.strftim` (стр. 3593)
- `_money_textdef _money_text(value: float | Decimal) -> str: amount = _dec_money(value) return (f"{amount:,.2f}" if amount % 1 else f"{amount:,.0f}").replace(",", " ")` (стр. 3605)
- `_format_moneydef _format_money(value: float | Decimal) -> str: return _money_text(value) + " руб."` (стр. 3610)
- `_escapedef _escape(value: str) -> str: return escape(value).replace("\n", "<br/>")` (стр. 3614)
- `build_deposit_exportdef build_deposit_export( db: Any, client: Client, overview: Any,` (стр. 3627)
- `OwnerSummaryExportData.moneydef money(value: float) -> str: return f"{float(value):,.0f} ₽".replace(",", " ")` (стр. 3642)
- `build_deposit_export_alldef build_deposit_export_all( db: Any, *, date_from: str | None = None, date_to: str | None = None,` (стр. 3727)

### backend/app/finance.py (56 строк)

Классы и функции (4):

- `moneydef money(value: object) -> Decimal: """Convert through text and round monetary values consistently.""" return Decimal(str(value or 0)).quantize(MONEY_QUANTUM, rounding=ROUND_HALF_` (стр. 10)
- `money_intdef money_int(value: object) -> int: return int(money(value).quantize(Decimal(1), rounding=ROUND_HALF_UP))` (стр. 15)
- `prorated_monthly_salarydef prorated_monthly_salary(monthly_salary: object, date_from: date, date_to: date) -> Decimal: """Prorate a monthly salary over inclusive calendar dates, month by month.""" if dat` (стр. 19)
- `salary_base_for_perioddef salary_base_for_period( monthly_salary: object, date_from: date, date_to: date, *, period: str, today: date | None = None,` (стр. 36)

### backend/app/finance_sync.py (86 строк)

Классы и функции (2):

- `is_piggy_budget_expensedef is_piggy_budget_expense(expense: Expense) -> bool: """Обычный расход бюджета, без ЗП и материалов, уже учтённых в заказе.""" return ( expense.deleted_at is None and not expense` (стр. 19)
- `sync_expense_piggy_transactiondef sync_expense_piggy_transaction(db: Session, expense: Expense) -> None: """Keep the single piggy transaction linked to an expense in sync. Два вида связанных транзакций: - mirro` (стр. 28)

### backend/app/frontend_assets.py (57 строк)

Классы и функции (3):

- `_prefers_gzipdef _prefers_gzip(headers: Headers) -> bool: quality = {} for entry in ",".join(headers.getlist("accept-encoding")).lower().split(","):` (стр. 16)
- `class FrontendAssets(StaticFiles):` (стр. 33)
- `FrontendAssets.get_responseasync def get_response(self, path: str, scope: Scope) -> Response: asset = Path(path) suffix = asset.suffix headers = Headers(scope=scope) response = None if suffix in _TEXT_TYPES ` (стр. 34)

### backend/app/google_calendar.py (2040 строк)

Классы и функции (75):

- `_appsetting_modeldef _appsetting_model(): """Ленивый импорт модели AppSetting (обход циклических зависимостей).""" global _AppSetting if _AppSetting is None: from .models import AppSetting _AppSett` (стр. 70)
- `_secrets_cipherdef _secrets_cipher(): import base64 from cryptography.fernet import Fernet from cryptography.hazmat.primitives import hashes from cryptography.hazmat.primitives.kdf.hkdf import HK` (стр. 88)
- `_encrypt_secret_payloaddef _encrypt_secret_payload(value: dict[str, Any]) -> dict[str, Any]: try: import json token = _secrets_cipher().encrypt( json.dumps(value, ensure_ascii=False).encode("utf-8") ) re` (стр. 107)
- `_decrypt_secret_payloaddef _decrypt_secret_payload(value: Any) -> dict[str, Any]: if not isinstance(value, dict):` (стр. 120)
- `is_configureddef is_configured(settings: Settings, db: Any = None) -> bool: """True, если заданы учётные данные Google Calendar. Учётные данные берутся из БД (заполняются владельцем через UI), ` (стр. 138)
- `load_credentialsdef load_credentials(db: Any) -> dict[str, Any]: """Вернуть учётные данные OAuth-клиента из БД или пустой dict. Владелец может ввести client_id/secret прямо в интерфейсе настроек (` (стр. 148)
- `save_credentialsdef save_credentials(db: Any, credentials: dict[str, Any]) -> None: """Сохранить учётные данные OAuth-клиента (upsert).""" AppSetting = _appsetting_model() row = db.get(AppSetting,` (стр. 161)
- `clear_credentialsdef clear_credentials(db: Any) -> None: """Удалить сохранённые в БД учётные данные OAuth-клиента.""" AppSetting = _appsetting_model() row = db.get(AppSetting, GOOGLE_CALENDAR_CREDE` (стр. 174)
- `_default_connectiondef _default_connection(tokens: dict[str, Any] | None = None) -> dict[str, Any]: """Шаблон подключения владельца.""" return { "id": OWNER_CONNECTION_ID, "name": "Владелец", "email"` (стр. 188)
- `_read_legacy_tokensdef _read_legacy_tokens(db: Any) -> dict[str, Any]: """Токены из старого ключа google_calendar_tokens (до мультиподключения).""" AppSetting = _appsetting_model() row = db.get(AppSe` (стр. 200)
- `_read_connectionsdef _read_connections(db: Any) -> list[dict[str, Any]]: """Прочитать список подключений (полные dict с токенами). Совместимость: если ключ подключений отсутствует/пуст, но есть leg` (стр. 212)
- `_write_connectionsdef _write_connections(db: Any, connections: list[dict[str, Any]]) -> None: """Сохранить весь список подключений (upsert) и завершить legacy-миграцию. Ключи с префиксом "_" (служеб` (стр. 237)
- `get_connectiondef get_connection(db: Any, connection_id: str) -> dict[str, Any] | None: """Полное подключение по id (с токенами) или None.""" for conn in _read_connections(db):` (стр. 262)
- `list_connectionsdef list_connections(db: Any) -> list[dict[str, Any]]: """Публичный список подключений (без токенов) — для UI владельца.""" return [ { "id": str(conn.get("id") or ""), "name": str(` (стр. 270)
- `upsert_connectiondef upsert_connection(db: Any, connection: dict[str, Any]) -> None: """Добавить подключение или обновить существующее (по полю id).""" connections = _read_connections(db) conn_id =` (стр. 283)
- `delete_connectiondef delete_connection(db: Any, connection_id: str) -> bool: """Удалить одно подключение. True, если оно существовало.""" connections = _read_connections(db) remaining = [c for c in` (стр. 296)
- `_usable_connectionsdef _usable_connections(db: Any) -> list[dict[str, Any]]: """Подключения, готовые к запросам (есть refresh_token).""" return [ conn for conn in _read_connections(db) if isinstance(` (стр. 306)
- `_persist_dirty_connectionsdef _persist_dirty_connections(db: Any, connections: list[dict[str, Any]]) -> None: """Сохранить подключения с изменёнными токенами/sync_token (маркер _dirty). Маркер ставится при ` (стр. 315)
- `create_invitedef create_invite(db: Any, label: str, state: str) -> dict[str, Any]: """Запомнить приглашение: state OAuth-ссылки -> имя приглашённого.""" invite = { "state": state, "label": labe` (стр. 331)
- `_invite_is_freshdef _invite_is_fresh(invite: dict[str, Any]) -> bool: raw = invite.get("created_at") if not isinstance(raw, str) or not raw: return False try: created = datetime.fromisoformat(raw)` (стр. 362)
- `consume_invitedef consume_invite(db: Any, state: str) -> dict[str, Any] | None: """Найти приглашение по state и удалить его (одноразовое, TTL 24 ч).""" AppSetting = _appsetting_model() row = db.` (стр. 375)
- `clear_invitesdef clear_invites(db: Any) -> None: """Удалить все ожидающие приглашения (например, при полном отключении).""" AppSetting = _appsetting_model() row = db.get(AppSetting, GOOGLE_CALE` (стр. 403)
- `extract_account_emaildef extract_account_email(tokens: dict[str, Any] | None) -> str: """Email Google-аккаунта из id_token (JWT payload), если он есть. Scope email добавлен к запросу авторизации, поэто` (стр. 412)
- `_resolve_credsdef _resolve_creds( db: Any, settings: Settings, *, fallback_redirect_uri: str = "",` (стр. 429)
- `load_tokensdef load_tokens(db: Any) -> dict[str, Any]: """Вернуть OAuth-токены первого подключения или пустой dict. Совместимость: функция сохранена для старого кода/тестов — в мультиподключе` (стр. 461)
- `save_tokensdef save_tokens(db: Any, tokens: dict[str, Any]) -> None: """Сохранить OAuth-токены в первое подключение (создать при отсутствии). Совместимость со старым кодом: раньше токены лежа` (стр. 479)
- `clear_tokensdef clear_tokens(db: Any) -> None: """Отключить интеграцию полностью: удалить все подключения и состояние.""" AppSetting = _appsetting_model() for key in ( GOOGLE_CALENDAR_TOKENS_K` (стр. 494)
- `_is_token_revoked_errordef _is_token_revoked_error(exc: _GoogleApiError) -> bool: """True, если ошибка — истёкший/отозванный токен (нужен повторный OAuth). Google возвращает 400 invalid_grant с описанием` (стр. 518)
- `_disable_integration_on_revokeddef _disable_integration_on_revoked(db: Any, connection_id: str | None = None) -> None: """Отключить Google Calendar при отозванном токене. Если задан connection_id — удаляем тольк` (стр. 538)
- `_client_configdef _client_config(settings: Settings) -> dict[str, Any]: """Базовый client_config для построения OAuth-запросов.""" redirect_uri = settings.google_calendar_redirect_uri return { "` (стр. 565)
- `build_auth_urldef build_auth_url( settings: Settings, state: str, db: Any = None, *, fallback_redirect_uri: str = ""` (стр. 575)
- `exchange_codedef exchange_code( settings: Settings, code: str, db: Any = None, *, fallback_redirect_uri: str = ""` (стр. 597)
- `class _GoogleApiError(Exception):` (стр. 631)
- `_GoogleApiError.__init__def __init__( self, status: int, message: str = "", *, reason: str | None = None, details: str | None = None,` (стр. 639)
- `_google_error_from_responsedef _google_error_from_response(resp: Any) -> tuple[str | None, str | None]: """Извлечь (reason, details) из тела ошибки Google API, если возможно. Calendar API: {"error": {"reason` (стр. 653)
- `_refresh_access_tokendef _refresh_access_token( settings: Settings, tokens: dict[str, Any], db: Any = None` (стр. 677)
- `_calendar_requestdef _calendar_request( db: Any, settings: Settings, method: str, path: str, *, params: dict[str, Any] | None = None, body: dict[str, Any] | None = None, conn: dict[str, Any] | None` (стр. 702)
- `_source_labeldef _source_label(source: Any) -> str: """Подпись источника записи для Google-события.""" return SOURCE_LABELS.get(source or "", "CRM")` (стр. 768)
- `_booking_event_bodydef _booking_event_body(booking: Any, settings: Settings) -> dict[str, Any]: """Сформировать тело Google-события из записи Booking.""" from zoneinfo import ZoneInfo # type: ignore ` (стр. 773)
- `sync_booking_to_calendardef sync_booking_to_calendar( db: Any, settings: Settings, booking: Any, *, action: str = "upsert"` (стр. 823)
- `_connection_event_idsdef _connection_event_ids(booking: Any, connections: list[dict[str, Any]]) -> dict[str, str]: """Карта {connection_id: event_id} для записи. Совместимость: у записей, созданных до ` (стр. 868)
- `_sync_booking_to_calendar_impldef _sync_booking_to_calendar_impl( db: Any, settings: Settings, booking: Any, *, action: str` (стр. 888)
- `_load_sync_tokendef _load_sync_token(db: Any) -> str | None: """syncToken первого подключения (совместимость) или None.""" connections = _read_connections(db) if not connections: return None retur` (стр. 1024)
- `_save_sync_tokendef _save_sync_token(db: Any, sync_token: str | None) -> None: """Сохранить syncToken первого подключения (совместимость).""" connections = _read_connections(db) if not connections` (стр. 1032)
- `_set_connection_sync_tokendef _set_connection_sync_token(conn: dict[str, Any], sync_token: str | None) -> None: """Отметить syncToken подключения (сохранится через _persist_dirty).""" conn["sync_token"] = s` (стр. 1042)
- `last_sync_atdef last_sync_at(db: Any) -> str | None: """ISO-метка последней успешной обратной синхронизации или None.""" AppSetting = _appsetting_model() row = db.get(AppSetting, GOOGLE_CALEND` (стр. 1048)
- `_save_last_syncdef _save_last_sync(db: Any) -> None: AppSetting = _appsetting_model() row = db.get(AppSetting, GOOGLE_CALENDAR_LAST_SYNC_KEY) now = datetime.now(UTC).isoformat() if row is None: r` (стр. 1057)
- `_parse_google_datetimedef _parse_google_datetime(raw: str) -> datetime | None: """RFC3339 (dateTime или date) -> aware datetime, или None."""` (стр. 1069)
- `_event_start_enddef _event_start_end( event: dict[str, Any], settings: Settings` (стр. 1077)
- `_parse_event_descriptiondef _parse_event_description(description: Any) -> dict[str, str]: """Извлечь поля «Ключ: значение» из описания Google-события.""" fields: dict[str, str] = {} if not description: re` (стр. 1102)
- `_extract_plate_from_textdef _extract_plate_from_text(text: str) -> str: """Найти госномер в свободном тексте (или пустую строку). Сначала российские (авто + мото), затем иностранные. Иностранные распознаё` (стр. 1246)
- `_extract_phone_from_textdef _extract_phone_from_text(text: str) -> str: """Найти российский мобильный телефон в свободном тексте (или пустую строку). Перебор всех подстрок 10-11 цифр: соседние цифры (напр` (стр. 1270)
- `_extract_name_from_textdef _extract_name_from_text(text: str) -> str: """Найти имя клиента по словарю русских имён (или пустую строку).""" for token in re.findall(r"[А-ЯЁа-яё]+", text):` (стр. 1294)
- `_is_plausible_namedef _is_plausible_name(word: str) -> bool: """Подходит ли слово на роль имени клиента (кириллица, не служебное).""" if not re.fullmatch(r"[А-ЯЁа-яё]+", word):` (стр. 1303)
- `_extract_name_by_phone_neighborhooddef _extract_name_by_phone_neighborhood(text: str, phone: str) -> str: """Определить имя клиента по соседству с телефоном (или пустую строку). Когда у события есть свободный текст,` (стр. 1314)
- `_title_case_wordsdef _title_case_words(value: str) -> str: """Привести каждое слово к виду «С заглавной», сохранив аббревиатуры. «тойота камри» -> «Тойота Камри», «BMW x5» -> «BMW X5», «BMW» остане` (стр. 1339)
- `_extract_vehicle_from_textdef _extract_vehicle_from_text(text: str) -> str: """Найти марку и модель автомобиля в свободном тексте (или пустую строку).""" from .schemas import normalize_vehicle_name lowered ` (стр. 1353)
- `_normalize_for_matchdef _normalize_for_match(value: str) -> str: """Нижний регистр без «ё» и лишних пробелов — для сопоставления названий.""" return re.sub(r"\s+", " ", value.lower().replace("ё", "е")` (стр. 1391)
- `_match_service_in_textdef _match_service_in_text(service_names: list[str], text: str) -> str: """Найти услугу из каталога в тексте; вернуть пусто, если нет. Сопоставляем по префиксу названия услуги (от ` (стр. 1396)
- `_parse_event_text_loosedef _parse_event_text_loose(text: Any, service_names: list[str]) -> dict[str, str]: """Определить поля (госномер, телефон, имя, авто, услуга) из свободного текста. Данные могут идт` (стр. 1427)
- `class _CalendarPage: """Справочники нужны только при разборе одной страницы ответа Google.""" def __init__(self, db: Any` (стр. 1499)
- `_CalendarPage.__init__def __init__(self, db: Any) -> None: self.db = db` (стр. 1502)
- `_CalendarPage.service_namesdef service_names(self) -> list[str]: from .models import Service return [name for (name,) in self.db.query(Service.name).filter(Service.active.is_(True))]` (стр. 1506)
- `_CalendarPage.secondary_booking_idsdef secondary_booking_ids(self) -> dict[str, str]: from .models import Booking candidates = ( self.db.query(Booking.id, Booking.google_event_ids) .filter(Booking.google_event_ids.i` (стр. 1512)
- `_CalendarPage.booking_by_google_eventdef booking_by_google_event(self, event_id: str) -> Any | None: from .models import Booking # Основной идентификатор может появиться в ходе обработки этой же страницы. booking = se` (стр. 1529)
- `_event_updated_utcdef _event_updated_utc(event: dict[str, Any]) -> datetime | None: """Метка «когда событие последний раз правилось» (event.updated) в UTC.""" raw = event.get("updated") if not raw: ` (стр. 1540)
- `_event_is_staledef _event_is_stale(event: dict[str, Any], booking: Any) -> bool: """Правилось ли событие ПОЗЖЕ последней записи записи в Google. True — событие не менялось после того, как запись ` (стр. 1551)
- `_update_booking_from_eventdef _update_booking_from_event( page: _CalendarPage, booking: Any, event: dict[str, Any], settings: Settings` (стр. 1570)
- `_find_duplicate_bookingdef _find_duplicate_booking( db: Any, client_id: str, date: str, time: str` (стр. 1682)
- `_create_booking_from_eventdef _create_booking_from_event( page: _CalendarPage, event: dict[str, Any], settings: Settings` (стр. 1707)
- `_apply_calendar_eventdef _apply_calendar_event( page: _CalendarPage, settings: Settings, event: dict[str, Any], result: dict[str, Any]` (стр. 1830)
- `pull_calendar_changesdef pull_calendar_changes(db: Any, settings: Settings) -> dict[str, Any]: """Обратная синхронизация «Google Calendar -> CRM» по ВСЕМ подключениям. Инкрементальная через syncToken (` (стр. 1868)
- `_empty_pull_resultdef _empty_pull_result() -> dict[str, Any]: return { "ok": True, "skipped": False, "created": 0, "updated": 0, "cancelled": 0, "duplicates": 0, "error": None, }` (стр. 1901)
- `_pull_one_calendardef _pull_one_calendar(db: Any, settings: Settings, conn: dict[str, Any]) -> dict[str, Any]: """Обратная синхронизация одного календаря. Возвращает свою статистику. result["ok"]=Fa` (стр. 1913)
- `_pull_calendar_changes_impldef _pull_calendar_changes_impl(db: Any, settings: Settings) -> dict[str, Any]: result = _empty_pull_result() if not is_configured(settings, db):` (стр. 1968)

### backend/app/main.py (28107 строк)

Роуты (164):

```
  `POST /api/auth/client` -> `register_or_login_client` (декоратор: стр. 6472)
  `POST /api/auth/staff/login` -> `staff_login` (декоратор: стр. 6613)
  `POST /api/auth/telegram` -> `authenticate_via_telegram` (декоратор: стр. 6663)
  `POST /api/auth/staff/link` -> `link_staff_account` (декоратор: стр. 6691)
  `POST /api/auth/telegram-owner` -> `authenticate_primary_owner_via_telegram` (декоратор: стр. 6747)
  `POST /api/auth/switch-role` -> `switch_role` (декоратор: стр. 6788)
  `POST /api/owner/database-reset/start` -> `start_owner_database_reset` (декоратор: стр. 8768)
  `POST /api/owner/database-reset/approve` -> `approve_owner_database_reset` (декоратор: стр. 8836)
  `POST /api/owner/database-reset/execute` -> `execute_owner_database_reset` (декоратор: стр. 8897)
  `POST /api/owner/data-cleanup/preview` -> `preview_data_cleanup` (декоратор: стр. 9338)
  `POST /api/owner/data-cleanup/execute` -> `execute_data_cleanup` (декоратор: стр. 9348)
  `GET /api/owner/data-cleanup/batches` -> `list_data_cleanup_batches` (декоратор: стр. 9423)
  `GET /api/owner/trash` -> `list_trash` (декоратор: стр. 9473)
  `GET /api/owner/audit-log` -> `list_audit_log` (декоратор: стр. 9515)
  `POST /api/owner/trash/restore` -> `restore_trash` (декоратор: стр. 9564)
  `POST /api/owner/trash/purge` -> `purge_trash` (декоратор: стр. 9630)
  `GET /api/owner/exports/{kind}` -> `download_owner_export` (декоратор: стр. 10599)
  `POST /api/owner/exports/{kind}/telegram` -> `send_owner_export_to_telegram` (декоратор: стр. 10631)
  `POST /api/owner/reports/{period}/{segment}/telegram` -> `send_owner_summary_report_to_telegram` (декоратор: стр. 10663)
  `PATCH /api/clients/me` -> `update_client_me` (декоратор: стр. 11874)
  `DELETE /api/clients/{client_id}` -> `delete_client` (декоратор: стр. 11954)
  `PATCH /api/clients/{client_id}/card` -> `update_client_card` (декоратор: стр. 11979)
  `POST /api/clients` -> `create_client` (декоратор: стр. 12079)
  `GET /api/health` -> `health` (декоратор: стр. 12135)
  `GET /api/content` -> `get_public_content` (декоратор: стр. 12311)
  `PUT /api/content` -> `save_content` (декоратор: стр. 12325)
  `POST /api/upload` -> `upload_file` (декоратор: стр. 12392)
  `GET /api/uploads/{filename}` -> `serve_upload` (декоратор: стр. 12444)
  `POST /api/contact` -> `submit_contact` (декоратор: стр. 12465)
  `POST settings.telegram_webhook_path` -> `handle_telegram_webhook` (декоратор: стр. 12527)
  `POST /api/telegram/webhook/sync` -> `resync_telegram_webhook` (декоратор: стр. 12577)
  `GET /api/stock-categories` -> `list_stock_categories` (декоратор: стр. 12659)
  `POST /api/stock-categories` -> `create_stock_category` (декоратор: стр. 12672)
  `PATCH /api/stock-categories/{category_id}` -> `update_stock_category` (декоратор: стр. 12697)
  `DELETE /api/stock-categories/{category_id}` -> `delete_stock_category` (декоратор: стр. 12730)
  `GET /api/bookings/availability` -> `get_booking_availability` (декоратор: стр. 12764)
  `POST /api/bookings` -> `create_booking` (декоратор: стр. 12840)
  `PATCH /api/bookings/{booking_id}` -> `update_booking` (декоратор: стр. 14571)
  `DELETE /api/bookings/{booking_id}` -> `delete_booking` (декоратор: стр. 15416)
  `POST /api/bookings/{booking_id}/services` -> `add_booking_service` (декоратор: стр. 15547)
  `POST /api/bookings/{booking_id}/additional-services` -> `add_booking_additional_service` (декоратор: стр. 15621)
  `DELETE /api/bookings/{booking_id}/additional-services/{additional_service_id}` -> `remove_booking_additional_service` (декоратор: стр. 15768)
  `PATCH /api/bookings/{booking_id}/additional-services/{additional_service_id}` -> `update_booking_additional_service` (декоратор: стр. 15843)
  `POST /api/notifications` -> `create_notification` (декоратор: стр. 15944)
  `PATCH /api/notifications/{notification_id}/read` -> `mark_notification_read` (декоратор: стр. 16026)
  `POST /api/notifications/read-all` -> `mark_all_notifications_read` (декоратор: стр. 16104)
  `GET /api/notifications` -> `list_my_notifications` (декоратор: стр. 16141)
  `POST /api/broadcasts/workers` -> `broadcast_to_workers` (декоратор: стр. 16150)
  `POST /api/notifications/{notification_id}/take-to-work` -> `take_notification_to_work` (декоратор: стр. 16210)
  `POST /api/notifications/{notification_id}/complete` -> `complete_notification_task` (декоратор: стр. 16242)
  `POST /api/stock-items` -> `create_stock_item` (декоратор: стр. 16274)
  `PATCH /api/stock-items/{item_id}` -> `update_stock_item` (декоратор: стр. 16310)
  `POST /api/stock-items/{item_id}/write-off` -> `write_off_stock` (декоратор: стр. 16358)
  `GET /api/stock/write-off-history` -> `get_write_off_history` (декоратор: стр. 16407)
  `DELETE /api/stock-items/{item_id}` -> `delete_stock_item` (декоратор: стр. 16438)
  `GET /api/shift-checklists` -> `list_shift_checklists` (декоратор: стр. 16474)
  `POST /api/shift-checklists` -> `submit_shift_checklist` (декоратор: стр. 16516)
  `GET /api/admin/shift-inspections` -> `list_admin_shift_inspections` (декоратор: стр. 16638)
  `GET /api/admin/shift-inspections/{inspection_id}/photo` -> `get_admin_shift_inspection_photo` (декоратор: стр. 16684)
  `POST /api/admin/shift-inspections` -> `submit_admin_shift_inspection` (декоратор: стр. 16766)
  `POST /api/admin/shift-inspections/{inspection_id}/review` -> `review_admin_shift_inspection` (декоратор: стр. 16922)
  `POST /api/owner/shift-openings` -> `open_shift_for_masters` (декоратор: стр. 16961)
  `POST /api/expenses` -> `create_expense` (декоратор: стр. 17087)
  `PATCH /api/expenses/{expense_id}` -> `update_expense` (декоратор: стр. 17186)
  `GET /api/owner/incomes` -> `list_incomes` (декоратор: стр. 17272)
  `POST /api/owner/incomes` -> `create_income` (декоратор: стр. 17320)
  `PATCH /api/owner/incomes/{income_id}` -> `update_income` (декоратор: стр. 17416)
  `GET /api/owner/piggy-bank` -> `get_piggy_bank` (декоратор: стр. 17774)
  `GET /api/owner/piggy-bank/daily` -> `get_piggy_bank_daily` (декоратор: стр. 18552)
  `PUT /api/owner/piggy-bank/cash-count` -> `put_piggy_cash_count` (декоратор: стр. 18695)
  `DELETE /api/owner/piggy-bank/cash-count` -> `delete_piggy_cash_count` (декоратор: стр. 18764)
  `POST /api/owner/piggy-bank/withdraw` -> `piggy_bank_withdraw` (декоратор: стр. 18885)
  `POST /api/owner/piggy-bank/repay` -> `piggy_bank_repay` (декоратор: стр. 19123)
  `POST /api/owner/piggy-bank/deposit` -> `piggy_bank_deposit` (декоратор: стр. 19261)
  `POST /api/owner/piggy-bank/adjust` -> `piggy_bank_adjust` (декоратор: стр. 19307)
  `DELETE /api/owner/piggy-bank/transactions/{tx_id}` -> `delete_piggy_bank_transaction` (декоратор: стр. 19422)
  `POST /api/owner/piggy-bank/deletions/{deletion_id}/restore` -> `restore_piggy_bank_transaction` (декоратор: стр. 19480)
  `GET /api/owner/deposits` -> `list_deposit_clients` (декоратор: стр. 19917)
  `PATCH /api/owner/deposits/{client_id}` -> `update_deposit_subscription` (декоратор: стр. 19983)
  `POST /api/owner/deposits/{client_id}/topup` -> `deposit_topup` (декоратор: стр. 20019)
  `POST /api/owner/deposits/{client_id}/adjust` -> `deposit_adjust` (декоратор: стр. 20063)
  `GET /api/owner/deposits/export-all.xlsx` -> `deposit_export_all_excel` (декоратор: стр. 20104)
  `POST /api/owner/deposits/export-all.xlsx/telegram` -> `deposit_export_all_excel_telegram` (декоратор: стр. 20122)
  `POST /api/owner/deposits/{client_id}/export.xlsx/telegram` -> `deposit_export_excel_telegram` (декоратор: стр. 20134)
  `GET /api/owner/deposits/{client_id}` -> `get_deposit_overview` (декоратор: стр. 20152)
  `POST /api/owner/deposits/{client_id}/washes` -> `deposit_record_wash` (декоратор: стр. 20165)
  `POST /api/owner/deposits/{client_id}/settle-month` -> `deposit_settle_month` (декоратор: стр. 20287)
  `GET /api/owner/deposits/{client_id}/export.xlsx` -> `deposit_export_excel` (декоратор: стр. 20399)
  `GET /api/owner/wallet` -> `get_wallet` (декоратор: стр. 20459)
  `GET /api/owner/workers/{worker_id}/shift-attendance` -> `get_worker_shift_attendance` (декоратор: стр. 20653)
  `GET /api/owner/shift-attendance` -> `get_all_workers_shift_attendance` (декоратор: стр. 20749)
  `GET /api/worker/shift-attendance` -> `get_own_shift_attendance` (декоратор: стр. 20829)
  `GET /api/worker/profile-summary` -> `get_worker_profile_summary` (декоратор: стр. 20995)
  `GET /api/worker/calendar` -> `get_worker_calendar_bookings` (декоратор: стр. 21019)
  `GET /api/worker/cars/search` -> `search_worker_cars` (декоратор: стр. 21137)
  `POST /api/penalties` -> `create_penalty` (декоратор: стр. 21170)
  `POST /api/penalties/{penalty_id}/revoke` -> `revoke_penalty` (декоратор: стр. 21320)
  `POST /api/workers/{worker_id}/penalties/revoke-all` -> `revoke_all_worker_penalties` (декоратор: стр. 21462)
  `POST /api/telegram/link-code` -> `generate_telegram_link_code` (декоратор: стр. 21608)
  `PUT /api/settings/services` -> `save_services` (декоратор: стр. 21662)
  `POST /api/settings/services/split-preview` -> `preview_service_split` (декоратор: стр. 21784)
  `PUT /api/settings/boxes` -> `save_boxes` (декоратор: стр. 21925)
  `PUT /api/settings/schedule` -> `save_schedule` (декоратор: стр. 21983)
  `PUT /api/settings/admin/profile` -> `save_admin_profile` (декоратор: стр. 22031)
  `PUT /api/settings/admin/notifications` -> `save_admin_notifications` (декоратор: стр. 22105)
  `PUT /api/settings/workers/{worker_id}/profile` -> `save_worker_profile` (декоратор: стр. 22129)
  `PUT /api/settings/workers/{worker_id}/notifications` -> `save_worker_notifications` (декоратор: стр. 22189)
  `PUT /api/settings/owner/company` -> `save_owner_company` (декоратор: стр. 22231)
  `PUT /api/settings/owner/notifications` -> `save_owner_notifications` (декоратор: стр. 22255)
  `GET /api/settings/owner/payout` -> `get_owner_payout` (декоратор: стр. 22300)
  `PUT /api/settings/owner/payout` -> `save_owner_payout` (декоратор: стр. 22315)
  `PUT /api/settings/owner/integrations` -> `save_owner_integrations` (декоратор: стр. 22344)
  `GET /api/owner/integrations/google/auth-url` -> `get_google_calendar_auth_url` (декоратор: стр. 22379)
  `GET /api/owner/integrations/google/callback` -> `google_calendar_callback` (декоратор: стр. 22450)
  `POST /api/owner/integrations/google/disconnect` -> `disconnect_google_calendar` (декоратор: стр. 22548)
  `GET /api/owner/integrations/google/status` -> `get_google_calendar_status` (декоратор: стр. 22567)
  `POST /api/owner/integrations/google/invites` -> `create_google_calendar_invite` (декоратор: стр. 22604)
  `DELETE /api/owner/integrations/google/connections/{connection_id}` -> `delete_google_calendar_connection` (декоратор: стр. 22639)
  `PUT /api/owner/integrations/google/credentials` -> `save_google_calendar_credentials` (декоратор: стр. 22665)
  `DELETE /api/owner/integrations/google/credentials` -> `delete_google_calendar_credentials` (декоратор: стр. 22698)
  `POST /api/owner/integrations/google/sync` -> `sync_google_calendar_now` (декоратор: стр. 22710)
  `POST /api/owner/inactive-clients/remind-admin` -> `remind_admin_about_inactive_clients` (декоратор: стр. 22740)
  `POST /api/owner/reminders/dispatch` -> `dispatch_owner_booking_reminders` (декоратор: стр. 22790)
  `PUT /api/settings/owner/security` -> `save_owner_security` (декоратор: стр. 22810)
  `PUT /api/workers/settings` -> `save_worker_settings` (декоратор: стр. 22846)
  `GET /api/admin/workers/payroll` -> `get_admin_workers_payroll` (декоратор: стр. 22999)
  `PUT /api/admin/workers/payroll` -> `save_admin_worker_payroll` (декоратор: стр. 23028)
  `GET /api/owner/outsource/payroll` -> `get_owner_outsource_payroll` (декоратор: стр. 23195)
  `GET /api/outsourcers` -> `list_outsourcers` (декоратор: стр. 23239)
  `POST /api/outsourcers` -> `create_outsourcer` (декоратор: стр. 23251)
  `PATCH /api/outsourcers/{outsourcer_id}` -> `update_outsourcer` (декоратор: стр. 23276)
  `GET /api/owner/outsourcers/report` -> `get_outsourcers_report` (декоратор: стр. 23304)
  `GET /api/owner/outsourcers/{outsourcer_id}/movements` -> `get_outsourcer_movements` (декоратор: стр. 23358)
  `POST /api/payroll/entries` -> `create_payroll_entry` (декоратор: стр. 23386)
  `PUT /api/payroll/entries/{entry_id}` -> `update_payroll_entry` (декоратор: стр. 23742)
  `DELETE /api/payroll/entries/{entry_id}` -> `delete_payroll_entry` (декоратор: стр. 23903)
  `PUT /api/payroll/booking-workers/{link_id}/override-earned` -> `update_booking_worker_override_earned` (декоратор: стр. 23987)
  `GET /api/owner/bookings-history` -> `get_owner_bookings_history` (декоратор: стр. 24261)
  `GET /api/owner/bookings-history/totals` -> `get_owner_bookings_history_totals` (декоратор: стр. 24366)
  `GET /api/owner/archive` -> `get_owner_archive` (декоратор: стр. 24517)
  `GET /api/owner/money-flow` -> `get_owner_money_flow` (декоратор: стр. 24806)
  `GET /api/owner/bookings/{booking_id}/money-split` -> `get_owner_booking_money_split` (декоратор: стр. 25351)
  `PUT /api/owner/bookings/{booking_id}/money-split` -> `update_owner_booking_money_split` (декоратор: стр. 25365)
  `POST /api/admin/maintenance/repair-owner-shares` -> `repair_missing_owner_shares` (декоратор: стр. 25516)
  `POST /api/admin/maintenance/recalc-money` -> `recalc_money_by_formulas` (декоратор: стр. 25580)
  `GET /api/owner/workers/{worker_id}/salary-detail` -> `owner_worker_salary_detail` (декоратор: стр. 26135)
  `GET /api/worker/salary-detail` -> `worker_my_salary_detail` (декоратор: стр. 26431)
  `POST /api/owner/workers/{worker_id}/pay-salary` -> `owner_worker_pay_salary` (декоратор: стр. 26695)
  `GET /api/owner/owners/salary-detail` -> `owner_salary_detail` (декоратор: стр. 26965)
  `PATCH /api/owner/owners/{owner_id}/master-role` -> `set_owner_master_role` (декоратор: стр. 27148)
  `POST /api/owner/owners/pay-salary` -> `owner_pay_salary` (декоратор: стр. 27175)
  `POST /api/workers` -> `create_worker` (декоратор: стр. 27419)
  `POST /api/workers/{worker_id}/reset-password` -> `reset_worker_password` (декоратор: стр. 27557)
  `DELETE /api/workers/{worker_id}` -> `fire_worker` (декоратор: стр. 27617)
  `GET /api/auth/session` -> `get_session_bootstrap` (декоратор: стр. 27830)
  `GET /api/auth/session/booking-history` -> `get_session_booking_history` (декоратор: стр. 27850)
  `GET /api/auth/session/staff-booking-history` -> `get_staff_booking_history` (декоратор: стр. 27863)
  `GET /api/auth/role-preview` -> `get_role_preview` (декоратор: стр. 27913)
  `POST /api/auth/role-preview` -> `set_role_preview` (декоратор: стр. 27928)
  `GET /api/auth/consent/check` -> `check_consent` (декоратор: стр. 27986)
  `POST /api/auth/consent` -> `record_consent` (декоратор: стр. 27998)
  `GET /api/auth/sessions` -> `get_active_sessions` (декоратор: стр. 28022)
  `POST /api/auth/logout` -> `logout` (декоратор: стр. 28030)
  `POST /api/auth/change-password` -> `change_password` (декоратор: стр. 28043)
```

Классы и функции (412):

- `_resolve_frontend_distdef _resolve_frontend_dist() -> Path: """Каталог собранного React-фронтенда. В обычном режиме — <project>/frontend/dist (родитель каталога app/). В frozen-режиме (PyInstaller bundl` (стр. 674)
- `_stop_threaddef _stop_thread(name: str, thread: Thread | None, *, timeout: float = 5.0) -> None: if thread is None: return thread.join(timeout=timeout) if thread.is_alive():` (стр. 719)
- `class AsciiJSONResponse(JSONResponse):` (стр. 904)
- `AsciiJSONResponse.renderdef render(self, content) -> bytes: # Пробуем отдать чистый ASCII \u0412... чтобы WebView, игнорирующий charset, всё равно показал В # Если WebView всё равно декодирует как windows` (стр. 905)
- `lifespanasync def lifespan(app: FastAPI): """T1.3-хвост: lifespan вместо deprecated on_event (тихий graceful shutdown).""" on_startup() # При одновременной сборке больших ответов SQLite и ` (стр. 912)
- `_validation_error_handlerasync def _validation_error_handler( request: Request, exc: RequestValidationError` (стр. 978)
- `_check_rate_limitdef _check_rate_limit(ip: str) -> None: global _last_rate_limit_cleanup now = time_module.time() window_start = now - _LOGIN_RATE_LIMIT_WINDOW # Periodic cleanup of stale entries t` (стр. 1012)
- `add_security_headersasync def add_security_headers(request: Request, call_next): response = await call_next(request) for key, value in SECURITY_HEADERS.items():` (стр. 1107)
- `serve_single_page_appasync def serve_single_page_app(request: Request, call_next): path = request.url.path index_file = frontend_dist / "index.html" if request.method not in {"GET", "HEAD"}: return awa` (стр. 1133)
- `on_startupdef on_startup() -> None: """Стартап-последовательность (вызывается из lifespan).""" global bot_thread, _text_repair_attempted Base.metadata.create_all(bind=engine) run_startup_mig` (стр. 1179)
- `start_google_sync_threaddef start_google_sync_thread() -> None: """Запускает фоновый цикл синхронизации «Google Calendar -> CRM» (daemon-поток). Поток нужен только при настроенной интеграции: учётные данн` (стр. 1273)
- `_nowdef _now() -> datetime: return datetime.now(timezone.utc)` (стр. 1306)
- `_business_tzdef _business_tz() -> tzinfo: """Бизнес-таймзона из настроек (P2-20). Сервер (Vercel) живёт в UTC, поэтому «сегодня» нужно брать в зоне бизнеса: иначе зарплатные операции и окна от` (стр. 1311)
- `_business_nowdef _business_now() -> datetime: return datetime.now(_business_tz())` (стр. 1324)
- `_local_todaydef _local_today() -> date: return _business_now().date()` (стр. 1328)
- `_local_day_boundsdef _local_day_bounds(date_str: str) -> tuple[datetime, datetime]: """Границы локального дня (DD.MM.YYYY) в UTC: (00:00, 23:59:59) местного времени. Периоды ЗП считаются по локальн` (стр. 1332)
- `_as_utcdef _as_utc(value: datetime) -> datetime: if value.tzinfo is None: return value.replace(tzinfo=timezone.utc) return value.astimezone(timezone.utc)` (стр. 1347)
- `_format_moscow_dtdef _format_moscow_dt(dt: datetime | None) -> str: if dt is None: return "" msk = dt.astimezone(timezone(timedelta(hours=3))) return msk.strftime("%H:%M %d.%m.%Y")` (стр. 1356)
- `_request_ipdef _request_ip(request: Request) -> str: # For rate limiting, prefer direct client IP to prevent X-Forwarded-For spoofing if request.client is not None and request.client.host: re` (стр. 1367)
- `_safe_textdef _safe_text(value: Any) -> str: return value if isinstance(value, str) else ""` (стр. 1387)
- `_client_by_phonedef _client_by_phone(db: Session, phone: str) -> Client | None: if not phone.strip():` (стр. 1395)
- `_owner_querydef _owner_query(): return ( select(StaffUser) .where(StaffUser.role == "owner") .order_by(StaffUser.created_at.asc(), StaffUser.id.asc()) )` (стр. 1433)
- `_active_owner_id_selectdef _active_owner_id_select(): """Подзапрос ID владельцев, участвующих в расчётах (только активные).""" return select(StaffUser.id).where( StaffUser.role == "owner", StaffUser.acti` (стр. 1449)
- `_inactive_owner_idsdef _inactive_owner_ids(db: Session) -> set[str]: """ID деактивированных владельцев: их исторические доли не трогаем и не показываем.""" cached = db.info.get("inactive_owner_ids") ` (стр. 1458)
- `_active_owner_idsdef _active_owner_ids(db: Session) -> set[str]: """ID действующих владельцев — только они участвуют в весах и выплатах.""" cached = db.info.get("active_owner_ids") if cached is not` (стр. 1476)
- `_primary_ownerdef _primary_owner(db: Session) -> StaffUser | None: return db.scalar( select(StaffUser) .where(StaffUser.role == "owner", StaffUser.is_primary_owner.is_(True)) .order_by(StaffUser` (стр. 1494)
- `_owner_master_conditiondef _owner_master_condition() -> Any: """Владелец, которому дополнительно выдана роль мастера. Такие владельцы попадают в списки мастеров: назначение на записи, зарплатная ведомост` (стр. 1510)
- `_is_owner_masterdef _is_owner_master(worker: StaffUser) -> bool: return worker.role == "owner" and "worker" in (worker.extra_roles or [])` (стр. 1527)
- `_ensure_permanent_telegram_ownersdef _ensure_permanent_telegram_owners(db: Session) -> None: """Upsert explicitly configured owners without reassigning existing rows.""" for staff_id, login, chat_id, owner_name in` (стр. 1534)
- `_ensure_owner_accountsdef _ensure_owner_accounts(db: Session) -> None: owners = db.scalars(_owner_query()).all() primary_owner = next((owner for owner in owners if owner.is_primary_owner), None) if prim` (стр. 1640)
- `_device_labeldef _device_label(user_agent: str) -> str: if "Telegram-Android" in user_agent: return "Telegram Android" if "Telegram-iOS" in user_agent: return "Telegram iPhone" if "iPhone" in u` (стр. 1768)
- `_apply_runtime_migrationsdef _apply_runtime_migrations() -> None: from sqlalchemy import text def boolean_default_sql(value: bool) -> str:` (стр. 1804)
- `AsciiJSONResponse.boolean_default_sqldef boolean_default_sql(value: bool) -> str: if engine.dialect.name == "postgresql": return "TRUE" if value else "FALSE" return "1" if value else "0"` (стр. 1808)
- `AsciiJSONResponse.ensure_postgres_varchar_lengthdef ensure_postgres_varchar_length( table_name: str, column_name: str, minimum_length: int` (стр. 1818)
- `AsciiJSONResponse.ensure_postgres_text_columndef ensure_postgres_text_column(table_name: str, column_name: str) -> None: if engine.dialect.name != "postgresql": return column = next( ( item for item in inspect(engine).get_col` (стр. 1864)
- `_apply_default_shift_paydef _apply_default_shift_pay(db: Session) -> None: """Один раз выставляет оклад за смену DEFAULT_SHIFT_PAY сотрудникам (кроме владельцев), у которых ставка не задана (0). Выполняет` (стр. 3090)
- `_cyr_countdef _cyr_count(value: str) -> int: return sum(1 for ch in value if "\u0400" <= ch <= "\u04FF")` (стр. 3120)
- `_strict_utf8_variantsdef _strict_utf8_variants(value: str) -> list[str]: """Детерминированные кандидаты ремонта: строка является UTF-8 байтами, ошибочно декодированными как cp1251/cp1252/latin-1. Никак` (стр. 3130)
- `_repair_text_strict_stepdef _repair_text_strict_step(value: str) -> str | None: """Один шаг строгого ремонта: кандидат обязан содержать кириллицу или ₽.""" for fixed in _strict_utf8_variants(value):` (стр. 3184)
- `_repair_text_valuedef _repair_text_value(value: str) -> str: """Строгий ремонт mojibake (UTF-8 байты, декодированные как cp1251/cp1252/latin-1). Корректный текст не изменяется: кириллица/латиница/em` (стр. 3200)
- `_repair_nested_textdef _repair_nested_text(value): if isinstance(value, str):` (стр. 3234)
- `_repair_model_text_fieldsdef _repair_model_text_fields( db: Session, model, fields: tuple[str, ...], repair_value: Callable[[str], str],` (стр. 3254)
- `_sanitize_notification_messagedef _sanitize_notification_message(message: str) -> str: fixed = _repair_text_value(message).strip() for source, target in { "вЂў": "•", "в€¢": "•", "вВў": "•", "â€¢": "•", "вЂ”": ` (стр. 3286)
- `_repair_text_datadef _repair_text_data(db: Session) -> None: changed = False # Names of services, boxes and workers recur across bookings. Keep this cache local to the scan. repair_value = lru_cach` (стр. 3335)
- `get_db_with_text_repairdef get_db_with_text_repair() -> Any: """get_db с гарантированным одноразовым ремонтом mojibake. Vercel serverless не исполняет FastAPI startup-события, поэтому ремонт выполняется ` (стр. 3389)
- `_settingdef _setting(db: Session, key: str, default: Any) -> Any: # Вставка при чтении удерживает блокировку SQLite до закрытия сессии, # после чего GET откатывает её. Сохраняем изменения ` (стр. 3425)
- `_merge_setting_dictdef _merge_setting_dict(value: Any, default: dict[str, Any]) -> dict[str, Any]: if not isinstance(value, dict):` (стр. 3435)
- `_normalize_client_vehiclesdef _normalize_client_vehicles( vehicles: list[ClientVehiclePayload] | list[dict[str, Any]] | None, *, fallback_car: str = "", fallback_plate: str = "",` (стр. 3459)
- `_client_vehicles_mapdef _client_vehicles_map(db: Session) -> dict[str, Any]: return _setting(db, "client_vehicles", {})` (стр. 3571)
- `_client_vehicles_payloaddef _client_vehicles_payload(client: Client, vehicles_by_client: dict[str, Any]) -> list[ClientVehiclePayload]: raw = vehicles_by_client.get(client.id, []) return _normalize_client` (стр. 3579)
- `_save_client_vehiclesdef _save_client_vehicles( db: Session, client_id: str, vehicles: list[ClientVehiclePayload]` (стр. 3593)
- `_client_phone_verifications_mapdef _client_phone_verifications_map(db: Session) -> dict[str, Any]: value = _setting(db, CLIENT_PHONE_VERIFICATIONS_KEY, {}) return value if isinstance(value, dict) else {}` (стр. 3613)
- `_client_verified_phone_digitsdef _client_verified_phone_digits(db: Session, telegram_id: str | None) -> str | None: if not telegram_id: return None entry = _client_phone_verifications_map(db).get(str(telegram_` (стр. 3623)
- `_client_phone_is_verifieddef _client_phone_is_verified(db: Session, telegram_id: str | None, phone: str) -> bool: if not phone.strip():` (стр. 3643)
- `_require_client_phone_verificationdef _require_client_phone_verification( db: Session, telegram_id: str | None, phone: str` (стр. 3669)
- `_client_payloaddef _client_payload(db: Session, actor_id: str) -> ClientProfilePayload | None: # У client_vehicles один ключ на весь справочник. Подключаем его к одной # карточке клиента, а не к ` (стр. 3691)
- `_client_summary_payloaddef _client_summary_payload( client: Client, vehicles_by_client: dict[str, Any]` (стр. 3734)
- `_booking_status_labeldef _booking_status_label(status_value: str) -> str: return { "new": "Новая заявка", "confirmed": "Подтверждена", "scheduled": "Запланирована", "in_progress": "В работе", "complete` (стр. 3784)
- `_booking_status_short_labeldef _booking_status_short_label(status_value: str) -> str: return { "new": "Новая", "confirmed": "Подтв.", "scheduled": "Запл.", "in_progress": "В работе", "completed": "Завершена"` (стр. 3810)
- `_format_local_datetimedef _format_local_datetime(value: datetime) -> str: return _as_utc(value).astimezone().strftime("%d.%m.%Y %H:%M")` (стр. 3836)
- `_parse_booking_datetimedef _parse_booking_datetime(date_value: str, time_value: str) -> datetime | None: raw = f"{date_value.strip()} {time_value.strip()}" for fmt in ("%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M")` (стр. 3844)
- `_py_weekday_to_schedule_indexdef _py_weekday_to_schedule_index(py_weekday: int) -> int: # Конвенция day_index (сид и фронт getScheduleDayIndex=(getDay()+1)%7): Сб=0, Вс=1, Пн=2..Пт=6. # Python weekday(): Пн=0.` (стр. 3864)
- `_parse_time_to_minutesdef _parse_time_to_minutes(time_value: str) -> int | None: raw = time_value.strip() if len(raw) != 5 or raw[2] != ":": return None try: hours = int(raw[:2]) minutes = int(raw[3:]) ` (стр. 3875)
- `_today_labeldef _today_label() -> str: return _business_now().strftime("%d.%m.%Y")` (стр. 3903)
- `_build_schedule_slotsdef _build_schedule_slots( open_minutes: int, close_minutes: int, step_minutes: int = 30` (стр. 3911)
- `_booking_requires_scheduled_slotdef _booking_requires_scheduled_slot(status_value: str) -> bool: return status_value in BOOKING_ACTIVE_STATUSES` (стр. 3935)
- `_booking_slot_fields_changeddef _booking_slot_fields_changed(booking: Booking, updates: dict) -> bool: if "date" in updates and (updates.get("date") or "").strip() != (booking.date or "").strip():` (стр. 3943)
- `_booking_time_rangedef _booking_time_range( date_value: str, time_value: str, duration: int` (стр. 3963)
- `_time_ranges_overlapdef _time_ranges_overlap( start_at: datetime, end_at: datetime, other_start_at: datetime, other_end_at: datetime,` (стр. 3981)
- `_ensure_booking_datetime_not_in_pastdef _ensure_booking_datetime_not_in_past(date_value: str, time_value: str, role: str) -> None: if role in {"admin", "owner"}: return scheduled_at = _parse_booking_datetime(date_val` (стр. 3999)
- `_ensure_booking_within_scheduledef _ensure_booking_within_schedule( db: Session, date_value: str, time_value: str, duration: int` (стр. 4033)
- `AsciiJSONResponse._minutes_labeldef _minutes_label(value: int) -> str: value = max(0, value) day_shift, minutes_of_day = divmod(value, 24 * 60) label = f"{minutes_of_day // 60:02d}:{minutes_of_day % 60:02d}" retu` (стр. 4095)
- `_candidate_day_stringsdef _candidate_day_strings(date_value: str) -> list[str]: """Дата слота + соседи (ловим пересечения через полночь).""" try: base = _dmy_to_date(date_value) except (TypeError, Value` (стр. 4141)
- `_active_bookings_near_daydef _active_bookings_near_day(date_value: str): return ( Booking.deleted_at.is_(None), Booking.status.in_(BOOKING_ACTIVE_STATUSES), Booking.date.in_(_candidate_day_strings(date_val` (стр. 4150)
- `_slot_occupancydef _slot_occupancy( db: Session, date_value: str, box_names: list[str], *, booking_id: str | None = None, worker_ids: set[str] | None = None,` (стр. 4156)
- `_pick_available_boxdef _pick_available_box( db: Session, *, booking_id: str | None, date_value: str, time_value: str, duration: int, resource_group: str | None = None, preferred_box: str | None = Non` (стр. 4189)
- `_booking_slot_availabilitydef _booking_slot_availability( db: Session, *, date_value: str, duration: int, service_id: str | None = None, resource_group: str | None = None,` (стр. 4223)
- `_ensure_booking_has_no_conflictsdef _ensure_booking_has_no_conflicts( db: Session, *, booking_id: str | None, date_value: str, time_value: str, duration: int, box: str, worker_ids: set[str], …` (стр. 4373)
- `_find_by_op_keydef _find_by_op_key(db: Session, model, op_key: str, *, tries: int = 5): """Найти запись по ключу идемпотентности с bounded retry. Проигравший гонку может не видеть незакоммиченную` (стр. 4437)
- `_resolve_booking_write_conflictdef _resolve_booking_write_conflict( db: Session, exc: IntegrityError, *, op_key: str | None, booking_id: str | None = None, box: str | None = None, date_value: str | None = None, ` (стр. 4451)
- `_load_penaltiesdef _load_penalties( db: Session, *, worker_ids: set[str] | None = None, details: bool = True,` (стр. 4493)
- `_complaints_by_workerdef _complaints_by_worker(penalties: list[Penalty]) -> dict[str, list[Penalty]]: grouped: dict[str, list[Penalty]] = {} for penalty in penalties: grouped.setdefault(penalty.worker_` (стр. 4516)
- `_normalize_worker_rulesdef _normalize_worker_rules(db: Session) -> None: changed = False workers = db.scalars(select(StaffUser).where(StaffUser.role == "worker")).all() for worker in workers: capped_perc` (стр. 4530)
- `_worker_payloaddef _worker_payload(worker: StaffUser) -> WorkerPayload: return WorkerPayload( id=worker.id, role=worker.role, # type: ignore[arg-type] name=worker.name, experience=worker.experien` (стр. 4584)
- `_is_legacy_piggy_purchasedef _is_legacy_piggy_purchase(entry: PayrollEntry) -> bool: return ( entry.kind == "bonus" and bool(entry.expense_id) and (entry.note or "").startswith("Компенсация расхода из свои` (стр. 4626)
- `_payroll_entry_payloaddef _payroll_entry_payload(entry: PayrollEntry, actor_name: str) -> PayrollEntryPayload: return PayrollEntryPayload( id=entry.id, workerId=entry.worker_id, kind=entry.kind, # type:` (стр. 4634)
- `_payroll_rowsdef _payroll_rows(db: Session, query) -> Iterable: """Читаем ведомость последовательно, не удерживая весь архив в ORM-сессии.""" with db.scalars(query.execution_options(yield_per=5` (стр. 4664)
- `_booking_date_keydef _booking_date_key(): """Ключ ГГГГММДД для ведомости и истории, включая старые даты ISO.""" return case( (Booking.date.like("____-__-__"), func.replace(Booking.date, "-", "")), ` (стр. 4670)
- `_payroll_bookings_querydef _payroll_bookings_query(worker_ids: list[str] | set[str]): # yield_per несовместим с joinedload коллекции верхнего уровня. return select(Booking).options( load_only( Booking.id` (стр. 4678)
- `_worker_payroll_summariesdef _worker_payroll_summaries( db: Session, workers: list[StaffUser], complaints_by_worker: dict[str, list[Penalty]], *, loaded_bookings: list[Booking] | None = None, catalog: Spli` (стр. 4695)
- `_salary_additional_earningsdef _salary_additional_earnings(booking: Booking, split: dict) -> dict[str, int]: """Доплаты из тех же связок, что и при расчёте сплита. Общая сумма заморожена.""" amounts: dict[st` (стр. 4729)
- `class _WorkerPayrollTotals: """Итоги за весь период и только те строки, которые попадут в ответ.""" completed: int = 0 r` (стр. 4742)
- `_WorkerPayrollTotals.add_bookingdef add_booking(self, booking: Booking, earned: int, extra: int) -> None: self.completed += 1 self.revenue += booking.price self.earned += earned self.extra += extra` (стр. 4753)
- `_worker_payroll_summaries_from_datadef _worker_payroll_summaries_from_data( db: Session, workers: list[StaffUser], completed_bookings: Iterable[Booking], entries: Iterable[PayrollEntry], complaints_by_worker: dict[s` (стр. 4760)
- `_worker_payload_with_payrolldef _worker_payload_with_payroll( worker: StaffUser, payroll_summaries: dict[str, WorkerPayrollSummaryPayload] | None = None,` (стр. 4942)
- `_booking_payloaddef _booking_payload( booking: Booking, complaints_by_worker: dict[str, list[Penalty]] | None = None` (стр. 4966)
- `_hide_outsource_for_roledef _hide_outsource_for_role(payload: BookingPayload, role: str | None) -> BookingPayload: """Мастер и клиент не видят суммы аутсорса и исполнителя. role=None — без фильтра.""" if ` (стр. 5146)
- `_notification_payloaddef _notification_payload(notification: Notification) -> NotificationPayload: return NotificationPayload( id=notification.id, recipientRole=notification.recipient_role, # type: ign` (стр. 5163)
- `_notification_recipient_filterdef _notification_recipient_filter(role: str, actor_id: str): if role in {"client", "worker"}: return Notification.recipient_id == actor_id if role in {"admin", "accountant", "owne` (стр. 5182)
- `_visible_notificationsdef _visible_notifications(db: Session, role: str, actor_id: str) -> list[NotificationPayload]: # У администратора и бухгалтера общая лента. При опросе мастером # сразу строим отве` (стр. 5190)
- `_stock_payloaddef _stock_payload(item: StockItem) -> StockItemPayload: return StockItemPayload( id=item.id, name=item.name, qty=item.qty, unit=item.unit, unitPrice=item.unit_price, category=item` (стр. 5218)
- `_repayment_expense_idsdef _repayment_expense_ids(db: Session) -> set[str]: """Расход уже признан при покупке за свои. Погашение меняет только кассу и долг.""" return set(db.scalars(select(PiggyBankTrans` (стр. 5234)
- `_expense_payloaddef _expense_payload(expense: Expense, repayment_ids: set[str] | None = None) -> ExpensePayload: return ExpensePayload( id=expense.id, title=expense.title, amount=money(expense.amo` (стр. 5243)
- `_income_payloaddef _income_payload(income: Income) -> IncomePayload: # T3: единый конструктор ответа (create + replay повтора). return IncomePayload( id=income.id, amount=money(income.amount), so` (стр. 5267)
- `_penalty_payloaddef _penalty_payload(penalty: Penalty) -> PenaltyPayload: worker_name = penalty.worker.name if penalty.worker else "" return PenaltyPayload( id=penalty.id, workerId=penalty.worker_` (стр. 5294)
- `_service_payloaddef _service_payload(service: Service) -> ServicePayload: return ServicePayload( id=service.id, name=service.name, category=service.category, price=service.price, duration=service.` (стр. 5324)
- `_box_payloaddef _box_payload(box: Box) -> BoxPayload: return BoxPayload( id=box.id, name=box.name, resourceGroup=(box.resource_group or DEFAULT_RESOURCE_GROUP).strip() or DEFAULT_RESOURCE_GROU` (стр. 5375)
- `_visible_boxesdef _visible_boxes(db: Session) -> list[Box]: boxes = db.scalars(select(Box).order_by(Box.name.asc())).all() wash_order_map = {name: index for index, name in enumerate(WASH_BOX_NAM` (стр. 5399)
- `_WorkerPayrollTotals.box_orderdef box_order(box: Box) -> tuple[int, int, str, str]: resource_group = _resource_group_key( box.resource_group or _default_box_resource_group(box) ) if resource_group == DETAILING_` (стр. 5409)
- `_schedule_payloaddef _schedule_payload(entry: ScheduleEntry) -> SchedulePayload: return SchedulePayload( dayIndex=entry.day_index, day=entry.day_label, open=entry.open_time, close=entry.close_time,` (стр. 5445)
- `_settings_payloaddef _settings_payload(db: Session) -> SettingsBundlePayload: admin_profile_default = { "name": "Администратор", "email": "", "phone": "", "telegramChatId": "", } owner_company_defa` (стр. 5481)
- `_empty_settings_payloaddef _empty_settings_payload() -> SettingsBundlePayload: return SettingsBundlePayload( adminProfile=AdminProfilePayload( name="", email="", phone="", telegramChatId="" ), adminNotif` (стр. 5620)
- `_scoped_settings_payloaddef _scoped_settings_payload( db: Session, role: str, actor_id: str` (стр. 5704)
- `_session_payloaddef _session_payload(session_data: dict) -> SessionPayload: return SessionPayload( role=session_data["role"], actorId=session_data["actorId"], sessionId=session_data.get("sessionId` (стр. 5740)
- `_mark_overdue_bookings_for_admin_reviewdef _mark_overdue_bookings_for_admin_review(db: Session) -> None: now_local = datetime.now().replace(second=0, microsecond=0) changed = False for booking in db.scalars( select(Book` (стр. 5766)
- `_session_booking_optionsdef _session_booking_options(*, with_payroll: bool): # Эти JSON-поля отсутствуют в BookingPayload. Снимок и правки # распределения нужны только при расчёте ведомости в том же запро` (стр. 5812)
- `_compact_booking_conditiondef _compact_booking_condition(history_from: date): # Незакрытые записи и «На уточнении» входят в счётчики за всё время. # Сохраняем также старые записи с нестандартной датой, в то` (стр. 5821)
- `_build_bootstrapdef _build_bootstrap( db: Session, session_data: dict, role_preview: RolePreviewState | None = None, compact: bool = False, include_history: bool = False, defer_history: bool = Fal` (стр. 5831)
- `_resolve_user_from_init_datadef _resolve_user_from_init_data(authorization: str, db: Session) -> dict | None: try: validated = validate_telegram_init_data( authorization, settings.telegram_bot_token, max_age_` (стр. 6064)
- `_role_preview_setting_keydef _role_preview_setting_key(telegram_id: str) -> str: return f"{ROLE_PREVIEW_SETTING_PREFIX}{telegram_id}"` (стр. 6205)
- `_read_role_previewdef _read_role_preview(db: Session, telegram_id: str) -> dict: if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS: return {} row = db.get(AppSetting, _role_preview_setti` (стр. 6209)
- `_write_role_previewdef _write_role_preview(db: Session, telegram_id: str, state: dict | None) -> None: if not telegram_id or telegram_id not in CREATOR_TELEGRAM_IDS: return key = _role_preview_settin` (стр. 6242)
- `_telegram_id_from_init_datadef _telegram_id_from_init_data(authorization: str) -> str: """Возвращает проверенный Telegram id или '' — без выброса исключений. Используется там, где отсутствие валидного initDa` (стр. 6261)
- `_preview_actor_querydef _preview_actor_query(db: Session, role: str) -> list[RolePreviewActor]: """Список аккаунтов, от имени которых можно посмотреть роль.""" if role == "client": rows = db.scalars( ` (стр. 6278)
- `_preview_session_datadef _preview_session_data(db: Session, role: str, actor_id: str) -> dict | None: """Собирает session_data для предпросмотра указанного аккаунта.""" if role == "client": client = db` (стр. 6313)
- `_apply_role_previewdef _apply_role_preview(db: Session, authorization: str, session_data: dict) -> dict: """Подменяет роль/аккаунт, если создатель включил предпросмотр.""" if not CREATOR_TELEGRAM_IDS` (стр. 6338)
- `_role_preview_statedef _role_preview_state(db: Session, authorization: str, session_data: dict) -> RolePreviewState: """Полное состояние переключателя для текущего пользователя.""" telegram_id = _tel` (стр. 6364)
- `_require_sessiondef _require_session( authorization: str | None = Header(default=None), db: Session = Depends(get_db),` (стр. 6402)
- `_extract_telegram_id_from_init_datadef _extract_telegram_id_from_init_data(authorization: str) -> str: if not authorization: raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing initData") t` (стр. 6433)
- `_ensure_staff_roledef _ensure_staff_role(session_data: dict, allowed: set[str]) -> None: if session_data["role"] not in allowed: raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Fo` (стр. 6826)
- `_validated_booking_workersdef _validated_booking_workers( db: Session, workers: list[BookingWorkerPayload]` (стр. 6836)
- `_ensure_worker_percent_capdef _ensure_worker_percent_cap(workers: list) -> None: """Суммарный процент бригады не может превышать 100 (M-001). Фронт такие бригады блокирует, API — нет: сплит переплачивал мас` (стр. 6932)
- `_ensure_subtract_fits_netdef _ensure_subtract_fits_net(db: Session, booking: Booking, new_subtract_total: int) -> None: """Вычет не может превышать базу (M-002). Subtract-carve-out паркуется в копилку как ` (стр. 6954)
- `_booking_payload_for_responsedef _booking_payload_for_response( db: Session, booking: Booking, role: str | None = None` (стр. 6981)
- `_sync_booking_workersdef _sync_booking_workers( db: Session, booking: Booking, workers: list[BookingWorkerPayload]` (стр. 6997)
- `_sync_booking_materialsdef _sync_booking_materials( db: Session, booking: Booking, materials: list[BookingMaterialPayload]` (стр. 7025)
- `_send_telegram_safedef _send_telegram_safe(chat_id: str | None, text: str) -> None: if not chat_id: logger.warning("Пропущена отправка Telegram-уведомления: у получателя нет chat_id") return try: sen` (стр. 7060)
- `tg_notifydef tg_notify(db: Session, chat_id: str | None, text: str) -> None: """TG-уведомление жизненного цикла брони (T4-хвост). По умолчанию — строкой outbox в текущей транзакции (доставк` (стр. 7077)
- `_deliver_booking_messagesdef _deliver_booking_messages(ids: tuple[str, ...]) -> None: try: process_outbox_batch(tg_ids=ids, limit=len(ids)) except Exception: # Бронь уже сохранена. Повтор остаётся за ворке` (стр. 7093)
- `_commit_booking_notificationsdef _commit_booking_notifications(db: Session, background_tasks: BackgroundTasks) -> None: ids = tuple(db.info.pop("booking_tg_ids", ())) db.commit() if not settings.outbox_tg_enab` (стр. 7101)
- `_telegram_display_namedef _telegram_display_name(telegram_user: dict, fallback: str) -> str: first_name = str(telegram_user.get("first_name") or "").strip() last_name = str(telegram_user.get("last_name"` (стр. 7120)
- `_owner_two_factor_recipientdef _owner_two_factor_recipient(db: Session) -> StaffUser: owner = _primary_owner(db) if owner is None: raise HTTPException( status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail` (стр. 7136)
- `_all_active_ownersdef _all_active_owners(db: Session) -> list[StaffUser]: """Возвращает всех активных владельцев, отсортированных по created_at asc.""" return list( db.scalars( select(StaffUser) .wh` (стр. 7166)
- `_all_owner_telegram_recipientsdef _all_owner_telegram_recipients(db: Session) -> list[StaffUser]: """Возвращает всех владельцев с непустым telegram_chat_id, отсортированных по created_at asc.""" return list( db` (стр. 7188)
- `_booking_reminder_target_datedef _booking_reminder_target_date(days_ahead: int = 1) -> str: return (datetime.now() + timedelta(days=days_ahead)).strftime("%d.%m.%Y")` (стр. 7218)
- `_get_booking_reminder_hoursdef _get_booking_reminder_hours(owner_settings: dict[str, Any]) -> int: """Вытащить из настроек владельца за сколько часов слать напоминание (1..168).""" raw = owner_settings.get("` (стр. 7223)
- `_worker_notification_settings_mapdef _worker_notification_settings_map(db: Session) -> dict[str, dict[str, Any]]: return _setting(db, "worker_notification_settings", {})` (стр. 7245)
- `_booking_reminder_statedef _booking_reminder_state(db: Session) -> dict[str, Any]: return _setting(db, BOOKING_REMINDER_STATE_KEY, {"deliveries": {}})` (стр. 7253)
- `_return_reminder_statedef _return_reminder_state(db: Session) -> dict[str, Any]: return _setting(db, RETURN_REMINDER_STATE_KEY, {"deliveries": {}})` (стр. 7261)
- `_shift_checklists_statedef _shift_checklists_state(db: Session) -> list[dict[str, Any]]: value = _setting(db, SHIFT_CHECKLISTS_KEY, []) return value if isinstance(value, list) else []` (стр. 7269)
- `_admin_shift_inspections_statedef _admin_shift_inspections_state(db: Session) -> list[dict[str, Any]]: value = _setting(db, ADMIN_SHIFT_INSPECTIONS_KEY, []) return value if isinstance(value, list) else []` (стр. 7279)
- `_compute_shift_attendancedef _compute_shift_attendance( inspections: list[dict], worker_id: str, date_from: date, date_to: date,` (стр. 7289)
- `_period_to_date_rangedef _period_to_date_range(period: str) -> tuple[date, date]: """ Преобразует строковый период в диапазон дат (date_from, date_to). - ``week`` → последние 7 дней - ``month`` → после` (стр. 7397)
- `_admin_shift_owner_bot_statedef _admin_shift_owner_bot_state(db: Session) -> dict[str, Any]: value = _setting(db, ADMIN_SHIFT_OWNER_BOT_STATE_KEY, {"pendingIssueByChat": {}}) return value if isinstance(value,` (стр. 7443)
- `_cleanup_booking_reminder_deliveriesdef _cleanup_booking_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]: threshold = _now() - timedelta(days=14) cleaned: dict[str, str] = {} for key, value in deliv` (стр. 7453)
- `_cleanup_return_reminder_deliveriesdef _cleanup_return_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]: threshold = _now() - timedelta(days=30) cleaned: dict[str, str] = {} for key, value in delive` (стр. 7473)
- `_booking_client_reminder_messagedef _booking_client_reminder_message(booking: Booking) -> str: add_block = _additional_services_block(booking) return ( "Напоминание о записи\n" f"Услуга: {booking.service}{add_blo` (стр. 7493)
- `_booking_worker_reminder_messagedef _booking_worker_reminder_message(booking: Booking, worker_name: str) -> str: add_block = _additional_services_block(booking) return ( f"Напоминание мастеру {worker_name}\n" f"К` (стр. 7515)
- `_dispatch_booking_remindersdef _dispatch_booking_reminders( db: Session, *, target_date: str | None = None, force: bool = False,` (стр. 7537)
- `_latest_completed_visits_querydef _latest_completed_visits_query(): # Как и раньше, выбираем одну запись по created_at, а дату самого визита # проверяем уже после отбора. Старый визит не должен заменить свежий.` (стр. 7823)
- `_dispatch_return_visit_remindersdef _dispatch_return_visit_reminders(db: Session) -> int: reminder_state = _return_reminder_state(db) deliveries = reminder_state.get("deliveries") if not isinstance(deliveries, di` (стр. 7846)
- `_shift_checklist_payloaddef _shift_checklist_payload(entry: dict[str, Any]) -> ShiftChecklistPayload: return ShiftChecklistPayload( id=str(entry.get("id") or ""), workerId=str(entry.get("workerId") or "")` (стр. 7930)
- `_chemistry_stock_itemsdef _chemistry_stock_items(db: Session) -> list[StockItem]: return db.scalars( select(StockItem) .where(StockItem.category == "Химия") .order_by(StockItem.name.asc()) ).all()` (стр. 7984)
- `_latest_shift_checklist_entrydef _latest_shift_checklist_entry( entries: list[dict[str, Any]], worker_id: str, phase: str` (стр. 8000)
- `_clean_data_url_prefixdef _clean_data_url_prefix(data_url: str) -> str: return data_url.split(",", 1)[1] if "," in data_url else data_url` (стр. 8022)
- `_decode_data_url_imagedef _decode_data_url_image(data_url: str) -> tuple[str, bytes]: raw = data_url.strip() if not raw.startswith("data:image/"):` (стр. 8030)
- `_admin_shift_inspection_suppliesdef _admin_shift_inspection_supplies(db: Session) -> list[dict[str, Any]]: items = db.scalars( select(StockItem) .where(StockItem.category.in_(("Химия", "Расходники"))) .order_by(S` (стр. 8096)
- `_admin_shift_inspection_payloaddef _admin_shift_inspection_payload( entry: dict[str, Any],` (стр. 8154)
- `_admin_shift_captiondef _admin_shift_caption(entry: dict[str, Any]) -> str: checked_supplies = [ item.get("name") for item in entry.get("supplies", []) if isinstance(item, dict) and item.get("checked"` (стр. 8243)
- `_admin_shift_owner_inline_keyboarddef _admin_shift_owner_inline_keyboard(inspection_id: str) -> dict[str, Any]: return { "inline_keyboard": [ [ { "text": "Подтвердить", "callback_data": f"shiftapprove:{inspection_i` (стр. 8295)
- `_notify_owner_about_admin_shiftdef _notify_owner_about_admin_shift(db: Session, entry: dict[str, Any]) -> None: caption = _admin_shift_caption(entry) mime_type, photo_bytes = _decode_data_url_image( str(entry.ge` (стр. 8323)
- `_apply_admin_shift_reviewdef _apply_admin_shift_review( db: Session, inspection_id: str, *, action: str, issue_note: str, owner_actor_id: str,` (стр. 8393)
- `_serialize_state_datetimedef _serialize_state_datetime(value: datetime | None) -> str | None: if value is None: return None return _as_utc(value).isoformat()` (стр. 8513)
- `_parse_state_datetimedef _parse_state_datetime(value: Any) -> datetime | None: if not value: return None if not isinstance(value, str):` (стр. 8525)
- `_owner_database_reset_statedef _owner_database_reset_state(db: Session) -> dict[str, Any] | None: row = db.get(AppSetting, OWNER_DATABASE_RESET_SETTING_KEY) if row is None or not isinstance(row.value, dict):` (стр. 8547)
- `_save_owner_database_reset_statedef _save_owner_database_reset_state( db: Session, value: dict[str, Any]` (стр. 8561)
- `_clear_owner_database_reset_statedef _clear_owner_database_reset_state(db: Session) -> None: row = db.get(AppSetting, OWNER_DATABASE_RESET_SETTING_KEY) if row is not None: db.delete(row) db.flush()` (стр. 8573)
- `_normalize_database_reset_phrasedef _normalize_database_reset_phrase(value: str) -> str: normalized = " ".join(value.replace("\n", " ").split()).strip().upper() return normalized.replace("Ё", "Е")` (стр. 8587)
- `_owner_database_reset_previewdef _owner_database_reset_preview( db: Session,` (стр. 8597)
- `_owner_database_reset_warningsdef _owner_database_reset_warnings( preview: OwnerDatabaseResetPreviewPayload,` (стр. 8651)
- `_perform_owner_database_resetdef _perform_owner_database_reset(db: Session) -> None: db.execute(sa_delete(TelegramLinkCode)) db.execute(sa_delete(Notification)) db.execute(sa_delete(BookingWorker)) db.execute(` (стр. 8693)
- `_dmy_keydef _dmy_key(col): return ( func.substr(col, 7, 4) .op("||")(func.substr(col, 4, 2)) .op("||")(func.substr(col, 1, 2)) )` (стр. 8943)
- `_data_cleanup_resolve_perioddef _data_cleanup_resolve_period(payload: DataCleanupRequest): mode = (payload.mode or "range").strip() or "range" if mode not in ("range", "older_than"):` (стр. 8951)
- `_data_cleanup_collectdef _data_cleanup_collect(db: Session, entities: list[str], period) -> dict[str, list[Any]]: mode, _dmy_from, _dmy_to, parsed_from, parsed_to, bound_a, bound_b = period result: dic` (стр. 8989)
- `_WorkerPayrollTotals._range_filter_dmydef _range_filter_dmy(col): conds = [] if parsed_from or parsed_to: lower_iso = (parsed_from or date.min).strftime("%Y%m%d") upper_iso = (parsed_to or date.max).strftime("%Y%m%d") ` (стр. 8993)
- `_WorkerPayrollTotals._older_filter_dmydef _older_filter_dmy(col, cutoff: date): iso = cutoff.strftime("%Y%m%d") return [_dmy_key(col) <= iso]` (стр. 9002)
- `_WorkerPayrollTotals._created_at_in_scopedef _created_at_in_scope(created_at: datetime | None, fallback_dmy: str | None = None) -> bool: # Для payroll пробуем entry_date, иначе created_at. if fallback_dmy: try: d = parse_` (стр. 9149)
- `_data_cleanup_labeldef _data_cleanup_label(entity: str, obj: Any) -> tuple[str, str]: try: if entity == "bookings": return (f"{getattr(obj, 'date', '')} {getattr(obj, 'time', '')} · {getattr(obj, 'se` (стр. 9192)
- `_data_cleanup_preview_payloaddef _data_cleanup_preview_payload(db: Session, payload: DataCleanupRequest) -> DataCleanupPreviewPayload: period = _data_cleanup_resolve_period(payload) mode, dmy_from, dmy_to, _pa` (стр. 9219)
- `_trash_get_entitydef _trash_get_entity(obj_type: str, entity_id: str, db: Session) -> Any | None: mapping = { "bookings": Booking, "clients": Client, "incomes": Income, "expenses": Expense, "piggy"` (стр. 9295)
- `_trash_purge_expireddef _trash_purge_expired(db: Session) -> int: now = _now() expired = db.scalars( select(TrashItem).where( TrashItem.purged_at.is_(None), TrashItem.restored_at.is_(None), TrashItem.` (стр. 9312)
- `_parse_datedef _parse_date(s: str) -> date | None: if "." in s: parts = s.split(".") try: return date(int(parts[2]), int(parts[1]), int(parts[0])) except (ValueError, IndexError):` (стр. 9705)
- `_owner_export_filedef _owner_export_file( db: Session, actor_id: str, kind: str, segment: str = "all", date_from: str | None = None, date_to: str | None = None,` (стр. 9731)
- `_WorkerPayrollTotals._in_rangedef _in_range(d: str | None) -> bool: if not d: return True parsed = _parse_date(d) if not parsed: return True if parsed_from and parsed < parsed_from: return False if parsed_to an` (стр. 9891)
- `_live_piggy_querydef _live_piggy_query(): tx = PiggyBankTransaction return select(tx).where( tx.deleted_at.is_(None), or_( tx.transaction_type.not_in(BOOKING_BOUND_PIGGY_TX_TYPES), tx.booking_id.is` (стр. 10008)
- `_live_piggy_transactionsdef _live_piggy_transactions( db: Session, *, types: Iterable[str] | None = None, start: date | None = None, end: date | None = None,` (стр. 10023)
- `_transaction_bookingsdef _transaction_bookings(db: Session, transactions, bookings, *, summary_only=False) -> dict[str, Booking]: """Движение и визит могут относиться к разным периодам.""" known = {b.i` (стр. 10041)
- `_piggy_bank_export_filedef _piggy_bank_export_file( db: Session, actor_id: str, date_from: str | None = None, date_to: str | None = None, resource_group: str | None = None,` (стр. 10056)
- `_download_responsedef _download_response(export_file: GeneratedExport) -> Response: return Response( content=export_file.content, media_type=export_file.media_type, headers={ "Content-Disposition": ` (стр. 10125)
- `class _PartialBroadcastError(Exception):` (стр. 10145)
- ...ещё 212

### backend/app/migrations_extra.py (445 строк)

Классы и функции (14):

- `_detailing_boxdef _detailing_box() -> str: from .main import DETAILING_REQUEST_BOX # lazy: нет цикла на импорте return DETAILING_REQUEST_BOX` (стр. 38)
- `_quote_literaldef _quote_literal(value: str) -> str: """Безопасный SQL-литерал: значение только из внутренних констант.""" if "\x00" in value: raise ValueError("NUL byte in SQL literal") return ` (стр. 44)
- `_slot_active_predicate_sqldef _slot_active_predicate_sql() -> str: """Предикат слота = семантика app-проверки (BOOKING_ACTIVE_STATUSES). Completed/cancelled/no_show/admin_review слот не блокируют: так требу` (стр. 51)
- `upgrade_slot_unique_indexdef upgrade_slot_unique_index() -> str: from sqlalchemy import inspect as sa_inspect from sqlalchemy import text from sqlalchemy.exc import OperationalError from .database import e` (стр. 64)
- `upgrade_op_keysdef upgrade_op_keys() -> str: from sqlalchemy import inspect as sa_inspect from sqlalchemy import text from sqlalchemy.exc import OperationalError from .database import engine insp` (стр. 115)
- `upgrade_deposit_op_keydef upgrade_deposit_op_key() -> str: """003: DepositTransaction.op_key + UNIQUE (replay пополнений/корректировок).""" from sqlalchemy import inspect as sa_inspect from sqlalchemy i` (стр. 147)
- `_deposit_month_rowsdef _deposit_month_rows(engine): from sqlalchemy import text with engine.connect() as connection: return connection.execute( text( "SELECT id, subscription, wash_total, balance_aft` (стр. 182)
- `upgrade_deposit_month_numericdef upgrade_deposit_month_numeric() -> str: """004: DepositMonth Float -> NUMERIC(18,2) + UNIQUE(client_id, month). - Preflight: все значения обязаны быть конечными (NaN/Inf -> def` (стр. 194)
- `upgrade_booking_money_split_snapshotdef upgrade_booking_money_split_snapshot() -> str: """005: Booking.money_split_snapshot (заморозка авто-сплита). Урок прод-инцидента 27.09.2026: колонка была добавлена только в тел` (стр. 275)
- `upgrade_booking_main_outsourcedef upgrade_booking_main_outsource() -> str: """006: аутсорс основной услуги и ссылка на исполнителя. Таблицу outsourcers создаёт create_all. Колонки — только версионным путём (см.` (стр. 307)
- `upgrade_booking_cancel_reasondef upgrade_booking_cancel_reason() -> str: """007: причина отмены/неявки записи (cancel_reason, cancel_comment, cancelled_at, cancelled_by). Только версионным путём (см. урок в 00` (стр. 342)
- `upgrade_deposit_month_wash_snapshotdef upgrade_deposit_month_wash_snapshot() -> str: """Add nullable counts to closed months without guessing the historical plan.""" from sqlalchemy import inspect from .database imp` (стр. 368)
- `upgrade_payment_accountingdef upgrade_payment_accounting() -> str: """Identify historical owner-share payouts and normalize deposit booking dates.""" from sqlalchemy import inspect, text from .database impo` (стр. 385)
- `upgrade_additional_worker_indexdef upgrade_additional_worker_index() -> str: """Поиск назначений мастера на допуслуги в календаре и зарплатах.""" from .database import engine with engine.begin() as connection: c` (стр. 422)

### backend/app/models.py (949 строк)

Классы и функции (38):

- `utc_nowdef utc_now() -> datetime: return datetime.now(UTC)` (стр. 31)
- `class Client(Base):` (стр. 35)
- `class _StaffRoles(TypeDecorator[list[str]]):` (стр. 80)
- `_StaffRoles.process_result_valuedef process_result_value(self, value, dialect) -> list[str]: if isinstance(value, str):` (стр. 86)
- `class StaffUser(Base):` (стр. 96)
- `class Service(Base):` (стр. 146)
- `class Box(Base):` (стр. 172)
- `class ScheduleEntry(Base):` (стр. 183)
- `class Outsourcer(Base):` (стр. 194)
- `class Booking(Base):` (стр. 209)
- `class BookingWorker(Base):` (стр. 309)
- `class BookingAdditionalService(Base):` (стр. 329)
- `class BookingMaterial(Base):` (стр. 355)
- `class AdditionalServiceWorker(Base):` (стр. 378)
- `class Notification(Base):` (стр. 399)
- `class StockCategory(Base):` (стр. 418)
- `class StockItem(Base):` (стр. 440)
- `class Expense(Base):` (стр. 460)
- `class StockWriteOff(Base):` (стр. 486)
- `class Penalty(Base):` (стр. 513)
- `class PayrollEntry(Base):` (стр. 540)
- `class TelegramLinkCode(Base):` (стр. 575)
- `class AppSetting(Base):` (стр. 590)
- `class UploadedFile(Base):` (стр. 597)
- `class DataConsent(Base):` (стр. 607)
- `class Income(Base):` (стр. 615)
- `class WeeklyArchive(Base):` (стр. 644)
- `class PiggyBankTransaction(Base):` (стр. 662)
- `class DepositTransaction(Base):` (стр. 703)
- `class DepositMonth(Base):` (стр. 727)
- `class OwnerProfitShare(Base):` (стр. 753)
- `class DataCleanupBatch(Base):` (стр. 775)
- `class TrashItem(Base):` (стр. 804)
- `class AuditLog(Base):` (стр. 835)
- `class PiggyDeletion(Base):` (стр. 861)
- `class SchemaMigration(Base):` (стр. 871)
- `class Outbox(Base):` (стр. 888)
- `class PiggyCashCount(Base):` (стр. 923)

### backend/app/money_formula.py (58 строк)

Классы и функции (2):

- `formula_signaturedef formula_signature( *, piggy_pay_type: str | None, piggy_pay_value: int | None, owner_pay_type: str | None, owner_pay_value: int | None, owner_split_enabled: bool | None,` (стр. 12)
- `formula_tail_errordef formula_tail_error( *, piggy_pay_type: str | None, piggy_pay_value: int | None, owner_pay_type: str | None, owner_pay_value: int | None, owner_split_enabled: bool | None,` (стр. 30)

### backend/app/outbox.py (424 строк)

Классы и функции (12):

- `_get_stop_eventdef _get_stop_event(): import threading global _outbox_stop_event if _outbox_stop_event is None: _outbox_stop_event = threading.Event() return _outbox_stop_event` (стр. 42)
- `stop_outbox_workerdef stop_outbox_worker(*, timeout: float = 10.0) -> None: """Кооперативная остановка воркера (lifespan shutdown). No-op если не запущен.""" global outbox_thread event = _outbox_sto` (стр. 52)
- `google_op_keydef google_op_key(booking_id: str, action: str) -> str: return f"google:{booking_id}:{action}"` (стр. 84)
- `enqueue_google_syncdef enqueue_google_sync(db, booking_id: str, action: str): """Положить задание в outbox в текущей транзакции (коалесцирование). Повторная постановка той же (booking, action) обновл` (стр. 88)
- `_backoff_secondsdef _backoff_seconds(attempts: int) -> int: if attempts <= 0: return 0 if attempts <= len(BACKOFF_SECONDS):` (стр. 135)
- `_claim_batchdef _claim_batch( db, settings, *, limit: int, worker_id: str, tg_ids: tuple[str, ...] | None, tg_backlog: bool,` (стр. 143)
- `deliver_google_rowdef deliver_google_row(db, settings, row) -> bool: """Доставить одну строку (возвращает ok). Мутации — в сессии, коммит снаружи.""" from .google_calendar import sync_booking_to_cal` (стр. 206)
- `enqueue_tg_messagedef enqueue_tg_message(db, chat_id: str | None, text: str): """TG-уведомление жизненного цикла брони — строкой в текущей транзакции. Каждое событие отдельно (коалесцирования нет — ` (стр. 221)
- `deliver_tg_rowdef deliver_tg_row(db, settings, row) -> bool | str: """Доставить TG-строку. Возвращает True / "gone" для отравленных.""" from .models import utc_now try: from backend.bot import T` (стр. 250)
- `process_outbox_batchdef process_outbox_batch( *, limit: int = BATCH_LIMIT, worker_id: str | None = None, deliver: Callable | None = None, tg_ids: tuple[str, ...] | None = None, tg_backlog: bool = Fals` (стр. 281)
- `run_outbox_workerdef run_outbox_worker( stop_event=None, *, interval_s: float = 30,` (стр. 374)
- `start_outbox_worker_if_configureddef start_outbox_worker_if_configured() -> bool: """Запустить обработку очереди, если доступен хотя бы один канал.""" from .config import get_settings from .database import Session` (стр. 393)

### backend/app/piggy_reporting.py (73 строк)

Классы и функции (6):

- `piggy_daydef piggy_day(value: str | None) -> date | None: if not value: return None try: if "." in value: day, month, year = value.split(".") return date(int(year), int(month), int(day)) re` (стр. 19)
- `in_piggy_perioddef in_piggy_period(value: str | None, start: date | None, end: date | None) -> bool: if start is None and end is None: return True day = piggy_day(value) return day is not None an` (стр. 31)
- `class PiggyPeriod: opening: Decimal = Decimal(0)` (стр. 39)
- `PiggyPeriod.netdef net(self) -> Decimal: return sum(self.by_type.values(), Decimal(0))` (стр. 45)
- `PiggyPeriod.closingdef closing(self) -> Decimal: return self.opening + self.net` (стр. 49)
- `period_balancesdef period_balances( ledger: Iterable[PiggyBankTransaction], groups: Iterable[str], start: date | None, end: date | None,` (стр. 53)

### backend/app/piggy_rules.py (72 строк)

Классы и функции (6):

- `class PiggyRule: mode: str value: int bank: str before_wages: bool = False @classmethod def from_service(cls, service, g` (стр. 9)
- `PiggyRule.from_servicedef from_service(cls, service, group: str): mode = getattr(service, "piggy_pay_type", "") or "" value = int(getattr(service, "piggy_pay_value", 0) or 0) # Стандарт детейлинга всегд` (стр. 16)
- `PiggyRule.calculation_basedef calculation_base(self, net_price: int, remaining: int) -> int: return net_price if self.before_wages else remaining` (стр. 27)
- `PiggyRule.amountdef amount(self, base: int, available: int) -> int: if self.mode == "percent": claimed = (base * self.value + 50) // 100 elif self.mode == "fixed": claimed = self.value elif self.m` (стр. 30)
- `PiggyRule.labeldef label(self, base: int) -> str: if self.mode == "percent": return f"{self.value}% от {base} ₽" if self.mode == "fixed": return f"Фикс {self.value}₽" return "Остаток"` (стр. 41)
- `additional_sharesdef additional_shares(service, rule: PiggyRule, price: int, paid: int, *, outsourced: bool) -> tuple[int, int, int]: """Аутсорс вычитается до распределения. Выплата мастеру зарезер` (стр. 49)

### backend/app/piggy_weekly.py (92 строк)

Классы и функции (3):

- `saturday_ofdef saturday_of(day: date) -> date: return day - timedelta(days=(day.weekday() - 5) % 7)` (стр. 19)
- `_created_atdef _created_at(tx: PiggyBankTransaction) -> datetime: # В журнале встречаются и aware, и naive значения. return tx.created_at.replace(tzinfo=None) if isinstance(tx.created_at, dat` (стр. 23)
- `weekly_balancesdef weekly_balances( transactions: list[PiggyBankTransaction], visible: list[PiggyBankTransactionPayload], groups: tuple[str, ...], today: date, parse_day: Callable[[str], date | N` (стр. 28)

### backend/app/report_queries.py (113 строк)

Классы и функции (8):

- `id_batchesdef id_batches(ids: Iterable[str]) -> Iterator[list[str]]: """Ограничить число параметров IN, в том числе на старых SQLite.""" remaining = iter(ids) while batch := list(islice(rema` (стр. 24)
- `in_perioddef in_period(query, column, start: date | None, end: date | None): """Предварительный отбор DD.MM.YYYY. Точную валидацию даты оставляем вызывающему.""" if not (start or end):` (стр. 31)
- `booking_split_optionsdef booking_split_options(): # Не перемножаем мастеров, материалы и допуслуги в одном JOIN. return ( joinedload(Booking.worker_links), selectinload(Booking.materials), selectinload` (стр. 45)
- `class SplitCatalog: services: dict[str, Service] stock: dict[str, StockItem] def load_split_catalog(db: Session, service` (стр. 55)
- `load_split_catalogdef load_split_catalog(db: Session, services: Iterable[Service] | None = None) -> SplitCatalog: if services is None: services = db.scalars(select(Service)) by_id = {s.id: s for s i` (стр. 60)
- `split_servicedef split_service(db: Session, service_id: str | None, catalog: SplitCatalog | None): if not service_id: return None return catalog.services.get(service_id) if catalog is not None ` (стр. 76)
- `class ReportSplits: catalog: SplitCatalog transactions: dict[str, list[PiggyBankTransaction]] = field(default_factory=di` (стр. 83)
- `load_report_splitsdef load_report_splits(db: Session, bookings: list[Booking]) -> ReportSplits: """Фактические проводки по дате заказа, включая выплаты за пределами периода.""" result = ReportSplits` (стр. 91)

### backend/app/routers/__init__.py (1 строк)

### backend/app/routers/cron.py (168 строк)

Роуты (4):

```
  `GET /api/cron/google-sync` -> `run_google_calendar_sync_cron` (декоратор: стр. 30)
  `GET /api/cron/outbox` -> `run_outbox_cron` (декоратор: стр. 55)
  `GET /api/cron/reminders` -> `run_reminders_cron` (декоратор: стр. 77)
  `GET /api/cron/reports` -> `run_reports_cron` (декоратор: стр. 109)
```

### backend/app/routers/debug.py (164 строк)

Роуты (3):

```
  `GET /api/debug/db` -> `debug_db` (декоратор: стр. 25)
  `GET /api/debug/mojibake-scan` -> `debug_mojibake_scan` (декоратор: стр. 111)
  `POST /api/debug/mojibake-repair` -> `debug_mojibake_repair` (декоратор: стр. 121)
```

Классы и функции (1):

- `_mojibake_scan_rowsdef _mojibake_scan_rows(db: Session) -> list[dict]: """Найти строки-кандидаты mojibake: строгий ремонт меняет значение.""" rows: list[dict] = [] for model, fields in _TEXT_REPAIR_T` (стр. 61)

### backend/app/runtime_migrations.py (281 строк)

Классы и функции (9):

- `migration_lockdef migration_lock( lock_dir: Path, *, timeout_s: float = 900, stale_after_s: float = 600,` (стр. 42)
- `_ensure_versions_tabledef _ensure_versions_table(engine) -> None: from sqlalchemy.exc import OperationalError from .models import SchemaMigration try: SchemaMigration.__table__.create(bind=engine, check` (стр. 94)
- `get_applied_versionsdef get_applied_versions(engine, *, create_if_missing: bool = True) -> set[str]: """Множество записанных версий. ``create_if_missing=False`` — строго read-only: таблицы нет → пусто` (стр. 110)
- `plandef plan(engine, *, extra_ids: list[str] | None = None) -> dict: """Строго read-only preflight: диалект, таблицы, применённые/pending версии.""" from sqlalchemy import inspect as s` (стр. 130)
- `_record_versiondef _record_version(engine, version: str) -> None: from .models import SchemaMigration, utc_now with engine.begin() as connection: connection.execute( SchemaMigration.__table__.ins` (стр. 153)
- `run_startup_migrationsdef run_startup_migrations( baseline_fn: Callable[[], None], *, engine=None, lock_dir: Path | None = None, lock_timeout_s: float = 900, extra_migrations: list[ExtraMigration] | Non` (стр. 171)
- `_apply_all_under_lockdef _apply_all_under_lock( eng, baseline_fn: Callable[[], None], extras: list[ExtraMigration]` (стр. 206)
- `downgradedef downgrade(version: str) -> None: """Downgrade отдельных версий не поддерживается. Рантайм-DDL (ADD COLUMN / backfill / CREATE INDEX) частично необратим без потери данных. Откат` (стр. 252)
- `maindef main(argv: list[str]) -> int: from .database import engine as default_engine command = argv[1] if len(argv) > 1 else "plan" if command == "plan": print(json.dumps(plan(default_` (стр. 265)

### backend/app/schemas.py (2993 строк)

Классы и функции (273):

- `normalize_person_namedef normalize_person_name(value: str) -> str: normalized = re.sub(r"\s+", " ", value).strip() if len(normalized) < 1: raise ValueError("Введите настоящее имя") if not NAME_PATTERN.` (стр. 52)
- `normalize_phone_digitsdef normalize_phone_digits(value: str) -> str: digits = re.sub(r"\D", "", value) if len(digits) == 10: digits = f"7{digits}" elif len(digits) == 11 and digits[0] in {"7", "8"}: dig` (стр. 61)
- `normalize_phonedef normalize_phone(value: str) -> str: digits = normalize_phone_digits(value) return f"+7 ({digits[1:4]}) {digits[4:7]}-{digits[7:9]}-{digits[9:11]}"` (стр. 74)
- `normalize_vehicle_namedef normalize_vehicle_name(value: str) -> str: normalized = re.sub(r"\s+", " ", value).strip() letters_only = "".join(char for char in normalized if char.isalpha()) if not normaliz` (стр. 79)
- `normalize_platedef normalize_plate(value: str, plate_type: str = "russian") -> str: if plate_type == "foreign": normalized = re.sub(r"[^A-Za-z0-9]", "", value).lower() if not normalized: raise Va` (стр. 95)
- `_coerce_money_intdef _coerce_money_int(value: Any) -> int: """Coerce Decimal/float/str monetary values to int rubles (ROUND_HALF_UP). Handles Decimal('15881.54') from DB Numeric(18,2) that would ot` (стр. 158)
- `class ClientVehiclePayload(BaseModel):` (стр. 178)
- `ClientVehiclePayload.validate_vehicledef validate_vehicle(self) -> ClientVehiclePayload: if self.car.strip():` (стр. 185)
- `class ClientProfilePayload(BaseModel):` (стр. 193)
- `class ClientProfileInput(BaseModel):` (стр. 204)
- `ClientProfileInput.validate_namedef validate_name(cls, value: str) -> str: return normalize_person_name(value)` (стр. 215)
- `ClientProfileInput.validate_phonedef validate_phone(cls, value: str) -> str: if not value.strip():` (стр. 220)
- `ClientProfileInput.validate_vehicledef validate_vehicle(self) -> ClientProfileInput: if self.plate.strip():` (стр. 226)
- `class ClientSummaryPayload(BaseModel):` (стр. 232)
- `class ClientCreateRequest(BaseModel):` (стр. 257)
- `ClientCreateRequest.validate_namedef validate_name(cls, value: str) -> str: return normalize_person_name(value)` (стр. 268)
- `ClientCreateRequest.validate_phonedef validate_phone(cls, value: str) -> str: if not value.strip():` (стр. 273)
- `ClientCreateRequest.validate_vehicledef validate_vehicle(self) -> ClientCreateRequest: if self.car.strip():` (стр. 279)
- `class WorkerPayload(BaseModel):` (стр. 287)
- `class PayrollEntryPayload(BaseModel):` (стр. 308)
- `PayrollEntryPayload._validate_amountdef _validate_amount(cls, value: Any) -> int: return _coerce_money_int(value)` (стр. 322)
- `class WorkerPayrollBookingPayload(BaseModel):` (стр. 326)
- `class WorkerProfileSummary(BaseModel):` (стр. 341)
- `class WorkerPayrollSummaryPayload(BaseModel):` (стр. 347)
- `class SalaryBookingItem(BaseModel):` (стр. 375)
- `class SalaryPayoutItem(BaseModel):` (стр. 401)
- `class SalaryDetailResponse(BaseModel):` (стр. 409)
- `class PaySalaryRequest(BaseModel):` (стр. 430)
- `class PaySalaryResponse(BaseModel):` (стр. 442)
- `class BookingWorkerPayload(BaseModel):` (стр. 449)
- `class BookingServiceItem(BaseModel):` (стр. 459)
- `class AdditionalServiceWorkerPayload(BaseModel):` (стр. 466)
- `class AdditionalServicePayload(BaseModel):` (стр. 474)
- `class AddAdditionalServiceRequest(BaseModel):` (стр. 489)
- `class UpdateAdditionalServiceRequest(BaseModel):` (стр. 501)
- `class OutsourcerPayload(BaseModel):` (стр. 512)
- `class OutsourcerCreateRequest(BaseModel):` (стр. 520)
- `class OutsourcerUpdateRequest(BaseModel):` (стр. 526)
- `class BookingPayload(BaseModel):` (стр. 547)
- `class WorkerCalendarBookingPayload(BaseModel):` (стр. 587)
- `class BookingAvailabilitySlotPayload(BaseModel):` (стр. 606)
- `class BookingAvailabilityPayload(BaseModel):` (стр. 615)
- `class NotificationPayload(BaseModel):` (стр. 621)
- `class StockCategoryPayload(BaseModel):` (стр. 630)
- `class StockItemPayload(BaseModel):` (стр. 636)
- `class BookingMaterialPayload(BaseModel):` (стр. 646)
- `class ShiftChecklistItemPayload(BaseModel):` (стр. 657)
- `class ShiftChecklistPayload(BaseModel):` (стр. 666)
- `class ShiftChecklistSubmitItem(BaseModel):` (стр. 676)
- `class ShiftChecklistSubmitRequest(BaseModel):` (стр. 681)
- `class AdminShiftInspectionSupplyPayload(BaseModel):` (стр. 687)
- `class AdminShiftInspectionMasterPayload(BaseModel):` (стр. 696)
- `class AdminShiftInspectionPayload(BaseModel):` (стр. 702)
- `class AdminShiftInspectionSubmitSupply(BaseModel):` (стр. 719)
- `class AdminShiftInspectionSubmitMaster(BaseModel):` (стр. 724)
- `class AdminShiftInspectionSubmitRequest(BaseModel):` (стр. 729)
- `class AdminShiftInspectionReviewRequest(BaseModel):` (стр. 737)
- `class OwnerShiftOpeningRequest(BaseModel):` (стр. 742)
- `class ExpensePayload(BaseModel):` (стр. 747)
- `class PenaltyPayload(BaseModel):` (стр. 758)
- `class TelegramLinkCodePayload(BaseModel):` (стр. 770)
- `normalize_split_orderdef normalize_split_order(order: list[str] | None) -> list[str]: """Полный порядок из частичного: мусор и дубли выкидываются, пусто = классика, иначе недостающие шаги дописываются ` (стр. 779)
- `class ServicePayload(BaseModel):` (стр. 794)
- `ServicePayload._non_negative_consumptiondef _non_negative_consumption(cls, value: Any) -> Any: if value is None: return None try: return max(0, int(value)) except (TypeError, ValueError):` (стр. 821)
- `ServicePayload._clamp_pay_values_and_orderdef _clamp_pay_values_and_order(self) -> Self: # H1: граница доверия — проценты всегда 0..100, фиксы неотрицательны. # Раньше 500% или отрицательный фикс записывались молча и ломал` (стр. 830)
- `class SplitPreviewDopWorker(BaseModel):` (стр. 851)
- `class SplitPreviewDop(BaseModel):` (стр. 857)
- `class SplitPreviewRequest(BaseModel):` (стр. 867)
- `class SplitPreviewAsvcPiggy(BaseModel):` (стр. 878)
- `class SplitPreviewStep(BaseModel):` (стр. 884)
- `class SplitPreviewResponse(BaseModel):` (стр. 892)
- `class OwnerWeightItem(BaseModel):` (стр. 909)
- `class OwnerPayoutSettings(BaseModel):` (стр. 914)
- `class DetailingRequestCreateRequest(BaseModel):` (стр. 920)
- `DetailingRequestCreateRequest.validate_cardef validate_car(cls, value: str | None) -> str | None: if value is None: return None return normalize_vehicle_name(value)` (стр. 929)
- `DetailingRequestCreateRequest.validate_plate_fielddef validate_plate_field(self) -> DetailingRequestCreateRequest: if self.plate is not None: if not self.plate.strip():` (стр. 935)
- `class BoxPayload(BaseModel):` (стр. 944)
- `class SchedulePayload(BaseModel):` (стр. 953)
- `class AdminNotificationSettings(BaseModel):` (стр. 961)
- `class AdminProfilePayload(BaseModel):` (стр. 969)
- `class WorkerNotificationSettings(BaseModel):` (стр. 976)
- `class WorkerProfilePayload(BaseModel):` (стр. 984)
- `class OperatingMode(str, Enum):` (стр. 995)
- `class OwnerCompanyPayload(BaseModel):` (стр. 1000)
- `class OwnerNotificationSettings(BaseModel):` (стр. 1010)
- `OwnerNotificationSettings._coerce_hoursdef _coerce_hours(self) -> OwnerNotificationSettings: if "bookingReminderHours" not in self.model_fields_set and "bookingReminderDays" in self.model_fields_set and self.bookingRemi` (стр. 1022)
- `class OwnerIntegrationsPayload(BaseModel):` (стр. 1032)
- `class GoogleCredentialsPayload(BaseModel):` (стр. 1039)
- `class GoogleInvitePayload(BaseModel):` (стр. 1047)
- `class OwnerSecurityPayload(BaseModel):` (стр. 1053)
- `class AuthSessionPayload(BaseModel):` (стр. 1057)
- `class EmployeeSettingPayload(BaseModel):` (стр. 1066)
- `class WorkerCreateRequest(BaseModel):` (стр. 1077)
- `class PayrollEntryCreateRequest(BaseModel):` (стр. 1089)
- `PayrollEntryCreateRequest.validate_whole_rublesdef validate_whole_rubles(cls, value: float) -> float: # W4-002: учёт в целых рублях (money_int/ROUND_HALF_UP везде ниже по # пайплайну) — дробь молча округлилась бы при чтении (10` (стр. 1110)
- `PayrollEntryCreateRequest.validate_notedef validate_note(cls, value: str) -> str: return value.strip()` (стр. 1119)
- `class PayrollEntryUpdateRequest(BaseModel):` (стр. 1123)
- `PayrollEntryUpdateRequest.validate_notedef validate_note(cls, value: str) -> str: return value.strip()` (стр. 1129)
- `class SettingsBundlePayload(BaseModel):` (стр. 1133)
- `class SessionPayload(BaseModel):` (стр. 1143)
- `class SessionBookingHistoryPayload(BaseModel):` (стр. 1156)
- `class IncomePayload(BaseModel):` (стр. 1162)
- `class BootstrapPayload(BaseModel):` (стр. 1173)
- `class ClientRegisterRequest(BaseModel):` (стр. 1195)
- `ClientRegisterRequest.lift_profiledef lift_profile(cls, raw: Any) -> Any: if isinstance(raw, dict) and isinstance(raw.get("profile"), dict):` (стр. 1207)
- `ClientRegisterRequest.validate_namedef validate_name(cls, value: str) -> str: if not value.strip():` (стр. 1216)
- `ClientRegisterRequest.validate_phonedef validate_phone(cls, value: str) -> str: if not value.strip():` (стр. 1223)
- `ClientRegisterRequest.validate_vehicledef validate_vehicle(self) -> ClientRegisterRequest: if self.plate.strip():` (стр. 1229)
- `class ConsentRecordPayload(BaseModel):` (стр. 1235)
- `class ConsentCheckResponse(BaseModel):` (стр. 1240)
- `class StaffLinkRequest(BaseModel):` (стр. 1244)
- `class SwitchRoleRequest(BaseModel):` (стр. 1249)
- `class RolePreviewActor(BaseModel):` (стр. 1253)
- `class RolePreviewOption(BaseModel):` (стр. 1262)
- `class RolePreviewState(BaseModel):` (стр. 1269)
- `class RolePreviewRequest(BaseModel):` (стр. 1286)
- `_normalize_booking_datedef _normalize_booking_date(value: str) -> str: """Нормализует дату записи к канону ДД.ММ.ГГГГ. Принимает и ДД.ММ.ГГГГ, и ГГГГ-ММ-ДД (форматы, которые могут слать клиенты). Остальн` (стр. 1293)
- `_normalize_booking_timedef _normalize_booking_time(value: str) -> str: """Normalize booking time to HH:MM (24h) canonical form. Empty allowed.""" v = value.strip() if not v: return "" m = re.fullmatch(r"` (стр. 1314)
- `class BookingCreateRequest(BaseModel):` (стр. 1328)
- `BookingCreateRequest.validate_datedef validate_date(cls, value: str) -> str: return _normalize_booking_date(value)` (стр. 1361)
- `BookingCreateRequest.validate_timedef validate_time(cls, value: str) -> str: return _normalize_booking_time(value)` (стр. 1366)
- `BookingCreateRequest.validate_client_namedef validate_client_name(cls, value: str) -> str: if not value.strip():` (стр. 1371)
- `BookingCreateRequest.validate_client_phonedef validate_client_phone(cls, value: str) -> str: if not value.strip():` (стр. 1378)
- `BookingCreateRequest.validate_vehicledef validate_vehicle(self) -> BookingCreateRequest: if self.car is not None and self.car.strip():` (стр. 1384)
- `class AddBookingServiceRequest(BaseModel):` (стр. 1392)
- `class BookingUpdateRequest(BaseModel):` (стр. 1399)
- `BookingUpdateRequest.validate_cancel_reasondef validate_cancel_reason(cls, value: str | None) -> str | None: if value is None: return None value = value.strip() if value and value not in CANCEL_REASON_CODES: raise ValueErro` (стр. 1429)
- `BookingUpdateRequest.validate_datedef validate_date(cls, value: str | None) -> str | None: if value is None: return None return _normalize_booking_date(value)` (стр. 1439)
- `BookingUpdateRequest.validate_timedef validate_time(cls, value: str | None) -> str | None: if value is None: return None return _normalize_booking_time(value)` (стр. 1446)
- `BookingUpdateRequest.validate_client_namedef validate_client_name(cls, value: str | None) -> str | None: if value is None: return None return normalize_person_name(value)` (стр. 1453)
- `BookingUpdateRequest.validate_client_phonedef validate_client_phone(cls, value: str | None) -> str | None: if value is None: return None return normalize_phone(value)` (стр. 1460)
- `BookingUpdateRequest.validate_vehicledef validate_vehicle(self) -> BookingUpdateRequest: if self.car is not None and not self.car.strip():` (стр. 1466)
- `class ClientCardUpdateRequest(BaseModel):` (стр. 1479)
- `ClientCardUpdateRequest.validate_namedef validate_name(cls, value: str | None) -> str | None: if value is None: return None return normalize_person_name(value)` (стр. 1497)
- `ClientCardUpdateRequest.validate_phonedef validate_phone(cls, value: str | None) -> str | None: if value is None or not value.strip():` (стр. 1504)
- `ClientCardUpdateRequest.validate_vehicledef validate_vehicle(self) -> ClientCardUpdateRequest: if self.car is not None and not self.car.strip():` (стр. 1510)
- `class NotificationCreateRequest(BaseModel):` (стр. 1523)
- `class ReadAllNotificationsRequest(BaseModel):` (стр. 1530)
- `class WorkerBroadcastRequest(BaseModel):` (стр. 1534)
- `class WorkerBroadcastResponse(BaseModel):` (стр. 1541)
- `class StockItemCreateRequest(BaseModel):` (стр. 1548)
- `class StockItemUpdateRequest(BaseModel):` (стр. 1557)
- `class StockCategoryCreateRequest(BaseModel):` (стр. 1566)
- `class StockCategoryUpdateRequest(BaseModel):` (стр. 1571)
- `class StockWriteOffRequest(BaseModel):` (стр. 1576)
- `class StockWriteOffPayload(BaseModel):` (стр. 1580)
- `class IncomeCreateRequest(BaseModel):` (стр. 1598)
- `IncomeCreateRequest.validate_sourcedef validate_source(cls, value: str) -> str: stripped = value.strip() if not stripped: raise ValueError("source не может быть пустым или состоять только из пробелов") return stripp` (стр. 1609)
- `IncomeCreateRequest.validate_datedef validate_date(cls, value: str) -> str: parse_dmy(value) return value.strip()` (стр. 1617)
- `class ExpenseCreateRequest(BaseModel):` (стр. 1622)
- `ExpenseCreateRequest.validate_datedef validate_date(cls, value: str) -> str: parse_dmy(value) return value.strip()` (стр. 1636)
- `class PenaltyCreateRequest(BaseModel):` (стр. 1641)
- `class OwnerReminderDispatchRequest(BaseModel):` (стр. 1647)
- `class OwnerReminderDispatchPayload(BaseModel):` (стр. 1652)
- `class StaffLoginRequest(BaseModel):` (стр. 1660)
- `class ChangePasswordRequest(BaseModel):` (стр. 1665)
- `class OwnerDatabaseResetPreviewPayload(BaseModel):` (стр. 1670)
- `class OwnerDatabaseResetStartRequest(BaseModel):` (стр. 1685)
- `class OwnerDatabaseResetApproveRequest(BaseModel):` (стр. 1689)
- `class OwnerDatabaseResetExecuteRequest(BaseModel):` (стр. 1695)
- `class OwnerDatabaseResetStartPayload(BaseModel):` (стр. 1699)
- `class OwnerDatabaseResetApprovePayload(BaseModel):` (стр. 1708)
- `class OwnerDatabaseResetExecutePayload(BaseModel):` (стр. 1716)
- `class ContentAboutPayload(BaseModel):` (стр. 1721)
- `class ContentServicePayload(BaseModel):` (стр. 1727)
- `class ContentWorksPayload(BaseModel):` (стр. 1738)
- `class ContentStatsPayload(BaseModel):` (стр. 1744)
- `class ContentTitlePayload(BaseModel):` (стр. 1749)
- `ContentTitlePayload.to_full_titledef to_full_title(self) -> str: return f"{self.before}{self.highlight}{self.after}"` (стр. 1754)
- `class ContentHeroPayload(BaseModel):` (стр. 1758)
- `class ContentPayload(BaseModel):` (стр. 1774)
- `class ContactPayload(BaseModel):` (стр. 1781)
- `class ResetPasswordRequest(BaseModel):` (стр. 1788)
- `class GenericMessage(BaseModel):` (стр. 1792)
- `class TelegramDeliveryResult(BaseModel):` (стр. 1796)
- `class TelegramBroadcastPayload(BaseModel):` (стр. 1802)
- `class OwnerExportDeliveryPayload(BaseModel):` (стр. 1808)
- `class ShiftAttendancePayload(BaseModel):` (стр. 1815)
- `class ExpenseUpdateRequest(BaseModel):` (стр. 1826)
- `ExpenseUpdateRequest.validate_titledef validate_title(cls, value: str | None) -> str | None: if value is None: return None stripped = value.strip() if not stripped: raise ValueError("title не может быть пустым или с` (стр. 1836)
- `ExpenseUpdateRequest.validate_datedef validate_date(cls, value: str | None) -> str | None: if value is None: return None parse_dmy(value) return value.strip()` (стр. 1846)
- `ExpenseUpdateRequest.require_at_least_one_fielddef require_at_least_one_field(self) -> ExpenseUpdateRequest: if all(v is None for v in [self.title, self.amount, self.category, self.date, self.note, self.resourceGroup]):` (стр. 1853)
- `class IncomeUpdateRequest(BaseModel):` (стр. 1859)
- `IncomeUpdateRequest.validate_sourcedef validate_source(cls, value: str | None) -> str | None: if value is None: return None stripped = value.strip() if not stripped: raise ValueError("source не может быть пустым или` (стр. 1868)
- `IncomeUpdateRequest.validate_datedef validate_date(cls, value: str | None) -> str | None: if value is None: return None parse_dmy(value) return value.strip()` (стр. 1878)
- `IncomeUpdateRequest.require_at_least_one_fielddef require_at_least_one_field(self) -> IncomeUpdateRequest: # Use model_fields_set to detect explicitly provided fields (including null). # This allows {"note": null} to pass as a` (стр. 1885)
- `class PiggyBankTransactionPayload(BaseModel):` (стр. 1893)
- `class _PiggyOperationRequest(BaseModel):` (стр. 1935)
- `_PiggyOperationRequest.normalize_request_keydef normalize_request_key(cls, value: str | None) -> str | None: return (value or "").strip() or None` (стр. 1941)
- `class PiggyBankWithdrawRequest(_PiggyOperationRequest):` (стр. 1945)
- `PiggyBankWithdrawRequest.validate_datedef validate_date(cls, value: str) -> str: parse_dmy(value) return value.strip()` (стр. 1971)
- `PiggyBankWithdrawRequest.validate_spent_by_namedef validate_spent_by_name(cls, value: str | None) -> str | None: if value is None: return None stripped = value.strip() return stripped or None` (стр. 1977)
- `class PiggyBankAdjustRequest(_PiggyOperationRequest):` (стр. 1984)
- `PiggyBankAdjustRequest.validate_datedef validate_date(cls, value: str) -> str: stripped = value.strip() if stripped: parse_dmy(stripped) return stripped` (стр. 1992)
- `class PiggyBankDepositRequest(_PiggyOperationRequest):` (стр. 1999)
- `PiggyBankDepositRequest.validate_datedef validate_date(cls, value: str) -> str: stripped = value.strip() if stripped: parse_dmy(stripped) return stripped` (стр. 2014)
- `class PiggyBankRepayRequest(_PiggyOperationRequest):` (стр. 2021)
- `PiggyBankRepayRequest.validate_datedef validate_date(cls, value: str) -> str: stripped = (value or "").strip() if stripped: parse_dmy(stripped) return stripped` (стр. 2036)
- `class PiggyBankWashBreakdown(BaseModel):` (стр. 2043)
- `class PiggyBankDetailingBreakdown(BaseModel):` (стр. 2060)
- ...ещё 73

### backend/app/security.py (122 строк)

Классы и функции (6):

- `hash_passworddef hash_password(password: str) -> str: salt = secrets.token_hex(16) digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), PASSWORD_ITERATIONS) ret` (стр. 16)
- `verify_passworddef verify_password(password: str, password_hash: str) -> bool: try: iterations_raw, salt, digest = password_hash.split("$", 2) iterations = int(iterations_raw) except ValueError: ` (стр. 22)
- `secure_equalsdef secure_equals(left: str | None, right: str | None) -> bool: """Сравнение секретов без утечки времени и без 500 на не-ASCII. hmac.compare_digest(str, str) бросает TypeError, есл` (стр. 32)
- `hash_one_time_codedef hash_one_time_code(code: str, secret: str) -> str: return hmac.new(secret.encode("utf-8"), code.encode("utf-8"), hashlib.sha256).hexdigest()` (стр. 44)
- `verify_one_time_codedef verify_one_time_code(code: str, expected_hash: str, secret: str) -> bool: calculated = hash_one_time_code(code, secret) return hmac.compare_digest(calculated, expected_hash)` (стр. 48)
- `validate_telegram_init_datadef validate_telegram_init_data( init_data: str, bot_token: str | None, *, skip_validation: bool = False, max_age_seconds: int = TELEGRAM_INIT_DATA_MAX_AGE_SECONDS, future_skew_sec` (стр. 53)

### backend/app/seed.py (197 строк)

Классы и функции (1):

- `seed_databasedef seed_database(db: Session, *, include_demo_staff: bool = True, is_production: bool = False) -> None: if is_production: # Never seed demo data in production include_demo_staff =` (стр. 18)

### backend/app/telegram_linking.py (190 строк)

Классы и функции (12):

- `_nowdef _now() -> datetime: return datetime.now(UTC)` (стр. 17)
- `_as_utcdef _as_utc(value: datetime) -> datetime: if value.tzinfo is None: return value.replace(tzinfo=UTC) return value.astimezone(UTC)` (стр. 21)
- `_load_attempt_statedef _load_attempt_state(db: Session) -> dict: row = db.get(AppSetting, LINK_ATTEMPTS_SETTING_KEY) return dict(row.value) if row is not None and isinstance(row.value, dict) else {}` (стр. 33)
- `_save_attempt_statedef _save_attempt_state(db: Session, state: dict) -> None: row = db.get(AppSetting, LINK_ATTEMPTS_SETTING_KEY) if row is None: db.add(AppSetting(key=LINK_ATTEMPTS_SETTING_KEY, valu` (стр. 38)
- `_prune_attempt_statedef _prune_attempt_state(state: dict, window_start: float) -> dict: cleaned: dict = {} for key, values in state.items():` (стр. 47)
- `_burn_outstanding_codesdef _burn_outstanding_codes(db: Session) -> None: """Гасим все невыданные коды: серия неверных попыток = попытка подбора.""" db.execute( update(TelegramLinkCode) .where(TelegramLin` (стр. 67)
- `_check_link_code_rate_limitdef _check_link_code_rate_limit(db: Session, chat_id: str) -> None: now = time_module.time() window_start = now - _LINK_CODE_RATE_LIMIT_WINDOW state = _prune_attempt_state(_load_at` (стр. 77)
- `_register_failed_attemptdef _register_failed_attempt(db: Session, chat_id: str) -> None: now = time_module.time() window_start = now - _LINK_CODE_RATE_LIMIT_WINDOW state = _prune_attempt_state(_load_attem` (стр. 92)
- `create_link_codedef create_link_code(db: Session, staff_id: str, lifetime_minutes: int = 10) -> TelegramLinkCode: db.execute(delete(TelegramLinkCode).where(TelegramLinkCode.staff_id == staff_id)) ` (стр. 106)
- `ensure_staff_chat_id_availabledef ensure_staff_chat_id_available( db: Session, chat_id: str | int, *, exclude_staff_id: str | None = None,` (стр. 126)
- `_notify_previous_holderdef _notify_previous_holder(staff: StaffUser, previous_chat_id: str) -> None: """P1-5: сообщаем прежнему держателю аккаунта, что Telegram перепривязан. Импорт бота ленивый: bot имп` (стр. 152)
- `confirm_link_codedef confirm_link_code(db: Session, code: str, chat_id: int) -> StaffUser | None: _check_link_code_rate_limit(db, str(chat_id)) item = db.scalar(select(TelegramLinkCode).where(Teleg` (стр. 173)

### backend/bot.py (747 строк)

Классы и функции (42):

- `class BotRuntime: token: str webapp_url: str api_base: str training_webapp_url: str | None = None ADMIN_SHIFT_INSPECTION` (стр. 33)
- `_build_runtimedef _build_runtime(*, require_webapp: bool = True) -> BotRuntime: settings = get_settings() if not settings.telegram_bot_token: raise RuntimeError("TELEGRAM_BOT_TOKEN is not config` (стр. 45)
- `telegram_webhook_secretdef telegram_webhook_secret() -> str: settings = get_settings() if not settings.telegram_bot_token: raise RuntimeError("TELEGRAM_BOT_TOKEN is not configured") raw_secret = f"{setti` (стр. 59)
- `telegram_webhook_urldef telegram_webhook_url() -> str: settings = get_settings() if not settings.webapp_url: raise RuntimeError("WEBAPP_URL is not configured") return f"{settings.webapp_url.rstrip('/'` (стр. 67)
- `_parse_retry_afterdef _parse_retry_after(details: str) -> int | None: try: parsed = json.loads(details) except json.JSONDecodeError: return None parameters = parsed.get("parameters") if not isinstan` (стр. 74)
- `class TelegramAPIError(RuntimeError):` (стр. 88)
- `TelegramAPIError.__init__def __init__(self, message: str, *, retry_after: int | None, permanent: bool): super().__init__(message) self.retry_after = retry_after self.permanent = permanent` (стр. 89)
- `_telegram_calldef _telegram_call( runtime: BotRuntime, method: str, payload: dict[str, Any] | None = None, *, max_attempts: int = 3, timeout: int = 15,` (стр. 95)
- `_telegram_multipart_calldef _telegram_multipart_call( runtime: BotRuntime, method: str, fields: dict[str, Any], files: dict[str, tuple[str, str, bytes]],` (стр. 135)
- `_welcome_reply_markupdef _welcome_reply_markup(webapp_url: str) -> dict[str, Any]: return { "inline_keyboard": [ [ {"text": "✨ О нас", "web_app": {"url": f"{webapp_url}/about"}}, {"text": "📸 Наши работ` (стр. 178)
- `_help_reply_markupdef _help_reply_markup(runtime: BotRuntime) -> dict[str, Any]: training_url = runtime.training_webapp_url or runtime.webapp_url help_url = f"{training_url}?help=1" if "?" not in tr` (стр. 201)
- `_send_help_messagedef _send_help_message(runtime: BotRuntime, chat_id: int) -> None: _send_text_message( runtime, chat_id, HELP_TEXT, reply_markup=_help_reply_markup(runtime), parse_mode="HTML", )` (стр. 213)
- `_configure_bot_metadatadef _configure_bot_metadata(runtime: BotRuntime) -> str | None: me = _telegram_call(runtime, "getMe") _telegram_call( runtime, "setMyCommands", { "commands": [ {"command": "start",` (стр. 223)
- `disable_telegram_webhookdef disable_telegram_webhook(*, drop_pending_updates: bool = False) -> str | None: runtime = _build_runtime() username = _configure_bot_metadata(runtime) _telegram_call(runtime, "d` (стр. 251)
- `sync_telegram_webhookdef sync_telegram_webhook(*, drop_pending_updates: bool = False) -> str | None: runtime = _build_runtime() username = _configure_bot_metadata(runtime) target_url = telegram_webhook` (стр. 258)
- `_send_text_messagedef _send_text_message( runtime: BotRuntime, chat_id: int, text: str, *, reply_markup: dict[str, Any] | None = None, parse_mode: str | None = None,` (стр. 287)
- `_send_start_messagedef _send_start_message(runtime: BotRuntime, chat_id: int) -> None: markup = _welcome_reply_markup(runtime.webapp_url) try: req = request.Request(WELCOME_PHOTO_URL) with request.ur` (стр. 318)
- `_send_about_messagedef _send_about_message(runtime: BotRuntime, chat_id: int) -> None: with session_scope() as db: row = db.get(AppSetting, "content") if row and isinstance(row.value, dict):` (стр. 354)
- `_send_works_messagedef _send_works_message(runtime: BotRuntime, chat_id: int) -> None: with session_scope() as db: row = db.get(AppSetting, "content") works = (row.value or {}).get("works", []) if ro` (стр. 367)
- `send_telegram_messagedef send_telegram_message( chat_id: str | int, text: str, *, parse_mode: str | None = None` (стр. 389)
- `send_outbox_messagedef send_outbox_message(chat_id: str, text: str) -> None: """Одна короткая попытка. Повтор и ожидание при 429 берёт на себя очередь.""" runtime = _build_runtime(require_webapp=Fals` (стр. 396)
- `send_telegram_documentdef send_telegram_document( chat_id: str | int, *, file_name: str, content: bytes, caption: str | None = None, mime_type: str = "application/octet-stream",` (стр. 405)
- `send_telegram_photodef send_telegram_photo( chat_id: str | int, *, file_name: str, content: bytes, caption: str | None = None, parse_mode: str | None = None, mime_type: str = "image/jpeg", reply_mark` (стр. 425)
- `_setting_dictdef _setting_dict(db, key: str, default: dict[str, Any]) -> dict[str, Any]: row = db.get(AppSetting, key) if row is None or not isinstance(row.value, dict):` (стр. 451)
- `_setting_listdef _setting_list(db, key: str) -> list[dict[str, Any]]: row = db.get(AppSetting, key) if row is None or not isinstance(row.value, list):` (стр. 458)
- `_upsert_settingdef _upsert_setting(db, key: str, value: Any) -> None: row = db.get(AppSetting, key) if row is None: row = AppSetting(key=key, value=value) db.add(row) else: row.value = value` (стр. 465)
- `_serialize_nowdef _serialize_now() -> str: return datetime.now(UTC).isoformat()` (стр. 474)
- `_owner_by_chat_iddef _owner_by_chat_id(db, chat_id: int) -> StaffUser | None: return ( db.query(StaffUser) .filter( StaffUser.role == "owner", StaffUser.active.is_(True), StaffUser.telegram_chat_id` (стр. 478)
- `_apply_shift_review_from_botdef _apply_shift_review_from_bot(chat_id: int, inspection_id: str, action: str, issue_note: str = "") -> str: with session_scope() as db: owner = _owner_by_chat_id(db, chat_id) if ` (стр. 490)
- `_remember_pending_issuedef _remember_pending_issue(chat_id: int, inspection_id: str) -> None: with session_scope() as db: state = _setting_dict(db, ADMIN_SHIFT_OWNER_BOT_STATE_KEY, {"pendingIssueByChat":` (стр. 530)
- `_pop_pending_issuedef _pop_pending_issue(chat_id: int) -> str | None: with session_scope() as db: state = _setting_dict(db, ADMIN_SHIFT_OWNER_BOT_STATE_KEY, {"pendingIssueByChat": {}}) pending = sta` (стр. 541)
- `_extract_contact_phonedef _extract_contact_phone(update: dict[str, Any], chat_id: int) -> str | None: message = update.get("message") or {} contact = message.get("contact") or {} phone_number = contact.` (стр. 553)
- `_store_client_phone_verificationdef _store_client_phone_verification(chat_id: int, phone_digits: str) -> None: with session_scope() as db: current = _setting_dict(db, CLIENT_PHONE_VERIFICATIONS_KEY, {}) current[s` (стр. 571)
- `_extract_chat_iddef _extract_chat_id(update: dict[str, Any]) -> int | None: callback = update.get("callback_query") or {} callback_message = callback.get("message") or {} callback_chat = callback_` (стр. 581)
- `_extract_textdef _extract_text(update: dict[str, Any]) -> str: message = update.get("message") or {} text = message.get("text") return text.strip() if isinstance(text, str) else ""` (стр. 594)
- `_extract_callbackdef _extract_callback(update: dict[str, Any]) -> tuple[str, str] | None: callback = update.get("callback_query") or {} callback_id = callback.get("id") data = callback.get("data") ` (стр. 600)
- `_answer_callback_querydef _answer_callback_query(runtime: BotRuntime, callback_id: str, text: str) -> None: _telegram_call(runtime, "answerCallbackQuery", {"callback_query_id": callback_id, "text": text` (стр. 609)
- `_handle_link_commanddef _handle_link_command(chat_id: int, text: str) -> str: parts = text.split(maxsplit=1) code = parts[1].strip() if len(parts) == 2 else "" if not code.isdigit():` (стр. 613)
- `_handle_plain_codedef _handle_plain_code(chat_id: int, text: str) -> str: code = text.strip() if not (code.isdigit() and len(code) == 6):` (стр. 634)
- `_process_telegram_updatedef _process_telegram_update(runtime: BotRuntime, update: dict[str, Any]) -> None: text = _extract_text(update) chat_id = _extract_chat_id(update) if chat_id is None: return contac` (стр. 654)
- `process_telegram_updatedef process_telegram_update(update: dict[str, Any]) -> None: runtime = _build_runtime() _process_telegram_update(runtime, update)` (стр. 702)
- `run_pollingdef run_polling(stop_event=None) -> None: logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s") try: # Ошибки цикла бота (logging.error/exception ` (стр. 707)

### backend/migrations/_common.py (76 строк)

Классы и функции (5):

- `_quote_identdef _quote_ident(name: str) -> str: """Безопасное экранирование идентификатора.""" if '"' in name: raise ValueError(f"Подозрительный идентификатор: {name!r}") return f'"{name}"'` (стр. 17)
- `columns_ofdef columns_of(table_name: str) -> set[str]: return {col["name"] for col in inspect(engine).get_columns(table_name)}` (стр. 24)
- `table_existsdef table_exists(table_name: str) -> bool: return inspect(engine).has_table(table_name)` (стр. 28)
- `ensure_columndef ensure_column( table_name: str, column_name: str, column_type_sqlite: str, column_type_postgres: str | None = None, *, not_null_default_sql: str | None = None,` (стр. 32)
- `drop_column_if_existsdef drop_column_if_exists(table_name: str, column_name: str) -> None: if not table_exists(table_name):` (стр. 66)

### backend/migrations/add_materials_written_off.py (35 строк)

Классы и функции (2):

- `upgradedef upgrade(): ensure_column( "bookings", "materials_written_off", "BOOLEAN", not_null_default_sql="FALSE", ) print("Migration complete: materials_written_off ensured on bookings")` (стр. 17)
- `downgradedef downgrade(): from backend.migrations._common import drop_column_if_exists drop_column_if_exists("bookings", "materials_written_off") print("Downgrade complete")` (стр. 27)

### backend/migrations/add_pay_type_to_workers.py (55 строк)

Классы и функции (2):

- `upgradedef upgrade(): ensure_column( "booking_workers", "pay_type", "VARCHAR(16)", not_null_default_sql="'percent'", ) ensure_column( "booking_workers", "fixed_amount", "INTEGER", ) ensur` (стр. 19)
- `downgradedef downgrade(): from backend.migrations._common import drop_column_if_exists for table in ("booking_workers", "additional_service_workers"):` (стр. 45)

### backend/migrations/add_performance_indexes.py (98 строк)

Классы и функции (2):

- `upgradedef upgrade() -> list[str]: from backend.migrations._common import _quote_ident, columns_of report: list[str] = [] with engine.begin() as connection: for name, table, cols in INDEX` (стр. 45)
- `check_models_in_syncdef check_models_in_sync() -> list[str]: """Сверка: все 19 индексов миграции есть в __table_args__ с теми же колонками.""" from backend.app import models as _models # noqa: F401 by` (стр. 67)

### backend/migrations/add_plate_type.py (37 строк)

Классы и функции (2):

- `upgradedef upgrade(): ensure_column( "clients", "plate_type", "VARCHAR(16)", not_null_default_sql="'russian'", ) ensure_column("bookings", "plate_type", "VARCHAR(16)") print("Migration co` (стр. 17)
- `downgradedef downgrade(): from backend.migrations._common import drop_column_if_exists drop_column_if_exists("clients", "plate_type") drop_column_if_exists("bookings", "plate_type") print("` (стр. 28)

### backend/migrations/add_referral_source.py (51 строк)

Классы и функции (3):

- `_db_filesdef _db_files() -> list[Path]: # G-005: точечный запуск без задевания тестовых БД. single = os.getenv("MIGRATION_DB") if single: return [Path(single)] return [ f for f in DATA_DIR.` (стр. 10)
- `add_referral_source_columndef add_referral_source_column(db_path: Path) -> None: try: conn = sqlite3.connect(str(db_path)) cursor = conn.cursor() cursor.execute("PRAGMA table_info(clients)") columns = {row[` (стр. 24)
- `maindef main() -> None: print("Adding referral_source column to client databases...") for db_file in sorted(DB_FILES):` (стр. 43)

### backend/migrations/add_service_times.py (32 строк)

Классы и функции (2):

- `upgradedef upgrade(): ensure_column("bookings", "started_at", "TIMESTAMP") ensure_column("bookings", "completed_at", "TIMESTAMP") print("Migration complete: service times ensured on booki` (стр. 17)
- `downgradedef downgrade(): from backend.migrations._common import drop_column_if_exists drop_column_if_exists("bookings", "started_at") drop_column_if_exists("bookings", "completed_at") prin` (стр. 23)

### backend/migrations/add_stock_write_offs.py (44 строк)

Классы и функции (2):

- `upgradedef upgrade(): if not table_exists("stock_write_offs"):` (стр. 17)
- `downgradedef downgrade(): from backend.migrations._common import _quote_ident from backend.app.database import engine with engine.begin() as connection: connection.exec_driver_sql(f"DROP TA` (стр. 33)

### backend/migrations/add_write_off_booking_fields.py (34 строк)

Классы и функции (2):

- `upgradedef upgrade(): ensure_column("stock_write_offs", "booking_client_name", "VARCHAR(120)") ensure_column("stock_write_offs", "booking_date", "VARCHAR(16)") ensure_column("stock_write_` (стр. 17)
- `downgradedef downgrade(): from backend.migrations._common import drop_column_if_exists drop_column_if_exists("stock_write_offs", "booking_client_name") drop_column_if_exists("stock_write_of` (стр. 24)

### backend/migrations/change_int_to_float.py (43 строк)

Классы и функции (2):

- `upgradedef upgrade(): raise RuntimeError( "change_int_to_float superseded: денежные колонки ведёт " "finance_consistency.py (NUMERIC(18,2)), не DOUBLE PRECISION" )` (стр. 19)
- `downgradedef downgrade(): with engine.connect() as conn: conn.execute(text("ALTER TABLE stock_items ALTER COLUMN qty TYPE INTEGER")) conn.execute(text("ALTER TABLE stock_items ALTER COLUMN ` (стр. 26)

### backend/migrations/finance_consistency.py (117 строк)

Классы и функции (4):

- `_default_enginedef _default_engine() -> Engine: """Load application configuration only when the migration is executed.""" try: from backend.app.database import engine except ModuleNotFoundError: ` (стр. 15)
- `_sqlite_pathdef _sqlite_path(engine: Engine | None = None) -> Path | None: target = engine or _default_engine() if target.dialect.name != "sqlite": return None database = target.url.database r` (стр. 35)
- `preflightdef preflight(engine: Engine | None = None) -> list[str]: target = engine or _default_engine() inspector = inspect(target) report: list[str] = [] for table, names in MONEY_COLUMNS.` (стр. 43)
- `upgradedef upgrade(*, dry_run: bool = True, engine: Engine | None = None) -> list[str]: target = engine or _default_engine() report = preflight(target) if dry_run: return report if target` (стр. 58)

### backend/migrations/migrate_additional_services.py (90 строк)

Классы и функции (3):

- `_db_filesdef _db_files() -> list[Path]: # G-005: точечный запуск без задевания тестовых БД. single = os.getenv("MIGRATION_DB") if single: return [Path(single)] return [ f for f in DATA_DIR.` (стр. 12)
- `migrate_additional_servicesdef migrate_additional_services(db_path: Path) -> None: try: conn = sqlite3.connect(str(db_path)) cursor = conn.cursor() # Проверить, существует ли новая таблица cursor.execute("SE` (стр. 26)
- `maindef main() -> None: print("Migrating additional services from Booking.services JSON to booking_additional_services table...") for db_file in sorted(DB_FILES):` (стр. 82)

### backend/migrations/payroll_entry_dates.py (222 строк)

Классы и функции (12):

- `_default_enginedef _default_engine() -> Engine: """Загружает конфигурацию приложения только при запуске миграции.""" try: from backend.app.database import engine except ModuleNotFoundError: # Зап` (стр. 40)
- `_modelsdef _models(): try: from backend.app import models except ModuleNotFoundError: # Запуск из каталога backend. from app import models return models` (стр. 49)
- `_local_tzdef _local_tz(): return datetime.now().astimezone().tzinfo or timezone.utc` (стр. 57)
- `_as_utcdef _as_utc(value: datetime) -> datetime: if value.tzinfo is None: return value.replace(tzinfo=timezone.utc) return value.astimezone(timezone.utc)` (стр. 61)
- `_parse_entry_datedef _parse_entry_date(value: str) -> date | None: try: return date(day=int(value[0:2]), month=int(value[3:5]), year=int(value[6:10])) except (TypeError, ValueError, IndexError):` (стр. 67)
- `_fmtdef _fmt(value: date) -> str: return value.strftime("%d.%m.%Y")` (стр. 74)
- `_is_month_enddef _is_month_end(value: date) -> bool: return value.day == calendar.monthrange(value.year, value.month)[1]` (стр. 78)
- `_week_likedef _week_like(value: date) -> bool: """Старый период week падал на пятницу недели Сб..Пт.""" return value.weekday() == 4` (стр. 82)
- `_conduction_daydef _conduction_day(created_at: datetime | None) -> date | None: if created_at is None: return None return _as_utc(created_at).astimezone(_local_tz()).date()` (стр. 87)
- `_rewrite_candidatedef _rewrite_candidate(entry_date: date, conduction: date) -> bool: """Правило 3: день проведения внутри месяца/недели, заканчивающихся entry_date.""" if _is_month_end(entry_date):` (стр. 93)
- `plandef plan(engine: Engine) -> tuple[ list[str], list[tuple[str, str]], list[tuple[str, str, str]],` (стр. 106)
- `upgradedef upgrade(*, dry_run: bool = True, engine: Engine | None = None) -> list[str]: target = engine or _default_engine() models = _models() report, moves, mirror_moves = plan(target) ` (стр. 182)

### backend/migrations/sync_client_schema.py (60 строк)

Классы и функции (3):

- `_db_filesdef _db_files() -> list[Path]: # G-005: точечный запуск без задевания тестовых БД. single = os.getenv("MIGRATION_DB") if single: return [Path(single)] return [ f for f in DATA_DIR.` (стр. 10)
- `sync_client_schemadef sync_client_schema(db_path: Path) -> None: try: conn = sqlite3.connect(str(db_path)) cursor = conn.cursor() cursor.execute("PRAGMA table_info(clients)") columns = {row[1] for r` (стр. 32)
- `maindef main() -> None: print("Syncing client table schema...") for db_file in sorted(DB_FILES):` (стр. 52)

### backend/money_review.py (192 строк)

Классы и функции (2):

- `reviewdef review(db: Session) -> str: """Сравниваем с сохранёнными суммами, без применения сегодняшних ставок к истории.""" bookings = {b.id: b for b in db.scalars(select(Booking).where(` (стр. 34)
- `flagdef flag(kind, key, detail): issues[kind].append(f"- `{key}` {detail}")` (стр. 47)

### backend/piggy_review.py (105 строк)

Классы и функции (1):

- `reviewdef review(db: Session): services = {s.id: s for s in db.scalars(select(Service))} _stock = list(db.scalars(select(StockItem))) # keep catalog in the session identity map complaint` (стр. 26)

### backend/run.py (10 строк)

### backend/tests/__init__.py (0 строк)

### backend/tests/conftest.py (18 строк)

Классы и функции (2):

- `block_live_telegramdef block_live_telegram(monkeypatch): original = request.urlopen def offline_telegram(url, *args, **kwargs):` (стр. 10)
- `offline_telegramdef offline_telegram(url, *args, **kwargs): if urlsplit(getattr(url, "full_url", url)).hostname == "api.telegram.org": raise OSError("Mock Telegram before sending in tests") return` (стр. 13)

### backend/tests/test_additional_service_validation.py (269 строк)

Классы и функции (12):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 18)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 30)
- `class AdditionalServiceValidationTest(unittest.TestCase):` (стр. 34)
- `AdditionalServiceValidationTest.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 39)
- `AdditionalServiceValidationTest.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 64)
- `AdditionalServiceValidationTest._set_owner_telegram_iddef _set_owner_telegram_id(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = db` (стр. 77)
- `AdditionalServiceValidationTest._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 89)
- `AdditionalServiceValidationTest._todaydef _today() -> str: # День, когда студия открыта: сид держит воскресенье неактивным, # иначе тесты падают только по воскресеньям. candidate = datetime.now(timezone.utc) while cand` (стр. 93)
- `AdditionalServiceValidationTest._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" phone = f"+7 (999) 000-{str(uui` (стр. 101)
- `AdditionalServiceValidationTest.test_add_additional_service_without_workers_and_not_outsource_failsdef test_add_additional_service_without_workers_and_not_outsource_fails(self) -> None: """Adding additional service with empty workers and isOutsource=false should fail.""" client_` (стр. 120)
- `AdditionalServiceValidationTest.test_add_additional_service_with_outsource_and_empty_workers_succeedsdef test_add_additional_service_with_outsource_and_empty_workers_succeeds(self) -> None: """Adding additional service with isOutsource=true and empty workers should succeed.""" cli` (стр. 165)
- `AdditionalServiceValidationTest.test_update_additional_service_removing_workers_without_outsource_failsdef test_update_additional_service_removing_workers_without_outsource_fails(self) -> None: """Updating to remove all workers without setting outsource=true should fail.""" client_i` (стр. 211)

### backend/tests/test_archive.py (391 строк)

Классы и функции (23):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 20)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode( {"user": json.dumps({"id": in` (стр. 26)
- `class ArchiveEndpointTests(unittest.TestCase):` (стр. 33)
- `ArchiveEndpointTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 38)
- `ArchiveEndpointTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 61)
- `ArchiveEndpointTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 67)
- `ArchiveEndpointTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `ArchiveEndpointTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser mapping = { "admin": self.ADMIN_TG_ID, "ivan": self.WORKER_TG_ID, ` (стр. 85)
- `ArchiveEndpointTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 102)
- `ArchiveEndpointTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 106)
- `ArchiveEndpointTests.create_bookingdef create_booking(self, *, status: str = "scheduled") -> dict: booking_date = self.next_active_date() create_response = self.client.post( "/api/bookings", headers=self.auth_header` (стр. 114)
- `ArchiveEndpointTests.get_archivedef get_archive(self, *, token: str | None = None, **params) -> dict: query = urllib.parse.urlencode(params) response = self.client.get( f"/api/owner/archive?{query}", headers=self` (стр. 149)
- `ArchiveEndpointTests.test_archive_returns_booking_with_split_amountsdef test_archive_returns_booking_with_split_amounts(self) -> None: booking = self.create_booking(status="completed") archive = self.get_archive() item = next( (b for b in archive["` (стр. 158)
- `ArchiveEndpointTests.test_archive_period_filterdef test_archive_period_filter(self) -> None: booking = self.create_booking(status="completed") date_from = booking["date"] archive = self.get_archive(date_from=date_from, date_to=` (стр. 182)
- `ArchiveEndpointTests.test_archive_contains_incomes_expenses_and_piggydef test_archive_contains_incomes_expenses_and_piggy(self) -> None: today = datetime.now().strftime("%d.%m.%Y") income = self.client.post( "/api/owner/incomes", headers=self.auth_h` (стр. 204)
- `ArchiveEndpointTests.test_archive_payroll_and_owners_sectionsdef test_archive_payroll_and_owners_sections(self) -> None: booking = self.create_booking(status="completed") archive = self.get_archive() worker = next( (w for w in archive["payro` (стр. 240)
- `ArchiveEndpointTests.test_archive_booking_detail_matches_money_splitdef test_archive_booking_detail_matches_money_split(self) -> None: booking = self.create_booking(status="completed") archive = self.get_archive() item = next((b for b in archive["b` (стр. 261)
- `ArchiveEndpointTests.test_archive_booking_has_client_iddef test_archive_booking_has_client_id(self) -> None: booking = self.create_booking(status="completed") archive = self.get_archive() item = next((b for b in archive["bookings"] if ` (стр. 281)
- `ArchiveEndpointTests.test_wallet_accepts_period_datesdef test_wallet_accepts_period_dates(self) -> None: yesterday = (datetime.now() - timedelta(days=1)).strftime("%d.%m.%Y") income = self.client.post( "/api/owner/incomes", headers=s` (стр. 288)
- `ArchiveEndpointTests.test_owners_salary_detail_with_datesdef test_owners_salary_detail_with_dates(self) -> None: booking = self.create_booking(status="completed") split = self.client.get( f"/api/owner/bookings/{booking['id']}/money-split` (стр. 317)
- `ArchiveEndpointTests.test_archive_requires_owner_roledef test_archive_requires_owner_role(self) -> None: response = self.client.get( "/api/owner/archive", headers=self.auth_headers(self.admin_token), ) self.assertEqual(response.statu` (стр. 336)
- `ArchiveEndpointTests.test_archive_rejects_invalid_datedef test_archive_rejects_invalid_date(self) -> None: response = self.client.get( "/api/owner/archive?date_from=not-a-date", headers=self.auth_headers(self.owner_token), ) self.asse` (стр. 349)
- `ArchiveEndpointTests.test_worker_salary_detail_accepts_both_date_formatsdef test_worker_salary_detail_accepts_both_date_formats(self) -> None: booking = self.create_booking(status="completed") booking_date = booking["date"] iso_date = booking_date[6:10` (стр. 356)

### backend/tests/test_archive_split_zp_sync.py (425 строк)

Классы и функции (14):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 19)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 25)
- `class ArchiveSplitPayrollSyncTests(unittest.TestCase):` (стр. 29)
- `ArchiveSplitPayrollSyncTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 34)
- `ArchiveSplitPayrollSyncTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 57)
- `ArchiveSplitPayrollSyncTests.restart_appdef restart_app(self) -> None: reset_app_modules() from app.main import app self.client_manager = TestClient(app) self.client = self.client_manager.__enter__()` (стр. 70)
- `ArchiveSplitPayrollSyncTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = { "admin": self.ADMIN_TG_I` (стр. 77)
- `ArchiveSplitPayrollSyncTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 95)
- `ArchiveSplitPayrollSyncTests.next_active_datedef next_active_date() -> str: # В сиде неактивен только day_index=1 («Вс», конвенция Сб=0..Пт=6). candidate = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, micros` (стр. 99)
- `ArchiveSplitPayrollSyncTests._worker_iddef _worker_id(self) -> str: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: worker = db.scalars(select(StaffUser).where(StaffUser` (стр. 108)
- `ArchiveSplitPayrollSyncTests.create_completed_bookingdef create_completed_booking(self) -> dict: booking_date = self.next_active_date() create_response = self.client.post( "/api/bookings", headers=self.auth_headers(self.admin_token),` (стр. 116)
- `ArchiveSplitPayrollSyncTests.test_override_in_archive_updates_payroll_pagesdef test_override_in_archive_updates_payroll_pages(self) -> None: booking = self.create_completed_booking() split = self.client.get( f"/api/owner/bookings/{booking['id']}/money-spl` (стр. 149)
- `ArchiveSplitPayrollSyncTests.test_owner_master_override_reflected_on_payroll_pagedef test_owner_master_override_reflected_on_payroll_page(self) -> None: """Правка суммы в архиве для владельца-мастера (extra_roles=['worker']) должна отражаться на странице «Зарпл` (стр. 236)
- `ArchiveSplitPayrollSyncTests.test_archive_payroll_tab_includes_owner_masterdef test_archive_payroll_tab_includes_owner_master(self) -> None: """Вкладка «Зарплаты» внутри архива: мастер-владелец виден, правка суммы в архиве меняет его начисления.""" from a` (стр. 333)

### backend/tests/test_attendance_endpoints.py (291 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `class AttendanceEndpointTests(unittest.TestCase):` (стр. 30)
- `AttendanceEndpointTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 33)
- `AttendanceEndpointTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 61)
- `AttendanceEndpointTests._link_staffdef _link_staff(self, login: str, telegram_id: str) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser with SessionLocal(` (стр. 78)
- `AttendanceEndpointTests._telegram_init_datadef _telegram_init_data(telegram_id: str) -> str: from urllib.parse import urlencode return urlencode({"user": f'{{"id":{telegram_id}}}'})` (стр. 92)
- `AttendanceEndpointTests._get_worker_iddef _get_worker_id(self, login: str) -> str: """Return the staff user id for the given login.""" from sqlalchemy import select from app.database import SessionLocal from app.models` (стр. 97)
- `AttendanceEndpointTests._auth_headersdef _auth_headers(init_data: str) -> dict[str, str]: return {"Authorization": init_data}` (стр. 113)
- `AttendanceEndpointTests.test_get_all_workers_attendance_with_invalid_period_returns_422def test_get_all_workers_attendance_with_invalid_period_returns_422(self) -> None: """GET /api/owner/shift-attendance?period=invalid returns 422. Requirements: 3.4 """ response = s` (стр. 120)
- `AttendanceEndpointTests.test_worker_requesting_another_workers_attendance_via_owner_endpoint_returns_403def test_worker_requesting_another_workers_attendance_via_owner_endpoint_returns_403( self,` (стр. 132)
- `AttendanceEndpointTests.test_owner_can_open_shift_for_masters_immediately_approveddef test_owner_can_open_shift_for_masters_immediately_approved(self) -> None: """Owner opens a shift for masters: immediately approved, visible in the shift list and counted in mas` (стр. 153)
- `AttendanceEndpointTests.test_new_worker_gets_default_shift_pay_1000def test_new_worker_gets_default_shift_pay_1000(self) -> None: """Новый сотрудник получает оклад за выход 1000 ₽ по умолчанию.""" unique_login = f"newmaster-{uuid4().hex[:8]}" resp` (стр. 225)
- `AttendanceEndpointTests.test_worker_reads_own_shift_attendancedef test_worker_reads_own_shift_attendance(self) -> None: """GET /api/worker/shift-attendance своим мастером → 200 со своей структурой.""" ivan_id = self._get_worker_id("ivan") res` (стр. 246)
- `AttendanceEndpointTests.test_non_worker_rejected_from_own_shift_attendancedef test_non_worker_rejected_from_own_shift_attendance(self) -> None: """GET /api/worker/shift-attendance владельцем → 403.""" response = self.client.get( "/api/worker/shift-attend` (стр. 260)
- `AttendanceEndpointTests.test_owner_reads_worker_shift_attendancedef test_owner_reads_worker_shift_attendance(self) -> None: """GET /api/owner/workers/{id}/shift-attendance владельцем → 200.""" ivan_id = self._get_worker_id("ivan") response = se` (стр. 269)
- `AttendanceEndpointTests.test_owner_shift_attendance_unknown_worker_returns_404def test_owner_shift_attendance_unknown_worker_returns_404(self) -> None: """GET /api/owner/workers/{id}/shift-attendance по несуществующему → 404.""" response = self.client.get( "` (стр. 280)

### backend/tests/test_audit_2026_11_13.py (396 строк)

Классы и функции (21):

- `class _Helpers(unittest.TestCase):` (стр. 21)
- `class AuditMoneyTests(_Helpers):` (стр. 30)
- `AuditMoneyTests.setUpdef setUp(self) -> None: super().setUp() self.admin_token = self.login_staff("admin", "admin") self.owner_token = self.login_staff("owner", "owner")` (стр. 31)
- `AuditMoneyTests.booking_payloaddef booking_payload(self, **overrides) -> dict: payload: dict = { "clientId": "", "clientName": "Аудит Клиент", "clientPhone": "+7 (999) 400-00-01", "service": "Мойка базовая", "se` (стр. 37)
- `AuditMoneyTests.create_bookingdef create_booking(self, token: str | None = None, **overrides): return self.client.post( "/api/bookings", headers=self.auth_headers(token or self.admin_token), json=self.booking_p` (стр. 58)
- `AuditMoneyTests.patch_bookingdef patch_booking(self, booking_id: str, **fields): return self.client.patch( f"/api/bookings/{booking_id}", headers=self.auth_headers(self.admin_token), json=fields, )` (стр. 65)
- `AuditMoneyTests.split_ofdef split_of(self, booking_id: str) -> dict: response = self.client.get( f"/api/owner/bookings/{booking_id}/money-split", headers=self.auth_headers(self.owner_token), ) self.assert` (стр. 72)
- `AuditMoneyTests.catalog_pricedef catalog_price(self, service_id: str = "s1") -> int: response = self.client.get( "/api/auth/session", headers=self.auth_headers(self.owner_token) ) self.assertEqual(response.sta` (стр. 80)
- `AuditMoneyTests.stock_itemdef stock_item(self, qty: float = 50, unit_price: float = 500) -> str: response = self.client.post( "/api/stock-items", headers=self.auth_headers(self.admin_token), json={ "name": ` (стр. 90)
- `AuditMoneyTests.raw_bookingdef raw_booking(self, stock_id: str, qty_literal: str, token: str | None = None): """Сырой JSON: клиент шлёт числовой литерал, который json.loads читает как inf/NaN.""" import json` (стр. 106)
- `AuditMoneyTests.test_infinite_material_qty_rejected_without_poisoning_sessiondef test_infinite_material_qty_rejected_without_poisoning_session(self) -> None: stock_id = self.stock_item() response = self.raw_booking(stock_id, "1e400") self.assertEqual(respon` (стр. 128)
- `AuditMoneyTests.test_nan_material_qty_rejecteddef test_nan_material_qty_rejected(self) -> None: stock_id = self.stock_item() response = self.raw_booking(stock_id, "NaN") self.assertEqual(response.status_code, 422, response.tex` (стр. 137)
- `AuditMoneyTests.test_client_cannot_set_price_paid_or_materialsdef test_client_cannot_set_price_paid_or_materials(self) -> None: stock_id = self.stock_item(qty=50, unit_price=500) client_token, _client_id = self.login_client( name="Клиент Ауди` (стр. 143)
- `AuditMoneyTests.test_client_cannot_use_unknown_service_pricedef test_client_cannot_use_unknown_service_price(self) -> None: client_token, _client_id = self.login_client( name="Клиент Аудит 3", phone="+7 (999) 400-00-03" ) response = self.cr` (стр. 180)
- `AuditMoneyTests.test_negative_money_rejecteddef test_negative_money_rejected(self) -> None: negative_price = self.create_booking(price=-700) self.assertEqual(negative_price.status_code, 422, negative_price.text) negative_fix` (стр. 197)
- `AuditMoneyTests.test_worker_fixed_cannot_exceed_checkdef test_worker_fixed_cannot_exceed_check(self) -> None: response = self.create_booking( price=1000, workers=[ { "workerId": "w1", "workerName": "Иван", "percent": 0, "payType": "f` (стр. 213)
- `AuditMoneyTests.test_early_payment_is_recalculated_on_completiondef test_early_payment_is_recalculated_on_completion(self) -> None: created = self.create_booking(price=1000, paymentType="cash") self.assertEqual(created.status_code, 200, created` (стр. 238)
- `AuditMoneyTests._piggy_depositsdef _piggy_deposits(self, booking_id: str) -> list[dict]: from sqlalchemy import select from app.database import SessionLocal from app.models import PiggyBankTransaction with Sessi` (стр. 266)
- `AuditMoneyTests.test_deposit_months_are_ordered_by_datedef test_deposit_months_are_ordered_by_date(self) -> None: from uuid import uuid4 from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:` (стр. 282)
- `AuditMoneyTests.test_link_code_attempts_are_persisted_and_burn_the_codedef test_link_code_attempts_are_persisted_and_burn_the_code(self) -> None: from app.database import SessionLocal from app.telegram_linking import confirm_link_code, create_link_cod` (стр. 331)
- `AuditMoneyTests.test_role_preview_ttl_handles_naive_timestampdef test_role_preview_ttl_handles_naive_timestamp(self) -> None: from unittest.mock import patch from app import main as app_main from app.database import SessionLocal from app.mod` (стр. 355)

### backend/tests/test_audit_log.py (299 строк)

Классы и функции (17):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 25)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 37)
- `class AuditLogTests(unittest.TestCase):` (стр. 41)
- `AuditLogTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 45)
- `AuditLogTests.tearDowndef tearDown(self) -> None: os.environ.pop("AUTHZ_ENFORCE", None) self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 71)
- `AuditLogTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 82)
- `AuditLogTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 91)
- `AuditLogTests._set_owner_telegram_iddef _set_owner_telegram_id(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: staff = db` (стр. 100)
- `AuditLogTests._audit_rowsdef _audit_rows(self, action: str) -> list: from app.database import SessionLocal from app.models import AuditLog from sqlalchemy import select with SessionLocal() as db: return ( ` (стр. 114)
- `AuditLogTests.test_log_action_persists_with_fieldsdef test_log_action_persists_with_fields(self) -> None: from app.audit_log import log_action from app.database import SessionLocal from app.models import AuditLog from sqlalchemy i` (стр. 125)
- `AuditLogTests.test_log_action_rolls_back_with_caller_transactiondef test_log_action_rolls_back_with_caller_transaction(self) -> None: from app.audit_log import log_action from app.database import SessionLocal from app.models import AuditLog fro` (стр. 155)
- `AuditLogTests.test_debug_db_read_creates_audit_rowdef test_debug_db_read_creates_audit_row(self) -> None: response = self.client.get( "/api/debug/db", headers={"Authorization": self.owner_token} ) self.assertEqual(response.status_` (стр. 168)
- `AuditLogTests.test_mojibake_dry_run_creates_no_audit_rowdef test_mojibake_dry_run_creates_no_audit_row(self) -> None: response = self.client.post( "/api/debug/mojibake-repair", headers={"Authorization": self.owner_token}, json={}, ) sel` (стр. 177)
- `AuditLogTests.test_audit_log_read_owner_only_with_filterdef test_audit_log_read_owner_only_with_filter(self) -> None: # что-то пишем: чтение debug_db оставляет след probe = self.client.get( "/api/debug/db", headers={"Authorization": sel` (стр. 187)
- `AuditLogTests.test_authorize_role_permissive_allowsdef test_authorize_role_permissive_allows(self) -> None: from app.authz import authorize_role # permissive включается только явным флагом (дефолт — enforce) os.environ["AUTHZ_ENFOR` (стр. 230)
- `AuditLogTests.test_authorize_role_enforce_denies_by_defaultdef test_authorize_role_enforce_denies_by_default(self) -> None: # хвост T1.2: enforce — дефолт, флаг выставлять не нужно from fastapi import HTTPException from app.authz import au` (стр. 253)
- `AuditLogTests.test_authorize_role_enforce_deniesdef test_authorize_role_enforce_denies(self) -> None: from fastapi import HTTPException from app.authz import authorize_role os.environ["AUTHZ_ENFORCE"] = "true" try: with self.ass` (стр. 274)

### backend/tests/test_availability_queries.py (126 строк)

Классы и функции (8):

- `slotsdef slots(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:") monkeypa` (стр. 13)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 43)
- `bookdef book(key, box, time, duration, *, day=DAY, status="confirmed", **fields): db.add(app.Booking( id=key, client_id="cl", client_name="Client", client_phone="123", service="Rent", ` (стр. 47)
- `test_picker_reads_all_boxes_once_and_keeps_priority_and_boundariesdef test_picker_reads_all_boxes_once_and_keeps_priority_and_boundaries(slots): app, db, book, reads = slots book("night", "A", "23:30", 600, day="14.03.2099") book("current", "B", ` (стр. 59)
- `pickdef pick(at, booking_id=None, **kwargs): return app._pick_available_box( db, booking_id=booking_id, date_value=DAY, time_value=at, duration=30, **kwargs, )` (стр. 68)
- `test_rental_slots_share_catalog_and_handle_nested_intervalsdef test_rental_slots_share_catalog_and_handle_nested_intervals(slots): app, db, book, reads = slots book("late", "A", "10:00", 60) book("early", "B", "08:00", 120) book("nested", ` (стр. 83)
- `test_worker_conflict_in_another_box_and_box_without_workersdef test_worker_conflict_in_another_box_and_box_without_workers(slots): app, db, book, reads = slots book("crew", "D", "09:00", 60, worker_links=[ app.BookingWorker(worker_id="w1",` (стр. 101)
- `checkdef check(box, booking_id=None): app._ensure_booking_has_no_conflicts( db, booking_id=booking_id, date_value=DAY, time_value="09:30", duration=30, box=box, worker_ids={"w1", "w2"},` (стр. 110)

### backend/tests/test_booking_logic.py (4787 строк)

Классы и функции (156):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `class BookingLogicTests(unittest.TestCase):` (стр. 33)
- `BookingLogicTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 34)
- `BookingLogicTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 54)
- `BookingLogicTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 60)
- `BookingLogicTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 69)
- `BookingLogicTests.login_clientdef login_client(self, *, name: str, phone: str, car: str = "Lada Vesta", plate: str = "A123BC", telegram_id: str | None = None) -> tuple[str, str]: tid = telegram_id or ("7" + "".` (стр. 78)
- `BookingLogicTests.client_auth_payloaddef client_auth_payload( self, *, name: str, phone: str, car: str = "Lada Vesta", plate: str = "A123BC", telegram_id: str | None = None,` (стр. 89)
- `BookingLogicTests.make_init_datadef make_init_data( self, telegram_id: str, *, first_name: str = "Alice", username: str | None = None, auth_date: int | None = None,` (стр. 111)
- `BookingLogicTests.telegram_webhook_secretdef telegram_webhook_secret(self) -> str: raw = f"{os.environ['APP_SECRET']}:{os.environ['TELEGRAM_BOT_TOKEN']}".encode("utf-8") return hashlib.sha256(raw).hexdigest()` (стр. 132)
- `BookingLogicTests.test_telegram_webhook_acknowledges_processing_errorsdef test_telegram_webhook_acknowledges_processing_errors(self) -> None: with patch("app.main.process_telegram_update", side_effect=RuntimeError("telegram send failed")):` (стр. 136)
- `BookingLogicTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(respo` (стр. 147)
- `BookingLogicTests.get_staffdef get_staff(self, *, login: str | None = None, staff_id: str | None = None) -> dict[str, object]: from app.database import SessionLocal from app.models import StaffUser if login ` (стр. 155)
- `BookingLogicTests.get_clientdef get_client(self, client_id: str) -> dict[str, object]: from app.database import SessionLocal from app.models import Client with SessionLocal() as db: client = db.get(Client, cl` (стр. 173)
- `BookingLogicTests.count_clientsdef count_clients(self) -> int: from app.database import SessionLocal from app.models import Client with SessionLocal() as db: return len(db.scalars(select(Client)).all())` (стр. 190)
- `BookingLogicTests.count_client_notificationsdef count_client_notifications(self, client_id: str) -> int: from app.database import SessionLocal from app.models import Notification with SessionLocal() as db: return len( db.sca` (стр. 197)
- `BookingLogicTests.test_session_schema_supports_prefixed_ids_and_long_mobile_user_agentsdef test_session_schema_supports_prefixed_ids_and_long_mobile_user_agents(self) -> None: from app.models import Booking, BookingWorker, Client, Expense, Notification, Penalty, Staf` (стр. 211)
- `BookingLogicTests.count_worker_notificationsdef count_worker_notifications(self, worker_id: str) -> int: from app.database import SessionLocal from app.models import Notification with SessionLocal() as db: return len( db.sca` (стр. 245)
- `BookingLogicTests.disable_owner_two_factordef disable_owner_two_factor(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_s` (стр. 259)
- `BookingLogicTests.test_secondary_owner_can_login_without_primary_owner_telegram_when_2fa_cannot_rundef test_secondary_owner_can_login_without_primary_owner_telegram_when_2fa_cannot_run(self) -> None: response = self.client.post( "/api/auth/staff/login", json={"login": "owner", "` (стр. 270)
- `BookingLogicTests.set_primary_owner_telegramdef set_primary_owner_telegram(self, chat_id: str = "974738256") -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: owner = ` (стр. 280)
- `BookingLogicTests.set_staff_telegramdef set_staff_telegram(self, login: str, chat_id: str) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: staff = db.scalar(` (стр. 291)
- `BookingLogicTests.verify_client_phonedef verify_client_phone(self, telegram_id: str, phone: str) -> None: from bot import _store_client_phone_verification from app.schemas import normalize_phone_digits _store_client_p` (стр. 302)
- `BookingLogicTests.test_cron_requires_configured_secretdef test_cron_requires_configured_secret(self) -> None: self.shutdown_app() os.environ.pop("CRON_SECRET", None) self.restart_app() response = self.client.get("/api/cron/reminders")` (стр. 308)
- `BookingLogicTests.test_production_requires_non_default_app_secretdef test_production_requires_non_default_app_secret(self) -> None: self.shutdown_app() os.environ["APP_ENV"] = "production" os.environ["APP_SECRET"] = "change-me" with self.assertR` (стр. 316)
- `BookingLogicTests.test_production_does_not_seed_demo_password_accountsdef test_production_does_not_seed_demo_password_accounts(self) -> None: self.shutdown_app() if self.db_path.exists():` (стр. 328)
- `BookingLogicTests.test_staff_login_is_rate_limited_after_repeated_failuresdef test_staff_login_is_rate_limited_after_repeated_failures(self) -> None: from app.main import _LOGIN_MAX_ATTEMPTS for attempt in range(_LOGIN_MAX_ATTEMPTS):` (стр. 354)
- `BookingLogicTests.extract_owner_reset_codedef extract_owner_reset_code(message: str) -> str: prefixes = ["Код подтверждения: ", "Код подтверждения: "] for line in message.splitlines():` (стр. 377)
- `BookingLogicTests.force_owner_reset_readydef force_owner_reset_ready(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_da` (стр. 385)
- `BookingLogicTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 399)
- `BookingLogicTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 403)
- `BookingLogicTests.tg_outbox_messagesdef tg_outbox_messages(self) -> list[tuple[str, str]]: """TG-строки outbox (T4-хвост): замена перехвату send_telegram_message.""" from app.database import SessionLocal from app.mod` (стр. 411)
- `BookingLogicTests.test_client_booking_uses_session_client_and_forces_admin_review_statusdef test_client_booking_uses_session_client_and_forces_admin_review_status(self) -> None: token, actor_id = self.login_client(name="Alice", phone="+7 (999) 111-22-33") response = s` (стр. 428)
- `BookingLogicTests.test_owner_can_update_client_card_notes_and_debtdef test_owner_can_update_client_card_notes_and_debt(self) -> None: _client_token, client_id = self.login_client(name="Alice", phone="+7 (999) 222-33-44") self.disable_owner_two_fa` (стр. 461)
- `BookingLogicTests.test_owner_dispatches_booking_reminders_once_per_bookingdef test_owner_dispatches_booking_reminders_once_per_booking(self) -> None: self.verify_client_phone("555111222", "+7 (999) 555-44-33") auth_response = self.client.post( "/api/auth` (стр. 486)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 547)
- `BookingLogicTests.test_client_login_tolerates_legacy_partial_settingsdef test_client_login_tolerates_legacy_partial_settings(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: owner_noti` (стр. 589)
- `BookingLogicTests.test_client_booking_moved_off_busy_boxdef test_client_booking_moved_off_busy_box(self) -> None: # R-001: занятый бокс больше не «расшаривается» — клиент # автоматически уезжает на свободный (раньше обе записи падали # ` (стр. 627)
- `BookingLogicTests.test_rental_quote_matches_server_booking_pricedef test_rental_quote_matches_server_booking_price(self) -> None: from app.database import SessionLocal from app.models import Box, Service from sqlalchemy import select with Sessi` (стр. 683)
- `BookingLogicTests.test_client_booking_rejected_when_no_box_freedef test_client_booking_rejected_when_no_box_free(self) -> None: admin_token = self.login_staff("admin", "admin") booking_date = self.next_active_date() for index, (phone, box) in ` (стр. 717)
- `BookingLogicTests.test_detailing_booking_uses_detailing_room_and_keeps_slots_separatedef test_detailing_booking_uses_detailing_room_and_keeps_slots_separate(self) -> None: admin_token = self.login_staff("admin", "admin") booking_date = self.next_active_date() wash_` (стр. 770)
- `BookingLogicTests.test_booking_rejects_box_time_overlapdef test_booking_rejects_box_time_overlap(self) -> None: token, _ = self.login_client(name="Alice", phone="+7 (999) 111-22-33") common = { "clientId": "", "clientName": "Alice", "c` (стр. 836)
- `BookingLogicTests.test_admin_can_edit_and_complete_existing_booking_on_inactive_daydef test_admin_can_edit_and_complete_existing_booking_on_inactive_day(self) -> None: from app.database import SessionLocal from app.models import Booking, Client admin_token = self` (стр. 872)
- `BookingLogicTests.test_admin_booking_without_box_picks_available_wash_boxdef test_admin_booking_without_box_picks_available_wash_box(self) -> None: admin_token = self.login_staff("admin", "admin") booking_date = self.next_active_date() first_response = ` (стр. 928)
- `BookingLogicTests.test_admin_can_start_booking_that_ends_exactly_at_closing_timedef test_admin_can_start_booking_that_ends_exactly_at_closing_time(self) -> None: from app.database import SessionLocal from app.models import ScheduleEntry admin_token = self.logi` (стр. 979)
- `BookingLogicTests.test_admin_can_change_booking_status_without_revalidating_unchanged_slotdef test_admin_can_change_booking_status_without_revalidating_unchanged_slot(self) -> None: from app.database import SessionLocal from app.models import Booking, ScheduleEntry admi` (стр. 1035)
- `BookingLogicTests.test_booking_must_fit_schedule_windowdef test_booking_must_fit_schedule_window(self) -> None: token, _ = self.login_client(name="Alice", phone="+7 (999) 111-22-33") # Явная среда (day_index=2, close=21:00): 20:30 + 90` (стр. 1100)
- `BookingLogicTests.test_worker_cannot_update_foreign_bookingdef test_worker_cannot_update_foreign_booking(self) -> None: admin_token = self.login_staff("admin", "admin") create_response = self.client.post( "/api/bookings", headers=self.auth` (стр. 1131)
- `BookingLogicTests.test_owner_can_revoke_all_worker_complaintsdef test_owner_can_revoke_all_worker_complaints(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") worker = self.get_staff(login="ivan"` (стр. 1165)
- `BookingLogicTests.test_owner_summary_report_sends_detailed_excel_documentdef test_owner_summary_report_sends_detailed_excel_document(self) -> None: from app.database import SessionLocal from app.models import Booking, BookingWorker self.disable_owner_tw` (стр. 1194)
- `BookingLogicTests.fake_send_documentdef fake_send_document(chat_id: str | int, *, file_name: str, content: bytes, caption: str | None = None, mime_type: str = "application/octet-stream") -> None: sent_documents.appen` (стр. 1258)
- `BookingLogicTests.test_admin_create_booking_can_assign_workers_and_notify_themdef test_admin_create_booking_can_assign_workers_and_notify_them(self) -> None: from app.database import SessionLocal from app.models import Notification, StaffUser admin_token = s` (стр. 1306)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 1320)
- `BookingLogicTests.test_admin_can_create_booking_without_platedef test_admin_can_create_booking_without_plate(self) -> None: admin_token = self.login_staff("admin", "admin") response = self.client.post( "/api/bookings", headers=self.auth_head` (стр. 1374)
- `BookingLogicTests.test_admin_can_create_admin_review_booking_with_empty_optional_fieldsdef test_admin_can_create_admin_review_booking_with_empty_optional_fields(self) -> None: admin_token = self.login_staff("admin", "admin") response = self.client.post( "/api/booking` (стр. 1404)
- `BookingLogicTests.test_admin_cannot_create_scheduled_booking_without_date_and_timedef test_admin_cannot_create_scheduled_booking_without_date_and_time(self) -> None: """Статус scheduled требует валидный слот при создании — иначе запись нельзя впоследствии переве` (стр. 1442)
- `BookingLogicTests.test_scheduled_booking_without_slot_cannot_be_moved_to_active_statusdef test_scheduled_booking_without_slot_cannot_be_moved_to_active_status(self) -> None: """Слотless запись (устаревшие данные) не может быть переведена в активный статус: PATCH отв` (стр. 1471)
- `BookingLogicTests.test_patch_can_clear_slot_when_moving_to_non_active_statusdef test_patch_can_clear_slot_when_moving_to_non_active_status(self) -> None: """Регресс: перевод детейлинг-записи со слотом в «на уточнении» (admin_review) фронтенд отправляет с н` (стр. 1517)
- `BookingLogicTests.test_owner_can_create_client_and_past_booking_visible_on_first_client_logindef test_owner_can_create_client_and_past_booking_visible_on_first_client_login(self) -> None: owner_token = self.login_staff("owner", "owner") client_response = self.client.post( ` (стр. 1568)
- `BookingLogicTests.test_service_resource_group_preserved_on_savedef test_service_resource_group_preserved_on_save(self) -> None: owner_token = self.login_staff("owner", "owner") bootstrap = self.client.get("/api/auth/session", headers=self.auth` (стр. 1621)
- `BookingLogicTests.test_fired_worker_loses_access_and_future_assignmentsdef test_fired_worker_loses_access_and_future_assignments(self) -> None: admin_token = self.login_staff("admin", "admin") self.disable_owner_two_factor() owner_token = self.login_s` (стр. 1638)
- `BookingLogicTests.test_same_telegram_client_reuses_existing_accountdef test_same_telegram_client_reuses_existing_account(self) -> None: self.verify_client_phone("1001", "+7 (999) 111-22-33") first = self.client.post( "/api/auth/client", json=self.` (стр. 1698)
- `BookingLogicTests.test_generic_telegram_auth_logs_in_linked_clientdef test_generic_telegram_auth_logs_in_linked_client(self) -> None: self.verify_client_phone("1001", "+7 (999) 111-22-33") first = self.client.post( "/api/auth/client", json=self.c` (стр. 1732)
- `BookingLogicTests.test_generic_telegram_auth_tolerates_legacy_client_profile_datadef test_generic_telegram_auth_tolerates_legacy_client_profile_data(self) -> None: from app.database import SessionLocal from app.models import Client self.verify_client_phone("100` (стр. 1751)
- `BookingLogicTests.test_generic_telegram_auth_prefers_linked_staff_windowdef test_generic_telegram_auth_prefers_linked_staff_window(self) -> None: self.set_staff_telegram("ivan", "7001") self.verify_client_phone("7001", "+7 (999) 111-22-33") client = se` (стр. 1781)
- `BookingLogicTests.test_generic_telegram_auth_does_not_claim_primary_ownerdef test_generic_telegram_auth_does_not_claim_primary_owner(self) -> None: self.set_primary_owner_telegram("") response = self.client.post("/api/auth/telegram", json={"initData": s` (стр. 1797)
- `BookingLogicTests.test_primary_owner_telegram_route_rejects_unlinked_ownerdef test_primary_owner_telegram_route_rejects_unlinked_owner(self) -> None: self.set_primary_owner_telegram("") response = self.client.post( "/api/auth/telegram-owner", json={"init` (стр. 1804)
- `BookingLogicTests.test_nullable_text_values_are_treated_as_empty_stringsdef test_nullable_text_values_are_treated_as_empty_strings(self) -> None: from app.main import _safe_text self.assertEqual(_safe_text(None), "") self.assertEqual(_safe_text(" 9001 ` (стр. 1817)
- `BookingLogicTests.test_primary_owner_can_log_in_via_dedicated_telegram_routedef test_primary_owner_can_log_in_via_dedicated_telegram_route(self) -> None: self.set_primary_owner_telegram("9001") response = self.client.post( "/api/auth/telegram-owner", json=` (стр. 1823)
- `BookingLogicTests.test_generic_telegram_auth_rejects_expired_init_datadef test_generic_telegram_auth_rejects_expired_init_data(self) -> None: # Строгий режим: без insecure-fallback просроченный initData отклоняется self.shutdown_app() os.environ["ALL` (стр. 1840)
- `BookingLogicTests.test_generic_telegram_auth_rejects_duplicate_staff_bindingsdef test_generic_telegram_auth_rejects_duplicate_staff_bindings(self) -> None: self.set_staff_telegram("ivan", "7007") self.set_staff_telegram("oleg", "7007") response = self.clien` (стр. 1857)
- `BookingLogicTests.test_client_registration_rejects_same_phone_for_different_telegram_idsdef test_client_registration_rejects_same_phone_for_different_telegram_ids(self) -> None: self.verify_client_phone("1001", "+7 (999) 111-22-33") first = self.client.post( "/api/aut` (стр. 1865)
- `BookingLogicTests.test_client_profile_cannot_take_phone_of_another_clientdef test_client_profile_cannot_take_phone_of_another_client(self) -> None: first_token, first_id = self.login_client(name="Alice", phone="+7 (999) 111-22-33") second_token, _ = sel` (стр. 1880)
- `BookingLogicTests.test_client_booking_creates_notification_for_same_client_iddef test_client_booking_creates_notification_for_same_client_id(self) -> None: token, actor_id = self.login_client(name="Alice", phone="+7 (999) 111-22-33") response = self.client.` (стр. 1899)
- `BookingLogicTests.test_client_cannot_mark_other_clients_notification_as_readdef test_client_cannot_mark_other_clients_notification_as_read(self) -> None: admin_token = self.login_staff("admin", "admin") first_token, first_id = self.login_client(name="Alice` (стр. 1930)
- `BookingLogicTests.test_client_login_rejects_foreign_telegram_id_for_existing_phonedef test_client_login_rejects_foreign_telegram_id_for_existing_phone(self) -> None: self.verify_client_phone("1001", "+7 (999) 111-22-33") first = self.client.post( "/api/auth/clie` (стр. 1959)
- `BookingLogicTests.test_client_read_all_marks_only_own_notificationsdef test_client_read_all_marks_only_own_notifications(self) -> None: admin_token = self.login_staff("admin", "admin") first_token, first_id = self.login_client(name="Alice", phone=` (стр. 1980)
- `BookingLogicTests.test_client_read_all_rejects_foreign_role_payloaddef test_client_read_all_rejects_foreign_role_payload(self) -> None: token, _ = self.login_client(name="Alice", phone="+7 (999) 111-22-33") response = self.client.post( "/api/notif` (стр. 2022)
- `BookingLogicTests.test_deleting_client_removes_client_sessions_and_notificationsdef test_deleting_client_removes_client_sessions_and_notifications(self) -> None: admin_token = self.login_staff("admin", "admin") client_token, client_id = self.login_client(name=` (стр. 2031)
- `BookingLogicTests.test_client_cancel_booking_creates_client_and_admin_notificationsdef test_client_cancel_booking_creates_client_and_admin_notifications(self) -> None: token, actor_id = self.login_client(name="Alice", phone="+7 (999) 111-22-33") create_response =` (стр. 2059)
- `BookingLogicTests.test_deleted_client_can_register_again_with_same_phone_and_telegramdef test_deleted_client_can_register_again_with_same_phone_and_telegram(self) -> None: admin_token = self.login_staff("admin", "admin") self.verify_client_phone("1001", "+7 (999) 1` (стр. 2100)
- `BookingLogicTests.test_secure_client_auth_requires_valid_init_datadef test_secure_client_auth_requires_valid_init_data(self) -> None: self.shutdown_app() os.environ["ALLOW_INSECURE_CLIENT_AUTH"] = "false" self.restart_app() missing = self.client.` (стр. 2124)
- `BookingLogicTests.test_admin_reschedule_creates_client_notificationdef test_admin_reschedule_creates_client_notification(self) -> None: admin_token = self.login_staff("admin", "admin") client_token, actor_id = self.login_client(name="Alice", phone` (стр. 2155)
- `BookingLogicTests.test_admin_completion_creates_client_notificationdef test_admin_completion_creates_client_notification(self) -> None: admin_token = self.login_staff("admin", "admin") client_token, actor_id = self.login_client(name="Alice", phone` (стр. 2193)
- `BookingLogicTests.test_admin_booking_reuses_existing_client_by_normalized_phonedef test_admin_booking_reuses_existing_client_by_normalized_phone(self) -> None: admin_token = self.login_staff("admin", "admin") _, client_id = self.login_client(name="Alice", pho` (стр. 2237)
- `BookingLogicTests.test_admin_cannot_create_booking_with_conflicting_client_and_phonedef test_admin_cannot_create_booking_with_conflicting_client_and_phone(self) -> None: admin_token = self.login_staff("admin", "admin") _, first_client_id = self.login_client(name="` (стр. 2271)
- `BookingLogicTests.test_staff_booking_inherits_referral_source_from_matched_clientdef test_staff_booking_inherits_referral_source_from_matched_client(self) -> None: admin_token = self.login_staff("admin", "admin") headers = self.auth_headers(admin_token) _, clie` (стр. 2299)
- `BookingLogicTests.test_admin_can_save_profile_and_notification_settingsdef test_admin_can_save_profile_and_notification_settings(self) -> None: admin_token = self.login_staff("admin", "admin") profile_response = self.client.put( "/api/settings/admin/p` (стр. 2336)
- `BookingLogicTests.test_owner_can_create_admin_like_worker_and_update_telegram_idsdef test_owner_can_create_admin_like_worker_and_update_telegram_ids(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") create_admin = s` (стр. 2376)
- `BookingLogicTests.test_owner_can_create_and_login_accountantdef test_owner_can_create_and_login_accountant(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") create_accountant = self.client.post(` (стр. 2458)
- `BookingLogicTests.test_owner_can_rehire_employee_with_same_telegram_after_dismissaldef test_owner_can_rehire_employee_with_same_telegram_after_dismissal(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") create_worker ` (стр. 2497)
- `BookingLogicTests.test_admin_can_manage_master_payroll_and_private_client_ratingdef test_admin_can_manage_master_payroll_and_private_client_rating(self) -> None: admin_token = self.login_staff("admin", "admin") _, client_id = self.login_client(name="Alice", ph` (стр. 2548)
- `BookingLogicTests.test_admin_payroll_propagates_period_and_matches_salary_base_helperdef test_admin_payroll_propagates_period_and_matches_salary_base_helper(self) -> None: from app.database import SessionLocal from app.finance import money_int, salary_base_for_peri` (стр. 2590)
- `BookingLogicTests.test_owner_and_admin_can_see_detailed_worker_payroll_summarydef test_owner_and_admin_can_see_detailed_worker_payroll_summary(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") admin_token = self.` (стр. 2650)
- `BookingLogicTests.test_payroll_entry_notifies_worker_and_updates_summarydef test_payroll_entry_notifies_worker_and_updates_summary(self) -> None: from app.database import SessionLocal from app.models import Notification, StaffUser self.disable_owner_tw` (стр. 2743)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 2758)
- `BookingLogicTests.test_admin_cannot_issue_advance_before_worker_earns_1000def test_admin_cannot_issue_advance_before_worker_earns_1000(self) -> None: admin_token = self.login_staff("admin", "admin") response = self.client.post( "/api/payroll/entries", he` (стр. 2784)
- `BookingLogicTests._tg_headersdef _tg_headers(self, login: str, telegram_id: str) -> dict[str, str]: """Авторизация текущего флоу (Telegram init data): привязываем telegram_chat_id к сотруднику и возвращаем заг` (стр. 2800)
- `BookingLogicTests.test_payroll_entries_with_period_are_attributed_to_selected_perioddef test_payroll_entries_with_period_are_attributed_to_selected_period(self) -> None: """Премия/штраф/списание с выбранным периодом учитываются за этот период (08.08–14.08), а не п` (стр. 2819)
- `BookingLogicTests.test_payroll_entry_without_period_keeps_created_at_behaviordef test_payroll_entry_without_period_keeps_created_at_behavior(self) -> None: """Операция без периода (legacy) учитывается по дате создания.""" owner_headers = self._tg_headers("o` (стр. 2884)
- `BookingLogicTests.test_owner_can_delete_payroll_entry_with_linked_budget_recordsdef test_owner_can_delete_payroll_entry_with_linked_budget_records(self) -> None: """Владелец может удалить выплату и штраф; связанные записи бюджета удаляются.""" from app.databas` (стр. 2917)
- `BookingLogicTests.test_owner_pay_salary_attributes_payout_to_selected_perioddef test_owner_pay_salary_attributes_payout_to_selected_period(self) -> None: """Выплата мастеру тоже привязывается к выбранному периоду.""" owner_headers = self._tg_headers("owner` (стр. 3014)
- `BookingLogicTests.test_payroll_operations_for_current_periods_fall_on_conduction_daydef test_payroll_operations_for_current_periods_fall_on_conduction_day(self) -> None: """Выплата/премия за периоды day/week/month падают реальным днём проведения, а не концом перио` (стр. 3040)
- `BookingLogicTests.test_owner_salary_detail_lists_db_owners_without_configdef test_owner_salary_detail_lists_db_owners_without_config(self) -> None: """Доходы владельцев видны без PERMANENT_TELEGRAM_OWNERS — владельцы берутся из БД.""" owner_headers = se` (стр. 3096)
- `BookingLogicTests.test_owner_pdf_export_returns_pdf_filedef test_owner_pdf_export_returns_pdf_file(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") response = self.client.get("/api/owner/ex` (стр. 3124)
- `BookingLogicTests.test_owner_can_create_booking_with_assigned_master_without_platedef test_owner_can_create_booking_with_assigned_master_without_plate(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") response = self` (стр. 3133)
- `BookingLogicTests.test_admin_reschedule_notifies_assigned_workerdef test_admin_reschedule_notifies_assigned_worker(self) -> None: from app.database import SessionLocal from app.models import Notification, StaffUser admin_token = self.login_staf` (стр. 3162)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 3201)
- `BookingLogicTests.test_worker_start_and_completion_notify_owner_and_send_receiptdef test_worker_start_and_completion_notify_owner_and_send_receipt(self) -> None: from app.database import SessionLocal from app.models import Client, Notification self.disable_own` (стр. 3240)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 3285)
- `BookingLogicTests.test_client_can_store_multiple_vehiclesdef test_client_can_store_multiple_vehicles(self) -> None: token, client_id = self.login_client(name="Alice", phone="+7 (999) 111-22-33") response = self.client.patch( "/api/client` (стр. 3333)
- `BookingLogicTests.test_owner_can_notify_admin_about_inactive_clientsdef test_owner_can_notify_admin_about_inactive_clients(self) -> None: from app.database import SessionLocal from app.models import Booking, Notification self.disable_owner_two_fact` (стр. 3370)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 3405)
- `BookingLogicTests.test_owner_dispatches_return_visit_reminders_to_clientsdef test_owner_dispatches_return_visit_reminders_to_clients(self) -> None: from app.database import SessionLocal from app.models import Booking, Notification self.disable_owner_two` (стр. 3425)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str | int, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 3469)
- `BookingLogicTests.test_worker_can_submit_shift_checklists_and_owner_can_review_themdef test_worker_can_submit_shift_checklists_and_owner_can_review_them(self) -> None: from app.database import SessionLocal from app.models import Notification self.disable_owner_tw` (стр. 3499)
- `BookingLogicTests.test_admin_shift_inspection_sends_owner_photo_and_can_be_approveddef test_admin_shift_inspection_sends_owner_photo_and_can_be_approved(self) -> None: from app.database import SessionLocal from app.models import Notification self.disable_owner_tw` (стр. 3568)
- `BookingLogicTests.fake_send_photodef fake_send_photo(chat_id: str | int, **kwargs) -> None: sent_photos.append({"chat_id": chat_id, **kwargs})` (стр. 3588)
- `BookingLogicTests.test_admin_shift_inspection_list_uses_photo_endpointdef test_admin_shift_inspection_list_uses_photo_endpoint(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") admin_token = self.login_st` (стр. 3624)
- `BookingLogicTests.test_bot_can_reject_admin_shift_with_issue_notedef test_bot_can_reject_admin_shift_with_issue_note(self) -> None: from bot import BotRuntime, process_telegram_update from app.database import SessionLocal from app.models import ` (стр. 3667)
- `BookingLogicTests.fake_telegram_calldef fake_telegram_call(_runtime, method: str, payload: dict[str, object] | None = None, **_kwargs): telegram_calls.append((method, payload or {})) return {}` (стр. 3702)
- `BookingLogicTests.test_admin_mark_read_all_affects_only_admin_notificationsdef test_admin_mark_read_all_affects_only_admin_notifications(self) -> None: admin_token = self.login_staff("admin", "admin") owner_token = self.login_staff("owner", "owner") if Fa` (стр. 3734)
- `BookingLogicTests.test_admin_cannot_access_owner_only_endpointsdef test_admin_cannot_access_owner_only_endpoints(self) -> None: admin_token = self.login_staff("admin", "admin") create_worker = self.client.post( "/api/workers", headers=self.aut` (стр. 3777)
- `BookingLogicTests.test_worker_can_update_only_own_assigned_booking_status_and_notesdef test_worker_can_update_only_own_assigned_booking_status_and_notes(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "maste` (стр. 3824)
- `BookingLogicTests.test_worker_completion_creates_admin_notification_with_amount_client_and_servicedef test_worker_completion_creates_admin_notification_with_amount_client_and_service(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff` (стр. 3870)
- `BookingLogicTests.test_worker_cannot_change_time_or_workers_even_on_own_bookingdef test_worker_cannot_change_time_or_workers_even_on_own_booking(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "master") ` (стр. 3910)
- `BookingLogicTests.test_worker_must_specify_payment_state_when_completing_bookingdef test_worker_must_specify_payment_state_when_completing_booking(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "master")` (стр. 3952)
- `BookingLogicTests.test_worker_can_save_only_own_profiledef test_worker_can_save_only_own_profile(self) -> None: worker_token = self.login_staff("ivan", "master") worker = self.get_staff(login="ivan") other_worker = self.get_staff(login` (стр. 4005)
- `BookingLogicTests.test_worker_can_save_only_own_notification_settingsdef test_worker_can_save_only_own_notification_settings(self) -> None: worker_token = self.login_staff("ivan", "master") worker = self.get_staff(login="ivan") other_worker = self.g` (стр. 4043)
- `BookingLogicTests.test_worker_mark_read_all_affects_only_own_notificationsdef test_worker_mark_read_all_affects_only_own_notifications(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") worker_token = self.log` (стр. 4076)
- `BookingLogicTests.test_worker_cannot_create_penaltiesdef test_worker_cannot_create_penalties(self) -> None: worker_token = self.login_staff("ivan", "master") other_worker = self.get_staff(login="oleg") response = self.client.post( "/` (стр. 4109)
- `BookingLogicTests.test_worker_cannot_create_notifications_for_other_rolesdef test_worker_cannot_create_notifications_for_other_roles(self) -> None: worker_token = self.login_staff("ivan", "master") _, client_id = self.login_client(name="Alice", phone="+` (стр. 4119)
- `BookingLogicTests.test_worker_can_create_notification_for_assigned_clientdef test_worker_can_create_notification_for_assigned_client(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "master") worker` (стр. 4134)
- `BookingLogicTests.test_worker_can_generate_telegram_link_codedef test_worker_can_generate_telegram_link_code(self) -> None: worker_token = self.login_staff("ivan", "master") response = self.client.post( "/api/telegram/link-code", headers=sel` (стр. 4175)
- `BookingLogicTests.test_telegram_webhook_rejects_invalid_secretdef test_telegram_webhook_rejects_invalid_secret(self) -> None: os.environ["WEBAPP_URL"] = "https://crm.example" os.environ["TELEGRAM_DELIVERY_MODE"] = "webhook" self.restart_app()` (стр. 4186)
- `BookingLogicTests.test_telegram_webhook_processes_update_with_valid_secretdef test_telegram_webhook_processes_update_with_valid_secret(self) -> None: os.environ["WEBAPP_URL"] = "https://crm.example" os.environ["TELEGRAM_DELIVERY_MODE"] = "webhook" self.r` (стр. 4198)
- `BookingLogicTests.test_client_bootstrap_contains_only_own_bookings_and_no_worker_directorydef test_client_bootstrap_contains_only_own_bookings_and_no_worker_directory(self) -> None: admin_token = self.login_staff("admin", "admin") first_token, first_id = self.login_clie` (стр. 4213)
- `BookingLogicTests.test_worker_bootstrap_contains_only_assigned_bookingsdef test_worker_bootstrap_contains_only_assigned_bookings(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "master") first_wo` (стр. 4273)
- `BookingLogicTests.test_admin_can_update_booking_alias_fields_and_service_canonical_datadef test_admin_can_update_booking_alias_fields_and_service_canonical_data(self) -> None: admin_token = self.login_staff("admin", "admin") create_response = self.client.post( "/api/` (стр. 4333)
- `BookingLogicTests.test_owner_stock_write_off_rejects_negative_qtydef test_owner_stock_write_off_rejects_negative_qty(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") create_response = self.client.po` (стр. 4384)
- `BookingLogicTests.test_admin_can_read_targeted_admin_notificationsdef test_admin_can_read_targeted_admin_notifications(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") admin_token = self.login_staff(` (стр. 4413)
- `BookingLogicTests.test_deleting_client_removes_related_bookings_and_sessionsdef test_deleting_client_removes_related_bookings_and_sessions(self) -> None: admin_token = self.login_staff("admin", "admin") client_token, client_id = self.login_client(name="Ali` (стр. 4466)
- `BookingLogicTests.test_worker_cannot_message_client_from_only_completed_bookingdef test_worker_cannot_message_client_from_only_completed_booking(self) -> None: admin_token = self.login_staff("admin", "admin") worker_token = self.login_staff("ivan", "master") ` (стр. 4503)
- `BookingLogicTests.test_owner_database_reset_execute_requires_delay_after_approvaldef test_owner_database_reset_execute_requires_delay_after_approval(self) -> None: self.disable_owner_two_factor() self.set_primary_owner_telegram() owner_token = self.login_staff(` (стр. 4550)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 4556)
- `BookingLogicTests.test_owner_database_reset_clears_operational_data_and_preserves_ownersdef test_owner_database_reset_clears_operational_data_and_preserves_owners(self) -> None: from app.database import SessionLocal from app.models import ( AppSetting, Booking, Box, C` (стр. 4590)
- `BookingLogicTests.fake_send_messagedef fake_send_message(chat_id: str, text: str) -> None: sent_messages.append((chat_id, text))` (стр. 4661)
- `BookingLogicTests.test_normalize_service_and_box_resources_handles_legacy_null_box_fieldsdef test_normalize_service_and_box_resources_handles_legacy_null_box_fields(self) -> None: from app.main import DETAILING_BOX_NAME, WASH_BOX_NAMES, _normalize_service_and_box_resou` (стр. 4724)
- `class FakeScalarResult: def __init__(self, items: list[object]) -> None: self._items = items def all(self) -> list[objec` (стр. 4728)
- `FakeScalarResult.__init__def __init__(self, items: list[object]) -> None: self._items = items` (стр. 4729)
- `FakeScalarResult.alldef all(self) -> list[object]: return self._items` (стр. 4732)
- `class FakeSession: def __init__(self, services: list[Service], boxes: list[Box]) -> None: self.services = services self.` (стр. 4735)
- `FakeSession.__init__def __init__(self, services: list[Service], boxes: list[Box]) -> None: self.services = services self.boxes = boxes self.flushed = False` (стр. 4736)
- `FakeSession.scalarsdef scalars(self, statement): entity = statement.column_descriptions[0]["entity"] if entity is Service: return FakeScalarResult(self.services) if entity is Box: return FakeScalarRe` (стр. 4741)
- `FakeSession.adddef add(self, _item: object) -> None: return None` (стр. 4749)
- `FakeSession.flushdef flush(self) -> None: self.flushed = True` (стр. 4752)

### backend/tests/test_booking_main_outsource.py (550 строк)

Классы и функции (38):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 18)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 30)
- `class MainOutsourceTests(unittest.TestCase):` (стр. 34)
- `MainOutsourceTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 39)
- `MainOutsourceTests.tearDowndef tearDown(self) -> None: self.client_manager.__exit__(None, None, None) from app.database import engine engine.dispose() reset_app_modules() if self.db_path.exists():` (стр. 89)
- `MainOutsourceTests.active_datedef active_date(offset: int = 1) -> str: day = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=offset) if day.weekday() == 6: day += timedelta(da` (стр. 99)
- `MainOutsourceTests.createdef create(self, price: int = 20000, *, outsource: int | None = 16000, outsourcer: str | None = None, time: str = "10:00", date: str | None = None, expect: int = 200, workers: list` (стр. 105)
- `MainOutsourceTests.completedef complete(self, booking_id: str) -> None: response = self.client.patch( f"/api/bookings/{booking_id}", headers=self.admin, json={"status": "completed", "paymentSettled": True}, ` (стр. 130)
- `MainOutsourceTests.splitdef split(self, booking_id: str) -> dict: from app.database import SessionLocal from app.main import _booking_money_split from app.models import Booking with SessionLocal() as db: ` (стр. 138)
- `MainOutsourceTests.set_servicedef set_service(self, **fields) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.get(Service, "s1") for key, value ` (стр. 146)
- `MainOutsourceTests.new_outsourcerdef new_outsourcer(self, name: str = "СтеклоСервис") -> str: response = self.client.post("/api/outsourcers", headers=self.admin, json={"name": name}) self.assertEqual(response.stat` (стр. 156)
- `MainOutsourceTests.test_fixed_worker_and_service_pool_share_one_budgetdef test_fixed_worker_and_service_pool_share_one_budget(self) -> None: self.set_service(master_pay_type="fixed", master_pay_value=600, piggy_pay_type="rest") booking = self.create(` (стр. 164)
- `MainOutsourceTests.test_additional_service_rounding_respects_its_totaldef test_additional_service_rounding_respects_its_total(self) -> None: booking = self.create(price=2000, outsource=None) response = self.client.post(f"/api/bookings/{booking['id']}` (стр. 176)
- `MainOutsourceTests.test_preview_uses_draft_material_costdef test_preview_uses_draft_material_cost(self) -> None: response = self.client.post("/api/settings/services/split-preview", headers=self.owner, json={ "service": {"id": "draft", "` (стр. 192)
- `MainOutsourceTests.test_export_profit_excludes_outsourcedef test_export_profit_excludes_outsource(self) -> None: from io import BytesIO from openpyxl import load_workbook day = self.active_date() booking = self.create(price=1000, outsou` (стр. 202)
- `MainOutsourceTests.test_archive_includes_additional_revenue_and_preserves_expense_centsdef test_archive_includes_additional_revenue_and_preserves_expense_cents(self) -> None: day = self.active_date() booking = self.create(price=1000, outsource=None, date=day) respons` (стр. 222)
- `MainOutsourceTests.test_voice_message_exampledef test_voice_message_example(self) -> None: """20 000 − 16 000 = 4 000: мастер 40 %, копилка 24 %, остальное владельцам.""" split = self.split(self.create()["id"]) self.assertEqu` (стр. 244)
- `MainOutsourceTests.test_pipeline_order_sums_to_pricedef test_pipeline_order_sums_to_price(self) -> None: self.set_service(split_order=["piggy", "master", "owners", "materials"]) split = self.split(self.create()["id"]) self.assertEqu` (стр. 254)
- `MainOutsourceTests.test_matches_additional_service_schemedef test_matches_additional_service_scheme(self) -> None: """Прежняя верная схема «услуга 4 000 + доп 16 000 с аутсорсом» даёт те же суммы.""" self.set_service(owner_pay_type="") d` (стр. 263)
- `MainOutsourceTests.test_without_outsource_unchangeddef test_without_outsource_unchanged(self) -> None: plain = self.split(self.create(outsource=None)["id"]) self.assertEqual(plain["main_outsource"], 0) self.assertEqual(plain["split` (стр. 279)
- `MainOutsourceTests.test_materials_taken_after_outsourcedef test_materials_taken_after_outsource(self) -> None: self.set_service(material_consumption=1000) split = self.split(self.create()["id"]) self.assertEqual(split["split_base"], 30` (стр. 286)
- `MainOutsourceTests.test_fixed_master_capped_by_remainderdef test_fixed_master_capped_by_remainder(self) -> None: self.set_service(master_pay_type="fixed", master_pay_value=5000) split = self.split(self.create()["id"]) self.assertEqual(s` (стр. 292)
- `MainOutsourceTests.test_outsource_equal_to_price_leaves_nothingdef test_outsource_equal_to_price_leaves_nothing(self) -> None: split = self.split(self.create(outsource=20000)["id"]) self.assertEqual(split["split_base"], 0) self.assertEqual(spl` (стр. 299)
- `MainOutsourceTests.test_old_snapshot_without_key_reads_zerodef test_old_snapshot_without_key_reads_zero(self) -> None: from app.database import SessionLocal from app.main import _booking_split_auto from app.models import Booking booking = ` (стр. 304)
- `MainOutsourceTests.test_amount_above_price_rejecteddef test_amount_above_price_rejected(self) -> None: self.create(outsource=20001, expect=400)` (стр. 321)
- `MainOutsourceTests.test_zero_amount_rejecteddef test_zero_amount_rejected(self) -> None: self.create(outsource=0, expect=400)` (стр. 324)
- `MainOutsourceTests.test_price_cannot_drop_below_amountdef test_price_cannot_drop_below_amount(self) -> None: booking = self.create() response = self.client.patch( f"/api/bookings/{booking['id']}", headers=self.admin, json={"price": 15` (стр. 327)
- `MainOutsourceTests.test_subtract_must_fit_remainderdef test_subtract_must_fit_remainder(self) -> None: booking = self.create() response = self.client.post( f"/api/bookings/{booking['id']}/additional-services", headers=self.admin, j` (стр. 334)
- `MainOutsourceTests.test_unknown_outsourcer_rejecteddef test_unknown_outsourcer_rejected(self) -> None: self.create(outsourcer="nope", expect=400)` (стр. 344)
- `MainOutsourceTests.test_edit_completed_reconciles_and_is_idempotentdef test_edit_completed_reconciles_and_is_idempotent(self) -> None: from app.database import SessionLocal from app.main import _booking_split_auto from app.models import Booking, O` (стр. 349)
- `MainOutsourceTests.statedef state() -> tuple[int, int, int]: with SessionLocal() as db: piggy = sum( int(t.amount) for t in db.scalars( select(PiggyBankTransaction).where( PiggyBankTransaction.booking_id ` (стр. 357)
- `MainOutsourceTests.test_paid_owner_share_not_rewrittendef test_paid_owner_share_not_rewritten(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare booking = self.create(outsource=None) self.comp` (стр. 382)
- `MainOutsourceTests.test_report_and_movementsdef test_report_and_movements(self) -> None: first = self.new_outsourcer("СтеклоСервис") self.new_outsourcer("Пустой") done = self.create(outsourcer=first) self.complete(done["id"]` (стр. 406)
- `MainOutsourceTests.test_report_respects_perioddef test_report_respects_period(self) -> None: outsourcer = self.new_outsourcer() far = (datetime.now() + timedelta(days=60)).strftime("%d.%m.%Y") target = datetime.now() + timedel` (стр. 450)
- `MainOutsourceTests.test_booking_outsource_total_counts_main_and_additionaldef test_booking_outsource_total_counts_main_and_additional(self) -> None: from app.database import SessionLocal from app.main import _booking_outsource_total from app.models impor` (стр. 468)
- `MainOutsourceTests.test_money_flow_counts_main_outsourcedef test_money_flow_counts_main_outsource(self) -> None: from app.database import SessionLocal from app.main import _booking_money_split_detail from app.models import Booking outso` (стр. 483)
- `MainOutsourceTests.test_admin_fills_but_does_not_see_reportsdef test_admin_fills_but_does_not_see_reports(self) -> None: outsourcer = self.new_outsourcer() for url in ( "/api/owner/outsourcers/report?period=all", f"/api/owner/outsourcers/{o` (стр. 499)
- `MainOutsourceTests.test_worker_gets_no_outsource_datadef test_worker_gets_no_outsource_data(self) -> None: outsourcer = self.new_outsourcer() booking = self.create(outsourcer=outsourcer) response = self.client.post( f"/api/bookings/{` (стр. 514)

### backend/tests/test_booking_money_split.py (1360 строк)

Классы и функции (35):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 16)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 28)
- `class BookingMoneySplitTests(unittest.TestCase):` (стр. 33)
- `BookingMoneySplitTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 38)
- `BookingMoneySplitTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 67)
- `BookingMoneySplitTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 73)
- `BookingMoneySplitTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 82)
- `BookingMoneySplitTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser mapping = { "admin": self.ADMIN_TG_ID, "ivan": self.WORKER_TG_ID, ` (стр. 91)
- `BookingMoneySplitTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 108)
- `BookingMoneySplitTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 112)
- `BookingMoneySplitTests.create_bookingdef create_booking(self, *, status: str = "scheduled") -> dict: booking_date = self.next_active_date() create_response = self.client.post( "/api/bookings", headers=self.auth_header` (стр. 120)
- `BookingMoneySplitTests.get_splitdef get_split(self, booking_id: str, token: str) -> dict: response = self.client.get( f"/api/owner/bookings/{booking_id}/money-split", headers=self.auth_headers(token), ) self.asse` (стр. 155)
- `BookingMoneySplitTests.test_bookings_history_lists_and_filtersdef test_bookings_history_lists_and_filters(self) -> None: booking = self.create_booking(status="completed") response = self.client.get( "/api/owner/bookings-history", headers=self` (стр. 163)
- `BookingMoneySplitTests.test_bookings_history_totals_accepts_dd_mm_yyyy_datesdef test_bookings_history_totals_accepts_dd_mm_yyyy_dates(self) -> None: booking = self.create_booking(status="completed") booking_date = booking["date"] dated = self.client.get( f` (стр. 215)
- `BookingMoneySplitTests.test_money_split_get_returns_full_distributiondef test_money_split_get_returns_full_distribution(self) -> None: booking = self.create_booking(status="completed") split = self.get_split(booking["id"], self.owner_token) self.ass` (стр. 234)
- `BookingMoneySplitTests.test_money_split_update_changes_all_partsdef test_money_split_update_changes_all_parts(self) -> None: from app.database import SessionLocal from app.models import BookingWorker, Expense, OwnerProfitShare, PiggyBankTransac` (стр. 252)
- `BookingMoneySplitTests.test_money_split_reset_restores_auto_valuesdef test_money_split_reset_restores_auto_values(self) -> None: booking = self.create_booking(status="completed") split = self.get_split(booking["id"], self.owner_token) response = ` (стр. 330)
- `BookingMoneySplitTests.test_money_split_rejects_paid_owner_sharedef test_money_split_rejects_paid_owner_share(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare booking = self.create_booking(status="com` (стр. 347)
- `BookingMoneySplitTests.test_money_split_rejects_unfinished_bookingdef test_money_split_rejects_unfinished_booking(self) -> None: booking = self.create_booking(status="scheduled") response = self.client.put( f"/api/owner/bookings/{booking['id']}/m` (стр. 374)
- `BookingMoneySplitTests.test_money_split_requires_owner_roledef test_money_split_requires_owner_role(self) -> None: booking = self.create_booking(status="completed") get_response = self.client.get( f"/api/owner/bookings/{booking['id']}/mone` (стр. 384)
- `BookingMoneySplitTests.test_money_split_missing_booking_returns_404def test_money_split_missing_booking_returns_404(self) -> None: response = self.client.get( f"/api/owner/bookings/{uuid4().hex}/money-split", headers=self.auth_headers(self.owner_t` (стр. 400)
- `BookingMoneySplitTests.test_credit_booking_skips_piggy_deposit_and_owner_sharedef test_credit_booking_skips_piggy_deposit_and_owner_share(self) -> None: booking_date = self.next_active_date() create_response = self.client.post( "/api/bookings", headers=self.` (стр. 407)
- `BookingMoneySplitTests.test_money_split_subtract_additional_service_pipelinedef test_money_split_subtract_additional_service_pipeline(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.ge` (стр. 469)
- `BookingMoneySplitTests.test_money_split_subtract_other_master_paid_included_in_totaldef test_money_split_subtract_other_master_paid_included_in_total(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc` (стр. 565)
- `BookingMoneySplitTests.test_money_split_pipeline_with_materials_not_in_orderdef test_money_split_pipeline_with_materials_not_in_order(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.ge` (стр. 636)
- `BookingMoneySplitTests.test_money_split_pipeline_materials_step_lastdef test_money_split_pipeline_materials_step_last(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.get(Servic` (стр. 711)
- `BookingMoneySplitTests.test_money_split_classic_with_subtract_additional_servicedef test_money_split_classic_with_subtract_additional_service(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = d` (стр. 785)
- `BookingMoneySplitTests.test_toggling_payment_settled_does_not_duplicate_piggy_depositsdef test_toggling_payment_settled_does_not_duplicate_piggy_deposits(self) -> None: from app.database import SessionLocal from app.models import PiggyBankTransaction from sqlalchemy` (стр. 860)
- `BookingMoneySplitTests.deposit_countdef deposit_count(booking_id: str) -> int: with SessionLocal() as db: return len( db.scalars( select(PiggyBankTransaction).where( PiggyBankTransaction.booking_id == booking_id, Pig` (стр. 865)
- `BookingMoneySplitTests.test_money_split_add_service_remainder_to_piggy_and_ownersdef test_money_split_add_service_remainder_to_piggy_and_owners(self) -> None: from app.database import SessionLocal from app.models import PiggyBankTransaction, Service from sqlalc` (стр. 903)
- `BookingMoneySplitTests.test_money_split_outsource_additional_servicedef test_money_split_outsource_additional_service(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.get(Servic` (стр. 1000)
- `BookingMoneySplitTests.test_toggle_outsource_additional_service_via_patchdef test_toggle_outsource_additional_service_via_patch(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.get(S` (стр. 1086)
- `BookingMoneySplitTests.test_service_mode_weights_respect_complaintsdef test_service_mode_weights_respect_complaints(self) -> None: from datetime import timedelta, timezone from app.database import SessionLocal from app.models import Penalty, Servi` (стр. 1172)
- `BookingMoneySplitTests.test_single_active_owner_gets_full_sharedef test_single_active_owner_gets_full_share(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare, StaffUser from sqlalchemy import select w` (стр. 1251)
- `BookingMoneySplitTests.test_money_split_rest_piggy_modedef test_money_split_rest_piggy_mode(self) -> None: from app.database import SessionLocal from app.models import PiggyBankTransaction, Service from sqlalchemy import select with Se` (стр. 1284)

### backend/tests/test_booking_outsource_guard.py (176 строк)

Классы и функции (14):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 33)
- `class BookingOutsourceGuardTests(unittest.TestCase):` (стр. 37)
- `BookingOutsourceGuardTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 41)
- `BookingOutsourceGuardTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 63)
- `BookingOutsourceGuardTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 69)
- `BookingOutsourceGuardTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 78)
- `BookingOutsourceGuardTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 87)
- `BookingOutsourceGuardTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 101)
- `BookingOutsourceGuardTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 105)
- `BookingOutsourceGuardTests.create_bookingdef create_booking(self) -> dict: response = self.client.post( "/api/bookings", headers=self.auth_headers(self.admin_token), json={ "clientId": "", "clientName": "Outsource Guard",` (стр. 113)
- `BookingOutsourceGuardTests.test_patch_saves_outsourcedef test_patch_saves_outsource(self) -> None: booking = self.create_booking() response = self.client.patch( f"/api/bookings/{booking['id']}", headers=self.auth_headers(self.admin_t` (стр. 138)
- `BookingOutsourceGuardTests.test_patch_turning_off_clears_outsourcedef test_patch_turning_off_clears_outsource(self) -> None: booking = self.create_booking() self.client.patch( f"/api/bookings/{booking['id']}", headers=self.auth_headers(self.admin` (стр. 149)
- `BookingOutsourceGuardTests.test_patch_without_outsource_fields_still_worksdef test_patch_without_outsource_fields_still_works(self) -> None: booking = self.create_booking() response = self.client.patch( f"/api/bookings/{booking['id']}", headers=self.auth` (стр. 165)

### backend/tests/test_booking_schedule_validation.py (102 строк)

Классы и функции (9):

- `class BookingScheduleValidationTests(unittest.TestCase):` (стр. 20)
- `BookingScheduleValidationTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_schedule_{uuid4().hex}` (стр. 21)
- `BookingScheduleValidationTests.tearDowndef tearDown(self) -> None: self.session.close() self.engine.dispose() if self.db_path.exists():` (стр. 45)
- `BookingScheduleValidationTests._add_daydef _add_day(self, day_index: int, *, open_time: str, close_time: str, active: bool = True) -> None: self.session.add( self.schedule_entry_cls( day_index=day_index, day_label="Тест` (стр. 51)
- `BookingScheduleValidationTests.test_slot_inside_working_hours_passesdef test_slot_inside_working_hours_passes(self) -> None: self._add_day(0, open_time="09:00", close_time="19:00") # 12.09.2026 — суббота (day_index=0): 12:00 + 60 мин = 13:00 < 19:0` (стр. 63)
- `BookingScheduleValidationTests.test_end_after_close_mentions_computed_enddef test_end_after_close_mentions_computed_end(self) -> None: self._add_day(0, open_time="09:00", close_time="19:00") with self.assertRaises(HTTPException) as ctx: self.ensure_with` (стр. 68)
- `BookingScheduleValidationTests.test_start_before_open_mentions_early_startdef test_start_before_open_mentions_early_start(self) -> None: self._add_day(0, open_time="09:00", close_time="19:00") # Запись без времени (00:00): начало раньше открытия with sel` (стр. 79)
- `BookingScheduleValidationTests.test_missing_day_row_reports_unavailable_daydef test_missing_day_row_reports_unavailable_day(self) -> None: with self.assertRaises(HTTPException) as ctx: self.ensure_within_schedule(self.session, "13.09.2026", "12:00", 60) s` (стр. 87)
- `BookingScheduleValidationTests.test_end_crossing_midnight_labels_next_daydef test_end_crossing_midnight_labels_next_day(self) -> None: self._add_day(0, open_time="09:00", close_time="23:00") # 22:00 + 180 мин = 25:00 -> «01:00 (+1 дн.)» with self.assert` (стр. 93)

### backend/tests/test_bot_help.py (125 строк)

Классы и функции (11):

- `_runtimedef _runtime(*, training_url: str | None = "https://training.example") -> BotRuntime: return BotRuntime( token="t", webapp_url="https://app.example", api_base="https://api.example"` (стр. 14)
- `_run_updatedef _run_update(runtime: BotRuntime, update: dict) -> list[tuple[str, dict]]: calls: list[tuple[str, dict]] = [] def fake_telegram_call(_runtime, method: str, payload: dict | None ` (стр. 23)
- `fake_telegram_calldef fake_telegram_call(_runtime, method: str, payload: dict | None = None, **_kwargs): calls.append((method, payload or {})) return {}` (стр. 26)
- `fake_multipart_calldef fake_multipart_call(_runtime, method: str, *, fields: dict | None = None, files: dict | None = None) -> None: # sendPhoto/sendDocument идут multipart-каналом мимо _telegram_cal` (стр. 30)
- `fake_public_senddef fake_public_send(chat_id, text, **_kwargs) -> None: calls.append(("sendMessage", {"chat_id": chat_id, "text": text}))` (стр. 35)
- `fake_public_senddef fake_public_send(chat_id, text, **_kwargs) -> None: calls.append(("sendMessage", {"chat_id": chat_id, "text": text}))` (стр. 43)
- `test_help_command_sends_training_message_with_webapp_buttondef test_help_command_sends_training_message_with_webapp_button() -> None: calls = _run_update( _runtime(), {"message": {"chat": {"id": 777}, "text": "/help"}}, ) sent = [payload f` (стр. 64)
- `test_help_button_falls_back_to_main_webapp_url_when_training_unsetdef test_help_button_falls_back_to_main_webapp_url_when_training_unset() -> None: calls = _run_update( _runtime(training_url=None), {"message": {"chat": {"id": 778}, "text": "/help` (стр. 85)
- `test_help_command_registered_in_bot_menudef test_help_command_registered_in_bot_menu() -> None: calls: list[tuple[str, dict]] = [] runtime = _runtime() def fake_telegram_call(_runtime, method: str, payload: dict | None =` (стр. 97)
- `fake_telegram_calldef fake_telegram_call(_runtime, method: str, payload: dict | None = None, **_kwargs): calls.append((method, payload or {})) return {}` (стр. 101)
- `test_help_does_not_break_start_commanddef test_help_does_not_break_start_command() -> None: calls = _run_update( _runtime(), {"message": {"chat": {"id": 779}, "text": "/start"}}, ) sent = [payload for method, payload i` (стр. 118)

### backend/tests/test_broadcast_edge_cases.py (315 строк)

Классы и функции (20):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 18)
- `class BroadcastEdgeCaseTests(unittest.TestCase):` (стр. 30)
- `BroadcastEdgeCaseTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 33)
- `BroadcastEdgeCaseTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 52)
- `BroadcastEdgeCaseTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 58)
- `BroadcastEdgeCaseTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 67)
- `BroadcastEdgeCaseTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(respo` (стр. 76)
- `BroadcastEdgeCaseTests.disable_owner_two_factordef disable_owner_two_factor(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_s` (стр. 84)
- `BroadcastEdgeCaseTests.clear_all_owner_telegram_chat_idsdef clear_all_owner_telegram_chat_ids(self) -> None: """Remove telegram_chat_id from all owners so no one is eligible for broadcast.""" from app.database import SessionLocal from a` (стр. 95)
- `BroadcastEdgeCaseTests.set_owner_telegram_chat_idsdef set_owner_telegram_chat_ids(self, *, all_good: bool) -> int: """Привязывает уникальные telegram_chat_id всем владельцам. Число владельцев не фиксировано: в dev-сиде это creator` (стр. 108)
- `BroadcastEdgeCaseTests.count_owner_notificationsdef count_owner_notifications(self) -> int: from app.database import SessionLocal from app.models import Notification with SessionLocal() as db: return len( db.scalars( select(Noti` (стр. 136)
- `BroadcastEdgeCaseTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 150)
- `BroadcastEdgeCaseTests.test_export_broadcast_returns_503_when_no_owners_have_telegram_chat_iddef test_export_broadcast_returns_503_when_no_owners_have_telegram_chat_id( self,` (стр. 157)
- `BroadcastEdgeCaseTests.test_report_broadcast_returns_503_when_no_owners_have_telegram_chat_iddef test_report_broadcast_returns_503_when_no_owners_have_telegram_chat_id( self,` (стр. 189)
- `BroadcastEdgeCaseTests._login_ownerdef _login_owner(self) -> str: self.disable_owner_two_factor() return self.login_staff("owner", "owner")` (стр. 227)
- `BroadcastEdgeCaseTests.test_export_broadcast_returns_207_on_partial_failuredef test_export_broadcast_returns_207_on_partial_failure(self) -> None: """POST /api/owner/exports/report/telegram: часть доставок падает → 207.""" # chat_id выставляем ДО логина: ` (стр. 231)
- `BroadcastEdgeCaseTests._flaky_senddef _flaky_send(chat_id, *, file_name, content, caption=None, mime_type=None): if str(chat_id).startswith("66"):` (стр. 238)
- `BroadcastEdgeCaseTests.test_piggy_bank_export_broadcast_returns_207_on_partial_failuredef test_piggy_bank_export_broadcast_returns_207_on_partial_failure(self) -> None: """POST /api/owner/exports/piggy-bank/telegram (эндпоинт из баг-репорта):` (стр. 265)
- `BroadcastEdgeCaseTests._flaky_senddef _flaky_send(chat_id, *, file_name, content, caption=None, mime_type=None): if str(chat_id).startswith("66"):` (стр. 271)
- `BroadcastEdgeCaseTests.test_export_broadcast_returns_200_when_all_delivereddef test_export_broadcast_returns_200_when_all_delivered(self) -> None: """POST /api/owner/exports/report/telegram: все доставки успешны → 200 c legacy-телом OwnerExportDeliveryPay` (стр. 290)

### backend/tests/test_cancel_reason.py (221 строк)

Классы и функции (17):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 27)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 38)
- `class CancelReasonTests(unittest.TestCase):` (стр. 42)
- `CancelReasonTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 45)
- `CancelReasonTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 72)
- `CancelReasonTests._set_owner_telegram_iddef _set_owner_telegram_id(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: for item in db.scalars(select(StaffUser)` (стр. 87)
- `CancelReasonTests._make_servicedef _make_service(self) -> str: from app.database import SessionLocal from app.models import Service sid = f"svc-det-{uuid4().hex[:8]}" with SessionLocal() as db: db.add( Service( ` (стр. 97)
- `CancelReasonTests._createdef _create(self, status: str = "completed") -> str: self._slot += 1 # Завершённая — сегодня; активная — завтра (слот не в прошлом). day = date.today() + timedelta(days=0 if status` (стр. 116)
- `CancelReasonTests._patchdef _patch(self, booking_id: str, body: dict): return self.client.patch(f"/api/bookings/{booking_id}", headers=self.owner, json=body)` (стр. 146)
- `CancelReasonTests._okdef _ok(self, booking_id: str, body: dict) -> dict: response = self._patch(booking_id, body) self.assertEqual(response.status_code, 200, response.text) return response.json()` (стр. 149)
- `CancelReasonTests.test_cancel_with_reason_and_comment_saveddef test_cancel_with_reason_and_comment_saved(self) -> None: booking_id = self._create() data = self._ok( booking_id, {"status": "cancelled", "cancelReason": "found_cheaper", "canc` (стр. 156)
- `CancelReasonTests.test_other_requires_commentdef test_other_requires_comment(self) -> None: booking_id = self._create() response = self._patch(booking_id, {"status": "cancelled", "cancelReason": "other"}) self.assertEqual(res` (стр. 175)
- `CancelReasonTests.test_unknown_reason_rejecteddef test_unknown_reason_rejected(self) -> None: booking_id = self._create() response = self._patch(booking_id, {"status": "cancelled", "cancelReason": "zzz"}) self.assertEqual(resp` (стр. 187)
- `CancelReasonTests.test_cancel_without_reason_still_worksdef test_cancel_without_reason_still_works(self) -> None: booking_id = self._create() data = self._ok(booking_id, {"status": "cancelled"}) self.assertEqual(data["cancelReason"], ""` (стр. 192)
- `CancelReasonTests.test_no_show_defaults_reasondef test_no_show_defaults_reason(self) -> None: booking_id = self._create("scheduled") data = self._ok(booking_id, {"status": "no_show"}) self.assertEqual(data["cancelReason"], "no` (стр. 198)
- `CancelReasonTests.test_reactivation_clears_reasondef test_reactivation_clears_reason(self) -> None: booking_id = self._create("scheduled") self._ok(booking_id, {"status": "cancelled", "cancelReason": "changed_mind", "cancelCommen` (стр. 203)
- `CancelReasonTests.test_edit_reason_keeps_cancelled_atdef test_edit_reason_keeps_cancelled_at(self) -> None: booking_id = self._create() first = self._ok(booking_id, {"status": "cancelled", "cancelReason": "changed_mind", "cancelComme` (стр. 211)

### backend/tests/test_concurrent_booking_patch.py (168 строк)

Классы и функции (11):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 23)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 35)
- `class ConcurrentBookingPatchTests(unittest.TestCase):` (стр. 39)
- `ConcurrentBookingPatchTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 43)
- `ConcurrentBookingPatchTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 64)
- `ConcurrentBookingPatchTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `ConcurrentBookingPatchTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 79)
- `ConcurrentBookingPatchTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: staff = d` (стр. 88)
- `ConcurrentBookingPatchTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 101)
- `ConcurrentBookingPatchTests.test_concurrent_notes_patch_has_no_lock_failuresdef test_concurrent_notes_patch_has_no_lock_failures(self) -> None: create_response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={ "client` (стр. 109)
- `ConcurrentBookingPatchTests.workerdef worker(value: str) -> None: barrier.wait(timeout=30) response = self.client.patch( f"/api/bookings/{booking_id}", headers={"Authorization": self.admin_token}, json={"notes": va` (стр. 139)

### backend/tests/test_config.py (148 строк)

Классы и функции (14):

- `test_normalize_database_url_converts_legacy_postgres_schemedef test_normalize_database_url_converts_legacy_postgres_scheme() -> None: raw_url = "postgres://user:pass@example.com:5432/appdb?sslmode=require&application_name=crm" assert _norm` (стр. 9)
- `test_normalize_database_url_uses_psycopg_for_postgresql_schemedef test_normalize_database_url_uses_psycopg_for_postgresql_scheme() -> None: raw_url = "postgresql://user:pass@example.com:5432/appdb" assert _normalize_database_url(raw_url) == "` (стр. 18)
- `test_normalize_database_url_keeps_explicit_driver_and_sqlitedef test_normalize_database_url_keeps_explicit_driver_and_sqlite() -> None: assert _normalize_database_url("postgresql+psycopg://user:pass@example.com/appdb") == "postgresql+psycop` (стр. 24)
- `test_strong_environments_reject_weak_secretdef test_strong_environments_reject_weak_secret(monkeypatch, environment: str) -> None: monkeypatch.setenv("APP_ENV", environment) monkeypatch.setenv("APP_SECRET", "change-me") mon` (стр. 30)
- `test_production_rejects_demo_seeddef test_production_rejects_demo_seed(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.setenv("ALLOW_DEMO_SE` (стр. 40)
- `test_production_init_data_ttl_defaults_to_24hdef test_production_init_data_ttl_defaults_to_24h(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.setenv("A` (стр. 50)
- `test_production_accepts_large_init_data_ttldef test_production_accepts_large_init_data_ttl(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.setenv("ALL` (стр. 60)
- `test_cors_rejects_wildcard_with_credentialsdef test_cors_rejects_wildcard_with_credentials(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "development") monkeypatch.setenv("CORS_ORIGINS", "*") with pytest.raises(Runtim` (стр. 70)
- `test_production_postgres_defaults_to_required_tlsdef test_production_postgres_defaults_to_required_tls(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.seten` (стр. 78)
- `test_production_rejects_disabled_tls_from_urldef test_production_rejects_disabled_tls_from_url(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.setenv("A` (стр. 89)
- `test_development_postgres_does_not_force_tlsdef test_development_postgres_does_not_force_tls(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "development") monkeypatch.setenv("DATABASE_URL", "postgresql://user:pass@examp` (стр. 102)
- `test_vercel_production_rejects_sqlitedef test_vercel_production_rejects_sqlite(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "production") monkeypatch.setenv("VERCEL", "1") monkeypatch.setenv("APP_SECRET", "a" *` (стр. 110)
- `test_permanent_owner_config_is_strict_and_contains_no_defaultsdef test_permanent_owner_config_is_strict_and_contains_no_defaults(monkeypatch) -> None: monkeypatch.setenv("APP_ENV", "test") monkeypatch.setenv("PERMANENT_TELEGRAM_OWNERS", json.` (стр. 122)
- `test_strong_environments_neutralize_insecure_client_authdef test_strong_environments_neutralize_insecure_client_auth(monkeypatch, environment: str) -> None: """H-01: ALLOW_INSECURE_CLIENT_AUTH=true обязан гаснуть в prod/staging. Иначе л` (стр. 136)

### backend/tests/test_contact_abuse.py (116 строк)

Классы и функции (13):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 20)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 26)
- `class ContactAbuseTests(unittest.TestCase):` (стр. 30)
- `ContactAbuseTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 31)
- `ContactAbuseTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 54)
- `ContactAbuseTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 60)
- `ContactAbuseTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 69)
- `ContactAbuseTests.post_contactdef post_contact(self, **overrides): payload = { "name": "Иван", "phone": "+7 (999) 123-45-67", "service": "Мойка", "message": "Позвоните", } payload.update(overrides) return self.` (стр. 78)
- `ContactAbuseTests.test_legit_contact_still_accepteddef test_legit_contact_still_accepted(self) -> None: response = self.post_contact() self.assertEqual(response.status_code, 200, response.text) self.assertIn("отправлена", response.` (стр. 88)
- `ContactAbuseTests.test_oversized_message_rejected_with_422def test_oversized_message_rejected_with_422(self) -> None: response = self.post_contact(message="x" * 2001) self.assertEqual(response.status_code, 422, response.text)` (стр. 93)
- `ContactAbuseTests.test_oversized_name_rejected_with_422def test_oversized_name_rejected_with_422(self) -> None: response = self.post_contact(name="n" * 101) self.assertEqual(response.status_code, 422, response.text)` (стр. 97)
- `ContactAbuseTests.test_oversized_service_rejected_with_422def test_oversized_service_rejected_with_422(self) -> None: response = self.post_contact(service="s" * 121) self.assertEqual(response.status_code, 422, response.text)` (стр. 101)
- `ContactAbuseTests.test_contact_is_rate_limiteddef test_contact_is_rate_limited(self) -> None: from app.main import _LOGIN_MAX_ATTEMPTS for _ in range(_LOGIN_MAX_ATTEMPTS):` (стр. 105)

### backend/tests/test_content.py (178 строк)

Классы и функции (11):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 24)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 35)
- `class ContentTests(unittest.TestCase):` (стр. 39)
- `ContentTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_content_{uuid4().hex}.` (стр. 42)
- `ContentTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 68)
- `ContentTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 81)
- `ContentTests._seed_contentdef _seed_content(self, value: dict) -> None: from app.main import get_db from app.models import AppSetting with next(get_db()) as db: row = db.get(AppSetting, "content") if row is` (стр. 92)
- `ContentTests.test_missing_row_returns_defaultdef test_missing_row_returns_default(self) -> None: res = self.client.get("/api/content") assert res.status_code == 200, res.text payload = res.json() assert isinstance(payload["he` (стр. 104)
- `ContentTests.test_legacy_format_is_migrated_on_readdef test_legacy_format_is_migrated_on_read(self) -> None: self._seed_content({ "hero": { "backgroundImage": "/hero-bg.jpg", "badgeText": "ATMOSFERA", "title": "Ваш автомобиль заслу` (стр. 111)
- `ContentTests.test_new_format_passes_throughdef test_new_format_passes_through(self) -> None: self._seed_content({ "hero": { "backgroundImage": "/hero-bg.jpg", "badgeText": "ATMOSFERA", "title": {"before": "Ваш автомобиль за` (стр. 134)
- `ContentTests.test_put_roundtrip_new_formatdef test_put_roundtrip_new_format(self) -> None: payload = { "hero": { "backgroundImage": "/bg.jpg", "badgeText": "ATMOSFERA", "title": {"before": "A ", "highlight": "H", "after": ` (стр. 155)

### backend/tests/test_data_cleanup.py (310 строк)

Классы и функции (13):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 16)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 22)
- `class DataCleanupTests(unittest.TestCase):` (стр. 26)
- `DataCleanupTests.setUpdef setUp(self) -> None: from fastapi.testclient import TestClient data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path ` (стр. 30)
- `DataCleanupTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 58)
- `DataCleanupTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser mapping = {"admin": self.ADMIN_TG_ID` (стр. 71)
- `DataCleanupTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 86)
- `DataCleanupTests._seed_operationaldef _seed_operational(self) -> None: from app.database import SessionLocal from app.models import Client, Expense, Income, PiggyBankTransaction now = datetime.now(timezone.utc) wit` (стр. 89)
- `DataCleanupTests.test_preview_execute_restore_purgedef test_preview_execute_restore_purge(self) -> None: self._seed_operational() owner = self.auth_headers(self.owner_token) # preview range: старый период должен найти 3 финансовые ` (стр. 110)
- `DataCleanupTests.test_non_owner_forbiddendef test_non_owner_forbidden(self) -> None: admin = self.auth_headers(self.admin_token) resp = self.client.post( "/api/owner/data-cleanup/preview", headers=admin, json={"entities":` (стр. 182)
- `DataCleanupTests.test_purge_without_passworddef test_purge_without_password(self) -> None: self._seed_operational() owner = self.auth_headers(self.owner_token) executed = self.client.post( "/api/owner/data-cleanup/execute", ` (стр. 191)
- `DataCleanupTests.test_deleted_bookings_hidden_from_history_and_payrolldef test_deleted_bookings_hidden_from_history_and_payroll(self) -> None: from app.database import SessionLocal from app.models import Booking self._seed_operational() owner = self.` (стр. 210)
- `DataCleanupTests.test_piggy_cleanup_drags_period_bookings_without_piggy_txdef test_piggy_cleanup_drags_period_bookings_without_piggy_tx(self) -> None: """Кредитная запись без проводок копилки тоже уходит при чистке копилки.""" from app.database import Se` (стр. 257)

### backend/tests/test_database_config.py (44 строк)

Классы и функции (3):

- `test_postgres_config_preserves_standard_query_parametersdef test_postgres_config_preserves_standard_query_parameters() -> None: raw = ( "postgresql+psycopg://user:secret@example.com/app" "?application_name=crm&connect_timeout=7&options=` (стр. 8)
- `test_url_sslmode_wins_and_verify_full_ca_is_preserveddef test_url_sslmode_wins_and_verify_full_ca_is_preserved() -> None: normalized, connect_args = database._database_connection_config( "postgresql+psycopg://user:secret@example.com/` (стр. 30)
- `test_sqlite_config_does_not_add_tlsdef test_sqlite_config_does_not_add_tls() -> None: normalized, connect_args = database._database_connection_config("sqlite:////tmp/test.sqlite3") assert normalized == "sqlite:////t` (стр. 40)

### backend/tests/test_deposit.py (674 строк)

Классы и функции (30):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 27)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 38)
- `class DepositTests(unittest.TestCase):` (стр. 43)
- `DepositTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 47)
- `DepositTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 74)
- `DepositTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 91)
- `DepositTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 106)
- `DepositTests._create_clientdef _create_client(self) -> str: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" with SessionLocal() as db: db.add( Client( ` (стр. 109)
- `DepositTests._activate_depositdef _activate_deposit(self, client_id: str, monthly: int = 4000, **plan_fields) -> None: payload: dict = {"clientId": client_id, "depositActive": True, "depositMonthly": monthly} p` (стр. 127)
- `DepositTests._topupdef _topup(self, client_id: str, amount: float = 4000.0) -> None: response = self.client.post( f"/api/owner/deposits/{client_id}/topup", headers=self._auth_headers(self.owner_token` (стр. 137)
- `DepositTests._record_washdef _record_wash(self, client_id: str, price: float = 1000.0, car: str = "BMW", plate: str = "M001AA", service_id: str = "") -> None: response = self.client.post( f"/api/owner/depo` (стр. 145)
- `DepositTests._overviewdef _overview(self, client_id: str) -> dict: response = self.client.get( f"/api/owner/deposits/{client_id}", headers=self._auth_headers(self.owner_token), ) self.assertEqual(respon` (стр. 160)
- `DepositTests.test_activate_and_topup_and_balancedef test_activate_and_topup_and_balance(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) overview = self._overv` (стр. 172)
- `DepositTests.test_credit_wash_deducts_and_no_immediate_piggy_depositdef test_credit_wash_deducts_and_no_immediate_piggy_deposit(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) se` (стр. 191)
- `DepositTests.test_settle_month_returns_wash_total_to_piggy_bankdef test_settle_month_returns_wash_total_to_piggy_bank(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) self._r` (стр. 229)
- `DepositTests.test_settle_month_replays_custom_service_settingsdef test_settle_month_replays_custom_service_settings(self) -> None: from app.database import SessionLocal from app.models import Booking, OwnerProfitShare, PiggyBankTransaction, S` (стр. 286)
- `DepositTests.test_settle_month_twice_is_rejecteddef test_settle_month_twice_is_rejected(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) self._record_wash(clie` (стр. 327)
- `DepositTests.test_wash_requires_active_depositdef test_wash_requires_active_deposit(self) -> None: client_id = self._create_client() response = self.client.post( f"/api/owner/deposits/{client_id}/washes", headers=self._auth_he` (стр. 348)
- `DepositTests.test_topup_requires_active_depositdef test_topup_requires_active_deposit(self) -> None: client_id = self._create_client() response = self.client.post( f"/api/owner/deposits/{client_id}/topup", headers=self._auth_he` (стр. 357)
- `DepositTests.test_export_exceldef test_export_excel(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) self._record_wash(client_id, 1000) respo` (стр. 366)
- `DepositTests.test_export_alldef test_export_all(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) response = self.client.get( "/api/owner/deposits/export-all.xlsx", head` (стр. 382)
- `DepositTests.test_overview_allowed_for_admindef test_overview_allowed_for_admin(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) response = self.client.get( f"/api/owner/deposits/{clie` (стр. 396)
- `DepositTests.test_activate_deposit_as_admindef test_activate_deposit_as_admin(self) -> None: client_id = self._create_client() response = self.client.patch( f"/api/owner/deposits/{client_id}", headers=self._auth_headers(sel` (стр. 406)
- `DepositTests.test_settle_month_allowed_for_admindef test_settle_month_allowed_for_admin(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) self._topup(client_id, 4000) self._record_wash(clie` (стр. 424)
- `DepositTests.test_settle_refunds_only_actual_debitsdef test_settle_refunds_only_actual_debits(self) -> None: from app.database import SessionLocal from app.models import Booking client_id = self._create_client() self._activate_depo` (стр. 443)
- `DepositTests.test_closed_month_retains_subscription_and_limit_after_plan_editdef test_closed_month_retains_subscription_and_limit_after_plan_edit(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, monthly=4000, depositPlan="w` (стр. 475)
- `DepositTests.test_per_wash_plan_charges_tariff_and_no_refund_at_settledef test_per_wash_plan_charges_tariff_and_no_refund_at_settle(self) -> None: client_id = self._create_client() self._activate_deposit( client_id, monthly=0, depositPlan="per_wash",` (стр. 489)
- `DepositTests.test_washes_plan_charges_full_price_and_refunds_only_covereddef test_washes_plan_charges_full_price_and_refunds_only_covered(self) -> None: client_id = self._create_client() self._activate_deposit( client_id, monthly=4000, depositPlan="wash` (стр. 542)
- `DepositTests.test_washes_plan_carryover_from_previous_monthdef test_washes_plan_carryover_from_previous_month(self) -> None: from datetime import date from uuid import uuid4 as _uuid4 from app.database import SessionLocal from app.models i` (стр. 612)
- `DepositTests.test_deposit_export_telegram_endpoints_reachabledef test_deposit_export_telegram_endpoints_reachable(self) -> None: client_id = self._create_client() self._activate_deposit(client_id, 4000) response = self.client.post( f"/api/ow` (стр. 652)

### backend/tests/test_deposit_guards.py (323 строк)

Классы и функции (19):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 24)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 36)
- `class DepositGuardTests(unittest.TestCase):` (стр. 40)
- `DepositGuardTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 43)
- `DepositGuardTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 68)
- `DepositGuardTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 78)
- `DepositGuardTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 87)
- `DepositGuardTests._set_owner_telegram_iddef _set_owner_telegram_id(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = db` (стр. 96)
- `DepositGuardTests._create_clientdef _create_client(self) -> str: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" with SessionLocal() as db: db.add( Client( ` (стр. 107)
- `DepositGuardTests._activatedef _activate(self, client_id: str, monthly: int = 4000) -> None: response = self.client.patch( f"/api/owner/deposits/{client_id}", headers={"Authorization": self.owner_token}, jso` (стр. 125)
- `DepositGuardTests._txn_countdef _txn_count(self, op_key: str) -> int: from app.database import SessionLocal from app.models import DepositTransaction from sqlalchemy import func, select with SessionLocal() as` (стр. 133)
- `DepositGuardTests.test_topup_double_submit_single_txndef test_topup_double_submit_single_txn(self) -> None: client_id = self._create_client() self._activate(client_id) key = f"op-{uuid4().hex}" body = {"clientId": client_id, "amount"` (стр. 148)
- `DepositGuardTests.test_adjust_double_submit_single_txndef test_adjust_double_submit_single_txn(self) -> None: client_id = self._create_client() self._activate(client_id) key = f"op-{uuid4().hex}" body = {"clientId": client_id, "amount` (стр. 169)
- `DepositGuardTests.test_settle_double_sequential_400_and_quantizeddef test_settle_double_sequential_400_and_quantized(self) -> None: from datetime import datetime from app.database import SessionLocal from app.models import DepositMonth from sqla` (стр. 183)
- `DepositGuardTests.test_legacy_floats_convert_applieddef test_legacy_floats_convert_applied(self) -> None: from sqlalchemy import text from app.database import engine from app.migrations_extra import ( upgrade_deposit_month_numeric, ` (стр. 218)
- `DepositGuardTests.test_nan_defers_numeric_migrationdef test_nan_defers_numeric_migration(self) -> None: from sqlalchemy import text from app.database import engine from app.migrations_extra import upgrade_deposit_month_numeric with` (стр. 253)
- `DepositGuardTests.test_registry_contains_deposit_migrationsdef test_registry_contains_deposit_migrations(self) -> None: from app.migrations_extra import EXTRA_MIGRATIONS ids = [version for version, _ in EXTRA_MIGRATIONS] self.assertIn("202` (стр. 275)
- `test_closed_month_snapshot_upgrade_on_existing_baselinedef test_closed_month_snapshot_upgrade_on_existing_baseline(tmp_path): from unittest.mock import patch from sqlalchemy import create_engine from app.migrations_extra import EXTRA_M` (стр. 283)
- `DepositGuardTests.unexpected_baselinedef unexpected_baseline(): raise AssertionError("The recorded baseline must be skipped")` (стр. 301)

### backend/tests/test_deposit_queries.py (145 строк)

Классы и функции (6):

- `depositsdef deposits(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:") monke` (стр. 12)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 72)
- `test_list_does_not_query_per_client_and_keeps_centsdef test_list_does_not_query_per_client_and_keeps_cents(deposits): app, db, client, reads = deposits def summary():` (стр. 81)
- `summarydef summary(): db.expunge_all() reads.clear() result = app.list_deposit_clients(db=db, session_data={"role": "admin"}) assert len(reads) == 4 assert "deposit_transactions.descripti` (стр. 84)
- `test_overview_groups_charges_and_respects_closed_monthsdef test_overview_groups_charges_and_respects_closed_months(deposits, plan, payable): app, db, client, reads = deposits client.deposit_plan = plan db.commit() result = app._deposit` (стр. 115)
- `test_overview_closed_month_without_operations_uses_snapshotdef test_overview_closed_month_without_operations_uses_snapshot(deposits): app, db, client, reads = deposits db.add(app.DepositMonth( id="feb", client_id=client.id, month="02.2027"` (стр. 135)

### backend/tests/test_double_booking.py (176 строк)

Классы и функции (13):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class DoubleBookingTests(unittest.TestCase):` (стр. 38)
- `DoubleBookingTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 41)
- `DoubleBookingTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 62)
- `DoubleBookingTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 68)
- `DoubleBookingTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 77)
- `DoubleBookingTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: staff = d` (стр. 86)
- `DoubleBookingTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 99)
- `DoubleBookingTests.booking_payloaddef booking_payload(self, phone: str, worker_id: str, worker_name: str) -> dict: return { "clientId": "", "clientName": "Double Slot", "clientPhone": phone, "service": "Мойка базов` (стр. 107)
- `DoubleBookingTests.test_sequential_double_booking_same_box_rejecteddef test_sequential_double_booking_same_box_rejected(self) -> None: first = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self.booking_payloa` (стр. 126)
- `DoubleBookingTests.test_concurrent_double_booking_same_box_single_winnerdef test_concurrent_double_booking_same_box_single_winner(self) -> None: barrier = threading.Barrier(2) statuses: list[int] = [] lock = threading.Lock() def worker(phone: str, work` (стр. 144)
- `DoubleBookingTests.workerdef worker(phone: str, worker_id: str, worker_name: str) -> None: barrier.wait(timeout=30) response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}` (стр. 149)

### backend/tests/test_error_notifier.py (190 строк)

Роуты (2):

```
  `GET /boom` -> `_boom` (декоратор: стр. 154)
  `GET /missing` -> `_missing` (декоратор: стр. 179)
```

Классы и функции (11):

- `_transportdef _transport(chats=("111", "222")): """Подменяет получателей и отправку, собирая отправленные тексты.""" sent: list[tuple[str, str]] = [] with patch.object(en, "_fetch_owner_chat` (стр. 36)
- `_raised_value_errordef _raised_value_error(message: str = "boom") -> ValueError: try: raise ValueError(message) except ValueError as exc: return exc` (стр. 45)
- `test_notify_exception_sends_to_all_owners_with_contextdef test_notify_exception_sends_to_all_owners_with_context() -> None: en._reset_state_for_tests() with _transport() as sent: assert en.notify_exception(_raised_value_error(), conte` (стр. 52)
- `test_identical_error_suppressed_by_cooldowndef test_identical_error_suppressed_by_cooldown() -> None: en._reset_state_for_tests() with _transport() as sent: assert en.notify_exception(_raised_value_error("same")) is True # ` (стр. 65)
- `test_different_message_same_site_not_suppresseddef test_different_message_same_site_not_suppressed() -> None: en._reset_state_for_tests() with _transport() as sent: assert en.notify_exception(_raised_value_error("first")) asser` (стр. 74)
- `test_hourly_budget_blocks_extra_messagesdef test_hourly_budget_blocks_extra_messages(monkeypatch) -> None: monkeypatch.setenv("ERROR_NOTIFY_MAX_PER_HOUR", "1") en._reset_state_for_tests() with _transport() as sent: asser` (стр. 82)
- `test_disabled_env_disables_sendingdef test_disabled_env_disables_sending(monkeypatch) -> None: monkeypatch.setenv("ERROR_NOTIFY_ENABLED", "false") en._reset_state_for_tests() with _transport() as sent: assert not e` (стр. 92)
- `test_logging_handler_forwards_errors_and_dedupsdef test_logging_handler_forwards_errors_and_dedups() -> None: en._reset_state_for_tests() root = logging.getLogger() old_level = root.level handler = en.TelegramErrorNotifyHandler` (стр. 100)
- `test_install_is_idempotent_across_module_reloadsdef test_install_is_idempotent_across_module_reloads() -> None: root = logging.getLogger() before = list(root.handlers) try: en.install_error_notifying() handlers_after_first = [ h` (стр. 129)
- `test_unhandled_route_exception_returns_500_and_notifiesdef test_unhandled_route_exception_returns_500_and_notifies() -> None: en._reset_state_for_tests() app = FastAPI() @app.get("/boom") def _boom() -> dict:` (стр. 149)
- `test_http_exception_does_not_notifydef test_http_exception_does_not_notify() -> None: en._reset_state_for_tests() app = FastAPI() @app.get("/missing") def _missing() -> dict:` (стр. 174)

### backend/tests/test_finance_batch3.py (29 строк)

Классы и функции (3):

- `test_salary_proration_day_month_leap_and_cross_monthdef test_salary_proration_day_month_leap_and_cross_month() -> None: assert prorated_monthly_salary(3100, date(2025, 1, 1), date(2025, 1, 1)) == Decimal("100.00") assert prorated_mo` (стр. 9)
- `test_all_salary_base_is_only_current_calendar_monthdef test_all_salary_base_is_only_current_calendar_month() -> None: assert salary_base_for_period( 3100, date(2000, 1, 1), date(2099, 12, 31), period="all", today=date(2025, 1, 15),` (стр. 16)
- `test_invalid_query_dates_are_rejecteddef test_invalid_query_dates_are_rejected(value: str) -> None: with pytest.raises((TypeError, ValueError)):` (стр. 27)

### backend/tests/test_finance_calculations.py (24 строк)

Классы и функции (3):

- `test_money_rounds_half_up_without_binary_float_errordef test_money_rounds_half_up_without_binary_float_error() -> None: assert money("1.005") == Decimal("1.01") assert money_int("2.5") == 3` (стр. 9)
- `test_prorating_handles_leap_year_and_cross_monthdef test_prorating_handles_leap_year_and_cross_month() -> None: assert prorated_monthly_salary(2900, date(2024, 2, 1), date(2024, 2, 29)) == Decimal("2900.00") assert prorated_mont` (стр. 14)
- `test_strict_dates_and_rangedef test_strict_dates_and_range() -> None: assert parse_dmy("29.02.2024") == date(2024, 2, 29) with pytest.raises(ValueError):` (стр. 19)

### backend/tests/test_finance_edit.py (396 строк)

Классы и функции (31):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `class FinanceEditTestBase(unittest.TestCase):` (стр. 33)
- `FinanceEditTestBase.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 36)
- `FinanceEditTestBase.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 62)
- `FinanceEditTestBase._login_staffdef _login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(resp` (стр. 79)
- `FinanceEditTestBase._disable_owner_two_factordef _disable_owner_two_factor(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_` (стр. 87)
- `FinanceEditTestBase._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 98)
- `FinanceEditTestBase._login_clientdef _login_client(self, name: str = "Алиса Иванова", phone: str = "+7 (999) 111-22-33") -> str: telegram_id = "7" + "".join(ch for ch in phone if ch.isdigit())[-9:] init_data = f"u` (стр. 101)
- `FinanceEditTestBase._create_worker_and_logindef _create_worker_and_login( self, login: str = "testworker", password: str = "workerpass", role: str = "worker",` (стр. 119)
- `FinanceEditTestBase._valid_expense_payloaddef _valid_expense_payload(self, **overrides) -> dict: payload = { "title": "Аренда помещения", "amount": 15000, "category": "Аренда", "date": "10.01.2025", "note": "Январь 2025", ` (стр. 141)
- `FinanceEditTestBase._create_expensedef _create_expense(self, **overrides) -> dict: """Create an expense via POST and return the created record.""" payload = self._valid_expense_payload(**overrides) response = self.c` (стр. 152)
- `FinanceEditTestBase._valid_income_payloaddef _valid_income_payload(self, **overrides) -> dict: payload = { "amount": 5000, "source": "Аренда помещения", "note": "Январь 2025", "date": "15.01.2025", } payload.update(overri` (стр. 163)
- `FinanceEditTestBase._create_incomedef _create_income(self, **overrides) -> dict: """Create an income via POST and return the created record.""" payload = self._valid_income_payload(**overrides) response = self.clie` (стр. 173)
- `class PatchExpenseTests(FinanceEditTestBase):` (стр. 189)
- `PatchExpenseTests.test_patch_expense_updates_only_provided_fieldsdef test_patch_expense_updates_only_provided_fields(self) -> None: """PATCH with only amount updates amount; title, category, date, note stay unchanged.""" expense = self._create_e` (стр. 192)
- `PatchExpenseTests.test_patch_expense_returns_404_for_unknown_iddef test_patch_expense_returns_404_for_unknown_id(self) -> None: """PATCH with a non-existent expense ID returns 404.""" response = self.client.patch( "/api/expenses/nonexistent-id` (стр. 214)
- `PatchExpenseTests.test_patch_expense_returns_422_for_empty_bodydef test_patch_expense_returns_422_for_empty_body(self) -> None: """PATCH with an empty JSON body {} returns 422 (no fields to update).""" expense = self._create_expense() response` (стр. 223)
- `PatchExpenseTests.test_patch_expense_returns_422_for_negative_amountdef test_patch_expense_returns_422_for_negative_amount(self) -> None: """PATCH with a negative amount returns 422.""" expense = self._create_expense() response = self.client.patch(` (стр. 233)
- `PatchExpenseTests.test_patch_expense_returns_422_for_invalid_date_formatdef test_patch_expense_returns_422_for_invalid_date_format(self) -> None: """PATCH with a date not matching DD.MM.YYYY returns 422.""" expense = self._create_expense() response = s` (стр. 243)
- `PatchExpenseTests.test_patch_expense_returns_422_for_whitespace_titledef test_patch_expense_returns_422_for_whitespace_title(self) -> None: """PATCH with a whitespace-only title returns 422.""" expense = self._create_expense() response = self.client` (стр. 253)
- `PatchExpenseTests.test_patch_expense_returns_403_for_worker_roledef test_patch_expense_returns_403_for_worker_role(self) -> None: """PATCH by a worker returns 403.""" expense = self._create_expense() worker_token = self._create_worker_and_login` (стр. 263)
- `PatchExpenseTests.test_patch_expense_returns_403_for_client_roledef test_patch_expense_returns_403_for_client_role(self) -> None: """PATCH by a client returns 403.""" expense = self._create_expense() client_token = self._login_client() response` (стр. 276)
- `class PatchIncomeTests(FinanceEditTestBase):` (стр. 292)
- `PatchIncomeTests.test_patch_income_updates_only_provided_fieldsdef test_patch_income_updates_only_provided_fields(self) -> None: """PATCH with only amount updates amount; source, note, date stay unchanged.""" income = self._create_income() ori` (стр. 295)
- `PatchIncomeTests.test_patch_income_returns_404_for_unknown_iddef test_patch_income_returns_404_for_unknown_id(self) -> None: """PATCH with a non-existent income ID returns 404.""" response = self.client.patch( "/api/owner/incomes/nonexistent` (стр. 315)
- `PatchIncomeTests.test_patch_income_returns_422_for_empty_bodydef test_patch_income_returns_422_for_empty_body(self) -> None: """PATCH with an empty JSON body {} returns 422 (no fields to update).""" income = self._create_income() response = ` (стр. 324)
- `PatchIncomeTests.test_patch_income_returns_422_for_negative_amountdef test_patch_income_returns_422_for_negative_amount(self) -> None: """PATCH with a negative amount returns 422.""" income = self._create_income() response = self.client.patch( f"` (стр. 334)
- `PatchIncomeTests.test_patch_income_returns_422_for_whitespace_sourcedef test_patch_income_returns_422_for_whitespace_source(self) -> None: """PATCH with a whitespace-only source returns 422.""" income = self._create_income() response = self.client.` (стр. 344)
- `PatchIncomeTests.test_patch_income_clears_note_when_null_passeddef test_patch_income_clears_note_when_null_passed(self) -> None: """PATCH with note=null explicitly clears the note field.""" income = self._create_income(note="Важная заметка") s` (стр. 354)
- `PatchIncomeTests.test_patch_income_returns_403_for_accountant_roledef test_patch_income_returns_403_for_accountant_role(self) -> None: """PATCH by an accountant returns 403 (only owner can edit incomes).""" income = self._create_income() accounta` (стр. 368)
- `PatchIncomeTests.test_patch_income_returns_403_for_worker_roledef test_patch_income_returns_403_for_worker_role(self) -> None: """PATCH by a worker returns 403.""" income = self._create_income() worker_token = self._create_worker_and_login( l` (стр. 381)

### backend/tests/test_finance_integration_batch3.py (158 строк)

Классы и функции (9):

- `_expensedef _expense(**overrides) -> Expense: values = { "id": "expense-1", "title": "Химия", "amount": Decimal("1250.50"), "category": "Материалы", "date": "10.01.2025", "note": None, "re` (стр. 13)
- `dbdef db() -> Session: engine = create_engine("sqlite:///:memory:") Base.metadata.create_all(engine) with Session(engine) as session: yield session engine.dispose()` (стр. 28)
- `_linkeddef _linked(db: Session, expense_id: str = "expense-1") -> PiggyBankTransaction | None: return db.scalar( select(PiggyBankTransaction).where( PiggyBankTransaction.expense_id == exp` (стр. 36)
- `test_expense_create_and_updates_stay_linked_to_piggydef test_expense_create_and_updates_stay_linked_to_piggy(db: Session) -> None: expense = _expense() db.add(expense) sync_expense_piggy_transaction(db, expense) db.commit() transact` (стр. 44)
- `test_resource_group_out_deletes_and_back_in_recreates_linkdef test_resource_group_out_deletes_and_back_in_recreates_link(db: Session) -> None: expense = _expense() db.add(expense) sync_expense_piggy_transaction(db, expense) db.commit() ex` (стр. 72)
- `test_expense_and_piggy_changes_roll_back_atomicallydef test_expense_and_piggy_changes_roll_back_atomically(db: Session) -> None: expense = _expense() db.add(expense) sync_expense_piggy_transaction(db, expense) db.rollback() assert ` (стр. 89)
- `test_ambiguous_legacy_backfill_remains_unlinkeddef test_ambiguous_legacy_backfill_remains_unlinked(db: Session) -> None: db.add_all([_expense(id="e-1"), _expense(id="e-2")]) db.add( PiggyBankTransaction( id="legacy-1", amount=D` (стр. 99)
- `test_owner_and_worker_salary_base_use_identical_period_calculationdef test_owner_and_worker_salary_base_use_identical_period_calculation() -> None: owner_value = salary_base_for_period( 3100, date(2025, 1, 10), date(2025, 1, 20), period="custom" ` (стр. 137)
- `test_duplicate_attendance_same_business_day_counts_oncedef test_duplicate_attendance_same_business_day_counts_once() -> None: from app.main import _compute_shift_attendance inspections = [ {"createdAt": "2025-01-10T08:00:00Z", "masters` (стр. 147)

### backend/tests/test_finance_migration.py (28 строк)

Классы и функции (4):

- `migration_enginedef migration_engine(): engine = create_engine("sqlite:///:memory:") try: yield engine finally: engine.dispose()` (стр. 7)
- `test_finance_migration_preflight_is_non_destructivedef test_finance_migration_preflight_is_non_destructive(migration_engine) -> None: report = preflight(migration_engine) assert any("expense_id" in line for line in report)` (стр. 15)
- `test_finance_migration_refuses_live_sqlite_applydef test_finance_migration_refuses_live_sqlite_apply(migration_engine) -> None: with pytest.raises(RuntimeError, match="Refusing live SQLite migration"):` (стр. 20)
- `test_finance_migration_dry_run_is_repeatabledef test_finance_migration_dry_run_is_repeatable(migration_engine) -> None: assert upgrade(dry_run=True, engine=migration_engine) == upgrade( dry_run=True, engine=migration_engine ` (стр. 25)

### backend/tests/test_fractional_money.py (134 строк)

Классы и функции (11):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 20)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 32)
- `class FractionalMoneyTests(unittest.TestCase):` (стр. 36)
- `FractionalMoneyTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 40)
- `FractionalMoneyTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 62)
- `FractionalMoneyTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 68)
- `FractionalMoneyTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 77)
- `FractionalMoneyTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 86)
- `FractionalMoneyTests.test_fractional_bonus_rejected_with_422def test_fractional_bonus_rejected_with_422(self) -> None: created = self.client.post( "/api/payroll/entries", headers={"Authorization": self.owner_token}, json={"workerId": "w1", ` (стр. 99)
- `FractionalMoneyTests.test_whole_bonus_flows_through_salary_detaildef test_whole_bonus_flows_through_salary_detail(self) -> None: created = self.client.post( "/api/payroll/entries", headers={"Authorization": self.owner_token}, json={"workerId": "` (стр. 107)
- `FractionalMoneyTests.test_fractional_payout_rejected_with_422def test_fractional_payout_rejected_with_422(self) -> None: created = self.client.post( "/api/payroll/entries", headers={"Authorization": self.owner_token}, json={"workerId": "w1",` (стр. 124)

### backend/tests/test_google_calendar.py (557 строк)

Классы и функции (48):

- `settingsdef settings(monkeypatch): monkeypatch.setenv("APP_ENV", "test") monkeypatch.setenv("APP_SECRET", "a" * 32) monkeypatch.setenv("ALLOW_DEMO_SEED_DATA", "false") monkeypatch.setenv("` (стр. 12)
- `class _Row: def __init__(self, key, value):` (стр. 24)
- `_Row.__init__def __init__(self, key, value): self.key = key self.value = value` (стр. 25)
- `class _FakeDb: """Минимальный fake сессии: хранит AppSetting-подобные строки в dict.""" def __init__(self):` (стр. 30)
- `_FakeDb.__init__def __init__(self): self.rows = {}` (стр. 33)
- `_FakeDb.getdef get(self, model, key): return self.rows.get(key)` (стр. 36)
- `_FakeDb.adddef add(self, row): self.rows[row.key] = row` (стр. 39)
- `_FakeDb.deletedef delete(self, row): self.rows.pop(row.key, None)` (стр. 42)
- `_FakeDb.flushdef flush(self): pass` (стр. 45)
- `class _FakeAppSetting: def __init__(self, key, value):` (стр. 49)
- `_FakeAppSetting.__init__def __init__(self, key, value): self.key = key self.value = value` (стр. 50)
- `fake_dbdef fake_db(): return _FakeDb()` (стр. 56)
- `patch_appsettingdef patch_appsetting(monkeypatch): # Подменяем модель AppSetting в модуле google_calendar на fake. # Устойчиво к перезагрузке модулей из других тест-файлов: патчим # атрибут МОДУЛЯ` (стр. 61)
- `test_is_configured_requires_both_credentialsdef test_is_configured_requires_both_credentials(settings): assert gc.is_configured(settings) is True settings2 = SimpleNamespace( google_calendar_client_id=None, google_calendar_c` (стр. 69)
- `test_save_load_clear_tokensdef test_save_load_clear_tokens(fake_db): tokens = {"token": "t", "refresh_token": "r"} gc.save_tokens(fake_db, tokens) assert gc.load_tokens(fake_db) == tokens gc.clear_tokens(fak` (стр. 77)
- `test_load_tokens_ignores_non_dictdef test_load_tokens_ignores_non_dict(fake_db): fake_db.rows[gc.GOOGLE_CALENDAR_TOKENS_KEY] = _Row(gc.GOOGLE_CALENDAR_TOKENS_KEY, "not-a-dict") assert gc.load_tokens(fake_db) == {}` (стр. 85)
- `test_credentials_save_load_cleardef test_credentials_save_load_clear(fake_db): creds = { "client_id": "id.apps.googleusercontent.com", "client_secret": "secret", "redirect_uri": "https://example.com/callback", } ` (стр. 90)
- `test_load_credentials_ignores_non_dictdef test_load_credentials_ignores_non_dict(fake_db): fake_db.rows[gc.GOOGLE_CALENDAR_CREDENTIALS_KEY] = _Row( gc.GOOGLE_CALENDAR_CREDENTIALS_KEY, "not-a-dict" ) assert gc.load_cred` (стр. 102)
- `test_is_configured_with_db_credentialsdef test_is_configured_with_db_credentials(fake_db): settings2 = SimpleNamespace( google_calendar_client_id=None, google_calendar_client_secret=None ) assert gc.is_configured(setti` (стр. 109)
- `test_build_auth_url_uses_db_credentialsdef test_build_auth_url_uses_db_credentials(fake_db, settings): gc.save_credentials( fake_db, { "client_id": "db-client.apps.googleusercontent.com", "client_secret": "db-secret", "` (стр. 122)
- `test_exchange_code_uses_db_credentialsdef test_exchange_code_uses_db_credentials(fake_db, settings): gc.save_credentials( fake_db, { "client_id": "db-client.apps.googleusercontent.com", "client_secret": "db-secret", "r` (стр. 139)
- `test_booking_event_body_uses_timezone_and_durationdef test_booking_event_body_uses_timezone_and_duration(settings): booking = SimpleNamespace( id="b1", date="13.08.2026", time="10:30", duration=45, client_name="Иван", client_phone` (стр. 159)
- `test_booking_event_body_marks_google_source_labeldef test_booking_event_body_marks_google_source_label(settings): booking = SimpleNamespace( id="b2", date="13.08.2026", time="10:30", duration=30, client_name="", client_phone="", ` (стр. 186)
- `test_sync_noop_when_unconfigureddef test_sync_noop_when_unconfigured(fake_db): settings2 = SimpleNamespace( google_calendar_client_id=None, google_calendar_client_secret=None ) booking = SimpleNamespace(id="b1", ` (стр. 205)
- `test_sync_noop_without_tokensdef test_sync_noop_without_tokens(fake_db, settings): booking = SimpleNamespace(id="b1", status="scheduled", google_event_id=None) event_id, ok = gc.sync_booking_to_calendar(fake_d` (стр. 215)
- `test_sync_insert_saves_event_iddef test_sync_insert_saves_event_id(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) booking = SimpleNamespace( id="b1", status="scheduled", google` (стр. 222)
- `test_sync_patch_existing_eventdef test_sync_patch_existing_event(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) booking = SimpleNamespace( id="b1", status="scheduled", google_` (стр. 250)
- `test_sync_delete_removes_eventdef test_sync_delete_removes_event(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) booking = SimpleNamespace( id="b1", status="cancelled", google_` (стр. 275)
- `test_sync_cancelled_without_event_is_noopdef test_sync_cancelled_without_event_is_noop(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) booking = SimpleNamespace( id="b1", status="cancelle` (стр. 288)
- `test_sync_errors_are_caughtdef test_sync_errors_are_caught(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) booking = SimpleNamespace( id="b1", status="scheduled", google_eve` (стр. 300)
- `test_build_auth_url_returns_consent_urldef test_build_auth_url_returns_consent_url(settings): url = gc.build_auth_url(settings, "test-state-123") assert url.startswith("https://accounts.google.com/o/oauth2/auth") assert` (стр. 323)
- `test_exchange_code_returns_tokensdef test_exchange_code_returns_tokens(settings): resp_mock = MagicMock() resp_mock.status_code = 200 resp_mock.json.return_value = {"token": "t", "refresh_token": "r"} with patch.o` (стр. 330)
- `_connect_second_persondef _connect_second_person(fake_db): """Подключить второго человека к уже подключённому владельцу.""" gc.save_tokens(fake_db, {"token": "t1", "refresh_token": "r1"}) gc.upsert_conn` (стр. 348)
- `_booking_for_syncdef _booking_for_sync(**overrides): base = { "id": "b1", "status": "scheduled", "google_event_id": None, "date": "13.08.2026", "time": "10:00", "duration": 30, "client_name": "Иван` (стр. 364)
- `test_connections_store_roundtripdef test_connections_store_roundtrip(fake_db): _connect_second_person(fake_db) conns = gc.list_connections(fake_db) assert [c["id"] for c in conns] == ["owner", "gc-anna"] assert c` (стр. 384)
- `test_legacy_tokens_migrate_into_first_connectiondef test_legacy_tokens_migrate_into_first_connection(fake_db): # Старое хранилище: токены лежат отдельным ключом. fake_db.rows[gc.GOOGLE_CALENDAR_TOKENS_KEY] = _Row( gc.GOOGLE_CALE` (стр. 400)
- `test_sync_fans_out_to_all_calendarsdef test_sync_fans_out_to_all_calendars(fake_db, settings): _connect_second_person(fake_db) booking = _booking_for_sync() responses = [{"id": "evt-owner"}, {"id": "evt-anna"}] with` (стр. 415)
- `test_sync_patch_uses_legacy_event_id_for_first_calendardef test_sync_patch_uses_legacy_event_id_for_first_calendar(fake_db, settings): gc.save_tokens(fake_db, {"token": "t", "refresh_token": "r"}) gc.upsert_connection( fake_db, { "id":` (стр. 434)
- `_FakeAppSetting.fake_requestdef fake_request(db, settings_, method, path, **kwargs): if method == "POST": return {"id": "evt-anna-new"} return {}` (стр. 450)
- `test_delete_removes_events_from_all_calendarsdef test_delete_removes_events_from_all_calendars(fake_db, settings): _connect_second_person(fake_db) booking = SimpleNamespace( id="b1", status="cancelled", google_event_id="evt-o` (стр. 465)
- `test_one_broken_calendar_does_not_block_othersdef test_one_broken_calendar_does_not_block_others(fake_db, settings): _connect_second_person(fake_db) booking = _booking_for_sync() def flaky_request(db, settings_, method, path, ` (стр. 487)
- `_FakeAppSetting.flaky_requestdef flaky_request(db, settings_, method, path, **kwargs): if kwargs["conn"]["id"] == "owner": raise RuntimeError("network down") return {"id": "evt-anna"}` (стр. 491)
- `test_pull_aggregates_from_all_calendarsdef test_pull_aggregates_from_all_calendars(fake_db, settings): _connect_second_person(fake_db) def fake_request(db, settings_, method, path, *, params=None, body=None, conn=None, ` (стр. 504)
- `_FakeAppSetting.fake_requestdef fake_request(db, settings_, method, path, *, params=None, body=None, conn=None, _retried=False): assert method == "GET" if conn["id"] == "owner": return {"items": [{"id": "e1"}` (стр. 507)
- `_FakeAppSetting.apply_eventdef apply_event(db, settings_, item, result): result["created"] += 1` (стр. 513)
- `test_pull_skipped_without_connectionsdef test_pull_skipped_without_connections(fake_db, settings): gc.save_tokens(fake_db, {"token": "t"}) # нет refresh_token -> не «рабочее» result = gc.pull_calendar_changes(fake_db,` (стр. 528)
- `test_invites_create_consume_cleardef test_invites_create_consume_clear(fake_db): gc.create_invite(fake_db, "Анна", "state-1") gc.create_invite(fake_db, "Пётр", "state-2") invite = gc.consume_invite(fake_db, "state` (стр. 534)
- `test_extract_account_email_from_id_tokendef test_extract_account_email_from_id_token(): import base64 import json as json_mod payload = base64.urlsafe_b64encode( json_mod.dumps({"email": "anna@example.com", "sub": "123"}` (стр. 547)

### backend/tests/test_google_calendar_api.py (672 строк)

Классы и функции (27):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 17)
- `class GoogleCalendarApiTests(unittest.TestCase):` (стр. 23)
- `GoogleCalendarApiTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_gc_api_{os.urandom(4).` (стр. 24)
- `GoogleCalendarApiTests.tearDowndef tearDown(self) -> None: # Закрываем соединения ДВИЖКА, который реально использовал app (до # reset_app_modules — иначе импорт вернёт новый движок без соединений, # а старый дер` (стр. 60)
- `GoogleCalendarApiTests.login_ownerdef login_owner(self) -> str: """Аутентификация владельца: возвращаем подписанный initData. В демо-сиде владелец не привязан к Telegram, поэтому предварительно проставляем telegram` (стр. 87)
- `GoogleCalendarApiTests.auth_headersdef auth_headers(self, init_data: str) -> dict[str, str]: return {"Authorization": init_data}` (стр. 129)
- `GoogleCalendarApiTests.telegram_bot_tokendef telegram_bot_token(self) -> str: return os.environ["TELEGRAM_BOT_TOKEN"]` (стр. 132)
- `GoogleCalendarApiTests.test_auth_url_requires_ownerdef test_auth_url_requires_owner(self) -> None: response = self.client.get("/api/owner/integrations/google/auth-url") self.assertEqual(response.status_code, 401)` (стр. 135)
- `GoogleCalendarApiTests.test_auth_url_returns_consent_linkdef test_auth_url_returns_consent_link(self) -> None: token = self.login_owner() with patch("app.main.build_auth_url", return_value="https://accounts.google.com/consent?state=abc")` (стр. 139)
- `GoogleCalendarApiTests.test_status_reports_env_source_when_configureddef test_status_reports_env_source_when_configured(self) -> None: token = self.login_owner() response = self.client.get( "/api/owner/integrations/google/status", headers=self.auth_` (стр. 150)
- `GoogleCalendarApiTests.test_put_credentials_saves_and_auth_url_uses_db_credsdef test_put_credentials_saves_and_auth_url_uses_db_creds(self) -> None: token = self.login_owner() response = self.client.put( "/api/owner/integrations/google/credentials", header` (стр. 162)
- `GoogleCalendarApiTests.test_delete_credentials_restores_env_sourcedef test_delete_credentials_restores_env_source(self) -> None: token = self.login_owner() self.client.put( "/api/owner/integrations/google/credentials", headers=self.auth_headers(t` (стр. 197)
- `GoogleCalendarApiTests.test_credentials_endpoints_require_ownerdef test_credentials_endpoints_require_owner(self) -> None: response = self.client.get("/api/owner/integrations/google/status") self.assertEqual(response.status_code, 401) response` (стр. 216)
- `GoogleCalendarApiTests.test_put_credentials_rejects_emptydef test_put_credentials_rejects_empty(self) -> None: token = self.login_owner() response = self.client.put( "/api/owner/integrations/google/credentials", headers=self.auth_headers` (стр. 227)
- `GoogleCalendarApiTests.test_callback_exchanges_code_and_enables_integrationdef test_callback_exchanges_code_and_enables_integration(self) -> None: token = self.login_owner() # Получаем state из AppSetting после запроса auth-url with patch("app.main.build_` (стр. 237)
- `GoogleCalendarApiTests.test_callback_rejects_wrong_statedef test_callback_rejects_wrong_state(self) -> None: response = self.client.get( "/api/owner/integrations/google/callback", params={"code": "auth-code", "state": "wrong-state"}, he` (стр. 284)
- `GoogleCalendarApiTests.test_callback_returns_html_page_for_browserdef test_callback_returns_html_page_for_browser(self) -> None: """Браузер (Accept: text/html) после OAuth видит понятную страницу, а не JSON.""" token = self.login_owner() with pat` (стр. 293)
- `GoogleCalendarApiTests.test_disconnect_clears_tokens_and_flagdef test_disconnect_clears_tokens_and_flag(self) -> None: token = self.login_owner() with patch("app.main.exchange_code", return_value={"token": "t", "refresh_token": "r"}):` (стр. 332)
- `GoogleCalendarApiTests.test_invite_flow_connects_second_persondef test_invite_flow_connects_second_person(self) -> None: """Владелец создаёт ссылку-приглашение, человек подключает свой календарь.""" token = self.login_owner() # Сначала владел` (стр. 369)
- `GoogleCalendarApiTests.test_delete_single_connection_keeps_othersdef test_delete_single_connection_keeps_others(self) -> None: """Удаление одного подключения не отключает остальные календари.""" token = self.login_owner() def connect_via(label: ` (стр. 443)
- `GoogleCalendarApiTests.connect_viadef connect_via(label: str) -> None: if label == "Владелец": with patch("app.main.build_auth_url", return_value="https://accounts.google.com/consent"):` (стр. 447)
- `GoogleCalendarApiTests.test_create_booking_calls_google_syncdef test_create_booking_calls_google_sync(self) -> None: # T4: прямой вызов заменён outbox'ом — создание кладёт задание, # доставка идёт итерацией воркера (тот же sync_booking_to_c` (стр. 517)
- `GoogleCalendarApiTests.test_sync_endpoint_requires_ownerdef test_sync_endpoint_requires_owner(self) -> None: response = self.client.post("/api/owner/integrations/google/sync") self.assertEqual(response.status_code, 401)` (стр. 575)
- `GoogleCalendarApiTests.test_sync_endpoint_returns_pull_statsdef test_sync_endpoint_returns_pull_stats(self) -> None: token = self.login_owner() from app.database import SessionLocal from app.models import AppSetting # Подключаем интеграцию ` (стр. 579)
- `GoogleCalendarApiTests.test_create_booking_sets_source_for_client_roledef test_create_booking_sets_source_for_client_role(self) -> None: token = self.login_owner() response = self.client.post( "/api/bookings", headers=self.auth_headers(token), json={` (стр. 611)
- `GoogleCalendarApiTests.test_exchange_code_normalizes_google_responsedef test_exchange_code_normalizes_google_response(self) -> None: """exchange_code возвращает ключ "token" (access_token из ответа Google).""" from unittest.mock import MagicMock fr` (стр. 635)
- `GoogleCalendarApiTests.test_load_tokens_normalizes_legacy_access_token_keydef test_load_tokens_normalizes_legacy_access_token_key(self) -> None: """Токены, сохранённые старым кодом (ключ access_token), читаются как token.""" from app.database import Sess` (стр. 658)

### backend/tests/test_google_calendar_pull.py (1312 строк)

Классы и функции (40):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 15)
- `_eventdef _event( event_id: str, *, start: str = "2026-08-13T10:30:00+03:00", end: str = "2026-08-13T11:15:00+03:00", summary: str = "Мойка", description: str | None = "Клиент: Иван\nТел` (стр. 21)
- `class GoogleCalendarPullTests(unittest.TestCase):` (стр. 47)
- `GoogleCalendarPullTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_gc_pull_{os.urandom(4)` (стр. 48)
- `GoogleCalendarPullTests.tearDowndef tearDown(self) -> None: from app.database import engine engine.dispose() self.client_manager.__exit__(None, None, None) self._sync_thread_patch.stop() self._outbox_thread_patch` (стр. 86)
- `GoogleCalendarPullTests.sessiondef session(self): from app.database import SessionLocal return SessionLocal()` (стр. 110)
- `GoogleCalendarPullTests._save_tokensdef _save_tokens(self) -> None: from app.google_calendar import save_tokens with self.session() as db: save_tokens(db, {"token": "t", "refresh_token": "r"}) db.commit()` (стр. 115)
- `GoogleCalendarPullTests._patch_calendar_requestdef _patch_calendar_request(self, pages: list) -> patch: """Подменить _calendar_request: каждый вызов возвращает следующую страницу. Элемент может быть dict (страница) или исключен` (стр. 122)
- `GoogleCalendarPullTests.fake_calendar_requestdef fake_calendar_request( db, settings, method, path, *, params=None, body=None, _retried=False, conn=None` (стр. 131)
- `GoogleCalendarPullTests._stored_sync_tokendef _stored_sync_token(self, db) -> str | None: """syncToken из первого (владельческого) подключения.""" from app.google_calendar import get_connection conn = get_connection(db, "o` (стр. 141)
- `GoogleCalendarPullTests.test_pull_skipped_without_tokensdef test_pull_skipped_without_tokens(self) -> None: from app.google_calendar import pull_calendar_changes with self.session() as db: result = pull_calendar_changes(db, self.setting` (стр. 148)
- `GoogleCalendarPullTests.test_pull_creates_booking_and_client_from_new_eventdef test_pull_creates_booking_and_client_from_new_event(self) -> None: from app.google_calendar import pull_calendar_changes self._save_tokens() pages = [ { "items": [ _event( "g-n` (стр. 157)
- `GoogleCalendarPullTests.test_pull_updates_booking_time_by_crm_booking_iddef test_pull_updates_booking_time_by_crm_booking_id(self) -> None: from app.google_calendar import pull_calendar_changes from app.models import Booking, Client with self.session()` (стр. 203)
- `GoogleCalendarPullTests.test_pull_cancels_booking_when_event_deleteddef test_pull_cancels_booking_when_event_deleted(self) -> None: from app.google_calendar import pull_calendar_changes from app.models import Booking, Client with self.session() as ` (стр. 259)
- `GoogleCalendarPullTests.test_pull_updates_existing_booking_without_crm_linkdef test_pull_updates_existing_booking_without_crm_link(self) -> None: """События, созданные старым кодом (без extendedProperties), обновляются по google_event_id и не дублируются.` (стр. 300)
- `GoogleCalendarPullTests.test_pull_passes_sync_token_on_next_rundef test_pull_passes_sync_token_on_next_run(self) -> None: from app.google_calendar import pull_calendar_changes self._save_tokens() pages = [{"items": [], "nextSyncToken": "tok-1"` (стр. 346)
- `GoogleCalendarPullTests.fake_seconddef fake_second(db, settings, method, path, *, params=None, body=None, _retried=False, conn=None): captured.append(dict(params or {})) return {"items": [], "nextSyncToken": "tok-2"` (стр. 359)
- `GoogleCalendarPullTests.test_pull_full_rescan_when_sync_token_expireddef test_pull_full_rescan_when_sync_token_expired(self) -> None: from app.google_calendar import _GoogleApiError, pull_calendar_changes self._save_tokens() captured: list[dict] = [` (стр. 373)
- `GoogleCalendarPullTests.fake_rescandef fake_rescan(db, settings, method, path, *, params=None, body=None, _retried=False, conn=None): captured.append(dict(params or {})) next_item = pages.pop(0) if isinstance(next_i` (стр. 383)
- `GoogleCalendarPullTests.test_pull_skips_foreign_event_with_wrong_crm_linkdef test_pull_skips_foreign_event_with_wrong_crm_link(self) -> None: """Событие с чужим crmBookingId (подделанным или от другой записи) не должно перезаписывать чужую запись.""" fr` (стр. 404)
- `GoogleCalendarPullTests.test_pull_reports_auth_failed_with_google_detailsdef test_pull_reports_auth_failed_with_google_details(self) -> None: """401/403 после попытки обновления токена -> error="auth_failed"; детали из ответа Google пробрасываются в err` (стр. 457)
- `GoogleCalendarPullTests.test_pull_reports_auth_failed_with_raw_detailsdef test_pull_reports_auth_failed_with_raw_details(self) -> None: """Прочие 401/403 (не accessNotConfigured) отдают исходный текст Google.""" from app.google_calendar import _Googl` (стр. 484)
- `GoogleCalendarPullTests.test_pull_parses_scrambled_descriptiondef test_pull_parses_scrambled_description(self) -> None: """Свободный текст события: имя, телефон, авто, госномер, услуга в любом порядке.""" from app.google_calendar import pull_` (стр. 500)
- `GoogleCalendarPullTests.test_pull_parses_latin_brand_and_short_platedef test_pull_parses_latin_brand_and_short_plate(self) -> None: """Латиница марки, телефон «+7 (…)», госномер на 777.""" from app.google_calendar import pull_calendar_changes from ` (стр. 550)
- `GoogleCalendarPullTests.test_pull_keeps_strict_format_prioritydef test_pull_keeps_strict_format_priority(self) -> None: """«Ключ: значение» имеет приоритет над свободным распознаванием.""" from app.google_calendar import pull_calendar_changes` (стр. 587)
- `GoogleCalendarPullTests.test_sync_creates_event_for_admin_review_bookingdef test_sync_creates_event_for_admin_review_booking(self) -> None: """Заявка клиента (admin_review) сразу синхронизируется в календарь.""" from unittest.mock import patch as _patc` (стр. 627)
- `GoogleCalendarPullTests.test_sync_skips_deleted_statusdef test_sync_skips_deleted_status(self) -> None: """Отменённая запись не создаёт событие в календаре.""" from unittest.mock import patch as _patch from app.google_calendar import ` (стр. 668)
- `GoogleCalendarPullTests.test_pull_parses_free_form_bookingdef test_pull_parses_free_form_booking(self) -> None: """«миша ремонт скола мерседес 79872136194» разкладывается по полям.""" from app.google_calendar import pull_calendar_changes ` (стр. 707)
- `GoogleCalendarPullTests.test_pull_falls_back_to_free_text_slice_for_servicedef test_pull_falls_back_to_free_text_slice_for_service(self) -> None: """Без совпадения в каталоге услугой становится остаток текста.""" from app.google_calendar import pull_calen` (стр. 756)
- `GoogleCalendarPullTests.test_pull_does_not_duplicate_existing_bookingdef test_pull_does_not_duplicate_existing_booking(self) -> None: """Запись из бота и то же событие из Google не дают дубля.""" from app.google_calendar import pull_calendar_changes` (стр. 792)
- `GoogleCalendarPullTests.test_pull_links_booking_to_existing_clientdef test_pull_links_booking_to_existing_client(self) -> None: """Запись из Google падает в карточку уже известного клиента.""" from app.google_calendar import pull_calendar_changes` (стр. 842)
- `GoogleCalendarPullTests.test_pull_parses_rare_name_before_phonedef test_pull_parses_rare_name_before_phone(self) -> None: """Имя, которого нет в словаре, определяется по соседству с телефоном. «Гарик» не входит в _COMMON_NAMES — эвристика «ряд` (стр. 882)
- `GoogleCalendarPullTests.test_pull_parses_rare_name_after_phonedef test_pull_parses_rare_name_after_phone(self) -> None: """Имя после телефона в конце текста тоже определяется.""" from app.google_calendar import pull_calendar_changes from app.` (стр. 923)
- `GoogleCalendarPullTests.test_pull_does_not_steal_service_word_as_namedef test_pull_does_not_steal_service_word_as_name(self) -> None: """Служебное слово рядом с телефоном не выдаётся за имя клиента.""" from app.google_calendar import pull_calendar_c` (стр. 959)
- `GoogleCalendarPullTests.test_pull_transfers_google_edits_to_bookingdef test_pull_transfers_google_edits_to_booking(self) -> None: """Правки в Google (заголовок, клиент, бокс, комментарий) переносятся в CRM. Владелец отредактировал событие в Google` (стр. 997)
- `GoogleCalendarPullTests.test_pull_does_not_overwrite_newer_crm_editdef test_pull_does_not_overwrite_newer_crm_edit(self) -> None: """Событие не правилось после последней записи в Google — правки CRM не затираются. Если запись недавно правилась в C` (стр. 1072)
- `GoogleCalendarPullTests.test_pull_transfers_free_text_car_plate_to_existing_bookingdef test_pull_transfers_free_text_car_plate_to_existing_booking(self) -> None: """Свободный текст «бмв х5 у888уу716» в событии доходит до полей Авто/Номер. Существующая запись прав` (стр. 1138)
- `GoogleCalendarPullTests.test_pull_does_not_use_plate_letters_as_namedef test_pull_does_not_use_plate_letters_as_name(self) -> None: """Буквы госномера «у888уу716» не становятся именем клиента «Уу».""" from app.google_calendar import pull_calendar_c` (стр. 1208)
- `GoogleCalendarPullTests.test_pull_parses_foreign_platedef test_pull_parses_foreign_plate(self) -> None: """Иностранный госномер (M123AB) распознаётся и нормализуется.""" from app.google_calendar import pull_calendar_changes from app.m` (стр. 1243)
- `GoogleCalendarPullTests.test_pull_parses_new_chinese_branddef test_pull_parses_new_chinese_brand(self) -> None: """Новые марки из расширенного словаря (хавал, танк) распознаются.""" from app.google_calendar import pull_calendar_changes fr` (стр. 1277)

### backend/tests/test_google_calendar_queries.py (114 строк)

Классы и функции (7):

- `storedef store(monkeypatch, tmp_path): reset_app_modules() monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite://` (стр. 13)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 27)
- `_bookingdef _booking(models, key, year): return models.Booking( id=key, client_id="client", client_name="Иван", client_phone="", service="Мойка", service_id="", date="01.01.2030", time="09` (стр. 41)
- `_eventdef _event(key): return { "id": key, "summary": "Полировка стекла", "start": {"dateTime": "2030-01-02T10:00:00Z"}, }` (стр. 51)
- `test_catalog_and_secondary_ids_loaded_once_and_refreshed_per_pagedef test_catalog_and_secondary_ids_loaded_once_and_refreshed_per_page(store): db, gc, settings, models, queries = store service = models.Service( id="s", name="Полировка стекла (от` (стр. 58)
- `fetchdef fetch(*args, params, **kwargs): if "pageToken" not in params: return { "items": [_event("shared"), _event("shared"), _event("new"), _event("new")], "nextPageToken": "second", }` (стр. 67)
- `test_primary_events_skip_unneeded_queries_for_cancel_and_stale_updatedef test_primary_events_skip_unneeded_queries_for_cancel_and_stale_update(store): db, gc, settings, models, queries = store first, second = _booking(models, "first", 2024), _bookin` (стр. 96)

### backend/tests/test_html_and_headers.py (139 строк)

Классы и функции (18):

- `test_bot_db_content_is_html_escapeddef test_bot_db_content_is_html_escaped(monkeypatch) -> None: sent = {} monkeypatch.setattr(bot, "session_scope", lambda: _SessionContext({"works": [{"title": "<b>x</b>", "descript` (стр. 17)
- `class _SessionContext: def __init__(self, value) -> None: self.value = value def __enter__(self):` (стр. 29)
- `_SessionContext.__init__def __init__(self, value) -> None: self.value = value` (стр. 30)
- `_SessionContext.__enter__def __enter__(self): return _Db(self.value)` (стр. 33)
- `_SessionContext.__exit__def __exit__(self, *args): return False` (стр. 36)
- `class _Db: def __init__(self, value) -> None: self.value = value def get(self, model, key):` (стр. 40)
- `_Db.__init__def __init__(self, value) -> None: self.value = value` (стр. 41)
- `_Db.getdef get(self, model, key): return type("Row", (), {"value": self.value})()` (стр. 44)
- `requestdef request(path: str = "/api/test", scheme: str = "http") -> Request: return Request({"type": "http", "method": "GET", "path": path, "headers": [], "scheme": scheme, "server": ("t` (стр. 48)
- `test_global_security_headers_and_sensitive_no_storedef test_global_security_headers_and_sensitive_no_store() -> None: response = asyncio.run(main.add_security_headers(request(), lambda req: _response())) assert response.headers["X-` (стр. 52)
- `_responseasync def _response(): return JSONResponse({"ok": True})` (стр. 62)
- `asset_clientdef asset_client(directory) -> TestClient: return TestClient(Starlette(routes=[Mount("/", app=FrontendAssets(directory=directory))]))` (стр. 66)
- `test_frontend_asset_gzip_and_cache_validatorsdef test_frontend_asset_gzip_and_cache_validators(tmp_path) -> None: asset = tmp_path / "client-A1b2C3d4.js" source = b"export const items = [];" * 100 compressed = gzip.compress(s` (стр. 70)
- `test_frontend_assets_support_builds_without_gzipdef test_frontend_assets_support_builds_without_gzip(tmp_path) -> None: (tmp_path / "preview.css").write_text("body {}", encoding="ascii") with asset_client(tmp_path) as client: pl` (стр. 100)
- `test_upload_cache_policy_is_not_overwrittendef test_upload_cache_policy_is_not_overwritten() -> None: async def immutable():` (стр. 109)
- `_Db.immutableasync def immutable(): return JSONResponse({"ok": True}, headers={"Cache-Control": "public, max-age=31536000, immutable"})` (стр. 110)
- `test_ascii_json_response_keeps_cyrillic_ascii_onlydef test_ascii_json_response_keeps_cyrillic_ascii_only() -> None: # Регресс против кракозябр: все JSON API (включая 422) обязаны быть чистым ASCII (\uXXXX). response = main.AsciiJS` (стр. 117)
- `test_validation_error_handler_returns_ascii_jsondef test_validation_error_handler_returns_ascii_json() -> None: from fastapi.exceptions import RequestValidationError errors = [ { "loc": ("body", "name"), "msg": "String should ha` (стр. 127)

### backend/tests/test_idor_matrix.py (377 строк)

Классы и функции (24):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 29)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 41)
- `class IdorMatrixTests(unittest.TestCase):` (стр. 45)
- `IdorMatrixTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 54)
- `IdorMatrixTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 83)
- `IdorMatrixTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 93)
- `IdorMatrixTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 102)
- `IdorMatrixTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = { "admin": self.ADMIN_TG_I` (стр. 111)
- `IdorMatrixTests._ensure_accountantdef _ensure_accountant(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: existing = db.` (стр. 129)
- `IdorMatrixTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 156)
- `IdorMatrixTests.register_clientdef register_client(self, tg_id: str, phone: str, name: str) -> str: token = build_init_data(tg_id) response = self.client.post( "/api/auth/client", headers={"Authorization": token` (стр. 164)
- `IdorMatrixTests.admin_create_bookingdef admin_create_booking( self, client_id: str = "", client_name: str = "Matrix Client", client_phone: str = "+7 (999) 111-22-33", time: str = "10:00", status: str = "scheduled", w` (стр. 182)
- `IdorMatrixTests.test_client_cannot_delete_foreign_bookingdef test_client_cannot_delete_foreign_booking(self) -> None: client_a = self.register_client(self.CLIENT_A_TG, "+7 (999) 000-00-11", "Client A") self.register_client(self.CLIENT_B_` (стр. 217)
- `IdorMatrixTests.test_client_can_delete_own_bookingdef test_client_can_delete_own_booking(self) -> None: client_a = self.register_client(self.CLIENT_A_TG, "+7 (999) 000-00-11", "Client A") booking = self.admin_create_booking(client` (стр. 227)
- `IdorMatrixTests.test_worker_cannot_delete_bookingdef test_worker_cannot_delete_booking(self) -> None: booking = self.admin_create_booking(time="12:00") response = self.client.delete( f"/api/bookings/{booking['id']}", headers={"Au` (стр. 236)
- `IdorMatrixTests.test_accountant_cannot_delete_bookingdef test_accountant_cannot_delete_booking(self) -> None: # Хвост T1.2: enforce (AUTHZ_ENFORCE=true) — бухгалтер не удаляет брони. booking = self.admin_create_booking(time="13:00") ` (стр. 244)
- `IdorMatrixTests.test_stranger_worker_cannot_patch_bookingdef test_stranger_worker_cannot_patch_booking(self) -> None: booking = self.admin_create_booking( time="14:00", workers=[{"workerId": "w2", "workerName": "Олег", "percent": 30}], )` (стр. 255)
- `IdorMatrixTests.test_accountant_cannot_patch_bookingdef test_accountant_cannot_patch_booking(self) -> None: # Хвост T1.2: enforce (AUTHZ_ENFORCE=true) — бухгалтер не правит брони. booking = self.admin_create_booking(time="15:00") re` (стр. 267)
- `IdorMatrixTests.test_client_isolated_from_owner_money_splitdef test_client_isolated_from_owner_money_split(self) -> None: client_a = self.register_client(self.CLIENT_A_TG, "+7 (999) 000-00-11", "Client A") booking = self.admin_create_booki` (стр. 279)
- `IdorMatrixTests.test_worker_cannot_read_owner_salary_detaildef test_worker_cannot_read_owner_salary_detail(self) -> None: probe = self.client.get( "/api/owner/workers/w1/salary-detail", headers={"Authorization": self.ivan_token}, ) self.as` (стр. 289)
- `IdorMatrixTests.test_worker_salary_detail_is_actor_bounddef test_worker_salary_detail_is_actor_bound(self) -> None: response = self.client.get( "/api/worker/salary-detail", headers={"Authorization": self.ivan_token}, ) self.assertEqual(` (стр. 296)
- `IdorMatrixTests.test_inspection_photo_role_gatedef test_inspection_photo_role_gate(self) -> None: missing_id = f"no-such-{uuid4().hex[:8]}" anon = self.client.get(f"/api/admin/shift-inspections/{missing_id}/photo") self.assertI` (стр. 305)
- `IdorMatrixTests.test_upload_download_is_public_FINDINGdef test_upload_download_is_public_FINDING(self) -> None: # FINDING main.py:12100: serve_upload без _require_session. # URL не guessable (uuid4 hex), но границы auth нет. # После з` (стр. 322)
- `IdorMatrixTests.test_client_card_and_delete_client_role_gatedef test_client_card_and_delete_client_role_gate(self) -> None: client_a = self.register_client(self.CLIENT_A_TG, "+7 (999) 000-00-11", "Client A") worker_card = self.client.patch(` (стр. 355)

### backend/tests/test_idor_spot.py (186 строк)

Классы и функции (14):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class IdorSpotTests(unittest.TestCase):` (стр. 38)
- `IdorSpotTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 44)
- `IdorSpotTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 68)
- `IdorSpotTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 74)
- `IdorSpotTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 83)
- `IdorSpotTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = { "admin": self.ADMIN_TG_I` (стр. 92)
- `IdorSpotTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 111)
- `IdorSpotTests.create_booking_fordef create_booking_for(self, worker_id: str, worker_name: str) -> dict: response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={ "clientId"` (стр. 119)
- `IdorSpotTests.test_debug_db_requires_ownerdef test_debug_db_requires_owner(self) -> None: anonymous = self.client.get("/api/debug/db") self.assertIn(anonymous.status_code, (401, 403), anonymous.text) worker = self.client.g` (стр. 144)
- `IdorSpotTests.test_stranger_worker_cannot_patch_bookingdef test_stranger_worker_cannot_patch_booking(self) -> None: booking = self.create_booking_for("w2", "Олег") response = self.client.patch( f"/api/bookings/{booking['id']}", headers` (стр. 153)
- `IdorSpotTests.test_assigned_worker_can_patch_own_bookingdef test_assigned_worker_can_patch_own_booking(self) -> None: booking = self.create_booking_for("w1", "Иван") response = self.client.patch( f"/api/bookings/{booking['id']}", header` (стр. 162)
- `IdorSpotTests.test_client_isolated_from_staff_routesdef test_client_isolated_from_staff_routes(self) -> None: client_auth = self.client.post( "/api/auth/client", json={"name": "IDOR", "phone": "+7 (999) 000-00-01", "car": "", "plate` (стр. 171)

### backend/tests/test_income_endpoints.py (242 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 23)
- `class IncomeEndpointTests(unittest.TestCase):` (стр. 35)
- `IncomeEndpointTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 38)
- `IncomeEndpointTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 65)
- `IncomeEndpointTests._login_staffdef _login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(resp` (стр. 82)
- `IncomeEndpointTests._disable_owner_two_factordef _disable_owner_two_factor(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_` (стр. 90)
- `IncomeEndpointTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 101)
- `IncomeEndpointTests._valid_income_payloaddef _valid_income_payload(self, **overrides) -> dict: payload = { "amount": 5000, "source": "Аренда помещения", "note": "Январь 2025", "date": "15.01.2025", } payload.update(overri` (стр. 104)
- `IncomeEndpointTests.test_get_incomes_returns_200_with_empty_list_when_no_recordsdef test_get_incomes_returns_200_with_empty_list_when_no_records(self) -> None: """GET /api/owner/incomes returns 200 and an empty list when no incomes exist. Requirements: 1.6 """` (стр. 118)
- `IncomeEndpointTests.test_post_income_with_valid_data_returns_201def test_post_income_with_valid_data_returns_201(self) -> None: """POST /api/owner/incomes with valid data returns 201 and the created record. Requirements: 1.3, 1.7 """ payload = ` (стр. 132)
- `IncomeEndpointTests.test_post_income_with_amount_zero_returns_422def test_post_income_with_amount_zero_returns_422(self) -> None: """POST /api/owner/incomes with amount=0 returns 422. Requirements: 1.4 """ payload = self._valid_income_payload(am` (стр. 153)
- `IncomeEndpointTests.test_post_income_with_empty_source_returns_422def test_post_income_with_empty_source_returns_422(self) -> None: """POST /api/owner/incomes with source="" returns 422. Requirements: 1.5 """ payload = self._valid_income_payload(` (стр. 166)
- `IncomeEndpointTests.test_post_income_with_whitespace_only_source_returns_422def test_post_income_with_whitespace_only_source_returns_422(self) -> None: """POST /api/owner/incomes with source containing only spaces returns 422. Requirements: 1.5 """ payload` (стр. 179)
- `IncomeEndpointTests.test_created_income_appears_in_listdef test_created_income_appears_in_list(self) -> None: """After POST, the new income record appears in GET /api/owner/incomes. Requirements: 1.6, 1.7 """ payload = self._valid_inco` (стр. 192)
- `IncomeEndpointTests.test_post_income_with_negative_amount_returns_422def test_post_income_with_negative_amount_returns_422(self) -> None: """POST /api/owner/incomes with a negative amount returns 422. Requirements: 1.4 """ payload = self._valid_inco` (стр. 214)
- `IncomeEndpointTests.test_post_income_with_amount_exceeding_max_returns_422def test_post_income_with_amount_exceeding_max_returns_422(self) -> None: """POST /api/owner/incomes with amount > 10_000_000 returns 422. Requirements: 1.4 """ payload = self._val` (стр. 227)

### backend/tests/test_lifespan_shutdown.py (117 строк)

Классы и функции (8):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 19)
- `class LifespanShutdownTests(unittest.TestCase):` (стр. 31)
- `LifespanShutdownTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 32)
- `LifespanShutdownTests.tearDowndef tearDown(self) -> None: try: from app.database import engine except ModuleNotFoundError: pass else: engine.dispose() reset_app_modules() if self.db_path.exists():` (стр. 55)
- `LifespanShutdownTests.test_lifespan_shutdown_sets_stop_flagsdef test_lifespan_shutdown_sets_stop_flags(self) -> None: import app.main as main with TestClient(main.app):` (стр. 70)
- `LifespanShutdownTests.test_stop_outbox_worker_noop_when_not_runningdef test_stop_outbox_worker_noop_when_not_running(self) -> None: from app.outbox import outbox_thread, stop_outbox_worker self.assertIsNone(outbox_thread) stop_outbox_worker() # не` (стр. 79)
- `LifespanShutdownTests.test_outbox_worker_honours_stop_eventdef test_outbox_worker_honours_stop_event(self) -> None: import threading as threading_mod from app.outbox import run_outbox_worker stop = threading_mod.Event() stop.set() worker =` (стр. 85)
- `LifespanShutdownTests.test_google_loop_honours_stop_eventdef test_google_loop_honours_stop_event(self) -> None: import threading as threading_mod from app.main import _google_sync_loop stop = threading_mod.Event() stop.set() before = set` (стр. 99)

### backend/tests/test_migrations_runner.py (334 строк)

Классы и функции (25):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 24)
- `make_enginedef make_engine(path: Path): from sqlalchemy import create_engine return create_engine( f"sqlite:///{path.as_posix()}", connect_args={"check_same_thread": False}, )` (стр. 36)
- `class RunnerUnitTests(unittest.TestCase):` (стр. 45)
- `RunnerUnitTests.setUpdef setUp(self) -> None: self.tmp = Path(tempfile.mkdtemp(prefix="mgr_")) self.db_path = self.tmp / f"m_{uuid4().hex}.sqlite3" self.lock_dir = self.tmp / "locks" from app.runtime_m` (стр. 46)
- `RunnerUnitTests.tearDowndef tearDown(self) -> None: reset_app_modules() for child in sorted(self.tmp.rglob("*"), reverse=True):` (стр. 54)
- `RunnerUnitTests.test_baseline_applies_once_then_skipsdef test_baseline_applies_once_then_skips(self) -> None: from app.runtime_migrations import get_applied_versions, run_startup_migrations engine = make_engine(self.db_path) calls: l` (стр. 69)
- `RunnerUnitTests.test_error_propagates_and_version_not_recordeddef test_error_propagates_and_version_not_recorded(self) -> None: from app.runtime_migrations import get_applied_versions, run_startup_migrations engine = make_engine(self.db_path)` (стр. 87)
- `RunnerUnitTests.boomdef boom() -> None: calls.append("run") raise ValueError("simulated DDL failure")` (стр. 93)
- `RunnerUnitTests.test_concurrent_startups_serializeddef test_concurrent_startups_serialized(self) -> None: from app.runtime_migrations import run_startup_migrations engine = make_engine(self.db_path) calls: list[str] = [] errors: li` (стр. 105)
- `RunnerUnitTests.slowdef slow() -> None: time.sleep(2) calls.append("run")` (стр. 112)
- `RunnerUnitTests.targetdef target() -> None: try: run_startup_migrations(slow, engine=engine, lock_dir=self.lock_dir) except BaseException as exc: # noqa: BLE001 errors.append(exc)` (стр. 116)
- `RunnerUnitTests.test_stale_lock_is_stolendef test_stale_lock_is_stolen(self) -> None: from app.runtime_migrations import LOCK_FILENAME, migration_lock self.lock_dir.mkdir(parents=True, exist_ok=True) stale = self.lock_dir` (стр. 132)
- `RunnerUnitTests.test_lock_timeout_is_louddef test_lock_timeout_is_loud(self) -> None: from app.runtime_migrations import migration_lock with migration_lock(self.lock_dir, timeout_s=10):` (стр. 144)
- `RunnerUnitTests.test_plan_is_read_only_preflightdef test_plan_is_read_only_preflight(self) -> None: from app.runtime_migrations import get_applied_versions, plan engine = make_engine(self.db_path) pre = plan(engine) self.assertE` (стр. 152)
- `RunnerUnitTests.test_plan_creates_no_tablesdef test_plan_creates_no_tables(self) -> None: # Оговорка T2.1 №1 закрыта: plan() строго read-only, DDL-побочек нет. from sqlalchemy import inspect as sa_inspect from sqlalchemy im` (стр. 163)
- `RunnerUnitTests.test_lock_dir_failure_is_fail_closeddef test_lock_dir_failure_is_fail_closed(self) -> None: # Оговорка T2.1 №4 закрыта кодом: перехватывается только TimeoutError, # недоступная lock-директория роняет старт громко (fa` (стр. 181)
- `RunnerUnitTests.test_downgrade_refuses_with_restore_pointerdef test_downgrade_refuses_with_restore_pointer(self) -> None: from app.runtime_migrations import downgrade with self.assertRaises(RuntimeError) as ctx: downgrade(self.baseline) se` (стр. 200)
- `class ConfigGateTests(unittest.TestCase):` (стр. 208)
- `ConfigGateTests.test_strong_env_rejects_demo_seed_flagdef test_strong_env_rejects_demo_seed_flag(self) -> None: from app.config import get_settings saved = { key: os.environ.get(key) for key in ("APP_ENV", "APP_SECRET", "ALLOW_DEMO_SE` (стр. 214)
- `class SeedGateTests(unittest.TestCase):` (стр. 236)
- `SeedGateTests.test_production_seed_creates_no_demo_staffdef test_production_seed_creates_no_demo_staff(self) -> None: from sqlalchemy.orm import sessionmaker from app.models import Base, StaffUser from app.seed import seed_database from` (стр. 237)
- `class StartupIntegrationTests(unittest.TestCase):` (стр. 272)
- `StartupIntegrationTests.setUpdef setUp(self) -> None: import os from pathlib import Path as _Path data_dir = _Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_pa` (стр. 273)
- `StartupIntegrationTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 304)
- `StartupIntegrationTests.test_startup_records_baseline_versiondef test_startup_records_baseline_version(self) -> None: from app.database import SessionLocal from app.models import SchemaMigration from app.runtime_migrations import BASELINE_ID` (стр. 321)

### backend/tests/test_mojibake_repair.py (293 строк)

Классы и функции (27):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode( {"user": json.dumps({"id": in` (стр. 28)
- `as_cp1251_mojibakedef as_cp1251_mojibake(text: str) -> str: """Эмуляция типичной порчи: utf-8 байты, декодированные как cp1251.""" return text.encode("utf-8").decode("cp1251")` (стр. 35)
- `as_latin1_mojibakedef as_latin1_mojibake(text: str) -> str: return text.encode("utf-8").decode("cp1252")` (стр. 40)
- `class StrictRepairUnitTests(unittest.TestCase):` (стр. 44)
- `StrictRepairUnitTests.test_repairs_cp1251_mojibakedef test_repairs_cp1251_mojibake(self) -> None: from app.main import _repair_text_value mojibake = as_cp1251_mojibake("Выручка") self.assertNotEqual(mojibake, "Выручка") self.asser` (стр. 45)
- `StrictRepairUnitTests.test_repairs_cp1251_mojibake_with_broken_apostrophedef test_repairs_cp1251_mojibake_with_broken_apostrophe(self) -> None: from app.main import _repair_text_value # Байт 0x92 (’) при порче часто превращался в обычный апостроф mojiba` (стр. 52)
- `StrictRepairUnitTests.test_repairs_latin1_mojibakedef test_repairs_latin1_mojibake(self) -> None: from app.main import _repair_text_value mojibake = as_latin1_mojibake("Привет") self.assertNotEqual(mojibake, "Привет") self.assertE` (стр. 59)
- `StrictRepairUnitTests.test_repairs_double_mojibakedef test_repairs_double_mojibake(self) -> None: from app.main import _repair_text_value once = as_cp1251_mojibake("Выручка") twice = once.encode("utf-8").decode("cp1251") self.asse` (стр. 66)
- `class _TestClientContext: """Обёртка над TestClient с context manager семантикой.""" def __init__(self, app) -> None: fr` (стр. 75)
- `_TestClientContext.__init__def __init__(self, app) -> None: from fastapi.testclient import TestClient self._cm = TestClient(app)` (стр. 78)
- `_TestClientContext.__enter__def __enter__(self): return self._cm.__enter__()` (стр. 83)
- `_TestClientContext.__exit__def __exit__(self, *args) -> None: self._cm.__exit__(*args)` (стр. 86)
- `class MojibakeEndpointTests(unittest.TestCase):` (стр. 90)
- `MojibakeEndpointTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 95)
- `MojibakeEndpointTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 118)
- `MojibakeEndpointTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 124)
- `MojibakeEndpointTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 133)
- `MojibakeEndpointTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser mapping = { "admin": self.ADMIN_TG_ID, "ivan": self.WORKER_TG_ID, ` (стр. 142)
- `MojibakeEndpointTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 159)
- `MojibakeEndpointTests._break_one_servicedef _break_one_service(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: service = db.scalars(select(Service)).first() ` (стр. 162)
- `MojibakeEndpointTests.test_first_database_request_repairs_without_lifespandef test_first_database_request_repairs_without_lifespan(self) -> None: from unittest.mock import patch from app import main from app.database import SessionLocal from app.models i` (стр. 172)
- `MojibakeEndpointTests.test_scan_and_repair_endpointsdef test_scan_and_repair_endpoints(self) -> None: self._break_one_service() scan = self.client.get( "/api/debug/mojibake-scan", headers=self.auth_headers(self.owner_token), ) self.` (стр. 191)
- `MojibakeEndpointTests.test_repair_requires_ownerdef test_repair_requires_owner(self) -> None: for token in (self.admin_token, self.worker_token):` (стр. 246)
- `MojibakeEndpointTests.test_repairs_ruble_mojibakedef test_repairs_ruble_mojibake(self) -> None: from app.main import _repair_text_value mojibake = as_cp1251_mojibake("₽") self.assertEqual(_repair_text_value(mojibake), "₽")` (стр. 265)
- `MojibakeEndpointTests.test_correct_text_untoucheddef test_correct_text_untouched(self) -> None: from app.main import _repair_text_value samples = [ "Выручка", "Привет мир", "АТМОСФЕРА", "Клиент Иван", "Revenue 2024", "don't stop"` (стр. 271)
- `MojibakeEndpointTests.test_idempotentdef test_idempotent(self) -> None: from app.main import _repair_text_value once = _repair_text_value(as_cp1251_mojibake("Выручка завершена ₽")) self.assertEqual(_repair_text_value(` (стр. 289)

### backend/tests/test_money_e2e_chain.py (164 строк)

Классы и функции (10):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class MoneyChainE2ETests(unittest.TestCase):` (стр. 38)
- `MoneyChainE2ETests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 42)
- `MoneyChainE2ETests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 64)
- `MoneyChainE2ETests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `MoneyChainE2ETests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 79)
- `MoneyChainE2ETests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 88)
- `MoneyChainE2ETests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 102)
- `MoneyChainE2ETests.test_full_money_chain_reconciles_to_checkdef test_full_money_chain_reconciles_to_check(self) -> None: price = 10000 created = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={ "clientI` (стр. 110)

### backend/tests/test_money_fixes.py (940 строк)

Классы и функции (45):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 30)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 42)
- `class MoneyFixTestBase(unittest.TestCase):` (стр. 47)
- `MoneyFixTestBase.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_money_{uuid4().hex}.sq` (стр. 53)
- `MoneyFixTestBase.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 87)
- `MoneyFixTestBase._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: ivan = db` (стр. 100)
- `MoneyFixTestBase._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 115)
- `MoneyFixTestBase._todaydef _today() -> str: # День, когда студия открыта: сид держит воскресенье неактивным, # иначе тесты падают только по воскресеньям. candidate = datetime.now(timezone.utc) while cand` (стр. 119)
- `MoneyFixTestBase._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client from app.schemas import normalize_phone client_id = f"c-{uuid4().he` (стр. 127)
- `MoneyFixTestBase._create_completed_bookingdef _create_completed_booking( self, *, price: int, workers: list[dict], payment_settled: bool = True,` (стр. 147)
- `class PayrollAmountValidationTest(MoneyFixTestBase):` (стр. 182)
- `PayrollAmountValidationTest.test_nan_amount_rejected_with_422def test_nan_amount_rejected_with_422(self) -> None: # Starlette парсит NaN-литерал в float('nan'); pydantic должен отклонить. response = self.client.post( "/api/payroll/entries", ` (стр. 185)
- `PayrollAmountValidationTest.test_infinite_amount_rejected_with_422def test_infinite_amount_rejected_with_422(self) -> None: response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), data=json.dumps( { "wor` (стр. 196)
- `PayrollAmountValidationTest.test_negative_override_earned_rejected_with_422def test_negative_override_earned_rejected_with_422(self) -> None: booking_id = self._create_completed_booking( price=5000, workers=[{"workerId": "w1", "workerName": "Иван", "perce` (стр. 211)
- `class PiggyWithdrawLinkTest(MoneyFixTestBase):` (стр. 235)
- `PiggyWithdrawLinkTest.test_editing_withdraw_expense_updates_single_mirrordef test_editing_withdraw_expense_updates_single_mirror(self) -> None: # Снятие 1000 из копилки мойки без привязки к записи withdraw_response = self.client.post( "/api/owner/piggy-` (стр. 238)
- `PiggyWithdrawLinkTest.test_payroll_expense_never_gets_piggy_mirrordef test_payroll_expense_never_gets_piggy_mirror(self) -> None: self._create_completed_booking( price=5000, workers=[{"workerId": "w1", "workerName": "Иван", "percent": 30}], ) pay` (стр. 295)
- `class PaySalaryBalanceConsistencyTest(MoneyFixTestBase):` (стр. 328)
- `PaySalaryBalanceConsistencyTest.test_new_balance_matches_screen_after_payoutdef test_new_balance_matches_screen_after_payout(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: ivan = db.get(Staf` (стр. 331)
- `PaySalaryBalanceConsistencyTest.test_asvc_only_worker_balance_counts_additional_servicesdef test_asvc_only_worker_balance_counts_additional_services(self) -> None: booking_id = self._create_completed_booking( price=5000, workers=[{"workerId": "w2", "workerName": "Олег` (стр. 377)
- `class PaySalaryIdempotencyTest(MoneyFixTestBase):` (стр. 416)
- `PaySalaryIdempotencyTest._paydef _pay(self, request_key: str | None) -> dict: response = self.client.post( "/api/owner/workers/w1/pay-salary", headers=self._auth_headers(self.owner_token), json={ "period": "mo` (стр. 419)
- `PaySalaryIdempotencyTest.test_duplicate_request_returns_same_payoutdef test_duplicate_request_returns_same_payout(self) -> None: first = self._pay("req-key-123") second = self._pay("req-key-123") self.assertEqual(first["payoutId"], second["payoutI` (стр. 434)
- `PaySalaryIdempotencyTest.test_different_keys_create_separate_payoutsdef test_different_keys_create_separate_payouts(self) -> None: first = self._pay("req-key-a") second = self._pay("req-key-b") self.assertNotEqual(first["payoutId"], second["payoutI` (стр. 456)
- `class PayoutViaEntriesCreatesExpenseTest(MoneyFixTestBase):` (стр. 474)
- `PayoutViaEntriesCreatesExpenseTest.test_payout_entry_creates_expensedef test_payout_entry_creates_expense(self) -> None: response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), json={ "workerId": "w1", "ki` (стр. 477)
- `class ReverseBudgetSyncTest(MoneyFixTestBase):` (стр. 511)
- `ReverseBudgetSyncTest.test_editing_bonus_expense_updates_payroll_entrydef test_editing_bonus_expense_updates_payroll_entry(self) -> None: create_response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), json={` (стр. 514)
- `ReverseBudgetSyncTest.test_editing_deduction_income_updates_payroll_entrydef test_editing_deduction_income_updates_payroll_entry(self) -> None: create_response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), jso` (стр. 556)
- `class EditAdjustmentBudgetSyncTest(MoneyFixTestBase):` (стр. 595)
- `EditAdjustmentBudgetSyncTest._create_adjustmentdef _create_adjustment(self, amount: int) -> str: create_response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), json={"workerId": "w1", ` (стр. 599)
- `EditAdjustmentBudgetSyncTest.assert_budgetdef assert_budget(self, *, expenses: int, incomes: int) -> None: from app.database import SessionLocal from app.models import Expense, Income from sqlalchemy import func, select wi` (стр. 621)
- `EditAdjustmentBudgetSyncTest.test_negative_adjustment_syncs_incomedef test_negative_adjustment_syncs_income(self) -> None: entry_id = self._create_adjustment(500) self.assert_budget(expenses=1, incomes=0) # Меняем знак: +500 → −300. Expense удаля` (стр. 636)
- `EditAdjustmentBudgetSyncTest.test_negative_to_positive_adjustment_undoes_incomedef test_negative_to_positive_adjustment_undoes_income(self) -> None: entry_id = self._create_adjustment(-500) self.assert_budget(expenses=0, incomes=1) # Меняем знак: −500 → +700.` (стр. 658)
- `class ComplaintPostingsConsistencyTest(MoneyFixTestBase):` (стр. 672)
- `ComplaintPostingsConsistencyTest.test_postings_match_complaint_adjusted_splitdef test_postings_match_complaint_adjusted_split(self) -> None: from app.database import SessionLocal from app.models import ( OwnerProfitShare, Penalty, PiggyBankTransaction, Serv` (стр. 675)
- `class PayrollEntriesIdempotencyTest(MoneyFixTestBase):` (стр. 790)
- `PayrollEntriesIdempotencyTest._createdef _create(self, request_key: str | None) -> dict: response = self.client.post( "/api/payroll/entries", headers=self._auth_headers(self.owner_token), json={ "workerId": "w1", "kin` (стр. 793)
- `PayrollEntriesIdempotencyTest.test_duplicate_request_creates_single_entrydef test_duplicate_request_creates_single_entry(self) -> None: first = self._create("entry-key-123") second = self._create("entry-key-123") # Ответ — WorkerPayload одного и того же` (стр. 808)
- `PayrollEntriesIdempotencyTest.test_different_keys_create_separate_entriesdef test_different_keys_create_separate_entries(self) -> None: self._create("entry-key-a") self._create("entry-key-b") from app.database import SessionLocal from app.models import ` (стр. 831)
- `class OwnerPaySalaryIdempotencyTest(MoneyFixTestBase):` (стр. 848)
- `OwnerPaySalaryIdempotencyTest._pending_owner_with_sharedef _pending_owner_with_share(self) -> str: # Доли владельцев появляются при переходе записи в completed # (фактические проводки: копилка + доли владельцев). client_id, client_phon` (стр. 851)
- `OwnerPaySalaryIdempotencyTest._paydef _pay(self, owner_db_id: str, request_key: str | None) -> dict: response = self.client.post( "/api/owner/owners/pay-salary", headers=self._auth_headers(self.owner_token), json={` (стр. 898)
- `OwnerPaySalaryIdempotencyTest.test_duplicate_request_creates_single_payoutdef test_duplicate_request_creates_single_payout(self) -> None: owner_db_id = self._pending_owner_with_share() first = self._pay(owner_db_id, "owner-key-123") second = self._pay(ow` (стр. 912)
- `OwnerPaySalaryIdempotencyTest.test_different_keys_create_separate_payoutsdef test_different_keys_create_separate_payouts(self) -> None: owner_db_id = self._pending_owner_with_share() first = self._pay(owner_db_id, "owner-key-a") second = self._pay(owner` (стр. 932)

### backend/tests/test_money_flow.py (433 строк)

Классы и функции (23):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 27)
- `class MoneyFlowEndpointTests(unittest.TestCase):` (стр. 32)
- `MoneyFlowEndpointTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 37)
- `MoneyFlowEndpointTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 60)
- `MoneyFlowEndpointTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 66)
- `MoneyFlowEndpointTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `MoneyFlowEndpointTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser mapping = { "admin": self.ADMIN_TG_ID, "ivan": self.WORKER_TG_ID, ` (стр. 85)
- `MoneyFlowEndpointTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 102)
- `MoneyFlowEndpointTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 106)
- `MoneyFlowEndpointTests.create_completed_bookingdef create_completed_booking(self, *, price: int = 1200, payment_type: str = "cash", settled: bool = True) -> dict: candidate = datetime.now().replace(hour=0, minute=0, second=0, m` (стр. 114)
- `MoneyFlowEndpointTests.get_money_flowdef get_money_flow(self, *, token: str | None = None, **params) -> dict: query = urllib.parse.urlencode(params) response = self.client.get( f"/api/owner/money-flow?{query}", header` (стр. 161)
- `MoneyFlowEndpointTests.test_money_flow_requires_owner_roledef test_money_flow_requires_owner_role(self) -> None: response = self.client.get( "/api/owner/money-flow", headers=self.auth_headers(self.admin_token), ) self.assertEqual(response` (стр. 172)
- `MoneyFlowEndpointTests.test_money_flow_rejects_invalid_datedef test_money_flow_rejects_invalid_date(self) -> None: response = self.client.get( "/api/owner/money-flow?date_from=not-a-date", headers=self.auth_headers(self.owner_token), ) sel` (стр. 185)
- `MoneyFlowEndpointTests.test_piggy_adjustments_include_signed_amount_and_detailsdef test_piggy_adjustments_include_signed_amount_and_details(self) -> None: date = datetime.now().strftime("%d.%m.%Y") period = {"date_from": date, "date_to": date} baseline = self` (стр. 192)
- `MoneyFlowEndpointTests.test_booking_payment_entry_with_distributiondef test_booking_payment_entry_with_distribution(self) -> None: baseline = self.get_money_flow() booking = self.create_completed_booking(price=1200) data = self.get_money_flow() en` (стр. 218)
- `MoneyFlowEndpointTests.test_credit_booking_is_not_cash_inflowdef test_credit_booking_is_not_cash_inflow(self) -> None: from app.database import SessionLocal from app.models import Booking baseline = self.get_money_flow() booking = self.creat` (стр. 251)
- `MoneyFlowEndpointTests.test_unpaid_booking_marked_as_allocationdef test_unpaid_booking_marked_as_allocation(self) -> None: baseline = self.get_money_flow() booking = self.create_completed_booking(price=700, settled=False) data = self.get_money` (стр. 270)
- `MoneyFlowEndpointTests.test_income_and_expense_entriesdef test_income_and_expense_entries(self) -> None: today = datetime.now().strftime("%d.%m.%Y") baseline = self.get_money_flow() income = self.client.post( "/api/owner/incomes", hea` (стр. 282)
- `MoneyFlowEndpointTests.test_worker_payout_counts_oncedef test_worker_payout_counts_once(self) -> None: from app.database import SessionLocal from app.models import StaffUser self.create_completed_booking(price=3000) with SessionLocal` (стр. 312)
- `MoneyFlowEndpointTests.test_bonus_visible_as_allocation_not_expensedef test_bonus_visible_as_allocation_not_expense(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: worker = db.scalar` (стр. 348)
- `MoneyFlowEndpointTests.test_deposit_topup_is_inflowdef test_deposit_topup_is_inflow(self) -> None: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" client_name = "Депозит Клиен` (стр. 374)
- `MoneyFlowEndpointTests.test_period_filtering_excludes_other_datesdef test_period_filtering_excludes_other_dates(self) -> None: booking = self.create_completed_booking(price=1200) old_date = (datetime.now() - timedelta(days=365)).strftime("%d.%m.` (стр. 413)

### backend/tests/test_money_matrix.py (930 строк)

Классы и функции (55):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `class MoneyMatrixTests(unittest.TestCase):` (стр. 38)
- `MoneyMatrixTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 39)
- `MoneyMatrixTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 60)
- `MoneyMatrixTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 66)
- `MoneyMatrixTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 75)
- `MoneyMatrixTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password} ) self.assertEqual(respon` (стр. 84)
- `MoneyMatrixTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 92)
- `MoneyMatrixTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 96)
- `MoneyMatrixTests.reset_servicesdef reset_services(self) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: for sid, rg in (("s1", "wash"), ("s2", "detailing"` (стр. 105)
- `MoneyMatrixTests.cfgdef cfg(self, service_id: str, **kw) -> None: from app.database import SessionLocal from app.models import Service with SessionLocal() as db: svc = db.get(Service, service_id) for ` (стр. 125)
- `MoneyMatrixTests.make_bookingdef make_booking(self, service_id: str, service_name: str, box: str, price: int, payment_type: str = "cash") -> dict:` (стр. 135)
- `MoneyMatrixTests.add_dopdef add_dop(self, booking_id: str, **kw) -> dict: payload: dict = {"serviceId": "s1", "name": "Доп", "price": 2000, "duration": 30, "priceMode": "add", "workers": []} payload.updat` (стр. 155)
- `MoneyMatrixTests.completedef complete(self, booking_id: str) -> dict: response = self.client.patch( f"/api/bookings/{booking_id}", headers=self.auth_headers(self.admin_token), json={"status": "completed", ` (стр. 165)
- `MoneyMatrixTests.split_ofdef split_of(self, booking_id: str) -> dict: response = self.client.get( f"/api/owner/bookings/{booking_id}/money-split", headers=self.auth_headers(self.owner_token)) self.assertEq` (стр. 172)
- `MoneyMatrixTests.deposits_ofdef deposits_of(self, booking_id: str) -> list[dict]: from app.database import SessionLocal from app.models import PiggyBankTransaction with SessionLocal() as db: txs = db.scalars(` (стр. 179)
- `MoneyMatrixTests.test_piggy_modes_washdef test_piggy_modes_wash(self) -> None: """R1-R5: default 24% / fixed / percent / rest / none на мойке.""" self.reset_services() booking = self.complete(self.make_booking(*S1, 100` (стр. 190)
- `MoneyMatrixTests.test_master_fixed_pooldef test_master_fixed_pool(self) -> None: """R6: общий котёл мастера fixed 2000 делится по весам (один мастер -> 2000).""" self.reset_services() self.cfg("s1", master_pay_type="fix` (стр. 224)
- `MoneyMatrixTests.test_detailing_and_piggy_targetsdef test_detailing_and_piggy_targets(self) -> None: """R7-R9: detailing default + редирект вклада в wash/general.""" self.reset_services() booking = self.complete(self.make_booking` (стр. 233)
- `MoneyMatrixTests.test_add_and_outsource_dopsdef test_add_and_outsource_dops(self) -> None: """R10: add-доп 2000/50% -> мастеру 1000, в копилку 24% от 1000=240. R11: outsource-доп 2000/1500 -> копилка 24% от 500=120, владельц` (стр. 262)
- `MoneyMatrixTests.test_credit_skips_postingsdef test_credit_skips_postings(self) -> None: """R12: кредит — нет проводок копилки и долей, мастеру авто-начисление есть.""" from app.database import SessionLocal from app.models ` (стр. 294)
- `MoneyMatrixTests.test_salary_linkagedef test_salary_linkage(self) -> None: """R13: salary-detail видит те же earned, что посчитал сплит (основа + допы).""" self.reset_services() plain = self.complete(self.make_bookin` (стр. 310)
- `MoneyMatrixTests.piggy_bankdef piggy_bank(self) -> dict: response = self.client.get( "/api/owner/piggy-bank", headers=self.auth_headers(self.owner_token)) self.assertEqual(response.status_code, 200, response` (стр. 330)
- `MoneyMatrixTests.test_piggy_breakdown_follows_custom_splitdef test_piggy_breakdown_follows_custom_split(self) -> None: """R14: мини-карточки копилки считают реальным сплитом, а не 10/90 и 40/60.""" self.reset_services() self.cfg("s1", pig` (стр. 336)
- `MoneyMatrixTests.test_wallet_ignores_soft_deleteddef test_wallet_ignores_soft_deleted(self) -> None: """F1: удалённые (cleanup) доходы/расходы не входят в итоги кошелька.""" date = self.next_active_date() income = self.client.pos` (стр. 353)
- `MoneyMatrixTests.test_piggy_breakdown_outsource_dopdef test_piggy_breakdown_outsource_dop(self) -> None: """F2: аутсорс-доп в карточке копилки: 24% от (цена − аутсорс), а не от цены.""" self.reset_services() booking = self.make_boo` (стр. 385)
- `MoneyMatrixTests.test_fractional_dop_roundingdef test_fractional_dop_rounding(self) -> None: """F3: доп 10₽/25%: мастеру 3 (HALF_UP), инвариант цена == мастер+копилка+владельцы.""" self.reset_services() booking = self.make_bo` (стр. 395)
- `MoneyMatrixTests.test_detail_override_keeps_own_dopdef test_detail_override_keeps_own_dop(self) -> None: """F4: override основы + свой доп: детализация показывает override + доп.""" self.reset_services() booking = self.make_booking` (стр. 407)
- `MoneyMatrixTests.test_general_without_custom_has_no_phantom_ownersdef test_general_without_custom_has_no_phantom_owners(self) -> None: """H2: общая услуга без кастома — доли не персистятся, карточка показывает 0.""" from app.database import Sessi` (стр. 428)
- `MoneyMatrixTests.test_fixed_master_clamped_to_basedef test_fixed_master_clamped_to_base(self) -> None: """H4: фикс мастера больше базы — упирается в базу, деньги не из воздуха.""" self.reset_services() self.cfg("s1", master_pay_ty` (стр. 446)
- `MoneyMatrixTests.test_fixed_dop_worker_clamped_to_dop_pricedef test_fixed_dop_worker_clamped_to_dop_price(self) -> None: """H4: фикс мастера допа больше цены допа — упирается в цену допа.""" self.reset_services() booking = self.make_bookin` (стр. 456)
- `MoneyMatrixTests.test_snapshot_freezes_history_on_settings_changedef test_snapshot_freezes_history_on_settings_change(self) -> None: """Заморозка: смена настроек не переписывает завершённую запись.""" self.reset_services() booking = self.complet` (стр. 473)
- `MoneyMatrixTests.test_put_refreshes_snapshot_to_current_settingsdef test_put_refreshes_snapshot_to_current_settings(self) -> None: """Ручная правка = пересчёт по текущим настройкам + новая заморозка.""" self.reset_services() booking = self.comp` (стр. 494)
- `MoneyMatrixTests.test_owner_weights_splitdef test_owner_weights_split(self) -> None: """Веса владельцев: 70/30 вместо legacy 50/50; пусто = legacy.""" from app.database import SessionLocal from app.models import OwnerProf` (стр. 512)
- `MoneyMatrixTests.test_owner_weights_validationdef test_owner_weights_validation(self) -> None: bad = self.client.put( "/api/settings/owner/payout", headers=self.auth_headers(self.owner_token), json={"weights": [{"ownerId": "ow` (стр. 557)
- `MoneyMatrixTests.test_subtract_dop_with_piggy_none_goes_to_ownersdef test_subtract_dop_with_piggy_none_goes_to_owners(self) -> None: """H9: вычет с piggy=none — остаток владельцам, а не в копилку.""" self.reset_services() self.cfg("s2", piggy_pa` (стр. 567)
- `MoneyMatrixTests.test_subtract_uses_its_fixed_rule_and_destination_in_accountdef test_subtract_uses_its_fixed_rule_and_destination_in_account(self) -> None: self.reset_services() self.cfg("s1", piggy_pay_type="none") self.cfg("s2", piggy_pay_type="fixed", p` (стр. 585)
- `MoneyMatrixTests.test_dop_percent_before_master_uses_price_at_its_stepdef test_dop_percent_before_master_uses_price_at_its_step(self) -> None: self.reset_services() self.cfg("s2", piggy_pay_type="percent", piggy_pay_value=25, split_order=["piggy", "m` (стр. 600)
- `MoneyMatrixTests.test_catalog_service_added_to_booking_posts_its_own_formuladef test_catalog_service_added_to_booking_posts_its_own_formula(self) -> None: self.reset_services() self.cfg("s1", piggy_pay_type="none") self.cfg("s2", piggy_pay_type="fixed", pi` (стр. 612)
- `MoneyMatrixTests.test_dop_pipeline_owners_firstdef test_dop_pipeline_owners_first(self) -> None: """H8: остаток допа идёт по порядку самой доп-услуги (владельцы до копилки).""" self.reset_services() self.cfg("s2", piggy_pay_typ` (стр. 628)
- `MoneyMatrixTests.test_detailing_default_same_price_as_main_and_additionaldef test_detailing_default_same_price_as_main_and_additional(self) -> None: """Из 1000 ₽ мастер получает 400, копилка 240, владельцы 360 на каждой строке.""" self.reset_services() ` (стр. 645)
- `MoneyMatrixTests.test_detailing_default_pipeline_keeps_pre_wage_basedef test_detailing_default_pipeline_keeps_pre_wage_base(self) -> None: self.reset_services() self.cfg("s2", master_pay_type="percent", master_pay_value=40, split_order=["master", "` (стр. 665)
- `MoneyMatrixTests.test_detailing_glass_outsource_and_training_routingdef test_detailing_glass_outsource_and_training_routing(self) -> None: """Отдельная формула стекла и направление вклада обучения не меняют стандарт.""" self.reset_services() base =` (стр. 676)
- `MoneyMatrixTests.test_dop_classic_detailing_uses_price_before_masterdef test_dop_classic_detailing_uses_price_before_master(self) -> None: self.reset_services() booking = self.make_booking(*S1, 10000) self.add_dop(booking["id"], serviceId="s2", nam` (стр. 704)
- `MoneyMatrixTests.test_dop_classic_owner_percentdef test_dop_classic_owner_percent(self) -> None: self.reset_services() self.cfg("s2", owner_pay_type="percent", owner_pay_value=50) booking = self.make_booking(*S1, 10000) self.ad` (стр. 718)
- `MoneyMatrixTests.test_dop_classic_owner_disableddef test_dop_classic_owner_disabled(self) -> None: self.reset_services() self.cfg("s2", owner_split_enabled=False) booking = self.make_booking(*S1, 10000) self.add_dop(booking["id"` (стр. 733)
- `MoneyMatrixTests.test_dop_pipeline_owner_disableddef test_dop_pipeline_owner_disabled(self) -> None: self.reset_services() self.cfg("s2", piggy_pay_type="percent", piggy_pay_value=10, owner_split_enabled=False, split_order=["mate` (стр. 748)
- `MoneyMatrixTests.test_cancelled_booking_drops_owner_accrualdef test_cancelled_booking_drops_owner_accrual(self) -> None: """F5: отмена completed-записи убирает её pending-доли из ЗП владельцев.""" self.reset_services() booking = self.compl` (стр. 766)
- `MoneyMatrixTests.accrueddef accrued() -> int: response = self.client.get( "/api/owner/owners/salary-detail", headers=self.auth_headers(self.owner_token), params={"period": "custom", "date_from": date, "da` (стр. 772)
- `MoneyMatrixTests.test_owner_pay_salary_replay_after_full_payoutdef test_owner_pay_salary_replay_after_full_payout(self) -> None: """F6: повтор выплаты тем же ключом после полного погашения — replay, а не 400.""" from app.database import Sessio` (стр. 787)
- `MoneyMatrixTests.test_history_totals_match_archive_after_manual_piggy_editdef test_history_totals_match_archive_after_manual_piggy_edit(self) -> None: """D4: totals берут фактические проводки как архив, а не авто-расчёт.""" self.reset_services() booking ` (стр. 813)
- `MoneyMatrixTests.test_archive_profit_counts_booking_materials_oncedef test_archive_profit_counts_booking_materials_once(self) -> None: """Архив: списание материалов сидит в net — Expense-строка не дублирует его в profit.""" self.reset_services() ` (стр. 842)
- `MoneyMatrixTests.test_money_flow_workers_include_override_dopdef test_money_flow_workers_include_override_dop(self) -> None: """money-flow: доп override-мастера входит в расшифровку workers.""" self.reset_services() booking = self.make_booki` (стр. 878)
- `MoneyMatrixTests.test_credit_booking_zero_piggy_in_breakdowndef test_credit_booking_zero_piggy_in_breakdown(self) -> None: """Кредит: в карточке копилки 0 (проводок нет), мастера/выручка как обычно.""" self.reset_services() booking = self.c` (стр. 904)
- `MoneyMatrixTests.test_settle_refund_visible_in_wash_piggydef test_settle_refund_visible_in_wash_piggy(self) -> None: """Возврат settle-month (deposit_return) входит в копилку мойки.""" from app.database import SessionLocal from app.model` (стр. 914)

### backend/tests/test_money_split_fuzz.py (320 строк)

Классы и функции (15):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 26)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 38)
- `class MoneySplitFuzzTests(unittest.TestCase):` (стр. 42)
- `MoneySplitFuzzTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 48)
- `MoneySplitFuzzTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 70)
- `MoneySplitFuzzTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `MoneySplitFuzzTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 85)
- `MoneySplitFuzzTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 94)
- `MoneySplitFuzzTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 108)
- `MoneySplitFuzzTests.active_datesdef active_dates(count: int) -> list[str]: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) found: list[str] = [] offset = 1 while len(found) < count: ` (стр. 112)
- `MoneySplitFuzzTests.make_completed_bookingdef make_completed_booking( self, price: int, workers: list[dict], date: str, time: str` (стр. 124)
- `MoneySplitFuzzTests.add_servicedef add_service( self, booking_id: str, price: int, price_mode: str, outsource: bool` (стр. 158)
- `MoneySplitFuzzTests.get_splitdef get_split(self, booking_id: str) -> dict: response = self.client.get( f"/api/owner/bookings/{booking_id}/money-split", headers=self.auth_headers(self.owner_token), ) self.asser` (стр. 180)
- `MoneySplitFuzzTests.assert_invariantsdef assert_invariants( self, split: dict, price: int, has_explicit_pay: bool, case: str` (стр. 188)
- `MoneySplitFuzzTests.test_money_split_invariants_hold_on_random_mixesdef test_money_split_invariants_hold_on_random_mixes(self) -> None: rng = random.Random(self.SEED) prices = [0, 1, 99, 100, 999, 1000, 3333, 9999, 25000, 100000] percents = [0, 1, ` (стр. 212)

### backend/tests/test_notification_queries.py (92 строк)

Классы и функции (6):

- `inboxdef inbox(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite:///:memory:") monkeypa` (стр. 10)
- `test_notification_scope_in_session_poll_and_mark_alldef test_notification_scope_in_session_poll_and_mark_all(inbox, role): app, db = inbox session = {"actorId": "me", "role": role, "displayName": "Me"} if role == "client": db.add(ap` (стр. 30)
- `test_poll_and_read_all_do_not_materialize_notification_entitiesdef test_poll_and_read_all_do_not_materialize_notification_entities(inbox): app, db = inbox session = {"actorId": "me", "role": "worker"} db.add_all(app.Notification( id=f"n-{i}", ` (стр. 63)
- `capturedef capture(conn, cursor, statement, params, context, many): statements.append((statement.split()[0], many))` (стр. 73)
- `check_projectiondef check_projection(session, instance): assert not isinstance(instance, app.Notification)` (стр. 77)
- `test_mark_all_rejects_another_roledef test_mark_all_rejects_another_role(inbox): app, db = inbox with pytest.raises(app.HTTPException) as exc: app.mark_all_notifications_read( app.ReadAllNotificationsRequest(role="` (стр. 86)

### backend/tests/test_orphan_endpoints.py (172 строк)

Классы и функции (11):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 33)
- `class OrphanEndpointsTests(unittest.TestCase):` (стр. 37)
- `OrphanEndpointsTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 41)
- `OrphanEndpointsTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 63)
- `OrphanEndpointsTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 69)
- `OrphanEndpointsTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 78)
- `OrphanEndpointsTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 87)
- `OrphanEndpointsTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 101)
- `OrphanEndpointsTests.test_outsource_payroll_sums_completed_outsource_servicesdef test_outsource_payroll_sums_completed_outsource_services(self) -> None: create_response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={` (стр. 109)
- `OrphanEndpointsTests.test_inspection_photo_unknown_id_returns_404def test_inspection_photo_unknown_id_returns_404(self) -> None: response = self.client.get( "/api/admin/shift-inspections/does-not-exist/photo", headers={"Authorization": self.owne` (стр. 163)

### backend/tests/test_outbox_claim.py (89 строк)

Классы и функции (4):

- `test_outbox_claim_skips_locked_rows_on_postgresdef test_outbox_claim_skips_locked_rows_on_postgres() -> None: """Проверяем SQL обоих диалектов и в CI без сервера PostgreSQL.""" from app.outbox import process_outbox_batch db = M` (стр. 16)
- `postgres_sessionsdef postgres_sessions(): url = os.getenv("TEST_POSTGRES_URL") if not url: pytest.skip("Для проверки параллельных транзакций нужен TEST_POSTGRES_URL") from app.models import Outbox ` (стр. 35)
- `test_postgres_claim_processes_free_row_then_unlocked_rowdef test_postgres_claim_processes_free_row_then_unlocked_row( postgres_sessions, monkeypatch` (стр. 62)
- `deliverdef deliver(db, settings, row): delivered.append(row.id) return True` (стр. 77)

### backend/tests/test_outbox_delivery.py (695 строк)

Классы и функции (41):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 28)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class OutboxDeliveryTests(unittest.TestCase):` (стр. 43)
- `OutboxDeliveryTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 46)
- `OutboxDeliveryTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 74)
- `OutboxDeliveryTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 84)
- `OutboxDeliveryTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 93)
- `OutboxDeliveryTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: staff = d` (стр. 103)
- `OutboxDeliveryTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().astimezone().date() for offset in range(1, 8):` (стр. 117)
- `OutboxDeliveryTests.make_bookingdef make_booking(self, time: str = "10:00") -> dict: response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={ "clientId": "", "clientName":` (стр. 125)
- `OutboxDeliveryTests.outbox_rowsdef outbox_rows(self): from sqlalchemy import select from app.database import SessionLocal from app.models import Outbox with SessionLocal() as db: return db.scalars(select(Outbox)` (стр. 150)
- `OutboxDeliveryTests.test_create_enqueues_upsertdef test_create_enqueues_upsert(self) -> None: booking = self.make_booking() rows = [ row for row in self.outbox_rows() if row.kind == "google_upsert" ] self.assertEqual(len(rows),` (стр. 159)
- `OutboxDeliveryTests.test_delete_enqueues_deletedef test_delete_enqueues_delete(self) -> None: booking = self.make_booking() response = self.client.delete( f"/api/bookings/{booking['id']}", headers={"Authorization": self.admin_t` (стр. 169)
- `OutboxDeliveryTests.test_update_coalesces_single_rowdef test_update_coalesces_single_row(self) -> None: booking = self.make_booking() for note in ("правка 1", "правка 2"):` (стр. 181)
- `OutboxDeliveryTests.test_rollback_kills_outbox_rowdef test_rollback_kills_outbox_row(self) -> None: # Атомарность: задание живёт и умирает вместе с бизнес-транзакцией. from sqlalchemy import func, select from app.database import S` (стр. 196)
- `OutboxDeliveryTests.test_delivery_marks_sentdef test_delivery_marks_sent(self) -> None: from app.outbox import process_outbox_batch booking = self.make_booking() seen: list[str] = [] def fake_deliver(db, settings, row) -> bo` (стр. 214)
- `OutboxDeliveryTests.fake_deliverdef fake_deliver(db, settings, row) -> bool: if row.kind == "google_upsert": seen.append(row.booking_id or "") return True` (стр. 220)
- `OutboxDeliveryTests.test_retry_then_sentdef test_retry_then_sent(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import Outbox from app.outbox import process_outbox_batc` (стр. 235)
- `OutboxDeliveryTests.flakydef flaky(db, settings, row) -> bool: if row.kind != "google_upsert": return True calls.append(1) return len(calls) >= 3` (стр. 245)
- `OutboxDeliveryTests.reset_retrydef reset_retry() -> None: from app.models import utc_now with SessionLocal() as db: row = db.scalar( select(Outbox).where(Outbox.kind == "google_upsert").limit(1) ) assert row is ` (стр. 251)
- `OutboxDeliveryTests.test_missing_booking_goes_gone_without_networkdef test_missing_booking_goes_gone_without_network(self) -> None: # Реальный deliver-путь: booking нет → gone до какого-либо Google-вызова. from app.database import SessionLocal fr` (стр. 278)
- `OutboxDeliveryTests.test_dead_letter_after_max_attemptsdef test_dead_letter_after_max_attempts(self) -> None: from app.database import SessionLocal from app.models import Outbox, utc_now from app.outbox import MAX_ATTEMPTS, process_out` (стр. 307)
- `OutboxDeliveryTests.always_faildef always_fail(db, settings, row) -> bool: raise RuntimeError("google down")` (стр. 314)
- `OutboxDeliveryTests.test_worker_thread_not_started_when_unconfigureddef test_worker_thread_not_started_when_unconfigured(self) -> None: from app.outbox import start_outbox_worker_if_configured with mock.patch.dict(os.environ, TELEGRAM_BOT_TOKEN="")` (стр. 337)
- `OutboxDeliveryTests.test_worker_starts_for_telegram_alone_except_on_verceldef test_worker_starts_for_telegram_alone_except_on_vercel(self) -> None: from app.outbox import start_outbox_worker_if_configured, stop_outbox_worker with mock.patch.dict(os.envir` (стр. 343)
- `OutboxDeliveryTests.test_booking_create_enqueues_tg_messagesdef test_booking_create_enqueues_tg_messages(self) -> None: # персоналу с chat_id — строки, остальным — пропуск как раньше. # admin уже привязан setUp'ом (777071), owner привязывае` (стр. 354)
- `OutboxDeliveryTests.test_tg_delivery_sends_textdef test_tg_delivery_sends_text(self) -> None: from app.outbox import KIND_TG_MESSAGE, process_outbox_batch self.test_booking_create_enqueues_tg_messages() sent: list[tuple[str, st` (стр. 378)
- `OutboxDeliveryTests.fake_deliverdef fake_deliver(db, settings, row) -> bool: if getattr(row, "kind", "") == KIND_TG_MESSAGE: payload = row.payload or {} sent.append((payload.get("chat_id", ""), payload.get("text"` (стр. 384)
- `OutboxDeliveryTests.test_immediate_delivery_only_after_commit_and_only_for_this_bookingdef test_immediate_delivery_only_after_commit_and_only_for_this_booking(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import Bo` (стр. 395)
- `OutboxDeliveryTests.verify_committeddef verify_committed(request, **kwargs): with SessionLocal() as db: self.assertIsNotNone(db.scalar(select(Booking).where(Booking.client_name == "Outbox Client"))) return self.teleg` (стр. 406)
- `OutboxDeliveryTests.test_rollback_does_not_schedule_deliverydef test_rollback_does_not_schedule_delivery(self) -> None: from fastapi import BackgroundTasks from app.database import SessionLocal from app.main import _commit_booking_notificat` (стр. 426)
- `OutboxDeliveryTests.test_fresh_message_ahead_of_calendar_backlog_and_telegram_retriesdef test_fresh_message_ahead_of_calendar_backlog_and_telegram_retries(self) -> None: from app.database import SessionLocal from app.outbox import ( enqueue_google_sync, enqueue_tg_` (стр. 445)
- `OutboxDeliveryTests.test_delayed_message_has_original_creation_time_in_moscowdef test_delayed_message_has_original_creation_time_in_moscow(self) -> None: from app.database import SessionLocal from app.outbox import enqueue_tg_message, process_outbox_batch o` (стр. 466)
- `OutboxDeliveryTests.test_serverless_sends_current_first_then_only_due_backlogdef test_serverless_sends_current_first_then_only_due_backlog(self) -> None: from app.database import SessionLocal from app.models import utc_now from app.outbox import enqueue_tg_` (стр. 482)
- `OutboxDeliveryTests.test_missing_token_and_active_lease_do_not_spend_attemptsdef test_missing_token_and_active_lease_do_not_spend_attempts(self) -> None: from app.database import SessionLocal from app.models import utc_now from app.outbox import enqueue_tg_` (стр. 504)
- `OutboxDeliveryTests.test_telegram_failure_retries_without_duplicate_or_losing_bookingdef test_telegram_failure_retries_without_duplicate_or_losing_booking(self) -> None: from app.database import SessionLocal from app.models import Booking, Outbox, utc_now from app.` (стр. 522)
- `OutboxDeliveryTests.test_unknown_chat_does_not_use_up_the_retry_queuedef test_unknown_chat_does_not_use_up_the_retry_queue(self) -> None: self.telegram.side_effect = HTTPError( "https://example.test", 400, "Bad Request", {}, BytesIO(b'{"description"` (стр. 546)
- `OutboxDeliveryTests.test_assign_only_patch_saves_and_sends_worker_notificationdef test_assign_only_patch_saves_and_sends_worker_notification(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: db.g` (стр. 554)
- `OutboxDeliveryTests.test_tg_disabled_sends_directlydef test_tg_disabled_sends_directly(self) -> None: import os from unittest.mock import patch from sqlalchemy import func, select from app.database import SessionLocal from app.mode` (стр. 574)
- `OutboxDeliveryTests.test_cron_outbox_guardsdef test_cron_outbox_guards(self) -> None: self.shutdown_app() os.environ.pop("CRON_SECRET", None) self.restart_app() try: denied = self.client.get("/api/cron/outbox") self.assertE` (стр. 614)
- `OutboxDeliveryTests.test_serverless_dual_writedef test_serverless_dual_write(self) -> None: # T4/Vercel: daemon мёртв — после коммита и строка outbox, и прямой # best-effort вызов (мгновенная доставка как раньше). from unittes` (стр. 643)

### backend/tests/test_owner_export_stock_decimal.py (104 строк)

Классы и функции (3):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `app_envdef app_env() -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) os.environ["DATABASE_URL"] = ( f"sqlite:///{(data_dir / f` (стр. 35)
- `test_build_export_data_handles_decimal_stock_pricedef test_build_export_data_handles_decimal_stock_price(app_env: None) -> None: from app.exports import _build_export_data from app.models import StaffUser, StockItem owner = StaffU` (стр. 57)

### backend/tests/test_owner_masters.py (356 строк)

Классы и функции (20):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 28)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 40)
- `class OwnerMasterTests(unittest.TestCase):` (стр. 44)
- `OwnerMasterTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_owner_masters_{uuid4()` (стр. 49)
- `OwnerMasterTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 72)
- `OwnerMasterTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 78)
- `OwnerMasterTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 87)
- `OwnerMasterTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal with SessionLocal() as db: staff = db.scalars(select(StaffUser)).all() for item in staff: if item.l` (стр. 96)
- `OwnerMasterTests._add_owner_rowsdef _add_owner_rows(self) -> None: from app.database import SessionLocal with SessionLocal() as db: db.add_all( [ StaffUser( id="owner-tg-1", login="owner_tg_1", password_hash=hash` (стр. 106)
- `OwnerMasterTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 159)
- `OwnerMasterTests.test_owner_master_in_bootstrap_workersdef test_owner_master_in_bootstrap_workers(self) -> None: response = self.client.get("/api/auth/session", headers=self.auth_headers(self.admin_token)) self.assertEqual(response.sta` (стр. 162)
- `OwnerMasterTests.test_legacy_text_roles_agree_in_salary_and_worker_listdef test_legacy_text_roles_agree_in_salary_and_worker_list(self) -> None: from app.database import SessionLocal from app.models import StaffUser # На старом PostgreSQL столбец TEXT` (стр. 174)
- `OwnerMasterTests.test_owner_master_assignable_to_bookingdef test_owner_master_assignable_to_booking(self) -> None: booking_date = self._next_active_date() response = self.client.post( "/api/bookings", headers=self.auth_headers(self.admi` (стр. 204)
- `OwnerMasterTests.test_payroll_entry_for_owner_masterdef test_payroll_entry_for_owner_master(self) -> None: response = self.client.post( "/api/payroll/entries", headers=self.auth_headers(self.admin_token), json={"workerId": "owner-tg` (стр. 229)
- `OwnerMasterTests.test_payroll_entry_rejected_for_plain_ownerdef test_payroll_entry_rejected_for_plain_owner(self) -> None: response = self.client.post( "/api/payroll/entries", headers=self.auth_headers(self.admin_token), json={"workerId": "` (стр. 238)
- `OwnerMasterTests.test_admin_payroll_settings_include_owner_masterdef test_admin_payroll_settings_include_owner_master(self) -> None: response = self.client.get( "/api/admin/workers/payroll?period=all", headers=self.auth_headers(self.admin_token)` (стр. 246)
- `OwnerMasterTests.test_owner_master_pay_salarydef test_owner_master_pay_salary(self) -> None: """Выплата ЗП как мастеру владельцу-мастеру проходит, обычному владельцу — 404.""" owner_token = build_init_data(self.OWNER_TG_2) pa` (стр. 266)
- `OwnerMasterTests.test_owner_master_role_toggledef test_owner_master_role_toggle(self) -> None: """Тумблер «Работает как мастер»: вкл/выкл меняет выплаты и списки.""" owner_token = build_init_data(self.OWNER_TG_1) # Включаем фл` (стр. 284)
- `OwnerMasterTests.test_owner_master_role_authdef test_owner_master_role_auth(self) -> None: """Тумблер доступен только владельцам; мастеру по id владельца — 404.""" # Админ не может переключать forbidden = self.client.patch( ` (стр. 331)
- `OwnerMasterTests._next_active_datedef _next_active_date(self) -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 350)

### backend/tests/test_owner_salary_asvc_only.py (234 строк)

Классы и функции (10):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 34)
- `class OwnerSalaryAsvcOnlyTest(unittest.TestCase):` (стр. 39)
- `OwnerSalaryAsvcOnlyTest.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 45)
- `OwnerSalaryAsvcOnlyTest.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 72)
- `OwnerSalaryAsvcOnlyTest._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: ivan = db` (стр. 85)
- `OwnerSalaryAsvcOnlyTest._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 100)
- `OwnerSalaryAsvcOnlyTest._todaydef _today() -> str: return datetime.now(timezone.utc).strftime("%d.%m.%Y")` (стр. 104)
- `OwnerSalaryAsvcOnlyTest._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client from app.schemas import normalize_phone client_id = f"c-{uuid4().he` (стр. 107)
- `OwnerSalaryAsvcOnlyTest.test_owner_salary_detail_includes_asvc_only_workerdef test_owner_salary_detail_includes_asvc_only_worker(self) -> None: """Owner should see earnings for worker assigned ONLY to additional service.""" client_id, client_phone = self` (стр. 127)

### backend/tests/test_owner_search_queries.py (121 строк)

Классы и функции (8):

- `history_dbdef history_db(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path)) monkeypatch` (стр. 10)
- `_visitdef _visit(i, *, day="01.02.2026", status="completed", extra=False, deleted=False): from app.models import Booking, BookingAdditionalService, BookingWorker created = datetime(2026,` (стр. 31)
- `_historydef _history(db, q=None, *, offset=0, limit=500, **filters): from app.main import get_owner_bookings_history return get_owner_bookings_history( db=db, session_data={"actorId": "own` (стр. 48)
- `test_search_fetches_worker_links_only_for_requested_matchesdef test_search_fetches_worker_links_only_for_requested_matches(history_db): from app.models import Booking, BookingAdditionalService db = history_db db.add_all(_visit(i, extra=i i` (стр. 57)
- `capturedef capture(conn, cursor, statement, params, context, many): queries.append(statement)` (стр. 67)
- `trackdef track(session, item): if isinstance(item, Booking):` (стр. 71)
- `test_search_keeps_order_across_multiple_batchesdef test_search_keeps_order_across_multiple_batches(history_db): db = history_db db.add_all(_visit(i) for i in range(1010)) db.commit() expected = [f"b{i}" for i in range(1002, 1, ` (стр. 89)
- `test_search_matches_page_filters_and_preserves_role_checksdef test_search_matches_page_filters_and_preserves_role_checks(history_db): from app import main db = history_db db.add_all([ _visit(1), _visit(2, status="cancelled"), _visit(3, da` (стр. 99)

### backend/tests/test_owner_summary_piggy.py (131 строк)

Классы и функции (8):

- `test_weekly_report_starts_on_saturday_and_scopes_all_money_to_selected_groupdef test_weekly_report_starts_on_saturday_and_scopes_all_money_to_selected_group(): day = datetime(2026, 12, 11, 18).astimezone() booking = _booking_today() booking.date = "11.12.2` (стр. 15)
- `test_cash_movement_without_bookings_is_visible_in_summarydef test_cash_movement_without_bookings_is_visible_in_summary(): report = build_owner_summary_report( company_name="CRM", bookings=[], services=[], piggy_transactions=[_tx("cash", ` (стр. 33)
- `test_daily_report_reconciles_old_edits_and_stops_at_fridaydef test_daily_report_reconciles_old_edits_and_stops_at_friday(): rows = [] for day, kind, value in [ ("07.03.2026", "deposit_24percent", 27500.32), ("08.03.2026", "material_withdr` (стр. 42)
- `_booking_todaydef _booking_today() -> Booking: today = datetime.now().astimezone().strftime("%d.%m.%Y") return Booking( id="b-tg-1", service_id="s1", service="Мойка базовая", date=today, time="1` (стр. 68)
- `_servicedef _service() -> Service: return Service(id="s1", name="Мойка базовая", category="Мойка", price=10000)` (стр. 82)
- `_txdef _tx(tx_id: str, kind: str, amount: float) -> PiggyBankTransaction: today = datetime.now().astimezone().strftime("%d.%m.%Y") return PiggyBankTransaction( id=tx_id, amount=amount` (стр. 86)
- `test_other_withdrawal_not_doubled_in_materials_linedef test_other_withdrawal_not_doubled_in_materials_line() -> None: report = build_owner_summary_report( company_name="Тест", bookings=[_booking_today()], services=[_service()], pig` (стр. 98)
- `test_telegram_profit_excludes_outsource_without_other_movementsdef test_telegram_profit_excludes_outsource_without_other_movements() -> None: booking = _booking_today() booking.price = 1000 booking.is_outsource = True booking.outsource_amount ` (стр. 118)

### backend/tests/test_payroll_date_migration.py (179 строк)

Классы и функции (10):

- `_local_noon_utcdef _local_noon_utc(year: int, month: int, day: int) -> datetime: """Полдень указанного дня по локальному времени, в UTC. Полдень гарантирует, что локальная дата проведения не смес` (стр. 28)
- `_entrydef _entry( entry_id: str, kind: str, created_at: datetime, entry_date: str | None, *, expense_id: str | None = None, income_id: str | None = None,` (стр. 38)
- `_populatedef _populate(engine) -> None: """Фикстуры: 2026-08-31 = понедельник, 04.09.2026 = пятница, 14.08.2026 = пятница, 31.08.2026 = конец месяца.""" with Session(engine) as db: # 1) Вып` (стр. 62)
- `migration_enginedef migration_engine(): engine = create_engine("sqlite:///:memory:") Base.metadata.create_all(engine) try: yield engine finally: engine.dispose()` (стр. 92)
- `_get_entrydef _get_entry(engine, entry_id: str) -> PayrollEntry: with Session(engine) as db: return db.scalar(select(PayrollEntry).where(PayrollEntry.id == entry_id))` (стр. 101)
- `_get_expensedef _get_expense(engine, expense_id: str) -> Expense: with Session(engine) as db: return db.get(Expense, expense_id)` (стр. 106)
- `_get_incomedef _get_income(engine, income_id: str) -> Income: with Session(engine) as db: return db.get(Income, income_id)` (стр. 111)
- `test_dry_run_reports_plan_without_changesdef test_dry_run_reports_plan_without_changes(migration_engine) -> None: _populate(migration_engine) report, moves, mirror_moves = plan(migration_engine) move_ids = {entry_id for e` (стр. 116)
- `test_apply_migrates_legacy_dates_and_mirrorsdef test_apply_migrates_legacy_dates_and_mirrors(migration_engine) -> None: _populate(migration_engine) report = upgrade(dry_run=False, engine=migration_engine) assert report[0].st` (стр. 141)
- `test_apply_is_idempotentdef test_apply_is_idempotent(migration_engine) -> None: _populate(migration_engine) first = upgrade(dry_run=False, engine=migration_engine) second = upgrade(dry_run=False, engine=m` (стр. 169)

### backend/tests/test_performance_wave3.py (279 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class PerformanceIndexesTests(unittest.TestCase):` (стр. 60)
- `PerformanceIndexesTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 64)
- `PerformanceIndexesTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 86)
- `PerformanceIndexesTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 92)
- `PerformanceIndexesTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 101)
- `PerformanceIndexesTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 110)
- `PerformanceIndexesTests.test_performance_indexes_existdef test_performance_indexes_exist(self) -> None: from app.database import engine from sqlalchemy import inspect inspector = inspect(engine) missing: list[str] = [] for table, name` (стр. 123)
- `PerformanceIndexesTests.test_status_deleted_index_is_useddef test_status_deleted_index_is_used(self) -> None: from app.database import engine from sqlalchemy import text with engine.connect() as connection: plan = " ".join( str(row) for ` (стр. 136)
- `PerformanceIndexesTests.next_active_datedef next_active_date(offset_days: int = 1) -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) found = 0 day = candidate while True: day = day + t` (стр. 152)
- `PerformanceIndexesTests.create_bookingdef create_booking(self, day_offset: int, hour: int) -> dict: response = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json={ "clientId": "", "cli` (стр. 165)
- `PerformanceIndexesTests.historydef history(self, **params: object) -> list: query = urllib.parse.urlencode({k: v for k, v in params.items()}) response = self.client.get( f"/api/owner/bookings-history?{query}" if` (стр. 190)
- `PerformanceIndexesTests.test_bookings_history_offset_pagesdef test_bookings_history_offset_pages(self) -> None: for position in range(1, 4):` (стр. 199)
- `PerformanceIndexesTests.test_session_batches_client_vehicles_and_booking_materialsdef test_session_batches_client_vehicles_and_booking_materials(self) -> None: from sqlalchemy import event from app.database import SessionLocal from app.main import _build_bootstr` (стр. 216)
- `PerformanceIndexesTests.test_day_availability_reads_occupancy_once_and_handles_overnight_bookingdef test_day_availability_reads_occupancy_once_and_handles_overnight_booking(self) -> None: from sqlalchemy import event from app.database import SessionLocal from app.date_utils i` (стр. 248)

### backend/tests/test_period_payroll_queries.py (126 строк)

Классы и функции (6):

- `test_payroll_counts_beyond_page_and_preview_limitsdef test_payroll_counts_beyond_page_and_preview_limits(database, monkeypatch): app, engine = database start = datetime(2026, 1, 15, tzinfo=UTC) with Session(engine) as db: db.execu` (стр. 16)
- `booking_itemdef booking_item(**kwargs): positions.append(kwargs["bookingId"]) return original(**kwargs)` (стр. 45)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 52)
- `test_salary_detail_selects_segment_and_only_relevant_complaintsdef test_salary_detail_selects_segment_and_only_relevant_complaints(database, role): app, engine = database sessions.add_bookings(database, 0, 3) with Session(engine) as db: db.add` (стр. 78)
- `detaildef detail(segment): with Session(engine) as db: loaded = [] @event.listens_for(db, "loaded_as_persistent") def capture(session, row):` (стр. 96)
- `capturedef capture(session, row): loaded.append(row)` (стр. 101)

### backend/tests/test_phone_reclaim.py (144 строк)

Классы и функции (14):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 28)
- `class PhoneReclaimTests(unittest.TestCase):` (стр. 35)
- `PhoneReclaimTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 36)
- `PhoneReclaimTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 55)
- `PhoneReclaimTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 61)
- `PhoneReclaimTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `PhoneReclaimTests.registerdef register(self, name: str, phone: str, telegram_id: str): return self.client.post( "/api/auth/client", json={ "profile": {"name": name, "phone": phone, "registered": True}, "ini` (стр. 79)
- `PhoneReclaimTests.verify_phonedef verify_phone(self, telegram_id: str, phone: str) -> None: from app.schemas import normalize_phone_digits from bot import _store_client_phone_verification _store_client_phone_ve` (стр. 88)
- `PhoneReclaimTests.client_telegramdef client_telegram(self, actor_id: str) -> str | None: from app.database import SessionLocal from app.models import Client with SessionLocal() as db: client = db.get(Client, actor` (стр. 94)
- `PhoneReclaimTests.count_clientsdef count_clients(self) -> int: from sqlalchemy import select from app.database import SessionLocal from app.models import Client with SessionLocal() as db: return len(db.scalars(s` (стр. 102)
- `PhoneReclaimTests.test_verified_victim_reclaims_squatted_phonedef test_verified_victim_reclaims_squatted_phone(self) -> None: squatter = self.register("Squatter", SQUAT_PHONE, "9001") self.assertEqual(squatter.status_code, 200, squatter.text)` (стр. 111)
- `PhoneReclaimTests.test_verified_holder_keeps_phonedef test_verified_holder_keeps_phone(self) -> None: self.verify_phone("9001", SQUAT_PHONE) first = self.register("Alice", SQUAT_PHONE, "9001") self.assertEqual(first.status_code, 2` (стр. 124)
- `PhoneReclaimTests.test_unverified_requester_still_rejecteddef test_unverified_requester_still_rejected(self) -> None: first = self.register("Squatter", SQUAT_PHONE, "9001") self.assertEqual(first.status_code, 200, first.text) second = sel` (стр. 134)

### backend/tests/test_piggy_bank_adjust.py (231 строк)

Классы и функции (18):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 23)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 34)
- `class PiggyBankAdjustTests(unittest.TestCase):` (стр. 39)
- `PiggyBankAdjustTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 43)
- `PiggyBankAdjustTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `PiggyBankAdjustTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 87)
- `PiggyBankAdjustTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 102)
- `PiggyBankAdjustTests._adjustdef _adjust(self, resource_group: str, amount: float, **extra) -> dict: payload = {"resourceGroup": resource_group, "amount": amount} payload.update(extra) response = self.client.p` (стр. 105)
- `PiggyBankAdjustTests._piggy_bankdef _piggy_bank(self) -> dict: response = self.client.get( "/api/owner/piggy-bank", headers=self._auth_headers(self.owner_token), ) self.assertEqual(response.status_code, 200, resp` (стр. 116)
- `PiggyBankAdjustTests.test_adjust_detailing_positive_deltadef test_adjust_detailing_positive_delta(self) -> None: before = self._piggy_bank() tx = self._adjust("detailing", 5000, purpose="Дополнили копилку") self.assertEqual(tx["transacti` (стр. 128)
- `PiggyBankAdjustTests.test_adjust_detailing_negative_deltadef test_adjust_detailing_negative_delta(self) -> None: before = self._piggy_bank() self._adjust("detailing", 3000) self._adjust("detailing", -1000) after = self._piggy_bank() self` (стр. 148)
- `PiggyBankAdjustTests.test_adjust_wash_deltadef test_adjust_wash_delta(self) -> None: before = self._piggy_bank() self._adjust("wash", 7000) after = self._piggy_bank() self.assertEqual( after["remainingInPiggyBank"], before[` (стр. 160)
- `PiggyBankAdjustTests.test_adjust_general_deltadef test_adjust_general_delta(self) -> None: before = self._piggy_bank() self._adjust("general", 2500) after = self._piggy_bank() self.assertEqual(after["balance"], before["balance` (стр. 176)
- `PiggyBankAdjustTests.test_zero_amount_rejecteddef test_zero_amount_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_headers(self.owner_token), json={"resourceGroup": "wash` (стр. 186)
- `PiggyBankAdjustTests.test_invalid_resource_group_rejecteddef test_invalid_resource_group_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_headers(self.owner_token), json={"resourceGr` (стр. 194)
- `PiggyBankAdjustTests.test_invalid_date_rejecteddef test_invalid_date_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_headers(self.owner_token), json={"resourceGroup": "was` (стр. 202)
- `PiggyBankAdjustTests.test_worker_forbiddendef test_worker_forbidden(self) -> None: response = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_headers(self.worker_token), json={"resourceGroup": "wash", ` (стр. 210)
- `PiggyBankAdjustTests.test_adjust_appears_in_transactions_historydef test_adjust_appears_in_transactions_history(self) -> None: self._adjust("detailing", 1500, purpose="Ручная правка") data = self._piggy_bank() adjust_txs = [ t for t in data["tr` (стр. 218)

### backend/tests/test_piggy_bank_deposit.py (289 строк)

Классы и функции (22):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 29)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 40)
- `class PiggyBankDepositTests(unittest.TestCase):` (стр. 45)
- `PiggyBankDepositTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 49)
- `PiggyBankDepositTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `PiggyBankDepositTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: owner = d` (стр. 93)
- `PiggyBankDepositTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 109)
- `PiggyBankDepositTests._depositdef _deposit(self, resource_group: str, amount: float, **extra) -> dict: payload = {"resourceGroup": resource_group, "amount": amount} payload.update(extra) response = self.client.` (стр. 112)
- `PiggyBankDepositTests._piggy_bankdef _piggy_bank(self) -> dict: response = self.client.get( "/api/owner/piggy-bank", headers=self._auth_headers(self.owner_token), ) self.assertEqual(response.status_code, 200, resp` (стр. 123)
- `PiggyBankDepositTests.test_deposit_detailing_raises_balancedef test_deposit_detailing_raises_balance(self) -> None: before = self._piggy_bank() tx = self._deposit( "detailing", 5000, purpose="Доложили наличные", date="18.11.2026" ) self.as` (стр. 135)
- `PiggyBankDepositTests.test_deposit_wash_raises_balancedef test_deposit_wash_raises_balance(self) -> None: before = self._piggy_bank() self._deposit("wash", 7000) after = self._piggy_bank() self.assertEqual( after["remainingInPiggyBank` (стр. 158)
- `PiggyBankDepositTests.test_deposit_wash_does_not_change_detailingdef test_deposit_wash_does_not_change_detailing(self) -> None: before = self._piggy_bank() self._deposit("wash", 1200) after = self._piggy_bank() self.assertEqual( after["detailing` (стр. 174)
- `PiggyBankDepositTests.test_deposit_default_purpose_and_datedef test_deposit_default_purpose_and_date(self) -> None: tx = self._deposit("detailing", 1000) self.assertEqual(tx["purpose"], "Внесение в копилку") self.assertRegex(tx["date"], r"` (стр. 185)
- `PiggyBankDepositTests.test_deposit_idempotent_by_client_request_iddef test_deposit_idempotent_by_client_request_id(self) -> None: before = self._piggy_bank() key = "dep-test-key-1" first = self._deposit("detailing", 2500, clientRequestId=key) sec` (стр. 190)
- `PiggyBankDepositTests.test_deposit_appears_in_historydef test_deposit_appears_in_history(self) -> None: self._deposit("detailing", 1500, purpose="Внесли из кассы", date="17.11.2026") data = self._piggy_bank() deposit_txs = [ t for t ` (стр. 211)
- `PiggyBankDepositTests.test_deposit_can_be_deleted_and_balance_restoreddef test_deposit_can_be_deleted_and_balance_restored(self) -> None: before = self._piggy_bank() tx = self._deposit("detailing", 3000) response = self.client.delete( f"/api/owner/pi` (стр. 222)
- `PiggyBankDepositTests.test_zero_amount_rejecteddef test_zero_amount_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/deposit", headers=self._auth_headers(self.owner_token), json={"resourceGroup": "was` (стр. 239)
- `PiggyBankDepositTests.test_negative_amount_rejecteddef test_negative_amount_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/deposit", headers=self._auth_headers(self.owner_token), json={"resourceGroup": ` (стр. 247)
- `PiggyBankDepositTests.test_general_resource_group_rejecteddef test_general_resource_group_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/deposit", headers=self._auth_headers(self.owner_token), json={"resourceG` (стр. 255)
- `PiggyBankDepositTests.test_invalid_date_rejecteddef test_invalid_date_rejected(self) -> None: response = self.client.post( "/api/owner/piggy-bank/deposit", headers=self._auth_headers(self.owner_token), json={"resourceGroup": "wa` (стр. 263)
- `PiggyBankDepositTests.test_worker_forbiddendef test_worker_forbidden(self) -> None: response = self.client.post( "/api/owner/piggy-bank/deposit", headers=self._auth_headers(self.worker_token), json={"resourceGroup": "wash",` (стр. 271)
- `PiggyBankDepositTests.test_deposit_is_not_a_reconciliation_adjustmentdef test_deposit_is_not_a_reconciliation_adjustment(self) -> None: """Внесение не должно считаться корректировкой-сверкой с кассой.""" self._deposit("wash", 4000) adjust_txs = [ t ` (стр. 279)

### backend/tests/test_piggy_bank_withdraw_flex.py (669 строк)

Классы и функции (27):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 33)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 44)
- `class PiggyBankWithdrawFlexTests(unittest.TestCase):` (стр. 49)
- `PiggyBankWithdrawFlexTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 53)
- `PiggyBankWithdrawFlexTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 80)
- `PiggyBankWithdrawFlexTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 97)
- `PiggyBankWithdrawFlexTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 112)
- `PiggyBankWithdrawFlexTests._withdrawdef _withdraw(self, **payload) -> tuple[int, dict]: response = self.client.post( "/api/owner/piggy-bank/withdraw", headers=self._auth_headers(self.owner_token), json=payload, ) ret` (стр. 115)
- `PiggyBankWithdrawFlexTests._piggy_bankdef _piggy_bank(self) -> dict: response = self.client.get( "/api/owner/piggy-bank", headers=self._auth_headers(self.owner_token), ) self.assertEqual(response.status_code, 200, resp` (стр. 125)
- `PiggyBankWithdrawFlexTests._create_booking_with_servicedef _create_booking_with_service(self, resource_group: str = "wash") -> str: """Insert Client + Service + Booking directly; return booking id.""" from app.database import SessionLo` (стр. 133)
- `PiggyBankWithdrawFlexTests.test_withdraw_without_booking_from_detailingdef test_withdraw_without_booking_from_detailing(self) -> None: before = self._piggy_bank() status_code, tx = self._withdraw( resourceGroup="detailing", materialName="Пленка PPF", ` (стр. 180)
- `PiggyBankWithdrawFlexTests.test_withdraw_other_kind_creates_other_expensedef test_withdraw_other_kind_creates_other_expense(self) -> None: before = self._piggy_bank() status_code, tx = self._withdraw( resourceGroup="wash", materialName="Ремонт пылесоса"` (стр. 200)
- `PiggyBankWithdrawFlexTests.test_piggy_source_creates_no_payroll_entriesdef test_piggy_source_creates_no_payroll_entries(self) -> None: """Снятие из копилки не должно трогать зарплату (без удержаний).""" from app.database import SessionLocal from app.m` (стр. 234)
- `PiggyBankWithdrawFlexTests.test_own_money_expense_creates_piggy_debtdef test_own_money_expense_creates_piggy_debt(self) -> None: """Свои деньги: расход бюджета и долг перед покупателем. Без «кто взял» долг назначается текущему пользователю (fallbac` (стр. 258)
- `PiggyBankWithdrawFlexTests.test_own_money_without_person_returns_consistent_responsedef test_own_money_without_person_returns_consistent_response(self) -> None: """Свои деньги: ответ консистентен (компенсация уходит actor-fallback'у).""" status_code, tx = self._wi` (стр. 321)
- `PiggyBankWithdrawFlexTests.test_custom_expense_category_honoreddef test_custom_expense_category_honored(self) -> None: from app.database import SessionLocal from app.models import Expense from sqlalchemy import select status_code, _ = self._wi` (стр. 333)
- `PiggyBankWithdrawFlexTests.test_own_money_expense_edit_updates_compensationdef test_own_money_expense_edit_updates_compensation(self) -> None: """Правка расхода обновляет и компенсацию (PATCH /api/expenses/{id}).""" from app.database import SessionLocal f` (стр. 356)
- `PiggyBankWithdrawFlexTests.test_withdraw_other_default_purposedef test_withdraw_other_default_purpose(self) -> None: status_code, tx = self._withdraw( resourceGroup="detailing", materialName="Химия для химчистки", materialCost=1200, date="12.` (стр. 391)
- `PiggyBankWithdrawFlexTests.test_without_target_rejecteddef test_without_target_rejected(self) -> None: status_code, body = self._withdraw( materialName="Что-то", materialCost=500, date="13.08.2026", ) self.assertEqual(status_code, 400)` (стр. 402)
- `PiggyBankWithdrawFlexTests.test_invalid_resource_group_rejecteddef test_invalid_resource_group_rejected(self) -> None: status_code, _ = self._withdraw( resourceGroup="carwash", materialName="Что-то", materialCost=500, date="13.08.2026", ) self` (стр. 411)
- `PiggyBankWithdrawFlexTests.test_worker_forbiddendef test_worker_forbidden(self) -> None: response = self.client.post( "/api/owner/piggy-bank/withdraw", headers=self._auth_headers(self.worker_token), json={ "resourceGroup": "wash` (стр. 420)
- `PiggyBankWithdrawFlexTests.test_legacy_withdraw_with_booking_resolves_bucketdef test_legacy_withdraw_with_booking_resolves_bucket(self) -> None: booking_id = self._create_booking_with_service(resource_group="wash") status_code, tx = self._withdraw( booking` (стр. 437)
- `PiggyBankWithdrawFlexTests.test_piggy_export_endpoint_returns_xlsxdef test_piggy_export_endpoint_returns_xlsx(self) -> None: self._withdraw( resourceGroup="detailing", materialName="Полироль", materialCost=900, purpose="Экспорт-тест", date="15.08` (стр. 455)
- `PiggyBankWithdrawFlexTests.test_piggy_export_comparison_sheetsdef test_piggy_export_comparison_sheets(self) -> None: # 15.08.2026 и 05.09.2026 — субботы: начало финансовой недели (сб–пт) self._withdraw( resourceGroup="wash", materialName="Хим` (стр. 485)
- `PiggyBankWithdrawFlexTests.test_piggy_export_resource_group_filterdef test_piggy_export_resource_group_filter(self) -> None: # Только копилка мойки: детейлинг-операции не попадают в отчёт self._withdraw( resourceGroup="wash", materialName="Химия"` (стр. 586)
- `PiggyBankWithdrawFlexTests.test_owner_report_contains_piggy_sheetdef test_owner_report_contains_piggy_sheet(self) -> None: self._withdraw( resourceGroup="detailing", materialName="Аппликатор", materialCost=400, purpose="Лист копилки", date="16.0` (стр. 636)
- `PiggyBankWithdrawFlexTests.test_piggy_export_forbidden_for_workerdef test_piggy_export_forbidden_for_worker(self) -> None: response = self.client.get( "/api/owner/exports/piggy-bank", headers=self._auth_headers(self.worker_token), ) self.assertE` (стр. 660)

### backend/tests/test_piggy_budget_integrity.py (266 строк)

Классы и функции (20):

- `ownerdef owner(): case = _repay.PiggyBankRepayTests() case.setUp() try: case.client.headers.update(case._auth(case.owner_token)) yield case.client, case.worker_id finally: case.tearDown` (стр. 16)
- `_buydef _buy(client, worker, amount=100, **extra): response = client.post(f"{PIGGY}/withdraw", json={ "source": "own", "spentById": worker, "resourceGroup": "wash", "materialName": "Ша` (стр. 26)
- `_repaymentdef _repayment(client, worker, amount=80): response = client.post(f"{PIGGY}/repay", json={"workerId": worker, "amount": amount, "date": DAY}) assert response.status_code == 200, re` (стр. 35)
- `_expense_iddef _expense_id(operation): from app.database import SessionLocal from app.models import PayrollEntry with SessionLocal() as db: return db.get(PayrollEntry, operation["payrollEntry` (стр. 41)
- `test_repayment_is_cash_out_but_does_not_duplicate_the_cost_of_purchasedef test_repayment_is_cash_out_but_does_not_duplicate_the_cost_of_purchase(owner): client, worker = owner _buy(client, worker, 100) payment = _repayment(client, worker, 80) period ` (стр. 49)
- `test_edits_cannot_create_negative_debt_and_hide_later_purchasesdef test_edits_cannot_create_negative_debt_and_hide_later_purchases(owner): client, worker = owner purchase = _buy(client, worker) repayment = _repayment(client, worker) for operat` (стр. 64)
- `test_repayment_edit_updates_cost_date_and_remains_outside_salarydef test_repayment_edit_updates_cost_date_and_remains_outside_salary(owner): from app.database import SessionLocal from app.models import PayrollEntry client, worker = owner _buy(c` (стр. 77)
- `test_repayment_restore_checks_remaining_debtdef test_repayment_restore_checks_remaining_debt(owner): client, worker = owner _buy(client, worker) payment = _repayment(client, worker) assert client.delete(f"{PIGGY}/transaction` (стр. 98)
- `test_automatic_repayment_uses_outstanding_group_not_lifetime_purchasesdef test_automatic_repayment_uses_outstanding_group_not_lifetime_purchases(owner): client, worker = owner _buy(client, worker, 1000, resourceGroup="wash") assert _repayment(client,` (стр. 114)
- `test_automatic_repayment_preserves_explicit_source_and_resets_after_payoffdef test_automatic_repayment_preserves_explicit_source_and_resets_after_payoff(owner): client, worker = owner _buy(client, worker, 500, resourceGroup="wash") forced = client.post(f` (стр. 125)
- `test_own_purchase_retry_returns_the_same_operationdef test_own_purchase_retry_returns_the_same_operation(owner): client, worker = owner first = _buy(client, worker, clientRequestId="purchase") retry = _buy(client, worker, clientRe` (стр. 135)
- `test_retry_key_cannot_report_success_for_a_different_operationdef test_retry_key_cannot_report_success_for_a_different_operation(owner): client, worker = owner _buy(client, worker, clientRequestId="purchase") deposit = {"resourceGroup": "wash` (стр. 143)
- `test_empty_request_key_does_not_link_independent_depositsdef test_empty_request_key_does_not_link_independent_deposits(owner): client, _ = owner for amount in (40, 50):` (стр. 158)
- `class OwnerDistributionTests(MoneyFixTestBase):` (стр. 168)
- `OwnerDistributionTests.test_expense_edit_cannot_change_amount_of_paid_sharesdef test_expense_edit_cannot_change_amount_of_paid_shares(self): self._create_completed_booking(price=10000, workers=[ {"workerId": "w1", "workerName": "Мастер", "percent": 30} ]) ` (стр. 169)
- `test_salary_categories_have_no_mirror_but_real_withdrawal_countsdef test_salary_categories_have_no_mirror_but_real_withdrawal_counts(owner): client, worker = owner expense = {"title": "ЗП", "category": "Зарплаты", "date": DAY, "amount": 250, "r` (стр. 185)
- `test_income_kopecks_roundtrip_between_budget_and_piggydef test_income_kopecks_roundtrip_between_budget_and_piggy(owner): client, _ = owner body = {"amount": 150.25, "source": "Аренда", "resourceGroup": "wash", "date": DAY} response = ` (стр. 202)
- `test_budget_edit_respects_payroll_precision_and_datedef test_budget_edit_respects_payroll_precision_and_date(owner, kind, url): from app.database import SessionLocal from app.models import PayrollEntry client, worker = owner respons` (стр. 218)
- `test_invalid_calendar_date_rejecteddef test_invalid_calendar_date_rejected(model, extra): from app import schemas with pytest.raises(ValidationError):` (стр. 245)
- `test_invalid_income_group_and_sub_kopeck_amounts_rejecteddef test_invalid_income_group_and_sub_kopeck_amounts_rejected(): from app import schemas for model, extra in [ (schemas.IncomeCreateRequest, {"source": "Аренда", "resourceGroup": "` (стр. 252)

### backend/tests/test_piggy_completed_edit_resync.py (581 строк)

Классы и функции (36):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 34)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 45)
- `class PiggyCompletedEditResyncTests(unittest.TestCase):` (стр. 49)
- `PiggyCompletedEditResyncTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 53)
- `PiggyCompletedEditResyncTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 81)
- `PiggyCompletedEditResyncTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: for item in db.scalars(select(StaffUser` (стр. 96)
- `PiggyCompletedEditResyncTests._todaydef _today() -> str: # Локальный день, как у записей CRM (date.today() в бэкенде). return date.today().strftime("%d.%m.%Y") # noqa: DTZ011` (стр. 109)
- `PiggyCompletedEditResyncTests._make_detailing_servicedef _make_detailing_service(self) -> str: from app.database import SessionLocal from app.models import Service sid = f"svc-det-{uuid4().hex[:8]}" with SessionLocal() as db: db.add(` (стр. 113)
- `PiggyCompletedEditResyncTests._create_completeddef _create_completed(self, *, price: int, settled: bool = True) -> str: self._slot += 1 response = self.client.post( "/api/bookings", headers=self.owner, json={ "clientId": "", "c` (стр. 132)
- `PiggyCompletedEditResyncTests._patchdef _patch(self, booking_id: str, body: dict) -> dict: response = self.client.patch(f"/api/bookings/{booking_id}", headers=self.owner, json=body) self.assertEqual(response.status_c` (стр. 160)
- `PiggyCompletedEditResyncTests._depositsdef _deposits(self, booking_id: str) -> list[tuple[str, str, int]]: """Живые вклады записи: (main|dop, банк, сумма).""" from app.database import SessionLocal from app.main import A` (стр. 165)
- `PiggyCompletedEditResyncTests._owner_shares_totaldef _owner_shares_total(self, booking_id: str) -> int: from app.database import SessionLocal from app.models import OwnerProfitShare with SessionLocal() as db: return sum( int(s.am` (стр. 188)
- `PiggyCompletedEditResyncTests._piggydef _piggy(self) -> dict: response = self.client.get("/api/owner/piggy-bank", headers=self.owner) self.assertEqual(response.status_code, 200, response.text) return response.json()` (стр. 200)
- `PiggyCompletedEditResyncTests._live_tx_idsdef _live_tx_ids(self) -> set[str]: from app.database import SessionLocal from app.main import _live_piggy_transactions with SessionLocal() as db: return {t.id for t in _live_piggy` (стр. 205)
- `PiggyCompletedEditResyncTests._deposit_idsdef _deposit_ids(self, booking_id: str) -> set[str]: from app.database import SessionLocal from app.models import PiggyBankTransaction with SessionLocal() as db: return set( db.sca` (стр. 212)
- `PiggyCompletedEditResyncTests.test_move_preserves_frozen_amounts_and_moves_accrualsdef test_move_preserves_frozen_amounts_and_moves_accruals(self) -> None: from app.database import SessionLocal from app.date_utils import parse_dmy from app.models import Service b` (стр. 229)
- `PiggyCompletedEditResyncTests.test_cancelled_deposit_not_in_walletdef test_cancelled_deposit_not_in_wallet(self) -> None: bid = self._create_completed(price=2000) self._patch(bid, {"status": "cancelled"}) wallet = self.client.get("/api/owner/wall` (стр. 248)
- `PiggyCompletedEditResyncTests.test_unsettle_then_reprice_then_pay_rebuilds_pendingdef test_unsettle_then_reprice_then_pay_rebuilds_pending(self) -> None: bid = self._create_completed(price=2000) self._patch(bid, {"paymentSettled": False}) self.assertEqual(self._` (стр. 254)
- `PiggyCompletedEditResyncTests.test_partial_payout_counted_once_and_protected_on_editdef test_partial_payout_counted_once_and_protected_on_edit(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" oid = self.client.` (стр. 268)
- `PiggyCompletedEditResyncTests.test_manual_split_reserves_outsource_paymentdef test_manual_split_reserves_outsource_payment(self) -> None: bid = self._create_completed(price=2000) extra = self.client.post(f"/api/bookings/{bid}/additional-services", header` (стр. 285)
- `PiggyCompletedEditResyncTests.test_manual_split_preserves_unrelated_expensedef test_manual_split_preserves_unrelated_expense(self) -> None: from app.database import SessionLocal from app.models import Expense bid = self._create_completed(price=2000) with ` (стр. 302)
- `PiggyCompletedEditResyncTests.test_manual_split_unpaid_booking_has_no_payable_sharesdef test_manual_split_unpaid_booking_has_no_payable_shares(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" oid = self.client.` (стр. 316)
- `PiggyCompletedEditResyncTests.test_manual_split_keeps_kopecks_in_owner_sharedef test_manual_split_keeps_kopecks_in_owner_share(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" before = self.client.get(u` (стр. 326)
- `PiggyCompletedEditResyncTests.test_partial_owner_edit_cannot_overallocatedef test_partial_owner_edit_cannot_overallocate(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" shares = self.client.get(url,` (стр. 339)
- `PiggyCompletedEditResyncTests.test_same_worker_payload_preserves_manual_earningsdef test_same_worker_payload_preserves_manual_earnings(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" link = self.client.get` (стр. 349)
- `PiggyCompletedEditResyncTests.test_price_below_manual_earnings_is_rejected_atomicallydef test_price_below_manual_earnings_is_rejected_atomically(self) -> None: bid = self._create_completed(price=2000) url = f"/api/owner/bookings/{bid}/money-split" link = self.clien` (стр. 361)
- `PiggyCompletedEditResyncTests.test_price_below_added_services_cannot_overallocatedef test_price_below_added_services_cannot_overallocate(self) -> None: bid = self._create_completed(price=2000) extra = self.client.post(f"/api/bookings/{bid}/additional-services",` (стр. 373)
- `PiggyCompletedEditResyncTests.test_outsourced_extra_checks_whole_line_on_create_and_patchdef test_outsourced_extra_checks_whole_line_on_create_and_patch(self) -> None: bid = self._create_completed(price=2000) url = f"/api/bookings/{bid}/additional-services" body = {"na` (стр. 384)
- `PiggyCompletedEditResyncTests.test_price_raised_after_completion_resyncs_deposit_and_owner_sharesdef test_price_raised_after_completion_resyncs_deposit_and_owner_shares(self) -> None: booking_id = self._create_completed(price=2000) # База 2000, мастер 30% = 600, копилка 24% = ` (стр. 399)
- `PiggyCompletedEditResyncTests.test_worker_percent_change_resyncs_owner_shares_same_workers_do_notdef test_worker_percent_change_resyncs_owner_shares_same_workers_do_not(self) -> None: from app.database import SessionLocal from app.models import Service booking_id = self._creat` (стр. 415)
- `PiggyCompletedEditResyncTests.test_note_edit_keeps_frozen_deposit_after_service_settings_changedef test_note_edit_keeps_frozen_deposit_after_service_settings_change(self) -> None: from app.database import SessionLocal from app.models import Service booking_id = self._create_` (стр. 439)
- `PiggyCompletedEditResyncTests.test_additional_service_on_completed_booking_adds_and_removes_its_depositdef test_additional_service_on_completed_booking_adds_and_removes_its_deposit(self) -> None: booking_id = self._create_completed(price=2000) response = self.client.post( f"/api/boo` (стр. 455)
- `PiggyCompletedEditResyncTests.test_two_same_name_additional_services_keep_both_depositsdef test_two_same_name_additional_services_keep_both_deposits(self) -> None: # Прод 03.11: два допа «Мойка днища на подъемнике» — сверка склеивала # их по purpose и теряла один вкл` (стр. 493)
- `PiggyCompletedEditResyncTests.test_unpaid_completed_booking_price_edit_creates_no_depositdef test_unpaid_completed_booking_price_edit_creates_no_deposit(self) -> None: booking_id = self._create_completed(price=2000, settled=False) self.assertEqual(self._deposits(bookin` (стр. 517)
- `PiggyCompletedEditResyncTests.test_cancelled_after_completion_hidden_in_reports_and_listdef test_cancelled_after_completion_hidden_in_reports_and_list(self) -> None: booking_id = self._create_completed(price=2000) deposit_ids = self._deposit_ids(booking_id) self.asser` (стр. 526)
- `PiggyCompletedEditResyncTests.test_recalc_money_date_from_touches_only_newer_bookingsdef test_recalc_money_date_from_touches_only_newer_bookings(self) -> None: from app.database import SessionLocal from app.models import Booking, PiggyBankTransaction old_id = self.` (стр. 546)

### backend/tests/test_piggy_daily_reconciliation.py (295 строк)

Классы и функции (21):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 26)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 37)
- `class PiggyDailyReconciliationTests(unittest.TestCase):` (стр. 42)
- `PiggyDailyReconciliationTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 46)
- `PiggyDailyReconciliationTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 73)
- `PiggyDailyReconciliationTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: owner = d` (стр. 90)
- `PiggyDailyReconciliationTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 106)
- `PiggyDailyReconciliationTests._adjustdef _adjust(self, resource_group: str, amount: float, day: str = DAY) -> dict: response = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_headers(self.owner_to` (стр. 109)
- `PiggyDailyReconciliationTests._dailydef _daily(self, **params) -> dict: response = self.client.get( "/api/owner/piggy-bank/daily", headers=self._auth_headers(self.owner_token), params={"date_from": "01.02.2026", "dat` (стр. 118)
- `PiggyDailyReconciliationTests._daydef _day(payload: dict, day: str = DAY) -> dict: for entry in payload["days"]: if entry["date"] == day: return entry raise AssertionError(f"день {day} отсутствует в ответе: {payloa` (стр. 128)
- `PiggyDailyReconciliationTests._set_factdef _set_fact(self, resource_group: str, amount: float, day: str = DAY, **extra): body = {"date": day, "resourceGroup": resource_group, "amount": amount, **extra} return self.clien` (стр. 134)
- `PiggyDailyReconciliationTests.test_adjust_creates_day_with_closing_and_backdated_flagdef test_adjust_creates_day_with_closing_and_backdated_flag(self) -> None: self._adjust("detailing", 5000) payload = self._daily() entry = self._day(payload) detailing = entry["gro` (стр. 146)
- `PiggyDailyReconciliationTests.test_opening_of_next_range_equals_closing_of_previousdef test_opening_of_next_range_equals_closing_of_previous(self) -> None: self._adjust("wash", 1200) first = self._daily() closing = self._day(first)["groups"]["wash"]["closing"] re` (стр. 165)
- `PiggyDailyReconciliationTests.test_fact_and_diff_upsertdef test_fact_and_diff_upsert(self) -> None: self._adjust("detailing", 5000) entry = self._day(self._daily()) closing = entry["groups"]["detailing"]["closing"] first = self._set_fa` (стр. 178)
- `PiggyDailyReconciliationTests.test_delete_factdef test_delete_fact(self) -> None: self._adjust("wash", 900) self.assertEqual(self._set_fact("wash", 1000).status_code, 200) self.assertIsNotNone(self._day(self._daily())["facts"]` (стр. 211)
- `PiggyDailyReconciliationTests.test_bad_group_and_bad_datedef test_bad_group_and_bad_date(self) -> None: self.assertEqual(self._set_fact("general", 100).status_code, 400) self.assertEqual(self._set_fact("wash", 100, day="2026-02-03").stat` (стр. 228)
- `PiggyDailyReconciliationTests.test_invalid_expense_date_cannot_change_balancedef test_invalid_expense_date_cannot_change_balance(self) -> None: headers = self._auth_headers(self.owner_token) before = self.client.get("/api/owner/piggy-bank", headers=headers)` (стр. 233)
- `PiggyDailyReconciliationTests.test_legacy_invalid_expense_uses_creation_day_in_both_balancesdef test_legacy_invalid_expense_uses_creation_day_in_both_balances(self) -> None: from datetime import UTC, datetime from decimal import Decimal from app.database import SessionLoc` (стр. 243)
- `PiggyDailyReconciliationTests.test_future_date_rejecteddef test_future_date_rejected(self) -> None: response = self._set_fact("wash", 100, day="31.12.2099") self.assertEqual(response.status_code, 400, response.text)` (стр. 267)
- `PiggyDailyReconciliationTests.test_range_validationdef test_range_validation(self) -> None: inverted = self.client.get( "/api/owner/piggy-bank/daily", headers=self._auth_headers(self.owner_token), params={"date_from": "05.02.2026",` (стр. 271)
- `PiggyDailyReconciliationTests.test_worker_forbiddendef test_worker_forbidden(self) -> None: response = self.client.get( "/api/owner/piggy-bank/daily", headers=self._auth_headers(self.worker_token), ) self.assertEqual(response.statu` (стр. 286)

### backend/tests/test_piggy_idempotency_delete.py (247 строк)

Классы и функции (13):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 19)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 30)
- `class PiggyIdempotencyDeleteTests(unittest.TestCase):` (стр. 34)
- `PiggyIdempotencyDeleteTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 38)
- `PiggyIdempotencyDeleteTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 64)
- `PiggyIdempotencyDeleteTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 77)
- `PiggyIdempotencyDeleteTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 92)
- `PiggyIdempotencyDeleteTests._piggy_bankdef _piggy_bank(self) -> dict: r = self.client.get("/api/owner/piggy-bank", headers=self._auth_headers(self.owner_token)) self.assertEqual(r.status_code, 200, r.text) return r.json` (стр. 95)
- `PiggyIdempotencyDeleteTests.test_adjust_idempotent_same_keydef test_adjust_idempotent_same_key(self) -> None: before = self._piggy_bank() key = f"adj-{uuid4().hex}" p1 = self.client.post( "/api/owner/piggy-bank/adjust", headers=self._auth_` (стр. 100)
- `PiggyIdempotencyDeleteTests.test_withdraw_idempotent_same_keydef test_withdraw_idempotent_same_key(self) -> None: before = self._piggy_bank() key = f"wd-{uuid4().hex}" body = { "resourceGroup": "detailing", "materialName": "Test material", "` (стр. 119)
- `PiggyIdempotencyDeleteTests.test_delete_adjust_restores_balancedef test_delete_adjust_restores_balance(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select before = self._piggy_ban` (стр. 138)
- `PiggyIdempotencyDeleteTests.test_delete_withdraw_removes_expense_mirrordef test_delete_withdraw_removes_expense_mirror(self) -> None: before = self._piggy_bank() r = self.client.post( "/api/owner/piggy-bank/withdraw", headers=self._auth_headers(self.o` (стр. 202)
- `PiggyIdempotencyDeleteTests.test_delete_system_deposit_forbiddendef test_delete_system_deposit_forbidden(self) -> None: from app.database import SessionLocal from app.models import PiggyBankTransaction # Исторические системные вклады без привяз` (стр. 225)

### backend/tests/test_piggy_not_counted.py (384 строк)

Классы и функции (22):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 33)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 44)
- `class PiggyNotCountedTests(unittest.TestCase):` (стр. 48)
- `PiggyNotCountedTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 51)
- `PiggyNotCountedTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 78)
- `PiggyNotCountedTests._set_owner_telegram_iddef _set_owner_telegram_id(self) -> None: from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: for item in db.scalars(select(StaffUser)` (стр. 93)
- `PiggyNotCountedTests._todaydef _today() -> str: # Локальный день, как у записей CRM (date.today() в бэкенде). return date.today().strftime("%d.%m.%Y") # noqa: DTZ011` (стр. 104)
- `PiggyNotCountedTests._make_detailing_servicedef _make_detailing_service(self) -> str: from app.database import SessionLocal from app.models import Service sid = f"svc-det-{uuid4().hex[:8]}" with SessionLocal() as db: db.add(` (стр. 108)
- `PiggyNotCountedTests._create_completeddef _create_completed( self, *, price: int, settled: bool = True, payment_type: str = "cash"` (стр. 127)
- `PiggyNotCountedTests._patchdef _patch(self, booking_id: str, body: dict) -> dict: response = self.client.patch(f"/api/bookings/{booking_id}", headers=self.owner, json=body) self.assertEqual(response.status_c` (стр. 157)
- `PiggyNotCountedTests._piggydef _piggy(self) -> dict: response = self.client.get("/api/owner/piggy-bank", headers=self.owner) self.assertEqual(response.status_code, 200, response.text) return response.json()` (стр. 162)
- `PiggyNotCountedTests._itemsdef _items(self, booking_id: str | None = None, reason: str | None = None) -> list[dict]: return [ item for item in self._piggy()["notInPiggy"] if (booking_id is None or item["book` (стр. 167)
- `PiggyNotCountedTests._owner_pendingdef _owner_pending(self) -> dict[str, dict[str, float]]: """owner_id → {"live": pending живых записей, "dead": pending остальных}.""" from app.database import SessionLocal from app` (стр. 174)
- `PiggyNotCountedTests._pay_ownerdef _pay_owner(self, owner_id: str, amount: float): return self.client.post( "/api/owner/owners/pay-salary", headers=self.owner, json={"ownerId": owner_id, "amount": amount, "note"` (стр. 196)
- `PiggyNotCountedTests.test_unpaid_completed_booking_listed_until_paiddef test_unpaid_completed_booking_listed_until_paid(self) -> None: booking_id = self._create_completed(price=2000, settled=False) # База 2000, мастер 30% = 600, копилка 24% = 480. ` (стр. 205)
- `PiggyNotCountedTests.test_unpaid_amount_follows_price_editdef test_unpaid_amount_follows_price_edit(self) -> None: booking_id = self._create_completed(price=2000, settled=False) self._patch(booking_id, {"price": 3000}) items = self._items` (стр. 223)
- `PiggyNotCountedTests.test_unpaid_before_first_adjust_not_listeddef test_unpaid_before_first_adjust_not_listed(self) -> None: from app.database import SessionLocal from app.models import Booking old_id = self._create_completed(price=2000, settl` (стр. 230)
- `PiggyNotCountedTests.test_credit_unpaid_booking_not_listeddef test_credit_unpaid_booking_not_listed(self) -> None: booking_id = self._create_completed(price=2000, settled=False, payment_type="credit") self.assertEqual(self._items(booking_` (стр. 249)
- `PiggyNotCountedTests.test_cancelled_after_payment_listed_until_deleteddef test_cancelled_after_payment_listed_until_deleted(self) -> None: booking_id = self._create_completed(price=2000) self.assertEqual(self._items(booking_id), []) net_before = floa` (стр. 253)
- `PiggyNotCountedTests.test_cancelled_booking_material_repayment_not_in_balancedef test_cancelled_booking_material_repayment_not_in_balance(self) -> None: """Авто-возврат за материалы — деньги клиента: отменили — их нет. Само снятие на материалы (реальная тра` (стр. 273)
- `PiggyNotCountedTests.test_booking_closed_after_adjust_is_flaggeddef test_booking_closed_after_adjust_is_flagged(self) -> None: before_id = self._create_completed(price=2000) response = self.client.post( "/api/owner/piggy-bank/adjust", headers=s` (стр. 317)
- `PiggyNotCountedTests.test_cancelled_booking_owner_shares_not_paid_outdef test_cancelled_booking_owner_shares_not_paid_out(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare booking_id = self._create_complete` (стр. 335)

### backend/tests/test_piggy_query_budget.py (85 строк)

Классы и функции (5):

- `class PiggyQueryBudgetTests(MoneyFixTestBase):` (стр. 8)
- `PiggyQueryBudgetTests.test_legacy_bookings_share_owner_and_material_queriesdef test_legacy_bookings_share_owner_and_material_queries(self): from app.database import SessionLocal, engine from app.models import Booking, BookingWorker, Service, StockItem cli` (стр. 9)
- `PiggyQueryBudgetTests.add_bookingsdef add_bookings(start, end): with SessionLocal() as db: for index in range(start, end):` (стр. 28)
- `PiggyQueryBudgetTests.measuredef measure(size): queries = [] def count_select(conn, cursor, statement, params, context, many):` (стр. 56)
- `PiggyQueryBudgetTests.count_selectdef count_select(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 59)

### backend/tests/test_piggy_repay.py (313 строк)

Классы и функции (12):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 28)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 39)
- `class PiggyBankRepayTests(unittest.TestCase):` (стр. 43)
- `PiggyBankRepayTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 47)
- `PiggyBankRepayTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 72)
- `PiggyBankRepayTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 85)
- `PiggyBankRepayTests._authdef _auth(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 108)
- `PiggyBankRepayTests.test_repay_reduces_debt_and_balance_with_payoutdef test_repay_reduces_debt_and_balance_with_payout(self) -> None: from app.database import SessionLocal from app.models import PayrollEntry from sqlalchemy import select # 1. Поку` (стр. 111)
- `PiggyBankRepayTests.test_fractional_debt_repayment_does_not_reduce_salarydef test_fractional_debt_repayment_does_not_reduce_salary(self) -> None: headers = self._auth(self.owner_token) worker_headers = self._auth(build_init_data(self.WORKER_TG_ID)) day ` (стр. 197)
- `PiggyBankRepayTests.test_legacy_own_purchase_has_piggy_debt_labeldef test_legacy_own_purchase_has_piggy_debt_label(self) -> None: from app.database import SessionLocal from app.models import PayrollEntry day = "10.09.2026" headers = self._auth(s` (стр. 235)
- `PiggyBankRepayTests.test_withdraw_from_piggy_never_creates_debtdef test_withdraw_from_piggy_never_creates_debt(self) -> None: headers = self._auth(self.owner_token) withdrawal = self.client.post("/api/owner/piggy-bank/withdraw", headers=header` (стр. 265)
- `PiggyBankRepayTests.test_repay_over_debt_rejecteddef test_repay_over_debt_rejected(self) -> None: r = self.client.post( "/api/owner/piggy-bank/withdraw", headers=self._auth(self.owner_token), json={ "resourceGroup": "wash", "mate` (стр. 290)

### backend/tests/test_piggy_self_service_box.py (249 строк)

Классы и функции (11):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 20)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 31)
- `class PiggySelfServiceBoxTests(unittest.TestCase):` (стр. 35)
- `PiggySelfServiceBoxTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 39)
- `PiggySelfServiceBoxTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 64)
- `PiggySelfServiceBoxTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: owner = d` (стр. 77)
- `PiggySelfServiceBoxTests._piggy_bankdef _piggy_bank(self) -> dict: response = self.client.get( "/api/owner/piggy-bank", headers={"Authorization": self.owner_token}, ) self.assertEqual(response.status_code, 200, respo` (стр. 91)
- `PiggySelfServiceBoxTests.test_helper_classifies_all_casesdef test_helper_classifies_all_cases(self) -> None: from app.main import _is_self_service_wash from app.models import Service classic = Service( id="s-c", name="Мойка базовая", cat` (стр. 99)
- `PiggySelfServiceBoxTests.test_box_rental_revenue_in_self_service_bucketdef test_box_rental_revenue_in_self_service_bucket(self) -> None: from app.database import SessionLocal from app.models import Booking, Client, Service suffix = uuid4().hex[:10] wi` (стр. 132)
- `PiggySelfServiceBoxTests.test_box_rental_deposit_in_self_service_piggydef test_box_rental_deposit_in_self_service_piggy(self) -> None: from app.database import SessionLocal from app.models import Booking, Client, PiggyBankTransaction, Service suffix ` (стр. 166)
- `PiggySelfServiceBoxTests.test_rental_in_wash_catalog_keeps_its_posting_and_wages_togetherdef test_rental_in_wash_catalog_keeps_its_posting_and_wages_together(self) -> None: from app.database import SessionLocal from app.models import ( Booking, BookingWorker, Client, P` (стр. 208)

### backend/tests/test_piggy_startup_migration.py (122 строк)

Классы и функции (5):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 24)
- `class PiggyStartupMigrationTests(unittest.TestCase):` (стр. 35)
- `PiggyStartupMigrationTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 36)
- `PiggyStartupMigrationTests.tearDowndef tearDown(self) -> None: try: from app.database import engine except ModuleNotFoundError: pass else: engine.dispose() reset_app_modules() if self.db_path.exists():` (стр. 54)
- `PiggyStartupMigrationTests.test_backfill_links_one_to_one_and_rerun_is_noopdef test_backfill_links_one_to_one_and_rerun_is_noop(self) -> None: from decimal import Decimal from app.database import Base, SessionLocal, engine from app.models import Expense, ` (стр. 65)

### backend/tests/test_piggy_unified_balance.py (387 строк)

Классы и функции (19):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 25)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 36)
- `class PiggyUnifiedBalanceTests(unittest.TestCase):` (стр. 46)
- `PiggyUnifiedBalanceTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 49)
- `PiggyUnifiedBalanceTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 86)
- `PiggyUnifiedBalanceTests._piggydef _piggy(self, **params: str) -> dict: r = self.client.get("/api/owner/piggy-bank", headers=self.headers, params=params) self.assertEqual(r.status_code, 200, r.text) return r.jso` (стр. 101)
- `PiggyUnifiedBalanceTests._cardsdef _cards(pb: dict) -> dict[str, float]: return { "wash": float(pb["remainingInPiggyBank"]), "detailing": float(pb["detailing"]["netPiggy"]), "general": float(pb.get("generalNetPi` (стр. 107)
- `PiggyUnifiedBalanceTests._txdef _tx(self, db, group: str, ttype: str, amount: float, date: str, expense_id: str | None = None) -> str: from app.models import PiggyBankTransaction tid = f"pb-{uuid4()}" db.add(` (стр. 116)
- `PiggyUnifiedBalanceTests._expensedef _expense(self, db, group: str, amount: float, date: str, *, category: str = "Прочее", booking_id: str | None = None) -> str:` (стр. 127)
- `PiggyUnifiedBalanceTests._incomedef _income(self, db, group: str, amount: float, date: str) -> str: from app.models import Income iid = str(uuid4()) db.add(Income(id=iid, amount=amount, source="test", created_by_` (стр. 136)
- `PiggyUnifiedBalanceTests._payrolldef _payroll(self, db, kind: str, amount: float, *, expense_id: str | None = None, income_id: str | None = None) -> None:` (стр. 144)
- `PiggyUnifiedBalanceTests.test_wallet_and_export_include_budget_exactly_oncedef test_wallet_and_export_include_budget_exactly_once(self) -> None: from io import BytesIO from openpyxl import load_workbook from app.database import SessionLocal from app.main ` (стр. 154)
- `PiggyUnifiedBalanceTests.test_period_export_balances_stop_on_last_selected_daydef test_period_export_balances_stop_on_last_selected_day(self) -> None: from datetime import datetime from io import BytesIO from openpyxl import load_workbook from app.database i` (стр. 181)
- `PiggyUnifiedBalanceTests.test_session_reloads_owner_incomesdef test_session_reloads_owner_incomes(self) -> None: from app.database import SessionLocal with SessionLocal() as db: iid = self._income(db, "general", 127.52, MON1) db.commit() s` (стр. 228)
- `PiggyUnifiedBalanceTests.test_owner_export_filters_payroll_by_operation_day_and_groupdef test_owner_export_filters_payroll_by_operation_day_and_group(self) -> None: from io import BytesIO from openpyxl import load_workbook from sqlalchemy import select from app.dat` (стр. 236)
- `PiggyUnifiedBalanceTests.test_cards_follow_unified_formuladef test_cards_follow_unified_formula(self) -> None: from app.database import SessionLocal before = self._cards(self._piggy()) with SessionLocal() as db: # Учитываются: +1000 adjus` (стр. 259)
- `PiggyUnifiedBalanceTests.test_friday_adjustment_reconciles_with_opening_and_daily_closingdef test_friday_adjustment_reconciles_with_opening_and_daily_closing(self) -> None: from app.database import SessionLocal start, end = "07.03.2026", "13.03.2026" with SessionLocal.` (стр. 310)
- `PiggyUnifiedBalanceTests.test_payroll_does_not_change_piggydef test_payroll_does_not_change_piggy(self) -> None: from app.database import SessionLocal before = self._cards(self._piggy()) with SessionLocal() as db: for kind in ("payout", "a` (стр. 347)
- `PiggyUnifiedBalanceTests.test_weekly_balance_matches_card_on_saturdaydef test_weekly_balance_matches_card_on_saturday(self) -> None: from app.database import SessionLocal with SessionLocal() as db: self._tx(db, "wash", "adjust", 1000, "28.12.2019") ` (стр. 359)

### backend/tests/test_reminder_export_queries.py (294 строк)

Классы и функции (17):

- `storedef store(monkeypatch, tmp_path): reset_app_modules() monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("BACKEND_DATABASE_URL", "sqlite://` (стр. 16)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 31)
- `_bookingdef _booking(models, client_id, key, day, status="completed", **kwargs): return models.Booking( id=key, client_id=client_id, client_name=client_id, client_phone="", service="Мойка"` (стр. 43)
- `test_daily_cron_prepares_each_segment_once_and_personalizes_deliverydef test_daily_cron_prepares_each_segment_once_and_personalizes_delivery(store, monkeypatch): db, main, models, queries = store from app import exports from app.routers import cron` (стр. 51)
- `counteddef counted(**kwargs): prepared.append((kwargs["segment"], kwargs["now"])) return prepare(**kwargs)` (стр. 67)
- `senddef send(chat, *, file_name, content, **kwargs): workbook = load_workbook(BytesIO(content), read_only=True) try: owner = workbook.active["A3"].value finally: workbook.close() deliv` (стр. 73)
- `test_daily_cron_skips_report_queries_without_recipientsdef test_daily_cron_skips_report_queries_without_recipients(store, monkeypatch): db, _, _, queries = store from app.routers import cron monkeypatch.setattr(cron, "settings", Simple` (стр. 102)
- `test_telegram_caption_uses_same_piggy_closing_as_owner_notificationdef test_telegram_caption_uses_same_piggy_closing_as_owner_notification(store, monkeypatch): db, main, models, _ = store from app.routers import cron monkeypatch.setattr(cron, "set` (стр. 113)
- `senddef send(chat, *, file_name, caption, content, **kwargs): workbook = load_workbook(BytesIO(content), read_only=True) try: assert workbook.active["A4"].value == "Период: 13.03.2026"` (стр. 134)
- `test_daily_cron_counts_failed_segments_on_shared_read_errordef test_daily_cron_counts_failed_segments_on_shared_read_error(store, monkeypatch): db, _, models, _ = store from app.routers import cron def failed_read(*args, **kwargs):` (стр. 161)
- `failed_readdef failed_read(*args, **kwargs): raise RuntimeError("unavailable")` (стр. 165)
- `test_upcoming_reminders_load_clients_workers_and_services_in_batchesdef test_upcoming_reminders_load_clients_workers_and_services_in_batches(store): db, main, models, queries = store day = "10.10.2030" db.add(models.StaffUser( id="w", name="Иван", ` (стр. 178)
- `test_hourly_window_includes_midnight_and_legacy_datesdef test_hourly_window_includes_midnight_and_legacy_dates(store, monkeypatch): db, main, models, queries = store class Clock(datetime):` (стр. 205)
- `class Clock(datetime):` (стр. 208)
- `Clock.nowdef now(cls, tz=None): return cls(2030, 1, 1, 23, 0, tzinfo=tz)` (стр. 210)
- `test_last_completed_visit_is_unique_and_filtered_before_rankingdef test_last_completed_visit_is_unique_and_filtered_before_ranking(store): db, main, models, queries = store now = datetime.now(UTC) old = now - timedelta(days=20) day = old.strft` (стр. 232)
- `test_deposit_export_includes_all_balances_and_only_selected_movementsdef test_deposit_export_includes_all_balances_and_only_selected_movements(store): db, _, models, queries = store from app.exports import build_deposit_export_all now = datetime.now` (стр. 265)

### backend/tests/test_report_queries.py (276 строк)

Классы и функции (15):

- `reportsdef reports(tmp_path, monkeypatch): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path)) monkeypatch.se` (стр. 11)
- `add_visitsdef add_visits(reports, start, stop, day=DAY): app, engine = reports with Session(engine) as db: for i in range(start, stop):` (стр. 44)
- `read_reportdef read_report(reports, func, **kwargs): app, engine = reports queries = [] def count(conn, cursor, statement, params, context, many):` (стр. 80)
- `countdef count(conn, cursor, statement, params, context, many): if statement.lstrip().startswith("SELECT"):` (стр. 84)
- `test_report_cost_does_not_scale_per_bookingdef test_report_cost_does_not_scale_per_booking(reports): endpoints = { "get_owner_archive": {}, "get_owner_money_flow": {}, "get_owner_bookings_history_totals": {}, "get_wallet": ` (стр. 97)
- `test_batch_boundary_and_postings_outside_booking_perioddef test_batch_boundary_and_postings_outside_booking_period(reports): app, engine = reports from app.report_queries import load_report_splits add_visits(reports, 0, 2) with Session` (стр. 133)
- `test_worker_index_upgrades_existing_databasedef test_worker_index_upgrades_existing_database(reports, monkeypatch): _, engine = reports from app import database, migrations_extra monkeypatch.setattr(database, "engine", engin` (стр. 151)
- `test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_datesdef test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates(reports): app, _ = reports from app.piggy_weekly import weekly_balances class CountedRows(list):` (стр. 164)
- `class CountedRows(list):` (стр. 168)
- `CountedRows.__iter__def __iter__(self): self.scans += 1 return super().__iter__()` (стр. 171)
- `movementdef movement(key, delta, amount, group="wash", show=False): day = (saturday + timedelta(days=delta)).strftime("%d.%m.%Y") rows.append(app.PiggyBankTransaction( id=key, amount=Decim` (стр. 180)
- `test_period_piggy_keeps_late_postings_unpaid_and_cancelled_visitsdef test_period_piggy_keeps_late_postings_unpaid_and_cancelled_visits(reports): app, engine = reports add_visits(reports, 0, 6, day="30.12.2025") with Session(engine) as db: db.get` (стр. 214)
- `CountedRows.capturedef capture(_, obj): if isinstance(obj, app.BookingAdditionalService):` (стр. 228)
- `test_wallet_and_daily_use_exact_ledger_amounts_without_hydrating_all_rowsdef test_wallet_and_daily_use_exact_ledger_amounts_without_hydrating_all_rows(reports): app, engine = reports with Session(engine) as db: for key in ("regular", "repay", "payroll",` (стр. 244)
- `CountedRows.no_ormdef no_orm(_, obj): pytest.fail(f"unexpected ORM object: {type(obj)}")` (стр. 269)

### backend/tests/test_repro_piggy_cleanup.py (225 строк)

Классы и функции (10):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 18)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 24)
- `class ReproPiggyCleanup(unittest.TestCase):` (стр. 28)
- `ReproPiggyCleanup.setUpdef setUp(self) -> None: from fastapi.testclient import TestClient data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path ` (стр. 32)
- `ReproPiggyCleanup.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 60)
- `ReproPiggyCleanup._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser mapping = {"admin": self.ADMIN_TG_ID` (стр. 73)
- `ReproPiggyCleanup.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 87)
- `ReproPiggyCleanup.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 91)
- `ReproPiggyCleanup._seeddef _seed(self) -> str: """Completed booking (→ piggy deposits) + income + expense.""" from app.database import SessionLocal from app.models import Expense, Income booking_date = s` (стр. 99)
- `ReproPiggyCleanup.test_reprodef test_repro(self) -> None: owner = self.auth_headers(self.owner_token) booking_date = self._seed() before = self.client.get("/api/owner/piggy-bank", headers=owner) self.assertEq` (стр. 148)

### backend/tests/test_risk_removal.py (265 строк)

Классы и функции (13):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 26)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 38)
- `class RiskRemovalTests(unittest.TestCase):` (стр. 42)
- `RiskRemovalTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_risk_removal_{uuid4().` (стр. 46)
- `RiskRemovalTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 72)
- `RiskRemovalTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from sqlalchemy import select from app.database import SessionLocal from app.models import StaffUser with SessionLocal() as db: ivan = db` (стр. 85)
- `RiskRemovalTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 101)
- `RiskRemovalTests._todaydef _today() -> str: return datetime.now(timezone.utc).strftime("%d.%m.%Y")` (стр. 105)
- `RiskRemovalTests._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client from app.schemas import normalize_phone client_id = f"c-{uuid4().he` (стр. 108)
- `RiskRemovalTests._create_completed_bookingdef _create_completed_booking( self, client_id: str, client_phone: str, service_id: str, service_name: str, price: int` (стр. 120)
- `RiskRemovalTests.test_pay_salary_all_single_segment_goes_to_earned_bankdef test_pay_salary_all_single_segment_goes_to_earned_bank(self) -> None: """segment=all with wash-only earnings must book the expense to wash.""" from app.database import SessionL` (стр. 149)
- `RiskRemovalTests.test_pay_salary_all_both_segments_rejecteddef test_pay_salary_all_both_segments_rejected(self) -> None: """segment=all with wash+detailing earnings must be rejected (400).""" client_id, client_phone = self._create_client()` (стр. 171)
- `RiskRemovalTests.test_repair_owner_shares_backfills_old_snapshotdef test_repair_owner_shares_backfills_old_snapshot(self) -> None: """Repair endpoint recreates missing shares and backfills snapshot keys.""" from sqlalchemy import select from ap` (стр. 184)

### backend/tests/test_salary_ledger.py (393 строк)

Классы и функции (17):

- `class SalaryLedgerTests(MoneyFixTestBase):` (стр. 12)
- `SalaryLedgerTests.apidef api(self, path, body=None, *, method=None, worker=False, status=200): response = self.client.request( method or ("GET" if body is None else "POST"), "/api/" + path, json=body, ` (стр. 13)
- `SalaryLedgerTests.bookingdef booking(self, worker="w1"): return self._create_completed_booking( price=10000, workers=[{"workerId": worker, "workerName": "Мастер", "percent": 30}], )` (стр. 25)
- `SalaryLedgerTests.test_owner_partial_and_full_payouts_are_subtracted_oncedef test_owner_partial_and_full_payouts_are_subtracted_once(self): self.booking() url = "owner/owners/salary-detail?period=all" before = self.api(url) row = next(o for o in before[` (стр. 31)
- `SalaryLedgerTests.test_owner_period_uses_booking_day_even_after_later_payoutdef test_owner_period_uses_booking_day_even_after_later_payout(self): from app.database import SessionLocal from app.main import _local_today from app.models import Booking, OwnerP` (стр. 66)
- `SalaryLedgerTests.test_owner_payout_does_not_consume_an_older_perioddef test_owner_payout_does_not_consume_an_older_period(self): from app.database import SessionLocal from app.main import _local_today from app.models import Booking, OwnerProfitSha` (стр. 90)
- `SalaryLedgerTests.test_parallel_owner_payments_cannot_spend_the_same_balance_twicedef test_parallel_owner_payments_cannot_spend_the_same_balance_twice(self): from app.database import SessionLocal from app.models import Expense, PayrollEntry self.booking() data =` (стр. 128)
- `SalaryLedgerTests.paydef pay(index): barrier.wait() return self.client.post( "/api/owner/owners/pay-salary", headers=self._auth_headers(self.owner_token), json={ "ownerId": owner["ownerId"], "amount": ` (стр. 139)
- `SalaryLedgerTests.test_detail_separates_main_and_extra_before_and_after_overridedef test_detail_separates_main_and_extra_before_and_after_override(self): booking = self.booking() self.api( f"bookings/{booking}/additional-services", { "name": "Полировка", "pric` (стр. 158)
- `SalaryLedgerTests.test_extra_only_worker_sees_agreed_percentage_and_earningsdef test_extra_only_worker_sees_agreed_percentage_and_earnings(self): booking = self.booking(worker="w2") self.api( f"bookings/{booking}/additional-services", { "name": "Полировка"` (стр. 193)
- `SalaryLedgerTests.test_duplicate_guard_distinguishes_operation_day_and_segmentdef test_duplicate_guard_distinguishes_operation_day_and_segment(self): for url in ("owner/workers/w1/pay-salary", "payroll/entries"):` (стр. 213)
- `SalaryLedgerTests.test_adjustment_preserves_date_and_segment_when_sign_changesdef test_adjustment_preserves_date_and_segment_when_sign_changes(self): from app.database import SessionLocal from app.models import Expense, Income, PayrollEntry day = "09.02.2026` (стр. 235)
- `SalaryLedgerTests.test_invalid_payroll_period_cannot_commit_a_paymentdef test_invalid_payroll_period_cannot_commit_a_payment(self): from app.database import SessionLocal from app.models import Expense, PayrollEntry for url in ("owner/workers/w1/pay-` (стр. 276)
- `SalaryLedgerTests.test_debt_repayment_cannot_be_changed_as_salarydef test_debt_repayment_cannot_be_changed_as_salary(self): self.api( "owner/piggy-bank/withdraw", { "resourceGroup": "wash", "materialName": "Материалы", "materialCost": 5000, "pur` (стр. 295)
- `SalaryLedgerTests.test_last_fraction_of_local_day_is_included_exactly_oncedef test_last_fraction_of_local_day_is_included_exactly_once(self): from app.database import SessionLocal from app.main import _business_tz from app.models import PayrollEntry stam` (стр. 315)
- `SalaryLedgerTests.test_legacy_payroll_rounds_each_line_like_the_registerdef test_legacy_payroll_rounds_each_line_like_the_register(self): from app.database import SessionLocal from app.models import PayrollEntry with SessionLocal() as db: for kind, amo` (стр. 340)
- `SalaryLedgerTests.test_admin_can_retry_confirmed_payout_after_exhausting_balancedef test_admin_can_retry_confirmed_payout_after_exhausting_balance(self): from app.database import SessionLocal from app.models import Expense, PayrollEntry, StaffUser self.booking` (стр. 370)

### backend/tests/test_salary_segments.py (116 строк)

Классы и функции (4):

- `class SalarySegmentSplitTest(MoneyFixTestBase):` (стр. 13)
- `SalarySegmentSplitTest._detaildef _detail(self, segment: str) -> dict: d = self._today() response = self.client.get( f"/api/owner/workers/w1/salary-detail?period=custom&segment={segment}" f"&date_from={d}&date_` (стр. 16)
- `SalarySegmentSplitTest._paydef _pay(self, segment: str, amount: int) -> dict: d = self._today() response = self.client.post( "/api/owner/workers/w1/pay-salary", headers=self._auth_headers(self.owner_token), ` (стр. 26)
- `SalarySegmentSplitTest.test_payouts_and_shared_items_split_by_segmentdef test_payouts_and_shared_items_split_by_segment(self) -> None: from app.database import SessionLocal from app.models import Booking self._create_completed_booking( price=2000, w` (стр. 43)

### backend/tests/test_security_hardening.py (66 строк)

Классы и функции (6):

- `_signed_init_datadef _signed_init_data(*, user: object, auth_date: int | None = None) -> str: pairs = { "auth_date": str(int(time.time()) if auth_date is None else auth_date), "query_id": "query", ` (стр. 15)
- `test_accepts_valid_user_with_short_configurable_ttldef test_accepts_valid_user_with_short_configurable_ttl() -> None: result = validate_telegram_init_data( _signed_init_data(user={"id": 123456789}), BOT_TOKEN, max_age_seconds=300, ` (стр. 27)
- `test_rejects_duplicate_query_keysdef test_rejects_duplicate_query_keys() -> None: init_data = _signed_init_data(user={"id": 123456789}) with pytest.raises(ValueError, match="duplicate keys"):` (стр. 38)
- `test_rejects_invalid_user_structuredef test_rejects_invalid_user_structure(user: object) -> None: with pytest.raises(ValueError, match="user"):` (стр. 46)
- `test_rejects_future_auth_date_beyond_skewdef test_rejects_future_auth_date_beyond_skew() -> None: with pytest.raises(ValueError, match="auth_date"):` (стр. 51)
- `test_rejects_expired_init_data_using_configured_ttldef test_rejects_expired_init_data_using_configured_ttl() -> None: with pytest.raises(ValueError, match="expired"):` (стр. 60)

### backend/tests/test_service_formula_strict.py (295 строк)

Классы и функции (22):

- `class _Helpers(unittest.TestCase):` (стр. 20)
- `class FormulaTailValidatorTests(unittest.TestCase):` (стр. 29)
- `FormulaTailValidatorTests.checkdef check(self, **kw) -> str | None: from app.money_formula import formula_tail_error args = { "piggy_pay_type": "", "piggy_pay_value": 0, "owner_pay_type": "", "owner_pay_value": ` (стр. 30)
- `FormulaTailValidatorTests.test_validdef test_valid(self) -> None: self.assertIsNone(self.check()) self.assertIsNone(self.check(piggy_pay_type="percent", piggy_pay_value=10)) self.assertIsNone(self.check(owner_split_e` (стр. 41)
- `FormulaTailValidatorTests.test_taildef test_tail(self) -> None: self.assertIn("выключены", self.check(owner_split_enabled=False) or "") self.assertIn("выключены", self.check(owner_split_enabled=False, piggy_pay_type` (стр. 49)
- `FormulaTailValidatorTests.test_formula_signature_normalizesdef test_formula_signature_normalizes(self) -> None: from app.money_formula import formula_signature def sign(**kw):` (стр. 56)
- `FormulaTailValidatorTests.signdef sign(**kw): args = { "piggy_pay_type": None, "piggy_pay_value": None, "owner_pay_type": None, "owner_pay_value": None, "owner_split_enabled": None, } args.update(kw) return for` (стр. 59)
- `class FormulaStrictApiTests(_Helpers):` (стр. 75)
- `FormulaStrictApiTests.services_payloaddef services_payload(self) -> list[dict]: from app.database import SessionLocal from app.main import _service_payload from app.models import Service with SessionLocal() as db: retu` (стр. 76)
- `FormulaStrictApiTests.put_servicesdef put_services(self, payload: list[dict]): return self.client.put( "/api/settings/services", headers=self.auth_headers(self.owner_token), json=payload)` (стр. 84)
- `FormulaStrictApiTests.test_save_blocks_tail_formuladef test_save_blocks_tail_formula(self) -> None: self.reset_services() payload = self.services_payload() for item in payload: if item["id"] == "s2": item["ownerSplitEnabled"] = Fal` (стр. 88)
- `FormulaStrictApiTests.test_legacy_tail_formula_does_not_block_other_servicesdef test_legacy_tail_formula_does_not_block_other_services(self) -> None: from app.database import SessionLocal from app.models import Service self.reset_services() self.cfg("s1", ` (стр. 107)
- `FormulaStrictApiTests.test_legacy_tail_formula_cannot_be_changed_to_another_taildef test_legacy_tail_formula_cannot_be_changed_to_another_tail(self) -> None: from app.database import SessionLocal from app.models import Service self.reset_services() self.cfg("s` (стр. 128)
- `FormulaStrictApiTests.test_new_service_with_tail_formula_rejecteddef test_new_service_with_tail_formula_rejected(self) -> None: from app.database import SessionLocal from app.models import Service self.reset_services() payload = self.services_pa` (стр. 154)
- `FormulaStrictApiTests.test_legacy_tail_formula_can_be_fixeddef test_legacy_tail_formula_can_be_fixed(self) -> None: from app.database import SessionLocal from app.models import Service self.reset_services() self.cfg("s1", owner_split_enabl` (стр. 175)
- `FormulaStrictApiTests.test_owners_before_piggy_take_whole_remainderdef test_owners_before_piggy_take_whole_remainder(self) -> None: self.reset_services() self.cfg("s1", piggy_pay_type="percent", piggy_pay_value=10, split_order=["materials", "maste` (стр. 193)
- `FormulaStrictApiTests.test_valid_formulas_distribute_whole_pricedef test_valid_formulas_distribute_whole_price(self) -> None: orders = [[], ["materials", "piggy", "master", "owners"], ["materials", "master", "owners", "piggy"]] piggies = [("", ` (стр. 202)
- `FormulaStrictApiTests.piggy_sumdef piggy_sum(self, booking_id: str) -> int: return int(sum(t["amount"] for t in self.deposits_of(booking_id) if t["type"] == "deposit_24percent"))` (стр. 230)
- `FormulaStrictApiTests.recalcdef recalc(self, dry_run: bool): return self.client.post( f"/api/admin/maintenance/recalc-money?dryRun={'true' if dry_run else 'false'}", headers=self.auth_headers(self.owner_token` (стр. 233)
- `FormulaStrictApiTests.test_recalc_historydef test_recalc_history(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare self.reset_services() booking = self.complete(self.make_booking` (стр. 238)
- `FormulaStrictApiTests.test_recalc_keeps_paid_sharesdef test_recalc_keeps_paid_shares(self) -> None: from app.database import SessionLocal from app.models import OwnerProfitShare self.reset_services() booking = self.complete(self.ma` (стр. 265)
- `FormulaStrictApiTests.test_recalc_refuses_with_tail_formuladef test_recalc_refuses_with_tail_formula(self) -> None: self.reset_services() self.cfg("s2", owner_split_enabled=False) response = self.recalc(True) self.assertEqual(response.stat` (стр. 286)

### backend/tests/test_service_resource_group_validation.py (412 строк)

Классы и функции (25):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 18)
- `class ServiceResourceGroupValidationTests(unittest.TestCase):` (стр. 30)
- `ServiceResourceGroupValidationTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 37)
- `ServiceResourceGroupValidationTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 55)
- `ServiceResourceGroupValidationTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 61)
- `ServiceResourceGroupValidationTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `ServiceResourceGroupValidationTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(respo` (стр. 79)
- `ServiceResourceGroupValidationTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 88)
- `ServiceResourceGroupValidationTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 92)
- `ServiceResourceGroupValidationTests._bootstrap_servicesdef _bootstrap_services(self, owner_token: str) -> list[dict]: bootstrap = self.client.get( "/api/auth/session", headers=self.auth_headers(owner_token) ).json() return bootstrap["s` (стр. 100)
- `ServiceResourceGroupValidationTests._savedef _save(self, owner_token: str, services: list[dict]): return self.client.put( "/api/settings/services", headers=self.auth_headers(owner_token), json=services, )` (стр. 106)
- `ServiceResourceGroupValidationTests._create_expensedef _create_expense(self, token: str, **kw) -> dict: payload = {"title": "Химия", "amount": 1000, "category": "Материалы", "date": self.next_active_date(), "resourceGroup": "wash"}` (стр. 113)
- `ServiceResourceGroupValidationTests._withdrawdef _withdraw(self, token: str, **kw) -> dict: payload = {"resourceGroup": "wash", "materialName": "Плёнка", "materialCost": 1000, "date": self.next_active_date()} payload.update(k` (стр. 121)
- `ServiceResourceGroupValidationTests._tx_by_request_keydef _tx_by_request_key(self, key: str) -> dict: from app.database import SessionLocal from app.models import PiggyBankTransaction with SessionLocal() as db: txn = db.scalar(select(` (стр. 131)
- `ServiceResourceGroupValidationTests.test_expense_group_validation_rejects_garbagedef test_expense_group_validation_rejects_garbage(self) -> None: owner_token = self.login_staff("owner", "owner") response = self._create_expense(owner_token, resourceGroup="foo") ` (стр. 145)
- `ServiceResourceGroupValidationTests.test_general_withdraw_pair_survives_expense_editdef test_general_withdraw_pair_survives_expense_edit(self) -> None: """Баг R5: правка расхода general-снятия удаляла транзакцию копилки.""" from app.database import SessionLocal fr` (стр. 164)
- `ServiceResourceGroupValidationTests.test_pair_follows_group_movesdef test_pair_follows_group_moves(self) -> None: owner_token = self.login_staff("owner", "owner") key = f"r5-{uuid4().hex[:8]}" self._withdraw(owner_token, resourceGroup="wash", ma` (стр. 191)
- `ServiceResourceGroupValidationTests.test_standalone_general_expense_has_no_mirrordef test_standalone_general_expense_has_no_mirror(self) -> None: from app.database import SessionLocal from app.models import PiggyBankTransaction owner_token = self.login_staff("o` (стр. 219)
- `ServiceResourceGroupValidationTests.mirrordef mirror() -> object: with SessionLocal() as db: return db.scalar(select(PiggyBankTransaction).where( PiggyBankTransaction.expense_id == expense_id))` (стр. 228)
- `ServiceResourceGroupValidationTests.test_invalid_resource_group_falls_back_to_categorydef test_invalid_resource_group_falls_back_to_category(self) -> None: owner_token = self.login_staff("owner", "owner") services = self._bootstrap_services(owner_token) services[0][` (стр. 248)
- `ServiceResourceGroupValidationTests.test_valid_resource_group_override_preserveddef test_valid_resource_group_override_preserved(self) -> None: owner_token = self.login_staff("owner", "owner") services = self._bootstrap_services(owner_token) services[0]["categ` (стр. 267)
- `ServiceResourceGroupValidationTests.test_invalid_piggy_target_cleareddef test_invalid_piggy_target_cleared(self) -> None: owner_token = self.login_staff("owner", "owner") services = self._bootstrap_services(owner_token) services[0]["piggyTarget"] = ` (стр. 277)
- `ServiceResourceGroupValidationTests.test_valid_piggy_target_preserveddef test_valid_piggy_target_preserved(self) -> None: owner_token = self.login_staff("owner", "owner") services = self._bootstrap_services(owner_token) services[0]["piggyTarget"] = ` (стр. 286)
- `ServiceResourceGroupValidationTests.test_custom_split_round_trip_via_put_and_money_splitdef test_custom_split_round_trip_via_put_and_money_split(self) -> None: """Кастомный сплит из настроек (путь UI) сохраняется и влияет на сплит. s1: piggy fixed 1500 -> вклад 1500, ` (стр. 295)
- `ServiceResourceGroupValidationTests.test_piggy_target_redirects_main_depositdef test_piggy_target_redirects_main_deposit(self) -> None: """piggy_target перебивает группу вклада основной услуги. s2 (Детейлинг) с piggy_target=wash: deposit_24percent должен л` (стр. 349)

### backend/tests/test_service_settings_guards.py (452 строк)

Классы и функции (33):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 21)
- `class ServiceSettingsGuardsTests(unittest.TestCase):` (стр. 33)
- `ServiceSettingsGuardsTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 34)
- `ServiceSettingsGuardsTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 56)
- `ServiceSettingsGuardsTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password} ) self.assertEqual(respon` (стр. 69)
- `ServiceSettingsGuardsTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 77)
- `ServiceSettingsGuardsTests._servicesdef _services(self, token: str) -> list[dict]: bootstrap = self.client.get( "/api/auth/session", headers=self.auth_headers(token) ).json() return bootstrap["services"]` (стр. 80)
- `ServiceSettingsGuardsTests._savedef _save(self, token: str, services: list[dict]): return self.client.put( "/api/settings/services", headers=self.auth_headers(token), json=services, )` (стр. 86)
- `ServiceSettingsGuardsTests.test_invalid_pay_type_rejected_422def test_invalid_pay_type_rejected_422(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["piggyPayType"] = "banana" response = ` (стр. 93)
- `ServiceSettingsGuardsTests.test_invalid_master_pay_type_rejected_422def test_invalid_master_pay_type_rejected_422(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["masterPayType"] = "rest" respo` (стр. 100)
- `ServiceSettingsGuardsTests.test_percent_clamped_to_100def test_percent_clamped_to_100(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["masterPayType"] = "percent" services[0]["mas` (стр. 107)
- `ServiceSettingsGuardsTests.test_negative_fixed_clamped_to_zerodef test_negative_fixed_clamped_to_zero(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["piggyPayType"] = "fixed" services[0]` (стр. 120)
- `ServiceSettingsGuardsTests.test_negative_price_rejected_422def test_negative_price_rejected_422(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["price"] = -100 response = self._save(to` (стр. 130)
- `ServiceSettingsGuardsTests.test_partial_split_order_completeddef test_partial_split_order_completed(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["splitOrder"] = ["piggy", "master"] re` (стр. 137)
- `ServiceSettingsGuardsTests.test_garbage_split_order_becomes_classicdef test_garbage_split_order_becomes_classic(self) -> None: token = self.login_staff("owner", "owner") services = self._services(token) services[0]["splitOrder"] = ["foo", "bar"] r` (стр. 150)
- `ServiceSettingsGuardsTests.test_lenient_piggy_target_still_cleareddef test_lenient_piggy_target_still_cleared(self) -> None: # Совместимость: мусор в piggyTarget чистится, а не 422. token = self.login_staff("owner", "owner") services = self._serv` (стр. 159)
- `ServiceSettingsGuardsTests._previewdef _preview(self, token: str, service: dict, price: int, percent: float = 30.0) -> dict: response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_hea` (стр. 169)
- `ServiceSettingsGuardsTests.test_preview_matches_canonical_splitdef test_preview_matches_canonical_split(self) -> None: token = self.login_staff("owner", "owner") svc = dict(self._services(token)[0]) svc.update({"masterPayType": "", "piggyPayTy` (стр. 178)
- `ServiceSettingsGuardsTests.test_preview_general_default_zero_and_target_routingdef test_preview_general_default_zero_and_target_routing(self) -> None: token = self.login_staff("owner", "owner") svc = dict(self._services(token)[0]) svc.update({"masterPayType":` (стр. 190)
- `ServiceSettingsGuardsTests.test_preview_clamps_fixed_masterdef test_preview_clamps_fixed_master(self) -> None: token = self.login_staff("owner", "owner") svc = dict(self._services(token)[0]) svc.update({"masterPayType": "fixed", "masterPay` (стр. 201)
- `ServiceSettingsGuardsTests.test_preview_rejects_invalid_servicedef test_preview_rejects_invalid_service(self) -> None: token = self.login_staff("owner", "owner") svc = dict(self._services(token)[0]) svc["piggyPayType"] = "banana" response = se` (стр. 211)
- `ServiceSettingsGuardsTests._wash_draftdef _wash_draft(self, token: str) -> dict: svc = dict(self._services(token)[0]) svc.update({"masterPayType": "", "piggyPayType": "", "ownerPayType": "", "ownerSplitEnabled": True, ` (стр. 222)
- `ServiceSettingsGuardsTests.test_preview_with_add_dopdef test_preview_with_add_dop(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_heade` (стр. 229)
- `ServiceSettingsGuardsTests.test_preview_with_add_and_subtract_dopsdef test_preview_with_add_and_subtract_dops(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=s` (стр. 248)
- `ServiceSettingsGuardsTests.test_preview_with_subtract_dopdef test_preview_with_subtract_dop(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_` (стр. 272)
- `ServiceSettingsGuardsTests.test_preview_with_outsource_dopdef test_preview_with_outsource_dop(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth` (стр. 290)
- `ServiceSettingsGuardsTests.test_preview_with_complaint_penaltydef test_preview_with_complaint_penalty(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.` (стр. 307)
- `ServiceSettingsGuardsTests.test_preview_rejects_bad_dopdef test_preview_rejects_bad_dop(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_he` (стр. 321)
- `ServiceSettingsGuardsTests.test_preview_trace_classicdef test_preview_trace_classic(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_head` (стр. 333)
- `ServiceSettingsGuardsTests.test_preview_trace_pipeline_piggy_firstdef test_preview_trace_pipeline_piggy_first(self) -> None: token = self.login_staff("owner", "owner") svc = self._wash_draft(token) svc["splitOrder"] = ["materials", "piggy", "mast` (стр. 348)
- `ServiceSettingsGuardsTests.test_preview_trace_with_dopdef test_preview_trace_with_dop(self) -> None: token = self.login_staff("owner", "owner") response = self.client.post( "/api/settings/services/split-preview", headers=self.auth_hea` (стр. 364)
- `ServiceSettingsGuardsTests.test_preview_dop_uses_reference_service_settingsdef test_preview_dop_uses_reference_service_settings(self) -> None: from app.database import SessionLocal from app.models import Service token = self.login_staff("owner", "owner") ` (стр. 382)
- `ServiceSettingsGuardsTests.test_snapshot_column_migration_adds_and_rerunsdef test_snapshot_column_migration_adds_and_reruns(self) -> None: import tempfile from pathlib import Path as _Path from sqlalchemy import inspect as sa_inspect from app.database i` (стр. 407)

### backend/tests/test_session_queries.py (418 строк)

Классы и функции (21):

- `databasedef database(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("PYTHON_DOTENV_DISABLED", "1") monkeypatch.delenv("` (стр. 11)
- `add_bookingsdef add_bookings(database, first, count): app, engine = database with Session(engine) as db: for index in range(first, first + count):` (стр. 59)
- `bootstrapdef bootstrap(database, role, actor=None, **options): app, engine = database reads = [] with Session(engine) as db: @event.listens_for(db.connection(), "before_cursor_execute") def` (стр. 78)
- `capturedef capture(conn, cursor, statement, params, context, many): if statement.startswith("SELECT"):` (стр. 83)
- `test_session_queries_do_not_grow_per_completed_bookingdef test_session_queries_do_not_grow_per_completed_booking(database, role): add_bookings(database, 0, 1) first, single = bootstrap(database, role) add_bookings(database, 1, 4) many` (стр. 94)
- `test_client_reads_complaints_only_for_visible_assignmentsdef test_client_reads_complaints_only_for_visible_assignments(database): add_bookings(database, 0, 1) empty, no_bookings = bootstrap(database, "client", "empty") assert not empty.b` (стр. 130)
- `test_extra_worker_sees_adjusted_percent_but_only_own_complaintsdef test_extra_worker_sees_adjusted_percent_but_only_own_complaints(database): add_bookings(database, 0, 1) extra_worker, _ = bootstrap(database, "worker", "other") assert extra_wo` (стр. 142)
- `test_compact_dashboard_keeps_recent_future_and_unresolved_visitsdef test_compact_dashboard_keeps_recent_future_and_unresolved_visits(database, monkeypatch, role): app, engine = database monkeypatch.setattr(app, "_local_today", lambda: date(2026` (стр. 155)
- `test_booking_percent_skips_dates_only_below_thresholddef test_booking_percent_skips_dates_only_below_threshold(database, monkeypatch): from app import complaints calls = [] now = datetime(2026, 3, 5, tzinfo=UTC) monkeypatch.setattr(c` (стр. 187)
- `adjusteddef adjusted(assigned, rows): return complaints.adjusted_booking_percent(assigned, rows, date_value="05.03.2026", time_value="12:00")` (стр. 197)
- `test_booking_history_pages_complete_compact_sessiondef test_booking_history_pages_complete_compact_session(database, monkeypatch, role): app, engine = database monkeypatch.setattr(app, "_local_today", lambda: date(2026, 2, 20)) mon` (стр. 209)
- `test_booking_history_forbids_other_rolesdef test_booking_history_forbids_other_roles(database, role): app, engine = database with Session(engine) as db, pytest.raises(app.HTTPException) as exc: app.get_session_booking_hi` (стр. 249)
- `test_booking_history_rejects_invalid_boundarydef test_booking_history_rejects_invalid_boundary(database, before): app, engine = database with Session(engine) as db, pytest.raises(app.HTTPException) as exc: app.get_session_boo` (стр. 259)
- `test_compact_other_roles_keep_visits_and_payroll_totalsdef test_compact_other_roles_keep_visits_and_payroll_totals(database, role): app, engine = database add_bookings(database, 0, 6) with Session(engine) as db: db.add(app.StockCategor` (стр. 267)
- `payrolldef payroll(data): worker = data.staffProfile if role == "worker" else next(w for w in data.workers if w.id == "worker") return worker.payrollSummary` (стр. 291)
- `test_staff_dashboard_and_scoped_history_cover_full_sessiondef test_staff_dashboard_and_scoped_history_cover_full_session(database, monkeypatch, role, actor): app, engine = database monkeypatch.setattr(app, "_local_today", lambda: date(202` (стр. 307)
- `test_staff_history_and_personal_summary_require_correct_roledef test_staff_history_and_personal_summary_require_correct_role(database, role): app, engine = database session = {"actorId": role, "role": role, "displayName": role} with Session` (стр. 350)
- `test_admin_payroll_preview_keeps_full_totalsdef test_admin_payroll_preview_keeps_full_totals(database, limit): app, engine = database add_bookings(database, 0, 9) session = {"actorId": "admin", "role": "admin"} with Session(` (стр. 363)
- `test_payroll_save_keeps_omitted_shift_rate_and_can_skip_recalculationdef test_payroll_save_keeps_omitted_shift_rate_and_can_skip_recalculation(database, monkeypatch): app, engine = database session = {"actorId": "admin", "role": "admin"} fields = {"` (стр. 379)
- `savedef save(**changes): payload = app.EmployeeSettingPayload(**fields, **changes) result = app.save_admin_worker_payroll( [payload], session_data=session, db=db, include_payroll=False` (стр. 384)
- `test_payroll_orders_by_calendar_date_and_counts_both_formatsdef test_payroll_orders_by_calendar_date_and_counts_both_formats(database): app, engine = database add_bookings(database, 0, 4) with Session(engine) as db: for i, day in enumerate(` (стр. 400)

### backend/tests/test_session_read_only.py (146 строк)

Классы и функции (11):

- `databasedef database(monkeypatch, tmp_path): monkeypatch.setattr("dotenv.load_dotenv", lambda *args, **kwargs: False) monkeypatch.delenv("BACKEND_DATABASE_URL", raising=False) monkeypatch.` (стр. 15)
- `read_dbdef read_db(database): main, engine = database # Сравнение строк до и после GET не поймает INSERT, отменённый при close(). @event.listens_for(engine, "before_cursor_execute") def f` (стр. 48)
- `forbid_writedef forbid_write(conn, cursor, statement, params, context, many): assert statement.lstrip().split()[0].upper() not in {"INSERT", "UPDATE", "DELETE", "REPLACE"}, statement` (стр. 53)
- `session_fordef session_for(role): return {"role": role, "actorId": role, "displayName": role}` (стр. 60)
- `test_staff_queue_releases_connection_and_does_not_delay_clientsdef test_staff_queue_releases_connection_and_does_not_delay_clients(database): main, _ = database async def check():` (стр. 64)
- `checkasync def check(): db = Mock(spec=Session) loop = asyncio.get_running_loop() returned = asyncio.Event() db.rollback.side_effect = lambda: loop.call_soon_threadsafe(returned.set) st` (стр. 67)
- `open_sessionasync def open_session(role): async with enter(request, session_for(role), db) as session: return session["role"]` (стр. 76)
- `test_missing_settings_are_read_without_writesdef test_missing_settings_are_read_without_writes(read_db, role, options): main, db = read_db request = Request({"type": "http", "headers": []}) payload = main.get_session_bootstra` (стр. 102)
- `test_shift_and_content_defaults_do_not_require_writesdef test_shift_and_content_defaults_do_not_require_writes(read_db): main, db = read_db assert main.list_shift_checklists(session_data=session_for("worker"), db=db) == [] assert mai` (стр. 114)
- `test_explicit_worker_settings_and_vehicle_updates_persistdef test_explicit_worker_settings_and_vehicle_updates_persist(database): main, engine = database account = session_for("worker") with Session(engine, expire_on_commit=False) as db:` (стр. 121)
- `test_overdue_bookings_are_still_marked_in_the_databasedef test_overdue_bookings_are_still_marked_in_the_database(database): main, engine = database with Session(engine) as db: db.get(main.Booking, "visit").date = "01.01.2000" db.commi` (стр. 139)

### backend/tests/test_slot_guards.py (574 строк)

Классы и функции (27):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 31)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 43)
- `class SlotGuardTests(unittest.TestCase):` (стр. 47)
- `SlotGuardTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 51)
- `SlotGuardTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 76)
- `SlotGuardTests.shutdown_appdef shutdown_app(self) -> None: for attr in ("client_manager", "client_manager_2"):` (стр. 86)
- `SlotGuardTests.restart_appdef restart_app(self) -> None: self.shutdown_app() reset_app_modules() from app.main import app self.client_manager = TestClient(app) self.client = self.client_manager.__enter__()` (стр. 97)
- `SlotGuardTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 105)
- `SlotGuardTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 119)
- `SlotGuardTests.booking_payloaddef booking_payload(self, time: str, key: str | None = None) -> dict: body: dict = { "clientId": "", "clientName": "Slot Client", "clientPhone": "+7 (999) 222-33-44", "service": "М` (стр. 127)
- `SlotGuardTests.slot_countdef slot_count(self, time: str) -> int: from app.database import SessionLocal from app.models import Booking from sqlalchemy import func, select with SessionLocal() as db: return (` (стр. 149)
- `SlotGuardTests.test_double_submit_same_slot_second_gets_409def test_double_submit_same_slot_second_gets_409(self) -> None: from app.main import app manager_2 = TestClient(app) self.client_manager_2 = manager_2.__enter__() barrier = threadi` (стр. 169)
- `SlotGuardTests.targetdef target(client: TestClient) -> None: try: barrier.wait(timeout=30) response = client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self.booking_payloa` (стр. 178)
- `SlotGuardTests.test_same_op_key_replays_same_bookingdef test_same_op_key_replays_same_booking(self) -> None: key = f"op-{uuid4().hex}" first = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self` (стр. 202)
- `SlotGuardTests.test_different_keys_same_slot_second_gets_409def test_different_keys_same_slot_second_gets_409(self) -> None: first = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self.booking_payload("` (стр. 219)
- `SlotGuardTests.test_update_reschedule_to_busy_slot_gets_409def test_update_reschedule_to_busy_slot_gets_409(self) -> None: first = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self.booking_payload("1` (стр. 234)
- `SlotGuardTests.test_freed_slot_is_reusabledef test_freed_slot_is_reusable(self) -> None: first = self.client.post( "/api/bookings", headers={"Authorization": self.admin_token}, json=self.booking_payload("15:00"), ) self.as` (стр. 254)
- `SlotGuardTests.test_completed_slot_does_not_block_new_bookingdef test_completed_slot_does_not_block_new_booking(self) -> None: # Семантика предиката = app-проверке: история слот не блокирует # (денежная матрица строит сценарии поверх complet` (стр. 274)
- `SlotGuardTests.test_completed_booking_ignores_working_hoursdef test_completed_booking_ignores_working_hours(self) -> None: # Проведение (completed) не ограничено графиком: длинную работу можно # перенести и завершить на любое время. Активн` (стр. 296)
- `SlotGuardTests.test_dirty_data_defers_slot_migrationdef test_dirty_data_defers_slot_migration(self) -> None: from sqlalchemy import select, text from app.database import SessionLocal, engine from app.migrations_extra import upgrade_` (стр. 328)
- `SlotGuardTests.test_expense_double_submit_single_rowdef test_expense_double_submit_single_row(self) -> None: from app.database import SessionLocal from app.models import Expense from sqlalchemy import func, select key = f"op-{uuid4(` (стр. 413)
- `SlotGuardTests.test_income_double_submit_single_rowdef test_income_double_submit_single_row(self) -> None: from app.database import SessionLocal from app.models import Income from sqlalchemy import func, select key = f"op-{uuid4().` (стр. 447)
- `SlotGuardTests.test_manual_stock_writeoff_logs_actual_quantitydef test_manual_stock_writeoff_logs_actual_quantity(self) -> None: headers = {"Authorization": self.admin_token} item = self.client.post("/api/stock-items", headers=headers, json={` (стр. 479)
- `SlotGuardTests.test_stock_writeoff_clamp_preserveddef test_stock_writeoff_clamp_preserved(self) -> None: from app.database import SessionLocal from app.models import StockItem from sqlalchemy import select item = self.client.post(` (стр. 494)
- `SlotGuardTests.test_extra_migrations_registry_orderdef test_extra_migrations_registry_order(self) -> None: from app.database import engine as default_engine from app.runtime_migrations import get_applied_versions, run_startup_migra` (стр. 538)
- `SlotGuardTests.firstdef first() -> str: order.append("m1") return "applied"` (стр. 544)
- `SlotGuardTests.seconddef second() -> str: order.append("m2") return "applied"` (стр. 548)

### backend/tests/test_subtract_fits_net.py (199 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class SubtractFitsNetTests(unittest.TestCase):` (стр. 38)
- `SubtractFitsNetTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 42)
- `SubtractFitsNetTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 64)
- `SubtractFitsNetTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `SubtractFitsNetTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 79)
- `SubtractFitsNetTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = {"admin": self.ADMIN_TG_ID` (стр. 88)
- `SubtractFitsNetTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 102)
- `SubtractFitsNetTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 106)
- `SubtractFitsNetTests.create_bookingdef create_booking(self, price: int) -> dict: response = self.client.post( "/api/bookings", headers=self.auth_headers(self.admin_token), json={ "clientId": "", "clientName": "Subtr` (стр. 114)
- `SubtractFitsNetTests.add_subtractdef add_subtract(self, booking_id: str, price: int): return self.client.post( f"/api/bookings/{booking_id}/additional-services", headers=self.auth_headers(self.admin_token), json={` (стр. 139)
- `SubtractFitsNetTests.test_add_subtract_bigger_than_net_returns_400def test_add_subtract_bigger_than_net_returns_400(self) -> None: booking = self.create_booking(100) response = self.add_subtract(booking["id"], 900) self.assertEqual(response.statu` (стр. 155)
- `SubtractFitsNetTests.test_add_subtract_within_net_worksdef test_add_subtract_within_net_works(self) -> None: booking = self.create_booking(5000) response = self.add_subtract(booking["id"], 900) self.assertEqual(response.status_code, 20` (стр. 161)
- `SubtractFitsNetTests.test_update_subtract_beyond_net_returns_400def test_update_subtract_beyond_net_returns_400(self) -> None: booking = self.create_booking(5000) response = self.add_subtract(booking["id"], 900) self.assertEqual(response.status` (стр. 166)
- `SubtractFitsNetTests.test_piggy_deposits_never_exceed_checkdef test_piggy_deposits_never_exceed_check(self) -> None: booking = self.create_booking(5000) response = self.add_subtract(booking["id"], 900) self.assertEqual(response.status_code` (стр. 178)

### backend/tests/test_upload_security.py (88 строк)

Классы и функции (14):

- `class FakeDb: def __init__(self, *, fail_commit: bool = False) -> None: self.fail_commit = fail_commit self.added = [] s` (стр. 14)
- `FakeDb.__init__def __init__(self, *, fail_commit: bool = False) -> None: self.fail_commit = fail_commit self.added = [] self.rolled_back = False` (стр. 15)
- `FakeDb.adddef add(self, value) -> None: self.added.append(value)` (стр. 20)
- `FakeDb.commitdef commit(self) -> None: if self.fail_commit: raise RuntimeError("db failure")` (стр. 23)
- `FakeDb.rollbackdef rollback(self) -> None: self.rolled_back = True` (стр. 27)
- `FakeDb.getdef get(self, model, key): return None` (стр. 30)
- `uploaddef upload(name: str, content: bytes, content_type: str = "application/octet-stream") -> UploadFile: return UploadFile(file=BytesIO(content), filename=name, headers={"content-type"` (стр. 34)
- `run_uploaddef run_upload(monkeypatch, tmp_path: Path, file: UploadFile, *, limit: int = 1024, fail_commit: bool = False): monkeypatch.setattr(main, "UPLOAD_DIR", tmp_path) monkeypatch.setatt` (стр. 38)
- `test_valid_png_is_saved_with_server_mimedef test_valid_png_is_saved_with_server_mime(monkeypatch, tmp_path) -> None: payload = b"\x89PNG\r\n\x1a\n" + b"valid-image-data" result, db = run_upload(monkeypatch, tmp_path, upl` (стр. 46)
- `test_oversize_upload_is_rejected_and_cleaneddef test_oversize_upload_is_rejected_and_cleaned(monkeypatch, tmp_path) -> None: with pytest.raises(HTTPException) as exc: run_upload(monkeypatch, tmp_path, upload("large.png", b"\` (стр. 57)
- `test_spoofed_extension_is_rejecteddef test_spoofed_extension_is_rejected(monkeypatch, tmp_path) -> None: with pytest.raises(HTTPException) as exc: run_upload(monkeypatch, tmp_path, upload("fake.png", b"GIF89a-conte` (стр. 64)
- `test_svg_is_rejecteddef test_svg_is_rejected(monkeypatch, tmp_path) -> None: with pytest.raises(HTTPException) as exc: run_upload(monkeypatch, tmp_path, upload("image.svg", b"<svg></svg>", "image/svg+` (стр. 71)
- `test_db_failure_removes_final_and_temp_filesdef test_db_failure_removes_final_and_temp_files(monkeypatch, tmp_path) -> None: with pytest.raises(RuntimeError, match="db failure"):` (стр. 78)
- `test_upload_headers_are_safedef test_upload_headers_are_safe() -> None: headers = main._upload_headers("safe.png") assert headers["X-Content-Type-Options"] == "nosniff" assert headers["Content-Disposition"] =` (стр. 84)

### backend/tests/test_v1_gaps.py (247 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 16)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 28)
- `class CoverageGapsTests(unittest.TestCase):` (стр. 32)
- `CoverageGapsTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 37)
- `CoverageGapsTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 60)
- `CoverageGapsTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 66)
- `CoverageGapsTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 75)
- `CoverageGapsTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select mapping = { "admin": self.ADMIN_TG_I` (стр. 84)
- `CoverageGapsTests.test_save_boxes_roundtrip_and_group_scoped_deletedef test_save_boxes_roundtrip_and_group_scoped_delete(self) -> None: first = self.client.put( "/api/settings/boxes", headers={"Authorization": self.admin_token}, json=[ {"id": "b1"` (стр. 101)
- `CoverageGapsTests.test_save_boxes_forbidden_for_workerdef test_save_boxes_forbidden_for_worker(self) -> None: response = self.client.put( "/api/settings/boxes", headers={"Authorization": self.worker_token}, json=[], ) self.assertEqual` (стр. 130)
- `CoverageGapsTests.test_save_schedule_roundtripdef test_save_schedule_roundtrip(self) -> None: response = self.client.put( "/api/settings/schedule", headers={"Authorization": self.owner_token}, json=[ {"dayIndex": 0, "day": "Пн` (стр. 138)
- `CoverageGapsTests.test_submit_contact_accepts_and_escapesdef test_submit_contact_accepts_and_escapes(self) -> None: response = self.client.post( "/api/contact", json={ "name": "<script>alert(1)</script>", "phone": "+7 (999) 123-45-67", "` (стр. 152)
- `CoverageGapsTests.test_penalty_revoke_lifecycledef test_penalty_revoke_lifecycle(self) -> None: created = self.client.post( "/api/penalties", headers={"Authorization": self.owner_token}, json={"workerId": "w1", "title": "Опозда` (стр. 165)
- `CoverageGapsTests.test_piggy_bank_readable_by_ownerdef test_piggy_bank_readable_by_owner(self) -> None: response = self.client.get( "/api/owner/piggy-bank", headers={"Authorization": self.owner_token}, ) self.assertEqual(response.s` (стр. 196)
- `CoverageGapsTests.test_telegram_link_code_generate_and_confirmdef test_telegram_link_code_generate_and_confirm(self) -> None: from app.database import SessionLocal generated = self.client.post( "/api/telegram/link-code", headers={"Authorizati` (стр. 203)
- `CoverageGapsTests.test_owner_salary_detail_readable_by_owner_onlydef test_owner_salary_detail_readable_by_owner_only(self) -> None: forbidden = self.client.get( "/api/owner/owners/salary-detail?period=all", headers={"Authorization": self.worker_` (стр. 230)

### backend/tests/test_wallet_query_budget.py (126 строк)

Классы и функции (10):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 24)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 36)
- `class WalletQueryBudgetTests(unittest.TestCase):` (стр. 40)
- `WalletQueryBudgetTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 43)
- `WalletQueryBudgetTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 64)
- `WalletQueryBudgetTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 70)
- `WalletQueryBudgetTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 79)
- `WalletQueryBudgetTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: staff = d` (стр. 88)
- `WalletQueryBudgetTests.test_wallet_query_count_within_budgetdef test_wallet_query_count_within_budget(self) -> None: from app.database import engine counter = {"count": 0} def before_cursor_execute(conn, cursor, statement, parameters, conte` (стр. 100)
- `WalletQueryBudgetTests.before_cursor_executedef before_cursor_execute(conn, cursor, statement, parameters, context, executemany): counter["count"] += 1` (стр. 105)

### backend/tests/test_worker_additional_services.py (276 строк)

Классы и функции (16):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 25)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 37)
- `class WorkerAdditionalServiceTests(unittest.TestCase):` (стр. 42)
- `WorkerAdditionalServiceTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 48)
- `WorkerAdditionalServiceTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 75)
- `WorkerAdditionalServiceTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: ivan = db` (стр. 92)
- `WorkerAdditionalServiceTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 107)
- `WorkerAdditionalServiceTests._todaydef _today() -> str: # День, когда студия открыта: сид держит воскресенье неактивным, # иначе тесты падают только по воскресеньям. candidate = datetime.now(timezone.utc) while cand` (стр. 111)
- `WorkerAdditionalServiceTests._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" phone = f"+7 (999) 000-{str(uui` (стр. 119)
- `WorkerAdditionalServiceTests._create_bookingdef _create_booking( self, *, main_worker_id: str = "w2", status: str = "new", date: str | None = None,` (стр. 138)
- `WorkerAdditionalServiceTests._add_additional_servicedef _add_additional_service( self, booking_id: str, *, name: str = "Полировка", price: int = 2000, percent: int = 50` (стр. 171)
- `WorkerAdditionalServiceTests._worker_bootstrapdef _worker_bootstrap(self) -> dict: response = self.client.get( "/api/auth/session", headers=self._auth_headers(self.worker_token) ) self.assertEqual(response.status_code, 200, re` (стр. 189)
- `WorkerAdditionalServiceTests.test_worker_sees_booking_with_only_additional_service_in_bootstrapdef test_worker_sees_booking_with_only_additional_service_in_bootstrap(self) -> None: booking_id = self._create_booking(main_worker_id="w2") payload = self._add_additional_service(` (стр. 200)
- `WorkerAdditionalServiceTests.test_worker_without_links_does_not_see_bookingdef test_worker_without_links_does_not_see_booking(self) -> None: booking_id = self._create_booking(main_worker_id="w2") bootstrap = self._worker_bootstrap() ids = {item["id"] for ` (стр. 223)
- `WorkerAdditionalServiceTests.test_worker_salary_detail_includes_additional_service_earningsdef test_worker_salary_detail_includes_additional_service_earnings(self) -> None: booking_id = self._create_booking(main_worker_id="w2", status="completed") self._add_additional_se` (стр. 230)
- `WorkerAdditionalServiceTests.test_creating_additional_service_notifies_assigned_workerdef test_creating_additional_service_notifies_assigned_worker(self) -> None: """При создании доп. услуги назначенному мастеру приходит уведомление (in-app + Telegram), как при назн` (стр. 247)

### backend/tests/test_worker_broadcast.py (295 строк)

Классы и функции (14):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 15)
- `class WorkerBroadcastTests(unittest.TestCase):` (стр. 27)
- `WorkerBroadcastTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 28)
- `WorkerBroadcastTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 47)
- `WorkerBroadcastTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 53)
- `WorkerBroadcastTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 62)
- `WorkerBroadcastTests.login_staffdef login_staff(self, login: str, password: str) -> str: response = self.client.post( "/api/auth/staff/login", json={"login": login, "password": password}, ) self.assertEqual(respo` (стр. 71)
- `WorkerBroadcastTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 80)
- `WorkerBroadcastTests.disable_owner_two_factordef disable_owner_two_factor(self) -> None: from app.database import SessionLocal from app.models import AppSetting with SessionLocal() as db: setting = db.get(AppSetting, "owner_s` (стр. 83)
- `WorkerBroadcastTests.test_owner_broadcast_reaches_all_workers_and_claim_flowdef test_owner_broadcast_reaches_all_workers_and_claim_flow(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") from app.database import` (стр. 94)
- `WorkerBroadcastTests.test_broadcast_forbidden_for_worker_and_emptydef test_broadcast_forbidden_for_worker_and_empty(self) -> None: from app.database import SessionLocal from app.models import StaffUser self.disable_owner_two_factor() owner_token ` (стр. 179)
- `WorkerBroadcastTests.test_list_notifications_returns_only_owndef test_list_notifications_returns_only_own(self) -> None: from app.database import SessionLocal from app.models import StaffUser self.disable_owner_two_factor() owner_token = sel` (стр. 202)
- `WorkerBroadcastTests.test_selective_broadcast_only_chosen_master_gets_itdef test_selective_broadcast_only_chosen_master_gets_it(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") from app.database import Ses` (стр. 243)
- `WorkerBroadcastTests.test_selective_broadcast_rejects_bad_selectiondef test_selective_broadcast_rejects_bad_selection(self) -> None: self.disable_owner_two_factor() owner_token = self.login_staff("owner", "owner") r_empty = self.client.post( "/api` (стр. 275)

### backend/tests/test_worker_calendar.py (276 строк)

Классы и функции (17):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 26)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 38)
- `class WorkerCalendarTests(unittest.TestCase):` (стр. 43)
- `WorkerCalendarTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 49)
- `WorkerCalendarTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `WorkerCalendarTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: ivan = db` (стр. 93)
- `WorkerCalendarTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 108)
- `WorkerCalendarTests._next_active_datedef _next_active_date() -> str: candidate = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 112)
- `WorkerCalendarTests._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" phone = f"+7 (999) 000-{str(uui` (стр. 120)
- `WorkerCalendarTests._create_bookingdef _create_booking(self, *, worker_id: str = "w2", status: str = "new", time: str = "10:00") -> str: client_id, client_phone = self._create_client() response = self.client.post( "` (стр. 139)
- `WorkerCalendarTests.test_worker_sees_own_bookingsdef test_worker_sees_own_bookings(self) -> None: # ivan (w1) видит свои записи (основная услуга) booking_id = self._create_booking(worker_id="w1") response = self.client.get( "/api` (стр. 170)
- `WorkerCalendarTests.test_worker_does_not_see_bookings_of_other_workersdef test_worker_does_not_see_bookings_of_other_workers(self) -> None: # чужие записи (только w2, без участия w1) скрыты booking_id = self._create_booking(worker_id="w2") response =` (стр. 184)
- `WorkerCalendarTests.test_worker_sees_booking_with_only_additional_servicedef test_worker_sees_booking_with_only_additional_service(self) -> None: # запись, где мастер участвует ТОЛЬКО в доп. услуге, видна в календаре booking_id = self._create_booking(wo` (стр. 196)
- `WorkerCalendarTests.test_worker_calendar_omits_sensitive_fieldsdef test_worker_calendar_omits_sensitive_fields(self) -> None: self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/calendar", headers=self._auth_headers(s` (стр. 231)
- `WorkerCalendarTests.test_worker_calendar_excludes_cancelled_bookingsdef test_worker_calendar_excludes_cancelled_bookings(self) -> None: active_id = self._create_booking(worker_id="w1") cancel_response = self.client.patch( f"/api/bookings/{active_id` (стр. 244)
- `WorkerCalendarTests.test_worker_calendar_forbidden_for_ownerdef test_worker_calendar_forbidden_for_owner(self) -> None: response = self.client.get( "/api/worker/calendar", headers=self._auth_headers(self.owner_token), ) self.assertEqual(res` (стр. 263)
- `WorkerCalendarTests.test_worker_calendar_forbidden_without_authdef test_worker_calendar_forbidden_without_auth(self) -> None: response = self.client.get("/api/worker/calendar") self.assertEqual(response.status_code, 401, response.text)` (стр. 270)

### backend/tests/test_worker_calendar_window.py (58 строк)

Классы и функции (3):

- `test_calendar_month_filters_before_loading_and_preserves_assignmentsdef test_calendar_month_filters_before_loading_and_preserves_assignments(db): from app.main import get_worker_calendar_bookings from app.models import AdditionalServiceWorker, Book` (стр. 12)
- `test_calendar_rejects_invalid_monthdef test_calendar_rejects_invalid_month(db, month): from app.main import get_worker_calendar_bookings with pytest.raises(HTTPException) as exc: get_worker_calendar_bookings(fixture` (стр. 45)
- `test_calendar_month_still_requires_workerdef test_calendar_month_still_requires_worker(db): from app.main import get_worker_calendar_bookings with pytest.raises(HTTPException) as exc: get_worker_calendar_bookings({"role":` (стр. 53)

### backend/tests/test_worker_car_search.py (378 строк)

Классы и функции (24):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 27)
- `build_init_datadef build_init_data(telegram_id: str) -> str: """Build Telegram init data that passes insecure validation (no HMAC).""" return urllib.parse.urlencode({"user": json.dumps({"id": int` (стр. 38)
- `class WorkerCarSearchTests(unittest.TestCase):` (стр. 43)
- `WorkerCarSearchTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 49)
- `WorkerCarSearchTests.tearDowndef tearDown(self) -> None: if hasattr(self, "client_manager"):` (стр. 76)
- `WorkerCarSearchTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: ivan = db` (стр. 93)
- `WorkerCarSearchTests._auth_headersdef _auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 108)
- `WorkerCarSearchTests._next_active_datedef _next_active_date() -> str: candidate = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 112)
- `WorkerCarSearchTests._today_labeldef _today_label() -> str: return datetime.now().astimezone().strftime("%d.%m.%Y")` (стр. 121)
- `WorkerCarSearchTests._create_clientdef _create_client(self) -> tuple[str, str]: from app.database import SessionLocal from app.models import Client client_id = f"c-{uuid4().hex[:12]}" phone = f"+7 (999) 000-{str(uui` (стр. 124)
- `WorkerCarSearchTests._create_bookingdef _create_booking(self, *, worker_id: str = "w1", status: str = "new", time: str = "10:00") -> str: client_id, client_phone = self._create_client() response = self.client.post( "` (стр. 143)
- `WorkerCarSearchTests._create_booking_directdef _create_booking_direct( self, *, date: str, plate: str = "M001AA", car: str = "BMW", client_name: str = "Тест Клиент", status: str = "new", worker_id: str = "w1",` (стр. 170)
- `WorkerCarSearchTests.test_worker_searches_by_plate_case_insensitivedef test_worker_searches_by_plate_case_insensitive(self) -> None: booking_id = self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", headers=s` (стр. 231)
- `WorkerCarSearchTests.test_worker_searches_by_plate_with_spaces_and_dashesdef test_worker_searches_by_plate_with_spaces_and_dashes(self) -> None: booking_id = self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", hea` (стр. 243)
- `WorkerCarSearchTests.test_worker_searches_by_car_modeldef test_worker_searches_by_car_model(self) -> None: booking_id = self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", headers=self._auth_hea` (стр. 255)
- `WorkerCarSearchTests.test_worker_searches_by_client_namedef test_worker_searches_by_client_name(self) -> None: booking_id = self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", headers=self._auth_h` (стр. 267)
- `WorkerCarSearchTests.test_worker_search_no_match_returns_empty_listdef test_worker_search_no_match_returns_empty_list(self) -> None: self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", headers=self._auth_hea` (стр. 279)
- `WorkerCarSearchTests.test_worker_search_empty_query_returns_today_onlydef test_worker_search_empty_query_returns_today_only(self) -> None: today_id = self._create_booking_direct(date=self._today_label()) tomorrow = (datetime.now().astimezone() + time` (стр. 290)
- `WorkerCarSearchTests.test_worker_search_respects_date_paramdef test_worker_search_respects_date_param(self) -> None: tomorrow = (datetime.now().astimezone() + timedelta(days=1)).strftime("%d.%m.%Y") future_id = self._create_booking_direct(` (стр. 304)
- `WorkerCarSearchTests.test_worker_search_excludes_cancelleddef test_worker_search_excludes_cancelled(self) -> None: active_id = self._create_booking(worker_id="w1") cancel_response = self.client.patch( f"/api/bookings/{active_id}", headers` (стр. 317)
- `WorkerCarSearchTests.test_worker_search_reports_workers_on_bookingdef test_worker_search_reports_workers_on_booking(self) -> None: self._create_booking(worker_id="w1") response = self.client.get( "/api/worker/cars/search", headers=self._auth_head` (стр. 337)
- `WorkerCarSearchTests.test_worker_search_excludes_other_workers_bookingsdef test_worker_search_excludes_other_workers_bookings(self) -> None: own_id = self._create_booking(worker_id="w1") alien_id = self._create_booking(worker_id="w2", time="11:00") re` (стр. 350)
- `WorkerCarSearchTests.test_worker_search_forbidden_for_ownerdef test_worker_search_forbidden_for_owner(self) -> None: response = self.client.get( "/api/worker/cars/search", headers=self._auth_headers(self.owner_token), params={"q": "M001AA"` (стр. 364)
- `WorkerCarSearchTests.test_worker_search_forbidden_without_authdef test_worker_search_forbidden_without_auth(self) -> None: response = self.client.get("/api/worker/cars/search", params={"q": "M001AA"}) self.assertEqual(response.status_code, 40` (стр. 372)

### backend/tests/test_worker_percent_cap.py (218 строк)

Классы и функции (17):

- `reset_app_modulesdef reset_app_modules() -> None: for name in list(sys.modules):` (стр. 22)
- `build_init_datadef build_init_data(telegram_id: str) -> str: return urllib.parse.urlencode({"user": json.dumps({"id": int(telegram_id)})})` (стр. 34)
- `class WorkerPercentCapTests(unittest.TestCase):` (стр. 38)
- `WorkerPercentCapTests.setUpdef setUp(self) -> None: data_dir = Path(__file__).resolve().parents[1] / "data" data_dir.mkdir(parents=True, exist_ok=True) self.db_path = data_dir / f"test_suite_{uuid4().hex}.sq` (стр. 41)
- `WorkerPercentCapTests.tearDowndef tearDown(self) -> None: self.shutdown_app() reset_app_modules() if self.db_path.exists():` (стр. 62)
- `WorkerPercentCapTests.shutdown_appdef shutdown_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 68)
- `WorkerPercentCapTests.restart_appdef restart_app(self) -> None: if hasattr(self, "client_manager"):` (стр. 77)
- `WorkerPercentCapTests._set_staff_telegram_idsdef _set_staff_telegram_ids(self) -> None: from app.database import SessionLocal from app.models import StaffUser from sqlalchemy import select with SessionLocal() as db: staff = d` (стр. 86)
- `WorkerPercentCapTests.auth_headersdef auth_headers(token: str) -> dict[str, str]: return {"Authorization": token}` (стр. 99)
- `WorkerPercentCapTests.next_active_datedef next_active_date() -> str: candidate = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) for offset in range(1, 8):` (стр. 103)
- `WorkerPercentCapTests.create_bookingdef create_booking(self, workers: list[dict]): return self.client.post( "/api/bookings", headers=self.auth_headers(self.admin_token), json={ "clientId": "", "clientName": "Percent ` (стр. 111)
- `WorkerPercentCapTests.two_hundred_percent_crewdef two_hundred_percent_crew(self) -> list[dict]: return [ {"workerId": "w1", "workerName": "Иван", "percent": 100}, {"workerId": "w2", "workerName": "Пётр", "percent": 100}, ]` (стр. 134)
- `WorkerPercentCapTests.test_create_booking_with_percent_sum_over_100_returns_400def test_create_booking_with_percent_sum_over_100_returns_400(self) -> None: response = self.create_booking(self.two_hundred_percent_crew()) self.assertEqual(response.status_code, ` (стр. 140)
- `WorkerPercentCapTests.test_create_booking_with_percent_sum_100_worksdef test_create_booking_with_percent_sum_100_works(self) -> None: response = self.create_booking([ {"workerId": "w1", "workerName": "Иван", "percent": 60}, {"workerId": "w2", "work` (стр. 145)
- `WorkerPercentCapTests.test_patch_booking_workers_over_100_returns_400def test_patch_booking_workers_over_100_returns_400(self) -> None: response = self.create_booking([ {"workerId": "w1", "workerName": "Иван", "percent": 50}, ]) self.assertEqual(res` (стр. 152)
- `WorkerPercentCapTests.test_add_service_with_percent_sum_over_100_returns_400def test_add_service_with_percent_sum_over_100_returns_400(self) -> None: response = self.create_booking([ {"workerId": "w1", "workerName": "Иван", "percent": 50}, ]) self.assertEq` (стр. 165)
- `WorkerPercentCapTests.test_update_service_workers_over_100_returns_400def test_update_service_workers_over_100_returns_400(self) -> None: response = self.create_booking([ {"workerId": "w1", "workerName": "Иван", "percent": 50}, ]) self.assertEqual(re` (стр. 187)

### backend/tests/test_worker_search_queries.py (127 строк)

Классы и функции (7):

- `dbdef db(monkeypatch, tmp_path): monkeypatch.setattr(dotenv, "load_dotenv", lambda *args, **kwargs: False) monkeypatch.setenv("PERSISTENT_DATA_DIR", str(tmp_path)) monkeypatch.setenv` (стр. 17)
- `_visitdef _visit(i, *, worker="w1", car="Волга", day=DAY, **values): from app.models import Booking, BookingWorker return Booking( id=f"b{i}", client_id="c", client_name="Алёна", client_` (стр. 40)
- `_record_queriesdef _record_queries(db): from app.models import Booking queries, loaded = [], [] @event.listens_for(db.get_bind(), "before_cursor_execute") def statement(conn, cursor, sql, paramet` (стр. 54)
- `statementdef statement(conn, cursor, sql, parameters, context, executemany): if sql.lstrip().upper().startswith("SELECT"):` (стр. 60)
- `trackdef track(session, instance): if isinstance(instance, Booking):` (стр. 65)
- `test_search_loads_only_first_50_matches_after_nonmatching_batchdef test_search_loads_only_first_50_matches_after_nonmatching_batch(db): from app.main import search_worker_cars # При сортировке по убыванию первые 520 визитов не подходят. db.add` (стр. 72)
- `test_search_and_calendar_share_permissions_and_additional_servicesdef test_search_and_calendar_share_permissions_and_additional_services(db): from app.main import get_worker_calendar_bookings, search_worker_cars from app.models import AdditionalS` (стр. 95)

### backend/tests/test_xlsx_neutralization.py (70 строк)

Классы и функции (4):

- `class XlsxNeutralizationTests(unittest.TestCase):` (стр. 19)
- `XlsxNeutralizationTests.test_helper_prefixes_dangerous_leadsdef test_helper_prefixes_dangerous_leads(self) -> None: from app.exports import _neutralize_xlsx_value for dangerous in ( "=1+1", "=HYPERLINK(\"http://evil\",\"x\")", "+cmd", "-2+3` (стр. 20)
- `XlsxNeutralizationTests.test_helper_leaves_safe_values_alonedef test_helper_leaves_safe_values_alone(self) -> None: from app.exports import _neutralize_xlsx_value self.assertEqual(_neutralize_xlsx_value("Мойка"), "Мойка") self.assertEqual(_` (стр. 37)
- `XlsxNeutralizationTests.test_append_sheet_roundtrip_neutralizesdef test_append_sheet_roundtrip_neutralizes(self) -> None: from openpyxl import Workbook, load_workbook from app.exports import _append_sheet workbook = Workbook() workbook.remove(` (стр. 46)

## Frontend — CRM-минапп (frontend/src)

### frontend/src/app/api.test.ts (44 строк)

- `garble` (стр. 4) — локальный
- `respond` (стр. 8) — локальный
- `data` (стр. 17) — локальный
- `name` (стр. 26) — локальный
- `key` (стр. 27) — локальный
- `price` (стр. 28) — локальный
- `brokenPrice` (стр. 29) — локальный
- `key` (стр. 35) — локальный

### frontend/src/app/api.ts (432 строк)

- `API_BASE_URL` (стр. 1) — локальный
- `getInitData` (стр. 78) — локальный
- `fromTelegram` (стр. 79) — локальный
- `MOJIBAKE_ENCODINGS` (стр. 90) — локальный
- `encodeMapCache` (стр. 92) — локальный
- `getEncodeMap` (стр. 93) — локальный
- `cached` (стр. 94) — локальный
- `map` (стр. 96) — локальный
- `bytes` (стр. 98) — локальный
- `chars` (стр. 100) — локальный
- `ch` (стр. 102) — локальный
- `ch` (стр. 107) — локальный
- `encodeWith` (стр. 114) — локальный
- `map` (стр. 115) — локальный
- `out` (стр. 116) — локальный
- `b` (стр. 119) — локальный
- `decodeUtf8Strict` (стр. 135) — локальный
- `cyrCount` (стр. 143) — локальный
- `m` (стр. 144) — локальный
- `looksLikeFixedMojibake` (стр. 153) — локальный
- `repairStep` (стр. 163) — локальный
- `variants` (стр. 164) — локальный
- `bytes` (стр. 169) — локальный
- `fixed` (стр. 171) — локальный
- `repairMojibake` (стр. 182) — локальный
- `step` (стр. 186) — локальный
- `repairNested` (стр. 193) — локальный
- `cache` (стр. 196) — локальный
- `fix` (стр. 197) — локальный
- `cached` (стр. 199) — локальный
- `fixed` (стр. 201) — локальный
- `visit` (стр. 208) — локальный
- `fixed` (стр. 212) — локальный
- `obj` (стр. 216) — локальный
- `fixed` (стр. 221) — локальный
- `getErrorDetail` (стр. 231) — локальный
- `payload` (стр. 234) — локальный
- `messages` (стр. 238) — локальный
- `field` (стр. 239) — локальный
- `msg` (стр. 240) — локальный
- `getDownloadFileName` (стр. 250) — локальный
- `disposition` (стр. 251) — локальный
- `utf8Match` (стр. 252) — локальный
- `plainMatch` (стр. 260) — локальный
- `raw` (стр. 262) — локальный
- `getTelegramWebApp` (стр. 273)
- `getTelegramInitData` (стр. 277)
- `setupTelegramWebApp` (стр. 290)
- `tg` (стр. 291) — локальный
- `isDark` (стр. 312) — локальный
- `isInsideTelegram` (стр. 318)
- `apiRequest` (стр. 322)
- `initData` (стр. 329) — локальный
- `response` (стр. 334) — локальный
- `detail` (стр. 342) — локальный
- `raw` (стр. 365) — локальный
- `apiDownload` (стр. 369)
- `initData` (стр. 371) — локальный
- `response` (стр. 376) — локальный
- `fileName` (стр. 385) — локальный
- `blob` (стр. 386) — локальный
- `objectUrl` (стр. 387) — локальный
- `anchor` (стр. 388) — локальный
- `apiUploadFile` (стр. 398)
- `initData` (стр. 399) — локальный
- `formData` (стр. 400) — локальный
- `response` (стр. 402) — локальный
- `uploaded` (стр. 410) — локальный
- `apiBlobUrl` (стр. 414)
- `initData` (стр. 416) — локальный
- `response` (стр. 421) — локальный
- `blob` (стр. 430) — локальный

### frontend/src/app/App.tsx (513 строк)

- `LandingPage` (стр. 36) — локальный
- `WorksPage` (стр. 37) — локальный
- `ConsentDialog` (стр. 38) — локальный
- `ClientApp` (стр. 39) — локальный
- `AdminApp` (стр. 40) — локальный
- `WorkerApp` (стр. 41) — локальный
- `OwnerApp` (стр. 42) — локальный
- `WelcomeScreen` (стр. 53) — локальный
- `bg` (стр. 73) — локальный
- `text` (стр. 74) — локальный
- `sub` (стр. 75) — локальный
- `primary` (стр. 76) — локальный
- `glass` (стр. 77) — локальный
- `inputCls` (стр. 80) — локальный
- `validate` (стр. 82) — локальный
- `nameError` (стр. 84) — локальный
- `carError` (стр. 85) — локальный
- `plateError` (стр. 86) — локальный
- `handleClientSubmit` (стр. 95) — локальный
- `message` (стр. 106) — локальный
- `handleStaffLink` (стр. 111) — локальный
- `message` (стр. 117) — локальный
- `navRef` (стр. 122) — локальный
- `handleBack` (стр. 125) — локальный
- `AppContent` (стр. 399) — локальный
- `fallback` (стр. 401) — локальный
- `SignedInApp` (стр. 413) — локальный
- `usePath` (стр. 482) — локальный
- `onPopState` (стр. 485) — локальный
- `App` (стр. 492)
- `path` (стр. 494) — локальный

### frontend/src/app/components/admin/AdminApp.tsx (3097 строк)

- `AdminPayrollPage` (стр. 52) — локальный
- `AdminStatsPage` (стр. 53) — локальный
- `AdminClientsPage` (стр. 54) — локальный
- `AdminStockPage` (стр. 55) — локальный
- `AdminEmployeesPage` (стр. 56) — локальный
- `STOCK_UNITS` (стр. 81) — локальный
- `isDetailingService` (стр. 82) — локальный
- `serviceResourceGroup` (стр. 86) — локальный
- `hasManualScheduling` (стр. 90) — локальный
- `bookingBoxesForService` (стр. 94) — локальный
- `bookingLocationLabel` (стр. 102) — локальный
- `parseBookingMinutes` (стр. 106) — локальный
- `match` (стр. 107) — локальный
- `hours` (стр. 109) — локальный
- `minutes` (стр. 110) — локальный
- `bookingBlocksBox` (стр. 115) — локальный
- `nextStart` (стр. 118) — локальный
- `existingStart` (стр. 119) — локальный
- `nextEnd` (стр. 121) — локальный
- `existingEnd` (стр. 122) — локальный
- `pickDefaultBookingBox` (стр. 126) — локальный
- `resourceGroup` (стр. 135) — локальный
- `preferred` (стр. 136) — локальный
- `fallback` (стр. 137) — локальный
- `candidates` (стр. 138) — локальный
- `bookingStatusRequiresScheduledSlot` (стр. 143) — локальный
- `numberInputValue` (стр. 147) — локальный
- `numberFromInput` (стр. 151) — локальный
- `toISODate` (стр. 155) — локальный
- `parsed` (стр. 156) — локальный
- `y` (стр. 158) — локальный
- `m` (стр. 159) — локальный
- `d` (стр. 160) — локальный
- `TIME_SLOTS` (стр. 164) — локальный
- `h` (стр. 165) — локальный
- `m` (стр. 166) — локальный
- `formatSlotMinutesLabel` (стр. 170) — локальный
- `safe` (стр. 171) — локальный
- `dayShift` (стр. 172) — локальный
- `minutesOfDay` (стр. 173) — локальный
- `label` (стр. 174) — локальный
- `AdminApp` (стр. 178)
- `outsourcersApi` (стр. 255) — локальный
- `masterWorkers` (стр. 293) — локальный
- `newBookingClient` (стр. 298) — локальный
- `newBookingNote` (стр. 302) — локальный
- `newBookingClientVehicles` (стр. 303) — локальный
- `client` (стр. 304) — локальный
- `clientNameQuery` (стр. 309) — локальный
- `matchingClients` (стр. 310) — локальный
- `newMaterials` (стр. 314) — локальный
- `editMaterials` (стр. 318) — локальный
- `selectedService` (стр. 328) — локальный
- `defaultBoxForService` (стр. 346) — локальный
- `settingsBoxes` (стр. 358) — локальный
- `bookingFormBoxes` (стр. 359) — локальный
- `editBookingBoxes` (стр. 360) — локальный
- `newBookingLocationLabel` (стр. 363) — локальный
- `editBookingLocationLabel` (стр. 364) — локальный
- `modalMaxHeight` (стр. 373) — локальный
- `vv` (стр. 377) — локальный
- `handler` (стр. 379) — локальный
- `el` (стр. 380) — локальный
- `staffRoleTitle` (стр. 387) — локальный
- `staffNotificationsRole` (стр. 388) — локальный
- `adminNotifications` (стр. 389) — локальный
- `unreadCount` (стр. 394) — локальный
- `calendar` (стр. 395) — локальный
- `glass` (стр. 420) — локальный
- `bg` (стр. 421) — локальный
- `text` (стр. 422) — локальный
- `sub` (стр. 423) — локальный
- `primary` (стр. 424) — локальный
- `accent` (стр. 425) — локальный
- `surface` (стр. 426) — локальный
- `inputCls` (стр. 427) — локальный
- `selectCls` (стр. 428) — локальный
- `timeToMinutes` (стр. 429) — локальный
- `match` (стр. 430) — локальный
- `hours` (стр. 432) — локальный
- `minutes` (стр. 433) — локальный
- `scheduleSummary` (стр. 438) — локальный
- `handleStatusChange` (стр. 439) — локальный
- `target` (стр. 440) — локальный
- `statusNeedsSlot` (стр. 441) — локальный
- `handleCreateClient` (стр. 461) — локальный
- `nameError` (стр. 463) — локальный
- `phoneError` (стр. 467) — локальный
- `carError` (стр. 471) — локальный
- `plateError` (стр. 475) — локальный
- `validateClientName` (стр. 504) — локальный
- `validateClientPhone` (стр. 508) — локальный
- `validateBookingDate` (стр. 512) — локальный
- `parsedDate` (стр. 514) — локальный
- `scheduleDay` (стр. 519) — локальный
- `normalizedTime` (стр. 524) — локальный
- `slotStart` (стр. 525) — локальный
- `openMinutes` (стр. 534) — локальный
- `closeMinutes` (стр. 535) — локальный
- `slotEnd` (стр. 536) — локальный
- `validateBookingDateForEdit` (стр. 549) — локальный
- `parsedDate` (стр. 551) — локальный
- `scheduleDay` (стр. 556) — локальный
- `normalizedTime` (стр. 561) — локальный
- `slotStart` (стр. 562) — локальный
- `openMinutes` (стр. 568) — локальный
- `closeMinutes` (стр. 569) — локальный
- `slotEnd` (стр. 570) — локальный
- `validateBookingDateTimeFormat` (стр. 582) — локальный
- `parsedDate` (стр. 584) — локальный
- `validateNewBookingForm` (стр. 597) — локальный
- `selectedService` (стр. 599) — локальный
- `nameError` (стр. 601) — локальный
- `phoneError` (стр. 605) — локальный
- `carError` (стр. 609) — локальный
- `plateError` (стр. 613) — локальный
- `hasDate` (стр. 616) — локальный
- `hasTime` (стр. 617) — локальный
- `requiresScheduledSlot` (стр. 618) — локальный
- `validation` (стр. 635) — локальный
- `resetNewBookingDraft` (стр. 645) — локальный
- `openNewBookingModal` (стр. 677) — локальный
- `openAdditionalServiceModal` (стр. 682) — локальный
- `openNewBookingForClient` (стр. 691) — локальный
- `historyDate` (стр. 693) — локальный
- `clientVehicles` (стр. 695) — локальный
- `mainVehicle` (стр. 697) — локальный
- `hasPriorVisits` (стр. 698) — локальный
- `closeNewBookingModal` (стр. 715) — локальный
- `handleAddService` (стр. 720) — локальный
- `svc` (стр. 725) — локальный
- `workersList` (стр. 727) — локальный
- `worker` (стр. 728) — локальный
- `updatedBooking` (стр. 731) — локальный
- `handleRemoveService` (стр. 752) — локальный
- `handleCreateServiceFromQuery` (стр. 756) — локальный
- `name` (стр. 757) — локальный
- `createDraftId` (стр. 758) — локальный
- `newId` (стр. 759) — локальный
- `handleOpenEditAsvc` (стр. 787) — локальный
- `handleSaveEditAsvc` (стр. 795) — локальный
- `workersList` (стр. 801) — локальный
- `worker` (стр. 802) — локальный
- `updatedBooking` (стр. 805) — локальный
- `closeAddServiceModal` (стр. 823) — локальный
- `openEditModal` (стр. 829) — локальный
- `handleSaveEditedBooking` (стр. 853) — локальный
- `editServiceId` (стр. 855) — локальный
- `detailingBooking` (стр. 856) — локальный
- `requiresScheduledSlot` (стр. 857) — локальный
- `statusNeedsSlot` (стр. 859) — локальный
- `slotChanged` (стр. 860) — локальный
- `validationErrors` (стр. 862) — локальный
- `normalizedEditMaterials` (стр. 877) — локальный
- `handleCancelBooking` (стр. 929) — локальный
- `name` (стр. 932) — локальный
- `picked` (стр. 933) — локальный
- `handleAssignWorkers` (стр. 944) — локальный
- `updatedWorkers` (стр. 946) — локальный
- `w` (стр. 947) — локальный
- `handleSaveNewBooking` (стр. 955) — локальный
- `effectiveStatus` (стр. 958) — локальный
- `svc` (стр. 965) — локальный
- `normalizedClientName` (стр. 966) — локальный
- `normalizedCar` (стр. 967) — локальный
- `normalizedPlate` (стр. 968) — локальный
- `hasDateTime` (стр. 969) — локальный
- `parsedDate` (стр. 970) — локальный
- `outsourceProblem` (стр. 976) — локальный
- `clientLabel` (стр. 988) — локальный
- `carLabel` (стр. 989) — локальный
- `createdWorkers` (стр. 990) — локальный
- `worker` (стр. 991) — локальный
- `normalizedDate` (стр. 1000) — локальный
- `requestScheduleLabel` (стр. 1034) — локальный
- `handleSaveSettings` (стр. 1051) — локальный
- `handleGenerateTelegramCode` (стр. 1087) — локальный
- `openCompleteModal` (стр. 1091) — локальный
- `handleCompleteBooking` (стр. 1100) — локальный
- `normalizedAmount` (стр. 1102) — локальный
- `nextNote` (стр. 1107) — локальный
- `nextPrice` (стр. 1108) — локальный
- `totalPercent` (стр. 1131) — локальный
- `totalNewBookingPercent` (стр. 1132) — локальный
- `nextRole` (стр. 1148) — локальный
- `isActive` (стр. 1321) — локальный
- `earned` (стр. 1476) — локальный
- `earned` (стр. 1500) — локальный
- `additionalTotal` (стр. 1522) — локальный
- `legacyServicesTotal` (стр. 1523) — локальный
- `baseServicePrice` (стр. 1524) — локальный
- `live` (стр. 1558) — локальный
- `updated` (стр. 1573) — локальный
- `_isFixed` (стр. 1589) — локальный
- `_addTotal` (стр. 1608) — локальный
- `_legacyTotal` (стр. 1609) — локальный
- `_base` (стр. 1610) — локальный
- `_svc` (стр. 1611) — локальный
- `_earned` (стр. 1612) — локальный
- `svc` (стр. 1673) — локальный

### frontend/src/app/components/admin/adminPayroll.test.ts (41 строк)

- `setting` (стр. 12) — локальный
- `draft` (стр. 18) — локальный

### frontend/src/app/components/admin/adminPayroll.ts (25 строк)

- `adminPayrollSetting` (стр. 9)
- `adminPayrollPath` (стр. 22)
- `path` (стр. 23) — локальный

### frontend/src/app/components/admin/bookingStats.test.ts (61 строк)

- `services` (стр. 5) — локальный
- `workers` (стр. 9) — локальный
- `bookings` (стр. 15) — локальный
- `result` (стр. 42) — локальный

### frontend/src/app/components/admin/bookingStats.ts (102 строк)

- `bookingsSince` (стр. 5)
- `dates` (стр. 7) — локальный
- `parsed` (стр. 10) — локальный
- `payoutBase` (стр. 18) — локальный
- `extras` (стр. 19) — локальный
- `legacy` (стр. 22) — локальный
- `summarizeBookings` (стр. 26)
- `payments` (стр. 28) — локальный
- `serviceTotals` (стр. 29) — локальный
- `workerTotals` (стр. 30) — локальный
- `referrals` (стр. 31) — локальный
- `revenueByDate` (стр. 32) — локальный
- `hours` (стр. 33) — локальный
- `fixedServices` (стр. 34) — локальный
- `hour` (стр. 43) — локальный
- `service` (стр. 47) — локальный
- `name` (стр. 50) — локальный
- `referral` (стр. 51) — локальный
- `key` (стр. 62) — локальный
- `fixed` (стр. 66) — локальный
- `base` (стр. 67) — локальный
- `seen` (стр. 68) — локальный
- `totals` (стр. 72) — локальный
- `byService` (стр. 82) — локальный
- `totals` (стр. 83) — локальный
- `workerStats` (стр. 86) — локальный
- `referralStats` (стр. 90) — локальный
- `hourData` (стр. 91) — локальный

### frontend/src/app/components/admin/ContentEditor.tsx (441 строк)

- `API_BASE` (стр. 22) — локальный
- `ImageUploader` (стр. 24) — локальный
- `inputRef` (стр. 26) — локальный
- `handleFile` (стр. 28) — локальный
- `file` (стр. 29) — локальный
- `result` (стр. 33) — локальный
- `src` (стр. 43) — локальный
- `ContentEditor` (стр. 91)
- `handleSave` (стр. 103) — локальный
- `updateHero` (стр. 117) — локальный
- `updateStat` (стр. 121) — локальный
- `updateAbout` (стр. 128) — локальный
- `updateService` (стр. 132) — локальный
- `addService` (стр. 139) — локальный
- `removeService` (стр. 143) — локальный
- `addFeature` (стр. 147) — локальный
- `updateFeature` (стр. 154) — локальный
- `removeFeature` (стр. 161) — локальный
- `updateWork` (стр. 168) — локальный
- `addWork` (стр. 175) — локальный
- `removeWork` (стр. 179) — локальный
- `next` (стр. 304) — локальный
- `q` (стр. 332) — локальный
- `matchesQuery` (стр. 333) — локальный
- `q` (стр. 381) — локальный

### frontend/src/app/components/admin/screens/AdminCalendarDayScreen.tsx (439 строк)

- `EASE` (стр. 21) — локальный
- `OTHER_PAGE_SIZE` (стр. 22) — локальный
- `AnimatedNumber` (стр. 45) — локальный
- `motionValue` (стр. 46) — локальный
- `controls` (стр. 52) — локальный
- `AdminCalendarDayScreen` (стр. 78)
- `sub` (стр. 91) — локальный
- `searching` (стр. 96) — локальный
- `visibleToday` (стр. 97) — локальный
- `visibleOther` (стр. 98) — локальный
- `inProgress` (стр. 99) — локальный
- `pending` (стр. 100) — локальный
- `completed` (стр. 101) — локальный
- `unassigned` (стр. 102) — локальный
- `dayProgress` (стр. 104) — локальный
- `nextPending` (стр. 105) — локальный
- `DayBookingCard` (стр. 325) — локальный
- `sub` (стр. 334) — локальный
- `fixed` (стр. 335) — локальный
- `OtherBookingRow` (стр. 385) — локальный
- `sub` (стр. 386) — локальный
- `mainServiceBasePrice` (стр. 424) — локальный
- `additionalAddTotal` (стр. 425) — локальный
- `legacyTotal` (стр. 429) — локальный
- `formatWorkerPay` (стр. 433) — локальный
- `percent` (стр. 436) — локальный
- `earned` (стр. 437) — локальный

### frontend/src/app/components/admin/screens/AdminClientsPage.tsx (623 строк)

- `normalizePhoneSearchValue` (стр. 24) — локальный
- `glass` (стр. 42) — локальный
- `sub` (стр. 43) — локальный
- `incompleteDot` (стр. 44) — локальный
- `ClientRow` (стр. 48) — локальный
- `spent` (стр. 54) — локальный
- `last` (стр. 55) — локальный
- `displayName` (стр. 56) — локальный
- `phone` (стр. 57) — локальный
- `paymentLabel` (стр. 126) — локальный
- `base` (стр. 127) — локальный
- `AdminClientsPage` (стр. 136)
- `clientHistories` (стр. 141) — локальный
- `selectedClient` (стр. 155) — локальный
- `selectClient` (стр. 162) — локальный
- `filteredClients` (стр. 167) — локальный
- `query` (стр. 170) — локальный
- `query` (стр. 174) — локальный
- `query` (стр. 177) — локальный
- `selectedHistory` (стр. 185) — локальный
- `selectedClientBookings` (стр. 186) — локальный
- `selectedClientFilteredBookings` (стр. 187) — локальный
- `selectedClientVehicles` (стр. 191) — локальный
- `handleCreateSubmit` (стр. 197) — локальный
- `nameError` (стр. 199) — локальный
- `phoneError` (стр. 202) — локальный
- `carError` (стр. 206) — локальный
- `plateError` (стр. 210) — локальный
- `created` (стр. 217) — локальный
- `selectCls` (стр. 237) — локальный
- `draft` (стр. 328) — локальный
- `setDraft` (стр. 334) — локальный
- `isIncomplete` (стр. 336) — локальный
- `BookingHistoryCard` (стр. 572) — локальный
- `sub` (стр. 573) — локальный

### frontend/src/app/components/admin/screens/AdminEmployeesPage.tsx (252 строк)

- `EASE` (стр. 15) — локальный
- `toEmployeeSetting` (стр. 17) — локальный
- `AdminEmployeesPage` (стр. 30)
- `sub` (стр. 35) — локальный
- `totals` (стр. 46) — локальный
- `filtered` (стр. 48) — локальный
- `q` (стр. 49) — локальный
- `activeCount` (стр. 54) — локальный
- `patchMaster` (стр. 56) — локальный
- `handleSave` (стр. 61) — локальный
- `summary` (стр. 130) — локальный
- `raw` (стр. 170) — локальный
- `n` (стр. 172) — локальный

### frontend/src/app/components/admin/screens/AdminPayrollPage.tsx (401 строк)

- `isWriteOffNote` (стр. 22) — локальный
- `payrollKindLabel` (стр. 23) — локальный
- `AdminPayrollPage` (стр. 34)
- `editWorker` (стр. 51) — локальный
- `handleSaveSettings` (стр. 59) — локальный
- `setting` (стр. 67) — локальный
- `handleCreatePayrollEntry` (стр. 82) — локальный
- `draft` (стр. 83) — локальный
- `amount` (стр. 84) — локальный
- `liveWorker` (стр. 87) — локальный
- `rawNote` (стр. 97) — локальный
- `noteToSend` (стр. 98) — локальный
- `glass` (стр. 123) — локальный
- `sub` (стр. 124) — локальный
- `selectCls` (стр. 127) — локальный
- `worker` (стр. 184) — локальный
- `payrollSummary` (стр. 185) — локальный
- `r` (стр. 230) — локальный
- `n` (стр. 235) — локальный

### frontend/src/app/components/admin/screens/AdminStatsPage.tsx (308 строк)

- `periodStart` (стр. 38) — локальный
- `now` (стр. 39) — локальный
- `d` (стр. 43) — локальный
- `d` (стр. 48) — локальный
- `AdminStatsPage` (стр. 61)
- `start` (стр. 64) — локальный
- `firstLoaded` (стр. 65) — локальный
- `AdminPeriodStats` (стр. 88) — локальный
- `todayLabel` (стр. 91) — локальный
- `filtered` (стр. 92) — локальный
- `todayCount` (стр. 93) — локальный
- `hoursDate` (стр. 94) — локальный
- `completed` (стр. 99) — локальный
- `avgCheck` (стр. 100) — локальный
- `conversionRate` (стр. 101) — локальный
- `byStatus` (стр. 103) — локальный
- `byPayment` (стр. 106) — локальный
- `revenueData` (стр. 113) — локальный
- `glass` (стр. 121) — локальный
- `sub` (стр. 122) — локальный
- `tooltipStyle` (стр. 123) — локальный
- `maxRevenue` (стр. 199) — локальный
- `palette` (стр. 244) — локальный
- `palette` (стр. 253) — локальный
- `total` (стр. 254) — локальный
- `pct` (стр. 255) — локальный

### frontend/src/app/components/admin/screens/AdminStockPage.tsx (745 строк)

- `STOCK_UNITS` (стр. 7) — локальный
- `buildCategoryTree` (стр. 26) — локальный
- `map` (стр. 27) — локальный
- `node` (стр. 31) — локальный
- `sortRec` (стр. 38) — локальный
- `flattenCategories` (стр. 46) — локальный
- `tree` (стр. 47) — локальный
- `dfs` (стр. 49) — локальный
- `getDescendantIds` (стр. 59) — локальный
- `map` (стр. 60) — локальный
- `result` (стр. 66) — локальный
- `queue` (стр. 67) — локальный
- `visited` (стр. 68) — локальный
- `cur` (стр. 70) — локальный
- `children` (стр. 73) — локальный
- `collectSubtreeItemIds` (стр. 82) — локальный
- `ids` (стр. 83) — локальный
- `desc` (стр. 84) — локальный
- `AdminStockPage` (стр. 95)
- `categoryTree` (стр. 128) — локальный
- `flattenedForSelect` (стр. 129) — локальный
- `handleAddStock` (стр. 137) — локальный
- `qty` (стр. 139) — локальный
- `rawPrice` (стр. 140) — локальный
- `unitPrice` (стр. 141) — локальный
- `selectedCat` (стр. 142) — локальный
- `handleWriteOff` (стр. 149) — локальный
- `qty` (стр. 151) — локальный
- `glass` (стр. 169) — локальный
- `sub` (стр. 170) — локальный
- `selectCls` (стр. 173) — локальный
- `renderStockTree` (стр. 176) — локальный
- `allIds` (стр. 178) — локальный
- `subtreeItems` (стр. 180) — локальный
- `childContent` (стр. 186) — локальный
- `hasVisibleChild` (стр. 188) — локальный
- `cid` (стр. 189) — локальный
- `directItems` (стр. 203) — локальный
- `low` (стр. 218) — локальный
- `itemCatName` (стр. 220) — локальный
- `cat` (стр. 222) — локальный
- `renderCategoryManagerTree` (стр. 289) — локальный
- `descendantCount` (стр. 291) — локальный
- `withoutCat` (стр. 412) — локальный
- `low` (стр. 424) — локальный
- `cat` (стр. 540) — локальный
- `InlineRename` (стр. 715) — локальный

### frontend/src/app/components/admin/settings-sections/AdminSettingsSections.tsx (1025 строк)

- `SERVICE_TYPE_OPTIONS` (стр. 8) — локальный
- `adminServiceResourceGroupForCategory` (стр. 14) — локальный
- `numberInputValue` (стр. 18) — локальный
- `numberFromInput` (стр. 22) — локальный
- `formatFixedMasterAmount` (стр. 26) — локальный
- `SectionShell` (стр. 34) — локальный
- `sub` (стр. 45) — локальный
- `Toggle` (стр. 60)
- `SettingsSaveButton` (стр. 84)
- `glassCls` (стр. 107) — локальный
- `subCls` (стр. 108) — локальный
- `AttendanceSectionShell` (стр. 113)
- `BoxesSection` (стр. 128)
- `ScheduleSection` (стр. 166)
- `NotificationsSection` (стр. 215)
- `ProfileSection` (стр. 252)
- `MASTER_PAY_OPTIONS` (стр. 329) — локальный
- `PIGGY_PAY_OPTIONS` (стр. 335) — локальный
- `PIGGY_TARGET_OPTIONS` (стр. 343) — локальный
- `OWNER_PAY_OPTIONS` (стр. 350) — локальный
- `splitOrderPresetKey` (стр. 361) — локальный
- `norm` (стр. 362) — локальный
- `clampPercentInput` (стр. 366) — локальный
- `n` (стр. 368) — локальный
- `clampMoneyInput` (стр. 373) — локальный
- `n` (стр. 375) — локальный
- `splitSummary` (стр. 390) — локальный
- `master` (стр. 391) — локальный
- `rg` (стр. 394) — локальный
- `piggy` (стр. 395) — локальный
- `owners` (стр. 400) — локальный
- `PricingSection` (стр. 405)
- `q` (стр. 426) — локальный
- `matches` (стр. 427) — локальный
- `preset` (стр. 603) — локальный
- `SecuritySection` (стр. 635)
- `ContentSectionShell` (стр. 730)
- `SHIFT_PHOTO_CATEGORIES` (стр. 747) — локальный
- `SHIFT_PHOTO_MAX_DIMENSION` (стр. 765) — локальный
- `SHIFT_PHOTO_TARGET_BYTES` (стр. 766) — локальный
- `SHIFT_PHOTO_MIN_QUALITY` (стр. 767) — локальный
- `dataUrlApproxBytes` (стр. 769) — локальный
- `padding` (стр. 771) — локальный
- `loadImage` (стр. 775) — локальный
- `image` (стр. 777) — локальный
- `compressShiftPhoto` (стр. 784) — локальный
- `objectUrl` (стр. 785) — локальный
- `image` (стр. 787) — локальный
- `scale` (стр. 788) — локальный
- `width` (стр. 789) — локальный
- `height` (стр. 790) — локальный
- `canvas` (стр. 791) — локальный
- `context` (стр. 794) — локальный
- `ShiftSection` (стр. 809)
- `masterWorkers` (стр. 812) — локальный
- `shiftSupplies` (стр. 824) — локальный
- `uploadedShiftPhotos` (стр. 835) — локальный
- `handleShiftPhotoChange` (стр. 841) — локальный
- `file` (стр. 842) — локальный
- `dataUrl` (стр. 846) — локальный
- `handleSubmitShiftInspection` (стр. 855) — локальный
- `primaryPhoto` (стр. 859) — локальный
- `uploadedCategoriesLabel` (стр. 862) — локальный
- `composedNote` (стр. 863) — локальный
- `saved` (стр. 867) — локальный
- `statusPill` (стр. 884) — локальный
- `statusLabel` (стр. 890) — локальный
- `statusTitle` (стр. 892) — локальный
- `photo` (стр. 908) — локальный
- `checked` (стр. 941) — локальный

### frontend/src/app/components/admin/shared/AdminBookingHistory.tsx (35 строк)

- `AdminBookingHistory` (стр. 6)
- `HistoryRequest` (стр. 12) — локальный

### frontend/src/app/components/admin/shared/AssignWorkersDialog.tsx (140 строк)

- `AssignWorkersDialog` (стр. 19)
- `sub` (стр. 29) — локальный
- `segBtn` (стр. 32) — локальный
- `assigned` (стр. 39) — локальный
- `r` (стр. 83) — локальный
- `n` (стр. 88) — локальный

### frontend/src/app/components/atmosfera/Button.tsx (57 строк)

- `Button` (стр. 37)

### frontend/src/app/components/atmosfera/Card.tsx (35 строк)

- `Card` (стр. 17)

### frontend/src/app/components/atmosfera/Dialog.tsx (75 строк)

- `Dialog` (стр. 20)
- `onKey` (стр. 23) — локальный
- `prev` (стр. 25) — локальный

### frontend/src/app/components/atmosfera/EditAmountPencil.tsx (43 строк)

- `EditAmountPencil` (стр. 22)

### frontend/src/app/components/atmosfera/FormRow.tsx (35 строк)

- `FormRow` (стр. 17)

### frontend/src/app/components/atmosfera/index.ts (30 строк)

### frontend/src/app/components/atmosfera/Input.tsx (43 строк)

- `Input` (стр. 12)
- `Textarea` (стр. 30)

### frontend/src/app/components/atmosfera/Money.tsx (28 строк)

- `formatter` (стр. 3) — локальный
- `Money` (стр. 17)
- `value` (стр. 18) — локальный
- `safe` (стр. 19) — локальный
- `formatted` (стр. 20) — локальный
- `prefix` (стр. 21) — локальный

### frontend/src/app/components/atmosfera/SectionHeader.tsx (28 строк)

- `SectionHeader` (стр. 14)

### frontend/src/app/components/atmosfera/Sheet.tsx (154 строк)

- `useIsWide` (стр. 27) — локальный
- `mq` (стр. 32) — локальный
- `onChange` (стр. 33) — локальный
- `Sheet` (стр. 45)
- `wide` (стр. 46) — локальный
- `dockRight` (стр. 47) — локальный
- `onKey` (стр. 51) — локальный
- `scrollY` (стр. 54) — локальный
- `prevOverflow` (стр. 55) — локальный
- `prevPosition` (стр. 56) — локальный
- `prevTop` (стр. 57) — локальный
- `prevWidth` (стр. 58) — локальный
- `isIOS` (стр. 59) — локальный
- `prevHtmlOverflow` (стр. 67) — локальный

### frontend/src/app/components/atmosfera/StatTile.tsx (47 строк)

- `StatTile` (стр. 16)

### frontend/src/app/components/atmosfera/StatusBadge.tsx (25 строк)

- `StatusBadge` (стр. 13)

### frontend/src/app/components/atmosfera/statusMap.ts (63 строк)

- `BOOKING_STATUSES` (стр. 7)
- `STATUS_LABEL` (стр. 23)
- `STATUS_TONE` (стр. 34)
- `statusToneClass` (стр. 53)
- `statusLabel` (стр. 57)
- `statusTone` (стр. 61)

### frontend/src/app/components/atmosfera/SummaryRows.tsx (22 строк)

- `SummaryRows` (стр. 11)

### frontend/src/app/components/atmosfera/Toaster.tsx (113 строк)

- `listeners` (стр. 20) — локальный
- `TIMERS` (стр. 21) — локальный
- `emit` (стр. 23) — локальный
- `dismiss` (стр. 27) — локальный
- `t` (стр. 29) — локальный
- `toast` (стр. 36)
- `id` (стр. 37) — локальный
- `Toaster` (стр. 59)
- `Icon` (стр. 76) — локальный

### frontend/src/app/components/client/ClientApp.tsx (531 строк)

- `NOOP` (стр. 19) — локальный
- `UPCOMING_STATUSES` (стр. 21) — локальный
- `isBoxRentalService` (стр. 24) — локальный
- `isDetailingService` (стр. 28) — локальный
- `serviceResourceGroup` (стр. 32) — локальный
- `bookingBoxesForService` (стр. 36) — локальный
- `ClientApp` (стр. 43)
- `confirmKeyRef` (стр. 63) — локальный
- `todayStart` (стр. 74) — локальный
- `parsedSelectedDate` (стр. 85) — локальный
- `nextAvailableDate` (стр. 87) — локальный
- `parsedDate` (стр. 88) — локальный
- `availabilityRef` (стр. 103) — локальный
- `slotsOpen` (стр. 104) — локальный
- `parsedSelectedDate` (стр. 116) — локальный
- `controller` (стр. 123) — локальный
- `loadAvailability` (стр. 127) — локальный
- `durationMinutes` (стр. 129) — локальный
- `nextSlots` (стр. 132) — локальный
- `clientBookings` (стр. 172) — локальный
- `completedBookings` (стр. 173) — локальный
- `unreadCount` (стр. 181) — локальный
- `compatibleBoxes` (стр. 184) — локальный
- `defaultBoxName` (стр. 185) — локальный
- `selectedServiceIsBoxRental` (стр. 187) — локальный
- `selectedServiceIsDetailing` (стр. 188) — локальный
- `selectedDuration` (стр. 189) — локальный
- `selectedPrice` (стр. 194) — локальный
- `selectedDayDate` (стр. 199) — локальный
- `selectedDaySchedule` (стр. 200) — локальный
- `selectedDayWorkingHours` (стр. 203) — локальный
- `bookingVehicles` (стр. 209) — локальный
- `selectedBookingVehicle` (стр. 212) — локальный
- `glass` (стр. 214) — локальный
- `bg` (стр. 218) — локальный
- `text` (стр. 219) — локальный
- `sub` (стр. 220) — локальный
- `primary` (стр. 221) — локальный
- `selectedRentalSlot` (стр. 222) — локальный
- `quotedPrice` (стр. 225) — локальный
- `slotCards` (стр. 226) — локальный
- `availableSlotCards` (стр. 227) — локальный
- `handleConfirmBooking` (стр. 229) — локальный
- `nextAvailableDate` (стр. 235) — локальный
- `parsedDate` (стр. 236) — локальный
- `primaryVehicle` (стр. 243) — локальный
- `booking` (стр. 245) — локальный
- `handleCancelBooking` (стр. 273) — локальный
- `mainBtnState` (стр. 277) — локальный
- `navRef` (стр. 293) — локальный
- `handleBack` (стр. 296) — локальный

### frontend/src/app/components/client/screens/BookingsScreen.tsx (137 строк)

- `UPCOMING_STATUSES` (стр. 10) — локальный
- `HISTORY_STATUSES` (стр. 11) — локальный
- `CANCELLABLE_STATUSES` (стр. 12) — локальный
- `isManualSchedulingBooking` (стр. 14) — локальный
- `BookingsScreen` (стр. 32)
- `visibleBookings` (стр. 37) — локальный
- `upcomingBookings` (стр. 38) — локальный
- `pastBookings` (стр. 39) — локальный
- `favoriteService` (стр. 40) — локальный
- `BookingCard` (стр. 103) — локальный
- `manualScheduling` (стр. 104) — локальный

### frontend/src/app/components/client/screens/CatalogScreen.tsx (114 строк)

- `CatalogScreen` (стр. 17)
- `categories` (стр. 23) — локальный
- `normalizedSearchQuery` (стр. 24) — локальный
- `filteredServices` (стр. 25) — локальный
- `active` (стр. 57) — локальный

### frontend/src/app/components/client/screens/ConfirmSuccessScreen.tsx (71 строк)

- `ConfirmSuccessScreen` (стр. 20)

### frontend/src/app/components/client/screens/DetailScreen.tsx (132 строк)

- `DetailScreen` (стр. 30)

### frontend/src/app/components/client/screens/ProfileScreen.tsx (334 строк)

- `EMPTY_VEHICLE` (стр. 19) — локальный
- `withBaseVehicles` (стр. 21) — локальный
- `ProfileScreen` (стр. 30)
- `raw` (стр. 40) — локальный
- `hasMain` (стр. 43) — локальный
- `vehicles` (стр. 44) — локальный
- `profileVehicles` (стр. 50) — локальный
- `primaryVehicle` (стр. 53) — локальный
- `visibleProfileVehicles` (стр. 54) — локальный
- `handleSaveProfile` (стр. 56) — локальный
- `nameError` (стр. 58) — локальный
- `carError` (стр. 59) — локальный
- `plateError` (стр. 60) — локальный
- `normalizedVehicles` (стр. 67) — локальный
- `avgCheck` (стр. 97) — локальный
- `value` (стр. 168) — локальный
- `value` (стр. 183) — локальный
- `nextCar` (стр. 197) — локальный
- `nextPlate` (стр. 218) — локальный
- `nextCar` (стр. 261) — локальный
- `nextPlate` (стр. 276) — локальный

### frontend/src/app/components/client/screens/SlotsScreen.tsx (208 строк)

- `SlotsScreen` (стр. 34)
- `active` (стр. 67) — локальный
- `selected` (стр. 134) — локальный
- `busy` (стр. 135) — локальный

### frontend/src/app/components/client/shared/BoxRentPicker.tsx (48 строк)

- `HOURS` (стр. 12) — локальный
- `BoxRentPicker` (стр. 18)
- `selected` (стр. 23) — локальный

### frontend/src/app/components/figma/ImageWithFallback.tsx (27 строк)

- `ImageWithFallback` (стр. 6)
- `handleError` (стр. 9) — локальный

### frontend/src/app/components/landing/Contact.tsx (126 строк)

- `Contact` (стр. 9)
- `handleSubmit` (стр. 19) — локальный

### frontend/src/app/components/landing/Footer.tsx (64 строк)

- `Footer` (стр. 3)
- `year` (стр. 4) — локальный

### frontend/src/app/components/landing/Hero.tsx (122 строк)

- `API_BASE` (стр. 7) — локальный
- `resolveImageUrl` (стр. 9) — локальный
- `STAT_ICONS` (стр. 32) — локальный
- `scrollToSection` (стр. 34) — локальный
- `id` (стр. 35) — локальный
- `Hero` (стр. 39)
- `h` (стр. 40) — локальный
- `bg` (стр. 41) — локальный
- `stats` (стр. 42) — локальный
- `Icon` (стр. 98) — локальный

### frontend/src/app/components/landing/LandingPage.tsx (44 строк)

- `LandingPage` (стр. 13)
- `handleBook` (стр. 23) — локальный

### frontend/src/app/components/landing/Navbar.tsx (91 строк)

- `navLinks` (стр. 4) — локальный
- `Navbar` (стр. 12)
- `onScroll` (стр. 17) — локальный
- `handleNav` (стр. 22) — локальный
- `el` (стр. 28) — локальный

### frontend/src/app/components/landing/Pricing.tsx (87 строк)

- `FALLBACK_PLANS` (стр. 6) — локальный
- `Pricing` (стр. 12)
- `plans` (стр. 13) — локальный
- `q` (стр. 27) — локальный
- `visiblePlans` (стр. 28) — локальный

### frontend/src/app/components/landing/Services.tsx (86 строк)

- `Services` (стр. 15)
- `services` (стр. 16) — локальный
- `q` (стр. 18) — локальный
- `visibleServices` (стр. 19) — локальный
- `ServiceCard` (стр. 56) — локальный

### frontend/src/app/components/landing/StudioInfo.tsx (66 строк)

- `API_BASE` (стр. 5) — локальный
- `resolveImageUrl` (стр. 7) — локальный
- `StudioInfo` (стр. 14)
- `imgSrc` (стр. 17) — локальный

### frontend/src/app/components/landing/Testimonials.tsx (46 строк)

- `reviews` (стр. 3) — локальный
- `Testimonials` (стр. 10)

### frontend/src/app/components/landing/Works.tsx (100 строк)

- `API_BASE` (стр. 6) — локальный
- `resolveImageUrl` (стр. 8) — локальный
- `Works` (стр. 24)
- `items` (стр. 26) — локальный

### frontend/src/app/components/landing/WorksPage.tsx (39 строк)

- `WorksPage` (стр. 8)

### frontend/src/app/components/owner/bookingHistory.test.ts (49 строк)

- `from` (стр. 6) — локальный
- `bookings` (стр. 27) — локальный
- `transactions` (стр. 28) — локальный
- `visit` (стр. 39) — локальный
- `result` (стр. 40) — локальный

### frontend/src/app/components/owner/bookingHistory.ts (35 строк)

- `needsEarlierBookings` (стр. 5)
- `firstDay` (стр. 7) — локальный
- `requested` (стр. 8) — локальный
- `needsStatusHistory` (стр. 12)
- `hasMissingPiggyBookings` (стр. 18)
- `ids` (стр. 24) — локальный
- `missing` (стр. 25) — локальный
- `revenueDay` (стр. 30)
- `completed` (стр. 31) — локальный

### frontend/src/app/components/owner/bookingMetrics.test.ts (64 строк)

- `start` (стр. 5) — локальный
- `end` (стр. 6) — локальный
- `from` (стр. 7) — локальный
- `bookings` (стр. 11) — локальный
- `result` (стр. 20) — локальный
- `visit` (стр. 30) — локальный
- `friday` (стр. 32) — локальный
- `bookings` (стр. 33) — локальный
- `result` (стр. 36) — локальный
- `bookings` (стр. 44) — локальный
- `report` (стр. 49) — локальный

### frontend/src/app/components/owner/bookingMetrics.ts (77 строк)

- `summarizeBookings` (стр. 5)
- `dates` (стр. 15) — локальный
- `addVisit` (стр. 44) — локальный
- `total` (стр. 45) — локальный
- `buildWeeklyReport` (стр. 52)
- `byBox` (стр. 57) — локальный
- `byWorker` (стр. 58) — локальный
- `byReferral` (стр. 59) — локальный
- `ids` (стр. 64) — локальный
- `reportBoxLoadData` (стр. 67) — локальный
- `reportWorkerEfficiencyData` (стр. 70) — локальный
- `reportReferralData` (стр. 74) — локальный

### frontend/src/app/components/owner/DepositPanel.tsx (1192 строк)

- `toISODate` (стр. 23) — локальный
- `parsed` (стр. 24) — локальный
- `y` (стр. 26) — локальный
- `m` (стр. 27) — локальный
- `d` (стр. 28) — локальный
- `TIME_SLOTS` (стр. 32) — локальный
- `h` (стр. 33) — локальный
- `m` (стр. 34) — локальный
- `MONTH_LABELS` (стр. 38) — локальный
- `PLAN_OPTIONS` (стр. 40) — локальный
- `TXN_TYPE_OPTIONS` (стр. 47) — локальный
- `monthKeyToLabel` (стр. 55) — локальный
- `match` (стр. 56) — локальный
- `monthIndex` (стр. 58) — локальный
- `currentMonthKey` (стр. 62) — локальный
- `now` (стр. 63) — локальный
- `txnMonthOf` (стр. 67) — локальный
- `parts` (стр. 68) — локальный
- `formatMoney` (стр. 72) — локальный
- `planLabel` (стр. 76) — локальный
- `fieldLabel` (стр. 80) — локальный
- `BalanceSparkline` (стр. 84) — локальный
- `points` (стр. 85) — локальный
- `sorted` (стр. 87) — локальный
- `values` (стр. 88) — локальный
- `min` (стр. 89) — локальный
- `max` (стр. 90) — локальный
- `range` (стр. 91) — локальный
- `w` (стр. 92) — локальный
- `h` (стр. 93) — локальный
- `coords` (стр. 100) — локальный
- `Sheet` (стр. 124) — локальный
- `DepositPanel` (стр. 154)
- `glass` (стр. 172) — локальный
- `sub` (стр. 173) — локальный
- `primary` (стр. 174) — локальный
- `accent` (стр. 175) — локальный
- `danger` (стр. 176) — локальный
- `inputCls` (стр. 177) — локальный
- `selectCls` (стр. 178) — локальный
- `loadSummaries` (стр. 214) — локальный
- `loadOverview` (стр. 226) — локальный
- `timer` (стр. 241) — локальный
- `selectedClient` (стр. 245) — локальный
- `workerOptions` (стр. 250) — локальный
- `eligibleClients` (стр. 252) — локальный
- `filteredEligibleClients` (стр. 254) — локальный
- `query` (стр. 255) — локальный
- `monthOptions` (стр. 264) — локальный
- `months` (стр. 265) — локальный
- `filteredTxns` (стр. 270) — локальный
- `openClient` (стр. 279) — локальный
- `runAndRefresh` (стр. 286) — локальный
- `handleActivate` (стр. 298) — локальный
- `handleTopup` (стр. 325) — локальный
- `handleAdjust` (стр. 335) — локальный
- `handleRecordWash` (стр. 344) — локальный
- `selectedWorker` (стр. 354) — локальный
- `handleSettle` (стр. 378) — локальный
- `handleExportOne` (стр. 383) — локальный
- `fileName` (стр. 388) — локальный
- `delivery` (стр. 390) — локальный
- `msg` (стр. 393) — локальный
- `delivery` (стр. 398) — локальный
- `handleExportAll` (стр. 406) — локальный
- `fileName` (стр. 410) — локальный
- `delivery` (стр. 412) — локальный
- `msg` (стр. 415) — локальный
- `delivery` (стр. 420) — локальный
- `openActivateFor` (стр. 428) — локальный
- `openWashFor` (стр. 442) — локальный
- `openTopupFor` (стр. 453) — локальный
- `val` (стр. 1162) — локальный

### frontend/src/app/components/owner/financeLabels.ts (31 строк)

- `DEBT_REPAYMENT_NOTE` (стр. 1)
- `piggyDepositLabel` (стр. 3)
- `p` (стр. 4) — локальный
- `pct` (стр. 7) — локальный
- `piggyTransactionLabel` (стр. 28)

### frontend/src/app/components/owner/MoneyRecalcCard.tsx (96 строк)

- `rub` (стр. 14) — локальный
- `signed` (стр. 18) — локальный
- `MoneyRecalcCard` (стр. 23)
- `run` (стр. 28) — локальный
- `data` (стр. 32) — локальный

### frontend/src/app/components/owner/OutsourcersPage.tsx (219 строк)

- `NO_EXECUTOR_ID` (стр. 18) — локальный
- `rub` (стр. 25) — локальный
- `OutsourcersPage` (стр. 35)
- `query` (стр. 46) — локальный
- `params` (стр. 48) — локальный
- `loadReport` (стр. 56) — локальный
- `params` (стр. 57) — локальный
- `params` (стр. 67) — локальный
- `saveForm` (стр. 74) — локальный
- `body` (стр. 79) — локальный
- `toggleActive` (стр. 95) — локальный
- `periodPicker` (стр. 106) — локальный
- `editForm` (стр. 130) — локальный
- `errorBox` (стр. 143) — локальный
- `totals` (стр. 145) — локальный
- `isRealCard` (стр. 154) — локальный

### frontend/src/app/components/owner/OwnerApp.tsx (14057 строк)

- `ContentEditor` (стр. 52) — локальный
- `DepositPanel` (стр. 53) — локальный
- `OwnerCleanupSection` (стр. 54) — локальный
- `OwnerStockPage` (стр. 55) — локальный
- `OwnerClientsScreen` (стр. 56) — локальный
- `OwnerWalletScreen` (стр. 57) — локальный
- `OwnerPiggyBankScreen` (стр. 58) — локальный
- `OutsourcersPage` (стр. 59) — локальный
- `MoneyRecalcCard` (стр. 60) — локальный
- `OwnerChart` (стр. 61) — локальный
- `referralPalette` (стр. 65) — локальный
- `DeferredOwnerChart` (стр. 68) — локальный
- `ref` (стр. 69) — локальный
- `observer` (стр. 73) — локальный
- `height` (стр. 79) — локальный
- `BookingHistoryNotice` (стр. 97) — локальный
- `sumDayRevenue` (стр. 128) — локальный
- `amounts` (стр. 129) — локальный
- `RevenuePaymentBreakdown` (стр. 140) — локальный
- `mainServicePay` (стр. 254) — локальный
- `extra` (стр. 255) — локальный
- `piggyDepositDraft` (стр. 260) — локальный
- `editableOwnerShares` (стр. 267) — локальный
- `paid` (стр. 270) — локальный
- `pending` (стр. 271) — локальный
- `previous` (стр. 274) — локальный
- `EXPENSE_CATEGORIES` (стр. 464) — локальный
- `STOCK_UNITS` (стр. 475) — локальный
- `SERVICE_TYPE_OPTIONS` (стр. 476) — локальный
- `ownerBookingStatusRequiresScheduledSlot` (стр. 487) — локальный
- `employeeRoleLabel` (стр. 490) — локальный
- `ownerServiceResourceGroup` (стр. 496) — локальный
- `ownerBookingBoxes` (стр. 500) — локальный
- `ownerLocationLabel` (стр. 508) — локальный
- `parseOwnerBookingMinutes` (стр. 512) — локальный
- `match` (стр. 513) — локальный
- `hours` (стр. 515) — локальный
- `minutes` (стр. 516) — локальный
- `formatSlotMinutesLabel` (стр. 521) — локальный
- `safe` (стр. 522) — локальный
- `dayShift` (стр. 523) — локальный
- `minutesOfDay` (стр. 524) — локальный
- `label` (стр. 525) — локальный
- `OWNER_CALENDAR_WEEKDAYS` (стр. 529) — локальный
- `OWNER_CALENDAR_MONTHS` (стр. 530) — локальный
- `OWNER_CALENDAR_DEFAULT_OPEN` (стр. 534) — локальный
- `OWNER_CALENDAR_DEFAULT_CLOSE` (стр. 535) — локальный
- `ownerScheduleTimeToMinutes` (стр. 537) — локальный
- `ownerMonthTitle` (стр. 541) — локальный
- `ownerBuildMonthCells` (стр. 545) — локальный
- `year` (стр. 546) — локальный
- `month` (стр. 547) — локальный
- `first` (стр. 548) — локальный
- `offset` (стр. 549) — локальный
- `daysInMonth` (стр. 550) — локальный
- `date` (стр. 556) — локальный
- `ownerCalendarDayHours` (стр. 565) — локальный
- `parsedDate` (стр. 566) — локальный
- `daySchedule` (стр. 570) — локальный
- `open` (стр. 574) — локальный
- `close` (стр. 575) — локальный
- `OWNER_CALENDAR_LOAD_COLORS` (стр. 579) — локальный
- `ownerCalendarLoadTone` (стр. 585) — локальный
- `ratio` (стр. 587) — локальный
- `ownerGroupBookingsByHour` (стр. 597) — локальный
- `bySlot` (стр. 600) — локальный
- `start` (стр. 602) — локальный
- `slot` (стр. 607) — локальный
- `entries` (стр. 609) — локальный
- `entries` (стр. 614) — локальный
- `hourLabel` (стр. 616) — локальный
- `ownerOpenBookingDetail` (стр. 623) — локальный
- `ownerBookingBlocksBox` (стр. 632) — локальный
- `nextStart` (стр. 635) — локальный
- `existingStart` (стр. 636) — локальный
- `nextEnd` (стр. 638) — локальный
- `existingEnd` (стр. 639) — локальный
- `ownerPickDefaultBookingBox` (стр. 643) — локальный
- `resourceGroup` (стр. 652) — локальный
- `preferred` (стр. 653) — локальный
- `fallback` (стр. 654) — локальный
- `candidates` (стр. 655) — локальный
- `serviceResourceGroupForCategory` (стр. 660) — локальный
- `numberInputValue` (стр. 664) — локальный
- `defaultPiggyGroup` (стр. 680) — локальный
- `rg` (стр. 681) — локальный
- `ORDER_STEPS` (стр. 686) — локальный
- `serviceMoneySummary` (стр. 708) — локальный
- `piggyTargetLabel` (стр. 709) — локальный
- `master` (стр. 713) — локальный
- `piggy` (стр. 718) — локальный
- `owners` (стр. 729) — локальный
- `previewServiceSplit` (стр. 737) — локальный
- `materials` (стр. 742) — локальный
- `net` (стр. 743) — локальный
- `order` (стр. 744) — локальный
- `pipeline` (стр. 745) — локальный
- `piggyType` (стр. 746) — локальный
- `computeMaster` (стр. 753) — локальный
- `cap` (стр. 755) — локальный
- `computePiggy` (стр. 764) — локальный
- `grp` (стр. 769) — локальный
- `m` (стр. 777) — локальный
- `p` (стр. 779) — локальный
- `afterMasterPiggy` (стр. 784) — локальный
- `m` (стр. 803) — локальный
- `p` (стр. 807) — локальный
- `claimed` (стр. 812) — локальный
- `numberFromInput` (стр. 838) — локальный
- `parseDecimalInput` (стр. 843) — локальный
- `normalized` (стр. 844) — локальный
- `parsed` (стр. 845) — локальный
- `isValidAmountInput` (стр. 849) — локальный
- `n` (стр. 850) — локальный
- `toISODate` (стр. 854) — локальный
- `parsed` (стр. 855) — локальный
- `y` (стр. 857) — локальный
- `m` (стр. 858) — локальный
- `d` (стр. 859) — локальный
- `TIME_SLOTS` (стр. 863) — локальный
- `h` (стр. 864) — локальный
- `m` (стр. 865) — локальный
- `OwnerPayoutSection` (стр. 874) — локальный
- `confirmed` (стр. 887) — локальный
- `selected` (стр. 889) — локальный
- `recipients` (стр. 890) — локальный
- `others` (стр. 891) — локальный
- `showOthers` (стр. 892) — локальный
- `weights` (стр. 893) — локальный
- `total` (стр. 899) — локальный
- `save` (стр. 900) — локальный
- `body` (стр. 904) — локальный
- `result` (стр. 909) — локальный
- `w` (стр. 937) — локальный
- `share` (стр. 938) — локальный
- `OwnerApp` (стр. 988)
- `isAccountant` (стр. 1059) — локальный
- `modalMaxHeight` (стр. 1060) — локальный
- `financeRoleTitle` (стр. 1061) — локальный
- `financeNotificationRole` (стр. 1062) — локальный
- `piggyAdjustDateValid` (стр. 1128) — локальный
- `piggyAdjustBalance` (стр. 1129) — локальный
- `piggyAdjustBalanceLabel` (стр. 1130) — локальный
- `piggyAdjustNewBalance` (стр. 1131) — локальный
- `piggyTargetAmount` (стр. 1132) — локальный
- `piggyAmountValid` (стр. 1133) — локальный
- `piggyAdjustDelta` (стр. 1135) — локальный
- `now` (стр. 1141) — локальный
- `dayOfWeek` (стр. 1142) — локальный
- `diffToSaturday` (стр. 1143) — локальный
- `weekSaturday` (стр. 1144) — локальный
- `weekFriday` (стр. 1147) — локальный
- `weekStart` (стр. 1150) — локальный
- `weekEnd` (стр. 1151) — локальный
- `reportDateFrom` (стр. 1152) — локальный
- `reportDateTo` (стр. 1153) — локальный
- `newPayRequestId` (стр. 1166) — локальный
- `piggyWithdrawRequestIdRef` (стр. 1175) — локальный
- `piggyAdjustRequestIdRef` (стр. 1177) — локальный
- `piggyDepositRequestIdRef` (стр. 1178) — локальный
- `expenseRequestId` (стр. 1184) — локальный
- `incomeRequestId` (стр. 1185) — локальный
- `bonusRequestId` (стр. 1231) — локальный
- `fineRequestId` (стр. 1232) — локальный
- `deductionRequestId` (стр. 1233) — локальный
- `repayRequestId` (стр. 1234) — локальный
- `salaryBookingsRef` (стр. 1250) — локальный
- `salaryPayoutRef` (стр. 1251) — локальный
- `salaryHistoryRef` (стр. 1252) — локальный
- `flashSalaryForm` (стр. 1254) — локальный
- `el` (стр. 1257) — локальный
- `input` (стр. 1260) — локальный
- `outsourcersApi` (стр. 1270) — локальный
- `payrollPath` (стр. 1276) — локальный
- `ownerSalaryLoading` (стр. 1287) — локальный
- `salaryLoading` (стр. 1292) — локальный
- `visibleSalaryBookings` (стр. 1293) — локальный
- `historyRequestId` (стр. 1328) — локальный
- `today` (стр. 1425) — локальный
- `previewDraftRef` (стр. 1454) — локальный
- `simDraftRef` (стр. 1455) — локальный
- `addSimDop` (стр. 1468) — локальный
- `patchSimDop` (стр. 1473) — локальный
- `removeSimDop` (стр. 1475) — локальный
- `pd` (стр. 1478) — локальный
- `sd` (стр. 1483) — локальный
- `t` (стр. 1489) — локальный
- `ownerMaterials` (стр. 1559) — локальный
- `ownerEditMaterials` (стр. 1562) — локальный
- `serviceMaterials` (стр. 1565) — локальный
- `clearOwnerResetFlow` (стр. 1613) — локальный
- `nextBoxes` (стр. 1636) — локальный
- `handlePayOwnerSalary` (стр. 1674) — локальный
- `amount` (стр. 1675) — локальный
- `handleToggleOwnerMasterRole` (стр. 1708) — локальный
- `piggyVisible` (стр. 1723) — локальный
- `piggyFrom` (стр. 1726) — локальный
- `piggyTo` (стр. 1727) — локальный
- `piggyBankBalance` (стр. 1730) — локальный
- `piggyBankTxs` (стр. 1731) — локальный

### frontend/src/app/components/owner/OwnerChart.tsx (58 строк)

- `OwnerChart` (стр. 19)
- `weekly` (стр. 43) — локальный
- `tickColor` (стр. 44) — локальный
- `radius` (стр. 45) — локальный

### frontend/src/app/components/owner/OwnerCleanupSection.tsx (498 строк)

- `ENTITY_ORDER` (стр. 52) — локальный
- `OwnerCleanupSection` (стр. 65)
- `loadBatches` (стр. 97) — локальный
- `data` (стр. 99) — локальный
- `loadTrash` (стр. 106) — локальный
- `params` (стр. 108) — локальный
- `data` (стр. 110) — локальный
- `toggleEntity` (стр. 123) — локальный
- `handlePreview` (стр. 129) — локальный
- `data` (стр. 147) — локальный
- `handleExecute` (стр. 167) — локальный
- `data` (стр. 180) — локальный
- `handleRestoreBatch` (стр. 205) — локальный
- `data` (стр. 209) — локальный
- `handlePurgeBatch` (стр. 223) — локальный
- `data` (стр. 228) — локальный
- `handleRestoreItem` (стр. 242) — локальный
- `data` (стр. 245) — локальный
- `handlePurgeItem` (стр. 259) — локальный
- `data` (стр. 263) — локальный
- `previewItems` (стр. 277) — локальный
- `meta` (стр. 295) — локальный
- `fb` (стр. 296) — локальный
- `checked` (стр. 297) — локальный

### frontend/src/app/components/owner/screens/OwnerClientsScreen.tsx (779 строк)

- `OwnerClientsScreen` (стр. 28)
- `clientHistories` (стр. 84) — локальный
- `filteredSettingsClients` (стр. 91) — локальный
- `normalized` (стр. 94) — локальный
- `normalized` (стр. 98) — локальный
- `plates` (стр. 100) — локальный
- `query` (стр. 108) — локальный
- `selectedSettingsClient` (стр. 111) — локальный
- `selectedSettingsClientCardDraft` (стр. 112) — локальный
- `selectedHistory` (стр. 113) — локальный
- `selectedSettingsClientBookings` (стр. 114) — локальный
- `selectedSettingsClientFilteredBookings` (стр. 115) — локальный
- `selectedSettingsClientVehicles` (стр. 116) — локальный
- `ownerStatusLabel` (стр. 122) — локальный
- `ownerStatusBadge` (стр. 133) — локальный
- `normalizeOwnerPhoneSearchValue` (стр. 144) — локальный
- `history` (стр. 211) — локальный
- `spent` (стр. 212) — локальный
- `lastBooking` (стр. 213) — локальный
- `clientDisplayName` (стр. 214) — локальный
- `clientPhone` (стр. 215) — локальный
- `pt` (стр. 339) — локальный
- `pt` (стр. 360) — локальный
- `isMain` (стр. 566) — локальный
- `client` (стр. 582) — локальный
- `current` (стр. 584) — локальный
- `selected` (стр. 594) — локальный
- `client` (стр. 628) — локальный
- `current` (стр. 630) — локальный
- `client` (стр. 674) — локальный
- `current` (стр. 676) — локальный
- `ownerPaymentLabel` (стр. 774) — локальный

### frontend/src/app/components/owner/screens/OwnerPiggyBankScreen.tsx (864 строк)

- `weekOpening` (стр. 74) — локальный
- `amounts` (стр. 75) — локальный
- `DELETION_PAGE_SIZE` (стр. 98) — локальный
- `deletionTime` (стр. 99) — локальный
- `PiggyDeletionHistorySection` (стр. 101) — локальный
- `params` (стр. 120) — локальный
- `restore` (стр. 131) — локальный
- `OwnerPiggyBankScreen` (стр. 208)
- `byPeriod` (стр. 274) — локальный
- `filteredTxs` (стр. 275) — локальный
- `bookingsById` (стр. 277) — локальный
- `byId` (стр. 278) — локальный
- `selectedDebt` (стр. 286) — локальный
- `repayValue` (стр. 289) — локальный
- `validRepayment` (стр. 290) — локальный
- `ownerStatusBadge` (стр. 293) — локальный
- `net` (стр. 345) — локальный
- `summaries` (стр. 349) — локальный
- `selected` (стр. 350) — локальный
- `closing` (стр. 351) — локальный
- `tabBalance` (стр. 354) — локальный
- `tabLabel` (стр. 355) — локальный
- `weeklyNow` (стр. 359) — локальный
- `opening` (стр. 365) — локальный
- `friday` (стр. 366) — локальный
- `change` (стр. 368) — локальный
- `saturday` (стр. 421) — локальный
- `legacyById` (стр. 720) — локальный
- `isDeposit` (стр. 728) — локальный
- `txLabel` (стр. 729) — локальный
- `booking` (стр. 730) — локальный
- `handleClick` (стр. 731) — локальный
- `Wrapper` (стр. 738) — локальный
- `txRunningBalance` (стр. 741) — локальный
- `canDelete` (стр. 744) — локальный
- `deleteLabel` (стр. 745) — локальный

### frontend/src/app/components/owner/screens/OwnerStockPage.tsx (376 строк)

- `STOCK_UNITS` (стр. 9) — локальный
- `buildCategoryTree` (стр. 19) — локальный
- `map` (стр. 20) — локальный
- `node` (стр. 24) — локальный
- `sortRec` (стр. 28) — локальный
- `flattenCategories` (стр. 35) — локальный
- `tree` (стр. 36) — локальный
- `dfs` (стр. 38) — локальный
- `getDescendantIds` (стр. 44) — локальный
- `map` (стр. 45) — локальный
- `result` (стр. 47) — локальный
- `queue` (стр. 48) — локальный
- `visited` (стр. 49) — локальный
- `cur` (стр. 51) — локальный
- `children` (стр. 54) — локальный
- `collectSubtreeIds` (стр. 59) — локальный
- `ids` (стр. 60) — локальный
- `OwnerStockPage` (стр. 71)
- `isAccountant` (стр. 84) — локальный
- `categoryTree` (стр. 93) — локальный
- `flattenedForSelect` (стр. 94) — локальный
- `adminShiftPhotoUrlsRef` (стр. 105) — локальный
- `latestShiftChecklists` (стр. 107) — локальный
- `latestAdminShiftInspections` (стр. 108) — локальный
- `latestAdminShiftInspectionKey` (стр. 109) — локальный
- `totalStockValue` (стр. 111) — локальный
- `activeIds` (стр. 116) — локальный
- `currentPhotoUrls` (стр. 122) — локальный
- `missing` (стр. 123) — локальный
- `handleAddStock` (стр. 134) — локальный
- `qty` (стр. 136) — локальный
- `rawPrice` (стр. 137) — локальный
- `unitPrice` (стр. 138) — локальный
- `selectedCat` (стр. 139) — локальный
- `handleWriteOff` (стр. 146) — локальный
- `qty` (стр. 148) — локальный
- `glass` (стр. 166) — локальный
- `sub` (стр. 167) — локальный
- `inputCls` (стр. 168) — локальный
- `selectCls` (стр. 169) — локальный
- `renderStockTree` (стр. 171) — локальный
- `allIds` (стр. 173) — локальный
- `subtreeItems` (стр. 174) — локальный
- `childContent` (стр. 176) — локальный
- `hasVisibleChild` (стр. 177) — локальный
- `cid` (стр. 178) — локальный
- `directItems` (стр. 192) — локальный
- `cat` (стр. 209) — локальный
- `renderCategoryManagerTree` (стр. 238) — локальный
- `descendantCount` (стр. 240) — локальный
- `withoutCat` (стр. 289) — локальный
- `InlineRename` (стр. 367) — локальный

### frontend/src/app/components/owner/screens/OwnerWalletScreen.tsx (265 строк)

- `OwnerWalletScreen` (стр. 37)

### frontend/src/app/components/owner/screens/PiggyDailyReconciliation.tsx (397 строк)

- `PERIODS` (стр. 54) — локальный
- `rub` (стр. 56) — локальный
- `signed` (стр. 57) — локальный
- `PiggyDailyReconciliation` (стр. 59)
- `to` (стр. 85) — локальный
- `selectedStart` (стр. 86) — локальный
- `from` (стр. 87) — локальный
- `start` (стр. 90) — локальный
- `qs` (стр. 91) — локальный
- `groups` (стр. 98) — локальный
- `unexplainedCents` (стр. 99) — локальный
- `recordedTotal` (стр. 100) — локальный
- `discrepancies` (стр. 101) — локальный
- `diff` (стр. 103) — локальный
- `fact` (стр. 104) — локальный
- `entry` (стр. 105) — локальный
- `startEdit` (стр. 111) — локальный
- `fact` (стр. 113) — локальный
- `cancelEdit` (стр. 118) — локальный
- `save` (стр. 124) — локальный
- `value` (стр. 126) — локальный
- `remove` (стр. 147) — локальный
- `fieldBg` (стр. 165) — локальный
- `discrepancyRows` (стр. 166) — локальный
- `meta` (стр. 254) — локальный
- `diff` (стр. 255) — локальный
- `entry` (стр. 275) — локальный
- `isEditing` (стр. 277) — локальный
- `fact` (стр. 278) — локальный
- `factDiff` (стр. 279) — локальный
- `hasMovement` (стр. 280) — локальный

### frontend/src/app/components/owner/screens/PiggyMovementRows.tsx (72 строк)

- `movements` (стр. 10) — локальный
- `cents` (стр. 22) — локальный
- `rubles` (стр. 23) — локальный
- `PiggyMovementRows` (стр. 26)
- `adjustment` (стр. 39) — локальный
- `inPeriod` (стр. 40) — локальный
- `row` (стр. 41) — локальный
- `total` (стр. 55) — локальный

### frontend/src/app/components/owner/screens/PiggyNotCountedCard.tsx (207 строк)

- `COLLAPSED_ROWS` (стр. 45) — локальный
- `shortDate` (стр. 47) — локальный
- `rub` (стр. 48) — локальный
- `recordsWord` (стр. 51) — локальный
- `mod100` (стр. 52) — локальный
- `mod10` (стр. 53) — локальный
- `PiggyNotCountedCard` (стр. 65)
- `collapsible` (стр. 86) — локальный
- `isOpen` (стр. 87) — локальный
- `missing` (стр. 88) — локальный
- `divider` (стр. 91) — локальный
- `rowBg` (стр. 92) — локальный
- `open` (стр. 94) — локальный
- `booking` (стр. 96) — локальный
- `rows` (стр. 140) — локальный
- `total` (стр. 142) — локальный
- `adjustDates` (стр. 143) — локальный
- `title` (стр. 144) — локальный
- `sectionOpen` (стр. 147) — локальный
- `visible` (стр. 148) — локальный
- `signed` (стр. 149) — локальный
- `clickable` (стр. 158) — локальный
- `Wrapper` (стр. 159) — локальный
- `label` (стр. 160) — локальный

### frontend/src/app/components/shared/Atmosfera.tsx (7 строк)

- `RoleNavigation` (стр. 4)
- `WorkspaceHeader` (стр. 5)
- `MetricSurface` (стр. 6)
- `StatusPill` (стр. 7)

### frontend/src/app/components/shared/AttendanceTable.tsx (199 строк)

- `AttendanceTable` (стр. 34)
- `fetchData` (стр. 41) — локальный
- `result` (стр. 52) — локальный
- `result` (стр. 56) — локальный

### frontend/src/app/components/shared/BookingClientNote.tsx (25 строк)

- `BookingClientNote` (стр. 10)
- `id` (стр. 11) — локальный

### frontend/src/app/components/shared/BookingReferralSourceSelect.tsx (18 строк)

- `BookingReferralSourceSelect` (стр. 3)

### frontend/src/app/components/shared/BookingSearchField.tsx (40 строк)

- `BookingSearchField` (стр. 5)
- `inputRef` (стр. 14) — локальный

### frontend/src/app/components/shared/CancellationStatsCard.tsx (124 строк)

- `pct` (стр. 23) — локальный
- `CancellationStatsCard` (стр. 31)
- `stats` (стр. 32) — локальный
- `cancelled` (стр. 33) — локальный
- `noShow` (стр. 34) — локальный
- `refused` (стр. 35) — локальный
- `byReason` (стр. 36) — локальный
- `code` (стр. 39) — локальный
- `row` (стр. 40) — локальный
- `sub` (стр. 56) — локальный

### frontend/src/app/components/shared/CancelReasonDialog.tsx (147 строк)

- `useCancelReasonDialog` (стр. 20)
- `resolver` (стр. 24) — локальный
- `askCancelReason` (стр. 26) — локальный
- `close` (стр. 38) — локальный
- `needsComment` (стр. 44) — локальный
- `canSubmit` (стр. 45) — локальный
- `cancelReasonDialog` (стр. 47) — локальный
- `CANCEL_ABORTED_MESSAGE` (стр. 117)
- `useCancelGuardedUpdate` (стр. 127)
- `updateBooking` (стр. 133) — локальный
- `next` (стр. 134) — локальный
- `target` (стр. 136) — локальный
- `picked` (стр. 138) — локальный

### frontend/src/app/components/shared/ClientVisitReport.tsx (53 строк)

- `formatWorkTime` (стр. 4) — локальный
- `minutes` (стр. 5) — локальный
- `hours` (стр. 7) — локальный
- `remainder` (стр. 8) — локальный
- `ClientVisitReport` (стр. 12)
- `visits` (стр. 13) — локальный
- `next` (стр. 14) — локальный
- `workTime` (стр. 15) — локальный
- `metrics` (стр. 16) — локальный

### frontend/src/app/components/shared/ConsentDialog.tsx (237 строк)

- `ConsentDialog` (стр. 6)
- `primary` (стр. 11) — локальный
- `sub` (стр. 12) — локальный
- `bg` (стр. 13) — локальный
- `text` (стр. 14) — локальный
- `handleAgree` (стр. 16) — локальный

### frontend/src/app/components/shared/EmptyState.tsx (17 строк)

- `EmptyState` (стр. 7)

### frontend/src/app/components/shared/OutsourcerFields.tsx (251 строк)

- `useOutsourcers` (стр. 13)
- `request` (стр. 17) — локальный
- `reload` (стр. 18) — локальный
- `next` (стр. 20) — локальный
- `ensureLoaded` (стр. 32) — локальный
- `create` (стр. 35) — локальный
- `created` (стр. 36) — локальный
- `OutsourcerFields` (стр. 57)
- `options` (стр. 64) — локальный
- `left` (стр. 65) — локальный
- `handleCreate` (стр. 67) — локальный
- `name` (стр. 68) — локальный
- `created` (стр. 72) — локальный
- `BookingOutsourceEditor` (стр. 156)
- `additionalTotal` (стр. 162) — локальный
- `mainPrice` (стр. 165) — локальный
- `missingName` (стр. 169) — локальный
- `name` (стр. 170) — локальный
- `open` (стр. 174) — локальный
- `save` (стр. 181) — локальный
- `invalid` (стр. 213) — локальный

### frontend/src/app/components/shared/RolePreviewSwitcher.tsx (242 строк)

- `RolePreviewSwitcher` (стр. 18)
- `primary` (стр. 27) — локальный
- `sub` (стр. 28) — локальный
- `panelBg` (стр. 29) — локальный
- `chipBg` (стр. 30) — локальный
- `hoverBg` (стр. 31) — локальный
- `isActivePreview` (стр. 33) — локальный
- `activeOption` (стр. 34) — локальный
- `handleStart` (стр. 36) — локальный
- `handleStop` (стр. 51) — локальный
- `toggleRole` (стр. 66) — локальный
- `renderRoleSection` (стр. 68) — локальный
- `roleActive` (стр. 69) — локальный
- `expanded` (стр. 70) — локальный
- `actorActive` (стр. 102) — локальный

### frontend/src/app/components/shared/ServiceSearchInput.tsx (33 строк)

- `ServiceSearchInput` (стр. 14)

### frontend/src/app/components/shared/ServiceSearchSelect.tsx (185 строк)

- `ServiceSearchSelect` (стр. 24)
- `containerRef` (стр. 45) — локальный
- `inputRef` (стр. 46) — локальный
- `selectedService` (стр. 48) — локальный
- `filtered` (стр. 50) — локальный
- `handleClickOutside` (стр. 55) — локальный
- `handleSelect` (стр. 64) — локальный
- `handleInputChange` (стр. 70) — локальный
- `handleInputFocus` (стр. 75) — локальный
- `q` (стр. 123) — локальный
- `q` (стр. 160) — локальный
- `CheckIcon` (стр. 179) — локальный

### frontend/src/app/components/shared/Skeleton.tsx (29 строк)

- `Skeleton` (стр. 4)
- `SkeletonRow` (стр. 9)
- `SkeletonRows` (стр. 23)

### frontend/src/app/components/shared/SourceBadge.tsx (19 строк)

- `sourceBadgeMeta` (стр. 1)
- `SourceBadge` (стр. 11)
- `badge` (стр. 12) — локальный

### frontend/src/app/components/worker/screens/WorkerEarningsScreen.tsx (502 строк)

- `isWriteOffNote` (стр. 13) — локальный
- `getPayrollKindLabel` (стр. 15) — локальный
- `DANGER` (стр. 23) — локальный
- `SUCCESS` (стр. 24) — локальный
- `WARNING` (стр. 25) — локальный
- `groupBookingsByDate` (стр. 27) — локальный
- `WorkerEarningsScreen` (стр. 49)
- `searching` (стр. 63) — локальный
- `visibleGroups` (стр. 64) — локальный
- `breakdownBookings` (стр. 71) — локальный
- `compositionRef` (стр. 75) — локальный
- `bookingsRef` (стр. 76) — локальный
- `opsRef` (стр. 77) — локальный
- `myPenalties` (стр. 80) — локальный
- `complaintState` (стр. 81) — локальный
- `glass` (стр. 85) — локальный
- `sub` (стр. 86) — локальный
- `shiftPay` (стр. 184) — локальный
- `bonuses` (стр. 185) — локальный
- `advances` (стр. 186) — локальный
- `isLegacyFine` (стр. 187) — локальный
- `deductions` (стр. 188) — локальный
- `fines` (стр. 189) — локальный
- `adjustments` (стр. 190) — локальный
- `totalAccrued` (стр. 191) — локальный
- `totalDeducted` (стр. 192) — локальный
- `visible` (стр. 365) — локальный
- `payouts` (стр. 444) — локальный
- `shiftPay` (стр. 472) — локальный
- `bonuses` (стр. 473) — локальный
- `advances` (стр. 474) — локальный
- `isLegacyFine` (стр. 475) — локальный
- `deductions` (стр. 476) — локальный
- `fines` (стр. 477) — локальный
- `adjustments` (стр. 478) — локальный

### frontend/src/app/components/worker/screens/WorkerProfileScreen.tsx (663 строк)

- `WorkerProfileScreen` (стр. 41)
- `allMyTasks` (стр. 110) — локальный
- `visibleTasks` (стр. 111) — локальный
- `summary` (стр. 129) — локальный
- `payrollSummary` (стр. 132) — локальный
- `controller` (стр. 135) — локальный
- `taskCount` (стр. 158) — локальный
- `earnedForDisplay` (стр. 159) — локальный
- `completedCount` (стр. 160) — локальный
- `myPenalties` (стр. 161) — локальный
- `complaintState` (стр. 162) — локальный
- `chemistryItems` (стр. 163) — локальный
- `handleSaveProfile` (стр. 166) — локальный
- `handleSubmitShiftChecklist` (стр. 172) — локальный
- `saved` (стр. 175) — локальный
- `handleSavePass` (стр. 190) — локальный
- `handleGenerateTelegramCode` (стр. 217) — локальный
- `handleSaveNotifications` (стр. 221) — локальный
- `glass` (стр. 228) — локальный
- `sub` (стр. 229) — локальный
- `primaryColor` (стр. 232) — локальный
- `accentColor` (стр. 233) — локальный
- `enabled` (стр. 489) — локальный
- `w` (стр. 545) — локальный
- `earned` (стр. 546) — локальный

### frontend/src/app/components/worker/screens/WorkerScheduleScreen.tsx (223 строк)

- `WorkerScheduleScreen` (стр. 33)
- `monthKey` (стр. 45) — локальный
- `searching` (стр. 46) — локальный
- `needsHistory` (стр. 48) — локальный
- `target` (стр. 59) — локальный
- `calendarItems` (стр. 66) — локальный
- `calendarError` (стр. 67) — локальный
- `pending` (стр. 68) — локальный
- `days` (стр. 95) — локальный
- `visibleDays` (стр. 98) — локальный
- `matchingCalendar` (стр. 103) — локальный
- `completed` (стр. 143) — локальный

### frontend/src/app/components/worker/screens/WorkerTodayScreen.tsx (214 строк)

- `WorkerTodayScreen` (стр. 25)
- `currentTask` (стр. 34) — локальный
- `nextTask` (стр. 35) — локальный
- `completedCount` (стр. 36) — локальный
- `inProgressCount` (стр. 37) — локальный
- `TaskCard` (стр. 148) — локальный
- `myExtras` (стр. 149) — локальный

### frontend/src/app/components/worker/shared/CarSearch.tsx (215 строк)

- `CarSearch` (стр. 26)
- `CarSearchPanel` (стр. 33) — локальный
- `requestedTask` (стр. 45) — локальный
- `fail` (стр. 54) — локальный
- `requestOpen` (стр. 64) — локальный
- `isMainParticipant` (стр. 69) — локальный
- `myExtras` (стр. 71) — локальный
- `participationLabel` (стр. 73) — локальный
- `isMain` (стр. 74) — локальный
- `hasExtras` (стр. 75) — локальный
- `myResults` (стр. 83) — локальный
- `timer` (стр. 90) — локальный
- `params` (стр. 91) — локальный
- `extras` (стр. 151) — локальный
- `isMain` (стр. 152) — локальный

### frontend/src/app/components/worker/shared/EarningsCalendar.tsx (138 строк)

- `DAY_NAMES` (стр. 4) — локальный
- `MONTH_NAMES` (стр. 5) — локальный
- `formatDateKey` (стр. 7) — локальный
- `mm` (стр. 8) — локальный
- `dd` (стр. 9) — локальный
- `EarningsCalendar` (стр. 29)
- `now` (стр. 41) — локальный
- `calYear` (стр. 42) — локальный
- `calMonth` (стр. 43) — локальный
- `datesWithBookings` (стр. 45) — локальный
- `firstDay` (стр. 47) — локальный
- `lastDay` (стр. 48) — локальный
- `startPad` (стр. 49) — локальный
- `totalDays` (стр. 50) — локальный
- `selectedDayBookings` (стр. 56) — локальный
- `dateKey` (стр. 84) — локальный
- `hasBooking` (стр. 85) — локальный
- `isSelected` (стр. 86) — локальный
- `isToday` (стр. 87) — локальный

### frontend/src/app/components/worker/WorkerApp.tsx (809 строк)

- `WorkerScheduleScreen` (стр. 17) — локальный
- `WorkerEarningsScreen` (стр. 18) — локальный
- `WorkerProfileScreen` (стр. 19) — локальный
- `loadingScreen` (стр. 20) — локальный
- `workerStatusLabel` (стр. 27) — локальный
- `workerStatusBadge` (стр. 50) — локальный
- `workerPaymentLabel` (стр. 71) — локальный
- `bookingBasePrice` (стр. 77) — локальный
- `additionalTotal` (стр. 78) — локальный
- `servicesTotal` (стр. 79) — локальный
- `base` (стр. 80) — локальный
- `bookingBaseWorkerEarned` (стр. 89) — локальный
- `svc` (стр. 90) — локальный
- `legacyFixedAmount` (стр. 91) — локальный
- `formatBookingInstant` (стр. 95) — локальный
- `date` (стр. 97) — локальный
- `TaskTimer` (стр. 103) — локальный
- `WorkerApp` (стр. 112)
- `workerId` (стр. 132) — локальный
- `myNotifications` (стр. 162) — локальный
- `unreadCount` (стр. 164) — локальный
- `isBroadcast` (стр. 170) — локальный
- `refreshRef` (стр. 174) — локальный
- `tick` (стр. 178) — локальный
- `todayTasks` (стр. 186) — локальный
- `glass` (стр. 190) — локальный
- `bg` (стр. 191) — локальный
- `text` (стр. 192) — локальный
- `sub` (стр. 193) — локальный
- `primary` (стр. 194) — локальный
- `accent` (стр. 195) — локальный
- `surface` (стр. 196) — локальный
- `closeStart` (стр. 198) — локальный
- `handleStartTask` (стр. 204) — локальный
- `updated` (стр. 210) — локальный
- `openFinishModal` (стр. 220) — локальный
- `handleFinish` (стр. 229) — локальный
- `nextNote` (стр. 235) — локальный
- `updated` (стр. 239) — локальный
- `headerTitle` (стр. 272) — локальный
- `isMyService` (стр. 352) — локальный
- `isOutsource` (стр. 353) — локальный
- `myBaseLink` (стр. 392) — локальный
- `myAdditionalServices` (стр. 393) — локальный
- `baseEarned` (стр. 395) — локальный
- `additionalEarned` (стр. 396) — локальный
- `total` (стр. 397) — локальный
- `earned` (стр. 408) — локальный
- `created` (стр. 460) — локальный
- `started` (стр. 461) — локальный
- `completed` (стр. 462) — локальный
- `isActive` (стр. 548) — локальный
- `isOwnerMsg` (стр. 685) — локальный

### frontend/src/app/components/worker/WorkerCalendar.tsx (540 строк)

- `WORKER_CALENDAR_WEEKDAYS` (стр. 33) — локальный
- `WORKER_CALENDAR_MONTHS` (стр. 34) — локальный
- `WORKER_CALENDAR_DEFAULT_OPEN` (стр. 38) — локальный
- `WORKER_CALENDAR_DEFAULT_CLOSE` (стр. 39) — локальный
- `WORKER_CALENDAR_LOAD_COLORS` (стр. 41) — локальный
- `workerParseBookingMinutes` (стр. 47) — локальный
- `match` (стр. 48) — локальный
- `hours` (стр. 50) — локальный
- `minutes` (стр. 51) — локальный
- `workerScheduleTimeToMinutes` (стр. 56) — локальный
- `workerMonthTitle` (стр. 60) — локальный
- `workerBuildMonthCells` (стр. 64) — локальный
- `year` (стр. 65) — локальный
- `month` (стр. 66) — локальный
- `first` (стр. 67) — локальный
- `offset` (стр. 69) — локальный
- `daysInMonth` (стр. 70) — локальный
- `date` (стр. 76) — локальный
- `workerCalendarDayHours` (стр. 85) — локальный
- `parsedDate` (стр. 86) — локальный
- `daySchedule` (стр. 90) — локальный
- `open` (стр. 94) — локальный
- `close` (стр. 95) — локальный
- `workerCalendarLoadTone` (стр. 99) — локальный
- `ratio` (стр. 101) — локальный
- `workerGroupBookingsByHour` (стр. 111) — локальный
- `timed` (стр. 116) — локальный
- `hourLabel` (стр. 119) — локальный
- `slotEnd` (стр. 120) — локальный
- `slotBookings` (стр. 121) — локальный
- `start` (стр. 123) — локальный
- `workerCalendarStatusLabel` (стр. 135) — локальный
- `workerCalendarStatusBadge` (стр. 156) — локальный
- `WorkerCalendar` (стр. 192)
- `myExtras` (стр. 210) — локальный
- `isMainParticipant` (стр. 213) — локальный
- `bookingsByDate` (стр. 218) — локальный
- `monthCells` (стр. 219) — локальный
- `monthLabel` (стр. 220) — локальный
- `monthLoads` (стр. 221) — локальный
- `monthMaxLoad` (стр. 224) — локальный
- `dayBookings` (стр. 226) — локальный
- `dayHours` (стр. 227) — локальный
- `hourSlots` (стр. 228) — локальный
- `untimedBookings` (стр. 229) — локальный
- `dayTitle` (стр. 230) — локальный
- `carTitle` (стр. 236) — локальный
- `car` (стр. 237) — локальный
- `plate` (стр. 238) — локальный
- `statusLine` (стр. 247) — локальный
- `extras` (стр. 248) — локальный
- `today` (стр. 299) — локальный
- `dayItems` (стр. 319) — локальный
- `loadTone` (стр. 320) — локальный
- `loadWidth` (стр. 321) — локальный
- `isToday` (стр. 324) — локальный
- `today` (стр. 399) — локальный
- `extras` (стр. 451) — локальный
- `isMain` (стр. 452) — локальный
- `extras` (стр. 503) — локальный
- `isMain` (стр. 504) — локальный

### frontend/src/app/components/worker/workerTasks.test.ts (74 строк)

- `worker` (стр. 6) — локальный
- `other` (стр. 7) — локальный
- `today` (стр. 8) — локальный
- `tomorrow` (стр. 9) — локальный
- `task` (стр. 10) — локальный
- `extra` (стр. 14) — локальный
- `foreign` (стр. 18) — локальный
- `january` (стр. 22) — локальный
- `december` (стр. 23) — локальный
- `iso` (стр. 33) — локальный
- `before` (стр. 39) — локальный
- `after` (стр. 40) — локальный
- `records` (стр. 49) — локальный
- `records` (стр. 67) — локальный
- `calendar` (стр. 68) — локальный

### frontend/src/app/components/worker/workerTasks.ts (73 строк)

- `workerMonthKey` (стр. 6)
- `needsCalendarHistory` (стр. 11)
- `firstLoadedDay` (стр. 13) — локальный
- `isCalendarHistoryMerge` (стр. 26)
- `rows` (стр. 29) — локальный
- `dayLabel` (стр. 33) — локальный
- `isWorkerTask` (стр. 37)
- `upcomingWorkerDays` (стр. 42)
- `days` (стр. 43) — локальный
- `tasks` (стр. 45) — локальный
- `searchWorkerCalendar` (стр. 51)
- `matches` (стр. 54) — локальный
- `missing` (стр. 55) — локальный
- `candidates` (стр. 57) — локальный
- `groupWorkerCalendar` (стр. 62)
- `date` (стр. 65) — локальный

### frontend/src/app/components/worker/workerTimers.test.ts (55 строк)

- `request` (стр. 11) — локальный
- `pending` (стр. 14) — локальный
- `page` (стр. 24) — локальный
- `tick` (стр. 26) — локальный
- `stop` (стр. 27) — локальный
- `start` (стр. 47) — локальный

### frontend/src/app/components/worker/workerTimers.ts (45 строк)

- `withWorkerTimeout` (стр. 2)
- `controller` (стр. 3) — локальный
- `timer` (стр. 4) — локальный
- `runWhileVisible` (стр. 18)
- `onVisibilityChange` (стр. 20) — локальный
- `bookingStartTime` (стр. 34)
- `time` (стр. 37) — локальный
- `elapsedTime` (стр. 41)
- `seconds` (стр. 42) — локальный

### frontend/src/app/constants/cancelReasons.ts (26 строк)

- `CANCEL_REASONS` (стр. 2)
- `cancelReasonLabel` (стр. 17)
- `value` (стр. 18) — локальный
- `isRefusalStatus` (стр. 24)

### frontend/src/app/constants/referralSources.ts (10 строк)

- `REFERRAL_SOURCES` (стр. 1)

### frontend/src/app/context/AppContext.tsx (2265 строк)

- `newClientRequestId` (стр. 287)
- `g` (стр. 288) — локальный
- `EMPTY_CONTENT` (стр. 1027)
- `timeToMinutes` (стр. 1049) — локальный
- `minutesToTime` (стр. 1056) — локальный
- `hours` (стр. 1057) — локальный
- `minutes` (стр. 1058) — локальный
- `buildTimeSlots` (стр. 1062) — локальный
- `timeRangesOverlap` (стр. 1070) — локальный
- `AppContext` (стр. 1074) — локальный
- `normalizeWorker` (стр. 1076) — локальный
- `normalizeBooking` (стр. 1092) — локальный
- `normalizeBootstrap` (стр. 1103) — локальный
- `checkConsent` (стр. 1120) — локальный
- `response` (стр. 1121) — локальный
- `AppProvider` (стр. 1125)
- `THEME_OVERRIDE_KEY` (стр. 1134) — локальный
- `readThemeOverride` (стр. 1135) — локальный
- `raw` (стр. 1137) — локальный
- `writeThemeOverride` (стр. 1143) — локальный
- `override` (стр. 1152) — локальный
- `syncDates` (стр. 1178) — локальный
- `now` (стр. 1180) — локальный
- `nextDay` (стр. 1181) — локальный
- `todayLabel` (стр. 1192) — локальный
- `tomorrowLabel` (стр. 1193) — локальный
- `applyBootstrap` (стр. 1195) — локальный
- `normalized` (стр. 1196) — локальный
- `params` (стр. 1230) — локальный
- `older` (стр. 1239) — локальный
- `startRolePreview` (стр. 1246) — локальный
- `bootstrap` (стр. 1250) — локальный
- `stopRolePreview` (стр. 1263) — локальный
- `bootstrap` (стр. 1267) — локальный
- `handleError` (стр. 1280) — локальный
- `message` (стр. 1281) — локальный
- `restoreSession` (стр. 1286) — локальный
- `refreshActiveSessions` (стр. 1296) — локальный
- `applyTelegramTheme` (стр. 1300) — локальный
- `root` (стр. 1304) — локальный
- `theme` (стр. 1305) — локальный
- `cssVar` (стр. 1308) — локальный
- `tg` (стр. 1315) — локальный
- `logout` (стр. 1332) — локальный
- `loginClient` (стр. 1360) — локальный
- `bootstrap` (стр. 1364) — локальный
- `linkStaff` (стр. 1378) — локальный
- `bootstrap` (стр. 1382) — локальный
- `switchRole` (стр. 1396) — локальный
- `bootstrap` (стр. 1400) — локальный
- `updateClientProfile` (стр. 1414) — локальный
- `payload` (стр. 1415) — локальный
- `saved` (стр. 1416) — локальный
- `remindAdminAboutInactiveClients` (стр. 1420) — локальный
- `response` (стр. 1421) — локальный
- `addClient` (стр. 1425) — локальный
- `created` (стр. 1426) — локальный
- `normalized` (стр. 1427) — локальный
- `updateClientCard` (стр. 1432) — локальный
- `saved` (стр. 1433) — локальный
- `normalized` (стр. 1434) — локальный
- `deleteClient` (стр. 1438) — локальный
- `listDepositClients` (стр. 1443) — локальный
- `items` (стр. 1444) — локальный
- `getDepositOverview` (стр. 1448) — локальный
- `overview` (стр. 1449) — локальный
- `updateDepositSubscription` (стр. 1457) — локальный
- `overview` (стр. 1458) — локальный
- `depositTopUp` (стр. 1466) — локальный
- `txn` (стр. 1467) — локальный
- `depositAdjust` (стр. 1471) — локальный
- `overview` (стр. 1472) — локальный
- `depositRecordWash` (стр. 1480) — локальный
- `overview` (стр. 1481) — локальный
- `depositSettleMonth` (стр. 1489) — локальный
- `overview` (стр. 1490) — локальный
- `resolveOwnerExportDelivery` (стр. 1504) — локальный
- `failedCount` (стр. 1506) — локальный
- `downloadDepositExport` (стр. 1521) — локальный
- `downloadDepositExportAll` (стр. 1525) — локальный
- `sendDepositExport` (стр. 1529) — локальный
- `sendDepositExportAll` (стр. 1533) — локальный
- `addBooking` (стр. 1537) — локальный
- `keyed` (стр. 1539) — локальный
- `saved` (стр. 1540) — локальный
- `created` (стр. 1541) — локальный
- `existingClient` (стр. 1546) — локальный
- `nextClient` (стр. 1547) — локальный
- `updateBooking` (стр. 1571) — локальный
- `saved` (стр. 1572) — локальный
- `updated` (стр. 1573) — локальный
- `deleteBooking` (стр. 1586) — локальный
- `saved` (стр. 1587) — локальный
- `addBookingService` (стр. 1593) — локальный
- `saved` (стр. 1594) — локальный
- `updated` (стр. 1595) — локальный
- `addBookingAdditionalService` (стр. 1601) — локальный
- `saved` (стр. 1602) — локальный
- `updated` (стр. 1603) — локальный
- `updateBookingAdditionalService` (стр. 1609) — локальный
- `saved` (стр. 1610) — локальный
- `updated` (стр. 1611) — локальный
- `removeBookingAdditionalService` (стр. 1617) — локальный
- `saved` (стр. 1618) — локальный
- `updated` (стр. 1619) — локальный
- `addNotification` (стр. 1625) — локальный
- `created` (стр. 1626) — локальный
- `markNotificationRead` (стр. 1646) — локальный
- `markAllNotificationsRead` (стр. 1651) — локальный
- `refreshNotifications` (стр. 1665) — локальный
- `list` (стр. 1666) — локальный
- `sendWorkerBroadcast` (стр. 1674) — локальный
- `body` (стр. 1675) — локальный
- `result` (стр. 1676) — локальный
- `takeNotificationToWork` (стр. 1681) — локальный
- `updated` (стр. 1682) — локальный
- `completeNotificationTask` (стр. 1686) — локальный
- `updated` (стр. 1687) — локальный
- `addStockItem` (стр. 1691) — локальный
- `created` (стр. 1692) — локальный
- `updateStockItem` (стр. 1696) — локальный
- `updated` (стр. 1697) — локальный
- `writeOffStock` (стр. 1701) — локальный
- `updated` (стр. 1702) — локальный
- `getWriteOffHistory` (стр. 1706) — локальный
- `deleteStockItem` (стр. 1710) — локальный
- `addStockCategory` (стр. 1715) — локальный
- `created` (стр. 1716) — локальный
- `updateStockCategory` (стр. 1720) — локальный
- `updated` (стр. 1721) — локальный
- `deleteStockCategory` (стр. 1725) — локальный
- `addExpense` (стр. 1734) — локальный
- `created` (стр. 1735) — локальный
- `addIncome` (стр. 1739) — локальный
- `created` (стр. 1740) — локальный
- `updateExpense` (стр. 1744) — локальный
- `updated` (стр. 1745) — локальный
- `updateIncome` (стр. 1749) — локальный
- `updated` (стр. 1750) — локальный
- `addPenalty` (стр. 1754) — локальный
- `revokePenalty` (стр. 1759) — локальный
- `revokeAllPenalties` (стр. 1764) — локальный
- `createTelegramLinkCode` (стр. 1769) — локальный
- `created` (стр. 1770) — локальный
- `downloadOwnerExport` (стр. 1774) — локальный
- `fallback` (стр. 1775) — локальный
- `qs` (стр. 1778) — локальный
- `qstr` (стр. 1783) — локальный
- `sendOwnerExportToTelegram` (стр. 1789) — локальный
- `fallback` (стр. 1790) — локальный
- `qs` (стр. 1793) — локальный
- `qstr` (стр. 1798) — локальный
- `sendOwnerSummaryReport` (стр. 1804) — локальный
- `response` (стр. 1805) — локальный
- `failedCount` (стр. 1809) — локальный
- `dispatchOwnerReminders` (стр. 1815) — локальный
- `saveServices` (стр. 1825) — локальный
- `saveBoxes` (стр. 1830) — локальный
- `saveSchedule` (стр. 1834) — локальный
- `saveAdminProfile` (стр. 1838) — локальный
- `saved` (стр. 1839) — локальный
- `saveAdminNotificationSettings` (стр. 1843) — локальный
- `saved` (стр. 1844) — локальный
- `saveWorkerProfile` (стр. 1848) — локальный
- `saved` (стр. 1849) — локальный
- `normalized` (стр. 1850) — локальный
- `saveWorkerNotificationSettings` (стр. 1857) — локальный
- `saved` (стр. 1858) — локальный
- `saveOwnerCompany` (стр. 1865) — локальный
- `saved` (стр. 1866) — локальный
- `saveOwnerNotificationSettings` (стр. 1870) — локальный
- `saved` (стр. 1871) — локальный
- `saveOwnerIntegrations` (стр. 1875) — локальный
- `saved` (стр. 1876) — локальный
- `saveOwnerSecurity` (стр. 1880) — локальный
- `saved` (стр. 1881) — локальный
- `saveWorkerSettings` (стр. 1885) — локальный
- `saved` (стр. 1886) — локальный
- `saveAdminWorkerPayroll` (стр. 1890) — локальный
- `params` (стр. 1892) — локальный
- `saved` (стр. 1897) — локальный
- `normalized` (стр. 1898) — локальный
- `nextWorker` (стр. 1900) — локальный
- `setOwnerMasterRole` (стр. 1905) — локальный
- `saved` (стр. 1906) — локальный
- `normalized` (стр. 1907) — локальный
- `exists` (стр. 1909) — локальный
- `saveContent` (стр. 1916) — локальный
- `saved` (стр. 1917) — локальный
- `createPayrollEntry` (стр. 1921) — локальный
- `submitConsent` (стр. 1926) — локальный
- `listShiftChecklists` (стр. 1930) — локальный
- `entries` (стр. 1931) — локальный
- `submitShiftChecklist` (стр. 1935) — локальный
- `entry` (стр. 1936) — локальный
- `listAdminShiftInspections` (стр. 1943) — локальный
- `entries` (стр. 1944) — локальный
- `submitAdminShiftInspection` (стр. 1952) — локальный
- `entry` (стр. 1959) — локальный
- `openShiftForMasters` (стр. 1970) — локальный

### frontend/src/app/context/notifications.test.ts (26 строк)

- `row` (стр. 4) — локальный
- `incoming` (стр. 8) — локальный
- `current` (стр. 9) — локальный
- `copy` (стр. 12) — локальный
- `updated` (стр. 20) — локальный

### frontend/src/app/context/notifications.ts (15 строк)

- `reconcileNotifications` (стр. 7)
- `prev` (стр. 9) — локальный

### frontend/src/app/context/sessionRequests.test.ts (114 строк)

- `current` (стр. 5) — локальный
- `older` (стр. 6) — локальный
- `merged` (стр. 12) — локальный
- `session` (стр. 17) — локальный
- `recent` (стр. 18) — локальный
- `setup` (стр. 21) — локальный
- `fetch` (стр. 22) — локальный
- `pages` (стр. 23) — локальный
- `apply` (стр. 24) — локальный
- `history` (стр. 25) — локальный
- `requests` (стр. 26) — локальный
- `r` (стр. 32) — локальный
- `actor` (стр. 47) — локальный
- `compact` (стр. 48) — локальный
- `pages` (стр. 49) — локальный
- `apply` (стр. 50) — локальный
- `history` (стр. 51) — локальный
- `r` (стр. 52) — локальный
- `r` (стр. 65) — локальный
- `save` (стр. 67) — локальный
- `first` (стр. 68) — локальный
- `second` (стр. 74) — локальный
- `r` (стр. 81) — локальный
- `r` (стр. 91) — локальный
- `r` (стр. 102) — локальный
- `refresh` (стр. 104) — локальный
- `read` (стр. 109) — локальный

### frontend/src/app/context/sessionRequests.ts (159 строк)

- `mergeBookingHistory` (стр. 6)
- `rows` (стр. 8) — локальный
- `days` (стр. 13) — локальный
- `day` (стр. 14) — локальный
- `checkSession` (стр. 41) — локальный
- `createSessionRequests` (стр. 50)
- `start` (стр. 59) — локальный
- `restore` (стр. 64) — локальный
- `request` (стр. 66) — локальный
- `clear` (стр. 75) — локальный
- `beginBookingChange` (стр. 80) — локальный
- `current` (стр. 81) — локальный
- `readPages` (стр. 88) — локальный
- `page` (стр. 92) — локальный
- `loadBookingHistory` (стр. 102) — локальный
- `current` (стр. 103) — локальный
- `previous` (стр. 106) — локальный
- `revision` (стр. 110) — локальный
- `rows` (стр. 111) — локальный
- `refreshBootstrap` (стр. 122) — локальный
- `current` (стр. 123) — локальный
- `previous` (стр. 125) — локальный
- `request` (стр. 126) — локальный
- `revision` (стр. 129) — локальный
- `data` (стр. 130) — локальный
- `from` (стр. 134) — локальный
- `keepFullHistory` (стр. 137) — локальный
- `rows` (стр. 139) — локальный

### frontend/src/app/hooks/useFinanceQuery.ts (44 строк)

- `financePath` (стр. 4)
- `params` (стр. 6) — локальный
- `useFinanceQuery` (стр. 17)
- `current` (стр. 37) — локальный

### frontend/src/app/hooks/useTelegramBackButton.ts (23 строк)

- `useTelegramBackButton` (стр. 4)
- `tg` (стр. 6) — локальный
- `btn` (стр. 7) — локальный

### frontend/src/app/hooks/useTelegramMainButton.ts (39 строк)

- `useTelegramMainButton` (стр. 4)
- `tg` (стр. 11) — локальный
- `btn` (стр. 12) — локальный

### frontend/src/app/hooks/useTelegramSetup.ts (15 строк)

- `useTelegramSetup` (стр. 11)

### frontend/src/app/hooks/useWorkerAssignments.test.ts (59 строк)

- `rental` (стр. 4) — локальный
- `worker` (стр. 5) — локальный
- `drafts` (стр. 9) — локальный
- `service` (стр. 20) — локальный
- `drafts` (стр. 27) — локальный
- `chosen` (стр. 28) — локальный
- `changed` (стр. 30) — локальный
- `saved` (стр. 33) — локальный
- `chosen` (стр. 38) — локальный
- `second` (стр. 52) — локальный
- `first` (стр. 53) — локальный
- `team` (стр. 54) — локальный
- `fixed` (стр. 56) — локальный

### frontend/src/app/hooks/useWorkerAssignments.ts (51 строк)

- `newAssignment` (стр. 13)
- `editPercent` (стр. 17)
- `percent` (стр. 18) — локальный
- `isRental` (стр. 26) — локальный
- `boxRental` (стр. 27) — локальный
- `assignmentPercents` (стр. 31)
- `useRentalRate` (стр. 38) — локальный
- `percent` (стр. 42) — локальный
- `useWorkerAssignments` (стр. 47)
- `service` (стр. 49) — локальный

### frontend/src/app/utils/availableMaterials.test.ts (27 строк)

- `categories` (стр. 5) — локальный
- `items` (стр. 11) — локальный

### frontend/src/app/utils/availableMaterials.ts (22 строк)

- `availableMaterials` (стр. 3)
- `children` (стр. 6) — локальный
- `siblings` (стр. 9) — локальный
- `ids` (стр. 14) — локальный
- `categoryName` (стр. 18) — локальный

### frontend/src/app/utils/bookingClient.ts (40 строк)

- `resolveBookingNote` (стр. 16)
- `findBookingClient` (стр. 21)
- `phone` (стр. 26) — локальный
- `matches` (стр. 27) — локальный
- `plate` (стр. 33) — локальный
- `matches` (стр. 36) — локальный

### frontend/src/app/utils/bookingHistory.test.ts (47 строк)

- `booking` (стр. 7) — локальный
- `makeBooking` (стр. 25) — локальный
- `history` (стр. 28) — локальный

### frontend/src/app/utils/bookingSearch.test.ts (26 строк)

- `row` (стр. 5) — локальный
- `bookings` (стр. 9) — локальный

### frontend/src/app/utils/bookingSearch.ts (95 строк)

- `normalizeText` (стр. 20) — локальный
- `compactText` (стр. 21) — локальный
- `normalizePlate` (стр. 22) — локальный
- `phoneDigits` (стр. 25) — локальный
- `digits` (стр. 26) — локальный
- `searchIndex` (стр. 41) — локальный
- `quickFields` (стр. 43) — локальный
- `cached` (стр. 45) — локальный
- `prepared` (стр. 49) — локальный
- `searchableFields` (стр. 59) — локальный
- `fields` (стр. 60) — локальный
- `searchBookings` (стр. 76)
- `text` (стр. 77) — локальный
- `terms` (стр. 80) — локальный
- `plate` (стр. 81) — локальный
- `phone` (стр. 82) — локальный
- `compact` (стр. 83) — локальный
- `stored` (стр. 87) — локальный
- `fields` (стр. 90) — локальный

### frontend/src/app/utils/clientHistory.ts (64 строк)

- `getClientHistories` (стр. 16)
- `histories` (стр. 17) — локальный
- `dates` (стр. 18) — локальный
- `elapsed` (стр. 33) — локальный
- `ACTIVE_STATUSES` (стр. 55) — локальный
- `getNextClientBooking` (стр. 57)
- `startOfToday` (стр. 58) — локальный
- `booking` (стр. 60) — локальный
- `date` (стр. 61) — локальный

### frontend/src/app/utils/complaints.ts (44 строк)

- `MAX_WORKER_PERCENT` (стр. 3)
- `COMPLAINT_THRESHOLD` (стр. 4)
- `COMPLAINT_PERCENT_DEDUCTION` (стр. 5)
- `clampPercent` (стр. 9) — локальный
- `complaintEndAt` (стр. 13) — локальный
- `isComplaintActive` (стр. 20)
- `getComplaintPenaltyState` (стр. 24)
- `activeComplaints` (стр. 25) — локальный
- `endTimes` (стр. 26) — локальный
- `reductionActive` (стр. 29) — локальный
- `reductionUntil` (стр. 30) — локальный
- `normalizedBasePercent` (стр. 31) — локальный
- `effectivePercent` (стр. 32) — локальный

### frontend/src/app/utils/date.ts (73 строк)

- `formatDate` (стр. 1)
- `day` (стр. 2) — локальный
- `month` (стр. 3) — локальный
- `year` (стр. 4) — локальный
- `parseDate` (стр. 8)
- `parseFlexibleDate` (стр. 13)
- `parsed` (стр. 18) — локальный
- `parsed` (стр. 24) — локальный
- `combineDateTime` (стр. 30)
- `baseDate` (стр. 31) — локальный
- `next` (стр. 35) — локальный
- `isPastTimeSlot` (стр. 40)
- `bookingDate` (стр. 41) — локальный
- `current` (стр. 43) — локальный
- `getUpcomingDates` (стр. 48)
- `date` (стр. 50) — локальный
- `getScheduleDayIndex` (стр. 57)
- `startOfDay` (стр. 61)
- `next` (стр. 62) — локальный
- `getLastNDates` (стр. 67)
- `date` (стр. 69) — локальный

### frontend/src/app/utils/moneySplit.test.ts (20 строк)

- `workers` (стр. 6) — локальный
- `service` (стр. 10) — локальный
- `workers` (стр. 17) — локальный

### frontend/src/app/utils/moneySplit.ts (143 строк)

- `num` (стр. 24) — локальный
- `n` (стр. 26) — локальный
- `dopWorkerEarned` (стр. 33)
- `price` (стр. 34) — локальный
- `proposed` (стр. 37) — локальный
- `earned` (стр. 40) — локальный
- `mainWorkerEarned` (стр. 48)
- `safeBase` (стр. 54) — локальный
- `earned` (стр. 55) — локальный
- `amount` (стр. 59) — локальный
- `amount` (стр. 65) — локальный
- `percentWorkers` (стр. 69) — локальный
- `proposed` (стр. 72) — локальный
- `amount` (стр. 73) — локальный
- `value` (стр. 81) — локальный
- `proposedPool` (стр. 82) — локальный
- `pool` (стр. 84) — локальный
- `weights` (стр. 85) — локальный
- `weightSum` (стр. 86) — локальный
- `formulaTailError` (стр. 116)
- `ownersEnabled` (стр. 117) — локальный
- `ownerType` (стр. 118) — локальный
- `ownerValue` (стр. 119) — локальный
- `piggyType` (стр. 120) — локальный
- `bookingOutsourceTotal` (стр. 130)
- `bookingMainOutsource` (стр. 141)

### frontend/src/app/utils/useVisualViewport.ts (46 строк)

- `useVisualViewport` (стр. 13)
- `vv` (стр. 15) — локальный
- `vv` (стр. 23) — локальный
- `handler` (стр. 26) — локальный
- `computeModalMaxHeight` (стр. 41)

### frontend/src/app/utils/validation.test.ts (115 строк)

- `full` (стр. 90) — локальный
- `old` (стр. 112) — локальный

### frontend/src/app/utils/validation.ts (165 строк)

- `CYR` (стр. 6) — локальный
- `NAME_PATTERN` (стр. 7) — локальный
- `VEHICLE_PATTERN` (стр. 8) — локальный
- `REPEATED_VEHICLE_PATTERN` (стр. 9) — локальный
- `PLATE_ALLOWED_LETTERS` (стр. 10) — локальный
- `PLATE_PATTERN` (стр. 39) — локальный
- `MOTORCYCLE_PLATE_PATTERN` (стр. 40) — локальный
- `normalizePersonName` (стр. 42)
- `validatePersonName` (стр. 46)
- `normalized` (стр. 47) — локальный
- `validatePhoneValue` (стр. 53)
- `digits` (стр. 54) — локальный
- `normalized` (стр. 56) — локальный
- `normalizeVehicleInput` (стр. 63)
- `validateVehicleName` (стр. 67)
- `normalized` (стр. 68) — локальный
- `lettersOnly` (стр. 69) — локальный
- `plateExpectedAtPosition` (стр. 78) — локальный
- `normalizePlateInput` (стр. 88)
- `expected` (стр. 98) — локальный
- `mapped` (стр. 100) — локальный
- `validatePlateValue` (стр. 117)
- `normalized` (стр. 119) — локальный
- `normalized` (стр. 127) — локальный
- `hasEmptyVehicles` (стр. 137) — локальный
- `isClientCardIncomplete` (стр. 142)
- `weekAgo` (стр. 152) — локальный
- `created` (стр. 153) — локальный

### frontend/src/main.tsx (6 строк)

## Carwash — лендинг (carwash/src)

### carwash/src/api.ts (154 строк)

- `API_BASE` (стр. 1) — локальный
- `MOJIBAKE_ENCODINGS` (стр. 7) — локальный
- `encodeMapCache` (стр. 9) — локальный
- `getEncodeMap` (стр. 10) — локальный
- `cached` (стр. 11) — локальный
- `map` (стр. 13) — локальный
- `bytes` (стр. 15) — локальный
- `chars` (стр. 17) — локальный
- `ch` (стр. 19) — локальный
- `ch` (стр. 24) — локальный
- `encodeWith` (стр. 31) — локальный
- `map` (стр. 32) — локальный
- `out` (стр. 33) — локальный
- `b` (стр. 35) — локальный
- `decodeUtf8Strict` (стр. 42) — локальный
- `cyrCount` (стр. 50) — локальный
- `m` (стр. 51) — локальный
- `looksLikeFixedMojibake` (стр. 60) — локальный
- `repairStep` (стр. 70) — локальный
- `variants` (стр. 71) — локальный
- `seen` (стр. 73) — локальный
- `bytes` (стр. 76) — локальный
- `fixed` (стр. 78) — локальный
- `repairMojibake` (стр. 89) — локальный
- `step` (стр. 93) — локальный
- `repairNested` (стр. 100) — локальный
- `fixedKey` (стр. 107) — локальный
- `fetchContent` (стр. 143)
- `res` (стр. 151) — локальный

### carwash/src/app/App.tsx (37 строк)

- `App` (стр. 12)
- `contactRef` (стр. 15) — локальный
- `handleBook` (стр. 17) — локальный

### carwash/src/app/components/Contact.tsx (283 строк)

- `Contact` (стр. 9)
- `handleSubmit` (стр. 28) — локальный

### carwash/src/app/components/figma/ImageWithFallback.tsx (27 строк)

- `ImageWithFallback` (стр. 6)
- `handleError` (стр. 9) — локальный

### carwash/src/app/components/Footer.tsx (95 строк)

- `Footer` (стр. 3)
- `year` (стр. 4) — локальный

### carwash/src/app/components/Hero.tsx (112 строк)

- `stats` (стр. 6) — локальный
- `Hero` (стр. 12)
- `scrollToServices` (стр. 13) — локальный

### carwash/src/app/components/Navbar.tsx (114 строк)

- `navLinks` (стр. 4) — локальный
- `Navbar` (стр. 12)
- `onScroll` (стр. 17) — локальный
- `handleNav` (стр. 22) — локальный
- `el` (стр. 24) — локальный

### carwash/src/app/components/Pricing.tsx (195 строк)

- `FALLBACK_PLANS` (стр. 6) — локальный
- `Pricing` (стр. 58)
- `plans` (стр. 59) — локальный
- `q` (стр. 73) — локальный
- `visiblePlans` (стр. 74) — локальный

### carwash/src/app/components/Services.tsx (208 строк)

- `Services` (стр. 59)
- `services` (стр. 64) — локальный
- `q` (стр. 66) — локальный
- `visibleServices` (стр. 67) — локальный
- `ServiceCard` (стр. 123) — локальный

### carwash/src/app/components/ServiceSearchInput.tsx (33 строк)

- `ServiceSearchInput` (стр. 13)

### carwash/src/app/components/Testimonials.tsx (134 строк)

- `reviews` (стр. 3) — локальный
- `Testimonials` (стр. 42)

### carwash/src/app/useContent.ts (16 строк)

- `useContent` (стр. 4)

### carwash/src/main.tsx (7 строк)

## Showcase — лендинг (Showcase/src)

### Showcase/src/app/App.tsx (26 строк)

- `App` (стр. 11)

### Showcase/src/app/components/BookingSection.tsx (215 строк)

- `services` (стр. 5) — локальный
- `vehicles` (стр. 14) — локальный
- `BookingSection` (стр. 16)
- `serviceRef` (стр. 22) — локальный
- `handleChange` (стр. 24) — локальный
- `handleSubmit` (стр. 28) — локальный
- `serviceFiltered` (стр. 39) — локальный

### Showcase/src/app/components/figma/ImageWithFallback.tsx (27 строк)

- `ImageWithFallback` (стр. 6)
- `handleError` (стр. 9) — локальный

### Showcase/src/app/components/Footer.tsx (91 строк)

- `Footer` (стр. 3)

### Showcase/src/app/components/GallerySection.tsx (133 строк)

- `photos` (стр. 6) — локальный
- `GallerySection` (стр. 44)

### Showcase/src/app/components/HeroSection.tsx (85 строк)

- `HeroSection` (стр. 4)

### Showcase/src/app/components/Navbar.tsx (87 строк)

- `Navbar` (стр. 4)
- `onScroll` (стр. 9) — локальный
- `links` (стр. 14) — локальный

### Showcase/src/app/components/PricingSection.tsx (171 строк)

- `plans` (стр. 6) — локальный
- `PricingSection` (стр. 58)
- `q` (стр. 60) — локальный
- `visiblePlans` (стр. 61) — локальный

### Showcase/src/app/components/ServiceSearchInput.tsx (33 строк)

- `ServiceSearchInput` (стр. 13)

### Showcase/src/app/components/ServicesSection.tsx (140 строк)

- `services` (стр. 6) — локальный
- `ServicesSection` (стр. 60)
- `q` (стр. 62) — локальный
- `visibleServices` (стр. 63) — локальный
- `Icon` (стр. 102) — локальный
- `colorCls` (стр. 103) — локальный

### Showcase/src/app/components/TestimonialsSection.tsx (111 строк)

- `testimonials` (стр. 4) — локальный
- `TestimonialsSection` (стр. 49)

### Showcase/src/main.tsx (7 строк)

## API (Vercel serverless)

### api/index.py (9 строк)

## Native (Electron)

### native/electron/src/main.js (200 строк)

- `path` (стр. 3) — локальный
- `net` (стр. 4) — локальный
- `PORT` (стр. 7) — локальный
- `BACKEND_URL` (стр. 8) — локальный
- `urlPolicy` (стр. 9) — локальный
- `resolveBackendDir` (стр. 18) — локальный
- `projectRoot` (стр. 23) — локальный
- `backendExeName` (стр. 27) — локальный
- `waitForPort` (стр. 31) — локальный
- `start` (стр. 33) — локальный
- `check` (стр. 34) — локальный
- `sock` (стр. 39) — локальный
- `killBackendTree` (стр. 56) — локальный
- `startBackend` (стр. 81) — локальный
- `backendDir` (стр. 82) — локальный
- `exe` (стр. 83) — локальный
- `createWindow` (стр. 109) — локальный
- `isThisWindow` (стр. 148) — локальный
- `cancel` (стр. 149) — локальный

### native/electron/src/url-policy.js (41 строк)

- `parseSafeUrl` (стр. 3) — локальный
- `url` (стр. 6) — локальный
- `createUrlPolicy` (стр. 14) — локальный
- `internalOrigins` (стр. 15) — локальный
- `isInternal` (стр. 20) — локальный
- `url` (стр. 21) — локальный
- `isExternal` (стр. 25) — локальный
- `url` (стр. 26) — локальный
- `classify` (стр. 32) — локальный

### native/electron/test/url-policy.test.js (38 строк)

- `test` (стр. 3) — локальный
- `assert` (стр. 4) — локальный
- `policy` (стр. 7) — локальный

## Скрипты и корневые файлы

- `scripts/generate_project_map.py`
- `scripts/repair_source_mojibake.py`
- `app.py`

## Недавно изменённые файлы

- `vercel.json` (2026-12-22 12:29)
- `training/frontend/vite.config.ts` (2026-12-22 12:29)
- `training/frontend/vercel.json` (2026-12-22 12:29)
- `training/frontend/src/styles/theme.css` (2026-12-22 12:29)
- `training/frontend/src/styles/tailwind.css` (2026-12-22 12:29)
- `training/frontend/src/styles/index.css` (2026-12-22 12:29)
- `training/frontend/src/styles/fonts.css` (2026-12-22 12:29)
- `training/frontend/src/imports/pasted_text/telegram-webapp-design.txt` (2026-12-22 12:29)
- `training/frontend/src/main.tsx` (2026-12-22 12:29)
- `training/frontend/src/app/utils/validation.ts` (2026-12-22 12:29)
- `training/frontend/src/app/utils/useVisualViewport.ts` (2026-12-22 12:29)
- `training/frontend/src/app/utils/date.ts` (2026-12-22 12:29)
- `training/frontend/src/app/utils/complaints.ts` (2026-12-22 12:29)
- `training/frontend/src/app/mocks/trainingStubs.ts` (2026-12-22 12:29)
- `training/frontend/src/app/hooks/useTelegramMainButton.ts` (2026-12-22 12:29)
