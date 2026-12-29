# PROJECT_MAP — карта проекта

> Автосгенерировано 2026-12-29 18:19 UTC. **НЕ РЕДАКТИРОВАТЬ ВРУЧНУЮ.**

**Обновление:**

```
python scripts/generate_project_map.py            # один раз
scripts\watch-project-map.bat                    # фоновый вотчер (перезапускается при изменениях)
python scripts/generate_project_map.py --install-hook  # git pre-commit хук (обновляет карту при коммите)
```

## Статистика

- Файлов кода: **611**
- Декораторов FastAPI: **181**
- Строк кода: **183 484**
- По расширениям: `.js`: 5, `.mjs`: 6, `.py`: 198, `.ts`: 74, `.tsx`: 328

## Архитектура

```mermaid
graph TD
    BE["backend/ — FastAPI + SQLAlchemy"] --> DB[("PostgreSQL / SQLite")]
    BOT["backend/bot.py — Telegram polling-бот"] --> DB
    FE["frontend/ — CRM-минапп (React/Vite): admin/owner/worker/client/accountant"] -->|HTTP /api| BE
    CWS["carwash/ — лендинг автомойки (React)"] -->|HTTP| BE
    SHOW["Showcase/ — лендинг-витрина (React)"] -->|HTTP| BE
    API["api/ — Vercel serverless (api/index.py)"] --> BE
    EL["native/electron/ — Windows-десктоп (Electron)"] -->|HTTP 127.0.0.1| BE
    QUEUE["crm_queue.py — Vercel Queues"] --> BE
```

## Дерево каталогов

```
concept1.0/
├── .github/
│   └── workflows/
│       └── ci.yml
├── api/
│   └── index.py
├── audit/
│   ├── scripts/
│   │   ├── backup_sqlite.py
│   │   ├── booking_matrix.py
│   │   ├── check_api_drift.py
│   │   ├── check_backend_batches.py
│   │   ├── check_contact_flows.py
│   │   ├── check_deployment.py
│   │   ├── check_test_isolation.py
│   │   ├── check_web_flows.py
│   │   ├── finance_checks.py
│   │   ├── measure_crm.py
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
│   │   ├── booking_changes.py
│   │   ├── booking_materials.py
│   │   ├── client_archive.py
│   │   ├── complaints.py
│   │   ├── config.py
│   │   ├── contacts.py
│   │   ├── database.py
│   │   ├── date_utils.py
│   │   ├── deposit_operations.py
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
│   │   ├── piggy_window.py
│   │   ├── polling.py
│   │   ├── record_integrity.py
│   │   ├── reminder_jobs.py
│   │   ├── report_queries.py
│   │   ├── request_identity.py
│   │   ├── reset_plan.py
│   │   ├── runtime_migrations.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── seed.py
│   │   ├── session_queries.py
│   │   ├── telegram_linking.py
│   │   └── vercel_jobs.py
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
│   │   ├── legacy_sqlite.py
│   │   ├── migrate_additional_services.py
│   │   ├── payroll_entry_dates.py
│   │   └── sync_client_schema.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── integrity_fixtures.py
│   │   ├── isolation.py
│   │   ├── test_additional_service_validation.py
│   │   ├── test_archive.py
│   │   ├── test_archive_split_zp_sync.py
│   │   ├── test_attendance_endpoints.py
│   │   ├── test_audit_2026_11_13.py
│   │   ├── test_audit_commands.py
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
│   │   ├── test_client_archive.py
│   │   ├── test_concurrent_booking_patch.py
│   │   ├── test_config.py
│   │   ├── test_contact_abuse.py
│   │   ├── test_content.py
│   │   ├── test_data_cleanup.py
│   │   ├── test_database_config.py
│   │   ├── test_delivery_integrity.py
│   │   ├── test_deposit.py
│   │   ├── test_deposit_guards.py
│   │   ├── test_deposit_queries.py
│   │   ├── test_desktop_storage.py
│   │   ├── test_double_booking.py
│   │   ├── test_error_notifier.py
│   │   ├── test_export_consistency.py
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
│   │   ├── test_piggy_window.py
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
│   │   ├── test_storage_runtime.py
│   │   ├── test_subtract_fits_net.py
│   │   ├── test_transaction_integrity.py
│   │   ├── test_upload_security.py
│   │   ├── test_v1_gaps.py
│   │   ├── test_wallet_query_budget.py
│   │   ├── test_watchdog.py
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
│   ├── build.py
│   ├── run_frozen.py
│   └── storage.py
├── docs/
│   ├── archive/
│   │   └── telegram-webapp-design.txt
│   └── BACKUP_RESTORE.md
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
│   ├── README.md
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
│   │   │   │   │   ├── ContactInbox.tsx
│   │   │   │   │   ├── DeliveryStatus.tsx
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
│   │   │   │   │   ├── ClientArchive.tsx
│   │   │   │   │   ├── ClientDirectoryNotice.tsx
│   │   │   │   │   ├── ClientVisitReport.tsx
│   │   │   │   │   ├── ConsentDialog.tsx
│   │   │   │   │   ├── EmptyState.tsx
│   │   │   │   │   ├── OutsourcerFields.tsx
│   │   │   │   │   ├── RolePreviewSwitcher.tsx
│   │   │   │   │   ├── ServiceSearchInput.tsx
│   │   │   │   │   ├── ServiceSearchSelect.tsx
│   │   │   │   │   ├── Skeleton.tsx
│   │   │   │   │   ├── SourceBadge.tsx
│   │   │   │   │   ├── useStockReceipt.ts
│   │   │   │   │   └── useWriteOffHistory.ts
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
│   │   │   │   ├── requestIntent.test.ts
│   │   │   │   ├── requestIntent.ts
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
│       │   ├── backend-process.js
│       │   ├── main.js
│       │   └── url-policy.js
│       ├── test/
│       │   ├── backend-process.test.js
│       │   └── url-policy.test.js
│       ├── install-run.bat
│       └── package.json
├── portable/
│   ├── build-and-run.bat
│   ├── README.txt
│   └── start.bat
├── postman/
│   ├── environments/
│   │   └── New Environment.environment.yaml
│   └── globals/
│       └── workspace.globals.yaml
├── scripts/
│   ├── tests/
│   │   └── test_project_map.py
│   ├── tunnel/
│   │   ├── client.mjs
│   │   └── package.json
│   ├── assert-safe-for-tunnel.ps1
│   ├── generate_project_map.py
│   ├── install-tunnel-watchdog-task.ps1
│   ├── repair_source_mojibake.py
│   ├── resolve-python.ps1
│   ├── run-backend-local.bat
│   ├── run-backend-local.ps1
│   ├── run-bot-polling.bat
│   ├── run-bot-polling.ps1
│   ├── run-tunnel-watchdog.ps1
│   ├── start-project-map-watch.vbs
│   ├── start-tunnel-watchdog.bat
│   ├── start_localhostrun_tunnel.cmd
│   ├── start_pinggy_tunnel.cmd
│   ├── tunnel_watchdog.py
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
├── .gitignore
├── .pre-commit-config.yaml
├── .python-version
├── .vercelignore
├── AGENTS.md
├── amvera.yml
├── app.py
├── AUDIT_REPORT.md
├── crm_queue.py
├── DEPLOY_AMVERA.md
├── DEPLOY_RENDER_SUPABASE.md
├── DEPLOY_VERCEL.md
├── Dockerfile
├── pyproject.toml
├── REDESIGN_PLAN.md
├── render.yaml
├── requirements.txt
├── start-native.bat
└── vercel.json
```

## Backend (Python)

### backend/app/__init__.py (1 строк)

### backend/app/audit_log.py (44 строк)

Классы и функции (1):

- `def log_action(db: Session, *, action: str, session_data: dict | None=None, actor_id: str='', actor_role: str='', object_type: str | None=None, object_id: str | None=None, detail: str='') -> AuditLog:` (стр. 17)

### backend/app/authz.py (40 строк)

Классы и функции (1):

- `def authorize_role(session_data: dict | None, allowed: set[str], *, action: str) -> None:` (стр. 21)

### backend/app/booking_changes.py (216 строк)

Классы и функции (13):

- `def lock_booking(db: Session, booking_id: str, *, editing_services: bool=False) -> Booking:` (стр. 28)
- `def _outsource(booking: Booking):` (стр. 47)
- `class BookingBefore:` (стр. 52)
- `def BookingBefore.capture(cls, booking: Booking, worker_ids: set[str]) -> BookingBefore:` (стр. 69)
- `def BookingBefore.money_changed(self, booking: Booking) -> bool:` (стр. 77)
- `def BookingBefore.rescheduled(self, booking: Booking) -> bool:` (стр. 85)
- `def validate_worker(booking: Booking, payload: BookingUpdateRequest, updates: dict, actor_id: str) -> None:` (стр. 89)
- `def update_client_card(db: Session, booking: Booking, updates: dict[str, Any], now: datetime) -> None:` (стр. 106)
- `def move_accruals(db: Session, booking: Booking) -> None:` (стр. 123)
- `def cancel_unpaid_shares(db: Session, booking: Booking) -> None:` (стр. 135)
- `def apply_cancellation(booking: Booking, updates: dict, session_data: dict, now: datetime) -> None:` (стр. 144)
- `def _booking_workers_money_fp(booking: Booking) -> tuple:` (стр. 186)
- `def _booking_materials_money_fp(booking: Booking) -> tuple:` (стр. 203)

### backend/app/booking_materials.py (97 строк)

Классы и функции (6):

- `def is_material_expense(expense: Expense) -> bool:` (стр. 20)
- `def report_material_cost(booking: Booking, services: dict) -> int:` (стр. 24)
- `def validate_posted_materials(booking: Booking, incoming: list[BookingMaterialPayload]) -> None:` (стр. 40)
- `def allocated_materials(split: dict[str, Any]) -> int:` (стр. 53)
- `def _portions(weights: list[Decimal], target: Decimal) -> list[Decimal]:` (стр. 59)
- `def sync_material_costs(db: Session, booking: Booking, target: int, *, manual: bool) -> None:` (стр. 77)

### backend/app/client_archive.py (129 строк)

Классы и функции (6):

- `def change_archive(db: Session, client: Client, archived: bool, source: str, actor: dict | None=None) -> bool:` (стр. 16)
- `def _matches_number(value: str, digits: str) -> bool:` (стр. 47)
- `def phone_candidates(db: Session, phone: str, *, selected: Client | None=None) -> list[str]:` (стр. 54)
- `def unique_phone_match(db: Session, phone: str, *, candidates: list[str] | None=None) -> Client | None:` (стр. 76)
- `def restore_contact(db: Session, phone: str) -> None:` (стр. 90)
- `def restore_telegram(db: Session, event: dict) -> None:` (стр. 103)

### backend/app/complaints.py (100 строк)

Классы и функции (9):

- `class ComplaintStatus:` (стр. 17)
- `def as_utc(value: datetime) -> datetime:` (стр. 24)
- `def clamp_worker_percent(value: float) -> float:` (стр. 30)
- `def complaint_active_until(created_at: datetime) -> datetime:` (стр. 34)
- `def complaint_end_at(complaint: Any) -> datetime:` (стр. 38)
- `def complaint_is_active_at(complaint: Any, at: datetime | None=None) -> bool:` (стр. 48)
- `def complaint_status_for_percent(base_percent: float, complaints: Iterable[Any], *, at: datetime | None=None) -> ComplaintStatus:` (стр. 55)
- `def parse_booking_datetime(date_value: str, time_value: str) -> datetime | None:` (стр. 81)
- `def adjusted_booking_percent(assigned_percent: float, complaints: Iterable[Any], *, date_value: str, time_value: str, fallback: datetime | None=None) -> float:` (стр. 86)

### backend/app/config.py (361 строк)

Классы и функции (15):

- `def _default_data_dir() -> Path:` (стр. 16)
- `def _database_override() -> str | None:` (стр. 24)
- `def _storage_in_use(folder: Path) -> bool:` (стр. 28)
- `def _load_storage_dir() -> Path:` (стр. 37)
- `class Settings:` (стр. 82)
- `def _parse_bool(raw: str | None, default: bool) -> bool:` (стр. 119)
- `def _parse_positive_int(name: str, raw: str | None, default: int) -> int:` (стр. 125)
- `def _parse_telegram_delivery_mode(raw: str | None) -> str:` (стр. 135)
- `def _normalize_webhook_path(raw: str | None) -> str:` (стр. 142)
- `def _normalize_database_url(raw: str) -> str:` (стр. 149)
- `def _normalize_environment() -> tuple[str, bool]:` (стр. 157)
- `def _parse_cors_origins(raw: str, *, strong_environment: bool) -> tuple[str, ...]:` (стр. 174)
- `def _parse_permanent_telegram_owners(raw: str | None) -> tuple[tuple[str, str, str, str], ...]:` (стр. 191)
- `def _parse_creator_telegram_ids(raw: str | None) -> tuple[str, ...]:` (стр. 234)
- `def get_settings() -> Settings:` (стр. 256)

### backend/app/contacts.py (126 строк)

Классы и функции (4):

- `def _telegram_text(row: ContactRequest) -> str:` (стр. 27)
- `def save_contact(db: Session, payload: ContactPayload, chat_ids: list[str]) -> tuple[ContactReceipt, tuple[str, ...]]:` (стр. 41)
- `def save_contact.replay() -> ContactReceipt | None:` (стр. 48)
- `def contact_page(db: Session, before: str | None, size: int=25) -> ContactPage:` (стр. 88)

### backend/app/database.py (91 строк)

Классы и функции (6):

- `class Base(DeclarativeBase):` (стр. 17)
- `def _database_connection_config(raw_url: str, *, default_sslmode: str | None=None) -> tuple[str, dict[str, object]]:` (стр. 21)
- `def _sqlite_set_pragmas(dbapi_connection, _connection_record) -> None:` (стр. 49)
- `def insert_once(db: Session, model: type[Base], conflict_key: str, **values: object) -> None:` (стр. 62)
- `def get_db() -> Iterator[Session]:` (стр. 73)
- `def session_scope() -> Iterator[Session]:` (стр. 82)

### backend/app/date_utils.py (57 строк)

Классы и функции (5):

- `def business_timezone(name: str | None=None) -> tzinfo:` (стр. 8)
- `def parse_dmy(value: str) -> date:` (стр. 16)
- `def parse_date_param(value: str) -> date:` (стр. 33)
- `def parse_booking_wall_time(date_value: str, time_value: str) -> datetime | None:` (стр. 44)
- `def validate_range(date_from: date, date_to: date) -> None:` (стр. 55)

### backend/app/deposit_operations.py (75 строк)

Классы и функции (5):

- `def lock_client(db: Session, client_id: str, body_client_id: str) -> Client:` (стр. 16)
- `def require_active(client: Client) -> None:` (стр. 26)
- `def replay_transaction(db: Session, key: str | None, fingerprint: str | None) -> DepositTransaction | None:` (стр. 31)
- `def flush_transaction(db: Session, txn: DepositTransaction) -> DepositTransaction:` (стр. 42)
- `def resolve_wash_service(db: Session, payload: DepositWashRequest) -> tuple[str, str]:` (стр. 56)

### backend/app/error_notifier.py (422 строк)

Классы и функции (28):

- `def _env_bool(name: str, default: bool) -> bool:` (стр. 48)
- `def _env_int(name: str, default: int, minimum: int) -> int:` (стр. 55)
- `class _NotifierState:` (стр. 63)
- `def _NotifierState.__init__(self) -> None:` (стр. 66)
- `def _reset_state_for_tests() -> None:` (стр. 76)
- `def _cooldown_seconds() -> int:` (стр. 81)
- `def _max_messages_per_hour() -> int:` (стр. 85)
- `def _enabled() -> bool:` (стр. 89)
- `def _is_own_record(record: logging.LogRecord) -> bool:` (стр. 93)
- `def _fetch_owner_chat_ids() -> list[str]:` (стр. 100)
- `def _send_via_bot(chat_id: str, text: str) -> None:` (стр. 125)
- `def _truncate(text: str, limit: int) -> str:` (стр. 134)
- `def _redact_pii(text: str) -> str:` (стр. 152)
- `def _redact_pii._mask_long_digits(m: re.Match) -> str:` (стр. 168)
- `def _build_message(*, kind: str, context: str, error_type: str, message: str, where: str, tb_text: str) -> str:` (стр. 179)
- `def _exception_where(exc: BaseException) -> str:` (стр. 209)
- `def _exception_fingerprint(exc: BaseException) -> str:` (стр. 218)
- `def _log_record_fingerprint(record: logging.LogRecord) -> str:` (стр. 228)
- `def _dispatch_locked(state: _NotifierState, text: str, fingerprint: str) -> bool:` (стр. 232)
- `def _throttle_check_locked(state: _NotifierState, fingerprint: str) -> str | None:` (стр. 285)
- `def _submit(*, fingerprint: str, message: str) -> bool:` (стр. 301)
- `def notify_exception(exc: BaseException, *, context: str='') -> bool:` (стр. 313)
- `def notify_error_message(message: str, *, context: str='', source: str='') -> bool:` (стр. 337)
- `class TelegramErrorNotifyHandler(logging.Handler):` (стр. 359)
- `def TelegramErrorNotifyHandler.__init__(self, level: int=logging.ERROR) -> None:` (стр. 362)
- `def TelegramErrorNotifyHandler.emit(self, record: logging.LogRecord) -> None:` (стр. 365)
- `def install_error_notifying() -> None:` (стр. 392)
- `async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:` (стр. 407)

### backend/app/exports.py (3830 строк)

Классы и функции (58):

- `def _money2(value: object) -> float:` (стр. 30)
- `class ExportMetric:` (стр. 154)
- `class OwnerExportData:` (стр. 166)
- `class GeneratedExport:` (стр. 208)
- `class OwnerSummaryReport:` (стр. 232)
- `class OwnerSummaryContext:` (стр. 245)
- `class OwnerSummaryExportData:` (стр. 269)
- `def build_owner_summary_report(*, company_name: str, bookings: list[Booking], services: list[Service], expenses: list[Expense] | None=None, incomes: list[Income] | None=None, piggy_transactions: list[PiggyBankTransaction] | None=None, period: ReportPeriod, segment: ReportSegment, now: datetime | None=None) -> OwnerSummaryReport:` (стр. 309)
- `def build_owner_summary_report._in_period(date_str: str) -> bool:` (стр. 378)
- `def build_owner_summary_export(*, owner: StaffUser, company_name: str, bookings: list[Booking], services: list[Service], penalties: list[Penalty] | None=None, piggy_transactions: list[PiggyBankTransaction] | None=None, period: ReportPeriod, segment: ReportSegment, now: datetime | None=None, db: Session | None=None) -> GeneratedExport:` (стр. 540)
- `def prepare_owner_summary_export(*, company_name: str, bookings: list[Booking], services: list[Service], penalties: list[Penalty] | None, period: ReportPeriod, segment: ReportSegment, now: datetime | None, db: Session | None) -> OwnerSummaryExportData:` (стр. 572)
- `def render_owner_summary_export(data: OwnerSummaryExportData, owner: StaffUser, period: ReportPeriod, segment: ReportSegment) -> GeneratedExport:` (стр. 607)
- `def _build_owner_summary_context(*, company_name: str, bookings: list[Booking], services: list[Service], period: ReportPeriod, segment: ReportSegment, now: datetime | None=None) -> OwnerSummaryContext:` (стр. 649)
- `def _summary_header(context: OwnerSummaryContext) -> str:` (стр. 733)
- `def _build_owner_summary_export_data(*, owner_name: str, context: OwnerSummaryContext, services: list[Service] | None=None, penalties: list[Penalty] | None=None, db: Session | None=None) -> OwnerSummaryExportData:` (стр. 741)
- `def _summary_period_bounds(period: ReportPeriod, current: datetime) -> tuple[datetime, datetime, str]:` (стр. 1609)
- `def _summary_period_label(period_start: datetime, period_end: datetime) -> str:` (стр. 1627)
- `def _booking_matches_segment(booking: Booking, service: Service | None, segment: ReportSegment) -> bool:` (стр. 1641)
- `def build_owner_export(*, kind: ExportKind, owner: StaffUser, company_name: str, bookings: list[Booking], expenses: list[Expense], penalties: list[Penalty], workers: list[StaffUser], stock_items: list[StockItem], services: list[Service], incomes: list[Income] | None=None, payroll_entries: list[PayrollEntry] | None=None, shift_pay_by_worker: dict[str, int] | None=None, piggy_transactions: list[PiggyBankTransaction] | None=None, piggy_opening: Decimal=Decimal(0), db: Session | None=None, salary_from: date | None=None, salary_to: date | None=None, include_base_salary: bool=True) -> GeneratedExport:` (стр. 1669)
- `def build_piggy_bank_export(*, company_name: str, piggy_transactions: list[PiggyBankTransaction], date_from: str | None=None, date_to: str | None=None, resource_group: str | None=None, generated_at: datetime | None=None) -> GeneratedExport:` (стр. 1775)
- `def build_piggy_bank_export._sort_key(tx: PiggyBankTransaction) -> tuple[date, datetime]:` (стр. 1809)
- `def build_piggy_bank_export._period_sum(predicate: Any) -> Decimal:` (стр. 1826)
- `def build_piggy_bank_export.money(value: Decimal | float) -> str:` (стр. 1856)
- `def build_piggy_bank_export.signed(value: Decimal | float) -> str:` (стр. 1859)
- `def build_piggy_bank_export._month_buckets(start: date, end: date) -> list[tuple[str, date, date]]:` (стр. 1879)
- `def build_piggy_bank_export._week_buckets(start: date, end: date) -> list[tuple[str, date, date]]:` (стр. 1891)
- `def build_piggy_bank_export._bucket_metrics(txs: list[PiggyBankTransaction]) -> dict[str, float]:` (стр. 1902)
- `def build_piggy_bank_export._comparison_rows(buckets: list[tuple[str, date, date]]) -> list[list[Any]]:` (стр. 1953)
- `def build_piggy_bank_export._comparison_headers(period_label_ru: str, start_label: str, end_label: str, delta_label: str) -> list[str]:` (стр. 2121)
- `def build_piggy_bank_export._append_comparison_sheet(title: str, headers: list[str], rows: list[list[Any]]) -> None:` (стр. 2153)
- `def _build_export_data(*, owner: StaffUser, company_name: str, bookings: list[Booking], expenses: list[Expense], penalties: list[Penalty], workers: list[StaffUser], stock_items: list[StockItem], services: list[Service], incomes: list[Income], payroll_entries: list[PayrollEntry] | None=None, shift_pay_by_worker: dict[str, int] | None=None, piggy_transactions: list[PiggyBankTransaction] | None=None, piggy_opening: Decimal=Decimal(0), db: Session | None=None, salary_from: date | None=None, salary_to: date | None=None, include_base_salary: bool=True) -> OwnerExportData:` (стр. 2212)
- `def _build_export_data._is_fixed_booking(booking: Booking) -> bool:` (стр. 2308)
- `def _build_export_data._piggy_sort_key(tx: PiggyBankTransaction) -> tuple[date, datetime]:` (стр. 2804)
- `def _render_excel_report(data: OwnerExportData) -> bytes:` (стр. 2924)
- `def _render_owner_summary_excel_report(data: OwnerSummaryExportData) -> bytes:` (стр. 3000)
- `def _neutralize_xlsx_value(value: Any) -> Any:` (стр. 3197)
- `def _append_sheet(workbook: Workbook, title: str, headers: list[str], rows: list[list[Any]], *, currency_cols: set[int] | None=None) -> None:` (стр. 3205)
- `def _render_pdf_report(data: OwnerExportData) -> bytes:` (стр. 3229)
- `def _pdf_section(story: list[Any], section_style: ParagraphStyle, font_name: str, title: str, headers: list[str], rows: list[list[Any]]) -> None:` (стр. 3319)
- `def _pdf_table(rows: list[list[Any]], font_name: str, header_color: str='#0E1624') -> LongTable:` (стр. 3335)
- `def _format_rows(rows: list[list[Any]], *, currency_cols: set[int]) -> list[list[Any]]:` (стр. 3375)
- `def _style_heading(sheet, *cells: str) -> None:` (стр. 3405)
- `def _style_table(sheet, header_row: int, start_row: int, end_row: int, end_col: int, *, currency_cols: set[int] | None=None) -> None:` (стр. 3419)
- `def _autosize(sheet) -> None:` (стр. 3471)
- `def _pdf_font_name() -> str:` (стр. 3491)
- `def _pdf_cell_style(font_name: str) -> ParagraphStyle:` (стр. 3541)
- `def _booking_datetime(booking: Booking) -> datetime | None:` (стр. 3549)
- `def _booking_sort_key(booking: Booking) -> tuple[datetime, datetime]:` (стр. 3553)
- `def _as_local_datetime(value: datetime, reference: datetime) -> datetime:` (стр. 3569)
- `def _parse_date_for_sort(value: str) -> date:` (стр. 3583)
- `def _format_datetime(value: datetime | None) -> str:` (стр. 3587)
- `def _format_timestamp(value: datetime | None) -> str:` (стр. 3597)
- `def _money_text(value: float | Decimal) -> str:` (стр. 3605)
- `def _format_money(value: float | Decimal) -> str:` (стр. 3610)
- `def _escape(value: str) -> str:` (стр. 3614)
- `def build_deposit_export(db: Any, client: Client, overview: Any) -> GeneratedExport:` (стр. 3627)
- `def build_deposit_export.money(value: float) -> str:` (стр. 3642)
- `def build_deposit_export_all(db: Any, *, date_from: str | None=None, date_to: str | None=None) -> GeneratedExport:` (стр. 3727)

### backend/app/finance.py (61 строк)

Классы и функции (5):

- `def money(value: object) -> Decimal:` (стр. 10)
- `def money_int(value: object) -> int:` (стр. 15)
- `def period_profit(net: object, income: object, expenses: object) -> Decimal:` (стр. 19)
- `def prorated_monthly_salary(monthly_salary: object, date_from: date, date_to: date) -> Decimal:` (стр. 24)
- `def salary_base_for_period(monthly_salary: object, date_from: date, date_to: date, *, period: str, today: date | None=None) -> Decimal:` (стр. 41)

### backend/app/finance_sync.py (90 строк)

Классы и функции (3):

- `def is_salary_category(category: str | None) -> bool:` (стр. 19)
- `def is_piggy_budget_expense(expense: Expense) -> bool:` (стр. 23)
- `def sync_expense_piggy_transaction(db: Session, expense: Expense) -> None:` (стр. 32)

### backend/app/frontend_assets.py (57 строк)

Классы и функции (3):

- `def _prefers_gzip(headers: Headers) -> bool:` (стр. 16)
- `class FrontendAssets(StaticFiles):` (стр. 33)
- `async def FrontendAssets.get_response(self, path: str, scope: Scope) -> Response:` (стр. 34)

### backend/app/google_calendar.py (2060 строк)

Классы и функции (81):

- `def _appsetting_model():` (стр. 70)
- `def _secrets_cipher():` (стр. 88)
- `def _encrypt_secret_payload(value: dict[str, Any]) -> dict[str, Any]:` (стр. 107)
- `def _decrypt_secret_payload(value: Any) -> dict[str, Any]:` (стр. 120)
- `def is_configured(settings: Settings, db: Any=None) -> bool:` (стр. 138)
- `def load_credentials(db: Any) -> dict[str, Any]:` (стр. 148)
- `def save_credentials(db: Any, credentials: dict[str, Any]) -> None:` (стр. 161)
- `def clear_credentials(db: Any) -> None:` (стр. 174)
- `def _default_connection(tokens: dict[str, Any] | None=None) -> dict[str, Any]:` (стр. 188)
- `def _read_legacy_tokens(db: Any) -> dict[str, Any]:` (стр. 200)
- `def _read_connections(db: Any) -> list[dict[str, Any]]:` (стр. 212)
- `def _write_connections(db: Any, connections: list[dict[str, Any]]) -> None:` (стр. 237)
- `def get_connection(db: Any, connection_id: str) -> dict[str, Any] | None:` (стр. 262)
- `def list_connections(db: Any) -> list[dict[str, Any]]:` (стр. 270)
- `def upsert_connection(db: Any, connection: dict[str, Any]) -> None:` (стр. 283)
- `def delete_connection(db: Any, connection_id: str) -> bool:` (стр. 296)
- `def _usable_connections(db: Any) -> list[dict[str, Any]]:` (стр. 306)
- `def can_sync(settings: Settings, db: Any) -> bool:` (стр. 315)
- `def _persist_dirty_connections(db: Any, connections: list[dict[str, Any]]) -> None:` (стр. 320)
- `def create_invite(db: Any, label: str, state: str) -> dict[str, Any]:` (стр. 336)
- `def _invite_is_fresh(invite: dict[str, Any]) -> bool:` (стр. 367)
- `def consume_invite(db: Any, state: str) -> dict[str, Any] | None:` (стр. 380)
- `def clear_invites(db: Any) -> None:` (стр. 408)
- `def extract_account_email(tokens: dict[str, Any] | None) -> str:` (стр. 417)
- `def _resolve_creds(db: Any, settings: Settings, *, fallback_redirect_uri: str='') -> dict[str, Any]:` (стр. 434)
- `def load_tokens(db: Any) -> dict[str, Any]:` (стр. 466)
- `def save_tokens(db: Any, tokens: dict[str, Any]) -> None:` (стр. 484)
- `def clear_tokens(db: Any) -> None:` (стр. 499)
- `def _is_token_revoked_error(exc: _GoogleApiError) -> bool:` (стр. 523)
- `def _disable_integration_on_revoked(db: Any, connection_id: str | None=None) -> None:` (стр. 543)
- `def _client_config(settings: Settings) -> dict[str, Any]:` (стр. 570)
- `def build_auth_url(settings: Settings, state: str, db: Any=None, *, fallback_redirect_uri: str='') -> str:` (стр. 580)
- `def exchange_code(settings: Settings, code: str, db: Any=None, *, fallback_redirect_uri: str='') -> dict[str, Any]:` (стр. 602)
- `class _GoogleApiError(Exception):` (стр. 636)
- `def _GoogleApiError.__init__(self, status: int, message: str='', *, reason: str | None=None, details: str | None=None):` (стр. 644)
- `def _google_error_from_response(resp: Any) -> tuple[str | None, str | None]:` (стр. 658)
- `def _refresh_access_token(settings: Settings, tokens: dict[str, Any], db: Any=None) -> dict[str, Any]:` (стр. 682)
- `def _calendar_request(db: Any, settings: Settings, method: str, path: str, *, params: dict[str, Any] | None=None, body: dict[str, Any] | None=None, conn: dict[str, Any] | None=None, _retried: bool=False) -> dict[str, Any]:` (стр. 707)
- `def _source_label(source: Any) -> str:` (стр. 773)
- `def _booking_event_body(booking: Any, settings: Settings) -> dict[str, Any]:` (стр. 778)
- `def sync_booking_to_calendar(db: Any, settings: Settings, booking: Any, *, action: str='upsert', tracking: dict | None=None) -> tuple[str | None, bool]:` (стр. 827)
- `def _connection_event_ids(booking: Any, connections: list[dict[str, Any]]) -> dict[str, str]:` (стр. 871)
- `def _event_key(booking_id: str, connection_id: str, cycle: str) -> str:` (стр. 891)
- `def _event_write(db, settings, conn, booking_id: str, body: dict, event_id: str | None, key: str) -> str:` (стр. 897)
- `def _event_delete(db, settings, conn, booking_id: str, event_id: str | None, candidate: str | None) -> None:` (стр. 925)
- `def _sync_booking_to_calendar_impl(db: Any, settings: Settings, booking: Any, *, action: str, tracking: dict | None=None) -> tuple[str | None, bool]:` (стр. 942)
- `def _load_sync_token(db: Any) -> str | None:` (стр. 1005)
- `def _save_sync_token(db: Any, sync_token: str | None) -> None:` (стр. 1013)
- `def _set_connection_sync_token(conn: dict[str, Any], sync_token: str | None) -> None:` (стр. 1023)
- `def last_sync_at(db: Any) -> str | None:` (стр. 1029)
- `def _save_last_sync(db: Any) -> None:` (стр. 1038)
- `def _parse_google_datetime(raw: str) -> datetime | None:` (стр. 1050)
- `def _event_start_end(event: dict[str, Any], settings: Settings) -> tuple[datetime | None, datetime | None]:` (стр. 1058)
- `def _parse_event_description(description: Any) -> dict[str, str]:` (стр. 1083)
- `def _extract_plate_from_text(text: str) -> str:` (стр. 1227)
- `def _extract_phone_from_text(text: str) -> str:` (стр. 1251)
- `def _extract_name_from_text(text: str) -> str:` (стр. 1275)
- `def _is_plausible_name(word: str) -> bool:` (стр. 1284)
- `def _extract_name_by_phone_neighborhood(text: str, phone: str) -> str:` (стр. 1295)
- `def _title_case_words(value: str) -> str:` (стр. 1320)
- `def _extract_vehicle_from_text(text: str) -> str:` (стр. 1334)
- `def _normalize_for_match(value: str) -> str:` (стр. 1372)
- `def _match_service_in_text(service_names: list[str], text: str) -> str:` (стр. 1377)
- `def _parse_event_text_loose(text: Any, service_names: list[str]) -> dict[str, str]:` (стр. 1408)
- `class _CalendarPage:` (стр. 1480)
- `def _CalendarPage.__init__(self, db: Any, connection_id: str='', *, primary: bool=True, event_ids: tuple[str, ...]=()) -> None:` (стр. 1483)
- `def _CalendarPage.reserve_import(self) -> None:` (стр. 1494)
- `def _CalendarPage.service_names(self) -> list[str]:` (стр. 1504)
- `def _CalendarPage.secondary_booking_ids(self) -> dict[str, str]:` (стр. 1510)
- `def _CalendarPage.linked_booking(self, booking_id: str, event_id: str) -> Any | None:` (стр. 1531)
- `def _CalendarPage.booking_by_google_event(self, event_id: str) -> Any | None:` (стр. 1550)
- `def _event_updated_utc(event: dict[str, Any]) -> datetime | None:` (стр. 1565)
- `def _event_is_stale(event: dict[str, Any], booking: Any) -> bool:` (стр. 1576)
- `def _update_booking_from_event(page: _CalendarPage, booking: Any, event: dict[str, Any], settings: Settings) -> None:` (стр. 1595)
- `def _find_duplicate_booking(db: Any, client_id: str, date: str, time: str) -> Any | None:` (стр. 1709)
- `def _create_booking_from_event(page: _CalendarPage, event: dict[str, Any], settings: Settings) -> bool:` (стр. 1734)
- `def _apply_calendar_event(page: _CalendarPage, settings: Settings, event: dict[str, Any], result: dict[str, Any]) -> None:` (стр. 1843)
- `def pull_calendar_changes(db: Any, settings: Settings) -> dict[str, Any]:` (стр. 1882)
- `def _empty_pull_result() -> dict[str, Any]:` (стр. 1915)
- `def _pull_one_calendar(db: Any, settings: Settings, conn: dict[str, Any], *, primary: bool=True) -> dict[str, Any]:` (стр. 1927)
- `def _pull_calendar_changes_impl(db: Any, settings: Settings) -> dict[str, Any]:` (стр. 1988)

### backend/app/main.py (27053 строк)

Роуты (174):

```
  `POST /api/auth/client` -> `register_or_login_client` (декоратор: стр. 6196)
  `POST /api/auth/staff/login` -> `staff_login` (декоратор: стр. 6342)
  `POST /api/auth/telegram` -> `authenticate_via_telegram` (декоратор: стр. 6392)
  `POST /api/auth/staff/link` -> `link_staff_account` (декоратор: стр. 6422)
  `POST /api/auth/telegram-owner` -> `authenticate_primary_owner_via_telegram` (декоратор: стр. 6480)
  `POST /api/auth/switch-role` -> `switch_role` (декоратор: стр. 6521)
  `POST /api/owner/database-reset/start` -> `start_owner_database_reset` (декоратор: стр. 8261)
  `POST /api/owner/database-reset/approve` -> `approve_owner_database_reset` (декоратор: стр. 8327)
  `POST /api/owner/database-reset/execute` -> `execute_owner_database_reset` (декоратор: стр. 8391)
  `POST /api/owner/data-cleanup/preview` -> `preview_data_cleanup` (декоратор: стр. 8875)
  `POST /api/owner/data-cleanup/execute` -> `execute_data_cleanup` (декоратор: стр. 8885)
  `GET /api/owner/data-cleanup/batches` -> `list_data_cleanup_batches` (декоратор: стр. 8965)
  `GET /api/owner/trash` -> `list_trash` (декоратор: стр. 9015)
  `GET /api/owner/audit-log` -> `list_audit_log` (декоратор: стр. 9057)
  `POST /api/owner/trash/restore` -> `restore_trash` (декоратор: стр. 9106)
  `POST /api/owner/trash/purge` -> `purge_trash` (декоратор: стр. 9160)
  `GET /api/owner/exports/{kind}` -> `download_owner_export` (декоратор: стр. 10093)
  `POST /api/owner/exports/{kind}/telegram` -> `send_owner_export_to_telegram` (декоратор: стр. 10125)
  `POST /api/owner/reports/{period}/{segment}/telegram` -> `send_owner_summary_report_to_telegram` (декоратор: стр. 10157)
  `PATCH /api/clients/me` -> `update_client_me` (декоратор: стр. 11368)
  `PATCH /api/clients/{client_id}/archive` -> `archive_client` (декоратор: стр. 11449)
  `DELETE /api/clients/{client_id}` -> `delete_client` (декоратор: стр. 11467)
  `PATCH /api/clients/{client_id}/card` -> `update_client_card` (декоратор: стр. 11488)
  `POST /api/clients` -> `create_client` (декоратор: стр. 11588)
  `GET /api/health` -> `health` (декоратор: стр. 11653)
  `GET /api/content` -> `get_public_content` (декоратор: стр. 11811)
  `PUT /api/content` -> `save_content` (декоратор: стр. 11825)
  `POST /api/upload` -> `upload_file` (декоратор: стр. 11892)
  `GET /api/uploads/{filename}` -> `serve_upload` (декоратор: стр. 11944)
  `POST /api/contact` -> `submit_contact` (декоратор: стр. 11965)
  `GET /api/owner/contact-requests` -> `get_contact_requests` (декоратор: стр. 11983)
  `POST settings.telegram_webhook_path` -> `handle_telegram_webhook` (декоратор: стр. 11993)
  `POST /api/telegram/webhook/sync` -> `resync_telegram_webhook` (декоратор: стр. 12046)
  `GET /api/stock-categories` -> `list_stock_categories` (декоратор: стр. 12128)
  `POST /api/stock-categories` -> `create_stock_category` (декоратор: стр. 12141)
  `PATCH /api/stock-categories/{category_id}` -> `update_stock_category` (декоратор: стр. 12166)
  `DELETE /api/stock-categories/{category_id}` -> `delete_stock_category` (декоратор: стр. 12200)
  `GET /api/bookings/availability` -> `get_booking_availability` (декоратор: стр. 12235)
  `POST /api/bookings/lookup` -> `lookup_booking_request` (декоратор: стр. 12340)
  `POST /api/bookings` -> `create_booking` (декоратор: стр. 12352)
  `PATCH /api/bookings/{booking_id}` -> `update_booking` (декоратор: стр. 14295)
  `DELETE /api/bookings/{booking_id}` -> `delete_booking` (декоратор: стр. 14322)
  `POST /api/bookings/{booking_id}/services` -> `add_booking_service` (декоратор: стр. 14430)
  `POST /api/bookings/{booking_id}/additional-services` -> `add_booking_additional_service` (декоратор: стр. 14485)
  `DELETE /api/bookings/{booking_id}/additional-services/{additional_service_id}` -> `remove_booking_additional_service` (декоратор: стр. 14607)
  `PATCH /api/bookings/{booking_id}/additional-services/{additional_service_id}` -> `update_booking_additional_service` (декоратор: стр. 14657)
  `POST /api/notifications` -> `create_notification` (декоратор: стр. 14745)
  `PATCH /api/notifications/{notification_id}/read` -> `mark_notification_read` (декоратор: стр. 14827)
  `POST /api/notifications/read-all` -> `mark_all_notifications_read` (декоратор: стр. 14905)
  `GET /api/notifications` -> `list_my_notifications` (декоратор: стр. 14942)
  `POST /api/broadcasts/workers` -> `broadcast_to_workers` (декоратор: стр. 14951)
  `POST /api/notifications/{notification_id}/take-to-work` -> `take_notification_to_work` (декоратор: стр. 15011)
  `POST /api/notifications/{notification_id}/complete` -> `complete_notification_task` (декоратор: стр. 15043)
  `POST /api/stock-items/lookup` -> `lookup_stock_receipt` (декоратор: стр. 15094)
  `POST /api/stock-items` -> `create_stock_item` (декоратор: стр. 15103)
  `PATCH /api/stock-items/{item_id}` -> `update_stock_item` (декоратор: стр. 15151)
  `POST /api/stock-items/{item_id}/write-off` -> `write_off_stock` (декоратор: стр. 15197)
  `GET /api/stock/write-off-history` -> `get_write_off_history` (декоратор: стр. 15246)
  `DELETE /api/stock-items/{item_id}` -> `delete_stock_item` (декоратор: стр. 15277)
  `GET /api/shift-checklists` -> `list_shift_checklists` (декоратор: стр. 15313)
  `POST /api/shift-checklists` -> `submit_shift_checklist` (декоратор: стр. 15355)
  `GET /api/admin/shift-inspections` -> `list_admin_shift_inspections` (декоратор: стр. 15477)
  `GET /api/admin/shift-inspections/{inspection_id}/photo` -> `get_admin_shift_inspection_photo` (декоратор: стр. 15523)
  `POST /api/admin/shift-inspections` -> `submit_admin_shift_inspection` (декоратор: стр. 15605)
  `POST /api/admin/shift-inspections/{inspection_id}/review` -> `review_admin_shift_inspection` (декоратор: стр. 15761)
  `POST /api/owner/shift-openings` -> `open_shift_for_masters` (декоратор: стр. 15800)
  `POST /api/expenses` -> `create_expense` (декоратор: стр. 15926)
  `PATCH /api/expenses/{expense_id}` -> `update_expense` (декоратор: стр. 16027)
  `GET /api/owner/incomes` -> `list_incomes` (декоратор: стр. 16122)
  `POST /api/owner/incomes` -> `create_income` (декоратор: стр. 16170)
  `PATCH /api/owner/incomes/{income_id}` -> `update_income` (декоратор: стр. 16268)
  `GET /api/owner/piggy-bank` -> `get_piggy_bank` (декоратор: стр. 16628)
  `GET /api/owner/piggy-bank/daily` -> `get_piggy_bank_daily` (декоратор: стр. 17398)
  `PUT /api/owner/piggy-bank/cash-count` -> `put_piggy_cash_count` (декоратор: стр. 17541)
  `DELETE /api/owner/piggy-bank/cash-count` -> `delete_piggy_cash_count` (декоратор: стр. 17610)
  `POST /api/owner/piggy-bank/withdraw` -> `piggy_bank_withdraw` (декоратор: стр. 17731)
  `POST /api/owner/piggy-bank/repay` -> `piggy_bank_repay` (декоратор: стр. 17969)
  `POST /api/owner/piggy-bank/deposit` -> `piggy_bank_deposit` (декоратор: стр. 18107)
  `POST /api/owner/piggy-bank/adjust` -> `piggy_bank_adjust` (декоратор: стр. 18153)
  `DELETE /api/owner/piggy-bank/transactions/{tx_id}` -> `delete_piggy_bank_transaction` (декоратор: стр. 18268)
  `POST /api/owner/piggy-bank/deletions/{deletion_id}/restore` -> `restore_piggy_bank_transaction` (декоратор: стр. 18326)
  `GET /api/owner/deposits` -> `list_deposit_clients` (декоратор: стр. 18776)
  `PATCH /api/owner/deposits/{client_id}` -> `update_deposit_subscription` (декоратор: стр. 18842)
  `POST /api/owner/deposits/{client_id}/topup` -> `deposit_topup` (декоратор: стр. 18877)
  `POST /api/owner/deposits/{client_id}/adjust` -> `deposit_adjust` (декоратор: стр. 18889)
  `GET /api/owner/deposits/export-all.xlsx` -> `deposit_export_all_excel` (декоратор: стр. 18902)
  `POST /api/owner/deposits/export-all.xlsx/telegram` -> `deposit_export_all_excel_telegram` (декоратор: стр. 18919)
  `POST /api/owner/deposits/{client_id}/export.xlsx/telegram` -> `deposit_export_excel_telegram` (декоратор: стр. 18931)
  `GET /api/owner/deposits/{client_id}` -> `get_deposit_overview` (декоратор: стр. 18949)
  `POST /api/owner/deposits/{client_id}/topup/lookup` -> `lookup_topup` (декоратор: стр. 18973)
  `POST /api/owner/deposits/{client_id}/adjust/lookup` -> `lookup_adjustment` (декоратор: стр. 18982)
  `POST /api/owner/deposits/{client_id}/washes/lookup` -> `lookup_deposit_wash` (декоратор: стр. 18991)
  `POST /api/owner/deposits/{client_id}/washes` -> `deposit_record_wash` (декоратор: стр. 19000)
  `POST /api/owner/deposits/{client_id}/settle-month` -> `deposit_settle_month` (декоратор: стр. 19122)
  `GET /api/owner/deposits/{client_id}/export.xlsx` -> `deposit_export_excel` (декоратор: стр. 19241)
  `GET /api/owner/wallet` -> `get_wallet` (декоратор: стр. 19301)
  `GET /api/owner/workers/{worker_id}/shift-attendance` -> `get_worker_shift_attendance` (декоратор: стр. 19501)
  `GET /api/owner/shift-attendance` -> `get_all_workers_shift_attendance` (декоратор: стр. 19597)
  `GET /api/worker/shift-attendance` -> `get_own_shift_attendance` (декоратор: стр. 19677)
  `GET /api/worker/bookings/{booking_id}/earnings` -> `get_worker_booking_earnings` (декоратор: стр. 19773)
  `GET /api/worker/profile-summary` -> `get_worker_profile_summary` (декоратор: стр. 19871)
  `GET /api/worker/calendar` -> `get_worker_calendar_bookings` (декоратор: стр. 19895)
  `GET /api/worker/cars/search` -> `search_worker_cars` (декоратор: стр. 20013)
  `POST /api/penalties` -> `create_penalty` (декоратор: стр. 20046)
  `POST /api/penalties/{penalty_id}/revoke` -> `revoke_penalty` (декоратор: стр. 20196)
  `POST /api/workers/{worker_id}/penalties/revoke-all` -> `revoke_all_worker_penalties` (декоратор: стр. 20338)
  `POST /api/telegram/link-code` -> `generate_telegram_link_code` (декоратор: стр. 20484)
  `PUT /api/settings/services` -> `save_services` (декоратор: стр. 20540)
  `POST /api/settings/services/split-preview` -> `preview_service_split` (декоратор: стр. 20662)
  `PUT /api/settings/boxes` -> `save_boxes` (декоратор: стр. 20803)
  `PUT /api/settings/schedule` -> `save_schedule` (декоратор: стр. 20861)
  `PUT /api/settings/admin/profile` -> `save_admin_profile` (декоратор: стр. 20909)
  `PUT /api/settings/admin/notifications` -> `save_admin_notifications` (декоратор: стр. 20983)
  `PUT /api/settings/workers/{worker_id}/profile` -> `save_worker_profile` (декоратор: стр. 21007)
  `PUT /api/settings/workers/{worker_id}/notifications` -> `save_worker_notifications` (декоратор: стр. 21067)
  `PUT /api/settings/owner/company` -> `save_owner_company` (декоратор: стр. 21109)
  `GET /api/owner/delivery-status` -> `owner_delivery_status` (декоратор: стр. 21133)
  `PUT /api/settings/owner/notifications` -> `save_owner_notifications` (декоратор: стр. 21173)
  `GET /api/settings/owner/payout` -> `get_owner_payout` (декоратор: стр. 21219)
  `PUT /api/settings/owner/payout` -> `save_owner_payout` (декоратор: стр. 21234)
  `PUT /api/settings/owner/integrations` -> `save_owner_integrations` (декоратор: стр. 21263)
  `GET /api/owner/integrations/google/auth-url` -> `get_google_calendar_auth_url` (декоратор: стр. 21298)
  `GET /api/owner/integrations/google/callback` -> `google_calendar_callback` (декоратор: стр. 21369)
  `POST /api/owner/integrations/google/disconnect` -> `disconnect_google_calendar` (декоратор: стр. 21468)
  `GET /api/owner/integrations/google/status` -> `get_google_calendar_status` (декоратор: стр. 21487)
  `POST /api/owner/integrations/google/invites` -> `create_google_calendar_invite` (декоратор: стр. 21524)
  `DELETE /api/owner/integrations/google/connections/{connection_id}` -> `delete_google_calendar_connection` (декоратор: стр. 21559)
  `PUT /api/owner/integrations/google/credentials` -> `save_google_calendar_credentials` (декоратор: стр. 21585)
  `DELETE /api/owner/integrations/google/credentials` -> `delete_google_calendar_credentials` (декоратор: стр. 21618)
  `POST /api/owner/integrations/google/sync` -> `sync_google_calendar_now` (декоратор: стр. 21630)
  `POST /api/owner/inactive-clients/remind-admin` -> `remind_admin_about_inactive_clients` (декоратор: стр. 21661)
  `POST /api/owner/reminders/dispatch` -> `dispatch_owner_booking_reminders` (декоратор: стр. 21711)
  `PUT /api/settings/owner/security` -> `save_owner_security` (декоратор: стр. 21721)
  `PUT /api/workers/settings` -> `save_worker_settings` (декоратор: стр. 21757)
  `GET /api/admin/workers/payroll` -> `get_admin_workers_payroll` (декоратор: стр. 21912)
  `PUT /api/admin/workers/payroll` -> `save_admin_worker_payroll` (декоратор: стр. 21941)
  `GET /api/owner/outsource/payroll` -> `get_owner_outsource_payroll` (декоратор: стр. 22108)
  `GET /api/outsourcers` -> `list_outsourcers` (декоратор: стр. 22152)
  `POST /api/outsourcers` -> `create_outsourcer` (декоратор: стр. 22164)
  `PATCH /api/outsourcers/{outsourcer_id}` -> `update_outsourcer` (декоратор: стр. 22189)
  `GET /api/owner/outsourcers/report` -> `get_outsourcers_report` (декоратор: стр. 22217)
  `GET /api/owner/outsourcers/{outsourcer_id}/movements` -> `get_outsourcer_movements` (декоратор: стр. 22271)
  `POST /api/payroll/entries` -> `create_payroll_entry` (декоратор: стр. 22299)
  `PUT /api/payroll/entries/{entry_id}` -> `update_payroll_entry` (декоратор: стр. 22655)
  `DELETE /api/payroll/entries/{entry_id}` -> `delete_payroll_entry` (декоратор: стр. 22816)
  `PUT /api/payroll/booking-workers/{link_id}/override-earned` -> `update_booking_worker_override_earned` (декоратор: стр. 22900)
  `GET /api/owner/bookings-history` -> `get_owner_bookings_history` (декоратор: стр. 23180)
  `GET /api/owner/bookings-history/totals` -> `get_owner_bookings_history_totals` (декоратор: стр. 23285)
  `GET /api/owner/archive` -> `get_owner_archive` (декоратор: стр. 23436)
  `GET /api/owner/money-flow` -> `get_owner_money_flow` (декоратор: стр. 23725)
  `GET /api/owner/bookings/{booking_id}/money-split` -> `get_owner_booking_money_split` (декоратор: стр. 24275)
  `PUT /api/owner/bookings/{booking_id}/money-split` -> `update_owner_booking_money_split` (декоратор: стр. 24289)
  `POST /api/admin/maintenance/repair-owner-shares` -> `repair_missing_owner_shares` (декоратор: стр. 24439)
  `POST /api/admin/maintenance/recalc-money` -> `recalc_money_by_formulas` (декоратор: стр. 24504)
  `GET /api/owner/workers/{worker_id}/salary-detail` -> `owner_worker_salary_detail` (декоратор: стр. 25060)
  `GET /api/worker/salary-detail` -> `worker_my_salary_detail` (декоратор: стр. 25356)
  `POST /api/owner/workers/{worker_id}/pay-salary` -> `owner_worker_pay_salary` (декоратор: стр. 25620)
  `GET /api/owner/owners/salary-detail` -> `owner_salary_detail` (декоратор: стр. 25890)
  `PATCH /api/owner/owners/{owner_id}/master-role` -> `set_owner_master_role` (декоратор: стр. 26074)
  `POST /api/owner/owners/pay-salary` -> `owner_pay_salary` (декоратор: стр. 26101)
  `POST /api/workers` -> `create_worker` (декоратор: стр. 26342)
  `POST /api/workers/{worker_id}/reset-password` -> `reset_worker_password` (декоратор: стр. 26480)
  `DELETE /api/workers/{worker_id}` -> `fire_worker` (декоратор: стр. 26540)
  `GET /api/auth/session` -> `get_session_bootstrap` (декоратор: стр. 26753)
  `GET /api/auth/session/clients` -> `get_session_clients` (декоратор: стр. 26775)
  `GET /api/auth/session/booking-history` -> `get_session_booking_history` (декоратор: стр. 26794)
  `GET /api/auth/session/staff-booking-history` -> `get_staff_booking_history` (декоратор: стр. 26807)
  `GET /api/auth/role-preview` -> `get_role_preview` (декоратор: стр. 26857)
  `POST /api/auth/role-preview` -> `set_role_preview` (декоратор: стр. 26872)
  `GET /api/auth/consent/check` -> `check_consent` (декоратор: стр. 26932)
  `POST /api/auth/consent` -> `record_consent` (декоратор: стр. 26944)
  `GET /api/auth/sessions` -> `get_active_sessions` (декоратор: стр. 26968)
  `POST /api/auth/logout` -> `logout` (декоратор: стр. 26976)
  `POST /api/auth/change-password` -> `change_password` (декоратор: стр. 26989)
```

Классы и функции (594):

- `def _resolve_frontend_dist() -> Path:` (стр. 503)
- `def _stop_thread(name: str, thread: Thread | None, *, timeout: float=5.0) -> None:` (стр. 548)
- `class AsciiJSONResponse(JSONResponse):` (стр. 734)
- `def AsciiJSONResponse.render(self, content) -> bytes:` (стр. 735)
- `async def lifespan(app: FastAPI):` (стр. 742)
- `async def _validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:` (стр. 808)
- `def _check_rate_limit(ip: str) -> None:` (стр. 845)
- `async def add_security_headers(request: Request, call_next):` (стр. 940)
- `async def serve_single_page_app(request: Request, call_next):` (стр. 966)
- `def _initialize_reference_data() -> None:` (стр. 1016)
- `def ensure_database_ready(*, startup: bool=False) -> None:` (стр. 1029)
- `def on_startup() -> None:` (стр. 1047)
- `def start_google_sync_thread() -> None:` (стр. 1112)
- `def _now() -> datetime:` (стр. 1145)
- `def _business_tz() -> tzinfo:` (стр. 1150)
- `def _business_now() -> datetime:` (стр. 1159)
- `def _business_wall_time() -> datetime:` (стр. 1163)
- `def _local_today() -> date:` (стр. 1168)
- `def _local_day_bounds(date_str: str) -> tuple[datetime, datetime]:` (стр. 1172)
- `def _as_utc(value: datetime) -> datetime:` (стр. 1187)
- `def _format_moscow_dt(dt: datetime | None) -> str:` (стр. 1196)
- `def _request_ip(request: Request) -> str:` (стр. 1207)
- `def _safe_text(value: Any) -> str:` (стр. 1227)
- `def _client_by_phone(db: Session, phone: str, *, selected: Client | None=None) -> Client | None:` (стр. 1235)
- `def _owner_query():` (стр. 1247)
- `def _active_owner_id_select():` (стр. 1263)
- `def _inactive_owner_ids(db: Session) -> set[str]:` (стр. 1272)
- `def _active_owner_ids(db: Session) -> set[str]:` (стр. 1290)
- `def _primary_owner(db: Session) -> StaffUser | None:` (стр. 1308)
- `def _owner_master_condition() -> Any:` (стр. 1324)
- `def _is_owner_master(worker: StaffUser) -> bool:` (стр. 1341)
- `def _ensure_permanent_telegram_owners(db: Session) -> None:` (стр. 1348)
- `def _ensure_owner_accounts(db: Session) -> None:` (стр. 1454)
- `def _device_label(user_agent: str) -> str:` (стр. 1582)
- `def _apply_runtime_migrations() -> None:` (стр. 1618)
- `def _apply_runtime_migrations.boolean_default_sql(value: bool) -> str:` (стр. 1622)
- `def _apply_runtime_migrations.ensure_postgres_varchar_length(table_name: str, column_name: str, minimum_length: int) -> None:` (стр. 1632)
- `def _apply_runtime_migrations.ensure_postgres_text_column(table_name: str, column_name: str) -> None:` (стр. 1678)
- `def _apply_default_shift_pay(db: Session) -> None:` (стр. 2865)
- `def _cyr_count(value: str) -> int:` (стр. 2895)
- `def _strict_utf8_variants(value: str) -> list[str]:` (стр. 2905)
- `def _repair_text_strict_step(value: str) -> str | None:` (стр. 2959)
- `def _repair_text_value(value: str) -> str:` (стр. 2975)
- `def _repair_nested_text(value):` (стр. 3009)
- `def _repair_model_text_fields(db: Session, model, fields: tuple[str, ...], repair_value: Callable[[str], str]) -> bool:` (стр. 3029)
- `def _sanitize_notification_message(message: str) -> str:` (стр. 3061)
- `def _repair_text_data(db: Session) -> None:` (стр. 3110)
- `def get_db_after_migrations() -> Any:` (стр. 3156)
- `def _setting(db: Session, key: str, default: Any) -> Any:` (стр. 3165)
- `def _merge_setting_dict(value: Any, default: dict[str, Any]) -> dict[str, Any]:` (стр. 3175)
- `def _normalize_client_vehicles(vehicles: list[ClientVehiclePayload] | list[dict[str, Any]] | None, *, fallback_car: str='', fallback_plate: str='') -> list[ClientVehiclePayload]:` (стр. 3199)
- `def _client_vehicles_map(db: Session) -> dict[str, Any]:` (стр. 3311)
- `def _client_vehicles_payload(client: Client, vehicles_by_client: dict[str, Any]) -> list[ClientVehiclePayload]:` (стр. 3319)
- `def _save_client_vehicles(db: Session, client_id: str, vehicles: list[ClientVehiclePayload]) -> None:` (стр. 3333)
- `def _client_phone_verifications_map(db: Session) -> dict[str, Any]:` (стр. 3353)
- `def _client_verified_phone_digits(db: Session, telegram_id: str | None) -> str | None:` (стр. 3363)
- `def _client_phone_is_verified(db: Session, telegram_id: str | None, phone: str) -> bool:` (стр. 3383)
- `def _require_client_phone_verification(db: Session, telegram_id: str | None, phone: str) -> None:` (стр. 3409)
- `def _client_payload(db: Session, actor_id: str) -> ClientProfilePayload | None:` (стр. 3431)
- `def _client_summary_payload(client: Client, vehicles_by_client: dict[str, Any]) -> ClientSummaryPayload:` (стр. 3474)
- `def _booking_status_label(status_value: str) -> str:` (стр. 3525)
- `def _booking_status_short_label(status_value: str) -> str:` (стр. 3551)
- `def _format_local_datetime(value: datetime) -> str:` (стр. 3577)
- `def _py_weekday_to_schedule_index(py_weekday: int) -> int:` (стр. 3585)
- `def _parse_time_to_minutes(time_value: str) -> int | None:` (стр. 3596)
- `def _today_label() -> str:` (стр. 3624)
- `def _build_schedule_slots(open_minutes: int, close_minutes: int, step_minutes: int=30) -> list[str]:` (стр. 3632)
- `def _booking_requires_scheduled_slot(status_value: str) -> bool:` (стр. 3656)
- `def _booking_slot_fields_changed(booking: Booking, updates: dict) -> bool:` (стр. 3664)
- `def _booking_time_range(date_value: str, time_value: str, duration: int) -> tuple[datetime, datetime] | None:` (стр. 3680)
- `def _time_ranges_overlap(start_at: datetime, end_at: datetime, other_start_at: datetime, other_end_at: datetime) -> bool:` (стр. 3698)
- `def _ensure_booking_datetime_not_in_past(date_value: str, time_value: str, role: str) -> None:` (стр. 3716)
- `def _ensure_booking_within_schedule(db: Session, date_value: str, time_value: str, duration: int) -> None:` (стр. 3750)
- `def _ensure_booking_within_schedule._minutes_label(value: int) -> str:` (стр. 3812)
- `def _candidate_day_strings(date_value: str) -> list[str]:` (стр. 3858)
- `def _active_bookings_near_day(date_value: str):` (стр. 3867)
- `def _slot_occupancy(db: Session, date_value: str, box_names: list[str], *, booking_id: str | None=None, worker_ids: set[str] | None=None):` (стр. 3873)
- `def _pick_available_box(db: Session, *, booking_id: str | None, date_value: str, time_value: str, duration: int, resource_group: str | None=None, preferred_box: str | None=None) -> str | None:` (стр. 3906)
- `def _booking_slot_availability(db: Session, *, date_value: str, duration: int, service_id: str | None=None, resource_group: str | None=None) -> BookingAvailabilityPayload:` (стр. 3940)
- `def _ensure_booking_has_no_conflicts(db: Session, *, booking_id: str | None, date_value: str, time_value: str, duration: int, box: str | None, worker_ids: set[str], status_value: str) -> None:` (стр. 4090)
- `def _find_by_op_key(db: Session, model, op_key: str, *, tries: int=5):` (стр. 4154)
- `def _resolve_booking_write_conflict(db: Session, exc: IntegrityError, *, op_key: str | None, fingerprint: str | None=None, role: str | None=None, booking_id: str | None=None, box: str | None=None, date_value: str | None=None, time_value: str | None=None) -> BookingPayload:` (стр. 4168)
- `def _load_penalties(db: Session, *, worker_ids: set[str] | None=None, details: bool=True) -> list[Penalty]:` (стр. 4213)
- `def _complaints_by_worker(penalties: list[Penalty]) -> dict[str, list[Penalty]]:` (стр. 4236)
- `def _normalize_worker_rules(db: Session) -> None:` (стр. 4250)
- `def _worker_payload(worker: StaffUser) -> WorkerPayload:` (стр. 4304)
- `def _is_legacy_piggy_purchase(entry: PayrollEntry) -> bool:` (стр. 4346)
- `def _payroll_entry_payload(entry: PayrollEntry, actor_name: str) -> PayrollEntryPayload:` (стр. 4354)
- `def _payroll_rows(db: Session, query) -> Iterable:` (стр. 4384)
- `def _booking_date_key():` (стр. 4390)
- `def _payroll_bookings_query(worker_ids: list[str] | set[str]):` (стр. 4398)
- `def _worker_payroll_summaries(db: Session, workers: Sequence[StaffUser], complaints_by_worker: dict[str, list[Penalty]], *, loaded_bookings: list[Booking] | None=None, catalog: SplitCatalog | None=None, preview_limit: int | None=None) -> dict[str, WorkerPayrollSummaryPayload]:` (стр. 4415)
- `def _salary_additional_earnings(booking: Booking, split: dict) -> dict[str, int]:` (стр. 4449)
- `class _WorkerPayrollTotals:` (стр. 4462)
- `def _WorkerPayrollTotals.add_booking(self, booking: Booking, earned: int, extra: int) -> None:` (стр. 4473)
- `def _worker_payroll_summaries_from_data(db: Session, workers: Sequence[StaffUser], completed_bookings: Iterable[Booking], entries: Iterable[PayrollEntry], complaints_by_worker: dict[str, list[Penalty]], shift_from: date | None=None, shift_to: date | None=None, period: str='all', *, catalog: SplitCatalog | None=None, preview_limit: int | None=None) -> dict[str, WorkerPayrollSummaryPayload]:` (стр. 4480)
- `def _worker_payload_with_payroll(worker: StaffUser, payroll_summaries: dict[str, WorkerPayrollSummaryPayload] | None=None) -> WorkerPayload:` (стр. 4662)
- `def _booking_payload(booking: Booking, complaints_by_worker: dict[str, list[Penalty]] | None=None) -> BookingPayload:` (стр. 4686)
- `def _hide_outsource_for_role(payload: BookingPayload, role: str | None) -> BookingPayload:` (стр. 4866)
- `def _notification_payload(notification: Notification) -> NotificationPayload:` (стр. 4883)
- `def _notification_recipient_filter(role: str, actor_id: str):` (стр. 4902)
- `def _visible_notifications(db: Session, role: str, actor_id: str) -> list[NotificationPayload]:` (стр. 4910)
- `def _stock_payload(item: StockItem) -> StockItemPayload:` (стр. 4938)
- `def _repayment_expense_ids(db: Session, ids: list[str] | None=None) -> set[str]:` (стр. 4954)
- `def _expense_payload(expense: Expense, repayment_ids: set[str] | None=None) -> ExpensePayload:` (стр. 4967)
- `def _income_payload(income: Income) -> IncomePayload:` (стр. 4991)
- `def _penalty_payload(penalty: Penalty) -> PenaltyPayload:` (стр. 5018)
- `def _service_payload(service: Service) -> ServicePayload:` (стр. 5048)
- `def _box_payload(box: Box) -> BoxPayload:` (стр. 5099)
- `def _visible_boxes(db: Session) -> list[Box]:` (стр. 5123)
- `def _visible_boxes.box_order(box: Box) -> tuple[int, int, str, str]:` (стр. 5133)
- `def _schedule_payload(entry: ScheduleEntry) -> SchedulePayload:` (стр. 5169)
- `def _settings_payload(db: Session) -> SettingsBundlePayload:` (стр. 5205)
- `def _empty_settings_payload() -> SettingsBundlePayload:` (стр. 5344)
- `def _scoped_settings_payload(db: Session, role: str, actor_id: str) -> SettingsBundlePayload:` (стр. 5428)
- `def _session_payload(session_data: dict) -> SessionPayload:` (стр. 5464)
- `def _mark_overdue_bookings_for_admin_review(db: Session) -> None:` (стр. 5490)
- `def _session_booking_options(*, with_payroll: bool):` (стр. 5536)
- `def _compact_booking_condition(history_from: date):` (стр. 5545)
- `def _build_bootstrap(db: Session, session_data: dict, role_preview: RolePreviewState | None=None, compact: bool=False, include_history: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 5555)
- `def _resolve_user_from_init_data(authorization: str, db: Session) -> dict | None:` (стр. 5788)
- `def _role_preview_setting_key(telegram_id: str) -> str:` (стр. 5929)
- `def _read_role_preview(db: Session, telegram_id: str) -> dict:` (стр. 5933)
- `def _write_role_preview(db: Session, telegram_id: str, state: dict | None) -> None:` (стр. 5966)
- `def _telegram_id_from_init_data(authorization: str) -> str:` (стр. 5985)
- `def _preview_actor_query(db: Session, role: str) -> list[RolePreviewActor]:` (стр. 6002)
- `def _preview_session_data(db: Session, role: str, actor_id: str) -> dict | None:` (стр. 6037)
- `def _apply_role_preview(db: Session, authorization: str, session_data: dict) -> dict:` (стр. 6062)
- `def _role_preview_state(db: Session, authorization: str, session_data: dict) -> RolePreviewState:` (стр. 6088)
- `def _require_session(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> dict:` (стр. 6126)
- `def _extract_telegram_id_from_init_data(authorization: str) -> str:` (стр. 6157)
- `def register_or_login_client(payload: ClientRegisterRequest, request: Request, db: Session=Depends(get_db), compact: bool=False, include_history: bool=False) -> BootstrapPayload:` (стр. 6197)
- `def staff_login(payload: StaffLoginRequest, request: Request, db: Session=Depends(get_db)) -> dict:` (стр. 6343)
- `async def authenticate_via_telegram(request: Request, db: Session=Depends(get_db), compact: bool=False, include_history: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 6393)
- `def link_staff_account(payload: StaffLinkRequest, request: Request, db: Session=Depends(get_db), compact: bool=False, include_history: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 6423)
- `def authenticate_primary_owner_via_telegram(request: Request, db: Session=Depends(get_db), compact: bool=False, include_history: bool=False) -> BootstrapPayload:` (стр. 6481)
- `def switch_role(payload: SwitchRoleRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db), compact: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 6522)
- `def _ensure_staff_role(session_data: dict, allowed: set[str]) -> None:` (стр. 6561)
- `def _validated_booking_workers(db: Session, workers: list[BookingWorkerPayload]) -> list[BookingWorkerPayload]:` (стр. 6571)
- `def _ensure_worker_percent_cap(workers: list) -> None:` (стр. 6667)
- `def _ensure_subtract_fits_net(db: Session, booking: Booking, new_subtract_total: int) -> None:` (стр. 6686)
- `def _booking_payload_for_response(db: Session, booking: Booking, role: str | None=None) -> BookingPayload:` (стр. 6713)
- `def _sync_booking_workers(db: Session, booking: Booking, workers: list[BookingWorkerPayload]) -> None:` (стр. 6729)
- `def _sync_booking_materials(db: Session, booking: Booking, materials: list[BookingMaterialPayload]) -> None:` (стр. 6757)
- `def _send_telegram_safe(chat_id: str | None, text: str) -> None:` (стр. 6792)
- `def tg_notify(db: Session, chat_id: str | None, text: str) -> None:` (стр. 6808)
- `def _deliver_booking_messages(ids: tuple[str, ...]) -> None:` (стр. 6824)
- `def _commit_booking_notifications(db: Session, background_tasks: BackgroundTasks) -> None:` (стр. 6832)
- `def _telegram_display_name(telegram_user: dict, fallback: str) -> str:` (стр. 6851)
- `def _owner_two_factor_recipient(db: Session) -> StaffUser:` (стр. 6867)
- `def _all_active_owners(db: Session) -> list[StaffUser]:` (стр. 6897)
- `def _all_owner_telegram_recipients(db: Session) -> list[StaffUser]:` (стр. 6919)
- `def _booking_reminder_target_date(days_ahead: int=1) -> str:` (стр. 6949)
- `def _get_booking_reminder_hours(owner_settings: dict[str, Any]) -> int:` (стр. 6954)
- `def _worker_notification_settings_map(db: Session) -> dict[str, dict[str, Any]]:` (стр. 6966)
- `def _booking_reminder_state(db: Session) -> dict[str, Any]:` (стр. 6974)
- `def _return_reminder_state(db: Session) -> dict[str, Any]:` (стр. 6982)
- `def _shift_checklists_state(db: Session) -> list[dict[str, Any]]:` (стр. 6990)
- `def _admin_shift_inspections_state(db: Session) -> list[dict[str, Any]]:` (стр. 7000)
- `def _compute_shift_attendance(inspections: list[dict], worker_id: str, date_from: date, date_to: date) -> tuple[int, list[str]]:` (стр. 7010)
- `def _period_to_date_range(period: str) -> tuple[date, date]:` (стр. 7118)
- `def _admin_shift_owner_bot_state(db: Session) -> dict[str, Any]:` (стр. 7164)
- `def _cleanup_booking_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]:` (стр. 7174)
- `def _cleanup_return_reminder_deliveries(deliveries: dict[str, Any]) -> dict[str, str]:` (стр. 7194)
- `def _booking_client_reminder_message(booking: Booking) -> str:` (стр. 7214)
- `def _booking_worker_reminder_message(booking: Booking, worker_name: str) -> str:` (стр. 7236)
- `def _dispatch_booking_reminders(db: Session, *, target_date: str | None=None, force: bool=False, pending: list[str] | None=None) -> OwnerReminderDispatchPayload:` (стр. 7258)
- `def _dispatch_booking_reminders.notify(role: str, actor: str, chat_id: str | None, text: str, booking: Booking=booking, planned: datetime=planned, start: datetime=start) -> None:` (стр. 7331)
- `def _latest_completed_visits_query():` (стр. 7379)
- `def _dispatch_return_visit_reminders(db: Session, *, pending: list[str] | None=None, once_daily: bool=False, preferences: dict | None=None) -> int:` (стр. 7402)
- `def _run_reminders(db: Session, target_date: str | None=None, *, automatic: bool=False, deliver_now: bool=True) -> OwnerReminderDispatchPayload:` (стр. 7480)
- `def _shift_checklist_payload(entry: dict[str, Any]) -> ShiftChecklistPayload:` (стр. 7505)
- `def _chemistry_stock_items(db: Session) -> list[StockItem]:` (стр. 7559)
- `def _latest_shift_checklist_entry(entries: list[dict[str, Any]], worker_id: str, phase: str) -> dict[str, Any] | None:` (стр. 7575)
- `def _clean_data_url_prefix(data_url: str) -> str:` (стр. 7597)
- `def _decode_data_url_image(data_url: str) -> tuple[str, bytes]:` (стр. 7605)
- `def _admin_shift_inspection_supplies(db: Session) -> list[dict[str, Any]]:` (стр. 7671)
- `def _admin_shift_inspection_payload(entry: dict[str, Any]) -> AdminShiftInspectionPayload:` (стр. 7729)
- `def _admin_shift_caption(entry: dict[str, Any]) -> str:` (стр. 7818)
- `def _admin_shift_owner_inline_keyboard(inspection_id: str) -> dict[str, Any]:` (стр. 7870)
- `def _notify_owner_about_admin_shift(db: Session, entry: dict[str, Any]) -> None:` (стр. 7898)
- `def _apply_admin_shift_review(db: Session, inspection_id: str, *, action: str, issue_note: str, owner_actor_id: str) -> AdminShiftInspectionPayload:` (стр. 7968)
- `def _serialize_state_datetime(value: datetime | None) -> str | None:` (стр. 8088)
- `def _parse_state_datetime(value: Any) -> datetime | None:` (стр. 8100)
- `def _owner_database_reset_state(db: Session) -> dict[str, Any] | None:` (стр. 8122)
- `def _save_owner_database_reset_state(db: Session, value: dict[str, Any]) -> dict[str, Any]:` (стр. 8135)
- `def _clear_owner_database_reset_state(db: Session) -> None:` (стр. 8147)
- `def _normalize_database_reset_phrase(value: str) -> str:` (стр. 8161)
- `def _database_reset_enabled() -> bool:` (стр. 8171)
- `def _require_reset_enabled(session_data: dict) -> None:` (стр. 8177)
- `def _owner_database_reset_warnings(preview: OwnerDatabaseResetPreviewPayload) -> list[str]:` (стр. 8183)
- `def _perform_owner_database_reset(db: Session) -> None:` (стр. 8226)
- `def start_owner_database_reset(payload: OwnerDatabaseResetStartRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerDatabaseResetStartPayload:` (стр. 8262)
- `def approve_owner_database_reset(payload: OwnerDatabaseResetApproveRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerDatabaseResetApprovePayload:` (стр. 8328)
- `def execute_owner_database_reset(payload: OwnerDatabaseResetExecuteRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerDatabaseResetExecutePayload:` (стр. 8392)
- `def _dmy_key(col):` (стр. 8439)
- `def _data_cleanup_resolve_period(payload: DataCleanupRequest):` (стр. 8447)
- `def _data_cleanup_collect(db: Session, entities: list[str], period) -> dict[str, list[Any]]:` (стр. 8485)
- `def _data_cleanup_collect._range_filter_dmy(col):` (стр. 8489)
- `def _data_cleanup_collect._older_filter_dmy(col, cutoff: date):` (стр. 8498)
- `def _data_cleanup_collect._created_at_in_scope(created_at: datetime | None, fallback_dmy: str | None=None) -> bool:` (стр. 8645)
- `def _data_cleanup_label(entity: str, obj: Any) -> tuple[str, str]:` (стр. 8688)
- `def _data_cleanup_preview_payload(db: Session, payload: DataCleanupRequest) -> DataCleanupPreviewPayload:` (стр. 8715)
- `def _locked_trash_items(db: Session, payload: TrashRestoreRequest | TrashPurgeRequest) -> list[TrashItem]:` (стр. 8792)
- `def _trash_get_entity(obj_type: str, entity_id: str, db: Session, *, restoring: bool=False) -> Any | None:` (стр. 8810)
- `def _purge_trash_entity(db: Session, item: TrashItem) -> None:` (стр. 8827)
- `def _trash_purge_expired(db: Session) -> int:` (стр. 8845)
- `def preview_data_cleanup(payload: DataCleanupRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DataCleanupPreviewPayload:` (стр. 8876)
- `def execute_data_cleanup(payload: DataCleanupRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DataCleanupExecutePayload:` (стр. 8886)
- `def list_data_cleanup_batches(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[DataCleanupBatchPayload]:` (стр. 8966)
- `def list_trash(batchId: str | None=None, entity: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> TrashListPayload:` (стр. 9016)
- `def list_audit_log(action: str | None=None, limit: int=100, offset: int=0, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AuditLogListPayload:` (стр. 9058)
- `def restore_trash(payload: TrashRestoreRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 9107)
- `def purge_trash(payload: TrashPurgeRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 9161)
- `def _parse_date(s: str) -> date | None:` (стр. 9210)
- `def _owner_export_file(db: Session, actor_id: str, kind: str, segment: str='all', date_from: str | None=None, date_to: str | None=None) -> GeneratedExport:` (стр. 9236)
- `def _owner_export_file._in_range(d: str | None) -> bool:` (стр. 9396)
- `def _live_piggy_transactions(db: Session, *, types: Iterable[str] | None=None, start: date | None=None, end: date | None=None) -> list[PiggyBankTransaction]:` (стр. 9506)
- `def _transaction_bookings(db: Session, transactions, bookings, *, summary_only=False) -> dict[str, Booking]:` (стр. 9524)
- `def _piggy_bank_export_file(db: Session, actor_id: str, date_from: str | None=None, date_to: str | None=None, resource_group: str | None=None) -> GeneratedExport:` (стр. 9539)
- `def _download_response(export_file: GeneratedExport) -> Response:` (стр. 9608)
- `class _PartialBroadcastError(Exception):` (стр. 9628)
- `def _PartialBroadcastError.__init__(self, payload: TelegramBroadcastPayload) -> None:` (стр. 9634)
- `async def _partial_broadcast_error_handler(request: Request, exc: Exception) -> AsciiJSONResponse:` (стр. 9643)
- `def _send_export_to_telegram(db: Session, actor_id: str, export_file: GeneratedExport) -> OwnerExportDeliveryPayload:` (стр. 9684)
- `class _OwnerSummaryBatch:` (стр. 9817)
- `def _OwnerSummaryBatch.report(self, segment: ReportSegment) -> OwnerSummaryReport:` (стр. 9832)
- `def _OwnerSummaryBatch.export(self, db: Session, owner: StaffUser, segment: ReportSegment) -> GeneratedExport:` (стр. 9841)
- `def _owner_summary_files(db: Session, actor_id: str, period: str, segment: str) -> tuple[OwnerSummaryReport, GeneratedExport]:` (стр. 9853)
- `def _load_owner_summary_batch(db: Session, period: ReportPeriod, *, last_closed_day: bool=False) -> _OwnerSummaryBatch:` (стр. 9890)
- `def _send_summary_document(recipient: StaffUser, export_file: GeneratedExport, report: OwnerSummaryReport) -> None:` (стр. 9970)
- `def _notify_owner_summary(db: Session, owners: list[StaffUser], report: OwnerSummaryReport) -> None:` (стр. 9985)
- `def _send_owner_summary_report(db: Session, actor_id: str, report: OwnerSummaryReport, export_file: GeneratedExport) -> Response:` (стр. 9993)
- `def download_owner_export(kind: str, segment: str='all', date_from: str | None=None, date_to: str | None=None, resource_group: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> Response:` (стр. 10094)
- `def send_owner_export_to_telegram(kind: str, segment: str='all', date_from: str | None=None, date_to: str | None=None, resource_group: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerExportDeliveryPayload:` (стр. 10126)
- `def send_owner_summary_report_to_telegram(period: str, segment: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> Response:` (стр. 10158)
- `def _booking_car_label(car: str | None, plate: str | None) -> str:` (стр. 10172)
- `def _admin_booking_notification_title(client_name: str, car: str | None, plate: str | None) -> str:` (стр. 10184)
- `def _booking_datetime_label(date: str | None, time: str | None) -> str:` (стр. 10196)
- `def _admin_booking_notification_text(client_name: str, car: str | None, plate: str | None, date: str | None, time: str | None) -> str:` (стр. 10212)
- `def _additional_services_block(booking: Booking) -> str:` (стр. 10232)
- `def _booking_all_worker_ids(booking: Booking) -> set[str]:` (стр. 10255)
- `def _notify_admins_about_booking(db: Session, booking: Booking) -> None:` (стр. 10264)
- `def _notify_owners_about_booking(db: Session, booking: Booking) -> None:` (стр. 10298)
- `def _service_category_key(value: str | None) -> str:` (стр. 10328)
- `def _resource_group_key(value: str | None) -> str:` (стр. 10336)
- `def _normalized_text(value: str | None) -> str:` (стр. 10344)
- `def _default_service_resource_group(service: Service | None) -> str:` (стр. 10352)
- `def _default_box_resource_group(box: Box | None) -> str:` (стр. 10364)
- `def _service_resource_group(service: Service | None) -> str:` (стр. 10384)
- `def _booking_box_catalog(db: Session, resource_group: str | None, *, rental_fallback: int | None=None) -> tuple[list[str], dict[str, int]]:` (стр. 10400)
- `def _compatible_box_names(db: Session, resource_group: str | None) -> list[str]:` (стр. 10421)
- `def _is_box_rental_service(service: Service | None) -> bool:` (стр. 10428)
- `def _is_self_service_wash(service: Service | None) -> bool:` (стр. 10445)
- `def _is_detailing_service(service: Service | None) -> bool:` (стр. 10455)
- `def _resource_group_for_service_category(category: str | None) -> str:` (стр. 10467)
- `def _box_by_name(db: Session, box_name: str) -> Box | None:` (стр. 10481)
- `def _normalize_service_and_box_resources(db: Session) -> None:` (стр. 10489)
- `def _hourly_rate(box: Box | None, fallback_price: int) -> int:` (стр. 10697)
- `def _box_hourly_price(db: Session, box_name: str, fallback_price: int) -> int:` (стр. 10703)
- `def _payment_type_label(payment_type: str) -> str:` (стр. 10710)
- `def _booking_payment_label(booking: Booking) -> str:` (стр. 10728)
- `def _notify_owners(db: Session, text: str) -> None:` (стр. 10740)
- `def _booking_receipt_text(booking: Booking, *, worker_name: str | None=None) -> str:` (стр. 10776)
- `def _notify_booking_completion_receipt(db: Session, booking: Booking, *, worker_name: str | None=None) -> None:` (стр. 10808)
- `def _notify_owner_about_worker_booking_event(db: Session, booking: Booking, *, worker_name: str, event_label: str) -> None:` (стр. 10880)
- `def _notify_workers_about_assignment(db: Session, booking: Booking, worker_ids: set[str]) -> None:` (стр. 10923)
- `def _notify_workers_about_additional_service(db: Session, booking: Booking, asvc: BookingAdditionalService) -> None:` (стр. 11011)
- `def _notify_workers_about_note(db: Session, booking: Booking, worker_ids: set[str]) -> None:` (стр. 11113)
- `def _notify_workers_about_reschedule(db: Session, booking: Booking, worker_ids: set[str], previous_date: str, previous_time: str, previous_box: str) -> None:` (стр. 11185)
- `def _payroll_entry_label(kind: str) -> str:` (стр. 11275)
- `def _notify_worker_about_payroll_entry(db: Session, worker: StaffUser, *, actor_role: str, actor_id: str, kind: str, amount: int | Decimal, note: str) -> None:` (стр. 11297)
- `def update_client_me(payload: ClientProfileInput, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ClientProfilePayload:` (стр. 11369)
- `def update_client_me._safe_digits(value: str) -> str:` (стр. 11385)
- `def archive_client(client_id: str, payload: ClientArchiveRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ClientSummaryPayload:` (стр. 11450)
- `def delete_client(client_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 11468)
- `def update_client_card(client_id: str, payload: ClientCardUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ClientSummaryPayload:` (стр. 11490)
- `def create_client(payload: ClientCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ClientSummaryPayload:` (стр. 11590)
- `def health(response: Response) -> GenericMessage:` (стр. 11656)
- `def _debug_owner_session(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> dict:` (стр. 11662)
- `def _default_content() -> ContentPayload:` (стр. 11696)
- `def _normalize_legacy_content(value: dict) -> dict:` (стр. 11776)
- `def _get_content(db: Session) -> ContentPayload:` (стр. 11799)
- `def get_public_content(db: Session=Depends(get_db)) -> ContentPayload:` (стр. 11813)
- `def save_content(payload: ContentPayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ContentPayload:` (стр. 11827)
- `def _detected_image_format(header: bytes) -> str | None:` (стр. 11869)
- `def _upload_headers(filename: str) -> dict[str, str]:` (стр. 11881)
- `async def upload_file(file: UploadFile, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 11893)
- `async def serve_upload(filename: str, db: Session=Depends(get_db)) -> Response:` (стр. 11945)
- `def submit_contact(payload: ContactPayload, request: Request, background_tasks: BackgroundTasks, db: Session=Depends(get_db)) -> ContactReceipt:` (стр. 11966)
- `def get_contact_requests(before: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ContactPage:` (стр. 11984)
- `def handle_telegram_webhook(payload: dict[str, Any], telegram_secret: str | None=Header(default=None, alias='X-Telegram-Bot-Api-Secret-Token')) -> GenericMessage:` (стр. 11995)
- `def resync_telegram_webhook(session_data: dict=Depends(_require_session)) -> GenericMessage:` (стр. 12048)
- `def _stock_category_descendant_ids(db: Session, root_id: str) -> set[str]:` (стр. 12085)
- `def _normalize_parent_id(value: str | None) -> str | None:` (стр. 12103)
- `def _validate_stock_category_parent(db: Session, category_id: str | None, new_parent_id: str | None) -> None:` (стр. 12109)
- `def list_stock_categories(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[StockCategoryPayload]:` (стр. 12129)
- `def create_stock_category(payload: StockCategoryCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockCategoryPayload:` (стр. 12142)
- `def update_stock_category(category_id: str, payload: StockCategoryUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockCategoryPayload:` (стр. 12167)
- `def delete_stock_category(category_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 12201)
- `def get_booking_availability(date: str, duration: int=30, serviceId: str | None=None, resourceGroup: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingAvailabilityPayload:` (стр. 12237)
- `def _google_sync_booking(db, booking, *, action='upsert') -> None:` (стр. 12275)
- `def _commit_booking(db: Session, booking: Booking, background_tasks: BackgroundTasks | None=None, *, action: str='upsert') -> None:` (стр. 12287)
- `def _google_after_commit(db: Session, booking: Booking, job_id: str | None, action: str) -> None:` (стр. 12301)
- `def _google_sync_loop(stop_event=None) -> None:` (стр. 12316)
- `def lookup_booking_request(payload: BookingCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 12341)
- `def create_booking(payload: BookingCreateRequest, background_tasks: BackgroundTasks, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 12354)
- `def _write_off_booking_materials(db: Session, booking: Booking) -> None:` (стр. 12929)
- `def _booking_materials_cost(db: Session, booking: Booking, service_override: Service | None=None, *, catalog: SplitCatalog | None=None) -> int:` (стр. 13023)
- `def _booking_materials_cost_actual(db: Session, booking: Booking, service_override: Service | None=None, *, catalog: SplitCatalog | None=None) -> int:` (стр. 13034)
- `def _asvc_link_earned(asvc_price: int, alink) -> int:` (стр. 13063)
- `def _asvc_worker_payments(asvc: BookingAdditionalService) -> list[tuple[AdditionalServiceWorker, int]]:` (стр. 13074)
- `def _asvc_paid_amount(asvc: BookingAdditionalService) -> int:` (стр. 13086)
- `def _ensure_extra_outsource_fits(asvc: BookingAdditionalService) -> None:` (стр. 13092)
- `def _booking_main_outsource(booking: Booking, main_price: int) -> int:` (стр. 13097)
- `def _catalog_lines(booking: Booking) -> list[dict]:` (стр. 13104)
- `def _booking_added_price(booking: Booking) -> int:` (стр. 13109)
- `def _booking_main_price(booking: Booking) -> int:` (стр. 13115)
- `def _booking_main_base(booking: Booking) -> int:` (стр. 13119)
- `def _ensure_main_outsource_fits(booking: Booking) -> None:` (стр. 13125)
- `def _resolve_outsourcer_id(db: Session, outsourcer_id: str | None, *, current_id: str | None=None) -> str | None:` (стр. 13143)
- `def _booking_outsource_total(booking: Booking) -> int:` (стр. 13161)
- `def _outsourcer_name(db: Session, outsourcer_id: str | None) -> str:` (стр. 13170)
- `def _should_persist_owner_shares(split: dict) -> bool:` (стр. 13175)
- `def _booking_money_split(db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None=None, *, service_override: Service | None=None, validate_overrides: bool=False, allocate_owner_ids: bool=True, catalog: SplitCatalog | None=None) -> dict:` (стр. 13197)
- `def _booking_money_split._asvc_service(asvc):` (стр. 13223)
- `def _booking_money_split._compute_master(base: int) -> tuple[dict[str, int], int, int]:` (стр. 13254)
- `def _booking_money_split._allocate_owners(claimed: int, limit: int) -> tuple[int, dict[str, int]]:` (стр. 13386)
- `def _booking_money_split._allocate_owners._distribute_legacy() -> None:` (стр. 13416)
- `def _freeze_booking_split(db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None=None) -> dict:` (стр. 13621)
- `def _booking_split_auto(db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None=None, *, allocate_owner_ids: bool=True, catalog: SplitCatalog | None=None) -> dict:` (стр. 13637)
- `def _booking_deposits(booking: Booking, split: dict):` (стр. 13727)
- `def _process_piggy_bank_for_booking(db: Session, booking: Booking, *, force_credit_replay: bool=False) -> None:` (стр. 13743)
- `def _sync_service_deposits(db: Session, booking: Booking, split: dict, *, fill_only: bool=False) -> None:` (стр. 13782)
- `def _reconcile_piggy_for_booking(db: Session, booking: Booking, *, include_credit: bool=False, complaints_by_worker: dict[str, list] | None=None) -> None:` (стр. 13810)
- `def _reconcile_owner_shares_for_booking(db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None=None, inactive_owner_ids: set[str] | None=None) -> dict:` (стр. 13822)
- `def _resync_completed_booking_money(db: Session, booking: Booking, complaints_by_worker: dict[str, list] | None=None) -> None:` (стр. 13893)
- `def _process_owner_profit_share(db: Session, booking: Booking, *, force_credit_replay: bool=False) -> None:` (стр. 13918)
- `def _validate_booking_patch(db: Session, booking: Booking, payload: BookingUpdateRequest, updates: dict, session_data: dict) -> list[BookingWorkerPayload]:` (стр. 13996)
- `def _apply_booking_patch(db: Session, booking: Booking, payload: BookingUpdateRequest, updates: dict, session_data: dict, next_workers: list[BookingWorkerPayload], before: BookingBefore) -> None:` (стр. 14101)
- `def _post_booking_money(db: Session, booking: Booking, before: BookingBefore | None=None) -> None:` (стр. 14174)
- `def _queue_booking_changes(db: Session, booking: Booking, payload: BookingUpdateRequest, session_data: dict, before: BookingBefore) -> None:` (стр. 14204)
- `def update_booking(booking_id: str, payload: BookingUpdateRequest, background_tasks: BackgroundTasks, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 14296)
- `def delete_booking(booking_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 14324)
- `def add_booking_service(booking_id: str, payload: AddBookingServiceRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 14432)
- `def add_booking_additional_service(booking_id: str, payload: AddAdditionalServiceRequest, background_tasks: BackgroundTasks, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 14493)
- `def remove_booking_additional_service(booking_id: str, additional_service_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 14615)
- `def update_booking_additional_service(booking_id: str, additional_service_id: str, payload: UpdateAdditionalServiceRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingPayload:` (стр. 14662)
- `def create_notification(payload: NotificationCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> NotificationPayload:` (стр. 14747)
- `def mark_notification_read(notification_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> NotificationPayload:` (стр. 14833)
- `def mark_all_notifications_read(payload: ReadAllNotificationsRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 14907)
- `def list_my_notifications(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[NotificationPayload]:` (стр. 14943)
- `def _active_master_recipients(db: Session) -> list[StaffUser]:` (стр. 14947)
- `def broadcast_to_workers(payload: WorkerBroadcastRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerBroadcastResponse:` (стр. 14952)
- `def _claim_tag(notification_id: str, worker_id: str, action: str) -> str:` (стр. 15002)
- `def _already_reported(db: Session, tag: str) -> bool:` (стр. 15006)
- `def take_notification_to_work(notification_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> NotificationPayload:` (стр. 15012)
- `def complete_notification_task(notification_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> NotificationPayload:` (стр. 15044)
- `def _assign_stock_category(db: Session, item: StockItem, data: dict) -> None:` (стр. 15075)
- `def lookup_stock_receipt(payload: StockItemCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockItemPayload:` (стр. 15095)
- `def create_stock_item(payload: StockItemCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockItemPayload:` (стр. 15105)
- `def update_stock_item(item_id: str, payload: StockItemUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockItemPayload:` (стр. 15153)
- `def write_off_stock(item_id: str, payload: StockWriteOffRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> StockItemPayload:` (стр. 15199)
- `def get_write_off_history(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[StockWriteOffPayload]:` (стр. 15247)
- `def delete_stock_item(item_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 15279)
- `def list_shift_checklists(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[ShiftChecklistPayload]:` (стр. 15315)
- `def submit_shift_checklist(payload: ShiftChecklistSubmitRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ShiftChecklistPayload:` (стр. 15357)
- `def list_admin_shift_inspections(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[AdminShiftInspectionPayload]:` (стр. 15483)
- `def get_admin_shift_inspection_photo(inspection_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> Response:` (стр. 15525)
- `def submit_admin_shift_inspection(payload: AdminShiftInspectionSubmitRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AdminShiftInspectionPayload:` (стр. 15607)
- `def review_admin_shift_inspection(inspection_id: str, payload: AdminShiftInspectionReviewRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AdminShiftInspectionPayload:` (стр. 15769)
- `def open_shift_for_masters(payload: OwnerShiftOpeningRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AdminShiftInspectionPayload:` (стр. 15802)
- `def create_expense(payload: ExpenseCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ExpensePayload:` (стр. 15928)
- `def _check_payroll_budget_amount(amount: Decimal) -> None:` (стр. 16007)
- `def _check_piggy_debt_reduction(db: Session, worker_id: str, reduction: Decimal) -> None:` (стр. 16013)
- `def update_expense(expense_id: str, payload: ExpenseUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ExpensePayload:` (стр. 16029)
- `def list_incomes(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[IncomePayload]:` (стр. 16124)
- `def create_income(payload: IncomeCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> IncomePayload:` (стр. 16172)
- `def update_income(income_id: str, payload: IncomeUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> IncomePayload:` (стр. 16270)
- `def _piggy_not_counted_items(db: Session, *, booking_id: str | None, completed_bookings: Sequence[Booking], catalog: SplitCatalog, tx_bookings: dict[str, Booking], complaints_by_worker: dict[str, list], all_txs: Sequence[PiggyBankTransaction], is_live_deposit: Callable[[Any], bool], bucket_tx_types: AbstractSet[str], groups: tuple[str, ...]) -> list[PiggyNotCountedItem]:` (стр. 16361)
- `def _piggy_not_counted_items._day(value: str | None) -> date | None:` (стр. 16388)
- `def _piggy_not_counted_items._ts(obj: Any) -> datetime:` (стр. 16391)
- `def _piggy_not_counted_items._booking_fields(b: Booking | None) -> dict[str, Any]:` (стр. 16396)
- `def _piggy_not_counted_items._before_first_count(group: str, b: Booking) -> bool:` (стр. 16422)
- `class _PiggyDebt:` (стр. 16548)
- `def _PiggyDebt.apply_movement(self, group: str, amount: Decimal) -> None:` (стр. 16555)
- `def _piggy_debts(db: Session, worker_id: str | None=None) -> dict[str, _PiggyDebt]:` (стр. 16571)
- `def get_piggy_bank(booking_id: str | None=None, date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PiggyBankResponse:` (стр. 16630)
- `def get_piggy_bank._in_range(d: str | None) -> bool:` (стр. 16651)
- `def get_piggy_bank.period_candidate(column):` (стр. 16679)
- `def get_piggy_bank._is_live_deposit(tx: PiggyBankTransaction) -> bool:` (стр. 16698)
- `def get_piggy_bank._budget_sum(group: str, *types: str):` (стр. 16961)
- `def _piggy_daily_zero() -> dict[str, float]:` (стр. 17227)
- `def _piggy_tx_local_date(created_at: datetime | None) -> date | None:` (стр. 17239)
- `def _piggy_expense_day(expense: Expense) -> date | None:` (стр. 17250)
- `def _payroll_mirror_ids(db: Session) -> tuple[set[str], set[str]]:` (стр. 17263)
- `def _piggy_budget_movements(db: Session, linked_expense_ids: Iterable[str], *, expenses=None, incomes=None):` (стр. 17272)
- `def _piggy_ledger(db: Session, live_tx: list[PiggyBankTransaction] | None=None, *, expenses=None, incomes=None) -> list[PiggyBankTransaction]:` (стр. 17291)
- `def _piggy_amounts(db: Session, *, daily: bool=False):` (стр. 17326)
- `def _piggy_daily_aggregates(db: Session, groups: list[str]) -> dict[str, dict[date, dict[str, float]]]:` (стр. 17355)
- `def _piggy_daily_aggregates._row(group: str, day: date) -> dict[str, float]:` (стр. 17359)
- `def _piggy_day_net(row: dict[str, float]) -> float:` (стр. 17391)
- `def get_piggy_bank_daily(date_from: str | None=None, date_to: str | None=None, resource_group: str='all', session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 17399)
- `def put_piggy_cash_count(payload: PiggyCashCountRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 17542)
- `def delete_piggy_cash_count(date_value: str=Query(alias='date'), resource_group: str=Query(alias='resource_group'), session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 17611)
- `def _piggy_operation_payload(tx: PiggyBankTransaction, booking: Booking | None=None, payroll_id: str | None=None) -> PiggyBankTransactionPayload:` (стр. 17647)
- `def _piggy_request_replay(db: Session, payload: PiggyBankWithdrawRequest | PiggyBankRepayRequest | PiggyBankDepositRequest | PiggyBankAdjustRequest) -> PiggyBankTransactionPayload | None:` (стр. 17669)
- `def piggy_bank_withdraw(payload: PiggyBankWithdrawRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PiggyBankTransactionPayload:` (стр. 17733)
- `def piggy_bank_repay(payload: PiggyBankRepayRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PiggyBankTransactionPayload:` (стр. 17970)
- `def piggy_bank_deposit(payload: PiggyBankDepositRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PiggyBankTransactionPayload:` (стр. 18108)
- `def piggy_bank_adjust(payload: PiggyBankAdjustRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PiggyBankTransactionPayload:` (стр. 18155)
- `def _piggy_deleted_row_snapshot(row: PiggyBankTransaction | Expense | PayrollEntry) -> dict[str, Any]:` (стр. 18241)
- `def _restore_piggy_deleted_row(db: Session, model: type[PiggyBankTransaction | Expense | PayrollEntry], snapshot: dict[str, Any]) -> None:` (стр. 18250)
- `def delete_piggy_bank_transaction(tx_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 18269)
- `def restore_piggy_bank_transaction(deletion_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 18327)
- `def _deposit_balance(db: Session, client_id: str) -> Decimal:` (стр. 18369)
- `def _deposit_add_transaction(db: Session, client_id: str, txn_type: str, amount: float, description: str, *, date: str, booking_id: str | None=None, created_by_id: str | None=None, op_key: str | None=None, op_fingerprint: str | None=None) -> DepositTransaction:` (стр. 18375)
- `def _post_deposit_amount(db: Session, client_id: str, payload: DepositTopUpRequest | DepositAdjustRequest, session_data: dict) -> tuple[Client, DepositTransaction]:` (стр. 18407)
- `def _deposit_txn_payload(db: Session, txn: DepositTransaction, *, vehicle: tuple[str | None, str | None] | None=None) -> DepositTransactionPayload:` (стр. 18430)
- `def _deposit_month_label() -> str:` (стр. 18454)
- `def _deposit_month_of(date_str: str) -> str:` (стр. 18456)
- `def _deposit_month_key(month: str) -> tuple[int, int]:` (стр. 18463)
- `def _deposit_month_wash_total_for(db: Session, client_id: str, month: str) -> float:` (стр. 18476)
- `def _deposit_plan_key(value: str | None) -> str:` (стр. 18480)
- `def _deposit_prev_month(month: str) -> str:` (стр. 18485)
- `def _deposit_month_wash_count_for(db: Session, client_id: str, month: str) -> int:` (стр. 18495)
- `def _deposit_carried_washes(db: Session, client: Client, month: str) -> int:` (стр. 18499)
- `def _deposit_wash_limit(db: Session, client: Client, month: str, *, carried: int | None=None) -> int:` (стр. 18510)
- `def _deposit_month_wash_extra(db: Session, client: Client, month: str) -> float:` (стр. 18520)
- `def _deposit_month_bookings_for(db: Session, client_id: str, month: str) -> list[tuple[Booking, Decimal]]:` (стр. 18529)
- `def _deposit_month_bookings_for._sort_key(booking: Booking) -> tuple:` (стр. 18557)
- `def _deposit_month_payable(client: Client, wash_total: float, wash_count: int, limit: int) -> float:` (стр. 18570)
- `def _deposit_months_active(start_month: str) -> int:` (стр. 18586)
- `def _deposit_wash_charges(*columns):` (стр. 18595)
- `def _deposit_month_usage(db: Session, client_id: str) -> dict[str, tuple[Decimal, int]]:` (стр. 18609)
- `def _deposit_month_rows(db: Session, client: Client, transactions: list[DepositTransaction], closed_months: dict[str, DepositMonth], usage: dict[str, tuple[Decimal, int]]) -> list[DepositMonthBreakdown]:` (стр. 18626)
- `def _deposit_overview(db: Session, client_id: str, client: Client) -> DepositOverview:` (стр. 18677)
- `def list_deposit_clients(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[DepositSummaryItem]:` (стр. 18777)
- `def update_deposit_subscription(client_id: str, payload: DepositSubscriptionUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 18843)
- `def deposit_topup(client_id: str, payload: DepositTopUpRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositTransactionPayload:` (стр. 18878)
- `def deposit_adjust(client_id: str, payload: DepositAdjustRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 18890)
- `def deposit_export_all_excel(date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> Response:` (стр. 18903)
- `def deposit_export_all_excel_telegram(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerExportDeliveryPayload:` (стр. 18920)
- `def deposit_export_excel_telegram(client_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerExportDeliveryPayload:` (стр. 18932)
- `def get_deposit_overview(client_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 18950)
- `def _lookup_deposit_operation(db: Session, client_id: str, payload: DepositTopUpRequest | DepositAdjustRequest | DepositWashRequest, session_data: dict) -> DepositTransaction:` (стр. 18962)
- `def lookup_topup(client_id: str, payload: DepositTopUpRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositTransactionPayload:` (стр. 18974)
- `def lookup_adjustment(client_id: str, payload: DepositAdjustRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 18983)
- `def lookup_deposit_wash(client_id: str, payload: DepositWashRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 18992)
- `def deposit_record_wash(client_id: str, payload: DepositWashRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 19001)
- `def deposit_settle_month(client_id: str, payload: DepositSettleRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DepositOverview:` (стр. 19123)
- `def deposit_export_excel(client_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> Response:` (стр. 19242)
- `def _week_bounds() -> tuple[date, date]:` (стр. 19269)
- `def _dmy(d: date) -> str:` (стр. 19280)
- `def _dmy_to_date(s: str) -> date:` (стр. 19285)
- `def _stored_date_in_range(value: str, date_from: date, date_to: date) -> bool:` (стр. 19290)
- `def get_wallet(date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WalletResponse:` (стр. 19303)
- `def get_worker_shift_attendance(worker_id: str, period: str | None=None, date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ShiftAttendancePayload:` (стр. 19509)
- `def get_all_workers_shift_attendance(period: str='week', session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[ShiftAttendancePayload]:` (стр. 19605)
- `def get_own_shift_attendance(period: str='week', session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ShiftAttendancePayload:` (стр. 19685)
- `def _assigned_to_workers(worker_ids: list[str] | set[str]):` (стр. 19745)
- `def _worker_bookings_query(db: Session, session_data: dict):` (стр. 19757)
- `def get_worker_booking_earnings(booking_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerBookingEarnings:` (стр. 19774)
- `def _worker_calendar_payload(booking: Booking) -> WorkerCalendarBookingPayload:` (стр. 19801)
- `def _worker_calendar_rows(db: Session, query) -> list[WorkerCalendarBookingPayload]:` (стр. 19852)
- `def get_worker_profile_summary(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerProfileSummary:` (стр. 19872)
- `def get_worker_calendar_bookings(session_data: dict=Depends(_require_session), db: Session=Depends(get_db), month: str | None=None) -> list[WorkerCalendarBookingPayload]:` (стр. 19896)
- `def _search_text_normalize(value: str) -> str:` (стр. 19936)
- `def _search_text_compact(value: str) -> str:` (стр. 19940)
- `def _search_plate_normalize(value: str) -> str:` (стр. 19944)
- `def _search_phone_digits(value: str) -> str:` (стр. 19949)
- `def _booking_search_predicate(query: str) -> Callable[[Any, Iterable[str]], bool]:` (стр. 19954)
- `def _booking_search_predicate.matches(booking: Any, additional_names: Iterable[str]) -> bool:` (стр. 19963)
- `def _booking_search_ids(db: Session, query, text: str, *, limit: int, offset: int=0) -> list[str]:` (стр. 19987)
- `def _booking_search_ids.matching_ids(batches) -> Iterable[str]:` (стр. 19996)
- `def search_worker_cars(q: str='', date: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[WorkerCalendarBookingPayload]:` (стр. 20017)
- `def create_penalty(payload: PenaltyCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PenaltyPayload:` (стр. 20048)
- `def revoke_penalty(penalty_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 20198)
- `def revoke_all_worker_penalties(worker_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 20344)
- `def generate_telegram_link_code(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> TelegramLinkCodePayload:` (стр. 20486)
- `def _upsert_setting[Value: (dict[str, Any], list[dict[str, Any]])](db: Session, key: str, value: Value) -> Value:` (стр. 20516)
- `def save_services(payload: list[ServicePayload], session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[ServicePayload]:` (стр. 20542)
- `def preview_service_split(payload: SplitPreviewRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SplitPreviewResponse:` (стр. 20663)
- `def save_boxes(payload: list[BoxPayload], session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[BoxPayload]:` (стр. 20805)
- `def save_schedule(payload: list[SchedulePayload], session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[SchedulePayload]:` (стр. 20863)
- `def save_admin_profile(payload: AdminProfilePayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AdminProfilePayload:` (стр. 20911)
- `def save_admin_notifications(payload: AdminNotificationSettings, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> AdminNotificationSettings:` (стр. 20985)
- `def save_worker_profile(worker_id: str, payload: WorkerProfilePayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerPayload:` (стр. 21009)
- `def save_worker_notifications(worker_id: str, payload: WorkerNotificationSettings, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerNotificationSettings:` (стр. 21075)
- `def save_owner_company(payload: OwnerCompanyPayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerCompanyPayload:` (стр. 21111)
- `def owner_delivery_status(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> DeliveryStatus:` (стр. 21134)
- `def save_owner_notifications(payload: OwnerNotificationSettings, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerNotificationSettings:` (стр. 21175)
- `def _owner_payout_weights(db: Session) -> dict[str, float]:` (стр. 21197)
- `def get_owner_payout(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerPayoutSettings:` (стр. 21220)
- `def save_owner_payout(payload: OwnerPayoutSettings, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerPayoutSettings:` (стр. 21235)
- `def save_owner_integrations(payload: OwnerIntegrationsPayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerIntegrationsPayload:` (стр. 21265)
- `def _google_callback_uri(request: Request) -> str:` (стр. 21288)
- `def get_google_calendar_auth_url(request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21299)
- `def _google_callback_page(ok: bool, text: str, hint: str='') -> HTMLResponse:` (стр. 21320)
- `def _google_callback_page.esc(value: str) -> str:` (стр. 21327)
- `def _state_is_pending_invite(db: Session, state: str) -> bool:` (стр. 21353)
- `def google_calendar_callback(code: str='', state: str='', error: str | None=None, request: Request=None, db: Session=Depends(get_db)) -> Response | dict:` (стр. 21370)
- `def disconnect_google_calendar(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21469)
- `def get_google_calendar_status(request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21488)
- `def create_google_calendar_invite(payload: GoogleInvitePayload, request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21525)
- `def delete_google_calendar_connection(connection_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21560)
- `def save_google_calendar_credentials(payload: GoogleCredentialsPayload, request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21586)
- `def delete_google_calendar_credentials(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21619)
- `def sync_google_calendar_now(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 21631)
- `def remind_admin_about_inactive_clients(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 21662)
- `def dispatch_owner_booking_reminders(payload: OwnerReminderDispatchRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerReminderDispatchPayload:` (стр. 21712)
- `def save_owner_security(payload: OwnerSecurityPayload, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerSecurityPayload:` (стр. 21723)
- `def save_worker_settings(payload: list[EmployeeSettingPayload], session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[WorkerPayload]:` (стр. 21759)
- `def _validated_salary_period(period: str, date_from: str | None, date_to: str | None) -> tuple[str, str]:` (стр. 21860)
- `def _payroll_period_data(db: Session, worker_ids: list[str], *, period: str, date_from: str, date_to: str) -> tuple[Iterable[Booking], Iterable[PayrollEntry], date | None, date | None]:` (стр. 21878)
- `def get_admin_workers_payroll(period: str='month', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db), preview_limit: Annotated[int | None, Query(ge=0, le=4)]=None) -> list[WorkerPayload]:` (стр. 21913)
- `def save_admin_worker_payroll(payload: list[EmployeeSettingPayload], period: str='all', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db), include_payroll: bool=True) -> list[WorkerPayload]:` (стр. 21943)
- `def _outsource_period_keys(period: str, date_from: str | None, date_to: str | None) -> tuple[str, str]:` (стр. 22035)
- `def _outsource_movements(db: Session, period: str, date_from: str | None, date_to: str | None) -> list[dict]:` (стр. 22052)
- `def _outsource_movements._row(name: str, price: int, paid: int, outsourcer_id: str | None, booking: Booking=booking) -> dict:` (стр. 22079)
- `def get_owner_outsource_payroll(period: str='month', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 22109)
- `def _outsourcer_payload(item: Outsourcer, *, full: bool=True) -> OutsourcerPayload:` (стр. 22132)
- `def _ensure_outsourcer_name_free(db: Session, name: str, *, exclude_id: str | None=None) -> None:` (стр. 22142)
- `def list_outsourcers(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[OutsourcerPayload]:` (стр. 22153)
- `def create_outsourcer(payload: OutsourcerCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OutsourcerPayload:` (стр. 22165)
- `def update_outsourcer(outsourcer_id: str, payload: OutsourcerUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OutsourcerPayload:` (стр. 22190)
- `def get_outsourcers_report(period: str='month', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 22218)
- `def get_outsourcer_movements(outsourcer_id: str, period: str='month', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 22272)
- `def create_payroll_entry(payload: PayrollEntryCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerPayload:` (стр. 22301)
- `def create_payroll_entry._confirmed_request() -> bool:` (стр. 22375)
- `def _editable_salary_entry(db: Session, entry_id: str) -> PayrollEntry:` (стр. 22637)
- `def update_payroll_entry(entry_id: str, payload: PayrollEntryUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PayrollEntryPayload:` (стр. 22657)
- `def delete_payroll_entry(entry_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 22818)
- `def update_booking_worker_override_earned(link_id: int, payload: OverrideEarnedRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 22902)
- `def _parse_booking_date_param(value: str) -> str:` (стр. 22951)
- `def _booking_money_split_detail(db: Session, booking: Booking, *, report: ReportSplits | None=None, complaints_by_worker: dict[str, list] | None=None) -> BookingMoneySplitDetail:` (стр. 22963)
- `def get_owner_bookings_history(date_from: str | None=None, date_to: str | None=None, status: str | None=None, q: str | None=None, limit: int=Query(default=500, ge=1, le=5000), offset: int=Query(default=0, ge=0), session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[BookingHistoryItem]:` (стр. 23181)
- `def _booking_owner_totals(rows: Iterable[tuple[OwnerProfitShare, str]]) -> dict[str, dict]:` (стр. 23271)
- `def get_owner_bookings_history_totals(date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingHistoryTotals:` (стр. 23286)
- `def get_owner_archive(date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ArchiveResponse:` (стр. 23437)
- `def get_owner_archive._in_range(d: str | None) -> bool:` (стр. 23457)
- `def get_owner_money_flow(date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> MoneyFlowResponse:` (стр. 23726)
- `def get_owner_money_flow._in_range(d: str | None) -> bool:` (стр. 23754)
- `def get_owner_money_flow._sort_dt(value: datetime | None) -> datetime:` (стр. 23768)
- `def get_owner_money_flow._entry_date_str(p: PayrollEntry) -> str:` (стр. 23775)
- `def get_owner_money_flow._date_sort_key(entry: MoneyFlowEntry) -> tuple[str, str]:` (стр. 23784)
- `def get_owner_booking_money_split(booking_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingMoneySplitDetail:` (стр. 24276)
- `def update_owner_booking_money_split(booking_id: str, payload: BookingMoneySplitUpdateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> BookingMoneySplitDetail:` (стр. 24290)
- `def repair_missing_owner_shares(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 24440)
- `def recalc_money_by_formulas(dryRun: bool=True, dateFrom: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> dict:` (стр. 24505)
- `def recalc_money_by_formulas._piggy_by_group() -> dict[str, int]:` (стр. 24545)
- `def _salary_date_range(period: str, ref: date | None=None, custom_from: str | None=None, custom_to: str | None=None) -> tuple[str, str]:` (стр. 24657)
- `def is_fixed_master_service(name: str | None) -> bool:` (стр. 24713)
- `def _is_fixed_master_service_db(db: Session, service_id: str | None, service_name: str | None, *, catalog: SplitCatalog | None=None) -> bool:` (стр. 24718)
- `def _resource_group_for_service(catalog: SplitCatalog, service_id: str) -> str:` (стр. 24735)
- `def _worker_period_bookings(db: Session, worker_id: str, start: str, end: str, *, segment: str='all') -> list[Booking]:` (стр. 24741)
- `def _salary_detail_bookings(db: Session, worker_id: str, start: str, end: str, segment: str) -> tuple[list[Booking], SplitCatalog, dict[str, list[Penalty]]]:` (стр. 24765)
- `def _worker_segment_earnings(db: Session, worker_id: str, *, date_from: str, date_to: str, complaints_by_worker: dict[str, list]) -> dict[str, int]:` (стр. 24781)
- `def _salary_booking_rate(booking: Booking, worker: StaffUser, link: BookingWorker | None, complaints: list[Penalty]) -> tuple[float, str]:` (стр. 24810)
- `def _salary_booking_actual_service(b: Booking, worker_id: str, worker_link: BookingWorker | None) -> tuple[str, str | None]:` (стр. 24830)
- `def _recent_salary_payout(db: Session, *, worker_id: str, actor_id: str, amount: int, op_date: str, resource_group: str) -> PayrollEntry | None:` (стр. 24854)
- `def _salary_entry_condition():` (стр. 24876)
- `def _cash_payroll_condition():` (стр. 24880)
- `def _payroll_entry_period_condition(worker_condition: Any, date_from: str, date_to: str) -> Any:` (стр. 24891)
- `def _payroll_entry_segments(db: Session, entries: list[PayrollEntry]) -> dict[str, str]:` (стр. 24924)
- `def _filter_payroll_entries_for_segment(db: Session, entries: list[PayrollEntry], segment: str) -> list[PayrollEntry]:` (стр. 24944)
- `def _salary_detail_entries(db: Session, worker_id: str, start: str, end: str, segment: str) -> tuple[list[PayrollEntry], dict[str, str]]:` (стр. 24954)
- `def _worker_period_balance(db: Session, worker: StaffUser, *, date_from: str, date_to: str, period: str, segment: str, complaints_by_worker: dict[str, list[Penalty]]) -> int:` (стр. 24986)
- `def owner_worker_salary_detail(worker_id: str, period: str='month', segment: str='all', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SalaryDetailResponse:` (стр. 25068)
- `def worker_my_salary_detail(period: str='month', segment: str='all', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SalaryDetailResponse:` (стр. 25364)
- `def owner_worker_pay_salary(worker_id: str, payload: PaySalaryRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PaySalaryResponse:` (стр. 25628)
- `def owner_worker_pay_salary._replay_response(existing: PayrollEntry) -> PaySalaryResponse:` (стр. 25655)
- `def _owner_salary_period(period: str, date_from: str | None, date_to: str | None) -> tuple[date | None, date | None]:` (стр. 25873)
- `def owner_salary_detail(period: str='month', date_from: str | None=None, date_to: str | None=None, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> OwnerSalaryDetailResponse:` (стр. 25892)
- `def set_owner_master_role(owner_id: str, payload: OwnerMasterRoleRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerPayload:` (стр. 26075)
- `def owner_pay_salary(payload: PayOwnerSalaryRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> PayOwnerSalaryResponse:` (стр. 26103)
- `def owner_pay_salary._pending_shares() -> list[OwnerProfitShare]:` (стр. 26126)
- `def owner_pay_salary._replay() -> PayOwnerSalaryResponse | None:` (стр. 26133)
- `def create_worker(payload: WorkerCreateRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> WorkerPayload:` (стр. 26344)
- `def reset_worker_password(worker_id: str, payload: ResetPasswordRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 26482)
- `def fire_worker(worker_id: str, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 26542)
- `async def _bootstrap_session(request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)):` (стр. 26736)
- `def get_session_bootstrap(request: Request, session_data: dict=Depends(_bootstrap_session, scope='function'), db: Session=Depends(get_db), compact: bool=False, include_history: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 26754)
- `def get_session_clients(after_id: str | None=None, limit: Annotated[int, Query(ge=1, le=500)]=500, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SessionClientsPayload:` (стр. 26776)
- `def get_session_booking_history(before: str, after_id: str | None=None, limit: Annotated[int, Query(ge=1, le=1000)]=1000, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SessionBookingHistoryPayload:` (стр. 26795)
- `def get_staff_booking_history(before: str, after_id: str | None=None, limit: Annotated[int, Query(ge=1, le=1000)]=1000, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> SessionBookingHistoryPayload:` (стр. 26808)
- `def _session_history_page(db: Session, session_data: dict, before: str, after_id: str | None, limit: int) -> SessionBookingHistoryPayload:` (стр. 26819)
- `def get_role_preview(request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> RolePreviewState:` (стр. 26858)
- `def set_role_preview(payload: RolePreviewRequest, request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db), compact: bool=False, include_history: bool=False, defer_history: bool=False, session_version: int=1) -> BootstrapPayload:` (стр. 26873)
- `def check_consent(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ConsentCheckResponse:` (стр. 26933)
- `def record_consent(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> ConsentRecordPayload:` (стр. 26945)
- `def get_active_sessions(session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> list[AuthSessionPayload]:` (стр. 26969)
- `def logout(request: Request, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 26977)
- `def change_password(payload: ChangePasswordRequest, session_data: dict=Depends(_require_session), db: Session=Depends(get_db)) -> GenericMessage:` (стр. 26991)

### backend/app/migrations_extra.py (583 строк)

Классы и функции (23):

- `def _detailing_box() -> str:` (стр. 38)
- `def _quote_literal(value: str) -> str:` (стр. 44)
- `def _slot_active_predicate_sql() -> str:` (стр. 51)
- `def upgrade_slot_unique_index() -> str:` (стр. 64)
- `def upgrade_op_keys() -> str:` (стр. 115)
- `def upgrade_deposit_op_key() -> str:` (стр. 147)
- `def _deposit_month_rows(engine):` (стр. 182)
- `def upgrade_deposit_month_numeric() -> str:` (стр. 194)
- `def upgrade_booking_money_split_snapshot() -> str:` (стр. 275)
- `def upgrade_booking_main_outsource() -> str:` (стр. 307)
- `def upgrade_booking_cancel_reason() -> str:` (стр. 342)
- `def upgrade_deposit_month_wash_snapshot() -> str:` (стр. 368)
- `def upgrade_payment_accounting() -> str:` (стр. 385)
- `def upgrade_additional_worker_index() -> str:` (стр. 422)
- `def upgrade_request_fingerprints() -> str:` (стр. 434)
- `def upgrade_contact_requests() -> str:` (стр. 451)
- `def upgrade_polling_updates() -> str:` (стр. 459)
- `def upgrade_directory_indexes() -> str:` (стр. 467)
- `def upgrade_text_repair() -> str:` (стр. 483)
- `def upgrade_reference_data() -> str:` (стр. 493)
- `def upgrade_payout_basis() -> str:` (стр. 505)
- `def upgrade_client_archive() -> str:` (стр. 525)
- `def upgrade_percent_precision() -> str:` (стр. 538)

### backend/app/models.py (1029 строк)

Классы и функции (41):

- `def utc_now() -> datetime:` (стр. 33)
- `class Client(Base):` (стр. 37)
- `class _StaffRoles(TypeDecorator[list[str]]):` (стр. 88)
- `def _StaffRoles.process_result_value(self, value, dialect) -> list[str]:` (стр. 94)
- `class StaffUser(Base):` (стр. 104)
- `class Service(Base):` (стр. 154)
- `class Box(Base):` (стр. 180)
- `class ScheduleEntry(Base):` (стр. 191)
- `class Outsourcer(Base):` (стр. 202)
- `class Booking(Base):` (стр. 217)
- `class BookingWorker(Base):` (стр. 318)
- `class BookingAdditionalService(Base):` (стр. 338)
- `class BookingMaterial(Base):` (стр. 364)
- `class AdditionalServiceWorker(Base):` (стр. 387)
- `class PollingUpdate(Base):` (стр. 408)
- `class ContactRequest(Base):` (стр. 422)
- `class Notification(Base):` (стр. 460)
- `class StockCategory(Base):` (стр. 479)
- `class StockItem(Base):` (стр. 501)
- `class Expense(Base):` (стр. 524)
- `class StockWriteOff(Base):` (стр. 551)
- `class Penalty(Base):` (стр. 578)
- `class PayrollEntry(Base):` (стр. 605)
- `class TelegramLinkCode(Base):` (стр. 640)
- `class AppSetting(Base):` (стр. 655)
- `def AppSetting.mapping(self) -> dict[str, Any]:` (стр. 663)
- `class UploadedFile(Base):` (стр. 669)
- `class DataConsent(Base):` (стр. 679)
- `class Income(Base):` (стр. 687)
- `class WeeklyArchive(Base):` (стр. 717)
- `class PiggyBankTransaction(Base):` (стр. 735)
- `class DepositTransaction(Base):` (стр. 776)
- `class DepositMonth(Base):` (стр. 801)
- `class OwnerProfitShare(Base):` (стр. 827)
- `class DataCleanupBatch(Base):` (стр. 854)
- `class TrashItem(Base):` (стр. 883)
- `class AuditLog(Base):` (стр. 914)
- `class PiggyDeletion(Base):` (стр. 940)
- `class SchemaMigration(Base):` (стр. 950)
- `class Outbox(Base):` (стр. 967)
- `class PiggyCashCount(Base):` (стр. 1003)

### backend/app/money_formula.py (58 строк)

Классы и функции (2):

- `def formula_signature(*, piggy_pay_type: str | None, piggy_pay_value: int | None, owner_pay_type: str | None, owner_pay_value: int | None, owner_split_enabled: bool | None) -> tuple[str, int, str, int, bool]:` (стр. 12)
- `def formula_tail_error(*, piggy_pay_type: str | None, piggy_pay_value: int | None, owner_pay_type: str | None, owner_pay_value: int | None, owner_split_enabled: bool | None) -> str | None:` (стр. 30)

### backend/app/outbox.py (526 строк)

Классы и функции (12):

- `def _get_stop_event():` (стр. 42)
- `def stop_outbox_worker(*, timeout: float=10.0) -> None:` (стр. 52)
- `def google_op_key(booking_id: str, action: str) -> str:` (стр. 84)
- `def enqueue_google_sync(db, booking_id: str, action: str):` (стр. 88)
- `def _backoff_seconds(attempts: int) -> int:` (стр. 161)
- `def _claim_batch(db, settings, *, limit: int, worker_id: str, tg_ids: tuple[str, ...] | None, tg_backlog: bool, google_ids: tuple[str, ...] | None=None):` (стр. 169)
- `def deliver_google_row(db, settings, row) -> bool:` (стр. 241)
- `def enqueue_tg_message(db, chat_id: str | None, text: str, *, reminder=None, html: bool=False):` (стр. 280)
- `def deliver_tg_row(db, settings, row) -> bool | str:` (стр. 311)
- `def process_outbox_batch(*, limit: int=BATCH_LIMIT, worker_id: str | None=None, deliver: Callable | None=None, tg_ids: tuple[str, ...] | None=None, tg_backlog: bool=False, google_ids: tuple[str, ...] | None=None) -> dict:` (стр. 353)
- `def run_outbox_worker(stop_event=None, *, interval_s: float=30) -> None:` (стр. 472)
- `def start_outbox_worker_if_configured() -> bool:` (стр. 494)

### backend/app/piggy_reporting.py (85 строк)

Классы и функции (7):

- `class DailyAmount:` (стр. 19)
- `def piggy_day(value: str | None) -> date | None:` (стр. 29)
- `def in_piggy_period(value: str | None, start: date | None, end: date | None) -> bool:` (стр. 41)
- `class PiggyPeriod:` (стр. 49)
- `def PiggyPeriod.net(self) -> Decimal:` (стр. 55)
- `def PiggyPeriod.closing(self) -> Decimal:` (стр. 59)
- `def period_balances(ledger: Iterable[PiggyBankTransaction | DailyAmount], groups: Iterable[str], start: date | None, end: date | None) -> dict[str, PiggyPeriod]:` (стр. 63)

### backend/app/piggy_rules.py (72 строк)

Классы и функции (6):

- `class PiggyRule:` (стр. 9)
- `def PiggyRule.from_service(cls, service, group: str):` (стр. 16)
- `def PiggyRule.calculation_base(self, net_price: int, remaining: int) -> int:` (стр. 27)
- `def PiggyRule.amount(self, base: int, available: int) -> int:` (стр. 30)
- `def PiggyRule.label(self, base: int) -> str:` (стр. 41)
- `def additional_shares(service, rule: PiggyRule, price: int, paid: int, *, outsourced: bool) -> tuple[int, int, int]:` (стр. 49)

### backend/app/piggy_weekly.py (93 строк)

Классы и функции (3):

- `def saturday_of(day: date) -> date:` (стр. 20)
- `def _created_at(tx: PiggyBankTransaction | DailyAmount) -> datetime:` (стр. 24)
- `def weekly_balances(transactions: Iterable[PiggyBankTransaction | DailyAmount], visible: list[PiggyBankTransactionPayload], groups: tuple[str, ...], today: date, parse_day: Callable[[str], date | None]) -> dict[str, tuple[float, float]]:` (стр. 29)

### backend/app/piggy_window.py (132 строк)

Классы и функции (7):

- `def live_condition():` (стр. 23)
- `def live_piggy_query():` (стр. 36)
- `def _budget_query(model):` (стр. 40)
- `class PiggyWindow:` (стр. 57)
- `def _daily_amounts(db, query, model):` (стр. 65)
- `def _reconciliation_filters(db: Session):` (стр. 80)
- `def load_window(db: Session, start: date | None, end: date | None, groups: tuple[str, ...]) -> PiggyWindow | None:` (стр. 94)

### backend/app/polling.py (117 строк)

Классы и функции (5):

- `def process_once(bot_id: str, event: dict, handle: Callable[[dict], None]) -> bool:` (стр. 22)
- `def _webhook_bot(settings) -> str | None:` (стр. 70)
- `def _pending(bot_id: str):` (стр. 77)
- `def next_webhook_retry(db, settings) -> datetime | None:` (стр. 81)
- `def retry_webhooks() -> int:` (стр. 95)

### backend/app/record_integrity.py (197 строк)

Классы и функции (9):

- `def lock_money_record(db: Session, model: Any, key: str, *, allow_references: bool=False) -> None:` (стр. 26)
- `def lock_payable_shares(db: Session, owner_id: str) -> list[OwnerProfitShare]:` (стр. 41)
- `def protect_clients(db: Session, ids: Iterable[str], *, lock: bool=True) -> None:` (стр. 75)
- `def _lock_batch(db: Session, model: Any, keys: list[str]) -> None:` (стр. 95)
- `def protect_bookings(db: Session, ids: Iterable[str], *, lock: bool=True) -> None:` (стр. 103)
- `def protect_cleanup(db: Session, rows: dict[str, list[Any]], *, lock: bool) -> None:` (стр. 122)
- `def check_deposit_booking_edit(db: Session, booking: Booking, updates: dict, *, changes_lines: bool) -> None:` (стр. 137)
- `def validate_deposit_restore(db: Session, booking: Booking) -> None:` (стр. 153)
- `def check_posted_split(db: Session, booking: Booking, split: dict[str, Any], outsource: int) -> None:` (стр. 183)

### backend/app/reminder_jobs.py (76 строк)

Классы и функции (3):

- `def locked_state(db: Session, key: str) -> AppSetting:` (стр. 17)
- `def reminder_timing(visit: datetime, now: datetime, hours: int) -> tuple[datetime, datetime]:` (стр. 26)
- `def current_text(db: Session, meta: dict[str, Any], chat: str, now: datetime, original: str) -> str | None:` (стр. 35)

### backend/app/report_queries.py (115 строк)

Классы и функции (8):

- `def id_batches(ids: Iterable[str]) -> Iterator[list[str]]:` (стр. 24)
- `def in_period(query, column, start: date | None, end: date | None):` (стр. 31)
- `def booking_split_options():` (стр. 45)
- `class SplitCatalog:` (стр. 55)
- `def load_split_catalog(db: Session, services: Iterable[Service] | None=None) -> SplitCatalog:` (стр. 60)
- `def split_service(db: Session, service_id: str | None, catalog: SplitCatalog | None):` (стр. 76)
- `class ReportSplits:` (стр. 83)
- `def load_report_splits(db: Session, bookings: Sequence[Booking]) -> ReportSplits:` (стр. 91)

### backend/app/request_identity.py (48 строк)

Классы и функции (3):

- `def request_identity(payload: BaseModel, session: dict) -> tuple[str | None, str | None]:` (стр. 15)
- `def check_replay(record: Any, fingerprint: str | None) -> None:` (стр. 30)
- `def lookup_saved(db: Session, model: Any, payload: BaseModel, session: dict):` (стр. 39)

### backend/app/reset_plan.py (56 строк)

Классы и функции (2):

- `def reset_preview(db: Session) -> OwnerDatabaseResetPreviewPayload:` (стр. 26)
- `def clear_operational_data(db: Session) -> None:` (стр. 45)

### backend/app/routers/__init__.py (1 строк)

### backend/app/routers/cron.py (174 строк)

Роуты (4):

```
  `GET /api/cron/google-sync` -> `run_google_calendar_sync_cron` (декоратор: стр. 35)
  `GET /api/cron/outbox` -> `run_outbox_cron` (декоратор: стр. 61)
  `GET /api/cron/reminders` -> `run_reminders_cron` (декоратор: стр. 87)
  `GET /api/cron/reports` -> `run_reports_cron` (декоратор: стр. 110)
```

Классы и функции (4):

- `def run_google_calendar_sync_cron(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> dict:` (стр. 36)
- `def run_outbox_cron(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> dict:` (стр. 62)
- `def run_reminders_cron(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> OwnerReminderDispatchPayload:` (стр. 88)
- `def run_reports_cron(authorization: str | None=Header(default=None), db: Session=Depends(get_db)) -> dict:` (стр. 111)

### backend/app/routers/debug.py (162 строк)

Роуты (3):

```
  `GET /api/debug/db` -> `debug_db` (декоратор: стр. 25)
  `GET /api/debug/mojibake-scan` -> `debug_mojibake_scan` (декоратор: стр. 109)
  `POST /api/debug/mojibake-repair` -> `debug_mojibake_repair` (декоратор: стр. 119)
```

Классы и функции (4):

- `def debug_db(session_data: dict=Depends(_debug_owner_session), db: Session=Depends(get_db)) -> dict:` (стр. 26)
- `def _mojibake_scan_rows(db: Session) -> list[dict]:` (стр. 59)
- `def debug_mojibake_scan(session_data: dict=Depends(_debug_owner_session), db: Session=Depends(get_db)) -> dict:` (стр. 110)
- `def debug_mojibake_repair(payload: dict | None=None, session_data: dict=Depends(_debug_owner_session), db: Session=Depends(get_db)) -> dict:` (стр. 120)

### backend/app/runtime_migrations.py (336 строк)

Классы и функции (12):

- `def _wait_for_lock(path: Path, deadline: float) -> None:` (стр. 46)
- `def _system_lock(directory: Path, deadline: float) -> Iterator[None]:` (стр. 54)
- `def migration_lock(lock_dir: Path, *, timeout_s: float=900, stale_after_s: float=600) -> Iterator[None]:` (стр. 79)
- `def _schema_lock(engine, directory: Path, timeout: float) -> Iterator[None]:` (стр. 120)
- `def _ensure_versions_table(engine) -> None:` (стр. 139)
- `def get_applied_versions(engine, *, create_if_missing: bool=True) -> set[str]:` (стр. 155)
- `def plan(engine, *, extra_ids: list[str] | None=None) -> dict:` (стр. 175)
- `def _record_version(engine, version: str) -> None:` (стр. 196)
- `def run_startup_migrations(baseline_fn: Callable[[], None], *, engine=None, lock_dir: Path | None=None, lock_timeout_s: float=900, extra_migrations: list[ExtraMigration] | None=None, create_schema: Callable[[], None] | None=None) -> dict:` (стр. 214)
- `def _apply_all_under_lock(eng, baseline_fn: Callable[[], None], extras: list[ExtraMigration]) -> dict:` (стр. 259)
- `def downgrade(version: str) -> None:` (стр. 305)
- `def main(argv: list[str]) -> int:` (стр. 318)

### backend/app/schemas.py (3077 строк)

Классы и функции (282):

- `def normalize_person_name(value: str) -> str:` (стр. 55)
- `def normalize_phone_digits(value: str) -> str:` (стр. 64)
- `def normalize_phone(value: str) -> str:` (стр. 77)
- `def normalize_vehicle_name(value: str) -> str:` (стр. 82)
- `def normalize_plate(value: str, plate_type: str='russian') -> str:` (стр. 98)
- `def _coerce_money_int(value: Any) -> int:` (стр. 161)
- `class ClientVehiclePayload(BaseModel):` (стр. 181)
- `def ClientVehiclePayload.validate_vehicle(self) -> ClientVehiclePayload:` (стр. 188)
- `class ClientProfilePayload(BaseModel):` (стр. 196)
- `class ClientProfileInput(BaseModel):` (стр. 207)
- `def ClientProfileInput.validate_name(cls, value: str) -> str:` (стр. 218)
- `def ClientProfileInput.validate_phone(cls, value: str) -> str:` (стр. 223)
- `def ClientProfileInput.validate_vehicle(self) -> ClientProfileInput:` (стр. 229)
- `class ClientArchiveRequest(BaseModel):` (стр. 235)
- `class ClientSummaryPayload(BaseModel):` (стр. 239)
- `class ClientCreateRequest(BaseModel):` (стр. 265)
- `def ClientCreateRequest.validate_name(cls, value: str) -> str:` (стр. 276)
- `def ClientCreateRequest.validate_phone(cls, value: str) -> str:` (стр. 281)
- `def ClientCreateRequest.validate_vehicle(self) -> ClientCreateRequest:` (стр. 287)
- `class WorkerPayload(BaseModel):` (стр. 295)
- `class PayrollEntryPayload(BaseModel):` (стр. 316)
- `def PayrollEntryPayload._validate_amount(cls, value: Any) -> int:` (стр. 330)
- `class WorkerPayrollBookingPayload(BaseModel):` (стр. 334)
- `class WorkerProfileSummary(BaseModel):` (стр. 349)
- `class WorkerPayrollSummaryPayload(BaseModel):` (стр. 355)
- `class SalaryBookingItem(BaseModel):` (стр. 383)
- `class SalaryPayoutItem(BaseModel):` (стр. 409)
- `class SalaryDetailResponse(BaseModel):` (стр. 417)
- `class PaySalaryRequest(BaseModel):` (стр. 438)
- `class PaySalaryResponse(BaseModel):` (стр. 450)
- `class BookingWorkerPayload(BaseModel):` (стр. 457)
- `class BookingServiceItem(BaseModel):` (стр. 467)
- `class AdditionalServiceWorkerPayload(BaseModel):` (стр. 474)
- `class AdditionalServicePayload(BaseModel):` (стр. 482)
- `class AddAdditionalServiceRequest(BaseModel):` (стр. 497)
- `class UpdateAdditionalServiceRequest(BaseModel):` (стр. 509)
- `class OutsourcerPayload(BaseModel):` (стр. 520)
- `class OutsourcerCreateRequest(BaseModel):` (стр. 528)
- `class OutsourcerUpdateRequest(BaseModel):` (стр. 534)
- `class BookingPayload(BaseModel):` (стр. 555)
- `class WorkerBookingEarnings(BaseModel):` (стр. 595)
- `class WorkerCalendarBookingPayload(BaseModel):` (стр. 605)
- `class BookingAvailabilitySlotPayload(BaseModel):` (стр. 624)
- `class BookingAvailabilityPayload(BaseModel):` (стр. 633)
- `class NotificationPayload(BaseModel):` (стр. 639)
- `class StockCategoryPayload(BaseModel):` (стр. 648)
- `class StockItemPayload(BaseModel):` (стр. 654)
- `class BookingMaterialPayload(BaseModel):` (стр. 664)
- `class ShiftChecklistItemPayload(BaseModel):` (стр. 675)
- `class ShiftChecklistPayload(BaseModel):` (стр. 684)
- `class ShiftChecklistSubmitItem(BaseModel):` (стр. 694)
- `class ShiftChecklistSubmitRequest(BaseModel):` (стр. 699)
- `class AdminShiftInspectionSupplyPayload(BaseModel):` (стр. 705)
- `class AdminShiftInspectionMasterPayload(BaseModel):` (стр. 714)
- `class AdminShiftInspectionPayload(BaseModel):` (стр. 720)
- `class AdminShiftInspectionSubmitSupply(BaseModel):` (стр. 737)
- `class AdminShiftInspectionSubmitMaster(BaseModel):` (стр. 742)
- `class AdminShiftInspectionSubmitRequest(BaseModel):` (стр. 747)
- `class AdminShiftInspectionReviewRequest(BaseModel):` (стр. 755)
- `class OwnerShiftOpeningRequest(BaseModel):` (стр. 760)
- `class ExpensePayload(BaseModel):` (стр. 765)
- `class PenaltyPayload(BaseModel):` (стр. 776)
- `class TelegramLinkCodePayload(BaseModel):` (стр. 788)
- `def normalize_split_order(order: list[str] | None) -> list[str]:` (стр. 797)
- `class ServicePayload(BaseModel):` (стр. 812)
- `def ServicePayload._non_negative_consumption(cls, value: Any) -> Any:` (стр. 839)
- `def ServicePayload._clamp_pay_values_and_order(self) -> Self:` (стр. 848)
- `class SplitPreviewDopWorker(BaseModel):` (стр. 869)
- `class SplitPreviewDop(BaseModel):` (стр. 875)
- `class SplitPreviewRequest(BaseModel):` (стр. 885)
- `class SplitPreviewAsvcPiggy(BaseModel):` (стр. 896)
- `class SplitPreviewStep(BaseModel):` (стр. 902)
- `class SplitPreviewResponse(BaseModel):` (стр. 910)
- `class OwnerWeightItem(BaseModel):` (стр. 927)
- `class OwnerPayoutSettings(BaseModel):` (стр. 932)
- `class DetailingRequestCreateRequest(BaseModel):` (стр. 938)
- `def DetailingRequestCreateRequest.validate_car(cls, value: str | None) -> str | None:` (стр. 947)
- `def DetailingRequestCreateRequest.validate_plate_field(self) -> DetailingRequestCreateRequest:` (стр. 953)
- `class BoxPayload(BaseModel):` (стр. 962)
- `class SchedulePayload(BaseModel):` (стр. 971)
- `class AdminNotificationSettings(BaseModel):` (стр. 979)
- `class AdminProfilePayload(BaseModel):` (стр. 987)
- `class WorkerNotificationSettings(BaseModel):` (стр. 994)
- `class WorkerProfilePayload(BaseModel):` (стр. 1002)
- `class OperatingMode(str, Enum):` (стр. 1013)
- `class OwnerCompanyPayload(BaseModel):` (стр. 1018)
- `class OwnerNotificationSettings(BaseModel):` (стр. 1028)
- `def OwnerNotificationSettings._coerce_hours(self) -> OwnerNotificationSettings:` (стр. 1040)
- `class OwnerIntegrationsPayload(BaseModel):` (стр. 1050)
- `class GoogleCredentialsPayload(BaseModel):` (стр. 1057)
- `class GoogleInvitePayload(BaseModel):` (стр. 1065)
- `class OwnerSecurityPayload(BaseModel):` (стр. 1071)
- `class AuthSessionPayload(BaseModel):` (стр. 1075)
- `class EmployeeSettingPayload(BaseModel):` (стр. 1084)
- `class WorkerCreateRequest(BaseModel):` (стр. 1095)
- `class PayrollEntryCreateRequest(BaseModel):` (стр. 1107)
- `def PayrollEntryCreateRequest.validate_whole_rubles(cls, value: float) -> float:` (стр. 1128)
- `def PayrollEntryCreateRequest.validate_note(cls, value: str) -> str:` (стр. 1137)
- `class PayrollEntryUpdateRequest(BaseModel):` (стр. 1141)
- `def PayrollEntryUpdateRequest.validate_note(cls, value: str) -> str:` (стр. 1147)
- `class SettingsBundlePayload(BaseModel):` (стр. 1151)
- `class SessionPayload(BaseModel):` (стр. 1161)
- `class SessionClientsPayload(BaseModel):` (стр. 1175)
- `class SessionBookingHistoryPayload(BaseModel):` (стр. 1182)
- `class IncomePayload(BaseModel):` (стр. 1188)
- `class BootstrapPayload(BaseModel):` (стр. 1199)
- `class ClientRegisterRequest(BaseModel):` (стр. 1223)
- `def ClientRegisterRequest.lift_profile(cls, raw: Any) -> Any:` (стр. 1235)
- `def ClientRegisterRequest.validate_name(cls, value: str) -> str:` (стр. 1244)
- `def ClientRegisterRequest.validate_phone(cls, value: str) -> str:` (стр. 1251)
- `def ClientRegisterRequest.validate_vehicle(self) -> ClientRegisterRequest:` (стр. 1257)
- `class ConsentRecordPayload(BaseModel):` (стр. 1263)
- `class ConsentCheckResponse(BaseModel):` (стр. 1268)
- `class StaffLinkRequest(BaseModel):` (стр. 1272)
- `class SwitchRoleRequest(BaseModel):` (стр. 1277)
- `class RolePreviewActor(BaseModel):` (стр. 1281)
- `class RolePreviewOption(BaseModel):` (стр. 1290)
- `class RolePreviewState(BaseModel):` (стр. 1297)
- `class RolePreviewRequest(BaseModel):` (стр. 1314)
- `def _normalize_booking_date(value: str) -> str:` (стр. 1321)
- `def _normalize_booking_time(value: str) -> str:` (стр. 1340)
- `class BookingCreateRequest(BaseModel):` (стр. 1354)
- `def BookingCreateRequest.validate_date(cls, value: str) -> str:` (стр. 1388)
- `def BookingCreateRequest.validate_time(cls, value: str) -> str:` (стр. 1393)
- `def BookingCreateRequest.validate_client_name(cls, value: str) -> str:` (стр. 1398)
- `def BookingCreateRequest.validate_client_phone(cls, value: str) -> str:` (стр. 1405)
- `def BookingCreateRequest.validate_vehicle(self) -> BookingCreateRequest:` (стр. 1411)
- `class AddBookingServiceRequest(BaseModel):` (стр. 1419)
- `class BookingUpdateRequest(BaseModel):` (стр. 1426)
- `def BookingUpdateRequest.validate_cancel_reason(cls, value: str | None) -> str | None:` (стр. 1456)
- `def BookingUpdateRequest.validate_date(cls, value: str | None) -> str | None:` (стр. 1466)
- `def BookingUpdateRequest.validate_time(cls, value: str | None) -> str | None:` (стр. 1473)
- `def BookingUpdateRequest.validate_client_name(cls, value: str | None) -> str | None:` (стр. 1480)
- `def BookingUpdateRequest.validate_client_phone(cls, value: str | None) -> str | None:` (стр. 1487)
- `def BookingUpdateRequest.validate_vehicle(self) -> BookingUpdateRequest:` (стр. 1493)
- `class ClientCardUpdateRequest(BaseModel):` (стр. 1506)
- `def ClientCardUpdateRequest.validate_name(cls, value: str | None) -> str | None:` (стр. 1524)
- `def ClientCardUpdateRequest.validate_phone(cls, value: str | None) -> str | None:` (стр. 1531)
- `def ClientCardUpdateRequest.validate_vehicle(self) -> ClientCardUpdateRequest:` (стр. 1537)
- `class NotificationCreateRequest(BaseModel):` (стр. 1550)
- `class ReadAllNotificationsRequest(BaseModel):` (стр. 1557)
- `class WorkerBroadcastRequest(BaseModel):` (стр. 1561)
- `class WorkerBroadcastResponse(BaseModel):` (стр. 1568)
- `class StockItemCreateRequest(BaseModel):` (стр. 1575)
- `class StockItemUpdateRequest(BaseModel):` (стр. 1585)
- `class StockCategoryCreateRequest(BaseModel):` (стр. 1594)
- `class StockCategoryUpdateRequest(BaseModel):` (стр. 1599)
- `class StockWriteOffRequest(BaseModel):` (стр. 1604)
- `class StockWriteOffPayload(BaseModel):` (стр. 1608)
- `class IncomeCreateRequest(BaseModel):` (стр. 1626)
- `def IncomeCreateRequest.validate_source(cls, value: str) -> str:` (стр. 1637)
- `def IncomeCreateRequest.validate_date(cls, value: str) -> str:` (стр. 1645)
- `class ExpenseCreateRequest(BaseModel):` (стр. 1650)
- `def ExpenseCreateRequest.validate_date(cls, value: str) -> str:` (стр. 1664)
- `class PenaltyCreateRequest(BaseModel):` (стр. 1669)
- `class OwnerReminderDispatchRequest(BaseModel):` (стр. 1675)
- `class DeliveryStatus(BaseModel):` (стр. 1680)
- `class OwnerReminderDispatchPayload(BaseModel):` (стр. 1698)
- `class StaffLoginRequest(BaseModel):` (стр. 1708)
- `class ChangePasswordRequest(BaseModel):` (стр. 1713)
- `class OwnerDatabaseResetPreviewPayload(BaseModel):` (стр. 1718)
- `class OwnerDatabaseResetStartRequest(BaseModel):` (стр. 1734)
- `class OwnerDatabaseResetApproveRequest(BaseModel):` (стр. 1738)
- `class OwnerDatabaseResetExecuteRequest(BaseModel):` (стр. 1744)
- `class OwnerDatabaseResetStartPayload(BaseModel):` (стр. 1748)
- `class OwnerDatabaseResetApprovePayload(BaseModel):` (стр. 1757)
- `class OwnerDatabaseResetExecutePayload(BaseModel):` (стр. 1765)
- `class ContentAboutPayload(BaseModel):` (стр. 1770)
- `class ContentServicePayload(BaseModel):` (стр. 1776)
- `class ContentWorksPayload(BaseModel):` (стр. 1787)
- `class ContentStatsPayload(BaseModel):` (стр. 1793)
- `class ContentTitlePayload(BaseModel):` (стр. 1798)
- `def ContentTitlePayload.to_full_title(self) -> str:` (стр. 1803)
- `class ContentHeroPayload(BaseModel):` (стр. 1807)
- `class ContentPayload(BaseModel):` (стр. 1823)
- `class ContactPayload(BaseModel):` (стр. 1830)
- `class ContactReceipt(BaseModel):` (стр. 1839)
- `class ContactItem(BaseModel):` (стр. 1847)
- `class ContactPage(BaseModel):` (стр. 1858)
- `class ResetPasswordRequest(BaseModel):` (стр. 1863)
- `class GenericMessage(BaseModel):` (стр. 1867)
- `class TelegramDeliveryResult(BaseModel):` (стр. 1871)
- `class TelegramBroadcastPayload(BaseModel):` (стр. 1877)
- `class OwnerExportDeliveryPayload(BaseModel):` (стр. 1883)
- `class ShiftAttendancePayload(BaseModel):` (стр. 1890)
- `class ExpenseUpdateRequest(BaseModel):` (стр. 1901)
- `def ExpenseUpdateRequest.validate_title(cls, value: str | None) -> str | None:` (стр. 1911)
- `def ExpenseUpdateRequest.validate_date(cls, value: str | None) -> str | None:` (стр. 1921)
- `def ExpenseUpdateRequest.require_at_least_one_field(self) -> ExpenseUpdateRequest:` (стр. 1928)
- `class IncomeUpdateRequest(BaseModel):` (стр. 1934)
- `def IncomeUpdateRequest.validate_source(cls, value: str | None) -> str | None:` (стр. 1943)
- `def IncomeUpdateRequest.validate_date(cls, value: str | None) -> str | None:` (стр. 1953)
- `def IncomeUpdateRequest.require_at_least_one_field(self) -> IncomeUpdateRequest:` (стр. 1960)
- `class PiggyBankTransactionPayload(BaseModel):` (стр. 1968)
- `class _PiggyOperationRequest(BaseModel):` (стр. 2010)
- `def _PiggyOperationRequest.normalize_request_key(cls, value: str | None) -> str | None:` (стр. 2016)
- `class PiggyBankWithdrawRequest(_PiggyOperationRequest):` (стр. 2020)
- `def PiggyBankWithdrawRequest.validate_date(cls, value: str) -> str:` (стр. 2046)
- `def PiggyBankWithdrawRequest.validate_spent_by_name(cls, value: str | None) -> str | None:` (стр. 2052)
- `class PiggyBankAdjustRequest(_PiggyOperationRequest):` (стр. 2059)
- `def PiggyBankAdjustRequest.validate_date(cls, value: str) -> str:` (стр. 2067)
- `class PiggyBankDepositRequest(_PiggyOperationRequest):` (стр. 2074)
- `def PiggyBankDepositRequest.validate_date(cls, value: str) -> str:` (стр. 2089)
- `class PiggyBankRepayRequest(_PiggyOperationRequest):` (стр. 2096)
- `def PiggyBankRepayRequest.validate_date(cls, value: str) -> str:` (стр. 2111)
- `class PiggyBankWashBreakdown(BaseModel):` (стр. 2118)
- `class PiggyBankDetailingBreakdown(BaseModel):` (стр. 2135)
- `class PiggyBankOwnPurchase(BaseModel):` (стр. 2150)
- `class PiggyBankSpenderDebt(BaseModel):` (стр. 2158)
- `class PiggyNotCountedItem(BaseModel):` (стр. 2166)
- `class PiggyPeriodSummary(BaseModel):` (стр. 2188)
- `class PiggyBankResponse(BaseModel):` (стр. 2197)
- `class WeeklyArchivePayload(BaseModel):` (стр. 2247)
- `class WalletResponse(BaseModel):` (стр. 2261)
- `class OwnerProfitShareItem(BaseModel):` (стр. 2279)
- `class OwnerProfitShareSummary(BaseModel):` (стр. 2298)
- `class OwnerMasterRoleRequest(BaseModel):` (стр. 2309)
- `class OwnerSalaryDetailResponse(BaseModel):` (стр. 2313)
- `class PayOwnerSalaryRequest(BaseModel):` (стр. 2320)
- `class PayOwnerSalaryResponse(BaseModel):` (стр. 2333)
- `class OverrideEarnedRequest(BaseModel):` (стр. 2340)
- `class BookingHistoryItem(BaseModel):` (стр. 2344)
- `class BookingTotalsWorkerItem(BaseModel):` (стр. 2363)
- `class BookingTotalsOwnerItem(BaseModel):` (стр. 2382)
- `class BookingTotalsPiggyItem(BaseModel):` (стр. 2389)
- `class BookingHistoryTotals(BaseModel):` (стр. 2395)
- `class BookingMoneySplitWorkerItem(BaseModel):` (стр. 2401)
- `class BookingMoneySplitOwnerItem(BaseModel):` (стр. 2412)
- `class BookingPiggyTxItem(BaseModel):` (стр. 2420)
- `class BookingAdditionalServiceItem(BaseModel):` (стр. 2429)
- `class BookingAsvcPiggyItem(BaseModel):` (стр. 2438)
- `class BookingAsvcWorkerItem(BaseModel):` (стр. 2444)
- `class BookingMoneySplitDetail(BaseModel):` (стр. 2455)
- `class BookingWorkerEarnedUpdate(BaseModel):` (стр. 2508)
- `class BookingMoneySplitOwnerUpdate(BaseModel):` (стр. 2513)
- `class BookingMoneySplitUpdateRequest(BaseModel):` (стр. 2518)
- `class ArchiveBookingWorkerItem(BaseModel):` (стр. 2528)
- `class ArchiveAdditionalServiceItem(BaseModel):` (стр. 2538)
- `class ArchiveBookingItem(BaseModel):` (стр. 2546)
- `class ArchivePayrollItem(BaseModel):` (стр. 2573)
- `class ArchiveOwnerItem(BaseModel):` (стр. 2592)
- `class ArchiveSummary(BaseModel):` (стр. 2600)
- `class ArchiveResponse(BaseModel):` (стр. 2616)
- `class MoneyFlowDistributionWorkerItem(BaseModel):` (стр. 2633)
- `class MoneyFlowDistributionOwnerItem(BaseModel):` (стр. 2639)
- `class MoneyFlowDistribution(BaseModel):` (стр. 2646)
- `class MoneyFlowEntry(BaseModel):` (стр. 2657)
- `class MoneyFlowSummary(BaseModel):` (стр. 2679)
- `class MoneyFlowPersonItem(BaseModel):` (стр. 2703)
- `class MoneyFlowResponse(BaseModel):` (стр. 2712)
- `class DepositSubscriptionUpdateRequest(BaseModel):` (стр. 2725)
- `def DepositSubscriptionUpdateRequest.validate_start_month(cls, value: str) -> str:` (стр. 2739)
- `def DepositSubscriptionUpdateRequest.validate_plan(cls, value: str) -> str:` (стр. 2747)
- `class DepositAmountRequest(BaseModel):` (стр. 2754)
- `def DepositAmountRequest.validate_date(cls, value: str) -> str:` (стр. 2762)
- `class DepositTopUpRequest(DepositAmountRequest):` (стр. 2771)
- `class DepositAdjustRequest(DepositAmountRequest):` (стр. 2775)
- `class DepositWashRequest(BaseModel):` (стр. 2779)
- `def DepositWashRequest.normalize_wash_time(cls, value: str) -> str:` (стр. 2798)
- `def DepositWashRequest.normalize_wash_date(cls, value: str) -> str:` (стр. 2803)
- `def DepositWashRequest.validate_vehicle(self) -> DepositWashRequest:` (стр. 2807)
- `class DepositSettleRequest(BaseModel):` (стр. 2817)
- `def DepositSettleRequest.validate_month(cls, value: str) -> str:` (стр. 2826)
- `class DepositTransactionPayload(BaseModel):` (стр. 2833)
- `class DepositMonthPayload(BaseModel):` (стр. 2848)
- `class DepositStats(BaseModel):` (стр. 2859)
- `class DepositMonthBreakdown(BaseModel):` (стр. 2869)
- `class DepositOverview(BaseModel):` (стр. 2883)
- `class DepositSummaryItem(BaseModel):` (стр. 2912)
- `class DataCleanupRequest(BaseModel):` (стр. 2954)
- `def DataCleanupRequest.validate_entities(cls, value: list[str]) -> list[str]:` (стр. 2964)
- `class DataCleanupPreviewItem(BaseModel):` (стр. 2974)
- `class DataCleanupPreviewPayload(BaseModel):` (стр. 2981)
- `class DataCleanupExecutePayload(BaseModel):` (стр. 2992)
- `class DataCleanupBatchPayload(BaseModel):` (стр. 3004)
- `class TrashItemPayload(BaseModel):` (стр. 3023)
- `class TrashListPayload(BaseModel):` (стр. 3036)
- `class TrashRestoreRequest(BaseModel):` (стр. 3041)
- `class TrashPurgeRequest(BaseModel):` (стр. 3046)
- `class AuditLogPayload(BaseModel):` (стр. 3052)
- `class AuditLogListPayload(BaseModel):` (стр. 3066)
- `class PiggyCashCountRequest(BaseModel):` (стр. 3071)

### backend/app/security.py (122 строк)

Классы и функции (6):

- `def hash_password(password: str) -> str:` (стр. 16)
- `def verify_password(password: str, password_hash: str) -> bool:` (стр. 22)
- `def secure_equals(left: str | None, right: str | None) -> bool:` (стр. 32)
- `def hash_one_time_code(code: str, secret: str) -> str:` (стр. 44)
- `def verify_one_time_code(code: str, expected_hash: str, secret: str) -> bool:` (стр. 48)
- `def validate_telegram_init_data(init_data: str, bot_token: str | None, *, skip_validation: bool=False, max_age_seconds: int=TELEGRAM_INIT_DATA_MAX_AGE_SECONDS, future_skew_seconds: int=TELEGRAM_INIT_DATA_FUTURE_SKEW_SECONDS) -> dict[str, Any]:` (стр. 53)

### backend/app/seed.py (197 строк)

Классы и функции (1):

- `def seed_database(db: Session, *, include_demo_staff: bool=True, is_production: bool=False) -> None:` (стр. 18)

### backend/app/session_queries.py (57 строк)

Классы и функции (4):

- `def client_directory():` (стр. 14)
- `def client_count(db: Session) -> int:` (стр. 22)
- `def directory_page(db: Session, after_id: str | None, limit: int):` (стр. 26)
- `def dashboard_budget(query, model, today: date):` (стр. 40)

### backend/app/telegram_linking.py (190 строк)

Классы и функции (12):

- `def _now() -> datetime:` (стр. 17)
- `def _as_utc(value: datetime) -> datetime:` (стр. 21)
- `def _load_attempt_state(db: Session) -> dict:` (стр. 33)
- `def _save_attempt_state(db: Session, state: dict) -> None:` (стр. 38)
- `def _prune_attempt_state(state: dict, window_start: float) -> dict:` (стр. 47)
- `def _burn_outstanding_codes(db: Session) -> None:` (стр. 67)
- `def _check_link_code_rate_limit(db: Session, chat_id: str) -> None:` (стр. 77)
- `def _register_failed_attempt(db: Session, chat_id: str) -> None:` (стр. 92)
- `def create_link_code(db: Session, staff_id: str, lifetime_minutes: int=10) -> TelegramLinkCode:` (стр. 106)
- `def ensure_staff_chat_id_available(db: Session, chat_id: str | int, *, exclude_staff_id: str | None=None) -> str:` (стр. 126)
- `def _notify_previous_holder(staff: StaffUser, previous_chat_id: str) -> None:` (стр. 152)
- `def confirm_link_code(db: Session, code: str, chat_id: int) -> StaffUser | None:` (стр. 173)

### backend/app/vercel_jobs.py (176 строк)

Классы и функции (6):

- `def enabled() -> bool:` (стр. 36)
- `def publish(at: int, until: int) -> None:` (стр. 44)
- `def _record_publish_error() -> None:` (стр. 63)
- `def wake_after_write() -> None:` (стр. 74)
- `def next_wakeup(db, now: datetime, *, google: bool, telegram: bool, next_google: datetime | None=None) -> int | None:` (стр. 86)
- `def handle_wakeup(payload: dict[str, int]) -> None:` (стр. 128)

### backend/bot.py (814 строк)

Классы и функции (45):

- `class BotRuntime:` (стр. 35)
- `def _build_runtime(*, require_webapp: bool=True) -> BotRuntime:` (стр. 47)
- `def telegram_webhook_secret() -> str:` (стр. 61)
- `def telegram_webhook_url() -> str:` (стр. 69)
- `def _parse_retry_after(details: str) -> int | None:` (стр. 76)
- `class TelegramAPIError(RuntimeError):` (стр. 90)
- `def TelegramAPIError.__init__(self, message: str, *, retry_after: int | None, permanent: bool):` (стр. 91)
- `def _telegram_call(runtime: BotRuntime, method: str, payload: dict[str, Any] | None=None, *, max_attempts: int=3, timeout: int=15) -> dict[str, Any] | list[dict[str, Any]] | bool:` (стр. 97)
- `def _telegram_multipart_call(runtime: BotRuntime, method: str, fields: dict[str, Any], files: dict[str, tuple[str, str, bytes]]) -> dict[str, Any]:` (стр. 137)
- `def _welcome_reply_markup(webapp_url: str) -> dict[str, Any]:` (стр. 180)
- `def _help_reply_markup(runtime: BotRuntime) -> dict[str, Any]:` (стр. 203)
- `def _send_help_message(runtime: BotRuntime, chat_id: int) -> None:` (стр. 215)
- `def _configure_bot_metadata(runtime: BotRuntime) -> str | None:` (стр. 225)
- `def disable_telegram_webhook(*, drop_pending_updates: bool=False) -> str | None:` (стр. 255)
- `def sync_telegram_webhook(*, drop_pending_updates: bool=False) -> str | None:` (стр. 262)
- `def _send_text_message(runtime: BotRuntime, chat_id: int, text: str, *, reply_markup: dict[str, Any] | None=None, parse_mode: str | None=None) -> None:` (стр. 293)
- `def _send_start_message(runtime: BotRuntime, chat_id: int) -> None:` (стр. 324)
- `def _send_about_message(runtime: BotRuntime, chat_id: int) -> None:` (стр. 360)
- `def _send_works_message(runtime: BotRuntime, chat_id: int) -> None:` (стр. 373)
- `def send_telegram_message(chat_id: str | int, text: str, *, parse_mode: str | None=None) -> None:` (стр. 395)
- `def send_outbox_message(chat_id: str, text: str, *, parse_mode: str | None=None) -> None:` (стр. 402)
- `def send_telegram_document(chat_id: str | int, *, file_name: str, content: bytes, caption: str | None=None, mime_type: str='application/octet-stream') -> None:` (стр. 412)
- `def send_telegram_photo(chat_id: str | int, *, file_name: str, content: bytes, caption: str | None=None, parse_mode: str | None=None, mime_type: str='image/jpeg', reply_markup: dict[str, Any] | None=None) -> None:` (стр. 432)
- `def _setting_dict(db, key: str, default: dict[str, Any]) -> dict[str, Any]:` (стр. 458)
- `def _setting_list(db, key: str) -> list[dict[str, Any]]:` (стр. 465)
- `def _upsert_setting(db, key: str, value: Any) -> None:` (стр. 472)
- `def _serialize_now() -> str:` (стр. 481)
- `def _owner_by_chat_id(db, chat_id: int) -> StaffUser | None:` (стр. 485)
- `def _apply_shift_review_from_bot(chat_id: int, inspection_id: str, action: str, issue_note: str='') -> str:` (стр. 497)
- `def _remember_pending_issue(chat_id: int, inspection_id: str) -> None:` (стр. 537)
- `def _pop_pending_issue(chat_id: int) -> str | None:` (стр. 548)
- `def _extract_contact_phone(update: dict[str, Any], chat_id: int) -> str | None:` (стр. 560)
- `def _store_client_phone_verification(chat_id: int, phone_digits: str) -> None:` (стр. 578)
- `def _extract_chat_id(update: dict[str, Any]) -> int | None:` (стр. 588)
- `def _extract_text(update: dict[str, Any]) -> str:` (стр. 601)
- `def _extract_callback(update: dict[str, Any]) -> tuple[str, str] | None:` (стр. 607)
- `def _answer_callback_query(runtime: BotRuntime, callback_id: str, text: str) -> None:` (стр. 616)
- `def _handle_link_command(chat_id: int, text: str) -> str:` (стр. 620)
- `def _handle_plain_code(chat_id: int, text: str) -> str:` (стр. 641)
- `def _process_telegram_update(runtime: BotRuntime, update: dict[str, Any]) -> None:` (стр. 661)
- `def process_telegram_update(update: dict[str, Any]) -> None:` (стр. 709)
- `def _notify_polling_watchdog() -> None:` (стр. 714)
- `def run_polling(stop_event=None) -> None:` (стр. 732)
- `def _run_as_script() -> None:` (стр. 786)
- `def _run_as_script.parent_closed():` (стр. 803)

### backend/migrations/_common.py (75 строк)

Классы и функции (5):

- `def _quote_ident(name: str) -> str:` (стр. 16)
- `def columns_of(table_name: str) -> set[str]:` (стр. 23)
- `def table_exists(table_name: str) -> bool:` (стр. 27)
- `def ensure_column(table_name: str, column_name: str, column_type_sqlite: str, column_type_postgres: str | None=None, *, not_null_default_sql: str | None=None) -> bool:` (стр. 31)
- `def drop_column_if_exists(table_name: str, column_name: str) -> None:` (стр. 65)

### backend/migrations/add_materials_written_off.py (35 строк)

Классы и функции (2):

- `def upgrade():` (стр. 17)
- `def downgrade():` (стр. 27)

### backend/migrations/add_pay_type_to_workers.py (55 строк)

Классы и функции (2):

- `def upgrade():` (стр. 19)
- `def downgrade():` (стр. 45)

### backend/migrations/add_performance_indexes.py (98 строк)

Классы и функции (2):

- `def upgrade() -> list[str]:` (стр. 45)
- `def check_models_in_sync() -> list[str]:` (стр. 67)

### backend/migrations/add_plate_type.py (37 строк)

Классы и функции (2):

- `def upgrade():` (стр. 17)
- `def downgrade():` (стр. 28)

### backend/migrations/add_referral_source.py (24 строк)

Классы и функции (2):

- `def add_referral_source_column(db_path: Path) -> None:` (стр. 11)
- `def main() -> None:` (стр. 18)

### backend/migrations/add_service_times.py (32 строк)

Классы и функции (2):

- `def upgrade():` (стр. 17)
- `def downgrade():` (стр. 23)

### backend/migrations/add_stock_write_offs.py (43 строк)

Классы и функции (2):

- `def upgrade():` (стр. 17)
- `def downgrade():` (стр. 33)

### backend/migrations/add_write_off_booking_fields.py (34 строк)

Классы и функции (2):

- `def upgrade():` (стр. 17)
- `def downgrade():` (стр. 24)

### backend/migrations/change_int_to_float.py (43 строк)

Классы и функции (2):

- `def upgrade():` (стр. 19)
- `def downgrade():` (стр. 26)

### backend/migrations/finance_consistency.py (117 строк)

Классы и функции (4):

- `def _default_engine() -> Engine:` (стр. 15)
- `def _sqlite_path(engine: Engine | None=None) -> Path | None:` (стр. 35)
- `def preflight(engine: Engine | None=None) -> list[str]:` (стр. 43)
- `def upgrade(*, dry_run: bool=True, engine: Engine | None=None) -> list[str]:` (стр. 58)

### backend/migrations/legacy_sqlite.py (29 строк)

Классы и функции (2):

- `def selected_database() -> Path:` (стр. 11)
- `def migration_database(path: Path) -> Iterator[sqlite3.Connection]:` (стр. 19)

### backend/migrations/migrate_additional_services.py (89 строк)

Классы и функции (4):

- `def _snapshot(path: Path) -> None:` (стр. 15)
- `def _parse_service(item: dict) -> tuple[str, str, int, int]:` (стр. 26)
- `def migrate_additional_services(db_path: Path) -> None:` (стр. 41)
- `def main() -> None:` (стр. 84)

### backend/migrations/payroll_entry_dates.py (222 строк)

Классы и функции (12):

- `def _default_engine() -> Engine:` (стр. 40)
- `def _models():` (стр. 49)
- `def _local_tz():` (стр. 57)
- `def _as_utc(value: datetime) -> datetime:` (стр. 61)
- `def _parse_entry_date(value: str) -> date | None:` (стр. 67)
- `def _fmt(value: date) -> str:` (стр. 74)
- `def _is_month_end(value: date) -> bool:` (стр. 78)
- `def _week_like(value: date) -> bool:` (стр. 82)
- `def _conduction_day(created_at: datetime | None) -> date | None:` (стр. 87)
- `def _rewrite_candidate(entry_date: date, conduction: date) -> bool:` (стр. 93)
- `def plan(engine: Engine) -> tuple[list[str], list[tuple[str, str]], list[tuple[str, str, str]]]:` (стр. 106)
- `def upgrade(*, dry_run: bool=True, engine: Engine | None=None) -> list[str]:` (стр. 182)

### backend/migrations/sync_client_schema.py (33 строк)

Классы и функции (2):

- `def sync_client_schema(db_path: Path) -> None:` (стр. 19)
- `def main() -> None:` (стр. 27)

### backend/money_review.py (192 строк)

Классы и функции (2):

- `def review(db: Session) -> str:` (стр. 34)
- `def review.flag(kind, key, detail):` (стр. 47)

### backend/piggy_review.py (105 строк)

Классы и функции (1):

- `def review(db: Session):` (стр. 26)

### backend/run.py (9 строк)

### backend/tests/__init__.py (5 строк)

### backend/tests/conftest.py (17 строк)

Классы и функции (2):

- `def isolated_data_dir() -> Path:` (стр. 10)
- `def isolate_test():` (стр. 15)

### backend/tests/integrity_fixtures.py (179 строк)

Классы и функции (11):

- `def clear_modules():` (стр. 20)
- `def _setup_crm(main, models, sessions):` (стр. 26)
- `def _template(isolated_data_dir, *, postgres=False):` (стр. 36)
- `def sqlite_template_fixture(isolated_data_dir):` (стр. 90)
- `def template_fixture(isolated_data_dir, request):` (стр. 98)
- `def _fresh_database(template):` (стр. 103)
- `def crm_fixture(template, monkeypatch):` (стр. 129)
- `def concurrent(action, *args):` (стр. 146)
- `def concurrent.submit(arg):` (стр. 149)
- `def post(crm, url, data):` (стр. 167)
- `def make_material_booking(crm, count=1):` (стр. 173)

### backend/tests/isolation.py (140 строк)

Классы и функции (8):

- `def restrict_test_databases(dialect, conn_rec, cargs, cparams):` (стр. 53)
- `def _release_case_models() -> None:` (стр. 74)
- `def reset_app_modules() -> None:` (стр. 98)
- `def branch_now() -> datetime:` (стр. 105)
- `def isolated_test_environment():` (стр. 111)
- `def isolated_test_environment.offline_telegram(url, *args, **kwargs):` (стр. 115)
- `def isolated_test_environment.local_connect(sock, address):` (стр. 122)
- `def new_database_path(case: TestCase) -> Path:` (стр. 137)

### backend/tests/test_additional_service_validation.py (259 строк)

Классы и функции (11):

- `def build_init_data(telegram_id: str) -> str:` (стр. 21)
- `class AdditionalServiceValidationTest(unittest.TestCase):` (стр. 25)
- `def AdditionalServiceValidationTest.setUp(self) -> None:` (стр. 30)
- `def AdditionalServiceValidationTest.tearDown(self) -> None:` (стр. 53)
- `def AdditionalServiceValidationTest._set_owner_telegram_id(self) -> None:` (стр. 66)
- `def AdditionalServiceValidationTest._auth_headers(token: str) -> dict[str, str]:` (стр. 79)
- `def AdditionalServiceValidationTest._today() -> str:` (стр. 83)
- `def AdditionalServiceValidationTest._create_client(self) -> tuple[str, str]:` (стр. 91)
- `def AdditionalServiceValidationTest.test_add_additional_service_without_workers_and_not_outsource_fails(self) -> None:` (стр. 110)
- `def AdditionalServiceValidationTest.test_add_additional_service_with_outsource_and_empty_workers_succeeds(self) -> None:` (стр. 155)
- `def AdditionalServiceValidationTest.test_update_additional_service_removing_workers_without_outsource_fails(self) -> None:` (стр. 201)

### backend/tests/test_archive.py (389 строк)

Классы и функции (22):

- `def build_init_data(telegram_id: str) -> str:` (стр. 27)
- `class ArchiveEndpointTests(unittest.TestCase):` (стр. 34)
- `def ArchiveEndpointTests.setUp(self) -> None:` (стр. 39)
- `def ArchiveEndpointTests.tearDown(self) -> None:` (стр. 60)
- `def ArchiveEndpointTests.shutdown_app(self) -> None:` (стр. 66)
- `def ArchiveEndpointTests.restart_app(self) -> None:` (стр. 75)
- `def ArchiveEndpointTests._set_staff_telegram_ids(self) -> None:` (стр. 84)
- `def ArchiveEndpointTests.auth_headers(token: str) -> dict[str, str]:` (стр. 101)
- `def ArchiveEndpointTests.next_active_date() -> str:` (стр. 105)
- `def ArchiveEndpointTests.create_booking(self, *, status: str='scheduled') -> dict:` (стр. 113)
- `def ArchiveEndpointTests.get_archive(self, *, token: str | None=None, **params) -> dict:` (стр. 148)
- `def ArchiveEndpointTests.test_archive_returns_booking_with_split_amounts(self) -> None:` (стр. 157)
- `def ArchiveEndpointTests.test_archive_period_filter(self) -> None:` (стр. 181)
- `def ArchiveEndpointTests.test_archive_contains_incomes_expenses_and_piggy(self) -> None:` (стр. 203)
- `def ArchiveEndpointTests.test_archive_payroll_and_owners_sections(self) -> None:` (стр. 239)
- `def ArchiveEndpointTests.test_archive_booking_detail_matches_money_split(self) -> None:` (стр. 260)
- `def ArchiveEndpointTests.test_archive_booking_has_client_id(self) -> None:` (стр. 280)
- `def ArchiveEndpointTests.test_wallet_accepts_period_dates(self) -> None:` (стр. 287)
- `def ArchiveEndpointTests.test_owners_salary_detail_with_dates(self) -> None:` (стр. 316)
- `def ArchiveEndpointTests.test_archive_requires_owner_role(self) -> None:` (стр. 335)
- `def ArchiveEndpointTests.test_archive_rejects_invalid_date(self) -> None:` (стр. 348)
- `def ArchiveEndpointTests.test_worker_salary_detail_accepts_both_date_formats(self) -> None:` (стр. 355)

### backend/tests/test_archive_split_zp_sync.py (425 строк)

Классы и функции (13):

- `def build_init_data(telegram_id: str) -> str:` (стр. 26)
- `class ArchiveSplitPayrollSyncTests(unittest.TestCase):` (стр. 30)
- `def ArchiveSplitPayrollSyncTests.setUp(self) -> None:` (стр. 35)
- `def ArchiveSplitPayrollSyncTests.tearDown(self) -> None:` (стр. 56)
- `def ArchiveSplitPayrollSyncTests.restart_app(self) -> None:` (стр. 69)
- `def ArchiveSplitPayrollSyncTests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def ArchiveSplitPayrollSyncTests.auth_headers(token: str) -> dict[str, str]:` (стр. 95)
- `def ArchiveSplitPayrollSyncTests.next_active_date() -> str:` (стр. 99)
- `def ArchiveSplitPayrollSyncTests._worker_id(self) -> str:` (стр. 108)
- `def ArchiveSplitPayrollSyncTests.create_completed_booking(self) -> dict:` (стр. 116)
- `def ArchiveSplitPayrollSyncTests.test_override_in_archive_updates_payroll_pages(self) -> None:` (стр. 149)
- `def ArchiveSplitPayrollSyncTests.test_owner_master_override_reflected_on_payroll_page(self) -> None:` (стр. 236)
- `def ArchiveSplitPayrollSyncTests.test_archive_payroll_tab_includes_owner_master(self) -> None:` (стр. 333)

### backend/tests/test_attendance_endpoints.py (284 строк)

Классы и функции (15):

- `class AttendanceEndpointTests(unittest.TestCase):` (стр. 25)
- `def AttendanceEndpointTests.setUp(self) -> None:` (стр. 28)
- `def AttendanceEndpointTests.tearDown(self) -> None:` (стр. 54)
- `def AttendanceEndpointTests._link_staff(self, login: str, telegram_id: str) -> None:` (стр. 71)
- `def AttendanceEndpointTests._telegram_init_data(telegram_id: str) -> str:` (стр. 85)
- `def AttendanceEndpointTests._get_worker_id(self, login: str) -> str:` (стр. 90)
- `def AttendanceEndpointTests._auth_headers(init_data: str) -> dict[str, str]:` (стр. 106)
- `def AttendanceEndpointTests.test_get_all_workers_attendance_with_invalid_period_returns_422(self) -> None:` (стр. 113)
- `def AttendanceEndpointTests.test_worker_requesting_another_workers_attendance_via_owner_endpoint_returns_403(self) -> None:` (стр. 125)
- `def AttendanceEndpointTests.test_owner_can_open_shift_for_masters_immediately_approved(self) -> None:` (стр. 146)
- `def AttendanceEndpointTests.test_new_worker_gets_default_shift_pay_1000(self) -> None:` (стр. 218)
- `def AttendanceEndpointTests.test_worker_reads_own_shift_attendance(self) -> None:` (стр. 239)
- `def AttendanceEndpointTests.test_non_worker_rejected_from_own_shift_attendance(self) -> None:` (стр. 253)
- `def AttendanceEndpointTests.test_owner_reads_worker_shift_attendance(self) -> None:` (стр. 262)
- `def AttendanceEndpointTests.test_owner_shift_attendance_unknown_worker_returns_404(self) -> None:` (стр. 273)

### backend/tests/test_audit_2026_11_13.py (396 строк)

Классы и функции (21):

- `class _Helpers(unittest.TestCase):` (стр. 21)
- `class AuditMoneyTests(_Helpers):` (стр. 30)
- `def AuditMoneyTests.setUp(self) -> None:` (стр. 31)
- `def AuditMoneyTests.booking_payload(self, **overrides) -> dict:` (стр. 37)
- `def AuditMoneyTests.create_booking(self, token: str | None=None, **overrides):` (стр. 58)
- `def AuditMoneyTests.patch_booking(self, booking_id: str, **fields):` (стр. 65)
- `def AuditMoneyTests.split_of(self, booking_id: str) -> dict:` (стр. 72)
- `def AuditMoneyTests.catalog_price(self, service_id: str='s1') -> int:` (стр. 80)
- `def AuditMoneyTests.stock_item(self, qty: float=50, unit_price: float=500) -> str:` (стр. 90)
- `def AuditMoneyTests.raw_booking(self, stock_id: str, qty_literal: str, token: str | None=None):` (стр. 106)
- `def AuditMoneyTests.test_infinite_material_qty_rejected_without_poisoning_session(self) -> None:` (стр. 128)
- `def AuditMoneyTests.test_nan_material_qty_rejected(self) -> None:` (стр. 137)
- `def AuditMoneyTests.test_client_cannot_set_price_paid_or_materials(self) -> None:` (стр. 143)
- `def AuditMoneyTests.test_client_cannot_use_unknown_service_price(self) -> None:` (стр. 180)
- `def AuditMoneyTests.test_negative_money_rejected(self) -> None:` (стр. 197)
- `def AuditMoneyTests.test_worker_fixed_cannot_exceed_check(self) -> None:` (стр. 213)
- `def AuditMoneyTests.test_early_payment_is_recalculated_on_completion(self) -> None:` (стр. 238)
- `def AuditMoneyTests._piggy_deposits(self, booking_id: str) -> list[dict]:` (стр. 266)
- `def AuditMoneyTests.test_deposit_months_are_ordered_by_date(self) -> None:` (стр. 282)
- `def AuditMoneyTests.test_link_code_attempts_are_persisted_and_burn_the_code(self) -> None:` (стр. 331)
- `def AuditMoneyTests.test_role_preview_ttl_handles_naive_timestamp(self) -> None:` (стр. 355)

### backend/tests/test_audit_commands.py (209 строк)

Классы и функции (8):

- `def invoke(script, *args, url=None, other=None, expected=0):` (стр. 25)
- `def test_idempotency_never_replaces_any_database_or_applies_to_inherited_url(tmp_path):` (стр. 40)
- `def test_baseline_requires_snapshot_and_never_creates_database(tmp_path):` (стр. 55)
- `def test_read_only_baseline_detects_changed_client_and_payout_basis(crm, tmp_path):` (стр. 64)
- `def test_sqlite_snapshot_includes_committed_wal_and_preserves_source(crm, tmp_path):` (стр. 110)
- `def test_sqlite_snapshot_rejects_bad_source_same_path_and_stale_journal(crm, tmp_path):` (стр. 142)
- `def test_api_check_handles_nested_types_async_routes_and_single_json_body(tmp_path):` (стр. 162)
- `def test_api_check_handles_nested_types_async_routes_and_single_json_body.check(code, name='check_api_drift'):` (стр. 191)

### backend/tests/test_audit_log.py (289 строк)

Классы и функции (16):

- `def build_init_data(telegram_id: str) -> str:` (стр. 27)
- `class AuditLogTests(unittest.TestCase):` (стр. 31)
- `def AuditLogTests.setUp(self) -> None:` (стр. 35)
- `def AuditLogTests.tearDown(self) -> None:` (стр. 59)
- `def AuditLogTests.shutdown_app(self) -> None:` (стр. 70)
- `def AuditLogTests.restart_app(self) -> None:` (стр. 79)
- `def AuditLogTests._set_owner_telegram_id(self) -> None:` (стр. 88)
- `def AuditLogTests._audit_rows(self, action: str) -> list:` (стр. 103)
- `def AuditLogTests.test_log_action_persists_with_fields(self) -> None:` (стр. 115)
- `def AuditLogTests.test_log_action_rolls_back_with_caller_transaction(self) -> None:` (стр. 144)
- `def AuditLogTests.test_debug_db_read_creates_audit_row(self) -> None:` (стр. 158)
- `def AuditLogTests.test_mojibake_dry_run_creates_no_audit_row(self) -> None:` (стр. 167)
- `def AuditLogTests.test_audit_log_read_owner_only_with_filter(self) -> None:` (стр. 177)
- `def AuditLogTests.test_authorize_role_permissive_allows(self) -> None:` (стр. 220)
- `def AuditLogTests.test_authorize_role_enforce_denies_by_default(self) -> None:` (стр. 243)
- `def AuditLogTests.test_authorize_role_enforce_denies(self) -> None:` (стр. 264)

### backend/tests/test_availability_queries.py (126 строк)

Классы и функции (8):

- `def slots(monkeypatch, tmp_path):` (стр. 13)
- `def slots.capture(conn, cursor, statement, params, context, many):` (стр. 43)
- `def slots.book(key, box, time, duration, *, day=DAY, status='confirmed', **fields):` (стр. 47)
- `def test_picker_reads_all_boxes_once_and_keeps_priority_and_boundaries(slots):` (стр. 59)
- `def test_picker_reads_all_boxes_once_and_keeps_priority_and_boundaries.pick(at, booking_id=None, **kwargs):` (стр. 68)
- `def test_rental_slots_share_catalog_and_handle_nested_intervals(slots):` (стр. 83)
- `def test_worker_conflict_in_another_box_and_box_without_workers(slots):` (стр. 101)
- `def test_worker_conflict_in_another_box_and_box_without_workers.check(box, booking_id=None):` (стр. 110)

### backend/tests/test_booking_logic.py (4787 строк)

Классы и функции (149):

- `def telegram_transport():` (стр. 24)
- `class BookingLogicTests(unittest.TestCase):` (стр. 34)
- `def BookingLogicTests.setUp(self) -> None:` (стр. 35)
- `def BookingLogicTests.tearDown(self) -> None:` (стр. 53)
- `def BookingLogicTests.shutdown_app(self) -> None:` (стр. 59)
- `def BookingLogicTests.restart_app(self) -> None:` (стр. 68)
- `def BookingLogicTests.login_client(self, *, name: str, phone: str, car: str='Lada Vesta', plate: str='A123BC', telegram_id: str | None=None) -> tuple[str, str]:` (стр. 77)
- `def BookingLogicTests.client_auth_payload(self, *, name: str, phone: str, car: str='Lada Vesta', plate: str='A123BC', telegram_id: str | None=None) -> dict[str, object]:` (стр. 88)
- `def BookingLogicTests.make_init_data(self, telegram_id: str, *, first_name: str='Alice', username: str | None=None, auth_date: int | None=None) -> str:` (стр. 110)
- `def BookingLogicTests.telegram_webhook_secret(self) -> str:` (стр. 131)
- `def BookingLogicTests.test_telegram_webhook_acknowledges_processing_errors(self) -> None:` (стр. 135)
- `def BookingLogicTests.login_staff(self, login: str, password: str) -> str:` (стр. 146)
- `def BookingLogicTests.get_staff(self, *, login: str | None=None, staff_id: str | None=None) -> dict[str, object]:` (стр. 154)
- `def BookingLogicTests.get_client(self, client_id: str) -> dict[str, object]:` (стр. 172)
- `def BookingLogicTests.count_clients(self) -> int:` (стр. 189)
- `def BookingLogicTests.count_client_notifications(self, client_id: str) -> int:` (стр. 196)
- `def BookingLogicTests.test_session_schema_supports_prefixed_ids_and_long_mobile_user_agents(self) -> None:` (стр. 210)
- `def BookingLogicTests.count_worker_notifications(self, worker_id: str) -> int:` (стр. 254)
- `def BookingLogicTests.disable_owner_two_factor(self) -> None:` (стр. 268)
- `def BookingLogicTests.test_secondary_owner_can_login_without_primary_owner_telegram_when_2fa_cannot_run(self) -> None:` (стр. 279)
- `def BookingLogicTests.set_primary_owner_telegram(self, chat_id: str='974738256') -> None:` (стр. 289)
- `def BookingLogicTests.set_staff_telegram(self, login: str, chat_id: str) -> None:` (стр. 300)
- `def BookingLogicTests.verify_client_phone(self, telegram_id: str, phone: str) -> None:` (стр. 311)
- `def BookingLogicTests.test_cron_requires_configured_secret(self) -> None:` (стр. 317)
- `def BookingLogicTests.test_production_requires_non_default_app_secret(self) -> None:` (стр. 325)
- `def BookingLogicTests.test_production_does_not_seed_demo_password_accounts(self) -> None:` (стр. 337)
- `def BookingLogicTests.test_staff_login_is_rate_limited_after_repeated_failures(self) -> None:` (стр. 363)
- `def BookingLogicTests.extract_owner_reset_code(message: str) -> str:` (стр. 386)
- `def BookingLogicTests.force_owner_reset_ready(self) -> None:` (стр. 394)
- `def BookingLogicTests.auth_headers(token: str) -> dict[str, str]:` (стр. 408)
- `def BookingLogicTests.next_active_date() -> str:` (стр. 412)
- `def BookingLogicTests.tg_outbox_messages(self) -> list[tuple[str, str]]:` (стр. 420)
- `def BookingLogicTests.test_client_booking_uses_session_client_and_forces_admin_review_status(self) -> None:` (стр. 437)
- `def BookingLogicTests.test_owner_can_update_client_card_notes_and_debt(self) -> None:` (стр. 470)
- `def BookingLogicTests.test_owner_dispatches_booking_reminders_once_per_booking(self) -> None:` (стр. 495)
- `def BookingLogicTests.test_owner_dispatches_booking_reminders_once_per_booking.fake_send_message(chat_id: str, text: str) -> None:` (стр. 556)
- `def BookingLogicTests.test_client_login_tolerates_legacy_partial_settings(self) -> None:` (стр. 598)
- `def BookingLogicTests.test_client_booking_moved_off_busy_box(self) -> None:` (стр. 636)
- `def BookingLogicTests.test_rental_quote_matches_server_booking_price(self) -> None:` (стр. 692)
- `def BookingLogicTests.test_client_booking_rejected_when_no_box_free(self) -> None:` (стр. 727)
- `def BookingLogicTests.test_detailing_booking_uses_detailing_room_and_keeps_slots_separate(self) -> None:` (стр. 780)
- `def BookingLogicTests.test_booking_rejects_box_time_overlap(self) -> None:` (стр. 846)
- `def BookingLogicTests.test_admin_can_edit_and_complete_existing_booking_on_inactive_day(self) -> None:` (стр. 882)
- `def BookingLogicTests.test_admin_booking_without_box_picks_available_wash_box(self) -> None:` (стр. 938)
- `def BookingLogicTests.test_admin_can_start_booking_that_ends_exactly_at_closing_time(self) -> None:` (стр. 989)
- `def BookingLogicTests.test_admin_can_change_booking_status_without_revalidating_unchanged_slot(self) -> None:` (стр. 1045)
- `def BookingLogicTests.test_booking_must_fit_schedule_window(self) -> None:` (стр. 1110)
- `def BookingLogicTests.test_worker_cannot_update_foreign_booking(self) -> None:` (стр. 1141)
- `def BookingLogicTests.test_owner_can_revoke_all_worker_complaints(self) -> None:` (стр. 1175)
- `def BookingLogicTests.test_owner_summary_report_sends_detailed_excel_document(self) -> None:` (стр. 1204)
- `def BookingLogicTests.test_owner_summary_report_sends_detailed_excel_document.fake_send_document(chat_id: str | int, *, file_name: str, content: bytes, caption: str | None=None, mime_type: str='application/octet-stream') -> None:` (стр. 1268)
- `def BookingLogicTests.test_admin_create_booking_can_assign_workers_and_notify_them(self) -> None:` (стр. 1316)
- `def BookingLogicTests.test_admin_create_booking_can_assign_workers_and_notify_them.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 1330)
- `def BookingLogicTests.test_admin_can_create_booking_without_plate(self) -> None:` (стр. 1384)
- `def BookingLogicTests.test_admin_can_create_admin_review_booking_with_empty_optional_fields(self) -> None:` (стр. 1414)
- `def BookingLogicTests.test_admin_cannot_create_scheduled_booking_without_date_and_time(self) -> None:` (стр. 1452)
- `def BookingLogicTests.test_scheduled_booking_without_slot_cannot_be_moved_to_active_status(self) -> None:` (стр. 1481)
- `def BookingLogicTests.test_patch_can_clear_slot_when_moving_to_non_active_status(self) -> None:` (стр. 1527)
- `def BookingLogicTests.test_owner_can_create_client_and_past_booking_visible_on_first_client_login(self) -> None:` (стр. 1578)
- `def BookingLogicTests.test_service_resource_group_preserved_on_save(self) -> None:` (стр. 1631)
- `def BookingLogicTests.test_fired_worker_loses_access_and_future_assignments(self) -> None:` (стр. 1648)
- `def BookingLogicTests.test_same_telegram_client_reuses_existing_account(self) -> None:` (стр. 1708)
- `def BookingLogicTests.test_generic_telegram_auth_logs_in_linked_client(self) -> None:` (стр. 1742)
- `def BookingLogicTests.test_generic_telegram_auth_tolerates_legacy_client_profile_data(self) -> None:` (стр. 1761)
- `def BookingLogicTests.test_generic_telegram_auth_prefers_linked_staff_window(self) -> None:` (стр. 1791)
- `def BookingLogicTests.test_generic_telegram_auth_does_not_claim_primary_owner(self) -> None:` (стр. 1807)
- `def BookingLogicTests.test_primary_owner_telegram_route_rejects_unlinked_owner(self) -> None:` (стр. 1814)
- `def BookingLogicTests.test_nullable_text_values_are_treated_as_empty_strings(self) -> None:` (стр. 1827)
- `def BookingLogicTests.test_primary_owner_can_log_in_via_dedicated_telegram_route(self) -> None:` (стр. 1833)
- `def BookingLogicTests.test_generic_telegram_auth_rejects_expired_init_data(self) -> None:` (стр. 1850)
- `def BookingLogicTests.test_generic_telegram_auth_rejects_duplicate_staff_bindings(self) -> None:` (стр. 1867)
- `def BookingLogicTests.test_client_registration_rejects_same_phone_for_different_telegram_ids(self) -> None:` (стр. 1875)
- `def BookingLogicTests.test_client_profile_cannot_take_phone_of_another_client(self) -> None:` (стр. 1890)
- `def BookingLogicTests.test_client_booking_creates_notification_for_same_client_id(self) -> None:` (стр. 1909)
- `def BookingLogicTests.test_client_cannot_mark_other_clients_notification_as_read(self) -> None:` (стр. 1940)
- `def BookingLogicTests.test_client_login_rejects_foreign_telegram_id_for_existing_phone(self) -> None:` (стр. 1969)
- `def BookingLogicTests.test_client_read_all_marks_only_own_notifications(self) -> None:` (стр. 1990)
- `def BookingLogicTests.test_client_read_all_rejects_foreign_role_payload(self) -> None:` (стр. 2032)
- `def BookingLogicTests.test_deleting_client_removes_client_sessions_and_notifications(self) -> None:` (стр. 2041)
- `def BookingLogicTests.test_client_cancel_booking_creates_client_and_admin_notifications(self) -> None:` (стр. 2069)
- `def BookingLogicTests.test_deleted_client_can_register_again_with_same_phone_and_telegram(self) -> None:` (стр. 2110)
- `def BookingLogicTests.test_secure_client_auth_requires_valid_init_data(self) -> None:` (стр. 2134)
- `def BookingLogicTests.test_admin_reschedule_creates_client_notification(self) -> None:` (стр. 2165)
- `def BookingLogicTests.test_admin_completion_creates_client_notification(self) -> None:` (стр. 2203)
- `def BookingLogicTests.test_admin_booking_reuses_existing_client_by_normalized_phone(self) -> None:` (стр. 2247)
- `def BookingLogicTests.test_admin_cannot_create_booking_with_conflicting_client_and_phone(self) -> None:` (стр. 2281)
- `def BookingLogicTests.test_staff_booking_inherits_referral_source_from_matched_client(self) -> None:` (стр. 2309)
- `def BookingLogicTests.test_admin_can_save_profile_and_notification_settings(self) -> None:` (стр. 2346)
- `def BookingLogicTests.test_owner_can_create_admin_like_worker_and_update_telegram_ids(self) -> None:` (стр. 2386)
- `def BookingLogicTests.test_owner_can_create_and_login_accountant(self) -> None:` (стр. 2468)
- `def BookingLogicTests.test_owner_can_rehire_employee_with_same_telegram_after_dismissal(self) -> None:` (стр. 2507)
- `def BookingLogicTests.test_admin_can_manage_master_payroll_and_private_client_rating(self) -> None:` (стр. 2558)
- `def BookingLogicTests.test_admin_payroll_propagates_period_and_matches_salary_base_helper(self) -> None:` (стр. 2600)
- `def BookingLogicTests.test_owner_and_admin_can_see_detailed_worker_payroll_summary(self) -> None:` (стр. 2660)
- `def BookingLogicTests.test_payroll_entry_notifies_worker_and_updates_summary(self) -> None:` (стр. 2753)
- `def BookingLogicTests.test_payroll_entry_notifies_worker_and_updates_summary.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 2768)
- `def BookingLogicTests.test_admin_cannot_issue_advance_before_worker_earns_1000(self) -> None:` (стр. 2794)
- `def BookingLogicTests._tg_headers(self, login: str, telegram_id: str) -> dict[str, str]:` (стр. 2810)
- `def BookingLogicTests.test_payroll_entries_with_period_are_attributed_to_selected_period(self) -> None:` (стр. 2829)
- `def BookingLogicTests.test_payroll_entry_without_period_keeps_created_at_behavior(self) -> None:` (стр. 2894)
- `def BookingLogicTests.test_owner_can_delete_payroll_entry_with_linked_budget_records(self) -> None:` (стр. 2927)
- `def BookingLogicTests.test_owner_pay_salary_attributes_payout_to_selected_period(self) -> None:` (стр. 3024)
- `def BookingLogicTests.test_payroll_operations_for_current_periods_fall_on_conduction_day(self) -> None:` (стр. 3050)
- `def BookingLogicTests.test_owner_salary_detail_lists_db_owners_without_config(self) -> None:` (стр. 3106)
- `def BookingLogicTests.test_owner_pdf_export_returns_pdf_file(self) -> None:` (стр. 3134)
- `def BookingLogicTests.test_owner_can_create_booking_with_assigned_master_without_plate(self) -> None:` (стр. 3143)
- `def BookingLogicTests.test_admin_reschedule_notifies_assigned_worker(self) -> None:` (стр. 3172)
- `def BookingLogicTests.test_admin_reschedule_notifies_assigned_worker.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 3211)
- `def BookingLogicTests.test_worker_start_and_completion_notify_owner_and_send_receipt(self) -> None:` (стр. 3250)
- `def BookingLogicTests.test_worker_start_and_completion_notify_owner_and_send_receipt.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 3295)
- `def BookingLogicTests.test_client_can_store_multiple_vehicles(self) -> None:` (стр. 3343)
- `def BookingLogicTests.test_owner_can_notify_admin_about_inactive_clients(self) -> None:` (стр. 3380)
- `def BookingLogicTests.test_owner_can_notify_admin_about_inactive_clients.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 3415)
- `def BookingLogicTests.test_owner_dispatches_return_visit_reminders_to_clients(self) -> None:` (стр. 3435)
- `def BookingLogicTests.test_owner_dispatches_return_visit_reminders_to_clients.fake_send_message(chat_id: str | int, text: str) -> None:` (стр. 3479)
- `def BookingLogicTests.test_worker_can_submit_shift_checklists_and_owner_can_review_them(self) -> None:` (стр. 3509)
- `def BookingLogicTests.test_admin_shift_inspection_sends_owner_photo_and_can_be_approved(self) -> None:` (стр. 3578)
- `def BookingLogicTests.test_admin_shift_inspection_sends_owner_photo_and_can_be_approved.fake_send_photo(chat_id: str | int, **kwargs) -> None:` (стр. 3598)
- `def BookingLogicTests.test_admin_shift_inspection_list_uses_photo_endpoint(self) -> None:` (стр. 3634)
- `def BookingLogicTests.test_bot_can_reject_admin_shift_with_issue_note(self) -> None:` (стр. 3677)
- `def BookingLogicTests.test_bot_can_reject_admin_shift_with_issue_note.fake_telegram_call(_runtime, method: str, payload: dict[str, object] | None=None, **_kwargs):` (стр. 3712)
- `def BookingLogicTests.test_admin_mark_read_all_affects_only_admin_notifications(self) -> None:` (стр. 3746)
- `def BookingLogicTests.test_admin_cannot_access_owner_only_endpoints(self) -> None:` (стр. 3788)
- `def BookingLogicTests.test_worker_can_update_only_own_assigned_booking_status_and_notes(self) -> None:` (стр. 3835)
- `def BookingLogicTests.test_worker_completion_creates_admin_notification_with_amount_client_and_service(self) -> None:` (стр. 3881)
- `def BookingLogicTests.test_worker_cannot_change_time_or_workers_even_on_own_booking(self) -> None:` (стр. 3921)
- `def BookingLogicTests.test_worker_must_specify_payment_state_when_completing_booking(self) -> None:` (стр. 3963)
- `def BookingLogicTests.test_worker_can_save_only_own_profile(self) -> None:` (стр. 4016)
- `def BookingLogicTests.test_worker_can_save_only_own_notification_settings(self) -> None:` (стр. 4054)
- `def BookingLogicTests.test_worker_mark_read_all_affects_only_own_notifications(self) -> None:` (стр. 4087)
- `def BookingLogicTests.test_worker_cannot_create_penalties(self) -> None:` (стр. 4120)
- `def BookingLogicTests.test_worker_cannot_create_notifications_for_other_roles(self) -> None:` (стр. 4130)
- `def BookingLogicTests.test_worker_can_create_notification_for_assigned_client(self) -> None:` (стр. 4145)
- `def BookingLogicTests.test_worker_can_generate_telegram_link_code(self) -> None:` (стр. 4186)
- `def BookingLogicTests.test_telegram_webhook_rejects_invalid_secret(self) -> None:` (стр. 4197)
- `def BookingLogicTests.test_telegram_webhook_processes_update_with_valid_secret(self) -> None:` (стр. 4209)
- `def BookingLogicTests.test_client_bootstrap_contains_only_own_bookings_and_no_worker_directory(self) -> None:` (стр. 4224)
- `def BookingLogicTests.test_worker_bootstrap_contains_only_assigned_bookings(self) -> None:` (стр. 4284)
- `def BookingLogicTests.test_admin_can_update_booking_alias_fields_and_service_canonical_data(self) -> None:` (стр. 4344)
- `def BookingLogicTests.test_owner_stock_write_off_rejects_negative_qty(self) -> None:` (стр. 4395)
- `def BookingLogicTests.test_admin_can_read_targeted_admin_notifications(self) -> None:` (стр. 4424)
- `def BookingLogicTests.test_deleting_client_with_history_preserves_bookings_and_sessions(self) -> None:` (стр. 4477)
- `def BookingLogicTests.test_deleting_empty_client_revokes_session(self) -> None:` (стр. 4514)
- `def BookingLogicTests.test_worker_cannot_message_client_from_only_completed_booking(self) -> None:` (стр. 4522)
- `def BookingLogicTests.test_owner_database_reset_execute_requires_delay_after_approval(self) -> None:` (стр. 4569)
- `def BookingLogicTests.test_owner_database_reset_execute_requires_delay_after_approval.fake_send_message(chat_id: str, text: str) -> None:` (стр. 4575)
- `def BookingLogicTests.test_owner_database_reset_clears_operational_data_and_preserves_owners(self) -> None:` (стр. 4609)
- `def BookingLogicTests.test_owner_database_reset_clears_operational_data_and_preserves_owners.fake_send_message(chat_id: str, text: str) -> None:` (стр. 4680)
- `def BookingLogicTests.test_normalize_service_and_box_resources_handles_legacy_null_box_fields(self) -> None:` (стр. 4743)

### backend/tests/test_booking_main_outsource.py (539 строк)

Классы и функции (37):

- `def build_init_data(telegram_id: str) -> str:` (стр. 20)
- `class MainOutsourceTests(unittest.TestCase):` (стр. 24)
- `def MainOutsourceTests.setUp(self) -> None:` (стр. 29)
- `def MainOutsourceTests.tearDown(self) -> None:` (стр. 77)
- `def MainOutsourceTests.active_date(offset: int=1) -> str:` (стр. 87)
- `def MainOutsourceTests.create(self, price: int=20000, *, outsource: int | None=16000, outsourcer: str | None=None, time: str='10:00', date: str | None=None, expect: int=200, workers: list[dict] | None=None) -> dict:` (стр. 93)
- `def MainOutsourceTests.complete(self, booking_id: str) -> None:` (стр. 118)
- `def MainOutsourceTests.split(self, booking_id: str) -> dict:` (стр. 126)
- `def MainOutsourceTests.set_service(self, **fields) -> None:` (стр. 134)
- `def MainOutsourceTests.new_outsourcer(self, name: str='СтеклоСервис') -> str:` (стр. 144)
- `def MainOutsourceTests.test_fixed_worker_and_service_pool_share_one_budget(self) -> None:` (стр. 152)
- `def MainOutsourceTests.test_additional_service_rounding_respects_its_total(self) -> None:` (стр. 164)
- `def MainOutsourceTests.test_preview_uses_draft_material_cost(self) -> None:` (стр. 180)
- `def MainOutsourceTests.test_export_profit_excludes_outsource(self) -> None:` (стр. 190)
- `def MainOutsourceTests.test_archive_includes_additional_revenue_and_preserves_expense_cents(self) -> None:` (стр. 211)
- `def MainOutsourceTests.test_voice_message_example(self) -> None:` (стр. 233)
- `def MainOutsourceTests.test_pipeline_order_sums_to_price(self) -> None:` (стр. 243)
- `def MainOutsourceTests.test_matches_additional_service_scheme(self) -> None:` (стр. 252)
- `def MainOutsourceTests.test_without_outsource_unchanged(self) -> None:` (стр. 268)
- `def MainOutsourceTests.test_materials_taken_after_outsource(self) -> None:` (стр. 275)
- `def MainOutsourceTests.test_fixed_master_capped_by_remainder(self) -> None:` (стр. 281)
- `def MainOutsourceTests.test_outsource_equal_to_price_leaves_nothing(self) -> None:` (стр. 288)
- `def MainOutsourceTests.test_old_snapshot_without_key_reads_zero(self) -> None:` (стр. 293)
- `def MainOutsourceTests.test_amount_above_price_rejected(self) -> None:` (стр. 310)
- `def MainOutsourceTests.test_zero_amount_rejected(self) -> None:` (стр. 313)
- `def MainOutsourceTests.test_price_cannot_drop_below_amount(self) -> None:` (стр. 316)
- `def MainOutsourceTests.test_subtract_must_fit_remainder(self) -> None:` (стр. 323)
- `def MainOutsourceTests.test_unknown_outsourcer_rejected(self) -> None:` (стр. 333)
- `def MainOutsourceTests.test_edit_completed_reconciles_and_is_idempotent(self) -> None:` (стр. 338)
- `def MainOutsourceTests.test_edit_completed_reconciles_and_is_idempotent.state() -> tuple[int, int, int]:` (стр. 346)
- `def MainOutsourceTests.test_paid_owner_share_not_rewritten(self) -> None:` (стр. 371)
- `def MainOutsourceTests.test_report_and_movements(self) -> None:` (стр. 395)
- `def MainOutsourceTests.test_report_respects_period(self) -> None:` (стр. 439)
- `def MainOutsourceTests.test_booking_outsource_total_counts_main_and_additional(self) -> None:` (стр. 457)
- `def MainOutsourceTests.test_money_flow_counts_main_outsource(self) -> None:` (стр. 472)
- `def MainOutsourceTests.test_admin_fills_but_does_not_see_reports(self) -> None:` (стр. 488)
- `def MainOutsourceTests.test_worker_gets_no_outsource_data(self) -> None:` (стр. 503)

### backend/tests/test_booking_money_split.py (1372 строк)

Классы и функции (34):

- `def build_init_data(telegram_id: str) -> str:` (стр. 19)
- `class BookingMoneySplitTests(unittest.TestCase):` (стр. 24)
- `def BookingMoneySplitTests.setUp(self) -> None:` (стр. 29)
- `def BookingMoneySplitTests.tearDown(self) -> None:` (стр. 56)
- `def BookingMoneySplitTests.shutdown_app(self) -> None:` (стр. 62)
- `def BookingMoneySplitTests.restart_app(self) -> None:` (стр. 71)
- `def BookingMoneySplitTests._set_staff_telegram_ids(self) -> None:` (стр. 80)
- `def BookingMoneySplitTests.auth_headers(token: str) -> dict[str, str]:` (стр. 97)
- `def BookingMoneySplitTests.next_active_date() -> str:` (стр. 101)
- `def BookingMoneySplitTests.create_booking(self, *, status: str='scheduled') -> dict:` (стр. 109)
- `def BookingMoneySplitTests.get_split(self, booking_id: str, token: str) -> dict:` (стр. 144)
- `def BookingMoneySplitTests.test_bookings_history_lists_and_filters(self) -> None:` (стр. 152)
- `def BookingMoneySplitTests.test_bookings_history_totals_accepts_dd_mm_yyyy_dates(self) -> None:` (стр. 204)
- `def BookingMoneySplitTests.test_money_split_get_returns_full_distribution(self) -> None:` (стр. 223)
- `def BookingMoneySplitTests.test_money_split_update_changes_all_parts(self) -> None:` (стр. 241)
- `def BookingMoneySplitTests.test_money_split_reset_restores_auto_values(self) -> None:` (стр. 336)
- `def BookingMoneySplitTests.test_money_split_rejects_paid_owner_share(self) -> None:` (стр. 354)
- `def BookingMoneySplitTests.test_money_split_rejects_unfinished_booking(self) -> None:` (стр. 381)
- `def BookingMoneySplitTests.test_money_split_requires_owner_role(self) -> None:` (стр. 391)
- `def BookingMoneySplitTests.test_money_split_missing_booking_returns_404(self) -> None:` (стр. 407)
- `def BookingMoneySplitTests.test_credit_booking_skips_piggy_deposit_and_owner_share(self) -> None:` (стр. 414)
- `def BookingMoneySplitTests.test_money_split_subtract_additional_service_pipeline(self) -> None:` (стр. 476)
- `def BookingMoneySplitTests.test_money_split_subtract_other_master_paid_included_in_total(self) -> None:` (стр. 572)
- `def BookingMoneySplitTests.test_money_split_pipeline_with_materials_not_in_order(self) -> None:` (стр. 643)
- `def BookingMoneySplitTests.test_money_split_pipeline_materials_step_last(self) -> None:` (стр. 718)
- `def BookingMoneySplitTests.test_money_split_classic_with_subtract_additional_service(self) -> None:` (стр. 792)
- `def BookingMoneySplitTests.test_toggling_payment_settled_does_not_duplicate_piggy_deposits(self) -> None:` (стр. 867)
- `def BookingMoneySplitTests.test_toggling_payment_settled_does_not_duplicate_piggy_deposits.deposit_count(booking_id: str) -> int:` (стр. 873)
- `def BookingMoneySplitTests.test_money_split_add_service_remainder_to_piggy_and_owners(self) -> None:` (стр. 911)
- `def BookingMoneySplitTests.test_money_split_outsource_additional_service(self) -> None:` (стр. 1009)
- `def BookingMoneySplitTests.test_toggle_outsource_additional_service_via_patch(self) -> None:` (стр. 1095)
- `def BookingMoneySplitTests.test_service_mode_weights_respect_complaints(self) -> None:` (стр. 1181)
- `def BookingMoneySplitTests.test_single_active_owner_gets_full_share(self) -> None:` (стр. 1261)
- `def BookingMoneySplitTests.test_money_split_rest_piggy_mode(self) -> None:` (стр. 1295)

### backend/tests/test_booking_outsource_guard.py (165 строк)

Классы и функции (13):

- `def build_init_data(telegram_id: str) -> str:` (стр. 23)
- `class BookingOutsourceGuardTests(unittest.TestCase):` (стр. 27)
- `def BookingOutsourceGuardTests.setUp(self) -> None:` (стр. 31)
- `def BookingOutsourceGuardTests.tearDown(self) -> None:` (стр. 51)
- `def BookingOutsourceGuardTests.shutdown_app(self) -> None:` (стр. 57)
- `def BookingOutsourceGuardTests.restart_app(self) -> None:` (стр. 66)
- `def BookingOutsourceGuardTests._set_staff_telegram_ids(self) -> None:` (стр. 75)
- `def BookingOutsourceGuardTests.auth_headers(token: str) -> dict[str, str]:` (стр. 90)
- `def BookingOutsourceGuardTests.next_active_date() -> str:` (стр. 94)
- `def BookingOutsourceGuardTests.create_booking(self) -> dict:` (стр. 102)
- `def BookingOutsourceGuardTests.test_patch_saves_outsource(self) -> None:` (стр. 127)
- `def BookingOutsourceGuardTests.test_patch_turning_off_clears_outsource(self) -> None:` (стр. 138)
- `def BookingOutsourceGuardTests.test_patch_without_outsource_fields_still_works(self) -> None:` (стр. 154)

### backend/tests/test_booking_schedule_validation.py (103 строк)

Классы и функции (9):

- `class BookingScheduleValidationTests(unittest.TestCase):` (стр. 23)
- `def BookingScheduleValidationTests.setUp(self) -> None:` (стр. 24)
- `def BookingScheduleValidationTests.tearDown(self) -> None:` (стр. 46)
- `def BookingScheduleValidationTests._add_day(self, day_index: int, *, open_time: str, close_time: str, active: bool=True) -> None:` (стр. 52)
- `def BookingScheduleValidationTests.test_slot_inside_working_hours_passes(self) -> None:` (стр. 64)
- `def BookingScheduleValidationTests.test_end_after_close_mentions_computed_end(self) -> None:` (стр. 69)
- `def BookingScheduleValidationTests.test_start_before_open_mentions_early_start(self) -> None:` (стр. 80)
- `def BookingScheduleValidationTests.test_missing_day_row_reports_unavailable_day(self) -> None:` (стр. 88)
- `def BookingScheduleValidationTests.test_end_crossing_midnight_labels_next_day(self) -> None:` (стр. 94)

### backend/tests/test_bot_help.py (122 строк)

Классы и функции (10):

- `def _runtime(*, training_url: str | None='https://training.example') -> BotRuntime:` (стр. 14)
- `def _run_update(runtime: BotRuntime, update: dict) -> list[tuple[str, dict]]:` (стр. 23)
- `def _run_update.fake_telegram_call(_runtime, method: str, payload: dict | None=None, **_kwargs):` (стр. 26)
- `def _run_update.fake_multipart_call(_runtime, method: str, *, fields: dict | None=None, files: dict | None=None) -> None:` (стр. 30)
- `def _run_update.fake_public_send(chat_id, text, **_kwargs) -> None:` (стр. 35)
- `def test_help_command_sends_training_message_with_webapp_button() -> None:` (стр. 61)
- `def test_help_button_falls_back_to_main_webapp_url_when_training_unset() -> None:` (стр. 82)
- `def test_help_command_registered_in_bot_menu() -> None:` (стр. 94)
- `def test_help_command_registered_in_bot_menu.fake_telegram_call(_runtime, method: str, payload: dict | None=None, **_kwargs):` (стр. 98)
- `def test_help_does_not_break_start_command() -> None:` (стр. 115)

### backend/tests/test_broadcast_edge_cases.py (300 строк)

Классы и функции (19):

- `class BroadcastEdgeCaseTests(unittest.TestCase):` (стр. 20)
- `def BroadcastEdgeCaseTests.setUp(self) -> None:` (стр. 23)
- `def BroadcastEdgeCaseTests.tearDown(self) -> None:` (стр. 40)
- `def BroadcastEdgeCaseTests.shutdown_app(self) -> None:` (стр. 46)
- `def BroadcastEdgeCaseTests.restart_app(self) -> None:` (стр. 55)
- `def BroadcastEdgeCaseTests.login_staff(self, login: str, password: str) -> str:` (стр. 64)
- `def BroadcastEdgeCaseTests.disable_owner_two_factor(self) -> None:` (стр. 72)
- `def BroadcastEdgeCaseTests.clear_all_owner_telegram_chat_ids(self) -> None:` (стр. 83)
- `def BroadcastEdgeCaseTests.set_owner_telegram_chat_ids(self, *, all_good: bool) -> int:` (стр. 96)
- `def BroadcastEdgeCaseTests.count_owner_notifications(self) -> int:` (стр. 121)
- `def BroadcastEdgeCaseTests.auth_headers(token: str) -> dict[str, str]:` (стр. 135)
- `def BroadcastEdgeCaseTests.test_export_broadcast_returns_503_when_no_owners_have_telegram_chat_id(self) -> None:` (стр. 142)
- `def BroadcastEdgeCaseTests.test_report_broadcast_returns_503_when_no_owners_have_telegram_chat_id(self) -> None:` (стр. 174)
- `def BroadcastEdgeCaseTests._login_owner(self) -> str:` (стр. 212)
- `def BroadcastEdgeCaseTests.test_export_broadcast_returns_207_on_partial_failure(self) -> None:` (стр. 216)
- `def BroadcastEdgeCaseTests.test_export_broadcast_returns_207_on_partial_failure._flaky_send(chat_id, *, file_name, content, caption=None, mime_type=None):` (стр. 223)
- `def BroadcastEdgeCaseTests.test_piggy_bank_export_broadcast_returns_207_on_partial_failure(self) -> None:` (стр. 250)
- `def BroadcastEdgeCaseTests.test_piggy_bank_export_broadcast_returns_207_on_partial_failure._flaky_send(chat_id, *, file_name, content, caption=None, mime_type=None):` (стр. 256)
- `def BroadcastEdgeCaseTests.test_export_broadcast_returns_200_when_all_delivered(self) -> None:` (стр. 275)

### backend/tests/test_cancel_reason.py (211 строк)

Классы и функции (16):

- `def build_init_data(telegram_id: str) -> str:` (стр. 30)
- `class CancelReasonTests(unittest.TestCase):` (стр. 34)
- `def CancelReasonTests.setUp(self) -> None:` (стр. 37)
- `def CancelReasonTests.tearDown(self) -> None:` (стр. 62)
- `def CancelReasonTests._set_owner_telegram_id(self) -> None:` (стр. 77)
- `def CancelReasonTests._make_service(self) -> str:` (стр. 87)
- `def CancelReasonTests._create(self, status: str='completed') -> str:` (стр. 106)
- `def CancelReasonTests._patch(self, booking_id: str, body: dict):` (стр. 136)
- `def CancelReasonTests._ok(self, booking_id: str, body: dict) -> dict:` (стр. 139)
- `def CancelReasonTests.test_cancel_with_reason_and_comment_saved(self) -> None:` (стр. 146)
- `def CancelReasonTests.test_other_requires_comment(self) -> None:` (стр. 165)
- `def CancelReasonTests.test_unknown_reason_rejected(self) -> None:` (стр. 177)
- `def CancelReasonTests.test_cancel_without_reason_still_works(self) -> None:` (стр. 182)
- `def CancelReasonTests.test_no_show_defaults_reason(self) -> None:` (стр. 188)
- `def CancelReasonTests.test_reactivation_clears_reason(self) -> None:` (стр. 193)
- `def CancelReasonTests.test_edit_reason_keeps_cancelled_at(self) -> None:` (стр. 201)

### backend/tests/test_client_archive.py (380 строк)

Классы и функции (20):

- `def toggle(crm, archived=True):` (стр. 25)
- `def is_archived(crm):` (стр. 33)
- `def test_archive_is_only_a_list_filter(crm, monkeypatch):` (стр. 38)
- `def test_archive_permissions_and_deleted_clients(crm):` (стр. 87)
- `def test_create_existing_phone_restores_without_overwriting(crm):` (стр. 101)
- `def test_new_interaction_restores_once_but_replay_does_not(crm, path, body):` (стр. 122)
- `def test_no_restore_for_unrelated_or_ambiguous_request(crm):` (стр. 134)
- `def test_private_incoming_telegram_only_once(crm):` (стр. 149)
- `def test_private_incoming_telegram_only_once.receive(number, fields):` (стр. 156)
- `def test_verified_login_and_profile_activity(crm, monkeypatch):` (стр. 174)
- `def test_new_calendar_booking_restores_same_client(crm):` (стр. 191)
- `def test_calendar_different_phone_does_not_merge_history_by_name(crm):` (стр. 210)
- `def test_archived_client_keeps_paid_share_and_salary_report(crm):` (стр. 231)
- `def test_new_client_restores_only_if_number_still_matches(crm, monkeypatch):` (стр. 257)
- `def test_new_client_restores_only_if_number_still_matches.change_number(db, model, key):` (стр. 261)
- `def test_ambiguous_booking_needs_an_explicit_card_and_refuses_deleted_client(crm):` (стр. 271)
- `def test_ambiguous_phone_cannot_choose_an_archive_for_telegram_login(crm, monkeypatch):` (стр. 290)
- `def test_calendar_does_not_restore_archive_by_name_or_ambiguous_phone(crm, with_phone):` (стр. 309)
- `def test_corrected_phone_is_rechecked_before_linking_history(crm, monkeypatch, source):` (стр. 338)
- `def test_corrected_phone_is_rechecked_before_linking_history.stale_candidate(db, phone, **opts):` (стр. 346)

### backend/tests/test_concurrent_booking_patch.py (158 строк)

Классы и функции (10):

- `def build_init_data(telegram_id: str) -> str:` (стр. 25)
- `class ConcurrentBookingPatchTests(unittest.TestCase):` (стр. 29)
- `def ConcurrentBookingPatchTests.setUp(self) -> None:` (стр. 33)
- `def ConcurrentBookingPatchTests.tearDown(self) -> None:` (стр. 52)
- `def ConcurrentBookingPatchTests.shutdown_app(self) -> None:` (стр. 58)
- `def ConcurrentBookingPatchTests.restart_app(self) -> None:` (стр. 67)
- `def ConcurrentBookingPatchTests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def ConcurrentBookingPatchTests.next_active_date() -> str:` (стр. 90)
- `def ConcurrentBookingPatchTests.test_concurrent_notes_patch_has_no_lock_failures(self) -> None:` (стр. 98)
- `def ConcurrentBookingPatchTests.test_concurrent_notes_patch_has_no_lock_failures.worker(value: str) -> None:` (стр. 128)

### backend/tests/test_config.py (149 строк)

Классы и функции (14):

- `def test_normalize_database_url_converts_legacy_postgres_scheme() -> None:` (стр. 10)
- `def test_normalize_database_url_uses_psycopg_for_postgresql_scheme() -> None:` (стр. 19)
- `def test_normalize_database_url_keeps_explicit_driver_and_sqlite() -> None:` (стр. 25)
- `def test_strong_environments_reject_weak_secret(monkeypatch, environment: str) -> None:` (стр. 31)
- `def test_production_rejects_demo_seed(monkeypatch) -> None:` (стр. 41)
- `def test_production_init_data_ttl_defaults_to_24h(monkeypatch) -> None:` (стр. 51)
- `def test_production_accepts_large_init_data_ttl(monkeypatch) -> None:` (стр. 61)
- `def test_cors_rejects_wildcard_with_credentials(monkeypatch) -> None:` (стр. 71)
- `def test_production_postgres_defaults_to_required_tls(monkeypatch) -> None:` (стр. 79)
- `def test_production_rejects_disabled_tls_from_url(monkeypatch) -> None:` (стр. 90)
- `def test_development_postgres_does_not_force_tls(monkeypatch) -> None:` (стр. 103)
- `def test_vercel_production_rejects_sqlite(monkeypatch) -> None:` (стр. 111)
- `def test_permanent_owner_config_is_strict_and_contains_no_defaults(monkeypatch) -> None:` (стр. 123)
- `def test_strong_environments_neutralize_insecure_client_auth(monkeypatch, environment: str) -> None:` (стр. 137)

### backend/tests/test_contact_abuse.py (111 строк)

Классы и функции (12):

- `def build_init_data(telegram_id: str) -> str:` (стр. 22)
- `class ContactAbuseTests(unittest.TestCase):` (стр. 26)
- `def ContactAbuseTests.setUp(self) -> None:` (стр. 27)
- `def ContactAbuseTests.tearDown(self) -> None:` (стр. 48)
- `def ContactAbuseTests.shutdown_app(self) -> None:` (стр. 54)
- `def ContactAbuseTests.restart_app(self) -> None:` (стр. 63)
- `def ContactAbuseTests.post_contact(self, **overrides):` (стр. 72)
- `def ContactAbuseTests.test_legit_contact_still_accepted(self) -> None:` (стр. 82)
- `def ContactAbuseTests.test_oversized_message_rejected_with_422(self) -> None:` (стр. 88)
- `def ContactAbuseTests.test_oversized_name_rejected_with_422(self) -> None:` (стр. 92)
- `def ContactAbuseTests.test_oversized_service_rejected_with_422(self) -> None:` (стр. 96)
- `def ContactAbuseTests.test_contact_is_rate_limited(self) -> None:` (стр. 100)

### backend/tests/test_content.py (194 строк)

Классы и функции (11):

- `def build_init_data(telegram_id: str) -> str:` (стр. 26)
- `class ContentTests(unittest.TestCase):` (стр. 30)
- `def ContentTests.setUp(self) -> None:` (стр. 33)
- `def ContentTests.tearDown(self) -> None:` (стр. 57)
- `def ContentTests._set_staff_telegram_ids(self) -> None:` (стр. 70)
- `def ContentTests._seed_content(self, value: dict) -> None:` (стр. 82)
- `def ContentTests.test_missing_row_returns_default(self) -> None:` (стр. 94)
- `def ContentTests.test_legacy_format_is_normalized_on_read(self) -> None:` (стр. 101)
- `def ContentTests.test_public_read_preserves_legacy_fields_and_invalid_settings(self) -> None:` (стр. 124)
- `def ContentTests.test_new_format_passes_through(self) -> None:` (стр. 150)
- `def ContentTests.test_put_roundtrip_new_format(self) -> None:` (стр. 171)

### backend/tests/test_data_cleanup.py (309 строк)

Классы и функции (12):

- `def build_init_data(telegram_id: str) -> str:` (стр. 23)
- `class DataCleanupTests(unittest.TestCase):` (стр. 27)
- `def DataCleanupTests.setUp(self) -> None:` (стр. 31)
- `def DataCleanupTests.tearDown(self) -> None:` (стр. 57)
- `def DataCleanupTests._set_staff_telegram_ids(self) -> None:` (стр. 70)
- `def DataCleanupTests.auth_headers(token: str) -> dict[str, str]:` (стр. 85)
- `def DataCleanupTests._seed_operational(self) -> None:` (стр. 88)
- `def DataCleanupTests.test_preview_execute_restore_purge(self) -> None:` (стр. 109)
- `def DataCleanupTests.test_non_owner_forbidden(self) -> None:` (стр. 181)
- `def DataCleanupTests.test_purge_without_password(self) -> None:` (стр. 190)
- `def DataCleanupTests.test_deleted_bookings_hidden_from_history_and_payroll(self) -> None:` (стр. 209)
- `def DataCleanupTests.test_piggy_cleanup_drags_period_bookings_without_piggy_tx(self) -> None:` (стр. 256)

### backend/tests/test_database_config.py (44 строк)

Классы и функции (3):

- `def test_postgres_config_preserves_standard_query_parameters() -> None:` (стр. 8)
- `def test_url_sslmode_wins_and_verify_full_ca_is_preserved() -> None:` (стр. 30)
- `def test_sqlite_config_does_not_add_tls() -> None:` (стр. 40)

### backend/tests/test_delivery_integrity.py (770 строк)

Классы и функции (47):

- `def transport(monkeypatch, crm, send):` (стр. 18)
- `def test_contact_replay_queue_and_owner_receipt(crm, monkeypatch):` (стр. 32)
- `def test_contact_replay_queue_and_owner_receipt.inbox():` (стр. 52)
- `def _reminder(crm):` (стр. 73)
- `def _clock(crm, monkeypatch, stamp):` (стр. 83)
- `def test_reminders_late_delivery_or_move(crm, monkeypatch, move):` (стр. 90)
- `def test_hobby_cron_follow_up_without_crm_traffic(crm, monkeypatch):` (стр. 122)
- `class test_hobby_cron_follow_up_without_crm_traffic.Clock(datetime):` (стр. 133)
- `def test_hobby_cron_follow_up_without_crm_traffic.Clock.now(cls, tz=None):` (стр. 135)
- `def test_concurrent_reminder_runners_and_midnight(crm, monkeypatch):` (стр. 157)
- `def test_concurrent_reminder_runners_and_midnight.run(_):` (стр. 161)
- `def test_polling_retries_before_ack_and_preserves_failed_event(crm):` (стр. 174)
- `def configured_calendars(crm, monkeypatch, *ids):` (стр. 195)
- `def test_calendar_partial_success_and_lost_post_response(crm, monkeypatch):` (стр. 204)
- `def test_calendar_partial_success_and_lost_post_response.external(db, settings, method, path, *, conn, body=None, **kw):` (стр. 210)
- `def test_calendar_edit_mid_delivery_keeps_new_version(crm, monkeypatch):` (стр. 254)
- `def test_calendar_edit_mid_delivery_keeps_new_version.update(db, settings, method, path, **kwargs):` (стр. 262)
- `def test_calendar_delete_mid_delivery_waits_then_removes_event(crm, monkeypatch):` (стр. 282)
- `def test_calendar_delete_mid_delivery_waits_then_removes_event.remove(db, settings, method, path, **kwargs):` (стр. 289)
- `def test_reporting_checks_channel_and_event_before_build(crm, monkeypatch, channel, report):` (стр. 308)
- `def test_calendar_restore_after_confirmed_delete_uses_new_key_only_once(crm, monkeypatch):` (стр. 322)
- `def test_calendar_restore_after_confirmed_delete_uses_new_key_only_once.external(db, settings, method, path, *, conn, body=None, **kw):` (стр. 328)
- `def test_calendar_lost_post_then_edit_and_completion_does_not_leave_event(crm, monkeypatch):` (стр. 357)
- `def test_calendar_lost_post_then_edit_and_completion_does_not_leave_event.external(db, settings, method, path, *, conn, body=None, **kw):` (стр. 363)
- `def test_calendar_extras_only_edit_the_original_event(crm, monkeypatch):` (стр. 384)
- `def test_calendar_extras_only_edit_the_original_event.external(db, settings, method, path, *, conn, body=None, **kw):` (стр. 396)
- `def test_google_timeout_cannot_stop_next_wakeup(crm, monkeypatch):` (стр. 421)
- `def test_hobby_coalesces_google_pulls_and_reports_publish_failure(crm, monkeypatch):` (стр. 436)
- `def test_webhook_acknowledges_only_persisted_updates_and_retries_original(crm, monkeypatch):` (стр. 469)
- `def test_incoming_lease_protects_reset_and_recovers_after_interruption(crm, monkeypatch):` (стр. 509)
- `def test_queued_reminder_checks_latest_visit_and_recipient(crm, monkeypatch, change):` (стр. 537)
- `def test_polling_entrypoint_prepares_database_without_web_server(crm, monkeypatch):` (стр. 581)
- `def test_polling_entrypoint_prepares_database_without_web_server.offline():` (стр. 595)
- `def _calendar_item(key, hour='13'):` (стр. 607)
- `def _pull_incoming(crm, monkeypatch, cal, **pages):` (стр. 615)
- `def _pull_incoming.events(db, settings, method, path, *, conn, **kw):` (стр. 616)
- `def test_second_calendar_import_updates_and_cancels_only_its_own_event(crm, monkeypatch):` (стр. 627)
- `def test_second_calendar_finds_old_booking_and_accepts_only_matching_link(crm, monkeypatch):` (стр. 651)
- `def test_calendar_manual_and_scheduled_pull_share_one_import(crm, monkeypatch):` (стр. 681)
- `def test_calendar_manual_and_scheduled_pull_share_one_import.external(*args, **kwargs):` (стр. 688)
- `def test_calendar_manual_and_scheduled_pull_share_one_import.pull(_):` (стр. 692)
- `def test_daily_cron_extends_earlier_wakeup_with_two_visits(crm, monkeypatch):` (стр. 706)
- `class test_daily_cron_extends_earlier_wakeup_with_two_visits.Duplicate(Exception):` (стр. 720)
- `class test_daily_cron_extends_earlier_wakeup_with_two_visits.Queue:` (стр. 723)
- `def test_daily_cron_extends_earlier_wakeup_with_two_visits.Queue.send(self, topic, payload, *, idempotency_key, delay, retention):` (стр. 724)
- `class test_daily_cron_extends_earlier_wakeup_with_two_visits.Clock(datetime):` (стр. 731)
- `def test_daily_cron_extends_earlier_wakeup_with_two_visits.Clock.now(cls, tz=None):` (стр. 733)

### backend/tests/test_deposit.py (669 строк)

Классы и функции (29):

- `def build_init_data(telegram_id: str) -> str:` (стр. 30)
- `class DepositTests(unittest.TestCase):` (стр. 35)
- `def DepositTests.setUp(self) -> None:` (стр. 39)
- `def DepositTests.tearDown(self) -> None:` (стр. 64)
- `def DepositTests._set_staff_telegram_ids(self) -> None:` (стр. 81)
- `def DepositTests._auth_headers(token: str) -> dict[str, str]:` (стр. 97)
- `def DepositTests._create_client(self) -> str:` (стр. 100)
- `def DepositTests._activate_deposit(self, client_id: str, monthly: int=4000, **plan_fields) -> None:` (стр. 118)
- `def DepositTests._topup(self, client_id: str, amount: float=4000.0) -> None:` (стр. 128)
- `def DepositTests._record_wash(self, client_id: str, price: float=1000.0, car: str='BMW', plate: str='M001AA', service_id: str='') -> None:` (стр. 136)
- `def DepositTests._overview(self, client_id: str) -> dict:` (стр. 151)
- `def DepositTests.test_activate_and_topup_and_balance(self) -> None:` (стр. 163)
- `def DepositTests.test_credit_wash_deducts_and_no_immediate_piggy_deposit(self) -> None:` (стр. 182)
- `def DepositTests.test_settle_month_returns_wash_total_to_piggy_bank(self) -> None:` (стр. 221)
- `def DepositTests.test_settle_month_replays_custom_service_settings(self) -> None:` (стр. 279)
- `def DepositTests.test_settle_month_twice_is_rejected(self) -> None:` (стр. 321)
- `def DepositTests.test_wash_requires_active_deposit(self) -> None:` (стр. 342)
- `def DepositTests.test_topup_requires_active_deposit(self) -> None:` (стр. 351)
- `def DepositTests.test_export_excel(self) -> None:` (стр. 360)
- `def DepositTests.test_export_all(self) -> None:` (стр. 376)
- `def DepositTests.test_overview_allowed_for_admin(self) -> None:` (стр. 390)
- `def DepositTests.test_activate_deposit_as_admin(self) -> None:` (стр. 400)
- `def DepositTests.test_settle_month_allowed_for_admin(self) -> None:` (стр. 418)
- `def DepositTests.test_settle_refunds_only_actual_debits(self) -> None:` (стр. 437)
- `def DepositTests.test_closed_month_retains_subscription_and_limit_after_plan_edit(self) -> None:` (стр. 469)
- `def DepositTests.test_per_wash_plan_charges_tariff_and_no_refund_at_settle(self) -> None:` (стр. 483)
- `def DepositTests.test_washes_plan_charges_full_price_and_refunds_only_covered(self) -> None:` (стр. 537)
- `def DepositTests.test_washes_plan_carryover_from_previous_month(self) -> None:` (стр. 608)
- `def DepositTests.test_deposit_export_telegram_endpoints_reachable(self) -> None:` (стр. 647)

### backend/tests/test_deposit_guards.py (314 строк)

Классы и функции (18):

- `def build_init_data(telegram_id: str) -> str:` (стр. 27)
- `class DepositGuardTests(unittest.TestCase):` (стр. 31)
- `def DepositGuardTests.setUp(self) -> None:` (стр. 34)
- `def DepositGuardTests.tearDown(self) -> None:` (стр. 57)
- `def DepositGuardTests.shutdown_app(self) -> None:` (стр. 67)
- `def DepositGuardTests.restart_app(self) -> None:` (стр. 76)
- `def DepositGuardTests._set_owner_telegram_id(self) -> None:` (стр. 85)
- `def DepositGuardTests._create_client(self) -> str:` (стр. 97)
- `def DepositGuardTests._activate(self, client_id: str, monthly: int=4000) -> None:` (стр. 115)
- `def DepositGuardTests._txn_count(self, op_key: str) -> int:` (стр. 123)
- `def DepositGuardTests.test_topup_double_submit_single_txn(self) -> None:` (стр. 139)
- `def DepositGuardTests.test_adjust_double_submit_single_txn(self) -> None:` (стр. 160)
- `def DepositGuardTests.test_settle_double_sequential_400_and_quantized(self) -> None:` (стр. 174)
- `def DepositGuardTests.test_legacy_floats_convert_applied(self) -> None:` (стр. 209)
- `def DepositGuardTests.test_nan_defers_numeric_migration(self) -> None:` (стр. 244)
- `def DepositGuardTests.test_registry_contains_deposit_migrations(self) -> None:` (стр. 266)
- `def test_closed_month_snapshot_upgrade_on_existing_baseline(tmp_path):` (стр. 274)
- `def test_closed_month_snapshot_upgrade_on_existing_baseline.unexpected_baseline():` (стр. 292)

### backend/tests/test_deposit_queries.py (145 строк)

Классы и функции (6):

- `def deposits(monkeypatch, tmp_path):` (стр. 12)
- `def deposits.capture(conn, cursor, statement, params, context, many):` (стр. 72)
- `def test_list_does_not_query_per_client_and_keeps_cents(deposits):` (стр. 81)
- `def test_list_does_not_query_per_client_and_keeps_cents.summary():` (стр. 84)
- `def test_overview_groups_charges_and_respects_closed_months(deposits, plan, payable):` (стр. 115)
- `def test_overview_closed_month_without_operations_uses_snapshot(deposits):` (стр. 135)

### backend/tests/test_desktop_storage.py (203 строк)

Классы и функции (14):

- `def test_build_cli_redirects_russian_output_as_utf8(tmp_path):` (стр. 12)
- `def storage(tmp_path, monkeypatch):` (стр. 27)
- `def make_crm(db_file, initial_start='2030-01-03T08:00:00'):` (стр. 42)
- `def test_separate_unpackings_resolve_to_one_database_and_uploads(storage, tmp_path, monkeypatch):` (стр. 53)
- `def test_rejects_missing_database_after_successful_install(storage, tmp_path):` (стр. 72)
- `def test_explicit_folder_and_external_database_take_precedence(storage, tmp_path, monkeypatch):` (стр. 80)
- `def test_legacy_or_unwritable_paths_never_start_with_empty_database(storage, tmp_path, monkeypatch):` (стр. 94)
- `def test_legacy_or_unwritable_paths_never_start_with_empty_database.denied(**_kwargs):` (стр. 106)
- `def test_explicit_sqlite_missing_or_truncated_never_reinitialized(storage, tmp_path, monkeypatch, placeholder):` (стр. 116)
- `def test_whole_database_directory_missing_after_first_run(storage, tmp_path, monkeypatch):` (стр. 131)
- `def test_unpaired_sqlite_files_prevent_silent_recreation(storage, tmp_path, suffix):` (стр. 144)
- `def test_server_database_does_not_require_local_sqlite(storage, tmp_path, monkeypatch):` (стр. 155)
- `def test_different_nonempty_database_never_reinitialized(storage, tmp_path, replacement):` (стр. 165)
- `def test_disappearing_external_directory_uses_program_marker(storage, tmp_path, monkeypatch):` (стр. 193)

### backend/tests/test_double_booking.py (165 строк)

Классы и функции (12):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class DoubleBookingTests(unittest.TestCase):` (стр. 28)
- `def DoubleBookingTests.setUp(self) -> None:` (стр. 31)
- `def DoubleBookingTests.tearDown(self) -> None:` (стр. 50)
- `def DoubleBookingTests.shutdown_app(self) -> None:` (стр. 56)
- `def DoubleBookingTests.restart_app(self) -> None:` (стр. 65)
- `def DoubleBookingTests._set_staff_telegram_ids(self) -> None:` (стр. 74)
- `def DoubleBookingTests.next_active_date() -> str:` (стр. 88)
- `def DoubleBookingTests.booking_payload(self, phone: str, worker_id: str, worker_name: str) -> dict:` (стр. 96)
- `def DoubleBookingTests.test_sequential_double_booking_same_box_rejected(self) -> None:` (стр. 115)
- `def DoubleBookingTests.test_concurrent_double_booking_same_box_single_winner(self) -> None:` (стр. 133)
- `def DoubleBookingTests.test_concurrent_double_booking_same_box_single_winner.worker(phone: str, worker_id: str, worker_name: str) -> None:` (стр. 138)

### backend/tests/test_error_notifier.py (188 строк)

Роуты (2):

```
  `GET /boom` -> `test_unhandled_route_exception_returns_500_and_notifies._boom` (декоратор: стр. 152)
  `GET /missing` -> `test_http_exception_does_not_notify._missing` (декоратор: стр. 177)
```

Классы и функции (14):

- `def enable_test_notifier(monkeypatch):` (стр. 27)
- `def _transport(chats=('111', '222')):` (стр. 34)
- `def _raised_value_error(message: str='boom') -> ValueError:` (стр. 43)
- `def test_notify_exception_sends_to_all_owners_with_context() -> None:` (стр. 50)
- `def test_identical_error_suppressed_by_cooldown() -> None:` (стр. 63)
- `def test_different_message_same_site_not_suppressed() -> None:` (стр. 72)
- `def test_hourly_budget_blocks_extra_messages(monkeypatch) -> None:` (стр. 80)
- `def test_disabled_env_disables_sending(monkeypatch) -> None:` (стр. 90)
- `def test_logging_handler_forwards_errors_and_dedups() -> None:` (стр. 98)
- `def test_install_is_idempotent_across_module_reloads() -> None:` (стр. 127)
- `def test_unhandled_route_exception_returns_500_and_notifies() -> None:` (стр. 147)
- `def test_unhandled_route_exception_returns_500_and_notifies._boom() -> dict:` (стр. 153)
- `def test_http_exception_does_not_notify() -> None:` (стр. 172)
- `def test_http_exception_does_not_notify._missing() -> dict:` (стр. 178)

### backend/tests/test_export_consistency.py (233 строк)

Классы и функции (12):

- `def parse_money(value):` (стр. 22)
- `def check_period(crm, monkeypatch):` (стр. 28)
- `def check_period.render(data):` (стр. 34)
- `def check_period.verify(start, end, profit, materials):` (стр. 40)
- `def test_reports_follow_booking_after_override_move_and_delete(crm, check_period):` (стр. 61)
- `def test_reports_keep_historical_norm_without_stock_write_off(crm, check_period):` (стр. 84)
- `def test_deposit_export_filters_calendar_dates_but_keeps_all_time_balance(crm):` (стр. 95)
- `def test_earnings_and_exports_use_same_branch_clock(crm, monkeypatch, zone, expected):` (стр. 134)
- `def test_dynamic_export_routes_and_telegram_status(crm, monkeypatch, kind):` (стр. 163)
- `def test_dynamic_export_routes_and_telegram_status.send(chat, *, file_name, content, mime_type, caption):` (стр. 174)
- `def test_manual_summary_reports_real_transport_error(crm, monkeypatch):` (стр. 220)
- `def test_manual_summary_reports_real_transport_error.send(*args, **kwargs):` (стр. 225)

### backend/tests/test_finance_batch3.py (30 строк)

Классы и функции (3):

- `def test_salary_proration_day_month_leap_and_cross_month() -> None:` (стр. 10)
- `def test_all_salary_base_is_only_current_calendar_month() -> None:` (стр. 17)
- `def test_invalid_query_dates_are_rejected(value: str) -> None:` (стр. 28)

### backend/tests/test_finance_calculations.py (25 строк)

Классы и функции (3):

- `def test_money_rounds_half_up_without_binary_float_error() -> None:` (стр. 10)
- `def test_prorating_handles_leap_year_and_cross_month() -> None:` (стр. 15)
- `def test_strict_dates_and_range() -> None:` (стр. 20)

### backend/tests/test_finance_edit.py (384 строк)

Классы и функции (30):

- `class FinanceEditTestBase(unittest.TestCase):` (стр. 23)
- `def FinanceEditTestBase.setUp(self) -> None:` (стр. 26)
- `def FinanceEditTestBase.tearDown(self) -> None:` (стр. 50)
- `def FinanceEditTestBase._login_staff(self, login: str, password: str) -> str:` (стр. 67)
- `def FinanceEditTestBase._disable_owner_two_factor(self) -> None:` (стр. 75)
- `def FinanceEditTestBase._auth_headers(token: str) -> dict[str, str]:` (стр. 86)
- `def FinanceEditTestBase._login_client(self, name: str='Алиса Иванова', phone: str='+7 (999) 111-22-33') -> str:` (стр. 89)
- `def FinanceEditTestBase._create_worker_and_login(self, login: str='testworker', password: str='workerpass', role: str='worker') -> str:` (стр. 107)
- `def FinanceEditTestBase._valid_expense_payload(self, **overrides) -> dict:` (стр. 129)
- `def FinanceEditTestBase._create_expense(self, **overrides) -> dict:` (стр. 140)
- `def FinanceEditTestBase._valid_income_payload(self, **overrides) -> dict:` (стр. 151)
- `def FinanceEditTestBase._create_income(self, **overrides) -> dict:` (стр. 161)
- `class PatchExpenseTests(FinanceEditTestBase):` (стр. 177)
- `def PatchExpenseTests.test_patch_expense_updates_only_provided_fields(self) -> None:` (стр. 180)
- `def PatchExpenseTests.test_patch_expense_returns_404_for_unknown_id(self) -> None:` (стр. 202)
- `def PatchExpenseTests.test_patch_expense_returns_422_for_empty_body(self) -> None:` (стр. 211)
- `def PatchExpenseTests.test_patch_expense_returns_422_for_negative_amount(self) -> None:` (стр. 221)
- `def PatchExpenseTests.test_patch_expense_returns_422_for_invalid_date_format(self) -> None:` (стр. 231)
- `def PatchExpenseTests.test_patch_expense_returns_422_for_whitespace_title(self) -> None:` (стр. 241)
- `def PatchExpenseTests.test_patch_expense_returns_403_for_worker_role(self) -> None:` (стр. 251)
- `def PatchExpenseTests.test_patch_expense_returns_403_for_client_role(self) -> None:` (стр. 264)
- `class PatchIncomeTests(FinanceEditTestBase):` (стр. 280)
- `def PatchIncomeTests.test_patch_income_updates_only_provided_fields(self) -> None:` (стр. 283)
- `def PatchIncomeTests.test_patch_income_returns_404_for_unknown_id(self) -> None:` (стр. 303)
- `def PatchIncomeTests.test_patch_income_returns_422_for_empty_body(self) -> None:` (стр. 312)
- `def PatchIncomeTests.test_patch_income_returns_422_for_negative_amount(self) -> None:` (стр. 322)
- `def PatchIncomeTests.test_patch_income_returns_422_for_whitespace_source(self) -> None:` (стр. 332)
- `def PatchIncomeTests.test_patch_income_clears_note_when_null_passed(self) -> None:` (стр. 342)
- `def PatchIncomeTests.test_patch_income_returns_403_for_accountant_role(self) -> None:` (стр. 356)
- `def PatchIncomeTests.test_patch_income_returns_403_for_worker_role(self) -> None:` (стр. 369)

### backend/tests/test_finance_integration_batch3.py (159 строк)

Классы и функции (9):

- `def _expense(**overrides) -> Expense:` (стр. 14)
- `def db() -> Session:` (стр. 29)
- `def _linked(db: Session, expense_id: str='expense-1') -> PiggyBankTransaction | None:` (стр. 37)
- `def test_expense_create_and_updates_stay_linked_to_piggy(db: Session) -> None:` (стр. 45)
- `def test_resource_group_out_deletes_and_back_in_recreates_link(db: Session) -> None:` (стр. 73)
- `def test_expense_and_piggy_changes_roll_back_atomically(db: Session) -> None:` (стр. 90)
- `def test_ambiguous_legacy_backfill_remains_unlinked(db: Session) -> None:` (стр. 100)
- `def test_owner_and_worker_salary_base_use_identical_period_calculation() -> None:` (стр. 138)
- `def test_duplicate_attendance_same_business_day_counts_once() -> None:` (стр. 148)

### backend/tests/test_finance_migration.py (29 строк)

Классы и функции (4):

- `def migration_engine():` (стр. 8)
- `def test_finance_migration_preflight_is_non_destructive(migration_engine) -> None:` (стр. 16)
- `def test_finance_migration_refuses_live_sqlite_apply(migration_engine) -> None:` (стр. 21)
- `def test_finance_migration_dry_run_is_repeatable(migration_engine) -> None:` (стр. 26)

### backend/tests/test_fractional_money.py (123 строк)

Классы и функции (10):

- `def build_init_data(telegram_id: str) -> str:` (стр. 22)
- `class FractionalMoneyTests(unittest.TestCase):` (стр. 26)
- `def FractionalMoneyTests.setUp(self) -> None:` (стр. 30)
- `def FractionalMoneyTests.tearDown(self) -> None:` (стр. 50)
- `def FractionalMoneyTests.shutdown_app(self) -> None:` (стр. 56)
- `def FractionalMoneyTests.restart_app(self) -> None:` (стр. 65)
- `def FractionalMoneyTests._set_staff_telegram_ids(self) -> None:` (стр. 74)
- `def FractionalMoneyTests.test_fractional_bonus_rejected_with_422(self) -> None:` (стр. 88)
- `def FractionalMoneyTests.test_whole_bonus_flows_through_salary_detail(self) -> None:` (стр. 96)
- `def FractionalMoneyTests.test_fractional_payout_rejected_with_422(self) -> None:` (стр. 113)

### backend/tests/test_google_calendar.py (558 строк)

Классы и функции (48):

- `def settings(monkeypatch):` (стр. 13)
- `class _Row:` (стр. 25)
- `def _Row.__init__(self, key, value):` (стр. 26)
- `class _FakeDb:` (стр. 31)
- `def _FakeDb.__init__(self):` (стр. 34)
- `def _FakeDb.get(self, model, key):` (стр. 37)
- `def _FakeDb.add(self, row):` (стр. 40)
- `def _FakeDb.delete(self, row):` (стр. 43)
- `def _FakeDb.flush(self):` (стр. 46)
- `class _FakeAppSetting:` (стр. 50)
- `def _FakeAppSetting.__init__(self, key, value):` (стр. 51)
- `def fake_db():` (стр. 57)
- `def patch_appsetting(monkeypatch):` (стр. 62)
- `def test_is_configured_requires_both_credentials(settings):` (стр. 70)
- `def test_save_load_clear_tokens(fake_db):` (стр. 78)
- `def test_load_tokens_ignores_non_dict(fake_db):` (стр. 86)
- `def test_credentials_save_load_clear(fake_db):` (стр. 91)
- `def test_load_credentials_ignores_non_dict(fake_db):` (стр. 103)
- `def test_is_configured_with_db_credentials(fake_db):` (стр. 110)
- `def test_build_auth_url_uses_db_credentials(fake_db, settings):` (стр. 123)
- `def test_exchange_code_uses_db_credentials(fake_db, settings):` (стр. 140)
- `def test_booking_event_body_uses_timezone_and_duration(settings):` (стр. 160)
- `def test_booking_event_body_marks_google_source_label(settings):` (стр. 187)
- `def test_sync_noop_when_unconfigured(fake_db):` (стр. 206)
- `def test_sync_noop_without_tokens(fake_db, settings):` (стр. 216)
- `def test_sync_insert_saves_event_id(fake_db, settings):` (стр. 223)
- `def test_sync_patch_existing_event(fake_db, settings):` (стр. 251)
- `def test_sync_delete_removes_event(fake_db, settings):` (стр. 276)
- `def test_sync_cancelled_without_event_is_noop(fake_db, settings):` (стр. 289)
- `def test_sync_errors_are_caught(fake_db, settings):` (стр. 301)
- `def test_build_auth_url_returns_consent_url(settings):` (стр. 324)
- `def test_exchange_code_returns_tokens(settings):` (стр. 331)
- `def _connect_second_person(fake_db):` (стр. 349)
- `def _booking_for_sync(**overrides):` (стр. 365)
- `def test_connections_store_roundtrip(fake_db):` (стр. 385)
- `def test_legacy_tokens_migrate_into_first_connection(fake_db):` (стр. 401)
- `def test_sync_fans_out_to_all_calendars(fake_db, settings):` (стр. 416)
- `def test_sync_patch_uses_legacy_event_id_for_first_calendar(fake_db, settings):` (стр. 435)
- `def test_sync_patch_uses_legacy_event_id_for_first_calendar.fake_request(db, settings_, method, path, **kwargs):` (стр. 451)
- `def test_delete_removes_events_from_all_calendars(fake_db, settings):` (стр. 466)
- `def test_one_broken_calendar_does_not_block_others(fake_db, settings):` (стр. 488)
- `def test_one_broken_calendar_does_not_block_others.flaky_request(db, settings_, method, path, **kwargs):` (стр. 492)
- `def test_pull_aggregates_from_all_calendars(fake_db, settings):` (стр. 505)
- `def test_pull_aggregates_from_all_calendars.fake_request(db, settings_, method, path, *, params=None, body=None, conn=None, _retried=False):` (стр. 508)
- `def test_pull_aggregates_from_all_calendars.apply_event(db, settings_, item, result):` (стр. 514)
- `def test_pull_skipped_without_connections(fake_db, settings):` (стр. 529)
- `def test_invites_create_consume_clear(fake_db):` (стр. 535)
- `def test_extract_account_email_from_id_token():` (стр. 548)

### backend/tests/test_google_calendar_api.py (668 строк)

Классы и функции (26):

- `class GoogleCalendarApiTests(unittest.TestCase):` (стр. 21)
- `def GoogleCalendarApiTests.setUp(self) -> None:` (стр. 22)
- `def GoogleCalendarApiTests.tearDown(self) -> None:` (стр. 56)
- `def GoogleCalendarApiTests.login_owner(self) -> str:` (стр. 83)
- `def GoogleCalendarApiTests.auth_headers(self, init_data: str) -> dict[str, str]:` (стр. 125)
- `def GoogleCalendarApiTests.telegram_bot_token(self) -> str:` (стр. 128)
- `def GoogleCalendarApiTests.test_auth_url_requires_owner(self) -> None:` (стр. 131)
- `def GoogleCalendarApiTests.test_auth_url_returns_consent_link(self) -> None:` (стр. 135)
- `def GoogleCalendarApiTests.test_status_reports_env_source_when_configured(self) -> None:` (стр. 146)
- `def GoogleCalendarApiTests.test_put_credentials_saves_and_auth_url_uses_db_creds(self) -> None:` (стр. 158)
- `def GoogleCalendarApiTests.test_delete_credentials_restores_env_source(self) -> None:` (стр. 193)
- `def GoogleCalendarApiTests.test_credentials_endpoints_require_owner(self) -> None:` (стр. 212)
- `def GoogleCalendarApiTests.test_put_credentials_rejects_empty(self) -> None:` (стр. 223)
- `def GoogleCalendarApiTests.test_callback_exchanges_code_and_enables_integration(self) -> None:` (стр. 233)
- `def GoogleCalendarApiTests.test_callback_rejects_wrong_state(self) -> None:` (стр. 280)
- `def GoogleCalendarApiTests.test_callback_returns_html_page_for_browser(self) -> None:` (стр. 289)
- `def GoogleCalendarApiTests.test_disconnect_clears_tokens_and_flag(self) -> None:` (стр. 328)
- `def GoogleCalendarApiTests.test_invite_flow_connects_second_person(self) -> None:` (стр. 365)
- `def GoogleCalendarApiTests.test_delete_single_connection_keeps_others(self) -> None:` (стр. 439)
- `def GoogleCalendarApiTests.test_delete_single_connection_keeps_others.connect_via(label: str) -> None:` (стр. 443)
- `def GoogleCalendarApiTests.test_create_booking_calls_google_sync(self) -> None:` (стр. 513)
- `def GoogleCalendarApiTests.test_sync_endpoint_requires_owner(self) -> None:` (стр. 571)
- `def GoogleCalendarApiTests.test_sync_endpoint_returns_pull_stats(self) -> None:` (стр. 575)
- `def GoogleCalendarApiTests.test_create_booking_sets_source_for_client_role(self) -> None:` (стр. 607)
- `def GoogleCalendarApiTests.test_exchange_code_normalizes_google_response(self) -> None:` (стр. 631)
- `def GoogleCalendarApiTests.test_load_tokens_normalizes_legacy_access_token_key(self) -> None:` (стр. 654)

### backend/tests/test_google_calendar_pull.py (1302 строк)

Классы и функции (39):

- `def _event(event_id: str, *, start: str='2026-08-13T10:30:00+03:00', end: str='2026-08-13T11:15:00+03:00', summary: str='Мойка', description: str | None='Клиент: Иван\nТелефон: +7 999 123-45-67', crm_booking_id: str | None=None, cancelled: bool=False, updated: str | None=None) -> dict:` (стр. 19)
- `class GoogleCalendarPullTests(unittest.TestCase):` (стр. 45)
- `def GoogleCalendarPullTests.setUp(self) -> None:` (стр. 46)
- `def GoogleCalendarPullTests.tearDown(self) -> None:` (стр. 82)
- `def GoogleCalendarPullTests.session(self):` (стр. 106)
- `def GoogleCalendarPullTests._save_tokens(self) -> None:` (стр. 111)
- `def GoogleCalendarPullTests._patch_calendar_request(self, pages: list) -> patch:` (стр. 118)
- `def GoogleCalendarPullTests._patch_calendar_request.fake_calendar_request(db, settings, method, path, *, params=None, body=None, _retried=False, conn=None):` (стр. 127)
- `def GoogleCalendarPullTests._stored_sync_token(self, db) -> str | None:` (стр. 137)
- `def GoogleCalendarPullTests.test_pull_skipped_without_tokens(self) -> None:` (стр. 144)
- `def GoogleCalendarPullTests.test_pull_creates_booking_and_client_from_new_event(self) -> None:` (стр. 153)
- `def GoogleCalendarPullTests.test_pull_updates_booking_time_by_crm_booking_id(self) -> None:` (стр. 198)
- `def GoogleCalendarPullTests.test_pull_cancels_booking_when_event_deleted(self) -> None:` (стр. 252)
- `def GoogleCalendarPullTests.test_pull_updates_existing_booking_without_crm_link(self) -> None:` (стр. 291)
- `def GoogleCalendarPullTests.test_pull_passes_sync_token_on_next_run(self) -> None:` (стр. 335)
- `def GoogleCalendarPullTests.test_pull_passes_sync_token_on_next_run.fake_second(db, settings, method, path, *, params=None, body=None, _retried=False, conn=None):` (стр. 347)
- `def GoogleCalendarPullTests.test_pull_full_rescan_when_sync_token_expired(self) -> None:` (стр. 363)
- `def GoogleCalendarPullTests.test_pull_full_rescan_when_sync_token_expired.fake_rescan(db, settings, method, path, *, params=None, body=None, _retried=False, conn=None):` (стр. 373)
- `def GoogleCalendarPullTests.test_pull_skips_foreign_event_with_wrong_crm_link(self) -> None:` (стр. 396)
- `def GoogleCalendarPullTests.test_pull_reports_auth_failed_with_google_details(self) -> None:` (стр. 447)
- `def GoogleCalendarPullTests.test_pull_reports_auth_failed_with_raw_details(self) -> None:` (стр. 474)
- `def GoogleCalendarPullTests.test_pull_parses_scrambled_description(self) -> None:` (стр. 490)
- `def GoogleCalendarPullTests.test_pull_parses_latin_brand_and_short_plate(self) -> None:` (стр. 540)
- `def GoogleCalendarPullTests.test_pull_keeps_strict_format_priority(self) -> None:` (стр. 577)
- `def GoogleCalendarPullTests.test_sync_creates_event_for_admin_review_booking(self) -> None:` (стр. 617)
- `def GoogleCalendarPullTests.test_sync_skips_deleted_status(self) -> None:` (стр. 658)
- `def GoogleCalendarPullTests.test_pull_parses_free_form_booking(self) -> None:` (стр. 697)
- `def GoogleCalendarPullTests.test_pull_falls_back_to_free_text_slice_for_service(self) -> None:` (стр. 746)
- `def GoogleCalendarPullTests.test_pull_does_not_duplicate_existing_booking(self) -> None:` (стр. 782)
- `def GoogleCalendarPullTests.test_pull_links_booking_to_existing_client(self) -> None:` (стр. 832)
- `def GoogleCalendarPullTests.test_pull_parses_rare_name_before_phone(self) -> None:` (стр. 872)
- `def GoogleCalendarPullTests.test_pull_parses_rare_name_after_phone(self) -> None:` (стр. 913)
- `def GoogleCalendarPullTests.test_pull_does_not_steal_service_word_as_name(self) -> None:` (стр. 949)
- `def GoogleCalendarPullTests.test_pull_transfers_google_edits_to_booking(self) -> None:` (стр. 987)
- `def GoogleCalendarPullTests.test_pull_does_not_overwrite_newer_crm_edit(self) -> None:` (стр. 1062)
- `def GoogleCalendarPullTests.test_pull_transfers_free_text_car_plate_to_existing_booking(self) -> None:` (стр. 1128)
- `def GoogleCalendarPullTests.test_pull_does_not_use_plate_letters_as_name(self) -> None:` (стр. 1198)
- `def GoogleCalendarPullTests.test_pull_parses_foreign_plate(self) -> None:` (стр. 1233)
- `def GoogleCalendarPullTests.test_pull_parses_new_chinese_brand(self) -> None:` (стр. 1267)

### backend/tests/test_google_calendar_queries.py (114 строк)

Классы и функции (7):

- `def store(monkeypatch, tmp_path):` (стр. 13)
- `def store.capture(conn, cursor, statement, params, context, many):` (стр. 27)
- `def _booking(models, key, year):` (стр. 41)
- `def _event(key):` (стр. 51)
- `def test_catalog_and_secondary_ids_loaded_once_and_refreshed_per_page(store):` (стр. 58)
- `def test_catalog_and_secondary_ids_loaded_once_and_refreshed_per_page.fetch(*args, params, **kwargs):` (стр. 67)
- `def test_primary_events_skip_unneeded_queries_for_cancel_and_stale_update(store):` (стр. 96)

### backend/tests/test_html_and_headers.py (139 строк)

Классы и функции (18):

- `def test_bot_db_content_is_html_escaped(monkeypatch) -> None:` (стр. 17)
- `class _SessionContext:` (стр. 29)
- `def _SessionContext.__init__(self, value) -> None:` (стр. 30)
- `def _SessionContext.__enter__(self):` (стр. 33)
- `def _SessionContext.__exit__(self, *args):` (стр. 36)
- `class _Db:` (стр. 40)
- `def _Db.__init__(self, value) -> None:` (стр. 41)
- `def _Db.get(self, model, key):` (стр. 44)
- `def request(path: str='/api/test', scheme: str='http') -> Request:` (стр. 48)
- `def test_global_security_headers_and_sensitive_no_store() -> None:` (стр. 52)
- `async def _response():` (стр. 62)
- `def asset_client(directory) -> TestClient:` (стр. 66)
- `def test_frontend_asset_gzip_and_cache_validators(tmp_path) -> None:` (стр. 70)
- `def test_frontend_assets_support_builds_without_gzip(tmp_path) -> None:` (стр. 100)
- `def test_upload_cache_policy_is_not_overwritten() -> None:` (стр. 109)
- `async def test_upload_cache_policy_is_not_overwritten.immutable():` (стр. 110)
- `def test_ascii_json_response_keeps_cyrillic_ascii_only() -> None:` (стр. 117)
- `def test_validation_error_handler_returns_ascii_json() -> None:` (стр. 127)

### backend/tests/test_idor_matrix.py (371 строк)

Классы и функции (23):

- `def build_init_data(telegram_id: str) -> str:` (стр. 33)
- `class IdorMatrixTests(unittest.TestCase):` (стр. 37)
- `def IdorMatrixTests.setUp(self) -> None:` (стр. 46)
- `def IdorMatrixTests.tearDown(self) -> None:` (стр. 73)
- `def IdorMatrixTests.shutdown_app(self) -> None:` (стр. 83)
- `def IdorMatrixTests.restart_app(self) -> None:` (стр. 92)
- `def IdorMatrixTests._set_staff_telegram_ids(self) -> None:` (стр. 101)
- `def IdorMatrixTests._ensure_accountant(self) -> None:` (стр. 120)
- `def IdorMatrixTests.next_active_date() -> str:` (стр. 148)
- `def IdorMatrixTests.register_client(self, tg_id: str, phone: str, name: str) -> str:` (стр. 156)
- `def IdorMatrixTests.admin_create_booking(self, client_id: str='', client_name: str='Matrix Client', client_phone: str='+7 (999) 111-22-33', time: str='10:00', status: str='scheduled', workers: list | None=None) -> dict:` (стр. 175)
- `def IdorMatrixTests.test_client_cannot_delete_foreign_booking(self) -> None:` (стр. 210)
- `def IdorMatrixTests.test_client_can_delete_own_booking(self) -> None:` (стр. 220)
- `def IdorMatrixTests.test_worker_cannot_delete_booking(self) -> None:` (стр. 229)
- `def IdorMatrixTests.test_accountant_cannot_delete_booking(self) -> None:` (стр. 237)
- `def IdorMatrixTests.test_stranger_worker_cannot_patch_booking(self) -> None:` (стр. 248)
- `def IdorMatrixTests.test_accountant_cannot_patch_booking(self) -> None:` (стр. 260)
- `def IdorMatrixTests.test_client_isolated_from_owner_money_split(self) -> None:` (стр. 272)
- `def IdorMatrixTests.test_worker_cannot_read_owner_salary_detail(self) -> None:` (стр. 282)
- `def IdorMatrixTests.test_worker_salary_detail_is_actor_bound(self) -> None:` (стр. 289)
- `def IdorMatrixTests.test_inspection_photo_role_gate(self) -> None:` (стр. 298)
- `def IdorMatrixTests.test_upload_download_is_public_FINDING(self) -> None:` (стр. 315)
- `def IdorMatrixTests.test_client_card_and_delete_client_role_gate(self) -> None:` (стр. 349)

### backend/tests/test_idor_spot.py (175 строк)

Классы и функции (13):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class IdorSpotTests(unittest.TestCase):` (стр. 28)
- `def IdorSpotTests.setUp(self) -> None:` (стр. 34)
- `def IdorSpotTests.tearDown(self) -> None:` (стр. 56)
- `def IdorSpotTests.shutdown_app(self) -> None:` (стр. 62)
- `def IdorSpotTests.restart_app(self) -> None:` (стр. 71)
- `def IdorSpotTests._set_staff_telegram_ids(self) -> None:` (стр. 80)
- `def IdorSpotTests.next_active_date() -> str:` (стр. 100)
- `def IdorSpotTests.create_booking_for(self, worker_id: str, worker_name: str) -> dict:` (стр. 108)
- `def IdorSpotTests.test_debug_db_requires_owner(self) -> None:` (стр. 133)
- `def IdorSpotTests.test_stranger_worker_cannot_patch_booking(self) -> None:` (стр. 142)
- `def IdorSpotTests.test_assigned_worker_can_patch_own_booking(self) -> None:` (стр. 151)
- `def IdorSpotTests.test_client_isolated_from_staff_routes(self) -> None:` (стр. 160)

### backend/tests/test_income_endpoints.py (230 строк)

Классы и функции (15):

- `class IncomeEndpointTests(unittest.TestCase):` (стр. 25)
- `def IncomeEndpointTests.setUp(self) -> None:` (стр. 28)
- `def IncomeEndpointTests.tearDown(self) -> None:` (стр. 53)
- `def IncomeEndpointTests._login_staff(self, login: str, password: str) -> str:` (стр. 70)
- `def IncomeEndpointTests._disable_owner_two_factor(self) -> None:` (стр. 78)
- `def IncomeEndpointTests._auth_headers(token: str) -> dict[str, str]:` (стр. 89)
- `def IncomeEndpointTests._valid_income_payload(self, **overrides) -> dict:` (стр. 92)
- `def IncomeEndpointTests.test_get_incomes_returns_200_with_empty_list_when_no_records(self) -> None:` (стр. 106)
- `def IncomeEndpointTests.test_post_income_with_valid_data_returns_201(self) -> None:` (стр. 120)
- `def IncomeEndpointTests.test_post_income_with_amount_zero_returns_422(self) -> None:` (стр. 141)
- `def IncomeEndpointTests.test_post_income_with_empty_source_returns_422(self) -> None:` (стр. 154)
- `def IncomeEndpointTests.test_post_income_with_whitespace_only_source_returns_422(self) -> None:` (стр. 167)
- `def IncomeEndpointTests.test_created_income_appears_in_list(self) -> None:` (стр. 180)
- `def IncomeEndpointTests.test_post_income_with_negative_amount_returns_422(self) -> None:` (стр. 202)
- `def IncomeEndpointTests.test_post_income_with_amount_exceeding_max_returns_422(self) -> None:` (стр. 215)

### backend/tests/test_lifespan_shutdown.py (105 строк)

Классы и функции (7):

- `class LifespanShutdownTests(unittest.TestCase):` (стр. 21)
- `def LifespanShutdownTests.setUp(self) -> None:` (стр. 22)
- `def LifespanShutdownTests.tearDown(self) -> None:` (стр. 43)
- `def LifespanShutdownTests.test_lifespan_shutdown_sets_stop_flags(self) -> None:` (стр. 58)
- `def LifespanShutdownTests.test_stop_outbox_worker_noop_when_not_running(self) -> None:` (стр. 67)
- `def LifespanShutdownTests.test_outbox_worker_honours_stop_event(self) -> None:` (стр. 73)
- `def LifespanShutdownTests.test_google_loop_honours_stop_event(self) -> None:` (стр. 87)

### backend/tests/test_migrations_runner.py (411 строк)

Классы и функции (30):

- `def make_engine(path: Path):` (стр. 28)
- `class RunnerUnitTests(unittest.TestCase):` (стр. 37)
- `def RunnerUnitTests.setUp(self) -> None:` (стр. 38)
- `def RunnerUnitTests.tearDown(self) -> None:` (стр. 46)
- `def RunnerUnitTests.test_inbox_privacy_is_applied_when_creating_postgresql_tables(self) -> None:` (стр. 61)
- `def RunnerUnitTests.test_inbox_privacy_is_applied_when_creating_postgresql_tables.statements(url: str) -> str:` (стр. 66)
- `def RunnerUnitTests.test_inbox_privacy_is_applied_when_creating_postgresql_tables.statements.record(statement, *args, **kwargs):` (стр. 69)
- `def RunnerUnitTests.test_baseline_applies_once_then_skips(self) -> None:` (стр. 87)
- `def RunnerUnitTests.test_error_propagates_and_version_not_recorded(self) -> None:` (стр. 105)
- `def RunnerUnitTests.test_error_propagates_and_version_not_recorded.boom() -> None:` (стр. 111)
- `def RunnerUnitTests.test_concurrent_startups_serialized(self) -> None:` (стр. 123)
- `def RunnerUnitTests.test_concurrent_startups_serialized.slow() -> None:` (стр. 130)
- `def RunnerUnitTests.test_concurrent_startups_serialized.target() -> None:` (стр. 134)
- `def RunnerUnitTests.test_shared_sqlite_uses_the_open_database_directory_for_locking(self) -> None:` (стр. 150)
- `def RunnerUnitTests.test_long_migration_keeps_its_lock_across_clock_jump(self) -> None:` (стр. 175)
- `def RunnerUnitTests.test_stopped_process_releases_migration_lock_without_ten_minute_wait(self) -> None:` (стр. 189)
- `def RunnerUnitTests.test_stale_lock_is_stolen(self) -> None:` (стр. 213)
- `def RunnerUnitTests.test_lock_timeout_is_loud(self) -> None:` (стр. 225)
- `def RunnerUnitTests.test_plan_is_read_only_preflight(self) -> None:` (стр. 235)
- `def RunnerUnitTests.test_plan_creates_no_tables(self) -> None:` (стр. 246)
- `def RunnerUnitTests.test_lock_dir_failure_is_fail_closed(self) -> None:` (стр. 264)
- `def RunnerUnitTests.test_downgrade_refuses_with_restore_pointer(self) -> None:` (стр. 283)
- `class ConfigGateTests(unittest.TestCase):` (стр. 291)
- `def ConfigGateTests.test_strong_env_rejects_demo_seed_flag(self) -> None:` (стр. 297)
- `class SeedGateTests(unittest.TestCase):` (стр. 319)
- `def SeedGateTests.test_production_seed_creates_no_demo_staff(self) -> None:` (стр. 320)
- `class StartupIntegrationTests(unittest.TestCase):` (стр. 355)
- `def StartupIntegrationTests.setUp(self) -> None:` (стр. 356)
- `def StartupIntegrationTests.tearDown(self) -> None:` (стр. 384)
- `def StartupIntegrationTests.test_startup_records_baseline_version(self) -> None:` (стр. 398)

### backend/tests/test_mojibake_repair.py (300 строк)

Классы и функции (26):

- `def build_init_data(telegram_id: str) -> str:` (стр. 29)
- `def as_cp1251_mojibake(text: str) -> str:` (стр. 36)
- `def as_latin1_mojibake(text: str) -> str:` (стр. 41)
- `class StrictRepairUnitTests(unittest.TestCase):` (стр. 45)
- `def StrictRepairUnitTests.test_repairs_cp1251_mojibake(self) -> None:` (стр. 46)
- `def StrictRepairUnitTests.test_repairs_cp1251_mojibake_with_broken_apostrophe(self) -> None:` (стр. 53)
- `def StrictRepairUnitTests.test_repairs_latin1_mojibake(self) -> None:` (стр. 60)
- `def StrictRepairUnitTests.test_repairs_double_mojibake(self) -> None:` (стр. 67)
- `class _TestClientContext:` (стр. 76)
- `def _TestClientContext.__init__(self, app) -> None:` (стр. 79)
- `def _TestClientContext.__enter__(self):` (стр. 84)
- `def _TestClientContext.__exit__(self, *args) -> None:` (стр. 87)
- `class MojibakeEndpointTests(unittest.TestCase):` (стр. 91)
- `def MojibakeEndpointTests.setUp(self) -> None:` (стр. 96)
- `def MojibakeEndpointTests.tearDown(self) -> None:` (стр. 117)
- `def MojibakeEndpointTests.shutdown_app(self) -> None:` (стр. 123)
- `def MojibakeEndpointTests.restart_app(self) -> None:` (стр. 132)
- `def MojibakeEndpointTests._set_staff_telegram_ids(self) -> None:` (стр. 141)
- `def MojibakeEndpointTests.auth_headers(token: str) -> dict[str, str]:` (стр. 158)
- `def MojibakeEndpointTests._break_one_service(self) -> None:` (стр. 161)
- `def MojibakeEndpointTests.test_first_database_request_repairs_without_lifespan(self) -> None:` (стр. 171)
- `def MojibakeEndpointTests.test_scan_and_repair_endpoints(self) -> None:` (стр. 198)
- `def MojibakeEndpointTests.test_repair_requires_owner(self) -> None:` (стр. 253)
- `def test_repairs_ruble_mojibake(self) -> None:` (стр. 272)
- `def test_correct_text_untouched(self) -> None:` (стр. 278)
- `def test_idempotent(self) -> None:` (стр. 296)

### backend/tests/test_money_e2e_chain.py (153 строк)

Классы и функции (9):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class MoneyChainE2ETests(unittest.TestCase):` (стр. 28)
- `def MoneyChainE2ETests.setUp(self) -> None:` (стр. 32)
- `def MoneyChainE2ETests.tearDown(self) -> None:` (стр. 52)
- `def MoneyChainE2ETests.shutdown_app(self) -> None:` (стр. 58)
- `def MoneyChainE2ETests.restart_app(self) -> None:` (стр. 67)
- `def MoneyChainE2ETests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def MoneyChainE2ETests.next_active_date() -> str:` (стр. 91)
- `def MoneyChainE2ETests.test_full_money_chain_reconciles_to_check(self) -> None:` (стр. 99)

### backend/tests/test_money_fixes.py (947 строк)

Классы и функции (44):

- `def build_init_data(telegram_id: str) -> str:` (стр. 33)
- `class MoneyFixTestBase(unittest.TestCase):` (стр. 38)
- `def MoneyFixTestBase.setUp(self) -> None:` (стр. 44)
- `def MoneyFixTestBase.tearDown(self) -> None:` (стр. 76)
- `def MoneyFixTestBase._set_staff_telegram_ids(self) -> None:` (стр. 89)
- `def MoneyFixTestBase._auth_headers(token: str) -> dict[str, str]:` (стр. 105)
- `def MoneyFixTestBase._today() -> str:` (стр. 109)
- `def MoneyFixTestBase._create_client(self) -> tuple[str, str]:` (стр. 117)
- `def MoneyFixTestBase._create_completed_booking(self, *, price: int, workers: list[dict], payment_settled: bool=True) -> str:` (стр. 137)
- `class PayrollAmountValidationTest(MoneyFixTestBase):` (стр. 172)
- `def PayrollAmountValidationTest.test_nan_amount_rejected_with_422(self) -> None:` (стр. 175)
- `def PayrollAmountValidationTest.test_infinite_amount_rejected_with_422(self) -> None:` (стр. 187)
- `def PayrollAmountValidationTest.test_negative_override_earned_rejected_with_422(self) -> None:` (стр. 203)
- `class PiggyWithdrawLinkTest(MoneyFixTestBase):` (стр. 228)
- `def PiggyWithdrawLinkTest.test_editing_withdraw_expense_updates_single_mirror(self) -> None:` (стр. 231)
- `def PiggyWithdrawLinkTest.test_payroll_expense_never_gets_piggy_mirror(self) -> None:` (стр. 289)
- `class PaySalaryBalanceConsistencyTest(MoneyFixTestBase):` (стр. 323)
- `def PaySalaryBalanceConsistencyTest.test_new_balance_matches_screen_after_payout(self) -> None:` (стр. 326)
- `def PaySalaryBalanceConsistencyTest.test_asvc_only_worker_balance_counts_additional_services(self) -> None:` (стр. 372)
- `class PaySalaryIdempotencyTest(MoneyFixTestBase):` (стр. 411)
- `def PaySalaryIdempotencyTest._pay(self, request_key: str | None) -> dict:` (стр. 414)
- `def PaySalaryIdempotencyTest.test_duplicate_request_returns_same_payout(self) -> None:` (стр. 429)
- `def PaySalaryIdempotencyTest.test_different_keys_create_separate_payouts(self) -> None:` (стр. 452)
- `class PayoutViaEntriesCreatesExpenseTest(MoneyFixTestBase):` (стр. 471)
- `def PayoutViaEntriesCreatesExpenseTest.test_payout_entry_creates_expense(self) -> None:` (стр. 474)
- `class ReverseBudgetSyncTest(MoneyFixTestBase):` (стр. 509)
- `def ReverseBudgetSyncTest.test_editing_bonus_expense_updates_payroll_entry(self) -> None:` (стр. 512)
- `def ReverseBudgetSyncTest.test_editing_deduction_income_updates_payroll_entry(self) -> None:` (стр. 555)
- `class EditAdjustmentBudgetSyncTest(MoneyFixTestBase):` (стр. 595)
- `def EditAdjustmentBudgetSyncTest._create_adjustment(self, amount: int) -> str:` (стр. 599)
- `def EditAdjustmentBudgetSyncTest.assert_budget(self, *, expenses: int, incomes: int) -> None:` (стр. 622)
- `def EditAdjustmentBudgetSyncTest.test_negative_adjustment_syncs_income(self) -> None:` (стр. 638)
- `def EditAdjustmentBudgetSyncTest.test_negative_to_positive_adjustment_undoes_income(self) -> None:` (стр. 660)
- `class ComplaintPostingsConsistencyTest(MoneyFixTestBase):` (стр. 674)
- `def ComplaintPostingsConsistencyTest.test_postings_match_complaint_adjusted_split(self) -> None:` (стр. 677)
- `class PayrollEntriesIdempotencyTest(MoneyFixTestBase):` (стр. 793)
- `def PayrollEntriesIdempotencyTest._create(self, request_key: str | None) -> dict:` (стр. 796)
- `def PayrollEntriesIdempotencyTest.test_duplicate_request_creates_single_entry(self) -> None:` (стр. 811)
- `def PayrollEntriesIdempotencyTest.test_different_keys_create_separate_entries(self) -> None:` (стр. 835)
- `class OwnerPaySalaryIdempotencyTest(MoneyFixTestBase):` (стр. 853)
- `def OwnerPaySalaryIdempotencyTest._pending_owner_with_share(self) -> str:` (стр. 856)
- `def OwnerPaySalaryIdempotencyTest._pay(self, owner_db_id: str, request_key: str | None) -> dict:` (стр. 904)
- `def OwnerPaySalaryIdempotencyTest.test_duplicate_request_creates_single_payout(self) -> None:` (стр. 918)
- `def OwnerPaySalaryIdempotencyTest.test_different_keys_create_separate_payouts(self) -> None:` (стр. 939)

### backend/tests/test_money_flow.py (432 строк)

Классы и функции (22):

- `def build_init_data(telegram_id: str) -> str:` (стр. 29)
- `class MoneyFlowEndpointTests(unittest.TestCase):` (стр. 34)
- `def MoneyFlowEndpointTests.setUp(self) -> None:` (стр. 39)
- `def MoneyFlowEndpointTests.tearDown(self) -> None:` (стр. 60)
- `def MoneyFlowEndpointTests.shutdown_app(self) -> None:` (стр. 66)
- `def MoneyFlowEndpointTests.restart_app(self) -> None:` (стр. 76)
- `def MoneyFlowEndpointTests._set_staff_telegram_ids(self) -> None:` (стр. 85)
- `def MoneyFlowEndpointTests.auth_headers(token: str) -> dict[str, str]:` (стр. 102)
- `def MoneyFlowEndpointTests.next_active_date() -> str:` (стр. 106)
- `def MoneyFlowEndpointTests.create_completed_booking(self, *, price: int=1200, payment_type: str='cash', settled: bool=True) -> dict:` (стр. 114)
- `def MoneyFlowEndpointTests.get_money_flow(self, *, token: str | None=None, **params) -> dict:` (стр. 161)
- `def MoneyFlowEndpointTests.test_money_flow_requires_owner_role(self) -> None:` (стр. 172)
- `def MoneyFlowEndpointTests.test_money_flow_rejects_invalid_date(self) -> None:` (стр. 185)
- `def MoneyFlowEndpointTests.test_piggy_adjustments_include_signed_amount_and_details(self) -> None:` (стр. 192)
- `def MoneyFlowEndpointTests.test_booking_payment_entry_with_distribution(self) -> None:` (стр. 218)
- `def MoneyFlowEndpointTests.test_credit_booking_is_not_cash_inflow(self) -> None:` (стр. 251)
- `def MoneyFlowEndpointTests.test_unpaid_booking_marked_as_allocation(self) -> None:` (стр. 270)
- `def MoneyFlowEndpointTests.test_income_and_expense_entries(self) -> None:` (стр. 282)
- `def MoneyFlowEndpointTests.test_worker_payout_counts_once(self) -> None:` (стр. 312)
- `def MoneyFlowEndpointTests.test_bonus_visible_as_allocation_not_expense(self) -> None:` (стр. 348)
- `def MoneyFlowEndpointTests.test_deposit_topup_is_inflow(self) -> None:` (стр. 374)
- `def MoneyFlowEndpointTests.test_period_filtering_excludes_other_dates(self) -> None:` (стр. 413)

### backend/tests/test_money_matrix.py (920 строк)

Классы и функции (54):

- `class MoneyMatrixTests(unittest.TestCase):` (стр. 27)
- `def MoneyMatrixTests.setUp(self) -> None:` (стр. 28)
- `def MoneyMatrixTests.tearDown(self) -> None:` (стр. 47)
- `def MoneyMatrixTests.shutdown_app(self) -> None:` (стр. 53)
- `def MoneyMatrixTests.restart_app(self) -> None:` (стр. 62)
- `def MoneyMatrixTests.login_staff(self, login: str, password: str) -> str:` (стр. 71)
- `def MoneyMatrixTests.auth_headers(token: str) -> dict[str, str]:` (стр. 79)
- `def MoneyMatrixTests.next_active_date() -> str:` (стр. 83)
- `def MoneyMatrixTests.reset_services(self) -> None:` (стр. 92)
- `def MoneyMatrixTests.cfg(self, service_id: str, **kw) -> None:` (стр. 112)
- `def MoneyMatrixTests.make_booking(self, service_id: str, service_name: str, box: str, price: int, payment_type: str='cash') -> dict:` (стр. 122)
- `def MoneyMatrixTests.add_dop(self, booking_id: str, **kw) -> dict:` (стр. 142)
- `def MoneyMatrixTests.complete(self, booking_id: str) -> dict:` (стр. 152)
- `def MoneyMatrixTests.split_of(self, booking_id: str) -> dict:` (стр. 159)
- `def MoneyMatrixTests.deposits_of(self, booking_id: str) -> list[dict]:` (стр. 166)
- `def MoneyMatrixTests.test_piggy_modes_wash(self) -> None:` (стр. 177)
- `def MoneyMatrixTests.test_master_fixed_pool(self) -> None:` (стр. 211)
- `def MoneyMatrixTests.test_detailing_and_piggy_targets(self) -> None:` (стр. 220)
- `def MoneyMatrixTests.test_add_and_outsource_dops(self) -> None:` (стр. 249)
- `def MoneyMatrixTests.test_credit_skips_postings(self) -> None:` (стр. 281)
- `def MoneyMatrixTests.test_salary_linkage(self) -> None:` (стр. 297)
- `def MoneyMatrixTests.piggy_bank(self) -> dict:` (стр. 317)
- `def MoneyMatrixTests.test_piggy_breakdown_follows_custom_split(self) -> None:` (стр. 323)
- `def MoneyMatrixTests.test_wallet_ignores_soft_deleted(self) -> None:` (стр. 340)
- `def MoneyMatrixTests.test_piggy_breakdown_outsource_dop(self) -> None:` (стр. 372)
- `def MoneyMatrixTests.test_fractional_dop_rounding(self) -> None:` (стр. 382)
- `def MoneyMatrixTests.test_detail_override_keeps_own_dop(self) -> None:` (стр. 394)
- `def MoneyMatrixTests.test_general_without_custom_has_no_phantom_owners(self) -> None:` (стр. 415)
- `def MoneyMatrixTests.test_fixed_master_clamped_to_base(self) -> None:` (стр. 434)
- `def MoneyMatrixTests.test_fixed_dop_worker_clamped_to_dop_price(self) -> None:` (стр. 444)
- `def MoneyMatrixTests.test_snapshot_freezes_history_on_settings_change(self) -> None:` (стр. 461)
- `def MoneyMatrixTests.test_put_refreshes_snapshot_to_current_settings(self) -> None:` (стр. 482)
- `def MoneyMatrixTests.test_owner_weights_split(self) -> None:` (стр. 500)
- `def MoneyMatrixTests.test_owner_weights_validation(self) -> None:` (стр. 546)
- `def MoneyMatrixTests.test_subtract_dop_with_piggy_none_goes_to_owners(self) -> None:` (стр. 556)
- `def MoneyMatrixTests.test_subtract_uses_its_fixed_rule_and_destination_in_account(self) -> None:` (стр. 574)
- `def MoneyMatrixTests.test_dop_percent_before_master_uses_price_at_its_step(self) -> None:` (стр. 589)
- `def MoneyMatrixTests.test_catalog_service_added_to_booking_posts_its_own_formula(self) -> None:` (стр. 601)
- `def MoneyMatrixTests.test_dop_pipeline_owners_first(self) -> None:` (стр. 617)
- `def MoneyMatrixTests.test_detailing_default_same_price_as_main_and_additional(self) -> None:` (стр. 634)
- `def MoneyMatrixTests.test_detailing_default_pipeline_keeps_pre_wage_base(self) -> None:` (стр. 654)
- `def MoneyMatrixTests.test_detailing_glass_outsource_and_training_routing(self) -> None:` (стр. 665)
- `def MoneyMatrixTests.test_dop_classic_detailing_uses_price_before_master(self) -> None:` (стр. 693)
- `def MoneyMatrixTests.test_dop_classic_owner_percent(self) -> None:` (стр. 707)
- `def MoneyMatrixTests.test_dop_classic_owner_disabled(self) -> None:` (стр. 722)
- `def MoneyMatrixTests.test_dop_pipeline_owner_disabled(self) -> None:` (стр. 737)
- `def MoneyMatrixTests.test_cancelled_booking_drops_owner_accrual(self) -> None:` (стр. 755)
- `def MoneyMatrixTests.test_cancelled_booking_drops_owner_accrual.accrued() -> int:` (стр. 761)
- `def MoneyMatrixTests.test_owner_pay_salary_replay_after_full_payout(self) -> None:` (стр. 776)
- `def MoneyMatrixTests.test_history_totals_match_archive_after_manual_piggy_edit(self) -> None:` (стр. 802)
- `def MoneyMatrixTests.test_archive_profit_counts_booking_materials_once(self) -> None:` (стр. 831)
- `def MoneyMatrixTests.test_money_flow_workers_include_override_dop(self) -> None:` (стр. 867)
- `def MoneyMatrixTests.test_credit_booking_zero_piggy_in_breakdown(self) -> None:` (стр. 893)
- `def MoneyMatrixTests.test_settle_refund_visible_in_wash_piggy(self) -> None:` (стр. 904)

### backend/tests/test_money_split_fuzz.py (309 строк)

Классы и функции (14):

- `def build_init_data(telegram_id: str) -> str:` (стр. 28)
- `class MoneySplitFuzzTests(unittest.TestCase):` (стр. 32)
- `def MoneySplitFuzzTests.setUp(self) -> None:` (стр. 38)
- `def MoneySplitFuzzTests.tearDown(self) -> None:` (стр. 58)
- `def MoneySplitFuzzTests.shutdown_app(self) -> None:` (стр. 64)
- `def MoneySplitFuzzTests.restart_app(self) -> None:` (стр. 73)
- `def MoneySplitFuzzTests._set_staff_telegram_ids(self) -> None:` (стр. 82)
- `def MoneySplitFuzzTests.auth_headers(token: str) -> dict[str, str]:` (стр. 97)
- `def MoneySplitFuzzTests.active_dates(count: int) -> list[str]:` (стр. 101)
- `def MoneySplitFuzzTests.make_completed_booking(self, price: int, workers: list[dict], date: str, time: str) -> dict:` (стр. 113)
- `def MoneySplitFuzzTests.add_service(self, booking_id: str, price: int, price_mode: str, outsource: bool) -> None:` (стр. 147)
- `def MoneySplitFuzzTests.get_split(self, booking_id: str) -> dict:` (стр. 169)
- `def MoneySplitFuzzTests.assert_invariants(self, split: dict, price: int, has_explicit_pay: bool, case: str) -> None:` (стр. 177)
- `def MoneySplitFuzzTests.test_money_split_invariants_hold_on_random_mixes(self) -> None:` (стр. 201)

### backend/tests/test_notification_queries.py (92 строк)

Классы и функции (6):

- `def inbox(monkeypatch, tmp_path):` (стр. 10)
- `def test_notification_scope_in_session_poll_and_mark_all(inbox, role):` (стр. 30)
- `def test_poll_and_read_all_do_not_materialize_notification_entities(inbox):` (стр. 63)
- `def test_poll_and_read_all_do_not_materialize_notification_entities.capture(conn, cursor, statement, params, context, many):` (стр. 73)
- `def test_poll_and_read_all_do_not_materialize_notification_entities.check_projection(session, instance):` (стр. 77)
- `def test_mark_all_rejects_another_role(inbox):` (стр. 86)

### backend/tests/test_orphan_endpoints.py (161 строк)

Классы и функции (10):

- `def build_init_data(telegram_id: str) -> str:` (стр. 23)
- `class OrphanEndpointsTests(unittest.TestCase):` (стр. 27)
- `def OrphanEndpointsTests.setUp(self) -> None:` (стр. 31)
- `def OrphanEndpointsTests.tearDown(self) -> None:` (стр. 51)
- `def OrphanEndpointsTests.shutdown_app(self) -> None:` (стр. 57)
- `def OrphanEndpointsTests.restart_app(self) -> None:` (стр. 66)
- `def OrphanEndpointsTests._set_staff_telegram_ids(self) -> None:` (стр. 75)
- `def OrphanEndpointsTests.next_active_date() -> str:` (стр. 90)
- `def OrphanEndpointsTests.test_outsource_payroll_sums_completed_outsource_services(self) -> None:` (стр. 98)
- `def OrphanEndpointsTests.test_inspection_photo_unknown_id_returns_404(self) -> None:` (стр. 152)

### backend/tests/test_outbox_claim.py (89 строк)

Классы и функции (4):

- `def test_outbox_claim_skips_locked_rows_on_postgres() -> None:` (стр. 16)
- `def postgres_sessions():` (стр. 35)
- `def test_postgres_claim_processes_free_row_then_unlocked_row(postgres_sessions, monkeypatch) -> None:` (стр. 62)
- `def test_postgres_claim_processes_free_row_then_unlocked_row.deliver(db, settings, row):` (стр. 77)

### backend/tests/test_outbox_delivery.py (672 строк)

Классы и функции (40):

- `def build_init_data(telegram_id: str) -> str:` (стр. 31)
- `class OutboxDeliveryTests(unittest.TestCase):` (стр. 40)
- `def OutboxDeliveryTests.setUp(self) -> None:` (стр. 43)
- `def OutboxDeliveryTests.tearDown(self) -> None:` (стр. 69)
- `def OutboxDeliveryTests.shutdown_app(self) -> None:` (стр. 79)
- `def OutboxDeliveryTests.restart_app(self) -> None:` (стр. 88)
- `def OutboxDeliveryTests._set_staff_telegram_ids(self) -> None:` (стр. 98)
- `def OutboxDeliveryTests.next_active_date() -> str:` (стр. 112)
- `def OutboxDeliveryTests.make_booking(self, time: str='10:00') -> dict:` (стр. 120)
- `def OutboxDeliveryTests.outbox_rows(self):` (стр. 145)
- `def OutboxDeliveryTests.test_create_enqueues_upsert(self) -> None:` (стр. 154)
- `def OutboxDeliveryTests.test_delete_enqueues_delete(self) -> None:` (стр. 164)
- `def OutboxDeliveryTests.test_update_coalesces_single_row(self) -> None:` (стр. 176)
- `def OutboxDeliveryTests.test_rollback_kills_outbox_row(self) -> None:` (стр. 191)
- `def OutboxDeliveryTests.test_delivery_marks_sent(self) -> None:` (стр. 209)
- `def OutboxDeliveryTests.test_delivery_marks_sent.fake_deliver(db, settings, row) -> bool:` (стр. 215)
- `def OutboxDeliveryTests.test_retry_then_sent(self) -> None:` (стр. 230)
- `def OutboxDeliveryTests.test_retry_then_sent.flaky(db, settings, row) -> bool:` (стр. 240)
- `def OutboxDeliveryTests.test_retry_then_sent.reset_retry() -> None:` (стр. 246)
- `def OutboxDeliveryTests.test_missing_booking_goes_gone_without_network(self) -> None:` (стр. 273)
- `def OutboxDeliveryTests.test_dead_letter_after_max_attempts(self) -> None:` (стр. 302)
- `def OutboxDeliveryTests.test_dead_letter_after_max_attempts.always_fail(db, settings, row) -> bool:` (стр. 309)
- `def OutboxDeliveryTests.test_worker_thread_not_started_when_unconfigured(self) -> None:` (стр. 332)
- `def OutboxDeliveryTests.test_worker_starts_for_telegram_alone_except_on_vercel(self) -> None:` (стр. 338)
- `def OutboxDeliveryTests.test_booking_create_enqueues_tg_messages(self) -> None:` (стр. 349)
- `def OutboxDeliveryTests.test_tg_delivery_sends_text(self) -> None:` (стр. 373)
- `def OutboxDeliveryTests.test_tg_delivery_sends_text.fake_deliver(db, settings, row) -> bool:` (стр. 379)
- `def OutboxDeliveryTests.test_immediate_delivery_only_after_commit_and_only_for_this_booking(self) -> None:` (стр. 390)
- `def OutboxDeliveryTests.test_immediate_delivery_only_after_commit_and_only_for_this_booking.verify_committed(request, **kwargs):` (стр. 401)
- `def OutboxDeliveryTests.test_rollback_does_not_schedule_delivery(self) -> None:` (стр. 421)
- `def OutboxDeliveryTests.test_fresh_message_ahead_of_calendar_backlog_and_telegram_retries(self) -> None:` (стр. 440)
- `def OutboxDeliveryTests.test_delayed_message_has_original_creation_time_in_moscow(self) -> None:` (стр. 461)
- `def OutboxDeliveryTests.test_serverless_sends_current_first_then_only_due_backlog(self) -> None:` (стр. 477)
- `def OutboxDeliveryTests.test_missing_token_and_active_lease_do_not_spend_attempts(self) -> None:` (стр. 499)
- `def OutboxDeliveryTests.test_telegram_failure_retries_without_duplicate_or_losing_booking(self) -> None:` (стр. 517)
- `def OutboxDeliveryTests.test_unknown_chat_does_not_use_up_the_retry_queue(self) -> None:` (стр. 541)
- `def OutboxDeliveryTests.test_assign_only_patch_saves_and_sends_worker_notification(self) -> None:` (стр. 549)
- `def OutboxDeliveryTests.test_tg_disabled_sends_directly(self) -> None:` (стр. 569)
- `def OutboxDeliveryTests.test_cron_outbox_guards(self) -> None:` (стр. 591)
- `def OutboxDeliveryTests.test_serverless_first_attempt_takes_only_its_own_job(self) -> None:` (стр. 620)

### backend/tests/test_owner_export_stock_decimal.py (93 строк)

Классы и функции (2):

- `def app_env() -> None:` (стр. 26)
- `def test_build_export_data_handles_decimal_stock_price(app_env: None) -> None:` (стр. 46)

### backend/tests/test_owner_masters.py (345 строк)

Классы и функции (19):

- `def build_init_data(telegram_id: str) -> str:` (стр. 31)
- `class OwnerMasterTests(unittest.TestCase):` (стр. 35)
- `def OwnerMasterTests.setUp(self) -> None:` (стр. 40)
- `def OwnerMasterTests.tearDown(self) -> None:` (стр. 61)
- `def OwnerMasterTests.shutdown_app(self) -> None:` (стр. 67)
- `def OwnerMasterTests.restart_app(self) -> None:` (стр. 76)
- `def OwnerMasterTests._set_staff_telegram_ids(self) -> None:` (стр. 85)
- `def OwnerMasterTests._add_owner_rows(self) -> None:` (стр. 95)
- `def OwnerMasterTests.auth_headers(token: str) -> dict[str, str]:` (стр. 148)
- `def OwnerMasterTests.test_owner_master_in_bootstrap_workers(self) -> None:` (стр. 151)
- `def OwnerMasterTests.test_legacy_text_roles_agree_in_salary_and_worker_list(self) -> None:` (стр. 163)
- `def OwnerMasterTests.test_owner_master_assignable_to_booking(self) -> None:` (стр. 193)
- `def OwnerMasterTests.test_payroll_entry_for_owner_master(self) -> None:` (стр. 218)
- `def OwnerMasterTests.test_payroll_entry_rejected_for_plain_owner(self) -> None:` (стр. 227)
- `def OwnerMasterTests.test_admin_payroll_settings_include_owner_master(self) -> None:` (стр. 235)
- `def OwnerMasterTests.test_owner_master_pay_salary(self) -> None:` (стр. 255)
- `def OwnerMasterTests.test_owner_master_role_toggle(self) -> None:` (стр. 273)
- `def OwnerMasterTests.test_owner_master_role_auth(self) -> None:` (стр. 320)
- `def OwnerMasterTests._next_active_date(self) -> str:` (стр. 339)

### backend/tests/test_owner_salary_asvc_only.py (224 строк)

Классы и функции (9):

- `def build_init_data(telegram_id: str) -> str:` (стр. 25)
- `class OwnerSalaryAsvcOnlyTest(unittest.TestCase):` (стр. 30)
- `def OwnerSalaryAsvcOnlyTest.setUp(self) -> None:` (стр. 36)
- `def OwnerSalaryAsvcOnlyTest.tearDown(self) -> None:` (стр. 61)
- `def OwnerSalaryAsvcOnlyTest._set_staff_telegram_ids(self) -> None:` (стр. 74)
- `def OwnerSalaryAsvcOnlyTest._auth_headers(token: str) -> dict[str, str]:` (стр. 90)
- `def OwnerSalaryAsvcOnlyTest._today() -> str:` (стр. 94)
- `def OwnerSalaryAsvcOnlyTest._create_client(self) -> tuple[str, str]:` (стр. 97)
- `def OwnerSalaryAsvcOnlyTest.test_owner_salary_detail_includes_asvc_only_worker(self) -> None:` (стр. 117)

### backend/tests/test_owner_search_queries.py (121 строк)

Классы и функции (8):

- `def history_db(monkeypatch, tmp_path):` (стр. 10)
- `def _visit(i, *, day='01.02.2026', status='completed', extra=False, deleted=False):` (стр. 31)
- `def _history(db, q=None, *, offset=0, limit=500, **filters):` (стр. 48)
- `def test_search_fetches_worker_links_only_for_requested_matches(history_db):` (стр. 57)
- `def test_search_fetches_worker_links_only_for_requested_matches.capture(conn, cursor, statement, params, context, many):` (стр. 67)
- `def test_search_fetches_worker_links_only_for_requested_matches.track(session, item):` (стр. 71)
- `def test_search_keeps_order_across_multiple_batches(history_db):` (стр. 89)
- `def test_search_matches_page_filters_and_preserves_role_checks(history_db):` (стр. 99)

### backend/tests/test_owner_summary_piggy.py (131 строк)

Классы и функции (8):

- `def test_weekly_report_starts_on_saturday_and_scopes_all_money_to_selected_group():` (стр. 15)
- `def test_cash_movement_without_bookings_is_visible_in_summary():` (стр. 33)
- `def test_daily_report_reconciles_old_edits_and_stops_at_friday():` (стр. 42)
- `def _booking_today() -> Booking:` (стр. 68)
- `def _service() -> Service:` (стр. 82)
- `def _tx(tx_id: str, kind: str, amount: float) -> PiggyBankTransaction:` (стр. 86)
- `def test_other_withdrawal_not_doubled_in_materials_line() -> None:` (стр. 98)
- `def test_telegram_profit_excludes_outsource_without_other_movements() -> None:` (стр. 118)

### backend/tests/test_payroll_date_migration.py (181 строк)

Классы и функции (10):

- `def _local_noon_utc(year: int, month: int, day: int) -> datetime:` (стр. 30)
- `def _entry(entry_id: str, kind: str, created_at: datetime, entry_date: str | None, *, expense_id: str | None=None, income_id: str | None=None) -> PayrollEntry:` (стр. 40)
- `def _populate(engine) -> None:` (стр. 64)
- `def migration_engine():` (стр. 94)
- `def _get_entry(engine, entry_id: str) -> PayrollEntry:` (стр. 103)
- `def _get_expense(engine, expense_id: str) -> Expense:` (стр. 108)
- `def _get_income(engine, income_id: str) -> Income:` (стр. 113)
- `def test_dry_run_reports_plan_without_changes(migration_engine) -> None:` (стр. 118)
- `def test_apply_migrates_legacy_dates_and_mirrors(migration_engine) -> None:` (стр. 143)
- `def test_apply_is_idempotent(migration_engine) -> None:` (стр. 171)

### backend/tests/test_performance_wave3.py (270 строк)

Классы и функции (15):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class PerformanceIndexesTests(unittest.TestCase):` (стр. 50)
- `def PerformanceIndexesTests.setUp(self) -> None:` (стр. 54)
- `def PerformanceIndexesTests.tearDown(self) -> None:` (стр. 74)
- `def PerformanceIndexesTests.shutdown_app(self) -> None:` (стр. 80)
- `def PerformanceIndexesTests.restart_app(self) -> None:` (стр. 89)
- `def PerformanceIndexesTests._set_staff_telegram_ids(self) -> None:` (стр. 98)
- `def PerformanceIndexesTests.test_performance_indexes_exist(self) -> None:` (стр. 112)
- `def PerformanceIndexesTests.test_status_deleted_index_is_used(self) -> None:` (стр. 126)
- `def PerformanceIndexesTests.next_active_date(offset_days: int=1) -> str:` (стр. 143)
- `def PerformanceIndexesTests.create_booking(self, day_offset: int, hour: int) -> dict:` (стр. 156)
- `def PerformanceIndexesTests.history(self, **params: object) -> list:` (стр. 181)
- `def PerformanceIndexesTests.test_bookings_history_offset_pages(self) -> None:` (стр. 190)
- `def PerformanceIndexesTests.test_session_batches_client_vehicles_and_booking_materials(self) -> None:` (стр. 207)
- `def PerformanceIndexesTests.test_day_availability_reads_occupancy_once_and_handles_overnight_booking(self) -> None:` (стр. 239)

### backend/tests/test_period_payroll_queries.py (126 строк)

Классы и функции (6):

- `def test_payroll_counts_beyond_page_and_preview_limits(database, monkeypatch):` (стр. 16)
- `def test_payroll_counts_beyond_page_and_preview_limits.booking_item(**kwargs):` (стр. 45)
- `def test_payroll_counts_beyond_page_and_preview_limits.capture(conn, cursor, statement, params, context, many):` (стр. 52)
- `def test_salary_detail_selects_segment_and_only_relevant_complaints(database, role):` (стр. 78)
- `def test_salary_detail_selects_segment_and_only_relevant_complaints.detail(segment):` (стр. 96)
- `def test_salary_detail_selects_segment_and_only_relevant_complaints.detail.capture(session, row):` (стр. 101)

### backend/tests/test_phone_reclaim.py (138 строк)

Классы и функции (13):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class PhoneReclaimTests(unittest.TestCase):` (стр. 31)
- `def PhoneReclaimTests.setUp(self) -> None:` (стр. 32)
- `def PhoneReclaimTests.tearDown(self) -> None:` (стр. 49)
- `def PhoneReclaimTests.shutdown_app(self) -> None:` (стр. 55)
- `def PhoneReclaimTests.restart_app(self) -> None:` (стр. 64)
- `def PhoneReclaimTests.register(self, name: str, phone: str, telegram_id: str):` (стр. 73)
- `def PhoneReclaimTests.verify_phone(self, telegram_id: str, phone: str) -> None:` (стр. 82)
- `def PhoneReclaimTests.client_telegram(self, actor_id: str) -> str | None:` (стр. 88)
- `def PhoneReclaimTests.count_clients(self) -> int:` (стр. 96)
- `def PhoneReclaimTests.test_verified_victim_reclaims_squatted_phone(self) -> None:` (стр. 105)
- `def PhoneReclaimTests.test_verified_holder_keeps_phone(self) -> None:` (стр. 118)
- `def PhoneReclaimTests.test_unverified_requester_still_rejected(self) -> None:` (стр. 128)

### backend/tests/test_piggy_bank_adjust.py (221 строк)

Классы и функции (17):

- `def build_init_data(telegram_id: str) -> str:` (стр. 25)
- `class PiggyBankAdjustTests(unittest.TestCase):` (стр. 30)
- `def PiggyBankAdjustTests.setUp(self) -> None:` (стр. 34)
- `def PiggyBankAdjustTests.tearDown(self) -> None:` (стр. 59)
- `def PiggyBankAdjustTests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def PiggyBankAdjustTests._auth_headers(token: str) -> dict[str, str]:` (стр. 92)
- `def PiggyBankAdjustTests._adjust(self, resource_group: str, amount: float, **extra) -> dict:` (стр. 95)
- `def PiggyBankAdjustTests._piggy_bank(self) -> dict:` (стр. 106)
- `def PiggyBankAdjustTests.test_adjust_detailing_positive_delta(self) -> None:` (стр. 118)
- `def PiggyBankAdjustTests.test_adjust_detailing_negative_delta(self) -> None:` (стр. 138)
- `def PiggyBankAdjustTests.test_adjust_wash_delta(self) -> None:` (стр. 150)
- `def PiggyBankAdjustTests.test_adjust_general_delta(self) -> None:` (стр. 166)
- `def PiggyBankAdjustTests.test_zero_amount_rejected(self) -> None:` (стр. 176)
- `def PiggyBankAdjustTests.test_invalid_resource_group_rejected(self) -> None:` (стр. 184)
- `def PiggyBankAdjustTests.test_invalid_date_rejected(self) -> None:` (стр. 192)
- `def PiggyBankAdjustTests.test_worker_forbidden(self) -> None:` (стр. 200)
- `def PiggyBankAdjustTests.test_adjust_appears_in_transactions_history(self) -> None:` (стр. 208)

### backend/tests/test_piggy_bank_deposit.py (278 строк)

Классы и функции (21):

- `def build_init_data(telegram_id: str) -> str:` (стр. 31)
- `class PiggyBankDepositTests(unittest.TestCase):` (стр. 36)
- `def PiggyBankDepositTests.setUp(self) -> None:` (стр. 40)
- `def PiggyBankDepositTests.tearDown(self) -> None:` (стр. 65)
- `def PiggyBankDepositTests._set_staff_telegram_ids(self) -> None:` (стр. 82)
- `def PiggyBankDepositTests._auth_headers(token: str) -> dict[str, str]:` (стр. 98)
- `def PiggyBankDepositTests._deposit(self, resource_group: str, amount: float, **extra) -> dict:` (стр. 101)
- `def PiggyBankDepositTests._piggy_bank(self) -> dict:` (стр. 112)
- `def PiggyBankDepositTests.test_deposit_detailing_raises_balance(self) -> None:` (стр. 124)
- `def PiggyBankDepositTests.test_deposit_wash_raises_balance(self) -> None:` (стр. 147)
- `def PiggyBankDepositTests.test_deposit_wash_does_not_change_detailing(self) -> None:` (стр. 163)
- `def PiggyBankDepositTests.test_deposit_default_purpose_and_date(self) -> None:` (стр. 174)
- `def PiggyBankDepositTests.test_deposit_idempotent_by_client_request_id(self) -> None:` (стр. 179)
- `def PiggyBankDepositTests.test_deposit_appears_in_history(self) -> None:` (стр. 200)
- `def PiggyBankDepositTests.test_deposit_can_be_deleted_and_balance_restored(self) -> None:` (стр. 211)
- `def PiggyBankDepositTests.test_zero_amount_rejected(self) -> None:` (стр. 228)
- `def PiggyBankDepositTests.test_negative_amount_rejected(self) -> None:` (стр. 236)
- `def PiggyBankDepositTests.test_general_resource_group_rejected(self) -> None:` (стр. 244)
- `def PiggyBankDepositTests.test_invalid_date_rejected(self) -> None:` (стр. 252)
- `def PiggyBankDepositTests.test_worker_forbidden(self) -> None:` (стр. 260)
- `def PiggyBankDepositTests.test_deposit_is_not_a_reconciliation_adjustment(self) -> None:` (стр. 268)

### backend/tests/test_piggy_bank_withdraw_flex.py (664 строк)

Классы и функции (26):

- `def build_init_data(telegram_id: str) -> str:` (стр. 36)
- `class PiggyBankWithdrawFlexTests(unittest.TestCase):` (стр. 41)
- `def PiggyBankWithdrawFlexTests.setUp(self) -> None:` (стр. 45)
- `def PiggyBankWithdrawFlexTests.tearDown(self) -> None:` (стр. 70)
- `def PiggyBankWithdrawFlexTests._set_staff_telegram_ids(self) -> None:` (стр. 87)
- `def PiggyBankWithdrawFlexTests._auth_headers(token: str) -> dict[str, str]:` (стр. 103)
- `def PiggyBankWithdrawFlexTests._withdraw(self, **payload) -> tuple[int, dict]:` (стр. 106)
- `def PiggyBankWithdrawFlexTests._piggy_bank(self) -> dict:` (стр. 116)
- `def PiggyBankWithdrawFlexTests._create_booking_with_service(self, resource_group: str='wash') -> str:` (стр. 124)
- `def PiggyBankWithdrawFlexTests.test_withdraw_without_booking_from_detailing(self) -> None:` (стр. 171)
- `def PiggyBankWithdrawFlexTests.test_withdraw_other_kind_creates_other_expense(self) -> None:` (стр. 191)
- `def PiggyBankWithdrawFlexTests.test_piggy_source_creates_no_payroll_entries(self) -> None:` (стр. 226)
- `def PiggyBankWithdrawFlexTests.test_own_money_expense_creates_piggy_debt(self) -> None:` (стр. 251)
- `def PiggyBankWithdrawFlexTests.test_own_money_without_person_returns_consistent_response(self) -> None:` (стр. 315)
- `def PiggyBankWithdrawFlexTests.test_custom_expense_category_honored(self) -> None:` (стр. 327)
- `def PiggyBankWithdrawFlexTests.test_own_money_expense_edit_updates_compensation(self) -> None:` (стр. 351)
- `def PiggyBankWithdrawFlexTests.test_withdraw_other_default_purpose(self) -> None:` (стр. 386)
- `def PiggyBankWithdrawFlexTests.test_without_target_rejected(self) -> None:` (стр. 397)
- `def PiggyBankWithdrawFlexTests.test_invalid_resource_group_rejected(self) -> None:` (стр. 406)
- `def PiggyBankWithdrawFlexTests.test_worker_forbidden(self) -> None:` (стр. 415)
- `def PiggyBankWithdrawFlexTests.test_legacy_withdraw_with_booking_resolves_bucket(self) -> None:` (стр. 432)
- `def PiggyBankWithdrawFlexTests.test_piggy_export_endpoint_returns_xlsx(self) -> None:` (стр. 450)
- `def PiggyBankWithdrawFlexTests.test_piggy_export_comparison_sheets(self) -> None:` (стр. 480)
- `def PiggyBankWithdrawFlexTests.test_piggy_export_resource_group_filter(self) -> None:` (стр. 581)
- `def PiggyBankWithdrawFlexTests.test_owner_report_contains_piggy_sheet(self) -> None:` (стр. 631)
- `def PiggyBankWithdrawFlexTests.test_piggy_export_forbidden_for_worker(self) -> None:` (стр. 655)

### backend/tests/test_piggy_budget_integrity.py (266 строк)

Классы и функции (20):

- `def owner():` (стр. 16)
- `def _buy(client, worker, amount=100, **extra):` (стр. 26)
- `def _repayment(client, worker, amount=80):` (стр. 35)
- `def _expense_id(operation):` (стр. 41)
- `def test_repayment_is_cash_out_but_does_not_duplicate_the_cost_of_purchase(owner):` (стр. 49)
- `def test_edits_cannot_create_negative_debt_and_hide_later_purchases(owner):` (стр. 64)
- `def test_repayment_edit_updates_cost_date_and_remains_outside_salary(owner):` (стр. 77)
- `def test_repayment_restore_checks_remaining_debt(owner):` (стр. 98)
- `def test_automatic_repayment_uses_outstanding_group_not_lifetime_purchases(owner):` (стр. 114)
- `def test_automatic_repayment_preserves_explicit_source_and_resets_after_payoff(owner):` (стр. 125)
- `def test_own_purchase_retry_returns_the_same_operation(owner):` (стр. 135)
- `def test_retry_key_cannot_report_success_for_a_different_operation(owner):` (стр. 143)
- `def test_empty_request_key_does_not_link_independent_deposits(owner):` (стр. 158)
- `class OwnerDistributionTests(MoneyFixTestBase):` (стр. 168)
- `def OwnerDistributionTests.test_expense_edit_cannot_change_amount_of_paid_shares(self):` (стр. 169)
- `def test_salary_categories_have_no_mirror_but_real_withdrawal_counts(owner):` (стр. 185)
- `def test_income_kopecks_roundtrip_between_budget_and_piggy(owner):` (стр. 202)
- `def test_budget_edit_respects_payroll_precision_and_date(owner, kind, url):` (стр. 218)
- `def test_invalid_calendar_date_rejected(model, extra):` (стр. 245)
- `def test_invalid_income_group_and_sub_kopeck_amounts_rejected():` (стр. 252)

### backend/tests/test_piggy_completed_edit_resync.py (571 строк)

Классы и функции (35):

- `def build_init_data(telegram_id: str) -> str:` (стр. 37)
- `class PiggyCompletedEditResyncTests(unittest.TestCase):` (стр. 41)
- `def PiggyCompletedEditResyncTests.setUp(self) -> None:` (стр. 45)
- `def PiggyCompletedEditResyncTests.tearDown(self) -> None:` (стр. 71)
- `def PiggyCompletedEditResyncTests._set_staff_telegram_ids(self) -> None:` (стр. 86)
- `def PiggyCompletedEditResyncTests._today() -> str:` (стр. 99)
- `def PiggyCompletedEditResyncTests._make_detailing_service(self) -> str:` (стр. 103)
- `def PiggyCompletedEditResyncTests._create_completed(self, *, price: int, settled: bool=True) -> str:` (стр. 122)
- `def PiggyCompletedEditResyncTests._patch(self, booking_id: str, body: dict) -> dict:` (стр. 150)
- `def PiggyCompletedEditResyncTests._deposits(self, booking_id: str) -> list[tuple[str, str, int]]:` (стр. 155)
- `def PiggyCompletedEditResyncTests._owner_shares_total(self, booking_id: str) -> int:` (стр. 178)
- `def PiggyCompletedEditResyncTests._piggy(self) -> dict:` (стр. 190)
- `def PiggyCompletedEditResyncTests._live_tx_ids(self) -> set[str]:` (стр. 195)
- `def PiggyCompletedEditResyncTests._deposit_ids(self, booking_id: str) -> set[str]:` (стр. 202)
- `def PiggyCompletedEditResyncTests.test_move_preserves_frozen_amounts_and_moves_accruals(self) -> None:` (стр. 219)
- `def PiggyCompletedEditResyncTests.test_cancelled_deposit_not_in_wallet(self) -> None:` (стр. 238)
- `def PiggyCompletedEditResyncTests.test_unsettle_then_reprice_then_pay_rebuilds_pending(self) -> None:` (стр. 244)
- `def PiggyCompletedEditResyncTests.test_partial_payout_counted_once_and_protected_on_edit(self) -> None:` (стр. 258)
- `def PiggyCompletedEditResyncTests.test_manual_split_reserves_outsource_payment(self) -> None:` (стр. 275)
- `def PiggyCompletedEditResyncTests.test_manual_split_preserves_unrelated_expense(self) -> None:` (стр. 292)
- `def PiggyCompletedEditResyncTests.test_manual_split_unpaid_booking_has_no_payable_shares(self) -> None:` (стр. 306)
- `def PiggyCompletedEditResyncTests.test_manual_split_keeps_kopecks_in_owner_share(self) -> None:` (стр. 316)
- `def PiggyCompletedEditResyncTests.test_partial_owner_edit_cannot_overallocate(self) -> None:` (стр. 329)
- `def PiggyCompletedEditResyncTests.test_same_worker_payload_preserves_manual_earnings(self) -> None:` (стр. 339)
- `def PiggyCompletedEditResyncTests.test_price_below_manual_earnings_is_rejected_atomically(self) -> None:` (стр. 351)
- `def PiggyCompletedEditResyncTests.test_price_below_added_services_cannot_overallocate(self) -> None:` (стр. 363)
- `def PiggyCompletedEditResyncTests.test_outsourced_extra_checks_whole_line_on_create_and_patch(self) -> None:` (стр. 374)
- `def PiggyCompletedEditResyncTests.test_price_raised_after_completion_resyncs_deposit_and_owner_shares(self) -> None:` (стр. 389)
- `def PiggyCompletedEditResyncTests.test_worker_percent_change_resyncs_owner_shares_same_workers_do_not(self) -> None:` (стр. 405)
- `def PiggyCompletedEditResyncTests.test_note_edit_keeps_frozen_deposit_after_service_settings_change(self) -> None:` (стр. 429)
- `def PiggyCompletedEditResyncTests.test_additional_service_on_completed_booking_adds_and_removes_its_deposit(self) -> None:` (стр. 445)
- `def PiggyCompletedEditResyncTests.test_two_same_name_additional_services_keep_both_deposits(self) -> None:` (стр. 483)
- `def PiggyCompletedEditResyncTests.test_unpaid_completed_booking_price_edit_creates_no_deposit(self) -> None:` (стр. 507)
- `def PiggyCompletedEditResyncTests.test_cancelled_after_completion_hidden_in_reports_and_list(self) -> None:` (стр. 516)
- `def PiggyCompletedEditResyncTests.test_recalc_money_date_from_touches_only_newer_bookings(self) -> None:` (стр. 536)

### backend/tests/test_piggy_daily_reconciliation.py (286 строк)

Классы и функции (20):

- `def build_init_data(telegram_id: str) -> str:` (стр. 29)
- `class PiggyDailyReconciliationTests(unittest.TestCase):` (стр. 34)
- `def PiggyDailyReconciliationTests.setUp(self) -> None:` (стр. 38)
- `def PiggyDailyReconciliationTests.tearDown(self) -> None:` (стр. 63)
- `def PiggyDailyReconciliationTests._set_staff_telegram_ids(self) -> None:` (стр. 80)
- `def PiggyDailyReconciliationTests._auth_headers(token: str) -> dict[str, str]:` (стр. 96)
- `def PiggyDailyReconciliationTests._adjust(self, resource_group: str, amount: float, day: str=DAY) -> dict:` (стр. 99)
- `def PiggyDailyReconciliationTests._daily(self, **params) -> dict:` (стр. 108)
- `def PiggyDailyReconciliationTests._day(payload: dict, day: str=DAY) -> dict:` (стр. 118)
- `def PiggyDailyReconciliationTests._set_fact(self, resource_group: str, amount: float, day: str=DAY, **extra):` (стр. 124)
- `def PiggyDailyReconciliationTests.test_adjust_creates_day_with_closing_and_backdated_flag(self) -> None:` (стр. 136)
- `def PiggyDailyReconciliationTests.test_opening_of_next_range_equals_closing_of_previous(self) -> None:` (стр. 155)
- `def PiggyDailyReconciliationTests.test_fact_and_diff_upsert(self) -> None:` (стр. 168)
- `def PiggyDailyReconciliationTests.test_delete_fact(self) -> None:` (стр. 201)
- `def PiggyDailyReconciliationTests.test_bad_group_and_bad_date(self) -> None:` (стр. 218)
- `def PiggyDailyReconciliationTests.test_invalid_expense_date_cannot_change_balance(self) -> None:` (стр. 223)
- `def PiggyDailyReconciliationTests.test_legacy_invalid_expense_uses_creation_day_in_both_balances(self) -> None:` (стр. 233)
- `def PiggyDailyReconciliationTests.test_future_date_rejected(self) -> None:` (стр. 258)
- `def PiggyDailyReconciliationTests.test_range_validation(self) -> None:` (стр. 262)
- `def PiggyDailyReconciliationTests.test_worker_forbidden(self) -> None:` (стр. 277)

### backend/tests/test_piggy_idempotency_delete.py (239 строк)

Классы и функции (12):

- `def build_init_data(telegram_id: str) -> str:` (стр. 22)
- `class PiggyIdempotencyDeleteTests(unittest.TestCase):` (стр. 26)
- `def PiggyIdempotencyDeleteTests.setUp(self) -> None:` (стр. 30)
- `def PiggyIdempotencyDeleteTests.tearDown(self) -> None:` (стр. 54)
- `def PiggyIdempotencyDeleteTests._set_staff_telegram_ids(self) -> None:` (стр. 67)
- `def PiggyIdempotencyDeleteTests._auth_headers(token: str) -> dict[str, str]:` (стр. 83)
- `def PiggyIdempotencyDeleteTests._piggy_bank(self) -> dict:` (стр. 86)
- `def PiggyIdempotencyDeleteTests.test_adjust_idempotent_same_key(self) -> None:` (стр. 91)
- `def PiggyIdempotencyDeleteTests.test_withdraw_idempotent_same_key(self) -> None:` (стр. 110)
- `def PiggyIdempotencyDeleteTests.test_delete_adjust_restores_balance(self) -> None:` (стр. 129)
- `def PiggyIdempotencyDeleteTests.test_delete_withdraw_removes_expense_mirror(self) -> None:` (стр. 194)
- `def PiggyIdempotencyDeleteTests.test_delete_system_deposit_forbidden(self) -> None:` (стр. 217)

### backend/tests/test_piggy_not_counted.py (374 строк)

Классы и функции (21):

- `def build_init_data(telegram_id: str) -> str:` (стр. 36)
- `class PiggyNotCountedTests(unittest.TestCase):` (стр. 40)
- `def PiggyNotCountedTests.setUp(self) -> None:` (стр. 43)
- `def PiggyNotCountedTests.tearDown(self) -> None:` (стр. 68)
- `def PiggyNotCountedTests._set_owner_telegram_id(self) -> None:` (стр. 83)
- `def PiggyNotCountedTests._today() -> str:` (стр. 94)
- `def PiggyNotCountedTests._make_detailing_service(self) -> str:` (стр. 98)
- `def PiggyNotCountedTests._create_completed(self, *, price: int, settled: bool=True, payment_type: str='cash') -> str:` (стр. 117)
- `def PiggyNotCountedTests._patch(self, booking_id: str, body: dict) -> dict:` (стр. 147)
- `def PiggyNotCountedTests._piggy(self) -> dict:` (стр. 152)
- `def PiggyNotCountedTests._items(self, booking_id: str | None=None, reason: str | None=None) -> list[dict]:` (стр. 157)
- `def PiggyNotCountedTests._owner_pending(self) -> dict[str, dict[str, float]]:` (стр. 164)
- `def PiggyNotCountedTests._pay_owner(self, owner_id: str, amount: float):` (стр. 186)
- `def PiggyNotCountedTests.test_unpaid_completed_booking_listed_until_paid(self) -> None:` (стр. 195)
- `def PiggyNotCountedTests.test_unpaid_amount_follows_price_edit(self) -> None:` (стр. 213)
- `def PiggyNotCountedTests.test_unpaid_before_first_adjust_not_listed(self) -> None:` (стр. 220)
- `def PiggyNotCountedTests.test_credit_unpaid_booking_not_listed(self) -> None:` (стр. 239)
- `def PiggyNotCountedTests.test_cancelled_after_payment_listed_until_deleted(self) -> None:` (стр. 243)
- `def PiggyNotCountedTests.test_cancelled_booking_material_repayment_not_in_balance(self) -> None:` (стр. 263)
- `def PiggyNotCountedTests.test_booking_closed_after_adjust_is_flagged(self) -> None:` (стр. 307)
- `def PiggyNotCountedTests.test_cancelled_booking_owner_shares_not_paid_out(self) -> None:` (стр. 325)

### backend/tests/test_piggy_query_budget.py (85 строк)

Классы и функции (5):

- `class PiggyQueryBudgetTests(MoneyFixTestBase):` (стр. 8)
- `def PiggyQueryBudgetTests.test_legacy_bookings_share_owner_and_material_queries(self):` (стр. 9)
- `def PiggyQueryBudgetTests.test_legacy_bookings_share_owner_and_material_queries.add_bookings(start, end):` (стр. 28)
- `def PiggyQueryBudgetTests.test_legacy_bookings_share_owner_and_material_queries.measure(size):` (стр. 56)
- `def PiggyQueryBudgetTests.test_legacy_bookings_share_owner_and_material_queries.measure.count_select(conn, cursor, statement, params, context, many):` (стр. 59)

### backend/tests/test_piggy_repay.py (300 строк)

Классы и функции (11):

- `def build_init_data(telegram_id: str) -> str:` (стр. 31)
- `class PiggyBankRepayTests(unittest.TestCase):` (стр. 35)
- `def PiggyBankRepayTests.setUp(self) -> None:` (стр. 39)
- `def PiggyBankRepayTests.tearDown(self) -> None:` (стр. 62)
- `def PiggyBankRepayTests._set_staff_telegram_ids(self) -> None:` (стр. 75)
- `def PiggyBankRepayTests._auth(token: str) -> dict[str, str]:` (стр. 96)
- `def PiggyBankRepayTests.test_repay_reduces_debt_and_balance_with_payout(self) -> None:` (стр. 99)
- `def PiggyBankRepayTests.test_fractional_debt_repayment_does_not_reduce_salary(self) -> None:` (стр. 184)
- `def PiggyBankRepayTests.test_legacy_own_purchase_has_piggy_debt_label(self) -> None:` (стр. 222)
- `def PiggyBankRepayTests.test_withdraw_from_piggy_never_creates_debt(self) -> None:` (стр. 252)
- `def PiggyBankRepayTests.test_repay_over_debt_rejected(self) -> None:` (стр. 277)

### backend/tests/test_piggy_self_service_box.py (240 строк)

Классы и функции (10):

- `def build_init_data(telegram_id: str) -> str:` (стр. 23)
- `class PiggySelfServiceBoxTests(unittest.TestCase):` (стр. 27)
- `def PiggySelfServiceBoxTests.setUp(self) -> None:` (стр. 31)
- `def PiggySelfServiceBoxTests.tearDown(self) -> None:` (стр. 54)
- `def PiggySelfServiceBoxTests._set_staff_telegram_ids(self) -> None:` (стр. 67)
- `def PiggySelfServiceBoxTests._piggy_bank(self) -> dict:` (стр. 82)
- `def PiggySelfServiceBoxTests.test_helper_classifies_all_cases(self) -> None:` (стр. 90)
- `def PiggySelfServiceBoxTests.test_box_rental_revenue_in_self_service_bucket(self) -> None:` (стр. 123)
- `def PiggySelfServiceBoxTests.test_box_rental_deposit_in_self_service_piggy(self) -> None:` (стр. 157)
- `def PiggySelfServiceBoxTests.test_rental_in_wash_catalog_keeps_its_posting_and_wages_together(self) -> None:` (стр. 199)

### backend/tests/test_piggy_startup_migration.py (111 строк)

Классы и функции (4):

- `class PiggyStartupMigrationTests(unittest.TestCase):` (стр. 26)
- `def PiggyStartupMigrationTests.setUp(self) -> None:` (стр. 27)
- `def PiggyStartupMigrationTests.tearDown(self) -> None:` (стр. 43)
- `def PiggyStartupMigrationTests.test_backfill_links_one_to_one_and_rerun_is_noop(self) -> None:` (стр. 54)

### backend/tests/test_piggy_unified_balance.py (377 строк)

Классы и функции (18):

- `def build_init_data(telegram_id: str) -> str:` (стр. 28)
- `class PiggyUnifiedBalanceTests(unittest.TestCase):` (стр. 38)
- `def PiggyUnifiedBalanceTests.setUp(self) -> None:` (стр. 41)
- `def PiggyUnifiedBalanceTests.tearDown(self) -> None:` (стр. 76)
- `def PiggyUnifiedBalanceTests._piggy(self, **params: str) -> dict:` (стр. 91)
- `def PiggyUnifiedBalanceTests._cards(pb: dict) -> dict[str, float]:` (стр. 97)
- `def PiggyUnifiedBalanceTests._tx(self, db, group: str, ttype: str, amount: float, date: str, expense_id: str | None=None) -> str:` (стр. 106)
- `def PiggyUnifiedBalanceTests._expense(self, db, group: str, amount: float, date: str, *, category: str='Прочее', booking_id: str | None=None) -> str:` (стр. 117)
- `def PiggyUnifiedBalanceTests._income(self, db, group: str, amount: float, date: str) -> str:` (стр. 126)
- `def PiggyUnifiedBalanceTests._payroll(self, db, kind: str, amount: float, *, expense_id: str | None=None, income_id: str | None=None) -> None:` (стр. 134)
- `def PiggyUnifiedBalanceTests.test_wallet_and_export_include_budget_exactly_once(self) -> None:` (стр. 144)
- `def PiggyUnifiedBalanceTests.test_period_export_balances_stop_on_last_selected_day(self) -> None:` (стр. 171)
- `def PiggyUnifiedBalanceTests.test_session_reloads_owner_incomes(self) -> None:` (стр. 218)
- `def PiggyUnifiedBalanceTests.test_owner_export_filters_payroll_by_operation_day_and_group(self) -> None:` (стр. 226)
- `def PiggyUnifiedBalanceTests.test_cards_follow_unified_formula(self) -> None:` (стр. 249)
- `def PiggyUnifiedBalanceTests.test_friday_adjustment_reconciles_with_opening_and_daily_closing(self) -> None:` (стр. 300)
- `def PiggyUnifiedBalanceTests.test_payroll_does_not_change_piggy(self) -> None:` (стр. 337)
- `def PiggyUnifiedBalanceTests.test_weekly_balance_matches_card_on_saturday(self) -> None:` (стр. 349)

### backend/tests/test_piggy_window.py (105 строк)

Классы и функции (4):

- `def journal(request, monkeypatch):` (стр. 16)
- `def test_filtered_ledger_matches_full_history(journal):` (стр. 40)
- `def test_filtered_ledger_matches_full_history.movement(key, amount, day, kind='manual_deposit', **kwargs):` (стр. 65)
- `def test_filtered_ledger_matches_full_history.report(left, right, booking_id):` (стр. 88)

### backend/tests/test_reminder_export_queries.py (296 строк)

Классы и функции (17):

- `def store(monkeypatch, tmp_path):` (стр. 16)
- `def store.capture(conn, cursor, statement, params, context, many):` (стр. 31)
- `def _booking(models, client_id, key, day, status='completed', **kwargs):` (стр. 43)
- `def test_daily_cron_prepares_each_segment_once_and_personalizes_delivery(store, monkeypatch):` (стр. 51)
- `def test_daily_cron_prepares_each_segment_once_and_personalizes_delivery.counted(**kwargs):` (стр. 67)
- `def test_daily_cron_prepares_each_segment_once_and_personalizes_delivery.send(chat, *, file_name, content, **kwargs):` (стр. 73)
- `def test_daily_cron_skips_report_queries_without_recipients(store, monkeypatch):` (стр. 102)
- `def test_telegram_caption_uses_same_piggy_closing_as_owner_notification(store, monkeypatch):` (стр. 113)
- `def test_telegram_caption_uses_same_piggy_closing_as_owner_notification.send(chat, *, file_name, caption, content, **kwargs):` (стр. 134)
- `def test_daily_cron_counts_failed_segments_on_shared_read_error(store, monkeypatch):` (стр. 161)
- `def test_daily_cron_counts_failed_segments_on_shared_read_error.failed_read(*args, **kwargs):` (стр. 165)
- `def test_upcoming_reminders_load_clients_workers_and_services_in_batches(store):` (стр. 178)
- `def test_hourly_window_includes_midnight_and_legacy_dates(store, monkeypatch):` (стр. 207)
- `class test_hourly_window_includes_midnight_and_legacy_dates.Clock(datetime):` (стр. 210)
- `def test_hourly_window_includes_midnight_and_legacy_dates.Clock.now(cls, tz=None):` (стр. 212)
- `def test_last_completed_visit_is_unique_and_filtered_before_ranking(store):` (стр. 234)
- `def test_deposit_export_includes_all_balances_and_only_selected_movements(store):` (стр. 267)

### backend/tests/test_report_queries.py (276 строк)

Классы и функции (15):

- `def reports(tmp_path, monkeypatch):` (стр. 11)
- `def add_visits(reports, start, stop, day=DAY):` (стр. 44)
- `def read_report(reports, func, **kwargs):` (стр. 80)
- `def read_report.count(conn, cursor, statement, params, context, many):` (стр. 84)
- `def test_report_cost_does_not_scale_per_booking(reports):` (стр. 97)
- `def test_batch_boundary_and_postings_outside_booking_period(reports):` (стр. 133)
- `def test_worker_index_upgrades_existing_database(reports, monkeypatch):` (стр. 151)
- `def test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates(reports):` (стр. 164)
- `class test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates.CountedRows(list):` (стр. 168)
- `def test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates.CountedRows.__iter__(self):` (стр. 171)
- `def test_weekly_balances_use_one_pass_and_keep_outflows_outside_visible_dates.movement(key, delta, amount, group='wash', show=False):` (стр. 180)
- `def test_period_piggy_keeps_late_postings_unpaid_and_cancelled_visits(reports):` (стр. 214)
- `def test_period_piggy_keeps_late_postings_unpaid_and_cancelled_visits.capture(_, obj):` (стр. 228)
- `def test_wallet_and_daily_use_exact_ledger_amounts_without_hydrating_all_rows(reports):` (стр. 244)
- `def test_wallet_and_daily_use_exact_ledger_amounts_without_hydrating_all_rows.no_orm(_, obj):` (стр. 269)

### backend/tests/test_repro_piggy_cleanup.py (224 строк)

Классы и функции (9):

- `def build_init_data(telegram_id: str) -> str:` (стр. 25)
- `class ReproPiggyCleanup(unittest.TestCase):` (стр. 29)
- `def ReproPiggyCleanup.setUp(self) -> None:` (стр. 33)
- `def ReproPiggyCleanup.tearDown(self) -> None:` (стр. 59)
- `def ReproPiggyCleanup._set_staff_telegram_ids(self) -> None:` (стр. 72)
- `def ReproPiggyCleanup.auth_headers(token: str) -> dict[str, str]:` (стр. 86)
- `def ReproPiggyCleanup.next_active_date() -> str:` (стр. 90)
- `def ReproPiggyCleanup._seed(self) -> str:` (стр. 98)
- `def ReproPiggyCleanup.test_repro(self) -> None:` (стр. 147)

### backend/tests/test_risk_removal.py (254 строк)

Классы и функции (12):

- `def build_init_data(telegram_id: str) -> str:` (стр. 29)
- `class RiskRemovalTests(unittest.TestCase):` (стр. 33)
- `def RiskRemovalTests.setUp(self) -> None:` (стр. 37)
- `def RiskRemovalTests.tearDown(self) -> None:` (стр. 61)
- `def RiskRemovalTests._set_staff_telegram_ids(self) -> None:` (стр. 74)
- `def RiskRemovalTests._auth_headers(token: str) -> dict[str, str]:` (стр. 90)
- `def RiskRemovalTests._today() -> str:` (стр. 94)
- `def RiskRemovalTests._create_client(self) -> tuple[str, str]:` (стр. 97)
- `def RiskRemovalTests._create_completed_booking(self, client_id: str, client_phone: str, service_id: str, service_name: str, price: int) -> str:` (стр. 109)
- `def RiskRemovalTests.test_pay_salary_all_single_segment_goes_to_earned_bank(self) -> None:` (стр. 138)
- `def RiskRemovalTests.test_pay_salary_all_both_segments_rejected(self) -> None:` (стр. 160)
- `def RiskRemovalTests.test_repair_owner_shares_backfills_old_snapshot(self) -> None:` (стр. 173)

### backend/tests/test_salary_ledger.py (393 строк)

Классы и функции (17):

- `class SalaryLedgerTests(MoneyFixTestBase):` (стр. 12)
- `def SalaryLedgerTests.api(self, path, body=None, *, method=None, worker=False, status=200):` (стр. 13)
- `def SalaryLedgerTests.booking(self, worker='w1'):` (стр. 25)
- `def SalaryLedgerTests.test_owner_partial_and_full_payouts_are_subtracted_once(self):` (стр. 31)
- `def SalaryLedgerTests.test_owner_period_uses_booking_day_even_after_later_payout(self):` (стр. 66)
- `def SalaryLedgerTests.test_owner_payout_does_not_consume_an_older_period(self):` (стр. 90)
- `def SalaryLedgerTests.test_parallel_owner_payments_cannot_spend_the_same_balance_twice(self):` (стр. 128)
- `def SalaryLedgerTests.test_parallel_owner_payments_cannot_spend_the_same_balance_twice.pay(index):` (стр. 139)
- `def SalaryLedgerTests.test_detail_separates_main_and_extra_before_and_after_override(self):` (стр. 158)
- `def SalaryLedgerTests.test_extra_only_worker_sees_agreed_percentage_and_earnings(self):` (стр. 193)
- `def SalaryLedgerTests.test_duplicate_guard_distinguishes_operation_day_and_segment(self):` (стр. 213)
- `def SalaryLedgerTests.test_adjustment_preserves_date_and_segment_when_sign_changes(self):` (стр. 235)
- `def SalaryLedgerTests.test_invalid_payroll_period_cannot_commit_a_payment(self):` (стр. 276)
- `def SalaryLedgerTests.test_debt_repayment_cannot_be_changed_as_salary(self):` (стр. 295)
- `def SalaryLedgerTests.test_last_fraction_of_local_day_is_included_exactly_once(self):` (стр. 315)
- `def SalaryLedgerTests.test_legacy_payroll_rounds_each_line_like_the_register(self):` (стр. 340)
- `def SalaryLedgerTests.test_admin_can_retry_confirmed_payout_after_exhausting_balance(self):` (стр. 370)

### backend/tests/test_salary_segments.py (116 строк)

Классы и функции (4):

- `class SalarySegmentSplitTest(MoneyFixTestBase):` (стр. 13)
- `def SalarySegmentSplitTest._detail(self, segment: str) -> dict:` (стр. 16)
- `def SalarySegmentSplitTest._pay(self, segment: str, amount: int) -> dict:` (стр. 26)
- `def SalarySegmentSplitTest.test_payouts_and_shared_items_split_by_segment(self) -> None:` (стр. 43)

### backend/tests/test_security_hardening.py (67 строк)

Классы и функции (6):

- `def _signed_init_data(*, user: object, auth_date: int | None=None) -> str:` (стр. 16)
- `def test_accepts_valid_user_with_short_configurable_ttl() -> None:` (стр. 28)
- `def test_rejects_duplicate_query_keys() -> None:` (стр. 39)
- `def test_rejects_invalid_user_structure(user: object) -> None:` (стр. 47)
- `def test_rejects_future_auth_date_beyond_skew() -> None:` (стр. 52)
- `def test_rejects_expired_init_data_using_configured_ttl() -> None:` (стр. 61)

### backend/tests/test_service_formula_strict.py (295 строк)

Классы и функции (22):

- `class _Helpers(unittest.TestCase):` (стр. 20)
- `class FormulaTailValidatorTests(unittest.TestCase):` (стр. 29)
- `def FormulaTailValidatorTests.check(self, **kw) -> str | None:` (стр. 30)
- `def FormulaTailValidatorTests.test_valid(self) -> None:` (стр. 41)
- `def FormulaTailValidatorTests.test_tail(self) -> None:` (стр. 49)
- `def FormulaTailValidatorTests.test_formula_signature_normalizes(self) -> None:` (стр. 56)
- `def FormulaTailValidatorTests.test_formula_signature_normalizes.sign(**kw):` (стр. 59)
- `class FormulaStrictApiTests(_Helpers):` (стр. 75)
- `def FormulaStrictApiTests.services_payload(self) -> list[dict]:` (стр. 76)
- `def FormulaStrictApiTests.put_services(self, payload: list[dict]):` (стр. 84)
- `def FormulaStrictApiTests.test_save_blocks_tail_formula(self) -> None:` (стр. 88)
- `def FormulaStrictApiTests.test_legacy_tail_formula_does_not_block_other_services(self) -> None:` (стр. 107)
- `def FormulaStrictApiTests.test_legacy_tail_formula_cannot_be_changed_to_another_tail(self) -> None:` (стр. 128)
- `def FormulaStrictApiTests.test_new_service_with_tail_formula_rejected(self) -> None:` (стр. 154)
- `def FormulaStrictApiTests.test_legacy_tail_formula_can_be_fixed(self) -> None:` (стр. 175)
- `def FormulaStrictApiTests.test_owners_before_piggy_take_whole_remainder(self) -> None:` (стр. 193)
- `def FormulaStrictApiTests.test_valid_formulas_distribute_whole_price(self) -> None:` (стр. 202)
- `def FormulaStrictApiTests.piggy_sum(self, booking_id: str) -> int:` (стр. 230)
- `def FormulaStrictApiTests.recalc(self, dry_run: bool):` (стр. 233)
- `def FormulaStrictApiTests.test_recalc_history(self) -> None:` (стр. 238)
- `def FormulaStrictApiTests.test_recalc_keeps_paid_shares(self) -> None:` (стр. 265)
- `def FormulaStrictApiTests.test_recalc_refuses_with_tail_formula(self) -> None:` (стр. 286)

### backend/tests/test_service_resource_group_validation.py (395 строк)

Классы и функции (24):

- `class ServiceResourceGroupValidationTests(unittest.TestCase):` (стр. 17)
- `def ServiceResourceGroupValidationTests.setUp(self) -> None:` (стр. 24)
- `def ServiceResourceGroupValidationTests.tearDown(self) -> None:` (стр. 40)
- `def ServiceResourceGroupValidationTests.shutdown_app(self) -> None:` (стр. 46)
- `def ServiceResourceGroupValidationTests.restart_app(self) -> None:` (стр. 55)
- `def ServiceResourceGroupValidationTests.login_staff(self, login: str, password: str) -> str:` (стр. 64)
- `def ServiceResourceGroupValidationTests.auth_headers(token: str) -> dict[str, str]:` (стр. 73)
- `def ServiceResourceGroupValidationTests.next_active_date() -> str:` (стр. 77)
- `def ServiceResourceGroupValidationTests._bootstrap_services(self, owner_token: str) -> list[dict]:` (стр. 85)
- `def ServiceResourceGroupValidationTests._save(self, owner_token: str, services: list[dict]):` (стр. 91)
- `def ServiceResourceGroupValidationTests._create_expense(self, token: str, **kw) -> dict:` (стр. 98)
- `def ServiceResourceGroupValidationTests._withdraw(self, token: str, **kw) -> dict:` (стр. 106)
- `def ServiceResourceGroupValidationTests._tx_by_request_key(self, key: str) -> dict:` (стр. 116)
- `def ServiceResourceGroupValidationTests.test_expense_group_validation_rejects_garbage(self) -> None:` (стр. 130)
- `def ServiceResourceGroupValidationTests.test_general_withdraw_pair_survives_expense_edit(self) -> None:` (стр. 149)
- `def ServiceResourceGroupValidationTests.test_pair_follows_group_moves(self) -> None:` (стр. 174)
- `def ServiceResourceGroupValidationTests.test_standalone_general_expense_has_no_mirror(self) -> None:` (стр. 202)
- `def ServiceResourceGroupValidationTests.test_standalone_general_expense_has_no_mirror.mirror() -> object:` (стр. 211)
- `def ServiceResourceGroupValidationTests.test_invalid_resource_group_falls_back_to_category(self) -> None:` (стр. 231)
- `def ServiceResourceGroupValidationTests.test_valid_resource_group_override_preserved(self) -> None:` (стр. 250)
- `def ServiceResourceGroupValidationTests.test_invalid_piggy_target_cleared(self) -> None:` (стр. 260)
- `def ServiceResourceGroupValidationTests.test_valid_piggy_target_preserved(self) -> None:` (стр. 269)
- `def ServiceResourceGroupValidationTests.test_custom_split_round_trip_via_put_and_money_split(self) -> None:` (стр. 278)
- `def ServiceResourceGroupValidationTests.test_piggy_target_redirects_main_deposit(self) -> None:` (стр. 332)

### backend/tests/test_service_settings_guards.py (439 строк)

Классы и функции (32):

- `class ServiceSettingsGuardsTests(unittest.TestCase):` (стр. 22)
- `def ServiceSettingsGuardsTests.setUp(self) -> None:` (стр. 23)
- `def ServiceSettingsGuardsTests.tearDown(self) -> None:` (стр. 43)
- `def ServiceSettingsGuardsTests.login_staff(self, login: str, password: str) -> str:` (стр. 56)
- `def ServiceSettingsGuardsTests.auth_headers(token: str) -> dict[str, str]:` (стр. 64)
- `def ServiceSettingsGuardsTests._services(self, token: str) -> list[dict]:` (стр. 67)
- `def ServiceSettingsGuardsTests._save(self, token: str, services: list[dict]):` (стр. 73)
- `def ServiceSettingsGuardsTests.test_invalid_pay_type_rejected_422(self) -> None:` (стр. 80)
- `def ServiceSettingsGuardsTests.test_invalid_master_pay_type_rejected_422(self) -> None:` (стр. 87)
- `def ServiceSettingsGuardsTests.test_percent_clamped_to_100(self) -> None:` (стр. 94)
- `def ServiceSettingsGuardsTests.test_negative_fixed_clamped_to_zero(self) -> None:` (стр. 107)
- `def ServiceSettingsGuardsTests.test_negative_price_rejected_422(self) -> None:` (стр. 117)
- `def ServiceSettingsGuardsTests.test_partial_split_order_completed(self) -> None:` (стр. 124)
- `def ServiceSettingsGuardsTests.test_garbage_split_order_becomes_classic(self) -> None:` (стр. 137)
- `def ServiceSettingsGuardsTests.test_lenient_piggy_target_still_cleared(self) -> None:` (стр. 146)
- `def ServiceSettingsGuardsTests._preview(self, token: str, service: dict, price: int, percent: float=30.0) -> dict:` (стр. 156)
- `def ServiceSettingsGuardsTests.test_preview_matches_canonical_split(self) -> None:` (стр. 165)
- `def ServiceSettingsGuardsTests.test_preview_general_default_zero_and_target_routing(self) -> None:` (стр. 177)
- `def ServiceSettingsGuardsTests.test_preview_clamps_fixed_master(self) -> None:` (стр. 188)
- `def ServiceSettingsGuardsTests.test_preview_rejects_invalid_service(self) -> None:` (стр. 198)
- `def ServiceSettingsGuardsTests._wash_draft(self, token: str) -> dict:` (стр. 209)
- `def ServiceSettingsGuardsTests.test_preview_with_add_dop(self) -> None:` (стр. 216)
- `def ServiceSettingsGuardsTests.test_preview_with_add_and_subtract_dops(self) -> None:` (стр. 235)
- `def ServiceSettingsGuardsTests.test_preview_with_subtract_dop(self) -> None:` (стр. 259)
- `def ServiceSettingsGuardsTests.test_preview_with_outsource_dop(self) -> None:` (стр. 277)
- `def ServiceSettingsGuardsTests.test_preview_with_complaint_penalty(self) -> None:` (стр. 294)
- `def ServiceSettingsGuardsTests.test_preview_rejects_bad_dop(self) -> None:` (стр. 308)
- `def ServiceSettingsGuardsTests.test_preview_trace_classic(self) -> None:` (стр. 320)
- `def ServiceSettingsGuardsTests.test_preview_trace_pipeline_piggy_first(self) -> None:` (стр. 335)
- `def ServiceSettingsGuardsTests.test_preview_trace_with_dop(self) -> None:` (стр. 351)
- `def ServiceSettingsGuardsTests.test_preview_dop_uses_reference_service_settings(self) -> None:` (стр. 369)
- `def ServiceSettingsGuardsTests.test_snapshot_column_migration_adds_and_reruns(self) -> None:` (стр. 394)

### backend/tests/test_session_queries.py (474 строк)

Классы и функции (23):

- `def database(monkeypatch, tmp_path):` (стр. 11)
- `def add_bookings(database, first, count):` (стр. 59)
- `def bootstrap(database, role, actor=None, **options):` (стр. 78)
- `def bootstrap.capture(conn, cursor, statement, params, context, many):` (стр. 83)
- `def test_session_queries_do_not_grow_per_completed_booking(database, role):` (стр. 94)
- `def test_client_reads_complaints_only_for_visible_assignments(database):` (стр. 130)
- `def test_extra_worker_sees_adjusted_percent_but_only_own_complaints(database):` (стр. 142)
- `def test_compact_dashboard_keeps_recent_future_and_unresolved_visits(database, monkeypatch, role):` (стр. 155)
- `def test_booking_percent_skips_dates_only_below_threshold(database, monkeypatch):` (стр. 187)
- `def test_booking_percent_skips_dates_only_below_threshold.adjusted(assigned, rows):` (стр. 197)
- `def test_booking_history_pages_complete_compact_session(database, monkeypatch, role):` (стр. 209)
- `def test_booking_history_forbids_other_roles(database, role):` (стр. 249)
- `def test_booking_history_rejects_invalid_boundary(database, before):` (стр. 259)
- `def test_compact_other_roles_keep_visits_and_payroll_totals(database, role):` (стр. 267)
- `def test_compact_other_roles_keep_visits_and_payroll_totals.payroll(data):` (стр. 291)
- `def test_staff_dashboard_and_scoped_history_cover_full_session(database, monkeypatch, role, actor):` (стр. 307)
- `def test_staff_history_and_personal_summary_require_correct_role(database, role):` (стр. 350)
- `def test_admin_payroll_preview_keeps_full_totals(database, limit):` (стр. 363)
- `def test_payroll_save_keeps_omitted_shift_rate_and_can_skip_recalculation(database, monkeypatch):` (стр. 379)
- `def test_payroll_save_keeps_omitted_shift_rate_and_can_skip_recalculation.save(**changes):` (стр. 384)
- `def test_payroll_orders_by_calendar_date_and_counts_both_formats(database):` (стр. 400)
- `def test_versioned_session_bounds_history_and_paginates_without_losing_clients(database, role, monkeypatch):` (стр. 422)
- `def test_directory_denies_non_staff_clients_and_workers(database, role):` (стр. 470)

### backend/tests/test_session_read_only.py (146 строк)

Классы и функции (11):

- `def database(monkeypatch, tmp_path):` (стр. 15)
- `def read_db(database):` (стр. 48)
- `def read_db.forbid_write(conn, cursor, statement, params, context, many):` (стр. 53)
- `def session_for(role):` (стр. 60)
- `def test_staff_queue_releases_connection_and_does_not_delay_clients(database):` (стр. 64)
- `async def test_staff_queue_releases_connection_and_does_not_delay_clients.check():` (стр. 67)
- `async def test_staff_queue_releases_connection_and_does_not_delay_clients.check.open_session(role):` (стр. 76)
- `def test_missing_settings_are_read_without_writes(read_db, role, options):` (стр. 102)
- `def test_shift_and_content_defaults_do_not_require_writes(read_db):` (стр. 114)
- `def test_explicit_worker_settings_and_vehicle_updates_persist(database):` (стр. 121)
- `def test_overdue_bookings_are_still_marked_in_the_database(database):` (стр. 139)

### backend/tests/test_slot_guards.py (568 строк)

Классы и функции (26):

- `def build_init_data(telegram_id: str) -> str:` (стр. 34)
- `class SlotGuardTests(unittest.TestCase):` (стр. 38)
- `def SlotGuardTests.setUp(self) -> None:` (стр. 42)
- `def SlotGuardTests.tearDown(self) -> None:` (стр. 65)
- `def SlotGuardTests.shutdown_app(self) -> None:` (стр. 75)
- `def SlotGuardTests.restart_app(self) -> None:` (стр. 86)
- `def SlotGuardTests._set_staff_telegram_ids(self) -> None:` (стр. 94)
- `def SlotGuardTests.next_active_date() -> str:` (стр. 109)
- `def SlotGuardTests.booking_payload(self, time: str, key: str | None=None) -> dict:` (стр. 117)
- `def SlotGuardTests.slot_count(self, time: str) -> int:` (стр. 139)
- `def SlotGuardTests.test_double_submit_same_slot_second_gets_409(self) -> None:` (стр. 160)
- `def SlotGuardTests.test_double_submit_same_slot_second_gets_409.target(client: TestClient) -> None:` (стр. 169)
- `def SlotGuardTests.test_same_op_key_replays_same_booking(self) -> None:` (стр. 193)
- `def SlotGuardTests.test_different_keys_same_slot_second_gets_409(self) -> None:` (стр. 210)
- `def SlotGuardTests.test_update_reschedule_to_busy_slot_gets_409(self) -> None:` (стр. 225)
- `def SlotGuardTests.test_freed_slot_is_reusable(self) -> None:` (стр. 245)
- `def SlotGuardTests.test_completed_slot_does_not_block_new_booking(self) -> None:` (стр. 265)
- `def SlotGuardTests.test_completed_booking_ignores_working_hours(self) -> None:` (стр. 287)
- `def SlotGuardTests.test_dirty_data_defers_slot_migration(self) -> None:` (стр. 319)
- `def SlotGuardTests.test_expense_double_submit_single_row(self) -> None:` (стр. 404)
- `def SlotGuardTests.test_income_double_submit_single_row(self) -> None:` (стр. 439)
- `def SlotGuardTests.test_manual_stock_writeoff_logs_actual_quantity(self) -> None:` (стр. 472)
- `def SlotGuardTests.test_stock_writeoff_clamp_preserved(self) -> None:` (стр. 487)
- `def SlotGuardTests.test_extra_migrations_registry_order(self) -> None:` (стр. 532)
- `def SlotGuardTests.test_extra_migrations_registry_order.first() -> str:` (стр. 538)
- `def SlotGuardTests.test_extra_migrations_registry_order.second() -> str:` (стр. 542)

### backend/tests/test_storage_runtime.py (171 строк)

Классы и функции (10):

- `def environment():` (стр. 18)
- `def settings(tmp_path, dotenv, *, cwd=None, expected=0, **extra):` (стр. 23)
- `def make_db(path: Path):` (стр. 47)
- `def test_storage_dotenv_uses_same_location_from_root_and_backend(tmp_path):` (стр. 55)
- `def test_storage_keeps_old_installation_and_refuses_ambiguous_choice(tmp_path):` (стр. 65)
- `def test_storage_priority_for_explicit_database_and_uploads(tmp_path):` (стр. 82)
- `def legacy_command(folder, name, database=None):` (стр. 98)
- `def legacy_commands(tmp_path):` (стр. 109)
- `def test_old_commands_only_open_explicit_existing_file(tmp_path, name, legacy_commands):` (стр. 130)
- `def test_old_command_rolls_back_first_booking_if_second_fails(tmp_path, legacy_commands):` (стр. 161)

### backend/tests/test_subtract_fits_net.py (188 строк)

Классы и функции (15):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class SubtractFitsNetTests(unittest.TestCase):` (стр. 28)
- `def SubtractFitsNetTests.setUp(self) -> None:` (стр. 32)
- `def SubtractFitsNetTests.tearDown(self) -> None:` (стр. 52)
- `def SubtractFitsNetTests.shutdown_app(self) -> None:` (стр. 58)
- `def SubtractFitsNetTests.restart_app(self) -> None:` (стр. 67)
- `def SubtractFitsNetTests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def SubtractFitsNetTests.auth_headers(token: str) -> dict[str, str]:` (стр. 91)
- `def SubtractFitsNetTests.next_active_date() -> str:` (стр. 95)
- `def SubtractFitsNetTests.create_booking(self, price: int) -> dict:` (стр. 103)
- `def SubtractFitsNetTests.add_subtract(self, booking_id: str, price: int):` (стр. 128)
- `def SubtractFitsNetTests.test_add_subtract_bigger_than_net_returns_400(self) -> None:` (стр. 144)
- `def SubtractFitsNetTests.test_add_subtract_within_net_works(self) -> None:` (стр. 150)
- `def SubtractFitsNetTests.test_update_subtract_beyond_net_returns_400(self) -> None:` (стр. 155)
- `def SubtractFitsNetTests.test_piggy_deposits_never_exceed_check(self) -> None:` (стр. 167)

### backend/tests/test_transaction_integrity.py (1025 строк)

Классы и функции (48):

- `def test_concurrent_deposit_requests(crm):` (стр. 25)
- `def test_concurrent_deposit_requests.topup(value):` (стр. 26)
- `def test_replay_is_bound_to_client_actor_operation_and_data(crm):` (стр. 40)
- `def test_protect_deposit_and_history(crm, plan, expected):` (стр. 59)
- `def test_legacy_orphan_blocks_settlement(crm):` (стр. 82)
- `def test_new_catalog_and_legacy_name_use_same_service(crm):` (стр. 93)
- `def test_multiple_masters_still_allowed_and_replay_cannot_change_time(crm):` (стр. 104)
- `def test_parallel_completion_stock_and_resubmission(crm):` (стр. 116)
- `def test_material_cap_and_automatic_reset(crm, count):` (стр. 134)
- `def test_paid_owner_share_keeps_basis_and_expense(crm, partial):` (стр. 153)
- `def _populate_reset_history(crm):` (стр. 184)
- `def _reset_contents(db, m):` (стр. 224)
- `def test_reset_plan_preview_rollback_and_second_reset(crm, monkeypatch):` (стр. 231)
- `def test_reset_plan_preview_rollback_and_second_reset.fault(*args, **kwargs):` (стр. 245)
- `def test_reset_plan_preview_rollback_and_second_reset.owners(contents):` (стр. 282)
- `def test_expanded_reset_requires_new_consent_from_same_owner(crm):` (стр. 290)
- `def test_failed_patch_rolls_back_money_stock_and_status_before_retry(crm, monkeypatch):` (стр. 306)
- `def test_failed_patch_rolls_back_money_stock_and_status_before_retry.fault(db, *args):` (стр. 313)
- `def test_stock_receipt_replay_and_subtree_consistency(crm):` (стр. 336)
- `def test_earnings_match_completion_with_materials_and_additional_workers(crm):` (стр. 364)
- `def test_migrate_copy_of_legacy_schema_without_losing_values(crm, isolated_data_dir, capsys):` (стр. 398)
- `def test_cold_start_retries_reference_data_after_interruption(crm, monkeypatch):` (стр. 481)
- `def test_cold_start_retries_reference_data_after_interruption.interrupted(db):` (стр. 492)
- `def test_payout_preserves_all_booking_links_and_rounding_after_cancellation(crm):` (стр. 514)
- `def test_partial_payout_and_booking_deletion_never_lose_the_basis(crm):` (стр. 551)
- `def test_partial_payout_and_booking_deletion_never_lose_the_basis.submit(action):` (стр. 558)
- `def test_payout_sees_cancellation_from_concurrent_edit(crm):` (стр. 581)
- `def test_payout_sees_cancellation_from_concurrent_edit.before_read(conn, cursor, statement, params, context, many):` (стр. 595)
- `def test_payout_sees_cancellation_from_concurrent_edit.payout():` (стр. 601)
- `def test_lookup_after_lost_reply_is_read_only_and_bound_to_the_same_request(crm, path, fields, changed):` (стр. 637)
- `def test_worker_percent_survives_reload_and_matches_payroll(crm, percent, payment):` (стр. 659)
- `def test_upgrade_historical_postgres_worker_percent_preserves_values(crm, monkeypatch, legacy_int):` (стр. 678)
- `def test_upgrade_historical_postgres_worker_percent_preserves_values.snapshot():` (стр. 686)
- `def test_worker_override_rechecks_assignment_after_lock(crm, monkeypatch, concurrent_change):` (стр. 727)
- `def test_worker_override_rechecks_assignment_after_lock.before_lock(db, model, key, **options):` (стр. 740)
- `def test_money_flow_uses_branch_day_for_night_payout(crm, monkeypatch):` (стр. 766)
- `def test_money_flow_uses_branch_day_for_night_payout.report(day):` (стр. 783)
- `def test_invalid_nested_amount_returns_422_without_writing_or_echoing_payload(crm):` (стр. 799)
- `def test_settings_error_does_not_grant_extra_rights(crm, monkeypatch):` (стр. 814)
- `def test_settings_error_does_not_grant_extra_rights.broken_config():` (стр. 818)
- `def test_completed_booking_needs_a_calendar_day_and_can_omit_clock_time(crm):` (стр. 827)
- `def test_restore_deposit_wash_from_previous_version(crm, period):` (стр. 865)
- `def test_stock_expense_cannot_be_desynchronized_in_budget(crm):` (стр. 913)
- `def test_credit_split_cannot_allocate_the_posted_piggy_twice(crm):` (стр. 930)
- `def test_split_retains_historical_owner_obligations(crm, paid):` (стр. 946)
- `def test_worker_override_cannot_spend_paid_owner_share_again(crm):` (стр. 967)
- `def test_trash_restore_and_removal_are_mutually_exclusive(crm, stale):` (стр. 992)
- `def test_trash_restore_and_removal_are_mutually_exclusive.send(action):` (стр. 1006)

### backend/tests/test_upload_security.py (88 строк)

Классы и функции (14):

- `class FakeDb:` (стр. 14)
- `def FakeDb.__init__(self, *, fail_commit: bool=False) -> None:` (стр. 15)
- `def FakeDb.add(self, value) -> None:` (стр. 20)
- `def FakeDb.commit(self) -> None:` (стр. 23)
- `def FakeDb.rollback(self) -> None:` (стр. 27)
- `def FakeDb.get(self, model, key):` (стр. 30)
- `def upload(name: str, content: bytes, content_type: str='application/octet-stream') -> UploadFile:` (стр. 34)
- `def run_upload(monkeypatch, tmp_path: Path, file: UploadFile, *, limit: int=1024, fail_commit: bool=False):` (стр. 38)
- `def test_valid_png_is_saved_with_server_mime(monkeypatch, tmp_path) -> None:` (стр. 46)
- `def test_oversize_upload_is_rejected_and_cleaned(monkeypatch, tmp_path) -> None:` (стр. 57)
- `def test_spoofed_extension_is_rejected(monkeypatch, tmp_path) -> None:` (стр. 64)
- `def test_svg_is_rejected(monkeypatch, tmp_path) -> None:` (стр. 71)
- `def test_db_failure_removes_final_and_temp_files(monkeypatch, tmp_path) -> None:` (стр. 78)
- `def test_upload_headers_are_safe() -> None:` (стр. 84)

### backend/tests/test_v1_gaps.py (237 строк)

Классы и функции (15):

- `def build_init_data(telegram_id: str) -> str:` (стр. 18)
- `class CoverageGapsTests(unittest.TestCase):` (стр. 22)
- `def CoverageGapsTests.setUp(self) -> None:` (стр. 27)
- `def CoverageGapsTests.tearDown(self) -> None:` (стр. 48)
- `def CoverageGapsTests.shutdown_app(self) -> None:` (стр. 54)
- `def CoverageGapsTests.restart_app(self) -> None:` (стр. 63)
- `def CoverageGapsTests._set_staff_telegram_ids(self) -> None:` (стр. 72)
- `def CoverageGapsTests.test_save_boxes_roundtrip_and_group_scoped_delete(self) -> None:` (стр. 90)
- `def CoverageGapsTests.test_save_boxes_forbidden_for_worker(self) -> None:` (стр. 119)
- `def CoverageGapsTests.test_save_schedule_roundtrip(self) -> None:` (стр. 127)
- `def CoverageGapsTests.test_submit_contact_accepts_and_escapes(self) -> None:` (стр. 141)
- `def CoverageGapsTests.test_penalty_revoke_lifecycle(self) -> None:` (стр. 155)
- `def CoverageGapsTests.test_piggy_bank_readable_by_owner(self) -> None:` (стр. 186)
- `def CoverageGapsTests.test_telegram_link_code_generate_and_confirm(self) -> None:` (стр. 193)
- `def CoverageGapsTests.test_owner_salary_detail_readable_by_owner_only(self) -> None:` (стр. 220)

### backend/tests/test_wallet_query_budget.py (115 строк)

Классы и функции (9):

- `def build_init_data(telegram_id: str) -> str:` (стр. 26)
- `class WalletQueryBudgetTests(unittest.TestCase):` (стр. 30)
- `def WalletQueryBudgetTests.setUp(self) -> None:` (стр. 33)
- `def WalletQueryBudgetTests.tearDown(self) -> None:` (стр. 52)
- `def WalletQueryBudgetTests.shutdown_app(self) -> None:` (стр. 58)
- `def WalletQueryBudgetTests.restart_app(self) -> None:` (стр. 67)
- `def WalletQueryBudgetTests._set_staff_telegram_ids(self) -> None:` (стр. 76)
- `def WalletQueryBudgetTests.test_wallet_query_count_within_budget(self) -> None:` (стр. 89)
- `def WalletQueryBudgetTests.test_wallet_query_count_within_budget.before_cursor_execute(conn, cursor, statement, parameters, context, executemany):` (стр. 94)

### backend/tests/test_watchdog.py (83 строк)

Классы и функции (4):

- `def watchdog(tmp_path, monkeypatch):` (стр. 14)
- `def test_stop_only_the_owned_child_keep_other_bot_and_existing_log(watchdog, tmp_path):` (стр. 26)
- `def test_tunnel_must_be_explicitly_safe_and_use_polling(watchdog, monkeypatch, tmp_path):` (стр. 64)
- `def test_only_one_watchdog_per_directory(watchdog, tmp_path):` (стр. 76)

### backend/tests/test_worker_additional_services.py (267 строк)

Классы и функции (15):

- `def build_init_data(telegram_id: str) -> str:` (стр. 28)
- `class WorkerAdditionalServiceTests(unittest.TestCase):` (стр. 33)
- `def WorkerAdditionalServiceTests.setUp(self) -> None:` (стр. 39)
- `def WorkerAdditionalServiceTests.tearDown(self) -> None:` (стр. 64)
- `def WorkerAdditionalServiceTests._set_staff_telegram_ids(self) -> None:` (стр. 81)
- `def WorkerAdditionalServiceTests._auth_headers(token: str) -> dict[str, str]:` (стр. 97)
- `def WorkerAdditionalServiceTests._today() -> str:` (стр. 101)
- `def WorkerAdditionalServiceTests._create_client(self) -> tuple[str, str]:` (стр. 109)
- `def WorkerAdditionalServiceTests._create_booking(self, *, main_worker_id: str='w2', status: str='new', date: str | None=None) -> str:` (стр. 128)
- `def WorkerAdditionalServiceTests._add_additional_service(self, booking_id: str, *, name: str='Полировка', price: int=2000, percent: int=50) -> dict:` (стр. 161)
- `def WorkerAdditionalServiceTests._worker_bootstrap(self) -> dict:` (стр. 179)
- `def WorkerAdditionalServiceTests.test_worker_sees_booking_with_only_additional_service_in_bootstrap(self) -> None:` (стр. 190)
- `def WorkerAdditionalServiceTests.test_worker_without_links_does_not_see_booking(self) -> None:` (стр. 213)
- `def WorkerAdditionalServiceTests.test_worker_salary_detail_includes_additional_service_earnings(self) -> None:` (стр. 220)
- `def WorkerAdditionalServiceTests.test_creating_additional_service_notifies_assigned_worker(self) -> None:` (стр. 237)

### backend/tests/test_worker_broadcast.py (283 строк)

Классы и функции (13):

- `class WorkerBroadcastTests(unittest.TestCase):` (стр. 17)
- `def WorkerBroadcastTests.setUp(self) -> None:` (стр. 18)
- `def WorkerBroadcastTests.tearDown(self) -> None:` (стр. 35)
- `def WorkerBroadcastTests.shutdown_app(self) -> None:` (стр. 41)
- `def WorkerBroadcastTests.restart_app(self) -> None:` (стр. 50)
- `def WorkerBroadcastTests.login_staff(self, login: str, password: str) -> str:` (стр. 59)
- `def WorkerBroadcastTests.auth_headers(token: str) -> dict[str, str]:` (стр. 68)
- `def WorkerBroadcastTests.disable_owner_two_factor(self) -> None:` (стр. 71)
- `def WorkerBroadcastTests.test_owner_broadcast_reaches_all_workers_and_claim_flow(self) -> None:` (стр. 82)
- `def WorkerBroadcastTests.test_broadcast_forbidden_for_worker_and_empty(self) -> None:` (стр. 167)
- `def WorkerBroadcastTests.test_list_notifications_returns_only_own(self) -> None:` (стр. 190)
- `def WorkerBroadcastTests.test_selective_broadcast_only_chosen_master_gets_it(self) -> None:` (стр. 231)
- `def WorkerBroadcastTests.test_selective_broadcast_rejects_bad_selection(self) -> None:` (стр. 263)

### backend/tests/test_worker_calendar.py (266 строк)

Классы и функции (16):

- `def build_init_data(telegram_id: str) -> str:` (стр. 29)
- `class WorkerCalendarTests(unittest.TestCase):` (стр. 34)
- `def WorkerCalendarTests.setUp(self) -> None:` (стр. 40)
- `def WorkerCalendarTests.tearDown(self) -> None:` (стр. 65)
- `def WorkerCalendarTests._set_staff_telegram_ids(self) -> None:` (стр. 82)
- `def WorkerCalendarTests._auth_headers(token: str) -> dict[str, str]:` (стр. 98)
- `def WorkerCalendarTests._next_active_date() -> str:` (стр. 102)
- `def WorkerCalendarTests._create_client(self) -> tuple[str, str]:` (стр. 110)
- `def WorkerCalendarTests._create_booking(self, *, worker_id: str='w2', status: str='new', time: str='10:00') -> str:` (стр. 129)
- `def WorkerCalendarTests.test_worker_sees_own_bookings(self) -> None:` (стр. 160)
- `def WorkerCalendarTests.test_worker_does_not_see_bookings_of_other_workers(self) -> None:` (стр. 174)
- `def WorkerCalendarTests.test_worker_sees_booking_with_only_additional_service(self) -> None:` (стр. 186)
- `def WorkerCalendarTests.test_worker_calendar_omits_sensitive_fields(self) -> None:` (стр. 221)
- `def WorkerCalendarTests.test_worker_calendar_excludes_cancelled_bookings(self) -> None:` (стр. 234)
- `def WorkerCalendarTests.test_worker_calendar_forbidden_for_owner(self) -> None:` (стр. 253)
- `def WorkerCalendarTests.test_worker_calendar_forbidden_without_auth(self) -> None:` (стр. 260)

### backend/tests/test_worker_calendar_window.py (58 строк)

Классы и функции (3):

- `def test_calendar_month_filters_before_loading_and_preserves_assignments(db):` (стр. 12)
- `def test_calendar_rejects_invalid_month(db, month):` (стр. 45)
- `def test_calendar_month_still_requires_worker(db):` (стр. 53)

### backend/tests/test_worker_car_search.py (369 строк)

Классы и функции (23):

- `def build_init_data(telegram_id: str) -> str:` (стр. 30)
- `class WorkerCarSearchTests(unittest.TestCase):` (стр. 35)
- `def WorkerCarSearchTests.setUp(self) -> None:` (стр. 41)
- `def WorkerCarSearchTests.tearDown(self) -> None:` (стр. 66)
- `def WorkerCarSearchTests._set_staff_telegram_ids(self) -> None:` (стр. 83)
- `def WorkerCarSearchTests._auth_headers(token: str) -> dict[str, str]:` (стр. 99)
- `def WorkerCarSearchTests._next_active_date() -> str:` (стр. 103)
- `def WorkerCarSearchTests._today_label() -> str:` (стр. 112)
- `def WorkerCarSearchTests._create_client(self) -> tuple[str, str]:` (стр. 115)
- `def WorkerCarSearchTests._create_booking(self, *, worker_id: str='w1', status: str='new', time: str='10:00') -> str:` (стр. 134)
- `def WorkerCarSearchTests._create_booking_direct(self, *, date: str, plate: str='M001AA', car: str='BMW', client_name: str='Тест Клиент', status: str='new', worker_id: str='w1') -> str:` (стр. 161)
- `def WorkerCarSearchTests.test_worker_searches_by_plate_case_insensitive(self) -> None:` (стр. 222)
- `def WorkerCarSearchTests.test_worker_searches_by_plate_with_spaces_and_dashes(self) -> None:` (стр. 234)
- `def WorkerCarSearchTests.test_worker_searches_by_car_model(self) -> None:` (стр. 246)
- `def WorkerCarSearchTests.test_worker_searches_by_client_name(self) -> None:` (стр. 258)
- `def WorkerCarSearchTests.test_worker_search_no_match_returns_empty_list(self) -> None:` (стр. 270)
- `def WorkerCarSearchTests.test_worker_search_empty_query_returns_today_only(self) -> None:` (стр. 281)
- `def WorkerCarSearchTests.test_worker_search_respects_date_param(self) -> None:` (стр. 295)
- `def WorkerCarSearchTests.test_worker_search_excludes_cancelled(self) -> None:` (стр. 308)
- `def WorkerCarSearchTests.test_worker_search_reports_workers_on_booking(self) -> None:` (стр. 328)
- `def WorkerCarSearchTests.test_worker_search_excludes_other_workers_bookings(self) -> None:` (стр. 341)
- `def WorkerCarSearchTests.test_worker_search_forbidden_for_owner(self) -> None:` (стр. 355)
- `def WorkerCarSearchTests.test_worker_search_forbidden_without_auth(self) -> None:` (стр. 363)

### backend/tests/test_worker_percent_cap.py (207 строк)

Классы и функции (16):

- `def build_init_data(telegram_id: str) -> str:` (стр. 24)
- `class WorkerPercentCapTests(unittest.TestCase):` (стр. 28)
- `def WorkerPercentCapTests.setUp(self) -> None:` (стр. 31)
- `def WorkerPercentCapTests.tearDown(self) -> None:` (стр. 50)
- `def WorkerPercentCapTests.shutdown_app(self) -> None:` (стр. 56)
- `def WorkerPercentCapTests.restart_app(self) -> None:` (стр. 65)
- `def WorkerPercentCapTests._set_staff_telegram_ids(self) -> None:` (стр. 74)
- `def WorkerPercentCapTests.auth_headers(token: str) -> dict[str, str]:` (стр. 88)
- `def WorkerPercentCapTests.next_active_date() -> str:` (стр. 92)
- `def WorkerPercentCapTests.create_booking(self, workers: list[dict]):` (стр. 100)
- `def WorkerPercentCapTests.two_hundred_percent_crew(self) -> list[dict]:` (стр. 123)
- `def WorkerPercentCapTests.test_create_booking_with_percent_sum_over_100_returns_400(self) -> None:` (стр. 129)
- `def WorkerPercentCapTests.test_create_booking_with_percent_sum_100_works(self) -> None:` (стр. 134)
- `def WorkerPercentCapTests.test_patch_booking_workers_over_100_returns_400(self) -> None:` (стр. 141)
- `def WorkerPercentCapTests.test_add_service_with_percent_sum_over_100_returns_400(self) -> None:` (стр. 154)
- `def WorkerPercentCapTests.test_update_service_workers_over_100_returns_400(self) -> None:` (стр. 176)

### backend/tests/test_worker_search_queries.py (127 строк)

Классы и функции (7):

- `def db(monkeypatch, tmp_path):` (стр. 17)
- `def _visit(i, *, worker='w1', car='Волга', day=DAY, **values):` (стр. 40)
- `def _record_queries(db):` (стр. 54)
- `def _record_queries.statement(conn, cursor, sql, parameters, context, executemany):` (стр. 60)
- `def _record_queries.track(session, instance):` (стр. 65)
- `def test_search_loads_only_first_50_matches_after_nonmatching_batch(db):` (стр. 72)
- `def test_search_and_calendar_share_permissions_and_additional_services(db):` (стр. 95)

### backend/tests/test_xlsx_neutralization.py (70 строк)

Классы и функции (4):

- `class XlsxNeutralizationTests(unittest.TestCase):` (стр. 19)
- `def XlsxNeutralizationTests.test_helper_prefixes_dangerous_leads(self) -> None:` (стр. 20)
- `def XlsxNeutralizationTests.test_helper_leaves_safe_values_alone(self) -> None:` (стр. 37)
- `def XlsxNeutralizationTests.test_append_sheet_roundtrip_neutralizes(self) -> None:` (стр. 46)

## Frontend — CRM-минапп (frontend/src)

### frontend/src/app/api.test.ts (73 строк)

- `garble` (стр. 4) — локальный
- `respond` (стр. 8) — локальный
- `data` (стр. 17) — локальный
- `name` (стр. 26) — локальный
- `key` (стр. 27) — локальный
- `price` (стр. 28) — локальный
- `brokenPrice` (стр. 29) — локальный
- `key` (стр. 35) — локальный
- `lookup` (стр. 50) — локальный
- `first` (стр. 57) — локальный
- `lookup` (стр. 58) — локальный
- `first` (стр. 66) — локальный
- `send` (стр. 67) — локальный
- `fail` (стр. 68) — локальный

### frontend/src/app/api.ts (460 строк)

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
- `getDownloadFileName` (стр. 251) — локальный
- `disposition` (стр. 252) — локальный
- `utf8Match` (стр. 253) — локальный
- `plainMatch` (стр. 261) — локальный
- `raw` (стр. 263) — локальный
- `getTelegramWebApp` (стр. 276)
- `getTelegramInitData` (стр. 280)
- `setupTelegramWebApp` (стр. 293)
- `tg` (стр. 294) — локальный
- `isDark` (стр. 315) — локальный
- `isInsideTelegram` (стр. 321)
- `recoverSubmission` (стр. 333)
- `apiRequest` (стр. 348)
- `publicContact` (стр. 355) — локальный
- `initData` (стр. 356) — локальный
- `response` (стр. 361) — локальный
- `detail` (стр. 370) — локальный
- `raw` (стр. 393) — локальный
- `apiDownload` (стр. 397)
- `initData` (стр. 399) — локальный
- `response` (стр. 404) — локальный
- `fileName` (стр. 413) — локальный
- `blob` (стр. 414) — локальный
- `objectUrl` (стр. 415) — локальный
- `anchor` (стр. 416) — локальный
- `apiUploadFile` (стр. 426)
- `initData` (стр. 427) — локальный
- `formData` (стр. 428) — локальный
- `response` (стр. 430) — локальный
- `uploaded` (стр. 438) — локальный
- `apiBlobUrl` (стр. 442)
- `initData` (стр. 444) — локальный
- `response` (стр. 449) — локальный
- `blob` (стр. 458) — локальный

### frontend/src/app/App.tsx (521 строк)

- `LandingPage` (стр. 37) — локальный
- `WorksPage` (стр. 38) — локальный
- `ConsentDialog` (стр. 39) — локальный
- `ClientApp` (стр. 40) — локальный
- `AdminApp` (стр. 41) — локальный
- `WorkerApp` (стр. 42) — локальный
- `OwnerApp` (стр. 43) — локальный
- `WelcomeScreen` (стр. 54) — локальный
- `desktopGuest` (стр. 63) — локальный
- `bg` (стр. 75) — локальный
- `text` (стр. 76) — локальный
- `sub` (стр. 77) — локальный
- `primary` (стр. 78) — локальный
- `glass` (стр. 79) — локальный
- `inputCls` (стр. 82) — локальный
- `validate` (стр. 84) — локальный
- `nameError` (стр. 86) — локальный
- `carError` (стр. 87) — локальный
- `plateError` (стр. 88) — локальный
- `handleClientSubmit` (стр. 97) — локальный
- `message` (стр. 108) — локальный
- `handleStaffLink` (стр. 113) — локальный
- `message` (стр. 119) — локальный
- `navRef` (стр. 124) — локальный
- `handleBack` (стр. 127) — локальный
- `AppContent` (стр. 407) — локальный
- `fallback` (стр. 409) — локальный
- `SignedInApp` (стр. 421) — локальный
- `usePath` (стр. 490) — локальный
- `onPopState` (стр. 493) — локальный
- `App` (стр. 500)
- `path` (стр. 502) — локальный

### frontend/src/app/components/admin/AdminApp.tsx (3073 строк)

- `AdminPayrollPage` (стр. 53) — локальный
- `AdminStatsPage` (стр. 54) — локальный
- `AdminClientsPage` (стр. 55) — локальный
- `AdminStockPage` (стр. 56) — локальный
- `AdminEmployeesPage` (стр. 57) — локальный
- `STOCK_UNITS` (стр. 82) — локальный
- `isDetailingService` (стр. 83) — локальный
- `serviceResourceGroup` (стр. 87) — локальный
- `hasManualScheduling` (стр. 91) — локальный
- `bookingBoxesForService` (стр. 95) — локальный
- `bookingLocationLabel` (стр. 103) — локальный
- `parseBookingMinutes` (стр. 107) — локальный
- `match` (стр. 108) — локальный
- `hours` (стр. 110) — локальный
- `minutes` (стр. 111) — локальный
- `bookingBlocksBox` (стр. 116) — локальный
- `nextStart` (стр. 119) — локальный
- `existingStart` (стр. 120) — локальный
- `nextEnd` (стр. 122) — локальный
- `existingEnd` (стр. 123) — локальный
- `pickDefaultBookingBox` (стр. 127) — локальный
- `resourceGroup` (стр. 136) — локальный
- `preferred` (стр. 137) — локальный
- `fallback` (стр. 138) — локальный
- `candidates` (стр. 139) — локальный
- `bookingStatusRequiresScheduledSlot` (стр. 144) — локальный
- `numberInputValue` (стр. 148) — локальный
- `numberFromInput` (стр. 152) — локальный
- `toISODate` (стр. 156) — локальный
- `parsed` (стр. 157) — локальный
- `y` (стр. 159) — локальный
- `m` (стр. 160) — локальный
- `d` (стр. 161) — локальный
- `TIME_SLOTS` (стр. 165) — локальный
- `h` (стр. 166) — локальный
- `m` (стр. 167) — локальный
- `formatSlotMinutesLabel` (стр. 171) — локальный
- `safe` (стр. 172) — локальный
- `dayShift` (стр. 173) — локальный
- `minutesOfDay` (стр. 174) — локальный
- `label` (стр. 175) — локальный
- `AdminApp` (стр. 179)
- `outsourcersApi` (стр. 254) — локальный
- `masterWorkers` (стр. 292) — локальный
- `newBookingClient` (стр. 297) — локальный
- `newBookingNote` (стр. 301) — локальный
- `newBookingClientVehicles` (стр. 302) — локальный
- `client` (стр. 303) — локальный
- `clientNameQuery` (стр. 308) — локальный
- `matchingClients` (стр. 309) — локальный
- `newMaterials` (стр. 313) — локальный
- `editMaterials` (стр. 317) — локальный
- `selectedService` (стр. 327) — локальный
- `defaultBoxForService` (стр. 345) — локальный
- `settingsBoxes` (стр. 357) — локальный
- `bookingFormBoxes` (стр. 358) — локальный
- `editBookingBoxes` (стр. 359) — локальный
- `newBookingLocationLabel` (стр. 362) — локальный
- `editBookingLocationLabel` (стр. 363) — локальный
- `modalMaxHeight` (стр. 366) — локальный
- `vv` (стр. 370) — локальный
- `handler` (стр. 372) — локальный
- `el` (стр. 373) — локальный
- `staffRoleTitle` (стр. 380) — локальный
- `staffNotificationsRole` (стр. 381) — локальный
- `adminNotifications` (стр. 382) — локальный
- `unreadCount` (стр. 387) — локальный
- `calendar` (стр. 388) — локальный
- `glass` (стр. 413) — локальный
- `bg` (стр. 414) — локальный
- `text` (стр. 415) — локальный
- `sub` (стр. 416) — локальный
- `primary` (стр. 417) — локальный
- `accent` (стр. 418) — локальный
- `surface` (стр. 419) — локальный
- `inputCls` (стр. 420) — локальный
- `selectCls` (стр. 421) — локальный
- `timeToMinutes` (стр. 422) — локальный
- `match` (стр. 423) — локальный
- `hours` (стр. 425) — локальный
- `minutes` (стр. 426) — локальный
- `scheduleSummary` (стр. 431) — локальный
- `handleStatusChange` (стр. 432) — локальный
- `target` (стр. 433) — локальный
- `statusNeedsSlot` (стр. 434) — локальный
- `handleCreateClient` (стр. 454) — локальный
- `nameError` (стр. 456) — локальный
- `phoneError` (стр. 460) — локальный
- `carError` (стр. 464) — локальный
- `plateError` (стр. 468) — локальный
- `validateClientName` (стр. 497) — локальный
- `validateClientPhone` (стр. 501) — локальный
- `validateBookingDate` (стр. 505) — локальный
- `parsedDate` (стр. 507) — локальный
- `scheduleDay` (стр. 512) — локальный
- `normalizedTime` (стр. 517) — локальный
- `slotStart` (стр. 518) — локальный
- `openMinutes` (стр. 527) — локальный
- `closeMinutes` (стр. 528) — локальный
- `slotEnd` (стр. 529) — локальный
- `validateBookingDateForEdit` (стр. 542) — локальный
- `parsedDate` (стр. 544) — локальный
- `scheduleDay` (стр. 549) — локальный
- `normalizedTime` (стр. 554) — локальный
- `slotStart` (стр. 555) — локальный
- `openMinutes` (стр. 561) — локальный
- `closeMinutes` (стр. 562) — локальный
- `slotEnd` (стр. 563) — локальный
- `validateBookingDateTimeFormat` (стр. 575) — локальный
- `parsedDate` (стр. 577) — локальный
- `validateNewBookingForm` (стр. 594) — локальный
- `selectedService` (стр. 596) — локальный
- `nameError` (стр. 598) — локальный
- `phoneError` (стр. 602) — локальный
- `carError` (стр. 606) — локальный
- `plateError` (стр. 610) — локальный
- `hasDate` (стр. 613) — локальный
- `hasTime` (стр. 614) — локальный
- `requiresScheduledSlot` (стр. 615) — локальный
- `validation` (стр. 634) — локальный
- `resetNewBookingDraft` (стр. 644) — локальный
- `openNewBookingModal` (стр. 676) — локальный
- `openAdditionalServiceModal` (стр. 681) — локальный
- `openNewBookingForClient` (стр. 690) — локальный
- `historyDate` (стр. 692) — локальный
- `clientVehicles` (стр. 694) — локальный
- `mainVehicle` (стр. 696) — локальный
- `hasPriorVisits` (стр. 697) — локальный
- `closeNewBookingModal` (стр. 714) — локальный
- `handleAddService` (стр. 719) — локальный
- `svc` (стр. 724) — локальный
- `workersList` (стр. 726) — локальный
- `worker` (стр. 727) — локальный
- `updatedBooking` (стр. 730) — локальный
- `handleRemoveService` (стр. 751) — локальный
- `handleCreateServiceFromQuery` (стр. 755) — локальный
- `name` (стр. 756) — локальный
- `createDraftId` (стр. 757) — локальный
- `newId` (стр. 758) — локальный
- `handleOpenEditAsvc` (стр. 786) — локальный
- `handleSaveEditAsvc` (стр. 794) — локальный
- `workersList` (стр. 800) — локальный
- `worker` (стр. 801) — локальный
- `updatedBooking` (стр. 804) — локальный
- `closeAddServiceModal` (стр. 822) — локальный
- `openEditModal` (стр. 828) — локальный
- `handleSaveEditedBooking` (стр. 852) — локальный
- `editServiceId` (стр. 854) — локальный
- `detailingBooking` (стр. 855) — локальный
- `requiresScheduledSlot` (стр. 856) — локальный
- `statusNeedsSlot` (стр. 858) — локальный
- `slotChanged` (стр. 859) — локальный
- `validationErrors` (стр. 861) — локальный
- `normalizedEditMaterials` (стр. 876) — локальный
- `saved` (стр. 884) — локальный
- `handleCancelBooking` (стр. 909) — локальный
- `name` (стр. 912) — локальный
- `picked` (стр. 913) — локальный
- `handleAssignWorkers` (стр. 924) — локальный
- `updatedWorkers` (стр. 926) — локальный
- `w` (стр. 927) — локальный
- `handleSaveNewBooking` (стр. 935) — локальный
- `svc` (стр. 939) — локальный
- `normalizedClientName` (стр. 940) — локальный
- `normalizedCar` (стр. 941) — локальный
- `normalizedPlate` (стр. 942) — локальный
- `parsedDate` (стр. 943) — локальный
- `outsourceProblem` (стр. 949) — локальный
- `createdWorkers` (стр. 961) — локальный
- `worker` (стр. 962) — локальный
- `normalizedDate` (стр. 971) — локальный
- `created` (стр. 974) — локальный
- `handleSaveSettings` (стр. 1018) — локальный
- `handleGenerateTelegramCode` (стр. 1054) — локальный
- `openCompleteModal` (стр. 1058) — локальный
- `handleCompleteBooking` (стр. 1067) — локальный
- `normalizedAmount` (стр. 1069) — локальный
- `nextNote` (стр. 1074) — локальный
- `nextPrice` (стр. 1075) — локальный
- `totalPercent` (стр. 1098) — локальный
- `totalNewBookingPercent` (стр. 1099) — локальный
- `nextRole` (стр. 1116) — локальный
- `isActive` (стр. 1287) — локальный
- `earned` (стр. 1442) — локальный
- `earned` (стр. 1466) — локальный
- `additionalTotal` (стр. 1488) — локальный
- `legacyServicesTotal` (стр. 1489) — локальный
- `baseServicePrice` (стр. 1490) — локальный
- `live` (стр. 1524) — локальный
- `updated` (стр. 1539) — локальный
- `_isFixed` (стр. 1555) — локальный
- `_addTotal` (стр. 1574) — локальный
- `_legacyTotal` (стр. 1575) — локальный
- `_base` (стр. 1576) — локальный
- `_svc` (стр. 1577) — локальный
- `_earned` (стр. 1578) — локальный
- `svc` (стр. 1639) — локальный
- `prevSvc` (стр. 1641) — локальный
- `wasDefaultPrice` (стр. 1642) — локальный
- `checked` (стр. 1706) — локальный
- `assigned` (стр. 1740) — локальный
- `w` (стр. 1809) — локальный
- `earned` (стр. 1810) — локальный
- `checked` (стр. 1896) — локальный
- `assigned` (стр. 1927) — локальный
- `svc` (стр. 2113) — локальный
- `prevSvc` (стр. 2115) — локальный
- `wasDefaultPrice` (стр. 2116) — локальный
- `v` (стр. 2132) — локальный
- `v` (стр. 2139) — локальный
- `parsedQty` (стр. 2283) — локальный
- `safeQty` (стр. 2284) — локальный
- `raw` (стр. 2295) — локальный
- `val` (стр. 2300) — локальный
- `nextValue` (стр. 2437) — локальный
- `nextValue` (стр. 2450) — локальный
- `nextValue` (стр. 2554) — локальный
- `nextValue` (стр. 2565) — локальный
- `plateType` (стр. 2591) — локальный
- `isActive` (стр. 2594) — локальный
- `svc` (стр. 2624) — локальный
- `prevSvc` (стр. 2626) — локальный
- `wasDefaultPrice` (стр. 2627) — локальный
- `nextDuration` (стр. 2649) — локальный
- `nextStatus` (стр. 2667) — локальный
- `val` (стр. 2699) — локальный
- `nextDate` (стр. 2700) — локальный
- `nextTime` (стр. 2713) — локальный
- `_svc` (стр. 2741) — локальный
- `_isFixed` (стр. 2742) — локальный
- `assigned` (стр. 2751) — локальный
- `parsedQty` (стр. 2824) — локальный
- `safeQty` (стр. 2825) — локальный
- `raw` (стр. 2836) — локальный
- `val` (стр. 2841) — локальный
- `checked` (стр. 2954) — локальный
- `clientVehicles` (стр. 3011) — локальный
- `mainVehicle` (стр. 3013) — локальный
- `clientVehicles` (стр. 3021) — локальный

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

### frontend/src/app/components/admin/screens/AdminClientsPage.tsx (643 строк)

- `normalizePhoneSearchValue` (стр. 25) — локальный
- `glass` (стр. 43) — локальный
- `sub` (стр. 44) — локальный
- `incompleteDot` (стр. 45) — локальный
- `ClientRow` (стр. 49) — локальный
- `spent` (стр. 54) — локальный
- `last` (стр. 55) — локальный
- `displayName` (стр. 56) — локальный
- `phone` (стр. 57) — локальный
- `paymentLabel` (стр. 117) — локальный
- `base` (стр. 118) — локальный
- `AdminClientsPage` (стр. 127)
- `clientHistories` (стр. 132) — локальный
- `selectedClient` (стр. 148) — локальный
- `selectClient` (стр. 155) — локальный
- `filteredClients` (стр. 163) — локальный
- `query` (стр. 166) — локальный
- `query` (стр. 170) — локальный
- `query` (стр. 173) — локальный
- `selectedHistory` (стр. 181) — локальный
- `selectedClientBookings` (стр. 182) — локальный
- `selectedClientFilteredBookings` (стр. 183) — локальный
- `selectedClientVehicles` (стр. 187) — локальный
- `handleCreateSubmit` (стр. 193) — локальный
- `nameError` (стр. 195) — локальный
- `phoneError` (стр. 198) — локальный
- `carError` (стр. 202) — локальный
- `plateError` (стр. 206) — локальный
- `created` (стр. 213) — локальный
- `selectCls` (стр. 239) — локальный
- `draft` (стр. 335) — локальный
- `setDraft` (стр. 341) — локальный
- `isIncomplete` (стр. 343) — локальный
- `BookingHistoryCard` (стр. 592) — локальный
- `sub` (стр. 593) — локальный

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

### frontend/src/app/components/admin/screens/AdminStatsPage.tsx (307 строк)

- `periodStart` (стр. 38) — локальный
- `d` (стр. 42) — локальный
- `d` (стр. 47) — локальный
- `AdminStatsPage` (стр. 60)
- `start` (стр. 63) — локальный
- `firstLoaded` (стр. 64) — локальный
- `AdminPeriodStats` (стр. 87) — локальный
- `todayLabel` (стр. 90) — локальный
- `filtered` (стр. 91) — локальный
- `todayCount` (стр. 92) — локальный
- `hoursDate` (стр. 93) — локальный
- `completed` (стр. 98) — локальный
- `avgCheck` (стр. 99) — локальный
- `conversionRate` (стр. 100) — локальный
- `byStatus` (стр. 102) — локальный
- `byPayment` (стр. 105) — локальный
- `revenueData` (стр. 112) — локальный
- `glass` (стр. 120) — локальный
- `sub` (стр. 121) — локальный
- `tooltipStyle` (стр. 122) — локальный
- `maxRevenue` (стр. 198) — локальный
- `palette` (стр. 243) — локальный
- `palette` (стр. 252) — локальный
- `total` (стр. 253) — локальный
- `pct` (стр. 254) — локальный

### frontend/src/app/components/admin/screens/AdminStockPage.tsx (736 строк)

- `STOCK_UNITS` (стр. 9) — локальный
- `buildCategoryTree` (стр. 28) — локальный
- `map` (стр. 29) — локальный
- `node` (стр. 33) — локальный
- `sortRec` (стр. 40) — локальный
- `flattenCategories` (стр. 48) — локальный
- `tree` (стр. 49) — локальный
- `dfs` (стр. 51) — локальный
- `getDescendantIds` (стр. 61) — локальный
- `map` (стр. 62) — локальный
- `result` (стр. 68) — локальный
- `queue` (стр. 69) — локальный
- `visited` (стр. 70) — локальный
- `cur` (стр. 72) — локальный
- `children` (стр. 75) — локальный
- `collectSubtreeItemIds` (стр. 84) — локальный
- `ids` (стр. 85) — локальный
- `desc` (стр. 86) — локальный
- `AdminStockPage` (стр. 97)
- `categoryTree` (стр. 128) — локальный
- `flattenedForSelect` (стр. 129) — локальный
- `handleWriteOff` (стр. 136) — локальный
- `qty` (стр. 138) — локальный
- `glass` (стр. 156) — локальный
- `sub` (стр. 157) — локальный
- `selectCls` (стр. 160) — локальный
- `renderStockTree` (стр. 163) — локальный
- `allIds` (стр. 165) — локальный
- `subtreeItems` (стр. 167) — локальный
- `childContent` (стр. 173) — локальный
- `hasVisibleChild` (стр. 175) — локальный
- `cid` (стр. 176) — локальный
- `directItems` (стр. 190) — локальный
- `low` (стр. 205) — локальный
- `itemCatName` (стр. 207) — локальный
- `cat` (стр. 209) — локальный
- `renderCategoryManagerTree` (стр. 276) — локальный
- `descendantCount` (стр. 278) — локальный
- `withoutCat` (стр. 399) — локальный
- `low` (стр. 411) — локальный
- `cat` (стр. 530) — локальный
- `InlineRename` (стр. 706) — локальный

### frontend/src/app/components/admin/settings-sections/AdminSettingsSections.tsx (1001 строк)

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
- `ContentSectionShell` (стр. 706)
- `SHIFT_PHOTO_CATEGORIES` (стр. 723) — локальный
- `SHIFT_PHOTO_MAX_DIMENSION` (стр. 741) — локальный
- `SHIFT_PHOTO_TARGET_BYTES` (стр. 742) — локальный
- `SHIFT_PHOTO_MIN_QUALITY` (стр. 743) — локальный
- `dataUrlApproxBytes` (стр. 745) — локальный
- `padding` (стр. 747) — локальный
- `loadImage` (стр. 751) — локальный
- `image` (стр. 753) — локальный
- `compressShiftPhoto` (стр. 760) — локальный
- `objectUrl` (стр. 761) — локальный
- `image` (стр. 763) — локальный
- `scale` (стр. 764) — локальный
- `width` (стр. 765) — локальный
- `height` (стр. 766) — локальный
- `canvas` (стр. 767) — локальный
- `context` (стр. 770) — локальный
- `ShiftSection` (стр. 785)
- `masterWorkers` (стр. 788) — локальный
- `shiftSupplies` (стр. 800) — локальный
- `uploadedShiftPhotos` (стр. 811) — локальный
- `handleShiftPhotoChange` (стр. 817) — локальный
- `file` (стр. 818) — локальный
- `dataUrl` (стр. 822) — локальный
- `handleSubmitShiftInspection` (стр. 831) — локальный
- `primaryPhoto` (стр. 835) — локальный
- `uploadedCategoriesLabel` (стр. 838) — локальный
- `composedNote` (стр. 839) — локальный
- `saved` (стр. 843) — локальный
- `statusPill` (стр. 860) — локальный
- `statusLabel` (стр. 866) — локальный
- `statusTitle` (стр. 868) — локальный
- `photo` (стр. 884) — локальный
- `checked` (стр. 917) — локальный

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

### frontend/src/app/components/client/ClientApp.tsx (564 строк)

- `NOOP` (стр. 19) — локальный
- `UPCOMING_STATUSES` (стр. 21) — локальный
- `isBoxRentalService` (стр. 24) — локальный
- `isDetailingService` (стр. 28) — локальный
- `serviceResourceGroup` (стр. 32) — локальный
- `bookingBoxesForService` (стр. 36) — локальный
- `ClientApp` (стр. 43)
- `submitting` (стр. 61) — локальный
- `today` (стр. 76) — локальный
- `todayStart` (стр. 77) — локальный
- `parsedSelectedDate` (стр. 87) — локальный
- `nextAvailableDate` (стр. 89) — локальный
- `parsedDate` (стр. 90) — локальный
- `availabilityRef` (стр. 105) — локальный
- `slotsOpen` (стр. 106) — локальный
- `parsedSelectedDate` (стр. 118) — локальный
- `controller` (стр. 125) — локальный
- `loadAvailability` (стр. 130) — локальный
- `durationMinutes` (стр. 132) — локальный
- `nextSlots` (стр. 135) — локальный
- `clientBookings` (стр. 179) — локальный
- `completedBookings` (стр. 180) — локальный
- `unreadCount` (стр. 188) — локальный
- `compatibleBoxes` (стр. 191) — локальный
- `defaultBoxName` (стр. 192) — локальный
- `selectedServiceIsBoxRental` (стр. 194) — локальный
- `selectedServiceIsDetailing` (стр. 195) — локальный
- `selectedDuration` (стр. 196) — локальный
- `selectedPrice` (стр. 201) — локальный
- `selectedDayDate` (стр. 206) — локальный
- `selectedDaySchedule` (стр. 207) — локальный
- `selectedDayWorkingHours` (стр. 210) — локальный
- `bookingVehicles` (стр. 216) — локальный
- `selectedBookingVehicle` (стр. 219) — локальный
- `glass` (стр. 221) — локальный
- `bg` (стр. 225) — локальный
- `text` (стр. 226) — локальный
- `sub` (стр. 227) — локальный
- `primary` (стр. 228) — локальный
- `selectedRentalSlot` (стр. 229) — локальный
- `quotedPrice` (стр. 232) — локальный
- `slotCards` (стр. 233) — локальный
- `availableSlotCards` (стр. 234) — локальный
- `handleConfirmBooking` (стр. 236) — локальный
- `nextAvailableDate` (стр. 240) — локальный
- `parsedDate` (стр. 241) — локальный
- `primaryVehicle` (стр. 249) — локальный
- `booking` (стр. 254) — локальный
- `handleCancelBooking` (стр. 287) — локальный
- `mainBtnState` (стр. 303) — локальный
- `navRef` (стр. 320) — локальный
- `handleBack` (стр. 323) — локальный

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

### frontend/src/app/components/client/screens/ConfirmSuccessScreen.tsx (75 строк)

- `ConfirmSuccessScreen` (стр. 21)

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

### frontend/src/app/components/client/screens/SlotsScreen.tsx (219 строк)

- `SlotsScreen` (стр. 36)
- `active` (стр. 71) — локальный
- `selected` (стр. 145) — локальный
- `busy` (стр. 146) — локальный

### frontend/src/app/components/client/shared/BoxRentPicker.tsx (48 строк)

- `HOURS` (стр. 12) — локальный
- `BoxRentPicker` (стр. 18)
- `selected` (стр. 23) — локальный

### frontend/src/app/components/figma/ImageWithFallback.tsx (27 строк)

- `ImageWithFallback` (стр. 6)
- `handleError` (стр. 9) — локальный

### frontend/src/app/components/landing/Contact.tsx (135 строк)

- `Contact` (стр. 9)
- `pending` (стр. 15) — локальный
- `handleSubmit` (стр. 21) — локальный
- `id` (стр. 27) — локальный
- `receipt` (стр. 31) — локальный

### frontend/src/app/components/landing/Footer.tsx (64 строк)

- `Footer` (стр. 3)
- `year` (стр. 4) — локальный

### frontend/src/app/components/landing/Hero.tsx (132 строк)

- `API_BASE` (стр. 8) — локальный
- `resolveImageUrl` (стр. 10) — локальный
- `STAT_ICONS` (стр. 33) — локальный
- `scrollToSection` (стр. 35) — локальный
- `id` (стр. 36) — локальный
- `Hero` (стр. 40)
- `h` (стр. 41) — локальный
- `requested` (стр. 43) — локальный
- `useDefault` (стр. 44) — локальный
- `bg` (стр. 45) — локальный
- `stats` (стр. 46) — локальный
- `Icon` (стр. 108) — локальный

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

### frontend/src/app/components/landing/Works.tsx (104 строк)

- `API_BASE` (стр. 7) — локальный
- `resolveImageUrl` (стр. 9) — локальный
- `Works` (стр. 25)
- `items` (стр. 27) — локальный
- `selected` (стр. 30) — локальный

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

### frontend/src/app/components/owner/ContactInbox.tsx (61 строк)

- `labels` (стр. 4) — локальный
- `ContactInbox` (стр. 26)
- `before` (стр. 29) — локальный
- `query` (стр. 30) — локальный
- `next` (стр. 34) — локальный

### frontend/src/app/components/owner/DeliveryStatus.tsx (59 строк)

- `stamp` (стр. 21) — локальный
- `DeliveryStatus` (стр. 25)

### frontend/src/app/components/owner/DepositPanel.tsx (1262 строк)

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
- `txnMonthOf` (стр. 62) — локальный
- `parts` (стр. 63) — локальный
- `formatMoney` (стр. 67) — локальный
- `planLabel` (стр. 71) — локальный
- `fieldLabel` (стр. 75) — локальный
- `BalanceSparkline` (стр. 79) — локальный
- `points` (стр. 80) — локальный
- `sorted` (стр. 82) — локальный
- `values` (стр. 83) — локальный
- `min` (стр. 84) — локальный
- `max` (стр. 85) — локальный
- `range` (стр. 86) — локальный
- `w` (стр. 87) — локальный
- `h` (стр. 88) — локальный
- `coords` (стр. 95) — локальный
- `Sheet` (стр. 121) — локальный
- `DepositPanel` (стр. 155)
- `glass` (стр. 174) — локальный
- `sub` (стр. 175) — локальный
- `primary` (стр. 176) — локальный
- `accent` (стр. 177) — локальный
- `danger` (стр. 178) — локальный
- `inputCls` (стр. 179) — локальный
- `selectCls` (стр. 180) — локальный
- `submitting` (стр. 182) — локальный
- `exportPending` (стр. 183) — локальный
- `selectedRef` (стр. 185) — локальный
- `summarySeq` (стр. 186) — локальный
- `overviewSeq` (стр. 187) — локальный
- `loadSummaries` (стр. 225) — локальный
- `sequence` (стр. 226) — локальный
- `result` (стр. 229) — локальный
- `loadOverview` (стр. 238) — локальный
- `sequence` (стр. 239) — локальный
- `current` (стр. 240) — локальный
- `next` (стр. 244) — локальный
- `timer` (стр. 264) — локальный
- `selectedClient` (стр. 268) — локальный
- `workerOptions` (стр. 273) — локальный
- `eligibleClients` (стр. 275) — локальный
- `filteredEligibleClients` (стр. 277) — локальный
- `query` (стр. 278) — локальный
- `monthOptions` (стр. 287) — локальный
- `months` (стр. 288) — локальный
- `filteredTxns` (стр. 293) — локальный
- `openClient` (стр. 302) — локальный
- `closeSheet` (стр. 311) — локальный
- `runAndRefresh` (стр. 317) — локальный
- `handleActivate` (стр. 342) — локальный
- `saved` (стр. 344) — локальный
- `handleTopup` (стр. 369) — локальный
- `saved` (стр. 371) — локальный
- `handleAdjust` (стр. 380) — локальный
- `saved` (стр. 382) — локальный
- `handleRecordWash` (стр. 390) — локальный
- `selectedWorker` (стр. 400) — локальный
- `catalogItem` (стр. 401) — локальный
- `handleSettle` (стр. 433) — локальный
- `month` (стр. 435) — локальный
- `exportDeposit` (стр. 439) — локальный
- `relevant` (стр. 445) — локальный
- `name` (стр. 449) — локальный
- `delivery` (стр. 454) — локальный
- `message` (стр. 456) — локальный
- `reason` (стр. 460) — локальный
- `openActivateFor` (стр. 468) — локальный
- `openWashFor` (стр. 483) — локальный
- `openTopupFor` (стр. 495) — локальный
- `value` (стр. 1207) — локальный
- `item` (стр. 1209) — локальный
- `val` (стр. 1232) — локальный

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

### frontend/src/app/components/owner/OwnerApp.tsx (13932 строк)

- `ContentEditor` (стр. 55) — локальный
- `DepositPanel` (стр. 56) — локальный
- `OwnerCleanupSection` (стр. 57) — локальный
- `OwnerStockPage` (стр. 58) — локальный
- `OwnerClientsScreen` (стр. 59) — локальный
- `OwnerWalletScreen` (стр. 60) — локальный
- `OwnerPiggyBankScreen` (стр. 61) — локальный
- `OutsourcersPage` (стр. 62) — локальный
- `MoneyRecalcCard` (стр. 63) — локальный
- `OwnerChart` (стр. 64) — локальный
- `referralPalette` (стр. 68) — локальный
- `DeferredOwnerChart` (стр. 71) — локальный
- `ref` (стр. 72) — локальный
- `observer` (стр. 76) — локальный
- `height` (стр. 82) — локальный
- `BookingHistoryNotice` (стр. 100) — локальный
- `sumDayRevenue` (стр. 131) — локальный
- `amounts` (стр. 132) — локальный
- `RevenuePaymentBreakdown` (стр. 143) — локальный
- `mainServicePay` (стр. 257) — локальный
- `extra` (стр. 258) — локальный
- `piggyDepositDraft` (стр. 263) — локальный
- `editableOwnerShares` (стр. 270) — локальный
- `paid` (стр. 273) — локальный
- `pending` (стр. 274) — локальный
- `previous` (стр. 277) — локальный
- `EXPENSE_CATEGORIES` (стр. 469) — локальный
- `NOTIF_CHANNEL_ROWS` (стр. 470) — локальный
- `NOTIF_REPORT_ROWS` (стр. 473) — локальный
- `STOCK_UNITS` (стр. 476) — локальный
- `SERVICE_TYPE_OPTIONS` (стр. 477) — локальный
- `ownerBookingStatusRequiresScheduledSlot` (стр. 488) — локальный
- `employeeRoleLabel` (стр. 491) — локальный
- `ownerServiceResourceGroup` (стр. 497) — локальный
- `ownerBookingBoxes` (стр. 501) — локальный
- `ownerLocationLabel` (стр. 509) — локальный
- `parseOwnerBookingMinutes` (стр. 513) — локальный
- `match` (стр. 514) — локальный
- `hours` (стр. 516) — локальный
- `minutes` (стр. 517) — локальный
- `formatSlotMinutesLabel` (стр. 522) — локальный
- `safe` (стр. 523) — локальный
- `dayShift` (стр. 524) — локальный
- `minutesOfDay` (стр. 525) — локальный
- `label` (стр. 526) — локальный
- `OWNER_CALENDAR_WEEKDAYS` (стр. 530) — локальный
- `OWNER_CALENDAR_MONTHS` (стр. 531) — локальный
- `OWNER_CALENDAR_DEFAULT_OPEN` (стр. 535) — локальный
- `OWNER_CALENDAR_DEFAULT_CLOSE` (стр. 536) — локальный
- `ownerScheduleTimeToMinutes` (стр. 538) — локальный
- `ownerMonthTitle` (стр. 542) — локальный
- `ownerBuildMonthCells` (стр. 546) — локальный
- `year` (стр. 547) — локальный
- `month` (стр. 548) — локальный
- `first` (стр. 549) — локальный
- `offset` (стр. 550) — локальный
- `daysInMonth` (стр. 551) — локальный
- `date` (стр. 557) — локальный
- `ownerCalendarDayHours` (стр. 566) — локальный
- `parsedDate` (стр. 567) — локальный
- `daySchedule` (стр. 571) — локальный
- `open` (стр. 575) — локальный
- `close` (стр. 576) — локальный
- `OWNER_CALENDAR_LOAD_COLORS` (стр. 580) — локальный
- `ownerCalendarLoadTone` (стр. 586) — локальный
- `ratio` (стр. 588) — локальный
- `ownerGroupBookingsByHour` (стр. 598) — локальный
- `bySlot` (стр. 601) — локальный
- `start` (стр. 603) — локальный
- `slot` (стр. 608) — локальный
- `entries` (стр. 610) — локальный
- `entries` (стр. 615) — локальный
- `hourLabel` (стр. 617) — локальный
- `ownerOpenBookingDetail` (стр. 624) — локальный
- `ownerBookingBlocksBox` (стр. 633) — локальный
- `nextStart` (стр. 636) — локальный
- `existingStart` (стр. 637) — локальный
- `nextEnd` (стр. 639) — локальный
- `existingEnd` (стр. 640) — локальный
- `ownerPickDefaultBookingBox` (стр. 644) — локальный
- `resourceGroup` (стр. 653) — локальный
- `preferred` (стр. 654) — локальный
- `fallback` (стр. 655) — локальный
- `candidates` (стр. 656) — локальный
- `serviceResourceGroupForCategory` (стр. 661) — локальный
- `numberInputValue` (стр. 665) — локальный
- `defaultPiggyGroup` (стр. 681) — локальный
- `rg` (стр. 682) — локальный
- `ORDER_STEPS` (стр. 687) — локальный
- `serviceMoneySummary` (стр. 709) — локальный
- `piggyTargetLabel` (стр. 710) — локальный
- `master` (стр. 714) — локальный
- `piggy` (стр. 719) — локальный
- `owners` (стр. 730) — локальный
- `previewServiceSplit` (стр. 738) — локальный
- `materials` (стр. 743) — локальный
- `net` (стр. 744) — локальный
- `order` (стр. 745) — локальный
- `pipeline` (стр. 746) — локальный
- `piggyType` (стр. 747) — локальный
- `computeMaster` (стр. 754) — локальный
- `cap` (стр. 756) — локальный
- `computePiggy` (стр. 765) — локальный
- `grp` (стр. 770) — локальный
- `m` (стр. 778) — локальный
- `p` (стр. 780) — локальный
- `afterMasterPiggy` (стр. 785) — локальный
- `m` (стр. 804) — локальный
- `p` (стр. 808) — локальный
- `claimed` (стр. 813) — локальный
- `numberFromInput` (стр. 839) — локальный
- `parseDecimalInput` (стр. 844) — локальный
- `normalized` (стр. 845) — локальный
- `parsed` (стр. 846) — локальный
- `isValidAmountInput` (стр. 850) — локальный
- `n` (стр. 851) — локальный
- `toISODate` (стр. 855) — локальный
- `parsed` (стр. 856) — локальный
- `y` (стр. 858) — локальный
- `m` (стр. 859) — локальный
- `d` (стр. 860) — локальный
- `TIME_SLOTS` (стр. 864) — локальный
- `h` (стр. 865) — локальный
- `m` (стр. 866) — локальный
- `OwnerPayoutSection` (стр. 875) — локальный
- `confirmed` (стр. 888) — локальный
- `selected` (стр. 890) — локальный
- `recipients` (стр. 891) — локальный
- `others` (стр. 892) — локальный
- `showOthers` (стр. 893) — локальный
- `weights` (стр. 894) — локальный
- `total` (стр. 900) — локальный
- `save` (стр. 901) — локальный
- `body` (стр. 905) — локальный
- `result` (стр. 910) — локальный
- `w` (стр. 938) — локальный
- `share` (стр. 939) — локальный
- `OwnerApp` (стр. 989)
- `isAccountant` (стр. 1062) — локальный
- `modalMaxHeight` (стр. 1063) — локальный
- `financeRoleTitle` (стр. 1064) — локальный
- `financeNotificationRole` (стр. 1065) — локальный
- `piggyAdjustDateValid` (стр. 1131) — локальный
- `piggyAdjustBalance` (стр. 1132) — локальный
- `piggyAdjustBalanceLabel` (стр. 1133) — локальный
- `piggyAdjustNewBalance` (стр. 1134) — локальный
- `piggyTargetAmount` (стр. 1135) — локальный
- `piggyAmountValid` (стр. 1136) — локальный
- `piggyAdjustDelta` (стр. 1138) — локальный
- `now` (стр. 1144) — локальный
- `dayOfWeek` (стр. 1145) — локальный
- `diffToSaturday` (стр. 1146) — локальный
- `weekSaturday` (стр. 1147) — локальный
- `weekFriday` (стр. 1150) — локальный
- `weekStart` (стр. 1153) — локальный
- `weekEnd` (стр. 1154) — локальный
- `reportDateFrom` (стр. 1155) — локальный
- `reportDateTo` (стр. 1156) — локальный
- `newPayRequestId` (стр. 1169) — локальный
- `piggyWithdrawRequestIdRef` (стр. 1178) — локальный
- `piggyAdjustRequestIdRef` (стр. 1180) — локальный
- `piggyDepositRequestIdRef` (стр. 1181) — локальный
- `expenseRequestId` (стр. 1187) — локальный
- `incomeRequestId` (стр. 1188) — локальный
- `bonusRequestId` (стр. 1234) — локальный
- `fineRequestId` (стр. 1235) — локальный
- `deductionRequestId` (стр. 1236) — локальный
- `repayRequestId` (стр. 1237) — локальный
- `salaryBookingsRef` (стр. 1253) — локальный
- `salaryPayoutRef` (стр. 1254) — локальный
- `salaryHistoryRef` (стр. 1255) — локальный
- `flashSalaryForm` (стр. 1257) — локальный
- `el` (стр. 1260) — локальный
- `input` (стр. 1263) — локальный
- `outsourcersApi` (стр. 1273) — локальный
- `payrollPath` (стр. 1279) — локальный
- `ownerSalaryLoading` (стр. 1290) — локальный
- `salaryLoading` (стр. 1295) — локальный
- `visibleSalaryBookings` (стр. 1296) — локальный
- `historyRequestId` (стр. 1330) — локальный
- `splitRequestId` (стр. 1336) — локальный
- `today` (стр. 1425) — локальный
- `previewDraftRef` (стр. 1454) — локальный
- `simDraftRef` (стр. 1455) — локальный
- `addSimDop` (стр. 1468) — локальный
- `patchSimDop` (стр. 1473) — локальный
- `removeSimDop` (стр. 1475) — локальный
- `pd` (стр. 1478) — локальный
- `sd` (стр. 1483) — локальный
- `t` (стр. 1489) — локальный
- `ownerMaterials` (стр. 1560) — локальный
- `ownerEditMaterials` (стр. 1563) — локальный
- `serviceMaterials` (стр. 1566) — локальный
- `clearOwnerResetFlow` (стр. 1614) — локальный
- `nextBoxes` (стр. 1637) — локальный
- `handlePayOwnerSalary` (стр. 1675) — локальный
- `amount` (стр. 1676) — локальный
- `handleToggleOwnerMasterRole` (стр. 1709) — локальный
- `piggyVisible` (стр. 1724) — локальный
- `piggyFrom` (стр. 1727) — локальный
- `piggyTo` (стр. 1728) — локальный
- `piggyBankBalance` (стр. 1731) — локальный
- `piggyBankTxs` (стр. 1732) — локальный
- `archivePiggyOpen` (стр. 1735) — локальный
- `piggyHistoryById` (стр. 1736) — локальный
- `history` (стр. 1738) — локальный
- `walletOpen` (стр. 1745) — локальный
- `reloadFinance` (стр. 1750) — локальный
- `reloadBudgetAfterTransaction` (стр. 1756) — локальный
- `handlePiggyWithdraw` (стр. 1764) — локальный
- `f` (стр. 1765) — локальный
- `amount` (стр. 1768) — локальный
- `buyerLabel` (стр. 1799) — локальный
- `segmentLabel` (стр. 1802) — локальный
- `toastMsg` (стр. 1803) — локальный
- `openPiggyWithdraw` (стр. 1817) — локальный
- `handlePiggyBankExport` (стр. 1827) — локальный
- `params` (стр. 1841) — локальный
- `balances` (стр. 1844) — локальный
- `balance` (стр. 1849) — локальный
- `openPiggyAdjust` (стр. 1858) — локальный
- `end` (стр. 1859) — локальный
- `handlePiggyAdjust` (стр. 1867) — локальный
- `delta` (стр. 1869) — локальный
- `original` (стр. 1876) — локальный
- `target` (стр. 1877) — локальный
- `purpose` (стр. 1878) — локальный
- `openPiggyDeposit` (стр. 1907) — локальный
- `handlePiggyDeposit` (стр. 1913) — локальный
- `amount` (стр. 1914) — локальный
- `target` (стр. 1917) — локальный
- `handlePiggyDeleteTx` (стр. 1944) — локальный
- `handlePiggyRestoreTx` (стр. 1963) — локальный
- `syncCountdown` (стр. 2007) — локальный
- `diffMs` (стр. 2008) — локальный
- `intervalId` (стр. 2013) — локальный
- `handleOpenShiftForMasters` (стр. 2043) — локальный
- `saved` (стр. 2052) — локальный
- `ownerNotifications` (стр. 2068) — локальный
- `unreadCount` (стр. 2070) — локальный
- `dashboardOpen` (стр. 2071) — локальный
- `reportsOpen` (стр. 2072) — локальный
- `waitingForDirectory` (стр. 2073) — локальный
- `shiftOpen` (стр. 2077) — локальный
- `showWeeklyTotals` (стр. 2078) — локальный
- `todayBookings` (стр. 2079) — локальный
- `activeMasters` (стр. 2084) — локальный
- `broadcastTargets` (стр. 2088) — локальный
- `firstShiftByMaster` (стр. 2091) — локальный
- `first` (стр. 2092) — локальный
- `previous` (стр. 2097) — локальный
- `mastersCameOutToday` (стр. 2103) — локальный
- `vv` (стр. 2107) — локальный
- `handler` (стр. 2109) — локальный
- `el` (стр. 2110) — локальный
- `bookingFormBoxes` (стр. 2117) — локальный
- `bookingFormLocationLabel` (стр. 2118) — локальный
- `editBookingLocationLabel` (стр. 2119) — локальный
- `todayRevenue` (стр. 2120) — локальный
- `isDateInWeek` (стр. 2122) — локальный
- `d` (стр. 2123) — локальный
- `dayLabel` (стр. 2126) — локальный
- `cancelStatsFrom` (стр. 2127) — локальный
- `from` (стр. 2129) — локальный
- `budgetExpenses` (стр. 2138) — локальный
- `weeklyExpenses` (стр. 2139) — локальный
- `weeklyIncomes` (стр. 2140) — локальный
- `totalExpenses` (стр. 2141) — локальный
- `totalIncomes` (стр. 2142) — локальный
- `profit` (стр. 2143) — локальный
- `averageCheck` (стр. 2144) — локальный
- `waitingForStatus` (стр. 2145) — локальный
- `statusListItems` (стр. 2146) — локальный
- `totalStockValue` (стр. 2150) — локальный
- `lowStock` (стр. 2151) — локальный
- `resourceGroupLabel` (стр. 2153) — локальный
- `payrollRows` (стр. 2158) — локальный
- `workerPenalties` (стр. 2159) — локальный
- `complaintState` (стр. 2160) — локальный
- `payrollTotal` (стр. 2168) — локальный
- `fundBreakdown` (стр. 2171) — локальный
- `s` (стр. 2172) — локальный
- `adj` (стр. 2174) — локальный
- `fundOwnerMastersCount` (стр. 2197) — локальный
- `fundPeriodLabel` (стр. 2198) — локальный
- `formatComplaintDate` (стр. 2199) — локальный
- `resetPreviewRows` (стр. 2200) — локальный
- `resetExecuteLocked` (стр. 2222) — локальный
- `glass` (стр. 2224) — локальный
- `bg` (стр. 2225) — локальный
- `text` (стр. 2226) — локальный
- `sub` (стр. 2227) — локальный
- `muted` (стр. 2231) — локальный
- `segTrack` (стр. 2232) — локальный
- `primary` (стр. 2233) — локальный
- `accent` (стр. 2234) — локальный
- `surface` (стр. 2235) — локальный
- `inputCls` (стр. 2236) — локальный
- `selectCls` (стр. 2237) — локальный
- `tooltipStyle` (стр. 2238) — локальный
- `createDraftId` (стр. 2239) — локальный
- `handleAddBoxDraft` (стр. 2241) — локальный
- `handleRemoveBoxDraft` (стр. 2255) — локальный
- `handleAddServiceDraft` (стр. 2259) — локальный
- `draftName` (стр. 2260) — локальный
- `newId` (стр. 2261) — локальный
- `handleCreateServiceFromQuery` (стр. 2292) — локальный
- `name` (стр. 2293) — локальный
- `newId` (стр. 2299) — локальный
- `handleRemoveServiceDraft` (стр. 2312) — локальный
- `handleHireWorker` (стр. 2316) — локальный
- `name` (стр. 2317) — локальный
- `login` (стр. 2318) — локальный
- `password` (стр. 2319) — локальный
- `employeeLabel` (стр. 2320) — локальный
- `handleSaveSettings` (стр. 2363) — локальный
- `wantsPasswordChange` (стр. 2365) — локальный
- `handleServiceSettingsDone` (стр. 2415) — локальный
- `handleGoogleConnect` (стр. 2430) — локальный
- `status` (стр. 2434) — локальный
- `message` (стр. 2447) — локальный
- `handleGoogleSaveKeys` (стр. 2454) — локальный
- `message` (стр. 2466) — локальный
- `handleGoogleCopyUri` (стр. 2473) — локальный
- `openExternal` (стр. 2484) — локальный
- `webApp` (стр. 2487) — локальный
- `handleGoogleLoadJson` (стр. 2495) — локальный
- `reader` (стр. 2497) — локальный
- `parsed` (стр. 2500) — локальный
- `source` (стр. 2502) — локальный
- `clientId` (стр. 2503) — локальный
- `clientSecret` (стр. 2504) — локальный
- `handleGoogleDisconnect` (стр. 2525) — локальный
- `handleGoogleEditKeys` (стр. 2537) — локальный
- `status` (стр. 2543) — локальный
- `handleGoogleSyncNow` (стр. 2554) — локальный
- `result` (стр. 2559) — локальный
- `handleGoogleCreateInvite` (стр. 2571) — локальный
- `label` (стр. 2572) — локальный
- `res` (стр. 2577) — локальный
- `handleGoogleCopyLink` (стр. 2589) — локальный
- `handleGoogleRemoveConnection` (стр. 2600) — локальный
- `res` (стр. 2603) — локальный
- `googleIntegrationsOpen` (стр. 2617) — локальный
- `historyPeriodDates` (стр. 2631) — локальный
- `today` (стр. 2632) — локальный
- `from` (стр. 2636) — локальный
- `offset` (стр. 2637) — локальный
- `from` (стр. 2642) — локальный
- `historyPeriodParams` (стр. 2649) — локальный
- `params` (стр. 2650) — локальный
- `fetchBookingsHistory` (стр. 2657) — локальный
- `requestId` (стр. 2658) — локальный
- `params` (стр. 2661) — локальный
- `items` (стр. 2664) — локальный
- `historyListOpen` (стр. 2676) — локальный
- `requests` (стр. 2681) — локальный
- `timer` (стр. 2682) — локальный
- `archivePeriodDates` (стр. 2693) — локальный
- `today` (стр. 2694) — локальный
- `from` (стр. 2698) — локальный
- `offset` (стр. 2699) — локальный
- `from` (стр. 2704) — локальный
- `getWeeksOfMonth` (стр. 2717) — локальный
- `daysInMonth` (стр. 2719) — локальный
- `seen` (стр. 2720) — локальный
- `day` (стр. 2722) — локальный
- `offset` (стр. 2724) — локальный
- `start` (стр. 2725) — локальный
- `key` (стр. 2726) — локальный
- `end` (стр. 2729) — локальный
- `archiveRange` (стр. 2736) — локальный
- `archivePath` (стр. 2737) — локальный
- `moneyFlowPeriodDates` (стр. 2744) — локальный
- `today` (стр. 2745) — локальный
- `from` (стр. 2749) — локальный
- `offset` (стр. 2750) — локальный
- `from` (стр. 2755) — локальный
- `flowRange` (стр. 2768) — локальный
- `flowPath` (стр. 2769) — локальный
- `toggleFlowExpanded` (стр. 2776) — локальный
- `next` (стр. 2778) — локальный
- `archiveHighlightId` (стр. 2784) — локальный
- `id` (стр. 2795) — локальный
- `timer` (стр. 2796) — локальный
- `currentNavRange` (стр. 2802) — локальный
- `source` (стр. 2803) — локальный
- `gotoWorkerSalary` (стр. 2807) — локальный
- `gotoOwnerSalary` (стр. 2822) — локальный
- `gotoPiggyBank` (стр. 2833) — локальный
- `gotoWalletItem` (стр. 2842) — локальный
- `gotoHistory` (стр. 2851) — локальный
- `gotoPayroll` (стр. 2860) — локальный
- `gotoWallet` (стр. 2870) — локальный
- `gotoClient` (стр. 2879) — локальный
- `applySplit` (стр. 2892) — локальный
- `openHistoryBooking` (стр. 2901) — локальный
- `requestId` (стр. 2902) — локальный
- `detail` (стр. 2907) — локальный
- `bookingId` (стр. 2925) — локальный
- `detail` (стр. 2932) — локальный
- `closeHistoryBooking` (стр. 2943) — локальный
- `saveMoneySplit` (стр. 2951) — локальный
- `requestId` (стр. 2953) — локальный
- `updated` (стр. 2957) — локальный
- `handleStartOwnerReset` (стр. 2985) — локальный
- `response` (стр. 2995) — локальный
- `handleApproveOwnerReset` (стр. 3014) — локальный
- `response` (стр. 3032) — локальный
- `handleExecuteOwnerReset` (стр. 3047) — локальный
- `response` (стр. 3056) — локальный
- `handleAddExpense` (стр. 3067) — локальный
- `dateValid` (стр. 3069) — локальный
- `title` (стр. 3071) — локальный
- `amount` (стр. 3072) — локальный
- `openEditExpense` (стр. 3096) — локальный
- `handleSaveExpense` (стр. 3110) — локальный
- `title` (стр. 3112) — локальный
- `amount` (стр. 3114) — локальный
- `msg` (стр. 3140) — локальный
- `openEditIncome` (стр. 3161) — локальный
- `handleSaveIncome` (стр. 3174) — локальный
- `source` (стр. 3176) — локальный
- `amount` (стр. 3178) — локальный
- `msg` (стр. 3203) — локальный
- `handleExport` (стр. 3223) — локальный
- `labels` (стр. 3224) — локальный
- `fileName` (стр. 3232) — локальный
- `delivery` (стр. 3236) — локальный
- `deliveryMessage` (стр. 3239) — локальный
- `message` (стр. 3249) — локальный
- `openExportModal` (стр. 3257) — локальный
- `handleExportWithParams` (стр. 3267) — локальный
- `kind` (стр. 3269) — локальный
- `now` (стр. 3271) — локальный
- `daysSinceSaturday` (стр. 3284) — локальный
- `weekStart` (стр. 3285) — локальный
- `weekEnd` (стр. 3287) — локальный
- `monthStart` (стр. 3292) — локальный
- `monthEnd` (стр. 3293) — локальный
- `weekAgo` (стр. 3309) — локальный
- `handleSummaryReport` (стр. 3318) — локальный
- `key` (стр. 3319) — локальный
- `message` (стр. 3322) — локальный
- `message` (стр. 3326) — локальный
- `handleDeleteSettingsClient` (стр. 3334) — локальный
- `confirmed` (стр. 3335) — локальный
- `handleSaveClientCard` (стр. 3348) — локальный
- `draft` (стр. 3349) — локальный
- `draftHasCar` (стр. 3353) — локальный
- `draftHasPlate` (стр. 3354) — локальный
- `draftHasPlateType` (стр. 3355) — локальный
- `draftPlateType` (стр. 3356) — локальный
- `draftPlate` (стр. 3357) — локальный
- `mainIdx` (стр. 3361) — локальный
- `next` (стр. 3390) — локальный
- `handleSavePayrollSettings` (стр. 3406) — локальный
- `handleSaveOverrideEarned` (стр. 3418) — локальный
- `value` (стр. 3420) — локальный
- `num` (стр. 3422) — локальный
- `handleCancelOverrideEarned` (стр. 3438) — локальный
- `handleOpenServiceQuickEdit` (стр. 3443) — локальный
- `handleSaveServiceQuickEdit` (стр. 3447) — локальный
- `draft` (стр. 3449) — локальный
- `next` (стр. 3450) — локальный
- `handleAddBonus` (стр. 3474) — локальный
- `amount` (стр. 3476) — локальный
- `handleAddFine` (стр. 3504) — локальный
- `amount` (стр. 3506) — локальный
- `handleAddWriteOff` (стр. 3534) — локальный
- `amount` (стр. 3536) — локальный
- `rawWriteOffNote` (стр. 3546) — локальный
- `writeOffNoteToSend` (стр. 3547) — локальный
- `handleRepayPiggyDebt` (стр. 3574) — локальный
- `workerName` (стр. 3576) — локальный
- `ok` (стр. 3577) — локальный
- `n` (стр. 3593) — локальный
- `handleUpdateEntry` (стр. 3609) — локальный
- `amount` (стр. 3611) — локальный
- `handleDeleteEntry` (стр. 3635) — локальный
- `confirmed` (стр. 3637) — локальный
- `handleDispatchReminders` (стр. 3654) — локальный
- `response` (стр. 3657) — локальный
- `handleInactiveClientsReminder` (стр. 3670) — локальный
- `message` (стр. 3673) — локальный
- `handleAddPenalty` (стр. 3684) — локальный
- `workerName` (стр. 3691) — локальный
- `handleRevokePenalty` (стр. 3697) — локальный
- `handleRevokeAllPenalties` (стр. 3703) — локальный
- `confirmed` (стр. 3704) — локальный
- `handleFireWorker` (стр. 3711) — локальный
- `employee` (стр. 3712) — локальный
- `employeeTitle` (стр. 3713) — локальный
- `confirmed` (стр. 3714) — локальный
- `handleResetPassword` (стр. 3730) — локальный
- `resetBookingForm` (стр. 3756) — локальный
- `firstSvc` (стр. 3759) — локальный
- `openBookingForClient` (стр. 3785) — локальный
- `historyDate` (стр. 3786) — локальный
- `firstServiceId` (стр. 3788) — локальный
- `firstSvc` (стр. 3789) — локальный
- `availableBoxes` (стр. 3790) — локальный
- `defaultBox` (стр. 3791) — локальный
- `clientVehicles` (стр. 3792) — локальный
- `mainVehicle` (стр. 3795) — локальный
- `ownerClientVehicles` (стр. 3824) — локальный
- `source` (стр. 3826) — локальный
- `ownerClientMainVehicle` (стр. 3829) — локальный
- `vehicles` (стр. 3830) — локальный
- `ownerNewBookingClient` (стр. 3833) — локальный
- `bookingFormClient` (стр. 3835) — локальный
- `ownerNewBookingNote` (стр. 3837) — локальный
- `bookingFormNote` (стр. 3838) — локальный
- `ownerNewBookingClientVehicles` (стр. 3839) — локальный
- `bookingFormClientVehicles` (стр. 3840) — локальный
- `bookingClientQuery` (стр. 3841) — локальный
- `ownerClientQuery` (стр. 3842) — локальный
- `bookingClientMatches` (стр. 3843) — локальный
- `ownerClientMatches` (стр. 3845) — локальный
- `handleCreateClient` (стр. 3848) — локальный
- `nameError` (стр. 3850) — локальный
- `phoneError` (стр. 3854) — локальный
- `carError` (стр. 3858) — локальный
- `plateError` (стр. 3862) — локальный
- `created` (стр. 3870) — локальный
- `handleCreateBooking` (стр. 3896) — локальный
- `svc` (стр. 3898) — локальный
- `clientName` (стр. 3899) — локальный
- `clientPhone` (стр. 3900) — локальный
- `normalizedCar` (стр. 3901) — локальный
- `normalizedPlate` (стр. 3902) — локальный
- `requiresScheduledSlot` (стр. 3908) — локальный
- `outsourceProblem` (стр. 3925) — локальный
- `worker` (стр. 3942) — локальный
- `withoutMasterReminder` (стр. 3946) — локальный
- `booking` (стр. 3950) — локальный
- `ownerNewBookingMasterWorkers` (стр. 3992) — локальный
- `ownerNewBookingLocationLabel` (стр. 3993) — локальный
- `totalOwnerNewBookingPercent` (стр. 3994) — локальный
- `resetOwnerNewBookingDraft` (стр. 3996) — локальный
- `closeOwnerNewBookingModal` (стр. 4028) — локальный
- `validateOwnerNewBookingForm` (стр. 4033) — локальный
- `nameError` (стр. 4036) — локальный
- `phoneError` (стр. 4040) — локальный
- `carError` (стр. 4044) — локальный
- `plateError` (стр. 4048) — локальный
- `hasDate` (стр. 4051) — локальный
- `hasTime` (стр. 4052) — локальный
- `requiresScheduledSlot` (стр. 4053) — локальный
- `handleSaveOwnerNewBooking` (стр. 4068) — локальный
- `svc` (стр. 4072) — локальный
- `normalizedClientName` (стр. 4073) — локальный
- `normalizedCar` (стр. 4074) — локальный
- `normalizedPlate` (стр. 4075) — локальный
- `parsedDate` (стр. 4076) — локальный
- `worker` (стр. 4082) — локальный
- `outsourceProblem` (стр. 4086) — локальный
- `withoutMasterReminder` (стр. 4100) — локальный
- `normalizedDate` (стр. 4101) — локальный
- `created` (стр. 4104) — локальный
- `validateOwnerEditSlot` (стр. 4152) — локальный
- `parsedDate` (стр. 4161) — локальный
- `scheduleDay` (стр. 4166) — локальный
- `slotStart` (стр. 4170) — локальный
- `openMinutes` (стр. 4176) — локальный
- `closeMinutes` (стр. 4177) — локальный
- `slotEnd` (стр. 4178) — локальный
- `startTimeLabel` (стр. 4182) — локальный
- `openOwnerFullEditMode` (стр. 4191) — локальный
- `handleSaveOwnerBookingEdit` (стр. 4215) — локальный
- `editServiceId` (стр. 4222) — локальный
- `svc` (стр. 4223) — локальный
- `isDetailing` (стр. 4224) — локальный
- `requiresScheduledSlot` (стр. 4225) — локальный
- `slotChanged` (стр. 4226) — локальный
- `statusNeedsSlot` (стр. 4229) — локальный
- `slotErrors` (стр. 4231) — локальный
- `statusNeedsSlot` (стр. 4259) — локальный
- `price` (стр. 4267) — локальный
- `worker` (стр. 4276) — локальный
- `slotChanged` (стр. 4285) — локальный
- `statusNeedsSlot` (стр. 4286) — локальный
- `slotErrors` (стр. 4288) — локальный
- `normalized` (стр. 4296) — локальный
- `handleCancelOwnerBooking` (стр. 4324) — локальный
- `name` (стр. 4327) — локальный
- `picked` (стр. 4328) — локальный
- `handleOpenOwnerAddService` (стр. 4340) — локальный
- `handleAddOwnerService` (стр. 4348) — локальный
- `svc` (стр. 4354) — локальный
- `workersList` (стр. 4355) — локальный
- `worker` (стр. 4356) — локальный
- `updatedBooking` (стр. 4359) — локальный
- `handleOpenOwnerEditAsvc` (стр. 4379) — локальный
- `handleSaveOwnerEditAsvc` (стр. 4387) — локальный
- `workersList` (стр. 4393) — локальный
- `worker` (стр. 4394) — локальный
- `updatedBooking` (стр. 4397) — локальный
- `openRevenueDay` (стр. 4416) — локальный
- `kpiModal` (стр. 4417) — локальный
- `dateLabel` (стр. 4419) — локальный
- `yesterday` (стр. 4421) — локальный
- `title` (стр. 4423) — локальный
- `visibleKpiBookings` (стр. 4437) — локальный
- `isFutureDay` (стр. 4439) — локальный
- `today` (стр. 4440) — локальный
- `shiftRevenueDay` (стр. 4443) — локальный
- `next` (стр. 4444) — локальный
- `kpiCards` (стр. 4450) — локальный
- `byService` (стр. 4497) — локальный
- `totals` (стр. 4498) — локальный
- `total` (стр. 4500) — локальный
- `total` (стр. 4507) — локальный
- `revenueWeek` (стр. 4511) — локальный
- `days` (стр. 4513) — локальный
- `day` (стр. 4522) — локальный
- `day` (стр. 4526) — локальный
- `statusData` (стр. 4531) — локальный
- `topServiceName` (стр. 4540) — локальный
- `waitingForCalendar` (стр. 4541) — локальный
- `calendarOpen` (стр. 4545) — локальный
- `date` (стр. 4552) — локальный
- `visibleCalendarBookings` (стр. 4559) — локальный
- `visibleTodayBookings` (стр. 4562) — локальный
- `visibleArchiveBookings` (стр. 4564) — локальный
- `ownerCalendarMonthCells` (стр. 4565) — локальный
- `ownerCalendarMonthLabel` (стр. 4566) — локальный
- `ownerCalendarMonthMaxLoad` (стр. 4567) — локальный
- `calendarDayOpen` (стр. 4570) — локальный
- `calendarBookings` (стр. 4571) — локальный
- `ownerCalendarSelectedDayHours` (стр. 4573) — локальный
- `ownerCalendarSelectedDayTitle` (стр. 4579) — локальный
- `ownerCalendarLoadColors` (стр. 4584) — локальный
- `waitingForPiggy` (стр. 4585) — локальный
- `waitingForClients` (стр. 4588) — локальный
- `report` (стр. 4589) — локальный
- `piggyMovement` (стр. 4591) — локальный
- `totals` (стр. 4592) — локальный
- `clientInsights` (стр. 4598) — локальный
- `byClient` (стр. 4600) — локальный
- `history` (стр. 4602) — локальный
- `clientBookings` (стр. 4607) — локальный
- `clientCompleted` (стр. 4608) — локальный
- `favoriteServiceEntry` (стр. 4609) — локальный
- `clientQuery` (стр. 4629) — локальный
- `filteredClientInsights` (стр. 4630) — локальный
- `ownerStatusLabel` (стр. 4636) — локальный
- `ownerStatusBadge` (стр. 4647) — локальный
- `ownerStatusColor` (стр. 4658) — локальный
- `piggyBankLabel` (стр. 4669) — локальный
- `SwitchToggle` (стр. 4676) — локальный
- `SettingRow` (стр. 4685) — локальный
- `nextRole` (стр. 4708) — локальный
- `today` (стр. 4754) — локальный
- `today` (стр. 4804) — локальный
- `dayBookings` (стр. 4824) — локальный
- `loadTone` (стр. 4825) — локальный
- `loadWidth` (стр. 4826) — локальный
- `isToday` (стр. 4829) — локальный
- `today` (стр. 4936) — локальный
- `withoutMaster` (стр. 5093) — локальный
- `_fixed` (стр. 5140) — локальный
- `_addTotal` (стр. 5143) — локальный
- `_legacyTotal` (стр. 5144) — локальный
- `_base` (стр. 5145) — локальный
- `_pct` (стр. 5146) — локальный
- `_earned` (стр. 5147) — локальный
- `debt` (стр. 5518) — локальный
- `repayVal` (стр. 5520) — локальный
- `repayNum` (стр. 5521) — локальный
- `isValid` (стр. 5522) — локальный
- `payrollDraft` (стр. 5541) — локальный
- `ownerDisplayName` (стр. 5663) — локальный
- `worksAsMaster` (стр. 5679) — локальный
- `toggling` (стр. 5680) — локальный
- `linked` (стр. 5702) — локальный
- `ps` (стр. 5706) — локальный
- `debt` (стр. 5745) — локальный
- `repayId` (стр. 5747) — локальный
- `repayVal` (стр. 5748) — локальный
- `repayNum` (стр. 5749) — локальный
- `isValid` (стр. 5750) — локальный
- `debt` (стр. 5969) — локальный
- `repayVal` (стр. 5971) — локальный
- `repayNum` (стр. 5972) — локальный
- `isValid` (стр. 5973) — локальный
- `amount` (стр. 6124) — локальный
- `balance` (стр. 6126) — локальный
- `ok` (стр. 6128) — локальный
- `periodLabel` (стр. 6136) — локальный
- `visibleEntries` (стр. 6188) — локальный
- `isEditing` (стр. 6210) — локальный
- `isWriteOffNote` (стр. 6214) — локальный
- `getKindLabel` (стр. 6215) — локальный
- `resolvedKind` (стр. 6220) — локальный
- `canEdit` (стр. 6225) — локальный
- `reportReferralTotal` (стр. 6333) — локальный
- `key` (стр. 6359) — локальный
- `pct` (стр. 6431) — локальный
- `draft` (стр. 6569) — локальный
- `s` (стр. 6717) — локальный
- `fmt` (стр. 6742) — локальный
- `flowIcon` (стр. 6743) — локальный
- `workersPeople` (стр. 6751) — локальный
- `ownersPeople` (стр. 6752) — локальный
- `filtered` (стр. 6753) — локальный
- `meta` (стр. 6894) — локальный
- `expanded` (стр. 6895) — локальный
- `d` (стр. 6896) — локальный
- `isPiggyAdjustment` (стр. 6897) — локальный
- `expandable` (стр. 6898) — локальный
- `adjustment` (стр. 6899) — локальный
- `adjustmentLabel` (стр. 6900) — локальный
- `amountLabel` (стр. 6901) — локальный
- `counterparty` (стр. 6904) — локальный
- `distSum` (стр. 6905) — локальный
- `checked` (стр. 7036) — локальный
- `cameOutAt` (стр. 7100) — локальный
- `masterBookings` (стр. 7101) — локальный
- `visibleMasterBookings` (стр. 7104) — локальный
- `masterTotal` (стр. 7105) — локальный
- `grouped` (стр. 7318) — локальный
- `how` (стр. 7442) — локальный
- `asvcPiggyTotal` (стр. 7467) — локальный
- `mainPiggyDeposit` (стр. 7468) — локальный
- `piggyHow` (стр. 7469) — локальный
- `asvcMasterPayTotal` (стр. 7508) — локальный
- `asvcPiggyTotal` (стр. 7509) — локальный
- `totalDistributed` (стр. 7510) — локальный
- `expectedTotal` (стр. 7511) — локальный
- `diff` (стр. 7512) — локальный
- `ok` (стр. 7513) — локальный
- `undistributed` (стр. 7514) — локальный
- `auto` (стр. 7560) — локальный
- `hasOverride` (стр. 7561) — локальный
- `raw` (стр. 7580) — локальный
- `value` (стр. 7581) — локальный
- `auto` (стр. 7619) — локальный
- `amount` (стр. 7635) — локальный
- `positive` (стр. 7652) — локальный
- `label` (стр. 7653) — локальный
- `currentYear` (стр. 7762) — локальный
- `isDeposit` (стр. 7985) — локальный
- `txLabel` (стр. 7986) — локальный
- `histMatch` (стр. 7987) — локальный
- `weeklyFromHistory` (стр. 7988) — локальный
- `weeklyFromArchive` (стр. 7989) — локальный
- `weeklyToShow` (стр. 7990) — локальный
- `weekStartToShow` (стр. 7991) — локальный
- `weekStartBalToShow` (стр. 7993) — локальный
- `weeklyWdToShow` (стр. 7995) — локальный
- `q` (стр. 8293) — локальный
- `summary` (стр. 8297) — локальный
- `cardMaterialsCost` (стр. 8298) — локальный
- `stockItem` (стр. 8299) — локальный
- `summaryLines` (стр. 8302) — локальный
- `v` (стр. 8533) — локальный
- `v` (стр. 8558) — локальный
- `clamped` (стр. 8560) — локальный
- `file` (стр. 8670) — локальный
- `isActive` (стр. 9378) — локальный
- `isActive` (стр. 9390) — локальный
- `val` (стр. 9481) — локальный
- `val` (стр. 9486) — локальный
- `checked` (стр. 9539) — локальный
- `text` (стр. 9553) — локальный
- `val` (стр. 9622) — локальный
- `active` (стр. 9654) — локальный
- `active` (стр. 9683) — локальный
- `val` (стр. 9734) — локальный
- `val` (стр. 9780) — локальный
- `date` (стр. 9781) — локальный
- `depCurrent` (стр. 9812) — локальный
- `depAmount` (стр. 9813) — локальный
- `active` (стр. 9832) — локальный
- `val` (стр. 9858) — локальный
- `profit` (стр. 9960) — локальный
- `val` (стр. 10182) — локальный
- `ownerName` (стр. 10236) — локальный
- `nextValue` (стр. 10308) — локальный
- `nextValue` (стр. 10321) — локальный
- `isActive` (стр. 10396) — локальный
- `svc` (стр. 10442) — локальный
- `prevSvc` (стр. 10444) — локальный
- `wasDefaultPrice` (стр. 10445) — локальный
- `val` (стр. 10468) — локальный
- `checked` (стр. 10519) — локальный
- `_svc` (стр. 10537) — локальный
- `_isFixed` (стр. 10538) — локальный
- `assigned` (стр. 10548) — локальный
- `matches` (стр. 10648) — локальный
- `matches` (стр. 10655) — локальный
- `mainVehicle` (стр. 10658) — локальный
- `clientVehicles` (стр. 10666) — локальный
- `additionalTotal` (стр. 10717) — локальный
- `legacyServicesTotal` (стр. 10718) — локальный
- `baseServicePrice` (стр. 10719) — локальный
- `_fixed` (стр. 10745) — локальный
- `_addTotal` (стр. 10748) — локальный
- `_legacyTotal` (стр. 10749) — локальный
- `_base` (стр. 10750) — локальный
- `_svcSettings` (стр. 10751) — локальный
- `_earned` (стр. 10752) — локальный
- `updated` (стр. 10766) — локальный
- `live` (стр. 10777) — локальный
- `earned` (стр. 10802) — локальный
- `earned` (стр. 10826) — локальный
- `how` (стр. 10879) — локальный
- `asvcPiggyTotal` (стр. 10900) — локальный
- `mainPiggyDeposit` (стр. 10901) — локальный
- `piggyHow` (стр. 10902) — локальный
- `_isFixed` (стр. 11060) — локальный
- `assigned` (стр. 11066) — локальный
- `val` (стр. 11129) — локальный
- `parsedQty` (стр. 11159) — локальный
- `safeQty` (стр. 11160) — локальный
- `raw` (стр. 11171) — локальный
- `val` (стр. 11176) — локальный
- `svc` (стр. 11283) — локальный
- `prevSvc` (стр. 11285) — локальный
- `wasDefaultPrice` (стр. 11286) — локальный
- `val` (стр. 11312) — локальный
- `revenueDate` (стр. 11522) — локальный
- `isToday` (стр. 11523) — локальный
- `picked` (стр. 11536) — локальный
- `svc` (стр. 11714) — локальный
- `prevSvc` (стр. 11716) — локальный
- `wasDefaultPrice` (стр. 11717) — локальный
- `picked` (стр. 11733) — локальный
- `rawOrder` (стр. 11736) — локальный
- `isClassic` (стр. 11737) — локальный
- `orderTxt` (стр. 11738) — локальный
- `checked` (стр. 11808) — локальный
- `assigned` (стр. 11840) — локальный
- `w` (стр. 11909) — локальный
- `pct` (стр. 11910) — локальный
- `earned` (стр. 11911) — локальный
- `_svc` (стр. 11912) — локальный
- `_fixed` (стр. 11913) — локальный
- `checked` (стр. 12004) — локальный
- `assigned` (стр. 12036) — локальный
- `nextValue` (стр. 12155) — локальный
- `nextValue` (стр. 12166) — локальный
- `isActive` (стр. 12192) — локальный
- `svc` (стр. 12222) — локальный
- `prevSvc` (стр. 12224) — локальный
- `wasDefaultPrice` (стр. 12225) — локальный
- `nextDuration` (стр. 12247) — локальный
- `nextStatus` (стр. 12265) — локальный
- `val` (стр. 12294) — локальный
- `nextDate` (стр. 12295) — локальный
- `nextTime` (стр. 12308) — локальный
- `checked` (стр. 12340) — локальный
- `_svc` (стр. 12358) — локальный
- `_isFixed` (стр. 12359) — локальный
- `assigned` (стр. 12368) — локальный
- `parsedQty` (стр. 12445) — локальный
- `safeQty` (стр. 12446) — локальный
- `raw` (стр. 12457) — локальный
- `val` (стр. 12462) — локальный
- `matches` (стр. 12606) — локальный
- `matches` (стр. 12613) — локальный
- `mainVehicle` (стр. 12616) — локальный
- `clientVehicles` (стр. 12624) — локальный
- `val` (стр. 12690) — локальный
- `val` (стр. 12766) — локальный
- `svcIndex` (стр. 12819) — локальный
- `svc` (стр. 12820) — локальный
- `patch` (стр. 12822) — локальный
- `samplePrice` (стр. 12824) — локальный
- `samplePercent` (стр. 12825) — локальный
- `effectiveOrder` (стр. 12826) — локальный
- `filtered` (стр. 12827) — локальный
- `svcMaterialsCost` (стр. 12830) — локальный
- `stockItem` (стр. 12831) — локальный
- `applyMaterials` (стр. 12834) — локальный
- `cost` (стр. 12835) — локальный
- `stockItem` (стр. 12836) — локальный
- `patchMaterialQty` (стр. 12841) — локальный
- `list` (стр. 12842) — локальный
- `removeMaterial` (стр. 12847) — локальный
- `list` (стр. 12848) — локальный
- `servicePayloadForPreview` (стр. 12852) — локальный
- `previewBody` (стр. 12865) — локальный
- `previewKey` (стр. 12869) — локальный
- `simPriceNum` (стр. 12872) — локальный
- `simPercentNum` (стр. 12873) — локальный
- `simComplaintNum` (стр. 12874) — локальный
- `simDopsBody` (стр. 12875) — локальный
- `rowPrice` (стр. 12877) — локальный
- `rowFixed` (стр. 12879) — локальный
- `rowOutsource` (стр. 12880) — локальный
- `simBody` (стр. 12896) — локальный
- `simKey` (стр. 12902) — локальный
- `sim` (стр. 12904) — локальный
- `localPreview` (стр. 12905) — локальный
- `canonical` (стр. 12910) — локальный
- `preview` (стр. 12911) — локальный
- `total` (стр. 12919) — локальный
- `distributed` (стр. 12920) — локальный
- `formulaError` (стр. 12921) — локальный
- `q` (стр. 12940) — локальный
- `matches` (стр. 12941) — локальный
- `active` (стр. 12951) — локальный
- `stockItem` (стр. 13064) — локальный
- `insufficient` (стр. 13065) — локальный
- `rawOrder` (стр. 13201) — локальный
- `pipelineActive` (стр. 13202) — локальный
- `step` (стр. 13214) — локальный
- `move` (стр. 13215) — локальный
- `list` (стр. 13216) — локальный
- `to` (стр. 13217) — локальный
- `rowSvc` (стр. 13362) — локальный
- `simAsvcPiggy` (стр. 13431) — локальный
- `simMainPiggy` (стр. 13432) — локальный
- `simTotal` (стр. 13433) — локальный
- `simDistributed` (стр. 13434) — локальный
- `simUndistributed` (стр. 13435) — локальный
- `pays` (стр. 13460) — локальный
- `remainder` (стр. 13463) — локальный
- `rowPiggy` (стр. 13464) — локальный
- `rowOwners` (стр. 13467) — локальный
- `rowBank` (стр. 13468) — локальный
- `stepLabel` (стр. 13500) — локальный
- `b` (стр. 13575) — локальный
- `svc` (стр. 13576) — локальный
- `paymentLabel` (стр. 13577) — локальный
- `segmentLabel` (стр. 13578) — локальный
- `payouts` (стр. 13731) — локальный
- `entries` (стр. 13746) — локальный
- `bonus` (стр. 13747) — локальный
- `advance` (стр. 13748) — локальный
- `isLegacyFine` (стр. 13749) — локальный
- `deduction` (стр. 13750) — локальный
- `fine` (стр. 13751) — локальный
- `adjustment` (стр. 13752) — локальный
- `shiftPay` (стр. 13753) — локальный
- `svc` (стр. 13779) — локальный
- `patchDraft` (стр. 13781) — локальный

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

### frontend/src/app/components/owner/screens/OwnerClientsScreen.tsx (782 строк)

- `OwnerClientsScreen` (стр. 29)
- `clientHistories` (стр. 87) — локальный
- `filteredSettingsClients` (стр. 96) — локальный
- `normalized` (стр. 99) — локальный
- `normalized` (стр. 103) — локальный
- `plates` (стр. 105) — локальный
- `query` (стр. 113) — локальный
- `selectedSettingsClient` (стр. 116) — локальный
- `selectedSettingsClientCardDraft` (стр. 117) — локальный
- `selectedHistory` (стр. 118) — локальный
- `selectedSettingsClientBookings` (стр. 119) — локальный
- `selectedSettingsClientFilteredBookings` (стр. 120) — локальный
- `selectedSettingsClientVehicles` (стр. 121) — локальный
- `ownerStatusLabel` (стр. 127) — локальный
- `ownerStatusBadge` (стр. 138) — локальный
- `normalizeOwnerPhoneSearchValue` (стр. 149) — локальный
- `history` (стр. 221) — локальный
- `spent` (стр. 222) — локальный
- `lastBooking` (стр. 223) — локальный
- `clientDisplayName` (стр. 224) — локальный
- `clientPhone` (стр. 225) — локальный
- `pt` (стр. 341) — локальный
- `pt` (стр. 362) — локальный
- `isMain` (стр. 569) — локальный
- `client` (стр. 585) — локальный
- `current` (стр. 587) — локальный
- `selected` (стр. 597) — локальный
- `client` (стр. 631) — локальный
- `current` (стр. 633) — локальный
- `client` (стр. 677) — локальный
- `current` (стр. 679) — локальный
- `ownerPaymentLabel` (стр. 777) — локальный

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

### frontend/src/app/components/owner/screens/OwnerStockPage.tsx (374 строк)

- `STOCK_UNITS` (стр. 11) — локальный
- `buildCategoryTree` (стр. 21) — локальный
- `map` (стр. 22) — локальный
- `node` (стр. 26) — локальный
- `sortRec` (стр. 30) — локальный
- `flattenCategories` (стр. 37) — локальный
- `tree` (стр. 38) — локальный
- `dfs` (стр. 40) — локальный
- `getDescendantIds` (стр. 46) — локальный
- `map` (стр. 47) — локальный
- `result` (стр. 49) — локальный
- `queue` (стр. 50) — локальный
- `visited` (стр. 51) — локальный
- `cur` (стр. 53) — локальный
- `children` (стр. 56) — локальный
- `collectSubtreeIds` (стр. 61) — локальный
- `ids` (стр. 62) — локальный
- `OwnerStockPage` (стр. 73)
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
- `handleWriteOff` (стр. 138) — локальный
- `qty` (стр. 140) — локальный
- `glass` (стр. 158) — локальный
- `sub` (стр. 159) — локальный
- `inputCls` (стр. 160) — локальный
- `selectCls` (стр. 161) — локальный
- `renderStockTree` (стр. 163) — локальный
- `allIds` (стр. 165) — локальный
- `subtreeItems` (стр. 166) — локальный
- `childContent` (стр. 168) — локальный
- `hasVisibleChild` (стр. 169) — локальный
- `cid` (стр. 170) — локальный
- `directItems` (стр. 184) — локальный
- `cat` (стр. 201) — локальный
- `renderCategoryManagerTree` (стр. 230) — локальный
- `descendantCount` (стр. 232) — локальный
- `withoutCat` (стр. 281) — локальный
- `InlineRename` (стр. 365) — локальный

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

### frontend/src/app/components/shared/AttendanceTable.tsx (172 строк)

- `AttendanceTable` (стр. 34)
- `data` (стр. 42) — локальный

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

### frontend/src/app/components/shared/ClientArchive.tsx (81 строк)

- `useClientList` (стр. 7)
- `rows` (стр. 9) — локальный
- `archivedCount` (стр. 13) — локальный
- `tabs` (стр. 14) — локальный
- `ClientArchiveAction` (стр. 42)
- `pending` (стр. 45) — локальный
- `archived` (стр. 46) — локальный
- `title` (стр. 47) — локальный
- `Icon` (стр. 48) — локальный
- `name` (стр. 49) — локальный
- `change` (стр. 51) — локальный

### frontend/src/app/components/shared/ClientDirectoryNotice.tsx (30 строк)

- `ClientDirectoryNotice` (стр. 4)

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

### frontend/src/app/components/shared/OutsourcerFields.tsx (253 строк)

- `useOutsourcers` (стр. 13)
- `request` (стр. 17) — локальный
- `reload` (стр. 18) — локальный
- `next` (стр. 20) — локальный
- `ensureLoaded` (стр. 32) — локальный
- `create` (стр. 35) — локальный
- `created` (стр. 36) — локальный
- `OutsourcerFields` (стр. 57)
- `options` (стр. 65) — локальный
- `left` (стр. 66) — локальный
- `handleCreate` (стр. 68) — локальный
- `name` (стр. 69) — локальный
- `created` (стр. 73) — локальный
- `BookingOutsourceEditor` (стр. 157)
- `additionalTotal` (стр. 163) — локальный
- `mainPrice` (стр. 166) — локальный
- `missingName` (стр. 171) — локальный
- `name` (стр. 172) — локальный
- `open` (стр. 176) — локальный
- `save` (стр. 183) — локальный
- `invalid` (стр. 215) — локальный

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

### frontend/src/app/components/shared/useStockReceipt.ts (48 строк)

- `useStockReceipt` (стр. 15)
- `busy` (стр. 17) — локальный
- `handleAddStock` (стр. 20) — локальный
- `qty` (стр. 22) — локальный
- `price` (стр. 23) — локальный
- `category` (стр. 28) — локальный

### frontend/src/app/components/shared/useWriteOffHistory.ts (23 строк)

- `useWriteOffHistory` (стр. 4)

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

### frontend/src/app/components/worker/screens/WorkerProfileScreen.tsx (670 строк)

- `WorkerProfileScreen` (стр. 41)
- `allMyTasks` (стр. 116) — локальный
- `visibleTasks` (стр. 117) — локальный
- `summary` (стр. 135) — локальный
- `payrollSummary` (стр. 138) — локальный
- `controller` (стр. 141) — локальный
- `taskCount` (стр. 164) — локальный
- `earnedForDisplay` (стр. 165) — локальный
- `completedCount` (стр. 166) — локальный
- `myPenalties` (стр. 167) — локальный
- `complaintState` (стр. 168) — локальный
- `chemistryItems` (стр. 169) — локальный
- `handleSaveProfile` (стр. 172) — локальный
- `handleSubmitShiftChecklist` (стр. 178) — локальный
- `saved` (стр. 181) — локальный
- `handleSavePass` (стр. 196) — локальный
- `handleGenerateTelegramCode` (стр. 223) — локальный
- `handleSaveNotifications` (стр. 227) — локальный
- `glass` (стр. 234) — локальный
- `sub` (стр. 235) — локальный
- `primaryColor` (стр. 238) — локальный
- `accentColor` (стр. 239) — локальный
- `enabled` (стр. 496) — локальный
- `w` (стр. 552) — локальный
- `earned` (стр. 553) — локальный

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

### frontend/src/app/components/worker/WorkerApp.tsx (813 строк)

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
- `formatBookingInstant` (стр. 95) — локальный
- `date` (стр. 97) — локальный
- `TaskTimer` (стр. 103) — локальный
- `WorkerApp` (стр. 112)
- `workerId` (стр. 132) — локальный
- `earnings` (стр. 142) — локальный
- `myNotifications` (стр. 166) — локальный
- `unreadCount` (стр. 168) — локальный
- `isBroadcast` (стр. 174) — локальный
- `refreshRef` (стр. 178) — локальный
- `tick` (стр. 182) — локальный
- `todayTasks` (стр. 190) — локальный
- `glass` (стр. 194) — локальный
- `bg` (стр. 195) — локальный
- `text` (стр. 196) — локальный
- `sub` (стр. 197) — локальный
- `primary` (стр. 198) — локальный
- `accent` (стр. 199) — локальный
- `surface` (стр. 200) — локальный
- `closeStart` (стр. 202) — локальный
- `handleStartTask` (стр. 208) — локальный
- `updated` (стр. 214) — локальный
- `openFinishModal` (стр. 224) — локальный
- `handleFinish` (стр. 233) — локальный
- `nextNote` (стр. 239) — локальный
- `updated` (стр. 243) — локальный
- `headerTitle` (стр. 276) — локальный
- `isMyService` (стр. 356) — локальный
- `isOutsource` (стр. 357) — локальный
- `created` (стр. 464) — локальный
- `started` (стр. 465) — локальный
- `completed` (стр. 466) — локальный
- `isActive` (стр. 552) — локальный
- `isOwnerMsg` (стр. 689) — локальный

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

### frontend/src/app/context/AppContext.tsx (2343 строк)

- `EMPTY_CONTENT` (стр. 1025)
- `timeToMinutes` (стр. 1047) — локальный
- `minutesToTime` (стр. 1054) — локальный
- `hours` (стр. 1055) — локальный
- `minutes` (стр. 1056) — локальный
- `buildTimeSlots` (стр. 1060) — локальный
- `timeRangesOverlap` (стр. 1068) — локальный
- `AppContext` (стр. 1072) — локальный
- `normalizeWorker` (стр. 1074) — локальный
- `normalizeBooking` (стр. 1090) — локальный
- `normalizeBootstrap` (стр. 1101) — локальный
- `checkConsent` (стр. 1118) — локальный
- `response` (стр. 1119) — локальный
- `THEME_OVERRIDE_KEY` (стр. 1125) — локальный
- `readThemeOverride` (стр. 1126) — локальный
- `raw` (стр. 1128) — локальный
- `writeThemeOverride` (стр. 1134) — локальный
- `getWriteOffHistory` (стр. 1143) — локальный
- `listShiftChecklists` (стр. 1147) — локальный
- `entries` (стр. 1148) — локальный
- `listAdminShiftInspections` (стр. 1152) — локальный
- `entries` (стр. 1153) — локальный
- `AppProvider` (стр. 1161)
- `override` (стр. 1168) — локальный
- `syncDates` (стр. 1195) — локальный
- `now` (стр. 1197) — локальный
- `nextDay` (стр. 1198) — локальный
- `todayLabel` (стр. 1209) — локальный
- `tomorrowLabel` (стр. 1210) — локальный
- `applyBootstrap` (стр. 1212) — локальный
- `normalized` (стр. 1213) — локальный
- `params` (стр. 1248) — локальный
- `older` (стр. 1257) — локальный
- `params` (стр. 1263) — локальный
- `startRolePreview` (стр. 1275) — локальный
- `bootstrap` (стр. 1279) — локальный
- `stopRolePreview` (стр. 1292) — локальный
- `bootstrap` (стр. 1296) — локальный
- `handleError` (стр. 1309) — локальный
- `message` (стр. 1310) — локальный
- `restoreSession` (стр. 1315) — локальный
- `applyTelegramTheme` (стр. 1325) — локальный
- `root` (стр. 1329) — локальный
- `theme` (стр. 1330) — локальный
- `cssVar` (стр. 1333) — локальный
- `tg` (стр. 1340) — локальный
- `logout` (стр. 1357) — локальный
- `loginClient` (стр. 1386) — локальный
- `bootstrap` (стр. 1390) — локальный
- `linkStaff` (стр. 1404) — локальный
- `bootstrap` (стр. 1408) — локальный
- `switchRole` (стр. 1422) — локальный
- `bootstrap` (стр. 1426) — локальный
- `updateClientProfile` (стр. 1440) — локальный
- `payload` (стр. 1441) — локальный
- `saved` (стр. 1442) — локальный
- `remindAdminAboutInactiveClients` (стр. 1446) — локальный
- `response` (стр. 1447) — локальный
- `addClient` (стр. 1451) — локальный
- `commit` (стр. 1452) — локальный
- `created` (стр. 1453) — локальный
- `normalized` (стр. 1454) — локальный
- `updateClientCard` (стр. 1460) — локальный
- `commit` (стр. 1461) — локальный
- `saved` (стр. 1462) — локальный
- `normalized` (стр. 1463) — локальный
- `setClientArchived` (стр. 1468) — локальный
- `commit` (стр. 1469) — локальный
- `saved` (стр. 1470) — локальный
- `deleteClient` (стр. 1477) — локальный
- `commit` (стр. 1478) — локальный
- `listDepositClients` (стр. 1484) — локальный
- `items` (стр. 1485) — локальный
- `getDepositOverview` (стр. 1489) — локальный
- `overview` (стр. 1490) — локальный
- `updateDepositSubscription` (стр. 1498) — локальный
- `commit` (стр. 1499) — локальный
- `overview` (стр. 1500) — локальный
- `restoreAfterVisit` (стр. 1512) — локальный
- `depositTopUp` (стр. 1518) — локальный
- `commit` (стр. 1519) — локальный
- `body` (стр. 1520) — локальный
- `txn` (стр. 1521) — локальный
- `request` (стр. 1522) — локальный
- `depositAdjust` (стр. 1533) — локальный
- `body` (стр. 1534) — локальный
- `overview` (стр. 1535) — локальный
- `request` (стр. 1536) — локальный
- `depositRecordWash` (стр. 1549) — локальный
- `commit` (стр. 1550) — локальный
- `overview` (стр. 1551) — локальный
- `request` (стр. 1552) — локальный
- `lastWashAt` (стр. 1559) — локальный
- `depositSettleMonth` (стр. 1569) — локальный
- `overview` (стр. 1570) — локальный
- `resolveOwnerExportDelivery` (стр. 1584) — локальный
- `failedCount` (стр. 1586) — локальный
- `downloadDepositExport` (стр. 1601) — локальный
- `downloadDepositExportAll` (стр. 1605) — локальный
- `sendDepositExport` (стр. 1609) — локальный
- `sendDepositExportAll` (стр. 1613) — локальный
- `addBooking` (стр. 1617) — локальный
- `saved` (стр. 1618) — локальный
- `send` (стр. 1619) — локальный
- `body` (стр. 1620) — локальный
- `created` (стр. 1626) — локальный
- `existingClient` (стр. 1633) — локальный
- `nextClient` (стр. 1635) — локальный
- `updateBooking` (стр. 1660) — локальный
- `saved` (стр. 1661) — локальный
- `updated` (стр. 1662) — локальный
- `deleteBooking` (стр. 1675) — локальный
- `saved` (стр. 1676) — локальный
- `addBookingService` (стр. 1682) — локальный
- `saved` (стр. 1683) — локальный
- `updated` (стр. 1684) — локальный
- `addBookingAdditionalService` (стр. 1690) — локальный
- `saved` (стр. 1691) — локальный
- `updated` (стр. 1692) — локальный
- `updateBookingAdditionalService` (стр. 1698) — локальный
- `saved` (стр. 1699) — локальный
- `updated` (стр. 1700) — локальный
- `removeBookingAdditionalService` (стр. 1706) — локальный
- `saved` (стр. 1707) — локальный
- `updated` (стр. 1708) — локальный
- `addNotification` (стр. 1714) — локальный
- `created` (стр. 1715) — локальный
- `markNotificationRead` (стр. 1735) — локальный
- `markAllNotificationsRead` (стр. 1740) — локальный
- `refreshNotifications` (стр. 1754) — локальный
- `list` (стр. 1755) — локальный
- `sendWorkerBroadcast` (стр. 1763) — локальный
- `body` (стр. 1764) — локальный
- `result` (стр. 1765) — локальный
- `takeNotificationToWork` (стр. 1770) — локальный
- `updated` (стр. 1771) — локальный
- `completeNotificationTask` (стр. 1775) — локальный
- `updated` (стр. 1776) — локальный
- `addStockItem` (стр. 1780) — локальный
- `created` (стр. 1781) — локальный
- `body` (стр. 1782) — локальный
- `updateStockItem` (стр. 1791) — локальный
- `updated` (стр. 1792) — локальный
- `writeOffStock` (стр. 1796) — локальный
- `updated` (стр. 1797) — локальный
- `deleteStockItem` (стр. 1801) — локальный
- `addStockCategory` (стр. 1806) — локальный
- `created` (стр. 1807) — локальный
- `updateStockCategory` (стр. 1811) — локальный
- `updated` (стр. 1812) — локальный
- `deleteStockCategory` (стр. 1818) — локальный
- `removed` (стр. 1820) — локальный
- `addExpense` (стр. 1829) — локальный
- `created` (стр. 1830) — локальный
- `addIncome` (стр. 1834) — локальный
- `created` (стр. 1835) — локальный
- `updateExpense` (стр. 1839) — локальный
- `updated` (стр. 1840) — локальный
- `updateIncome` (стр. 1844) — локальный
- `updated` (стр. 1845) — локальный
- `addPenalty` (стр. 1849) — локальный
- `revokePenalty` (стр. 1854) — локальный
- `revokeAllPenalties` (стр. 1859) — локальный
- `createTelegramLinkCode` (стр. 1864) — локальный
- `created` (стр. 1865) — локальный
- `downloadOwnerExport` (стр. 1869) — локальный
- `fallback` (стр. 1870) — локальный
- `qs` (стр. 1873) — локальный
- `qstr` (стр. 1878) — локальный
- `sendOwnerExportToTelegram` (стр. 1884) — локальный
- `fallback` (стр. 1885) — локальный
- `qs` (стр. 1888) — локальный
- `qstr` (стр. 1893) — локальный
- `sendOwnerSummaryReport` (стр. 1899) — локальный
- `response` (стр. 1900) — локальный
- `failedCount` (стр. 1904) — локальный
- `dispatchOwnerReminders` (стр. 1910) — локальный
- `saveServices` (стр. 1920) — локальный
- `saveBoxes` (стр. 1925) — локальный
- `saveSchedule` (стр. 1929) — локальный
- `saveAdminProfile` (стр. 1933) — локальный
- `saved` (стр. 1934) — локальный
- `saveAdminNotificationSettings` (стр. 1938) — локальный
- `saved` (стр. 1939) — локальный
- `saveWorkerProfile` (стр. 1943) — локальный
- `saved` (стр. 1944) — локальный
- `normalized` (стр. 1945) — локальный
- `saveWorkerNotificationSettings` (стр. 1952) — локальный
- `saved` (стр. 1953) — локальный
- `saveOwnerCompany` (стр. 1960) — локальный
- `saved` (стр. 1961) — локальный
- `saveOwnerNotificationSettings` (стр. 1965) — локальный
- `saved` (стр. 1966) — локальный
- `saveOwnerIntegrations` (стр. 1970) — локальный
- `saved` (стр. 1971) — локальный
- `saveOwnerSecurity` (стр. 1975) — локальный
- `saved` (стр. 1976) — локальный
- `saveWorkerSettings` (стр. 1980) — локальный
- `saved` (стр. 1981) — локальный
- `saveAdminWorkerPayroll` (стр. 1985) — локальный
- `params` (стр. 1987) — локальный
- `saved` (стр. 1992) — локальный
- `normalized` (стр. 1993) — локальный
- `nextWorker` (стр. 1995) — локальный
- `setOwnerMasterRole` (стр. 2000) — локальный
- `saved` (стр. 2001) — локальный
- `normalized` (стр. 2002) — локальный
- `exists` (стр. 2004) — локальный
- `saveContent` (стр. 2011) — локальный
- `saved` (стр. 2012) — локальный
- `createPayrollEntry` (стр. 2016) — локальный
- `submitConsent` (стр. 2021) — локальный
- `submitShiftChecklist` (стр. 2025) — локальный
- `entry` (стр. 2026) — локальный
- `submitAdminShiftInspection` (стр. 2033) — локальный
- `entry` (стр. 2040) — локальный
- `openShiftForMasters` (стр. 2051) — локальный
- `entry` (стр. 2052) — локальный
- `hireWorker` (стр. 2063) — локальный
- `created` (стр. 2064) — локальный
- `normalized` (стр. 2065) — локальный
- `fireWorker` (стр. 2075) — локальный
- `resetWorkerPassword` (стр. 2080) — локальный
- `changePassword` (стр. 2087) — локальный
- `requestOwnerDatabaseReset` (стр. 2094) — локальный
- `response` (стр. 2095) — локальный
- `approveOwnerDatabaseReset` (стр. 2112) — локальный
- `response` (стр. 2113) — локальный
- `executeOwnerDatabaseReset` (стр. 2129) — локальный
- `response` (стр. 2130) — локальный
- `getTimeSlotsForDate` (стр. 2138) — локальный
- `parsedDate` (стр. 2139) — локальный
- `day` (стр. 2141) — локальный
- `openMinutes` (стр. 2144) — локальный
- `closeMinutes` (стр. 2145) — локальный
- `durationMinutes` (стр. 2148) — локальный
- `scheduleSlots` (стр. 2149) — локальный
- `candidateBoxes` (стр. 2150) — локальный
- `boxNames` (стр. 2155) — локальный
- `slotStart` (стр. 2157) — локальный
- `slotEnd` (стр. 2159) — локальный
- `bookingStart` (стр. 2166) — локальный
- `getBookingAvailabilityForDate` (стр. 2173) — локальный
- `durationMinutes` (стр. 2174) — локальный
- `params` (стр. 2176) — локальный
- `response` (стр. 2186) — локальный
- `next` (стр. 2205) — локальный
- `tg` (стр. 2211) — локальный
- `useApp` (стр. 2335)
- `ctx` (стр. 2336) — локальный
- `getWorkerNotificationSettings` (стр. 2341)

### frontend/src/app/context/notifications.test.ts (26 строк)

- `row` (стр. 4) — локальный
- `incoming` (стр. 8) — локальный
- `current` (стр. 9) — локальный
- `copy` (стр. 12) — локальный
- `updated` (стр. 20) — локальный

### frontend/src/app/context/notifications.ts (15 строк)

- `reconcileNotifications` (стр. 7)
- `prev` (стр. 9) — локальный

### frontend/src/app/context/sessionRequests.test.ts (193 строк)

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
- `r` (стр. 77) — локальный
- `save` (стр. 79) — локальный
- `first` (стр. 80) — локальный
- `second` (стр. 86) — локальный
- `r` (стр. 93) — локальный
- `r` (стр. 103) — локальный
- `r` (стр. 114) — локальный
- `refresh` (стр. 116) — локальный
- `read` (стр. 121) — локальный
- `snapshot` (стр. 130) — локальный
- `last` (стр. 131) — локальный
- `first` (стр. 132) — локальный
- `directory` (стр. 133) — локальный
- `apply` (стр. 134) — локальный
- `update` (стр. 135) — локальный
- `fetch` (стр. 136) — локальный
- `requests` (стр. 137) — локальный
- `r` (стр. 143) — локальный
- `clients` (стр. 146) — локальный
- `r` (стр. 154) — локальный
- `read` (стр. 156) — локальный
- `r` (стр. 164) — локальный
- `r` (стр. 173) — локальный
- `r` (стр. 184) — локальный
- `a` (стр. 185) — локальный
- `b` (стр. 188) — локальный

### frontend/src/app/context/sessionRequests.ts (232 строк)

- `mergeBookingHistory` (стр. 6)
- `rows` (стр. 8) — локальный
- `days` (стр. 13) — локальный
- `day` (стр. 14) — локальный
- `checkSession` (стр. 51) — локальный
- `createSessionRequests` (стр. 60)
- `start` (стр. 73) — локальный
- `restore` (стр. 81) — локальный
- `request` (стр. 83) — локальный
- `clear` (стр. 92) — локальный
- `beginChange` (стр. 97) — локальный
- `current` (стр. 98) — локальный
- `readPages` (стр. 105) — локальный
- `cursors` (стр. 107) — локальный
- `page` (стр. 110) — локальный
- `loadBookingHistory` (стр. 123) — локальный
- `current` (стр. 124) — локальный
- `previous` (стр. 127) — локальный
- `revision` (стр. 131) — локальный
- `rows` (стр. 132) — локальный
- `readDirectory` (стр. 143) — локальный
- `rows` (стр. 145) — локальный
- `cursors` (стр. 146) — локальный
- `changed` (стр. 149) — локальный
- `page` (стр. 151) — локальный
- `loadClientDirectory` (стр. 168) — локальный
- `current` (стр. 169) — локальный
- `previous` (стр. 172) — локальный
- `revision` (стр. 176) — локальный
- `rows` (стр. 177) — локальный
- `refreshBootstrap` (стр. 186) — локальный
- `current` (стр. 187) — локальный
- `previous` (стр. 189) — локальный
- `request` (стр. 191) — локальный
- `revision` (стр. 194) — локальный
- `clients` (стр. 201) — локальный
- `from` (стр. 206) — локальный
- `keepFullHistory` (стр. 209) — локальный
- `rows` (стр. 211) — локальный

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

### frontend/src/app/utils/requestIntent.test.ts (77 строк)

- `storage` (стр. 4) — локальный
- `values` (стр. 5) — локальный
- `values` (стр. 19) — локальный
- `send` (стр. 20) — локальный
- `a` (стр. 21) — локальный
- `b` (стр. 22) — локальный
- `next` (стр. 26) — локальный
- `values` (стр. 32) — локальный
- `draft` (стр. 33) — локальный
- `fresh` (стр. 43) — локальный
- `same` (стр. 44) — локальный
- `values` (стр. 50) — локальный
- `draft` (стр. 52) — локальный
- `send` (стр. 58) — локальный
- `values` (стр. 67) — локальный
- `key` (стр. 75) — локальный

### frontend/src/app/utils/requestIntent.ts (69 строк)

- `pending` (стр. 3) — локальный
- `sending` (стр. 4) — локальный
- `newClientRequestId` (стр. 6)
- `storageKey` (стр. 11) — локальный
- `bytes` (стр. 14) — локальный
- `digest` (стр. 15) — локальный
- `sendWithKey` (стр. 22) — локальный
- `acquire` (стр. 24) — локальный
- `result` (стр. 45) — локальный
- `submitOnce` (стр. 55)
- `serialized` (стр. 60) — локальный
- `inFlight` (стр. 64) — локальный
- `request` (стр. 66) — локальный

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

### carwash/src/app/components/Contact.tsx (314 строк)

- `Contact` (стр. 9)
- `pending` (стр. 28) — локальный
- `handleSubmit` (стр. 31) — локальный
- `id` (стр. 37) — локальный
- `base` (стр. 41) — локальный
- `response` (стр. 42) — локальный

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

### Showcase/src/app/components/BookingSection.tsx (243 строк)

- `services` (стр. 5) — локальный
- `vehicles` (стр. 14) — локальный
- `BookingSection` (стр. 16)
- `serviceRef` (стр. 22) — локальный
- `handleChange` (стр. 24) — локальный
- `pending` (стр. 28) — локальный
- `handleSubmit` (стр. 30) — локальный
- `id` (стр. 41) — локальный
- `base` (стр. 45) — локальный
- `response` (стр. 46) — локальный
- `serviceFiltered` (стр. 66) — локальный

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

### api/index.py (7 строк)

## Native (Electron)

### native/electron/src/backend-process.js (120 строк)

- `http` (стр. 6) — локальный
- `path` (стр. 7) — локальный
- `readBuild` (стр. 10) — локальный
- `name` (стр. 11) — локальный
- `meta` (стр. 12) — локальный
- `health` (стр. 17) — локальный
- `req` (стр. 19) — локальный
- `startBackend` (стр. 40) — локальный
- `instance` (стр. 41) — локальный
- `child` (стр. 42) — локальный
- `exited` (стр. 53) — локальный
- `ready` (стр. 55) — локальный
- `fail` (стр. 56) — локальный
- `check` (стр. 62) — локальный
- `lines` (стр. 86) — локальный
- `match` (стр. 91) — локальный
- `stop` (стр. 105) — локальный
- `timer` (стр. 113) — локальный

### native/electron/src/main.js (109 строк)

- `path` (стр. 5) — локальный
- `backendOptions` (стр. 13) — локальный
- `desktop` (стр. 14) — локальный
- `directory` (стр. 15) — локальный
- `executable` (стр. 18) — локальный
- `build` (стр. 19) — локальный
- `env` (стр. 21) — локальный
- `legacy` (стр. 24) — локальный
- `hasOldData` (стр. 25) — локальный
- `createWindow` (стр. 35) — локальный
- `urlPolicy` (стр. 36) — локальный
- `isThisWindow` (стр. 75) — локальный
- `cancel` (стр. 76) — локальный
- `port` (стр. 90) — локальный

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

### native/electron/test/backend-process.test.js (95 строк)

- `test` (стр. 3) — локальный
- `assert` (стр. 4) — локальный
- `path` (стр. 6) — локальный
- `http` (стр. 7) — локальный
- `build` (стр. 11) — локальный
- `options` (стр. 12) — локальный
- `launchServer` (стр. 14) — локальный
- `server` (стр. 19) — локальный
- `backend` (стр. 35) — локальный
- `backend` (стр. 44) — локальный
- `backend` (стр. 53) — локальный
- `closed` (стр. 60) — локальный
- `backend` (стр. 61) — локальный
- `other` (стр. 68) — локальный
- `backend` (стр. 72) — локальный
- `backend` (стр. 87) — локальный

### native/electron/test/url-policy.test.js (38 строк)

- `test` (стр. 3) — локальный
- `assert` (стр. 4) — локальный
- `policy` (стр. 7) — локальный

## Desktop (PyInstaller)

### desktop/build.py (118 строк)

Классы и функции (5):

- `def run(*args, cwd=ROOT, env=None) -> None:` (стр. 21)
- `def metadata() -> dict:` (стр. 25)
- `def verify(bundle: Path) -> None:` (стр. 38)
- `def install(source: Path, destination: Path) -> None:` (стр. 53)
- `def build(portable: bool) -> None:` (стр. 71)

### desktop/run_frozen.py (96 строк)

Роуты (1):

```
  `GET /api/desktop/health` -> `main.desktop_health` (декоратор: стр. 58)
```

Классы и функции (5):

- `def main() -> None:` (стр. 15)
- `async def main.desktop_lifespan(application):` (стр. 47)
- `def main.desktop_health():` (стр. 59)
- `def main.on_ready():` (стр. 64)
- `def main.wait_for_parent():` (стр. 71)

### desktop/storage.py (144 строк)

Классы и функции (7):

- `def _sqlite_paths(target: Path) -> tuple[Path, Path] | None:` (стр. 17)
- `def _program_marker(root: Path, database: Path) -> Path:` (стр. 36)
- `def _identity(database: Path) -> str:` (стр. 45)
- `def _check_database(root: Path, db: Path, marker: Path) -> None:` (стр. 66)
- `def _mark(marker: Path, identity: str) -> None:` (стр. 81)
- `def configure_storage(exe_dir: Path) -> Path:` (стр. 92)
- `def mark_storage_ready(target: Path) -> None:` (стр. 128)

## Учебная сборка (training/frontend)

### training/frontend/src/app/api.ts (376 строк)

- `PUBLIC_API` (стр. 2) — локальный
- `trainingApi` (стр. 4) — локальный
- `configured` (стр. 5) — локальный
- `endpoint` (стр. 8) — локальный
- `publicEndpoint` (стр. 9) — локальный
- `TRAINING_API` (стр. 20)
- `getInitData` (стр. 74) — локальный
- `fromTelegram` (стр. 75) — локальный
- `getErrorDetail` (стр. 83) — локальный
- `payload` (стр. 86) — локальный
- `messages` (стр. 90) — локальный
- `field` (стр. 91) — локальный
- `msg` (стр. 92) — локальный
- `getDownloadFileName` (стр. 102) — локальный
- `disposition` (стр. 103) — локальный
- `utf8Match` (стр. 104) — локальный
- `plainMatch` (стр. 108) — локальный
- `getTelegramWebApp` (стр. 115)
- `getTelegramInitData` (стр. 119)
- `isHelpMode` (стр. 123)
- `params` (стр. 126) — локальный
- `apiRequest` (стр. 132)
- `landing` (стр. 284) — локальный
- `isPublic` (стр. 285) — локальный
- `initData` (стр. 288) — локальный
- `response` (стр. 291) — локальный
- `apiDownload` (стр. 311)
- `initData` (стр. 314) — локальный
- `response` (стр. 319) — локальный
- `fileName` (стр. 328) — локальный
- `blob` (стр. 329) — локальный
- `objectUrl` (стр. 330) — локальный
- `anchor` (стр. 331) — локальный
- `apiUploadFile` (стр. 341)
- `initData` (стр. 343) — локальный
- `formData` (стр. 344) — локальный
- `response` (стр. 346) — локальный
- `apiBlobUrl` (стр. 357)
- `initData` (стр. 360) — локальный
- `response` (стр. 365) — локальный
- `blob` (стр. 374) — локальный

### training/frontend/src/app/App.tsx (774 строк)

- `NOOP` (стр. 52) — локальный
- `ConsentDialog` (стр. 54) — локальный
- `primary` (стр. 59) — локальный
- `sub` (стр. 60) — локальный
- `bg` (стр. 61) — локальный
- `text` (стр. 62) — локальный
- `handleAgree` (стр. 64) — локальный
- `WelcomeScreen` (стр. 288) — локальный
- `bg` (стр. 308) — локальный
- `text` (стр. 309) — локальный
- `sub` (стр. 310) — локальный
- `primary` (стр. 311) — локальный
- `glass` (стр. 312) — локальный
- `inputCls` (стр. 315) — локальный
- `validate` (стр. 317) — локальный
- `nameError` (стр. 319) — локальный
- `carError` (стр. 320) — локальный
- `plateError` (стр. 321) — локальный
- `handleClientSubmit` (стр. 330) — локальный
- `message` (стр. 341) — локальный
- `handleStaffLink` (стр. 346) — локальный
- `message` (стр. 352) — локальный
- `navRef` (стр. 357) — локальный
- `handleBack` (стр. 360) — локальный
- `AppContent` (стр. 660) — локальный
- `usePath` (стр. 732) — локальный
- `onPopState` (стр. 735) — локальный
- `LandingWrapper` (стр. 742) — локальный
- `App` (стр. 750)
- `path` (стр. 751) — локальный

### training/frontend/src/app/components/admin/AdminApp.tsx (4674 строк)

- `SERVICE_TYPE_OPTIONS` (стр. 66) — локальный
- `adminServiceResourceGroupForCategory` (стр. 72) — локальный
- `DEFAULT_SHIFT_SUPPLIES` (стр. 84) — локальный
- `SHIFT_PHOTO_CATEGORIES` (стр. 90) — локальный
- `SHIFT_PHOTO_MAX_DIMENSION` (стр. 107) — локальный
- `SHIFT_PHOTO_TARGET_BYTES` (стр. 108) — локальный
- `SHIFT_PHOTO_MIN_QUALITY` (стр. 109) — локальный
- `STOCK_UNITS` (стр. 124) — локальный
- `isDetailingService` (стр. 125) — локальный
- `serviceResourceGroup` (стр. 129) — локальный
- `hasManualScheduling` (стр. 133) — локальный
- `bookingBoxesForService` (стр. 137) — локальный
- `bookingLocationLabel` (стр. 145) — локальный
- `parseBookingMinutes` (стр. 149) — локальный
- `match` (стр. 150) — локальный
- `hours` (стр. 152) — локальный
- `minutes` (стр. 153) — локальный
- `bookingBlocksBox` (стр. 158) — локальный
- `nextStart` (стр. 161) — локальный
- `existingStart` (стр. 162) — локальный
- `nextEnd` (стр. 164) — локальный
- `existingEnd` (стр. 165) — локальный
- `pickDefaultBookingBox` (стр. 169) — локальный
- `resourceGroup` (стр. 178) — локальный
- `preferred` (стр. 179) — локальный
- `fallback` (стр. 180) — локальный
- `candidates` (стр. 181) — локальный
- `paymentLabel` (стр. 186) — локальный
- `normalizePhoneSearchValue` (стр. 195) — локальный
- `bookingStatusRequiresScheduledSlot` (стр. 199) — локальный
- `numberInputValue` (стр. 203) — локальный
- `numberFromInput` (стр. 207) — локальный
- `toISODate` (стр. 211) — локальный
- `parsed` (стр. 212) — локальный
- `y` (стр. 214) — локальный
- `m` (стр. 215) — локальный
- `d` (стр. 216) — локальный
- `TIME_SLOTS` (стр. 220) — локальный
- `h` (стр. 221) — локальный
- `m` (стр. 222) — локальный
- `dataUrlApproxBytes` (стр. 226) — локальный
- `padding` (стр. 228) — локальный
- `loadImage` (стр. 232) — локальный
- `image` (стр. 234) — локальный
- `compressShiftPhoto` (стр. 241) — локальный
- `objectUrl` (стр. 242) — локальный
- `image` (стр. 244) — локальный
- `scale` (стр. 245) — локальный
- `width` (стр. 246) — локальный
- `height` (стр. 247) — локальный
- `canvas` (стр. 248) — локальный
- `context` (стр. 251) — локальный
- `AdminApp` (стр. 269)
- `parentCategories` (стр. 346) — локальный
- `selectableBookingDates` (стр. 424) — локальный
- `masterWorkers` (стр. 430) — локальный
- `selectedClient` (стр. 431) — локальный
- `normalizedClientSearchQuery` (стр. 432) — локальный
- `filteredClients` (стр. 435) — локальный
- `plates` (стр. 440) — локальный
- `selectedClientBookings` (стр. 448) — локальный
- `leftDate` (стр. 452) — локальный
- `rightDate` (стр. 453) — локальный
- `selectedClientFilteredBookings` (стр. 458) — локальный
- `svc` (стр. 460) — локальный
- `selectedClientVehicles` (стр. 464) — локальный
- `newBookingClientVehicles` (стр. 468) — локальный
- `client` (стр. 470) — локальный
- `selectedClientSpent` (стр. 476) — локальный
- `selectedClientCompletedCount` (стр. 479) — локальный
- `selectedClientUpcoming` (стр. 480) — локальный
- `selectedClientLastVisit` (стр. 481) — локальный
- `shiftSupplies` (стр. 482) — локальный
- `uploadedShiftPhotos` (стр. 487) — локальный
- `selectedService` (стр. 500) — локальный
- `defaultBoxForService` (стр. 518) — локальный
- `settingsBoxes` (стр. 530) — локальный
- `bookingFormBoxes` (стр. 531) — локальный
- `editBookingBoxes` (стр. 532) — локальный
- `newBookingLocationLabel` (стр. 535) — локальный
- `editBookingLocationLabel` (стр. 536) — локальный
- `handler` (стр. 590) — локальный
- `detail` (стр. 591) — локальный
- `modalMaxHeight` (стр. 600) — локальный
- `vv` (стр. 604) — локальный
- `handler` (стр. 606) — локальный
- `el` (стр. 607) — локальный
- `staffRoleTitle` (стр. 620) — локальный
- `staffNotificationsRole` (стр. 621) — локальный
- `adminNotifications` (стр. 622) — локальный
- `unreadCount` (стр. 627) — локальный
- `todayBookings` (стр. 628) — локальный
- `completedAll` (стр. 629) — локальный
- `totalRevenue` (стр. 630) — локальный
- `glass` (стр. 632) — локальный
- `bg` (стр. 633) — локальный
- `text` (стр. 634) — локальный
- `sub` (стр. 635) — локальный
- `primary` (стр. 636) — локальный
- `accent` (стр. 637) — локальный
- `surface` (стр. 638) — локальный
- `inputCls` (стр. 639) — локальный
- `selectCls` (стр. 640) — локальный
- `timeToMinutes` (стр. 641) — локальный
- `match` (стр. 642) — локальный
- `hours` (стр. 644) — локальный
- `minutes` (стр. 645) — локальный
- `byService` (стр. 651) — локальный
- `byStatus` (стр. 657) — локальный
- `byPayment` (стр. 668) — локальный
- `workerStats` (стр. 675) — локальный
- `bw` (стр. 679) — локальный
- `avgCheck` (стр. 686) — локальный
- `conversionRate` (стр. 687) — локальный
- `scheduleSummary` (стр. 688) — локальный
- `revenueData` (стр. 689) — локальный
- `formatted` (стр. 690) — локальный
- `hourData` (стр. 696) — локальный
- `handleStatusChange` (стр. 700) — локальный
- `target` (стр. 701) — локальный
- `statusNeedsSlot` (стр. 702) — локальный
- `handleDeleteClient` (стр. 714) — локальный
- `confirmed` (стр. 715) — локальный
- `handleCreateClient` (стр. 720) — локальный
- `nameError` (стр. 722) — локальный
- `phoneError` (стр. 726) — локальный
- `carError` (стр. 730) — локальный
- `plateError` (стр. 734) — локальный
- `created` (стр. 742) — локальный
- `handleSaveClientCard` (стр. 764) — локальный
- `draft` (стр. 765) — локальный
- `handleShiftPhotoChange` (стр. 779) — локальный
- `file` (стр. 780) — локальный
- `dataUrl` (стр. 784) — локальный
- `handleSubmitShiftInspection` (стр. 796) — локальный
- `primaryPhoto` (стр. 800) — локальный
- `uploadedCategoriesLabel` (стр. 807) — локальный
- `composedNote` (стр. 808) — локальный
- `saved` (стр. 812) — локальный
- `validateClientName` (стр. 829) — локальный
- `validateClientPhone` (стр. 833) — локальный
- `validateBookingDate` (стр. 837) — локальный
- `parsedDate` (стр. 839) — локальный
- `scheduleDay` (стр. 844) — локальный
- `normalizedTime` (стр. 849) — локальный
- `slotStart` (стр. 850) — локальный
- `openMinutes` (стр. 859) — локальный
- `closeMinutes` (стр. 860) — локальный
- `slotEnd` (стр. 861) — локальный
- `validateBookingDateForEdit` (стр. 871) — локальный
- `parsedDate` (стр. 873) — локальный
- `scheduleDay` (стр. 878) — локальный
- `normalizedTime` (стр. 883) — локальный
- `slotStart` (стр. 884) — локальный
- `openMinutes` (стр. 890) — локальный
- `closeMinutes` (стр. 891) — локальный
- `slotEnd` (стр. 892) — локальный
- `validateBookingDateTimeFormat` (стр. 902) — локальный
- `parsedDate` (стр. 904) — локальный
- `validateNewBookingForm` (стр. 917) — локальный
- `selectedService` (стр. 919) — локальный
- `nameError` (стр. 921) — локальный
- `phoneError` (стр. 925) — локальный
- `carError` (стр. 929) — локальный
- `plateError` (стр. 933) — локальный
- `hasDate` (стр. 936) — локальный
- `hasTime` (стр. 937) — локальный
- `requiresScheduledSlot` (стр. 938) — локальный
- `validation` (стр. 955) — локальный
- `resetNewBookingDraft` (стр. 965) — локальный
- `openNewBookingModal` (стр. 995) — локальный
- `openAdditionalServiceModal` (стр. 1000) — локальный
- `openNewBookingForClient` (стр. 1009) — локальный
- `historyDate` (стр. 1011) — локальный
- `clientVehicles` (стр. 1013) — локальный
- `mainVehicle` (стр. 1015) — локальный
- `hasPriorVisits` (стр. 1016) — локальный
- `closeNewBookingModal` (стр. 1034) — локальный
- `handleAddService` (стр. 1039) — локальный
- `svc` (стр. 1044) — локальный
- `workersList` (стр. 1045) — локальный
- `worker` (стр. 1046) — локальный
- `updatedBooking` (стр. 1049) — локальный
- `handleRemoveService` (стр. 1069) — локальный
- `handleOpenEditAsvc` (стр. 1073) — локальный
- `handleSaveEditAsvc` (стр. 1081) — локальный
- `workersList` (стр. 1086) — локальный
- `worker` (стр. 1087) — локальный
- `updatedBooking` (стр. 1090) — локальный
- `closeAddServiceModal` (стр. 1107) — локальный
- `openEditModal` (стр. 1113) — локальный
- `handleSaveEditedBooking` (стр. 1135) — локальный
- `editServiceId` (стр. 1137) — локальный
- `detailingBooking` (стр. 1138) — локальный
- `requiresScheduledSlot` (стр. 1139) — локальный
- `statusNeedsSlot` (стр. 1141) — локальный
- `slotChanged` (стр. 1142) — локальный
- `validationErrors` (стр. 1144) — локальный
- `handleDeleteBooking` (стр. 1198) — локальный
- `name` (стр. 1200) — локальный
- `handleAssignWorkers` (стр. 1207) — локальный
- `updatedWorkers` (стр. 1209) — локальный
- `w` (стр. 1210) — локальный
- `handleSaveNewBooking` (стр. 1218) — локальный
- `effectiveStatus` (стр. 1221) — локальный
- `svc` (стр. 1228) — локальный
- `normalizedClientName` (стр. 1229) — локальный
- `normalizedCar` (стр. 1230) — локальный
- `normalizedPlate` (стр. 1231) — локальный
- `hasDateTime` (стр. 1232) — локальный
- `parsedDate` (стр. 1233) — локальный
- `clientLabel` (стр. 1238) — локальный
- `carLabel` (стр. 1239) — локальный
- `createdWorkers` (стр. 1240) — локальный
- `worker` (стр. 1241) — локальный
- `normalizedDate` (стр. 1250) — локальный
- `requestScheduleLabel` (стр. 1283) — локальный
- `loadPayrollData` (стр. 1300) — локальный
- `params` (стр. 1306) — локальный
- `handleSaveSettings` (стр. 1318) — локальный
- `handleGenerateTelegramCode` (стр. 1358) — локальный
- `handleCreatePayrollEntry` (стр. 1362) — локальный
- `draft` (стр. 1363) — локальный
- `amount` (стр. 1364) — локальный
- `liveWorker` (стр. 1369) — локальный
- `accruedFromBookings` (стр. 1370) — локальный
- `handleAddStock` (стр. 1401) — локальный
- `parentCats` (стр. 1403) — локальный
- `qty` (стр. 1404) — локальный
- `rawPrice` (стр. 1405) — локальный
- `unitPrice` (стр. 1406) — локальный
- `handleWriteOff` (стр. 1414) — локальный
- `item` (стр. 1416) — локальный
- `openCompleteModal` (стр. 1425) — локальный
- `handleCompleteBooking` (стр. 1434) — локальный
- `normalizedAmount` (стр. 1436) — локальный
- `nextNote` (стр. 1441) — локальный
- `nextPrice` (стр. 1442) — локальный
- `totalPercent` (стр. 1465) — локальный
- `totalNewBookingPercent` (стр. 1466) — локальный
- `tooltipStyle` (стр. 1468) — локальный
- `nextRole` (стр. 1483) — локальный
- `_fixed` (стр. 1579) — локальный
- `clientBookings` (стр. 1714) — локальный
- `spent` (стр. 1715) — локальный
- `lastBooking` (стр. 1716) — локальный
- `leftDate` (стр. 1717) — локальный
- `rightDate` (стр. 1718) — локальный
- `clientDisplayName` (стр. 1722) — локальный
- `clientPhone` (стр. 1723) — локальный
- `children` (стр. 2074) — локальный
- `parentItems` (стр. 2075) — локальный
- `itemCat` (стр. 2077) — локальный
- `parentCats` (стр. 2208) — локальный
- `childCats` (стр. 2209) — локальный
- `parentId` (стр. 2217) — локальный
- `children` (стр. 2218) — локальный
- `selectedParentId` (стр. 2228) — локальный
- `children` (стр. 2231) — локальный
- `cat` (стр. 2237) — локальный
- `name` (стр. 2271) — локальный
- `name` (стр. 2287) — локальный
- `name` (стр. 2299) — локальный
- `name` (стр. 2310) — локальный
- `q` (стр. 2385) — локальный
- `matchesQuery` (стр. 2386) — локальный
- `q` (стр. 2436) — локальный
- `photo` (стр. 2460) — локальный
- `checked` (стр. 2493) — локальный
- `liveWorker` (стр. 2845) — локальный
- `payrollSummary` (стр. 2846) — локальный
- `isActive` (стр. 3017) — локальный
- `earned` (стр. 3179) — локальный
- `earned` (стр. 3203) — локальный
- `additionalTotal` (стр. 3225) — локальный
- `legacyServicesTotal` (стр. 3226) — локальный
- `baseServicePrice` (стр. 3227) — локальный
- `svc` (стр. 3312) — локальный
- `prevSvc` (стр. 3314) — локальный
- `wasDefaultPrice` (стр. 3315) — локальный
- `checked` (стр. 3378) — локальный
- `assigned` (стр. 3407) — локальный
- `w` (стр. 3476) — локальный
- `pct` (стр. 3477) — локальный
- `earned` (стр. 3478) — локальный
- `checked` (стр. 3564) — локальный
- `assigned` (стр. 3590) — локальный
- `assigned` (стр. 3661) — локальный
- `svc` (стр. 3829) — локальный
- `prevSvc` (стр. 3831) — локальный
- `wasDefaultPrice` (стр. 3832) — локальный
- `v` (стр. 3848) — локальный
- `v` (стр. 3855) — локальный
- `nextValue` (стр. 4038) — локальный
- `nextValue` (стр. 4051) — локальный
- `nextValue` (стр. 4162) — локальный
- `nextValue` (стр. 4173) — локальный
- `isActive` (стр. 4199) — локальный
- `svc` (стр. 4228) — локальный
- `prevSvc` (стр. 4230) — локальный
- `wasDefaultPrice` (стр. 4231) — локальный
- `nextDuration` (стр. 4253) — локальный
- `nextStatus` (стр. 4271) — локальный
- `val` (стр. 4300) — локальный
- `nextDate` (стр. 4301) — локальный
- `nextTime` (стр. 4314) — локальный
- `_svc` (стр. 4342) — локальный
- `_isFixed` (стр. 4343) — локальный
- `assigned` (стр. 4352) — локальный
- `parsedQty` (стр. 4425) — локальный
- `safeQty` (стр. 4426) — локальный
- `raw` (стр. 4437) — локальный
- `val` (стр. 4442) — локальный
- `catIds` (стр. 4492) — локальный
- `catIds` (стр. 4514) — локальный
- `q` (стр. 4599) — локальный
- `matches` (стр. 4600) — локальный
- `q` (стр. 4607) — локальный
- `matches` (стр. 4608) — локальный
- `clientVehicles` (стр. 4611) — локальный
- `mainVehicle` (стр. 4613) — локальный
- `clientVehicles` (стр. 4621) — локальный

### training/frontend/src/app/components/admin/ContentEditor.tsx (440 строк)

- `ImageUploader` (стр. 23) — локальный
- `inputRef` (стр. 25) — локальный
- `handleFile` (стр. 27) — локальный
- `file` (стр. 28) — локальный
- `result` (стр. 32) — локальный
- `src` (стр. 42) — локальный
- `ContentEditor` (стр. 90)
- `handleSave` (стр. 102) — локальный
- `updateHero` (стр. 116) — локальный
- `updateStat` (стр. 120) — локальный
- `updateAbout` (стр. 127) — локальный
- `updateService` (стр. 131) — локальный
- `addService` (стр. 138) — локальный
- `removeService` (стр. 142) — локальный
- `addFeature` (стр. 146) — локальный
- `updateFeature` (стр. 153) — локальный
- `removeFeature` (стр. 160) — локальный
- `updateWork` (стр. 167) — локальный
- `addWork` (стр. 174) — локальный
- `removeWork` (стр. 178) — локальный
- `next` (стр. 303) — локальный
- `q` (стр. 331) — локальный
- `matchesQuery` (стр. 332) — локальный
- `q` (стр. 380) — локальный

### training/frontend/src/app/components/client/ClientApp.tsx (1320 строк)

- `NOOP` (стр. 24) — локальный
- `UPCOMING_STATUSES` (стр. 48) — локальный
- `HISTORY_STATUSES` (стр. 49) — локальный
- `CANCELLABLE_STATUSES` (стр. 50) — локальный
- `isBoxRentalService` (стр. 53) — локальный
- `isDetailingService` (стр. 57) — локальный
- `serviceResourceGroup` (стр. 61) — локальный
- `bookingBoxesForService` (стр. 65) — локальный
- `isManualSchedulingBooking` (стр. 71) — локальный
- `ClientApp` (стр. 75)
- `todayStart` (стр. 114) — локальный
- `parsedSelectedDate` (стр. 125) — локальный
- `nextAvailableDate` (стр. 127) — локальный
- `parsedDate` (стр. 128) — локальный
- `handler` (стр. 143) — локальный
- `detail` (стр. 144) — локальный
- `parsedSelectedDate` (стр. 163) — локальный
- `loadAvailability` (стр. 171) — локальный
- `durationMinutes` (стр. 174) — локальный
- `nextSlots` (стр. 177) — локальный
- `raw` (стр. 199) — локальный
- `hasMain` (стр. 202) — локальный
- `vehicles` (стр. 203) — локальный
- `activeServices` (стр. 219) — локальный
- `categories` (стр. 220) — локальный
- `clientBookings` (стр. 221) — локальный
- `upcomingBookings` (стр. 222) — локальный
- `pastBookings` (стр. 223) — локальный
- `completedBookings` (стр. 224) — локальный
- `totalSpent` (стр. 225) — локальный
- `favoriteService` (стр. 226) — локальный
- `myNotifications` (стр. 232) — локальный
- `unreadCount` (стр. 233) — локальный
- `normalizedSearchQuery` (стр. 235) — локальный
- `filteredServices` (стр. 236) — локальный
- `compatibleBoxes` (стр. 241) — локальный
- `defaultBoxName` (стр. 242) — локальный
- `selectedServiceIsBoxRental` (стр. 244) — локальный
- `selectedServiceIsDetailing` (стр. 245) — локальный
- `selectedDuration` (стр. 246) — локальный
- `selectedPrice` (стр. 251) — локальный
- `selectedDayDate` (стр. 256) — локальный
- `selectedDaySchedule` (стр. 257) — локальный
- `selectedDayWorkingHours` (стр. 260) — локальный
- `profileVehicles` (стр. 266) — локальный
- `primaryProfileVehicle` (стр. 269) — локальный
- `bookingVehicles` (стр. 270) — локальный
- `visibleProfileVehicles` (стр. 273) — локальный
- `selectedBookingVehicle` (стр. 274) — локальный
- `glass` (стр. 276) — локальный
- `bg` (стр. 280) — локальный
- `text` (стр. 281) — локальный
- `sub` (стр. 282) — локальный
- `primary` (стр. 283) — локальный
- `primaryBtn` (стр. 284) — локальный
- `secondaryBtn` (стр. 285) — локальный
- `slotCards` (стр. 286) — локальный
- `availableSlotCards` (стр. 287) — локальный
- `occupiedSlotCards` (стр. 288) — локальный
- `slotAvailabilityLoadingLabel` (стр. 289) — локальный
- `slotAvailabilityEmptyLabel` (стр. 290) — локальный
- `handleAddToCalendar` (стр. 292) — локальный
- `handleConfirmBooking` (стр. 300) — локальный
- `nextAvailableDate` (стр. 306) — локальный
- `parsedDate` (стр. 307) — локальный
- `primaryVehicle` (стр. 314) — локальный
- `booking` (стр. 315) — локальный
- `handleSaveProfile` (стр. 339) — локальный
- `nameError` (стр. 341) — локальный
- `primaryVehicle` (стр. 342) — локальный
- `carError` (стр. 343) — локальный
- `plateError` (стр. 344) — локальный
- `normalizedVehicles` (стр. 351) — локальный
- `normalizedProfile` (стр. 361) — локальный
- `handleCancelBooking` (стр. 380) — локальный
- `mainBtnState` (стр. 384) — локальный
- `navRef` (стр. 403) — локальный
- `handleBack` (стр. 406) — локальный
- `selected` (стр. 632) — локальный
- `selected` (стр. 719) — локальный
- `selected` (стр. 764) — локальный
- `slotClass` (стр. 765) — локальный
- `nextCar` (стр. 1042) — локальный
- `baseVehicles` (стр. 1044) — локальный
- `nextPlate` (стр. 1059) — локальный
- `baseVehicles` (стр. 1061) — локальный
- `nextCar` (стр. 1099) — локальный
- `baseVehicles` (стр. 1101) — локальный
- `nextPlate` (стр. 1116) — локальный
- `baseVehicles` (стр. 1118) — локальный
- `baseVehicles` (стр. 1131) — локальный
- `BookingCard` (стр. 1272) — локальный
- `manualScheduling` (стр. 1282) — локальный

### training/frontend/src/app/components/figma/ImageWithFallback.tsx (27 строк)

- `ImageWithFallback` (стр. 6)
- `handleError` (стр. 9) — локальный

### training/frontend/src/app/components/help/HelpDemoApp.tsx (256 строк)

- `toastStub` (стр. 31) — локальный
- `useHelpMockContext` (стр. 35) — локальный
- `noop` (стр. 36) — локальный
- `reject` (стр. 37) — локальный
- `HelpDemoApp` (стр. 168)
- `toggleTheme` (стр. 171) — локальный
- `onNavigate` (стр. 174) — локальный
- `d` (стр. 175) — локальный
- `onSwitch` (стр. 180) — локальный
- `d` (стр. 181) — локальный
- `ctx` (стр. 193) — локальный

### training/frontend/src/app/components/landing/Contact.tsx (140 строк)

- `Contact` (стр. 9)
- `pending` (стр. 15) — локальный
- `handleSubmit` (стр. 21) — локальный
- `id` (стр. 31) — локальный
- `receipt` (стр. 35) — локальный

### training/frontend/src/app/components/landing/Footer.tsx (64 строк)

- `Footer` (стр. 3)
- `year` (стр. 4) — локальный

### training/frontend/src/app/components/landing/Hero.tsx (114 строк)

- `API_BASE` (стр. 4) — локальный
- `resolveImageUrl` (стр. 6) — локальный
- `STAT_ICONS` (стр. 29) — локальный
- `scrollToSection` (стр. 31) — локальный
- `id` (стр. 32) — локальный
- `Hero` (стр. 36)
- `h` (стр. 37) — локальный
- `bg` (стр. 38) — локальный
- `stats` (стр. 39) — локальный
- `Icon` (стр. 90) — локальный

### training/frontend/src/app/components/landing/LandingPage.tsx (45 строк)

- `LandingPage` (стр. 13)
- `contactRef` (стр. 16) — локальный
- `handleBook` (стр. 24) — локальный

### training/frontend/src/app/components/landing/Navbar.tsx (91 строк)

- `navLinks` (стр. 4) — локальный
- `Navbar` (стр. 12)
- `onScroll` (стр. 17) — локальный
- `handleNav` (стр. 22) — локальный
- `el` (стр. 28) — локальный

### training/frontend/src/app/components/landing/Pricing.tsx (87 строк)

- `FALLBACK_PLANS` (стр. 6) — локальный
- `Pricing` (стр. 12)
- `plans` (стр. 13) — локальный
- `q` (стр. 27) — локальный
- `visiblePlans` (стр. 28) — локальный

### training/frontend/src/app/components/landing/Services.tsx (86 строк)

- `Services` (стр. 15)
- `services` (стр. 16) — локальный
- `q` (стр. 18) — локальный
- `visibleServices` (стр. 19) — локальный
- `ServiceCard` (стр. 56) — локальный

### training/frontend/src/app/components/landing/StudioInfo.tsx (66 строк)

- `API_BASE` (стр. 5) — локальный
- `resolveImageUrl` (стр. 7) — локальный
- `StudioInfo` (стр. 14)
- `imgSrc` (стр. 17) — локальный

### training/frontend/src/app/components/landing/Testimonials.tsx (46 строк)

- `reviews` (стр. 3) — локальный
- `Testimonials` (стр. 10)

### training/frontend/src/app/components/landing/Works.tsx (100 строк)

- `API_BASE` (стр. 6) — локальный
- `resolveImageUrl` (стр. 8) — локальный
- `Works` (стр. 24)
- `items` (стр. 26) — локальный

### training/frontend/src/app/components/landing/WorksPage.tsx (39 строк)

- `WorksPage` (стр. 8)

### training/frontend/src/app/components/owner/DepositPanel.tsx (1146 строк)

- `toISODate` (стр. 22) — локальный
- `parsed` (стр. 23) — локальный
- `y` (стр. 25) — локальный
- `m` (стр. 26) — локальный
- `d` (стр. 27) — локальный
- `TIME_SLOTS` (стр. 31) — локальный
- `h` (стр. 32) — локальный
- `m` (стр. 33) — локальный
- `MONTH_LABELS` (стр. 37) — локальный
- `PLAN_OPTIONS` (стр. 39) — локальный
- `TXN_TYPE_OPTIONS` (стр. 46) — локальный
- `monthKeyToLabel` (стр. 54) — локальный
- `match` (стр. 55) — локальный
- `monthIndex` (стр. 57) — локальный
- `currentMonthKey` (стр. 61) — локальный
- `now` (стр. 62) — локальный
- `txnMonthOf` (стр. 66) — локальный
- `parts` (стр. 67) — локальный
- `formatMoney` (стр. 71) — локальный
- `planLabel` (стр. 75) — локальный
- `fieldLabel` (стр. 79) — локальный
- `BalanceSparkline` (стр. 83) — локальный
- `points` (стр. 84) — локальный
- `sorted` (стр. 86) — локальный
- `values` (стр. 87) — локальный
- `min` (стр. 88) — локальный
- `max` (стр. 89) — локальный
- `range` (стр. 90) — локальный
- `w` (стр. 91) — локальный
- `h` (стр. 92) — локальный
- `coords` (стр. 99) — локальный
- `Sheet` (стр. 123) — локальный
- `DepositPanel` (стр. 153)
- `glass` (стр. 171) — локальный
- `sub` (стр. 172) — локальный
- `primary` (стр. 173) — локальный
- `accent` (стр. 174) — локальный
- `danger` (стр. 175) — локальный
- `inputCls` (стр. 176) — локальный
- `selectCls` (стр. 177) — локальный
- `loadSummaries` (стр. 212) — локальный
- `loadOverview` (стр. 224) — локальный
- `timer` (стр. 239) — локальный
- `selectedClient` (стр. 243) — локальный
- `workerOptions` (стр. 248) — локальный
- `eligibleClients` (стр. 250) — локальный
- `monthOptions` (стр. 252) — локальный
- `months` (стр. 253) — локальный
- `filteredTxns` (стр. 258) — локальный
- `openClient` (стр. 267) — локальный
- `runAndRefresh` (стр. 274) — локальный
- `handleActivate` (стр. 286) — локальный
- `handleTopup` (стр. 312) — локальный
- `handleAdjust` (стр. 322) — локальный
- `handleRecordWash` (стр. 331) — локальный
- `selectedWorker` (стр. 341) — локальный
- `handleSettle` (стр. 365) — локальный
- `handleExportOne` (стр. 370) — локальный
- `fileName` (стр. 375) — локальный
- `delivery` (стр. 377) — локальный
- `msg` (стр. 380) — локальный
- `delivery` (стр. 385) — локальный
- `handleExportAll` (стр. 393) — локальный
- `fileName` (стр. 397) — локальный
- `delivery` (стр. 399) — локальный
- `msg` (стр. 402) — локальный
- `delivery` (стр. 407) — локальный
- `openActivateFor` (стр. 415) — локальный
- `openWashFor` (стр. 428) — локальный
- `openTopupFor` (стр. 439) — локальный
- `val` (стр. 1116) — локальный

### training/frontend/src/app/components/owner/OwnerApp.tsx (12643 строк)

- `EXPENSE_CATEGORIES` (стр. 239) — локальный
- `STOCK_UNITS` (стр. 240) — локальный
- `SERVICE_TYPE_OPTIONS` (стр. 241) — локальный
- `ownerBookingStatusRequiresScheduledSlot` (стр. 252) — локальный
- `employeeRoleLabel` (стр. 255) — локальный
- `ownerServiceResourceGroup` (стр. 261) — локальный
- `ownerDefaultBoxForService` (стр. 265) — локальный
- `rg` (стр. 266) — локальный
- `match` (стр. 267) — локальный
- `ownerBookingBoxes` (стр. 271) — локальный
- `ownerLocationLabel` (стр. 279) — локальный
- `parseOwnerBookingMinutes` (стр. 283) — локальный
- `match` (стр. 284) — локальный
- `hours` (стр. 286) — локальный
- `minutes` (стр. 287) — локальный
- `OWNER_CALENDAR_WEEKDAYS` (стр. 292) — локальный
- `OWNER_CALENDAR_MONTHS` (стр. 293) — локальный
- `OWNER_CALENDAR_DEFAULT_OPEN` (стр. 297) — локальный
- `OWNER_CALENDAR_DEFAULT_CLOSE` (стр. 298) — локальный
- `ownerScheduleTimeToMinutes` (стр. 300) — локальный
- `ownerMonthTitle` (стр. 304) — локальный
- `ownerBuildMonthCells` (стр. 308) — локальный
- `year` (стр. 309) — локальный
- `month` (стр. 310) — локальный
- `first` (стр. 311) — локальный
- `offset` (стр. 312) — локальный
- `daysInMonth` (стр. 313) — локальный
- `date` (стр. 319) — локальный
- `ownerCalendarDayHours` (стр. 328) — локальный
- `parsedDate` (стр. 329) — локальный
- `daySchedule` (стр. 333) — локальный
- `open` (стр. 337) — локальный
- `close` (стр. 338) — локальный
- `OWNER_CALENDAR_LOAD_COLORS` (стр. 342) — локальный
- `ownerCalendarLoadTone` (стр. 348) — локальный
- `ratio` (стр. 350) — локальный
- `ownerGroupBookingsByHour` (стр. 360) — локальный
- `timed` (стр. 365) — локальный
- `hourLabel` (стр. 368) — локальный
- `slotEnd` (стр. 369) — локальный
- `slotBookings` (стр. 370) — локальный
- `start` (стр. 372) — локальный
- `ownerOpenBookingDetail` (стр. 384) — локальный
- `ownerBookingBlocksBox` (стр. 393) — локальный
- `nextStart` (стр. 396) — локальный
- `existingStart` (стр. 397) — локальный
- `nextEnd` (стр. 399) — локальный
- `existingEnd` (стр. 400) — локальный
- `ownerPickDefaultBookingBox` (стр. 404) — локальный
- `resourceGroup` (стр. 413) — локальный
- `preferred` (стр. 414) — локальный
- `fallback` (стр. 415) — локальный
- `candidates` (стр. 416) — локальный
- `serviceResourceGroupForCategory` (стр. 421) — локальный
- `numberInputValue` (стр. 425) — локальный
- `ORDER_STEPS` (стр. 439) — локальный
- `serviceMoneySummary` (стр. 446) — локальный
- `piggyTargetLabel` (стр. 447) — локальный
- `master` (стр. 451) — локальный
- `piggy` (стр. 456) — локальный
- `owners` (стр. 465) — локальный
- `previewServiceSplit` (стр. 473) — локальный
- `materials` (стр. 478) — локальный
- `net` (стр. 479) — локальный
- `order` (стр. 480) — локальный
- `pipeline` (стр. 481) — локальный
- `piggyType` (стр. 482) — локальный
- `computeMaster` (стр. 489) — локальный
- `computePiggy` (стр. 498) — локальный
- `m` (стр. 506) — локальный
- `p` (стр. 508) — локальный
- `afterMasterPiggy` (стр. 512) — локальный
- `m` (стр. 531) — локальный
- `p` (стр. 535) — локальный
- `isLast` (стр. 539) — локальный
- `claimed` (стр. 540) — локальный
- `ownerPaymentLabel` (стр. 559) — локальный
- `normalizeOwnerPhoneSearchValue` (стр. 566) — локальный
- `numberFromInput` (стр. 572) — локальный
- `toISODate` (стр. 576) — локальный
- `parsed` (стр. 577) — локальный
- `y` (стр. 579) — локальный
- `m` (стр. 580) — локальный
- `d` (стр. 581) — локальный
- `TIME_SLOTS` (стр. 585) — локальный
- `h` (стр. 586) — локальный
- `m` (стр. 587) — локальный
- `OwnerApp` (стр. 594)
- `isAccountant` (стр. 672) — локальный
- `modalMaxHeight` (стр. 673) — локальный
- `financeRoleTitle` (стр. 674) — локальный
- `financeNotificationRole` (стр. 675) — локальный
- `__nowRpt` (стр. 748) — локальный
- `__dowRpt` (стр. 749) — локальный
- `__monRpt` (стр. 750) — локальный
- `__sunRpt` (стр. 751) — локальный
- `parentCategories` (стр. 772) — локальный
- `today` (стр. 940) — локальный
- `adminShiftPhotoUrlsRef` (стр. 968) — локальный
- `clearOwnerResetFlow` (стр. 1061) — локальный
- `nextBoxes` (стр. 1084) — локальный
- `params` (стр. 1122) — локальный
- `params` (стр. 1137) — локальный
- `handlePayOwnerSalary` (стр. 1148) — локальный
- `amount` (стр. 1149) — локальный
- `res` (стр. 1153) — локальный
- `updated` (стр. 1162) — локальный
- `loadPiggyBank` (стр. 1170) — локальный
- `params` (стр. 1174) — локальный
- `qs` (стр. 1177) — локальный
- `data` (стр. 1179) — локальный
- `loadWallet` (стр. 1187) — локальный
- `params` (стр. 1191) — локальный
- `qs` (стр. 1194) — локальный
- `data` (стр. 1196) — локальный
- `handlePiggyWithdraw` (стр. 1202) — локальный
- `f` (стр. 1203) — локальный
- `openPiggyAdjust` (стр. 1225) — локальный
- `current` (стр. 1226) — локальный
- `handlePiggyAdjust` (стр. 1235) — локальный
- `newBalance` (стр. 1236) — локальный
- `delta` (стр. 1238) — локальный
- `syncCountdown` (стр. 1311) — локальный
- `diffMs` (стр. 1312) — локальный
- `intervalId` (стр. 1317) — локальный
- `handler` (стр. 1349) — локальный
- `detail` (стр. 1350) — локальный
- `handleOpenShiftForMasters` (стр. 1359) — локальный
- `saved` (стр. 1368) — локальный
- `ownerNotifications` (стр. 1384) — локальный
- `unreadCount` (стр. 1385) — локальный
- `completedBookings` (стр. 1386) — локальный
- `todayBookings` (стр. 1387) — локальный
- `activeMasters` (стр. 1389) — локальный
- `masterCameOutTodayAt` (стр. 1394) — локальный
- `times` (стр. 1395) — локальный
- `mastersCameOutToday` (стр. 1404) — локальный
- `latestShiftChecklists` (стр. 1405) — локальный
- `latestAdminShiftInspections` (стр. 1406) — локальный
- `latestAdminShiftInspectionKey` (стр. 1407) — локальный
- `activeIds` (стр. 1423) — локальный
- `currentPhotoUrls` (стр. 1436) — локальный
- `missing` (стр. 1437) — локальный
- `next` (стр. 1449) — локальный
- `vv` (стр. 1471) — локальный
- `handler` (стр. 1473) — локальный
- `el` (стр. 1474) — локальный
- `bookingFormBoxes` (стр. 1486) — локальный
- `bookingFormLocationLabel` (стр. 1487) — локальный
- `editBookingLocationLabel` (стр. 1488) — локальный
- `todayRevenue` (стр. 1489) — локальный
- `now` (стр. 1492) — локальный
- `dayOfWeek` (стр. 1493) — локальный
- `diffToSaturday` (стр. 1494) — локальный
- `weekSaturday` (стр. 1495) — локальный
- `weekFriday` (стр. 1498) — локальный
- `isDateInWeek` (стр. 1501) — локальный
- `d` (стр. 1502) — локальный
- `weeklyCompletedBookings` (стр. 1505) — локальный
- `weeklyBookings` (стр. 1506) — локальный
- `weeklyExpenses` (стр. 1507) — локальный
- `weeklyIncomes` (стр. 1508) — локальный
- `totalRevenue` (стр. 1509) — локальный
- `totalExpenses` (стр. 1510) — локальный
- `totalIncomes` (стр. 1511) — локальный
- `profit` (стр. 1512) — локальный
- `averageCheck` (стр. 1513) — локальный
- `activeBookings` (стр. 1514) — локальный
- `pipelineCounts` (стр. 1515) — локальный
- `statusListItems` (стр. 1522) — локальный
- `totalStockValue` (стр. 1527) — локальный
- `washRevenue` (стр. 1530) — локальный
- `detailingRevenue` (стр. 1533) — локальный
- `washExpenses` (стр. 1536) — локальный
- `detailingExpenses` (стр. 1539) — локальный
- `washIncomes` (стр. 1542) — локальный
- `detailingIncomes` (стр. 1545) — локальный
- `resourceGroupLabel` (стр. 1549) — локальный
- `payrollRows` (стр. 1554) — локальный
- `workerPenalties` (стр. 1555) — локальный
- `complaintState` (стр. 1556) — локальный
- `payrollTotal` (стр. 1564) — локальный
- `formatComplaintDate` (стр. 1565) — локальный
- `resetPreviewRows` (стр. 1566) — локальный
- `resetExecuteLocked` (стр. 1580) — локальный
- `glass` (стр. 1582) — локальный
- `bg` (стр. 1583) — локальный
- `text` (стр. 1584) — локальный
- `sub` (стр. 1585) — локальный
- `primary` (стр. 1586) — локальный
- `accent` (стр. 1587) — локальный
- `surface` (стр. 1588) — локальный
- `inputCls` (стр. 1589) — локальный
- `selectCls` (стр. 1590) — локальный
- `tooltipStyle` (стр. 1591) — локальный
- `createDraftId` (стр. 1592) — локальный
- `handleAddBoxDraft` (стр. 1594) — локальный
- `handleRemoveBoxDraft` (стр. 1608) — локальный
- `handleAddServiceDraft` (стр. 1612) — локальный
- `handleRemoveServiceDraft` (стр. 1641) — локальный
- `handleHireWorker` (стр. 1645) — локальный
- `name` (стр. 1646) — локальный
- `login` (стр. 1647) — локальный
- `password` (стр. 1648) — локальный
- `employeeLabel` (стр. 1649) — локальный
- `handleSaveSettings` (стр. 1692) — локальный
- `wantsPasswordChange` (стр. 1694) — локальный
- `handleServiceSettingsDone` (стр. 1744) — локальный
- `handleGoogleConnect` (стр. 1759) — локальный
- `status` (стр. 1763) — локальный
- `message` (стр. 1776) — локальный
- `handleGoogleSaveKeys` (стр. 1783) — локальный
- `message` (стр. 1795) — локальный
- `handleGoogleCopyUri` (стр. 1802) — локальный
- `openExternal` (стр. 1813) — локальный
- `webApp` (стр. 1816) — локальный
- `handleGoogleLoadJson` (стр. 1824) — локальный
- `reader` (стр. 1826) — локальный
- `parsed` (стр. 1829) — локальный
- `source` (стр. 1831) — локальный
- `clientId` (стр. 1832) — локальный
- `clientSecret` (стр. 1833) — локальный
- `handleGoogleDisconnect` (стр. 1854) — локальный
- `handleGoogleEditKeys` (стр. 1866) — локальный
- `status` (стр. 1872) — локальный
- `handleGoogleSyncNow` (стр. 1883) — локальный
- `result` (стр. 1888) — локальный
- `historyPeriodDates` (стр. 1900) — локальный
- `today` (стр. 1901) — локальный
- `from` (стр. 1904) — локальный
- `offset` (стр. 1905) — локальный
- `from` (стр. 1910) — локальный
- `fetchBookingsHistory` (стр. 1917) — локальный
- `params` (стр. 1920) — локальный
- `items` (стр. 1926) — локальный
- `totals` (стр. 1929) — локальный
- `archivePeriodDates` (стр. 1949) — локальный
- `today` (стр. 1950) — локальный
- `from` (стр. 1953) — локальный
- `offset` (стр. 1954) — локальный
- `from` (стр. 1959) — локальный
- `getWeeksOfMonth` (стр. 1972) — локальный
- `daysInMonth` (стр. 1974) — локальный
- `seen` (стр. 1975) — локальный
- `day` (стр. 1977) — локальный
- `offset` (стр. 1978) — локальный
- `start` (стр. 1979) — локальный
- `key` (стр. 1980) — локальный
- `end` (стр. 1983) — локальный
- `fetchArchive` (стр. 1990) — локальный
- `params` (стр. 1993) — локальный
- `data` (стр. 1997) — локальный
- `archiveHighlightId` (стр. 2014) — локальный
- `id` (стр. 2025) — локальный
- `timer` (стр. 2026) — локальный
- `currentNavRange` (стр. 2033) — локальный
- `source` (стр. 2034) — локальный
- `gotoWorkerSalary` (стр. 2038) — локальный
- `gotoOwnerSalary` (стр. 2052) — локальный
- `gotoPiggyBank` (стр. 2064) — локальный
- `gotoWalletItem` (стр. 2073) — локальный
- `gotoHistory` (стр. 2082) — локальный
- `gotoPayroll` (стр. 2091) — локальный
- `gotoWallet` (стр. 2101) — локальный
- `gotoClient` (стр. 2110) — локальный
- `loadSplitDetail` (стр. 2122) — локальный
- `detail` (стр. 2125) — локальный
- `openHistoryBooking` (стр. 2142) — локальный
- `closeHistoryBooking` (стр. 2148) — локальный
- `handleSaveMoneySplit` (стр. 2154) — локальный
- `updated` (стр. 2158) — локальный
- `handleResetMoneySplit` (стр. 2188) — локальный
- `updated` (стр. 2192) — локальный
- `handleStartOwnerReset` (стр. 2212) — локальный
- `response` (стр. 2222) — локальный
- `handleApproveOwnerReset` (стр. 2241) — локальный
- `response` (стр. 2259) — локальный
- `handleExecuteOwnerReset` (стр. 2274) — локальный
- `response` (стр. 2283) — локальный
- `handleAddExpense` (стр. 2294) — локальный
- `dateValid` (стр. 2296) — локальный
- `title` (стр. 2298) — локальный
- `amount` (стр. 2299) — локальный
- `openEditExpense` (стр. 2312) — локальный
- `handleSaveExpense` (стр. 2326) — локальный
- `title` (стр. 2328) — локальный
- `amount` (стр. 2330) — локальный
- `msg` (стр. 2355) — локальный
- `openEditIncome` (стр. 2376) — локальный
- `handleSaveIncome` (стр. 2389) — локальный
- `source` (стр. 2391) — локальный
- `amount` (стр. 2393) — локальный
- `msg` (стр. 2417) — локальный
- `handleAddStock` (стр. 2437) — локальный
- `parentCats` (стр. 2439) — локальный
- `qty` (стр. 2440) — локальный
- `rawPrice` (стр. 2441) — локальный
- `unitPrice` (стр. 2442) — локальный
- `handleWriteOff` (стр. 2450) — локальный
- `item` (стр. 2452) — локальный
- `handleExport` (стр. 2462) — локальный
- `labels` (стр. 2463) — локальный
- `fileName` (стр. 2470) — локальный
- `delivery` (стр. 2474) — локальный
- `deliveryMessage` (стр. 2479) — локальный
- `message` (стр. 2490) — локальный
- `openExportModal` (стр. 2498) — локальный
- `handleExportWithParams` (стр. 2508) — локальный
- `kind` (стр. 2510) — локальный
- `now` (стр. 2518) — локальный
- `weekAgo` (стр. 2523) — локальный
- `handleSummaryReport` (стр. 2532) — локальный
- `key` (стр. 2533) — локальный
- `message` (стр. 2536) — локальный
- `message` (стр. 2540) — локальный
- `handleDeleteSettingsClient` (стр. 2548) — локальный
- `confirmed` (стр. 2549) — локальный
- `handleSaveClientCard` (стр. 2562) — локальный
- `draft` (стр. 2563) — локальный
- `draftHasCar` (стр. 2567) — локальный
- `draftHasPlate` (стр. 2568) — локальный
- `draftHasPlateType` (стр. 2569) — локальный
- `draftPlateType` (стр. 2570) — локальный
- `draftPlate` (стр. 2571) — локальный
- `mainIdx` (стр. 2575) — локальный
- `next` (стр. 2604) — локальный
- `handleSavePayrollSettings` (стр. 2622) — локальный
- `loadPayrollData` (стр. 2634) — локальный
- `params` (стр. 2640) — локальный
- `refreshSalaryDetail` (стр. 2652) — локальный
- `params` (стр. 2661) — локальный
- `handleSaveOverrideEarned` (стр. 2672) — локальный
- `value` (стр. 2674) — локальный
- `num` (стр. 2676) — локальный
- `handleCancelOverrideEarned` (стр. 2691) — локальный
- `handleOpenServiceQuickEdit` (стр. 2696) — локальный
- `handleSaveServiceQuickEdit` (стр. 2700) — локальный
- `draft` (стр. 2702) — локальный
- `next` (стр. 2703) — локальный
- `handleAddBonus` (стр. 2727) — локальный
- `amount` (стр. 2729) — локальный
- `handleAddFine` (стр. 2755) — локальный
- `amount` (стр. 2757) — локальный
- `handleAddWriteOff` (стр. 2783) — локальный
- `amount` (стр. 2785) — локальный
- `handleUpdateEntry` (стр. 2811) — локальный
- `amount` (стр. 2813) — локальный
- `handleDispatchReminders` (стр. 2836) — локальный
- `response` (стр. 2839) — локальный
- `handleInactiveClientsReminder` (стр. 2852) — локальный
- `message` (стр. 2855) — локальный
- `handleAddPenalty` (стр. 2866) — локальный
- `workerName` (стр. 2873) — локальный
- `handleRevokePenalty` (стр. 2879) — локальный
- `handleRevokeAllPenalties` (стр. 2885) — локальный
- `confirmed` (стр. 2886) — локальный
- `handleFireWorker` (стр. 2893) — локальный
- `employee` (стр. 2894) — локальный
- `employeeTitle` (стр. 2895) — локальный
- `confirmed` (стр. 2896) — локальный
- `handleResetPassword` (стр. 2912) — локальный
- `resetBookingForm` (стр. 2938) — локальный
- `firstSvc` (стр. 2941) — локальный
- `openBookingForClient` (стр. 2960) — локальный
- `historyDate` (стр. 2961) — локальный
- `firstServiceId` (стр. 2963) — локальный
- `firstSvc` (стр. 2964) — локальный
- `availableBoxes` (стр. 2965) — локальный
- `defaultBox` (стр. 2966) — локальный
- `clientVehicles` (стр. 2967) — локальный
- `mainVehicle` (стр. 2970) — локальный
- `ownerClientVehicles` (стр. 2993) — локальный
- `client` (стр. 2994) — локальный
- `source` (стр. 2996) — локальный
- `ownerClientMainVehicle` (стр. 2999) — локальный
- `vehicles` (стр. 3000) — локальный
- `ownerNewBookingClientVehicles` (стр. 3003) — локальный
- `bookingFormClientVehicles` (стр. 3004) — локальный
- `handleCreateClient` (стр. 3006) — локальный
- `nameError` (стр. 3008) — локальный
- `phoneError` (стр. 3012) — локальный
- `carError` (стр. 3016) — локальный
- `plateError` (стр. 3020) — локальный
- `created` (стр. 3028) — локальный
- `handleCreateBooking` (стр. 3052) — локальный
- `svc` (стр. 3053) — локальный
- `clientName` (стр. 3054) — локальный
- `clientPhone` (стр. 3055) — локальный
- `normalizedCar` (стр. 3056) — локальный
- `normalizedPlate` (стр. 3057) — локальный
- `requiresScheduledSlot` (стр. 3063) — локальный
- `selectedWorkers` (стр. 3080) — локальный
- `worker` (стр. 3082) — локальный
- `booking` (стр. 3088) — локальный
- `ownerNewBookingMasterWorkers` (стр. 3126) — локальный
- `ownerNewBookingSelectableDates` (стр. 3127) — локальный
- `ownerNewBookingLocationLabel` (стр. 3133) — локальный
- `totalOwnerNewBookingPercent` (стр. 3134) — локальный
- `resetOwnerNewBookingDraft` (стр. 3136) — локальный
- `closeOwnerNewBookingModal` (стр. 3168) — локальный
- `validateOwnerNewBookingForm` (стр. 3173) — локальный
- `nameError` (стр. 3176) — локальный
- `phoneError` (стр. 3180) — локальный
- `carError` (стр. 3184) — локальный
- `plateError` (стр. 3188) — локальный
- `hasDate` (стр. 3191) — локальный
- `hasTime` (стр. 3192) — локальный
- `requiresScheduledSlot` (стр. 3193) — локальный
- `handleSaveOwnerNewBooking` (стр. 3206) — локальный
- `svc` (стр. 3210) — локальный
- `normalizedClientName` (стр. 3211) — локальный
- `normalizedCar` (стр. 3212) — локальный
- `normalizedPlate` (стр. 3213) — локальный
- `hasDateTime` (стр. 3214) — локальный
- `parsedDate` (стр. 3215) — локальный
- `clientLabel` (стр. 3220) — локальный
- `carLabel` (стр. 3221) — локальный
- `createdWorkers` (стр. 3222) — локальный
- `worker` (стр. 3223) — локальный
- `normalizedDate` (стр. 3226) — локальный
- `requestScheduleLabel` (стр. 3259) — локальный
- `validateOwnerEditSlot` (стр. 3277) — локальный
- `parsedDate` (стр. 3283) — локальный
- `scheduleDay` (стр. 3288) — локальный
- `slotStart` (стр. 3292) — локальный
- `openMinutes` (стр. 3298) — локальный
- `closeMinutes` (стр. 3299) — локальный
- `slotEnd` (стр. 3300) — локальный
- `openOwnerFullEditMode` (стр. 3310) — локальный
- `handleSaveOwnerBookingEdit` (стр. 3333) — локальный
- `editServiceId` (стр. 3340) — локальный
- `svc` (стр. 3341) — локальный
- `isDetailing` (стр. 3342) — локальный
- `requiresScheduledSlot` (стр. 3343) — локальный
- `slotChanged` (стр. 3344) — локальный
- `statusNeedsSlot` (стр. 3347) — локальный
- `slotErrors` (стр. 3349) — локальный
- `statusNeedsSlot` (стр. 3376) — локальный
- `price` (стр. 3384) — локальный
- `worker` (стр. 3393) — локальный
- `slotChanged` (стр. 3402) — локальный
- `statusNeedsSlot` (стр. 3403) — локальный
- `slotErrors` (стр. 3405) — локальный
- `handleDeleteOwnerBooking` (стр. 3429) — локальный
- `name` (стр. 3431) — локальный
- `handleOpenOwnerAddService` (стр. 3438) — локальный
- `handleAddOwnerService` (стр. 3446) — локальный
- `svc` (стр. 3451) — локальный
- `workersList` (стр. 3452) — локальный
- `worker` (стр. 3453) — локальный
- `updatedBooking` (стр. 3456) — локальный
- `handleOpenOwnerEditAsvc` (стр. 3475) — локальный
- `handleSaveOwnerEditAsvc` (стр. 3483) — локальный
- `workersList` (стр. 3488) — локальный
- `worker` (стр. 3489) — локальный
- `updatedBooking` (стр. 3492) — локальный
- `kpiCards` (стр. 3509) — локальный
- `byService` (стр. 3561) — локальный
- `revenueWeek` (стр. 3568) — локальный
- `formatted` (стр. 3569) — локальный
- `statusData` (стр. 3577) — локальный
- `topServiceName` (стр. 3585) — локальный
- `ownerCalendarRelevantBookings` (стр. 3586) — локальный
- `ownerCalendarBookingsByDate` (стр. 3587) — локальный
- `dateLabel` (стр. 3588) — локальный
- `ownerCalendarMonthCells` (стр. 3595) — локальный
- `ownerCalendarMonthLabel` (стр. 3596) — локальный
- `ownerCalendarMonthLoads` (стр. 3597) — локальный
- `ownerCalendarMonthMaxLoad` (стр. 3600) — локальный
- `calendarBookings` (стр. 3601) — локальный
- `ownerCalendarSelectedDayHours` (стр. 3604) — локальный
- `ownerCalendarHourSlots` (стр. 3605) — локальный
- `ownerCalendarUntimedBookings` (стр. 3610) — локальный
- `ownerCalendarSelectedDayTitle` (стр. 3611) — локальный
- `ownerCalendarLoadColors` (стр. 3616) — локальный
- `boxLoadData` (стр. 3617) — локальный
- `weeklyBoxBookings` (стр. 3620) — локальный
- `workerEfficiencyData` (стр. 3627) — локальный
- `workerBookings` (стр. 3630) — локальный
- `workerRevenue` (стр. 3631) — локальный
- `clientInsights` (стр. 3641) — локальный
- `clientBookings` (стр. 3642) — локальный
- `clientCompleted` (стр. 3643) — локальный
- `favoriteServiceEntry` (стр. 3644) — локальный
- `filteredClientInsights` (стр. 3659) — локальный
- `query` (стр. 3660) — локальный
- `filteredSettingsClients` (стр. 3667) — локальный
- `normalized` (стр. 3670) — локальный
- `normalized` (стр. 3674) — локальный
- `plates` (стр. 3676) — локальный
- `query` (стр. 3684) — локальный
- `selectedSettingsClient` (стр. 3687) — локальный
- `selectedSettingsClientCardDraft` (стр. 3688) — локальный
- `selectedSettingsClientBookings` (стр. 3689) — локальный
- `leftDate` (стр. 3693) — локальный
- `rightDate` (стр. 3694) — локальный
- `selectedSettingsClientFilteredBookings` (стр. 3699) — локальный
- `svc` (стр. 3701) — локальный
- `selectedSettingsClientVehicles` (стр. 3705) — локальный
- `selectedSettingsClientSpent` (стр. 3710) — локальный
- `selectedSettingsClientCompletedCount` (стр. 3713) — локальный
- `selectedSettingsClientUpcoming` (стр. 3714) — локальный
- `selectedSettingsClientLastVisit` (стр. 3715) — локальный
- `ownerStatusLabel` (стр. 3717) — локальный
- `ownerStatusBadge` (стр. 3728) — локальный
- `ownerStatusColor` (стр. 3739) — локальный
- `piggyBankLabel` (стр. 3750) — локальный
- `SwitchToggle` (стр. 3757) — локальный
- `SettingRow` (стр. 3766) — локальный
- `nextRole` (стр. 3788) — локальный
- `today` (стр. 3841) — локальный
- `dayBookings` (стр. 3861) — локальный
- `loadTone` (стр. 3862) — локальный
- `loadWidth` (стр. 3863) — локальный
- `isToday` (стр. 3866) — локальный
- `today` (стр. 3941) — локальный
- `_fixed` (стр. 4127) — локальный
- `payrollDraft` (стр. 4425) — локальный
- `rawId` (стр. 4591) — локальный
- `ownerDisplayName` (стр. 4592) — локальный
- `amount` (стр. 4893) — локальный
- `balance` (стр. 4895) — локальный
- `ok` (стр. 4897) — локальный
- `periodLabel` (стр. 4904) — локальный
- `isEditing` (стр. 4941) — локальный
- `canEdit` (стр. 4950) — локальный
- `children` (стр. 5015) — локальный
- `parentItems` (стр. 5016) — локальный
- `itemCat` (стр. 5018) — локальный
- `tabBalance` (стр. 5468) — локальный
- `tabLabel` (стр. 5471) — локальный
- `rem` (стр. 5513) — локальный
- `filteredTxs` (стр. 5685) — локальный
- `isDeposit` (стр. 5695) — локальный
- `txLabel` (стр. 5696) — локальный
- `booking` (стр. 5700) — локальный
- `handleClick` (стр. 5701) — локальный
- `Wrapper` (стр. 5710) — локальный
- `txRunningBalance` (стр. 5711) — локальный
- `isDateInReportRange` (стр. 5806) — локальный
- `d` (стр. 5807) — локальный
- `from` (стр. 5809) — локальный
- `to` (стр. 5810) — локальный
- `reportCompletedBookings` (стр. 5815) — локальный
- `reportFilteredExpenses` (стр. 5816) — локальный
- `reportFilteredIncomes` (стр. 5817) — локальный
- `reportTotalRevenue` (стр. 5818) — локальный
- `reportTotalExpenses` (стр. 5819) — локальный
- `reportTotalIncomes` (стр. 5820) — локальный
- `reportProfit` (стр. 5821) — локальный
- `reportAverageCheck` (стр. 5822) — локальный
- `reportByService` (стр. 5823) — локальный
- `reportTopServiceName` (стр. 5828) — локальный
- `reportBoxLoadData` (стр. 5829) — локальный
- `boxBookings` (стр. 5830) — локальный
- `reportWorkerEfficiencyData` (стр. 5837) — локальный
- `workerBookings` (стр. 5838) — локальный
- `workerRevenue` (стр. 5839) — локальный
- `key` (стр. 5870) — локальный
- `draft` (стр. 6027) — локальный
- `checked` (стр. 6191) — локальный
- `cameOutAt` (стр. 6252) — локальный
- `masterBookings` (стр. 6253) — локальный
- `masterTotal` (стр. 6256) — локальный
- `grouped` (стр. 6473) — локальный
- `how` (стр. 6590) — локальный
- `asvcPiggyTotal` (стр. 6615) — локальный
- `mainPiggyDeposit` (стр. 6616) — локальный
- `piggyHow` (стр. 6617) — локальный
- `asvcMasterPayTotal` (стр. 6654) — локальный
- `asvcPiggyTotal` (стр. 6655) — локальный
- `totalDistributed` (стр. 6656) — локальный
- `expectedTotal` (стр. 6657) — локальный
- `diff` (стр. 6658) — локальный
- `ok` (стр. 6659) — локальный
- `undistributed` (стр. 6660) — локальный
- `auto` (стр. 6705) — локальный
- `hasOverride` (стр. 6706) — локальный
- `raw` (стр. 6725) — локальный
- `value` (стр. 6726) — локальный
- `paid` (стр. 6760) — локальный
- `auto` (стр. 6761) — локальный
- `positive` (стр. 6791) — локальный
- `label` (стр. 6792) — локальный
- `currentYear` (стр. 6895) — локальный
- `isDeposit` (стр. 7110) — локальный
- `txLabel` (стр. 7111) — локальный
- `clientBookings` (стр. 7339) — локальный
- `spent` (стр. 7340) — локальный
- `lastBooking` (стр. 7341) — локальный
- `leftDate` (стр. 7342) — локальный
- `rightDate` (стр. 7343) — локальный
- `clientDisplayName` (стр. 7347) — локальный
- `clientPhone` (стр. 7348) — локальный
- `pt` (стр. 7468) — локальный
- `pt` (стр. 7489) — локальный
- `isMain` (стр. 7709) — локальный
- `client` (стр. 7725) — локальный
- `current` (стр. 7727) — локальный
- `selected` (стр. 7737) — локальный
- `client` (стр. 7771) — локальный
- `current` (стр. 7773) — локальный
- `client` (стр. 7814) — локальный
- `current` (стр. 7816) — локальный
- `q` (стр. 8027) — локальный
- `summary` (стр. 8031) — локальный
- `cardMaterialsCost` (стр. 8032) — локальный
- `stockItem` (стр. 8033) — локальный
- `summaryLines` (стр. 8036) — локальный
- `file` (стр. 8350) — локальный
- `isActive` (стр. 8999) — локальный
- `isActive` (стр. 9011) — локальный
- `val` (стр. 9081) — локальный
- `val` (стр. 9086) — локальный
- `val` (стр. 9175) — локальный
- `val` (стр. 9215) — локальный
- `val` (стр. 9258) — локальный
- `profit` (стр. 9343) — локальный
- `val` (стр. 9553) — локальный
- `parentCats` (стр. 9617) — локальный
- `childCats` (стр. 9618) — локальный
- `parentId` (стр. 9626) — локальный
- `children` (стр. 9627) — локальный
- `selectedParentId` (стр. 9637) — локальный
- `children` (стр. 9640) — локальный
- `cat` (стр. 9646) — локальный
- `name` (стр. 9682) — локальный
- `name` (стр. 9698) — локальный
- `name` (стр. 9710) — локальный
- `name` (стр. 9721) — локальный
- `ownerName` (стр. 9762) — локальный
- `nextValue` (стр. 9834) — локальный
- `nextValue` (стр. 9847) — локальный
- `isActive` (стр. 9922) — локальный
- `svc` (стр. 9967) — локальный
- `prevSvc` (стр. 9969) — локальный
- `wasDefaultPrice` (стр. 9970) — локальный
- `val` (стр. 9993) — локальный
- `checked` (стр. 10038) — локальный
- `_svc` (стр. 10052) — локальный
- `_isFixed` (стр. 10053) — локальный
- `assigned` (стр. 10063) — локальный
- `q` (стр. 10158) — локальный
- `matches` (стр. 10159) — локальный
- `q` (стр. 10166) — локальный
- `matches` (стр. 10167) — локальный
- `mainVehicle` (стр. 10170) — локальный
- `clientVehicles` (стр. 10178) — локальный
- `additionalTotal` (стр. 10229) — локальный
- `legacyServicesTotal` (стр. 10230) — локальный
- `baseServicePrice` (стр. 10231) — локальный
- `_fixed` (стр. 10257) — локальный
- `earned` (стр. 10279) — локальный
- `earned` (стр. 10303) — локальный
- `_isFixed` (стр. 10410) — локальный
- `assigned` (стр. 10416) — локальный
- `val` (стр. 10479) — локальный
- `svc` (стр. 10525) — локальный
- `prevSvc` (стр. 10527) — локальный
- `wasDefaultPrice` (стр. 10528) — локальный
- `val` (стр. 10554) — локальный
- `svc` (стр. 10881) — локальный
- `prevSvc` (стр. 10883) — локальный
- `wasDefaultPrice` (стр. 10884) — локальный
- `checked` (стр. 10947) — локальный
- `assigned` (стр. 10974) — локальный
- `w` (стр. 11043) — локальный
- `pct` (стр. 11044) — локальный
- `earned` (стр. 11045) — локальный
- `_svc` (стр. 11046) — локальный
- `_fixed` (стр. 11047) — локальный
- `checked` (стр. 11138) — локальный
- `assigned` (стр. 11165) — локальный
- `nextValue` (стр. 11285) — локальный
- `nextValue` (стр. 11296) — локальный
- `isActive` (стр. 11322) — локальный
- `svc` (стр. 11351) — локальный
- `prevSvc` (стр. 11353) — локальный
- `wasDefaultPrice` (стр. 11354) — локальный
- `nextDuration` (стр. 11376) — локальный
- `nextStatus` (стр. 11394) — локальный
- `val` (стр. 11423) — локальный
- `nextDate` (стр. 11424) — локальный
- `nextTime` (стр. 11437) — локальный
- `checked` (стр. 11469) — локальный
- `_svc` (стр. 11483) — локальный
- `_isFixed` (стр. 11484) — локальный
- `assigned` (стр. 11493) — локальный
- `parsedQty` (стр. 11565) — локальный
- `safeQty` (стр. 11566) — локальный
- `raw` (стр. 11577) — локальный
- `val` (стр. 11582) — локальный
- `catIds` (стр. 11632) — локальный
- `catIds` (стр. 11654) — локальный
- `q` (стр. 11735) — локальный
- `matches` (стр. 11736) — локальный
- `q` (стр. 11743) — локальный
- `matches` (стр. 11744) — локальный
- `mainVehicle` (стр. 11747) — локальный
- `clientVehicles` (стр. 11755) — локальный
- `val` (стр. 11821) — локальный
- `val` (стр. 11896) — локальный
- `svcIndex` (стр. 11948) — локальный
- `svc` (стр. 11949) — локальный
- `patch` (стр. 11951) — локальный
- `samplePrice` (стр. 11953) — локальный
- `samplePercent` (стр. 11954) — локальный
- `effectiveOrder` (стр. 11955) — локальный
- `filtered` (стр. 11956) — локальный
- `svcMaterialsCost` (стр. 11959) — локальный
- `stockItem` (стр. 11960) — локальный
- `applyMaterials` (стр. 11963) — локальный
- `cost` (стр. 11964) — локальный
- `stockItem` (стр. 11965) — локальный
- `patchMaterialQty` (стр. 11970) — локальный
- `list` (стр. 11971) — локальный
- `removeMaterial` (стр. 11976) — локальный
- `list` (стр. 11977) — локальный
- `preview` (стр. 11981) — локальный
- `total` (стр. 11986) — локальный
- `distributed` (стр. 11987) — локальный
- `q` (стр. 12006) — локальный
- `matches` (стр. 12007) — локальный
- `active` (стр. 12017) — локальный
- `catIds` (стр. 12056) — локальный
- `catIds` (стр. 12078) — локальный
- `stockItem` (стр. 12132) — локальный
- `rowCost` (стр. 12133) — локальный
- `insufficient` (стр. 12134) — локальный
- `pipelineActive` (стр. 12249) — локальный
- `step` (стр. 12261) — локальный
- `move` (стр. 12262) — локальный
- `list` (стр. 12263) — локальный
- `to` (стр. 12264) — локальный
- `ownerHalf` (стр. 12312) — локальный
- `ownerFirst` (стр. 12313) — локальный
- `b` (стр. 12369) — локальный
- `svc` (стр. 12370) — локальный
- `paymentLabel` (стр. 12371) — локальный
- `segmentLabel` (стр. 12372) — локальный
- `svc` (стр. 12493) — локальный
- `patchDraft` (стр. 12495) — локальный

### training/frontend/src/app/components/shared/Atmosfera.tsx (7 строк)

- `RoleNavigation` (стр. 4)
- `WorkspaceHeader` (стр. 5)
- `MetricSurface` (стр. 6)
- `StatusPill` (стр. 7)

### training/frontend/src/app/components/shared/AttendanceTable.tsx (199 строк)

- `AttendanceTable` (стр. 34)
- `fetchData` (стр. 41) — локальный
- `result` (стр. 52) — локальный
- `result` (стр. 56) — локальный

### training/frontend/src/app/components/shared/EmptyState.tsx (18 строк)

- `EmptyState` (стр. 8)

### training/frontend/src/app/components/shared/ServiceSearchInput.tsx (34 строк)

- `ServiceSearchInput` (стр. 15)

### training/frontend/src/app/components/shared/ServiceSearchSelect.tsx (128 строк)

- `ServiceSearchSelect` (стр. 18)
- `containerRef` (стр. 32) — локальный
- `inputRef` (стр. 33) — локальный
- `selectedService` (стр. 35) — локальный
- `filtered` (стр. 37) — локальный
- `handleClickOutside` (стр. 42) — локальный
- `handleSelect` (стр. 51) — локальный
- `handleInputChange` (стр. 57) — локальный
- `handleInputFocus` (стр. 62) — локальный
- `CheckIcon` (стр. 122) — локальный

### training/frontend/src/app/components/shared/Skeleton.tsx (31 строк)

- `Skeleton` (стр. 6)
- `SkeletonRow` (стр. 11)
- `SkeletonRows` (стр. 25)

### training/frontend/src/app/components/shared/SourceBadge.tsx (21 строк)

- `sourceBadgeMeta` (стр. 3)
- `SourceBadge` (стр. 13)
- `badge` (стр. 14) — локальный

### training/frontend/src/app/components/shared/TrainingAssistant/assistantScript.ts (414 строк)

- `TRAINING_INTRO` (стр. 14)
- `TRAINING_SCRIPT` (стр. 30)
- `stepsForRole` (стр. 409)
- `TRAINING_ROLES` (стр. 414)

### training/frontend/src/app/components/shared/TrainingAssistant/tourTypes.ts (58 строк)

- `TOUR_SECTIONS` (стр. 38)
- `TRAINING_NAVIGATE_EVENT` (стр. 47)
- `dispatchTrainingNavigate` (стр. 56)

### training/frontend/src/app/components/shared/TrainingAssistant/TrainingAssistant.tsx (541 строк)

- `LS_KEY` (стр. 8) — локальный
- `ROBOT_SIZE` (стр. 9) — локальный
- `BUBBLE_MAX_W` (стр. 10) — локальный
- `rectOf` (стр. 17) — локальный
- `r` (стр. 18) — локальный
- `clamp` (стр. 21) — локальный
- `getStepsForRole` (стр. 24) — локальный
- `TrainingAssistant` (стр. 33)
- `timers` (стр. 49) — локальный
- `skipGreetingRef` (стр. 50) — локальный
- `primary` (стр. 52) — локальный
- `surface` (стр. 53) — локальный
- `later` (стр. 55) — локальный
- `id` (стр. 56) — локальный
- `currentRoleFromSession` (стр. 61) — локальный
- `r` (стр. 62) — локальный
- `placeAround` (стр. 71) — локальный
- `r` (стр. 72) — локальный
- `vw` (стр. 73) — локальный
- `vh` (стр. 74) — локальный
- `bw` (стр. 75) — локальный
- `bubbleAbove` (стр. 76) — локальный
- `bx` (стр. 77) — локальный
- `bubbleRect` (стр. 78) — локальный
- `rx` (стр. 81) — локальный
- `robotRect` (стр. 82) — локальный
- `placeCenter` (стр. 96) — локальный
- `vw` (стр. 97) — локальный
- `vh` (стр. 98) — локальный
- `bw` (стр. 99) — локальный
- `startRolePicker` (стр. 105) — локальный
- `startIntro` (стр. 115) — локальный
- `startTour` (стр. 145) — локальный
- `all` (стр. 146) — локальный
- `wander` (стр. 174) — локальный
- `id` (стр. 181) — локальный
- `vw` (стр. 186) — локальный
- `bw` (стр. 187) — локальный
- `wander` (стр. 191) — локальный
- `hideTimer` (стр. 200) — локальный
- `id` (стр. 204) — локальный
- `onResize` (стр. 216) — локальный
- `current` (стр. 222) — локальный
- `nav` (стр. 243) — локальный
- `app` (стр. 244) — локальный
- `tryFind` (стр. 255) — локальный
- `el` (стр. 256) — локальный
- `onRecalc` (стр. 273) — локальный
- `el` (стр. 274) — локальный
- `finishTour` (стр. 286) — локальный
- `skipAll` (стр. 291) — локальный
- `goToCorner` (стр. 295) — локальный
- `handleRobotClick` (стр. 305) — локальный
- `inIntro` (стр. 312) — локальный
- `inTour` (стр. 313) — локальный
- `inPicker` (стр. 314) — локальный
- `lastIntro` (стр. 315) — локальный
- `suggestedRole` (стр. 318) — локальный
- `progress` (стр. 320) — локальный
- `inIdleGreeting` (стр. 321) — локальный
- `bubbleBody` (стр. 323) — локальный
- `isSuggested` (стр. 376) — локальный
- `isDone` (стр. 377) — локальный
- `menuBody` (стр. 447) — локальный

### training/frontend/src/app/components/worker/WorkerApp.tsx (1871 строк)

- `workerStatusLabel` (стр. 26) — локальный
- `workerStatusBadge` (стр. 49) — локальный
- `workerPaymentLabel` (стр. 70) — локальный
- `bookingBasePrice` (стр. 76) — локальный
- `additionalTotal` (стр. 77) — локальный
- `servicesTotal` (стр. 78) — локальный
- `bookingBaseWorkerEarned` (стр. 83) — локальный
- `link` (стр. 84) — локальный
- `formatBookingInstant` (стр. 91) — локальный
- `date` (стр. 93) — локальный
- `DAY_NAMES` (стр. 106) — локальный
- `MONTH_NAMES` (стр. 107) — локальный
- `groupBookingsByDate` (стр. 109) — локальный
- `WorkerEarningsCalendar` (стр. 120) — локальный
- `now` (стр. 142) — локальный
- `calYear` (стр. 143) — локальный
- `calMonth` (стр. 144) — локальный
- `datesWithBookings` (стр. 146) — локальный
- `firstDay` (стр. 148) — локальный
- `lastDay` (стр. 149) — локальный
- `startPad` (стр. 150) — локальный
- `totalDays` (стр. 151) — локальный
- `selectedDayBookings` (стр. 157) — локальный
- `formatDateKey` (стр. 161) — локальный
- `mm` (стр. 162) — локальный
- `dd` (стр. 163) — локальный
- `dateKey` (стр. 193) — локальный
- `hasBooking` (стр. 194) — локальный
- `isSelected` (стр. 195) — локальный
- `isToday` (стр. 196) — локальный
- `WorkerApp` (стр. 244)
- `workerId` (стр. 274) — локальный
- `handler` (стр. 368) — локальный
- `detail` (стр. 369) — локальный
- `params` (стр. 388) — локальный
- `loadCalendar` (стр. 399) — локальный
- `timer` (стр. 415) — локальный
- `params` (стр. 417) — локальный
- `myNotifications` (стр. 427) — локальный
- `unreadCount` (стр. 428) — локальный
- `isMyTask` (стр. 430) — локальный
- `allTasks` (стр. 434) — локальный
- `todayTasks` (стр. 437) — локальный
- `myEarnings` (стр. 439) — локальный
- `w` (стр. 442) — локальный
- `earned` (стр. 443) — локальный
- `totalEarned` (стр. 450) — локальный
- `payrollSummary` (стр. 451) — локальный
- `earnedForDisplay` (стр. 452) — локальный
- `myPenalties` (стр. 453) — локальный
- `complaintState` (стр. 454) — локальный
- `payoutAfterPenalties` (стр. 455) — локальный
- `allMyTasks` (стр. 457) — локальный
- `completedCount` (стр. 458) — локальный
- `avgCheck` (стр. 459) — локальный
- `chemistryItems` (стр. 460) — локальный
- `formatTimer` (стр. 468) — локальный
- `glass` (стр. 470) — локальный
- `bg` (стр. 471) — локальный
- `text` (стр. 472) — локальный
- `sub` (стр. 473) — локальный
- `primary` (стр. 474) — локальный
- `accent` (стр. 475) — локальный
- `surface` (стр. 476) — локальный
- `inputCls` (стр. 477) — локальный
- `formatComplaintDate` (стр. 478) — локальный
- `handleStartTask` (стр. 480) — локальный
- `openFinishModal` (стр. 487) — локальный
- `handleFinish` (стр. 496) — локальный
- `nextNote` (стр. 502) — локальный
- `handleSaveProfile` (стр. 540) — локальный
- `handleSubmitShiftChecklist` (стр. 546) — локальный
- `saved` (стр. 549) — локальный
- `handleSavePass` (стр. 564) — локальный
- `handleGenerateTelegramCode` (стр. 591) — локальный
- `handleSaveNotifications` (стр. 595) — локальный
- `headerTitle` (стр. 601) — локальный
- `isMyService` (стр. 683) — локальный
- `isOutsource` (стр. 684) — локальный
- `myBaseLink` (стр. 732) — локальный
- `myAdditionalServices` (стр. 733) — локальный
- `baseEarned` (стр. 735) — локальный
- `additionalEarned` (стр. 736) — локальный
- `total` (стр. 737) — локальный
- `earned` (стр. 748) — локальный
- `created` (стр. 800) — локальный
- `started` (стр. 801) — локальный
- `completed` (стр. 802) — локальный
- `dayTasks` (стр. 918) — локальный
- `assignedToMe` (стр. 986) — локальный
- `shiftPay` (стр. 1131) — локальный
- `bonuses` (стр. 1132) — локальный
- `advances` (стр. 1133) — локальный
- `deductions` (стр. 1134) — локальный
- `adjustments` (стр. 1135) — локальный
- `totalAccrued` (стр. 1136) — локальный
- `totalDeducted` (стр. 1137) — локальный
- `w` (стр. 1521) — локальный
- `earned` (стр. 1522) — локальный
- `paymentLabel` (стр. 1525) — локальный
- `isActive` (стр. 1620) — локальный

### training/frontend/src/app/components/worker/WorkerCalendar.tsx (614 строк)

- `WORKER_CALENDAR_WEEKDAYS` (стр. 26) — локальный
- `WORKER_CALENDAR_MONTHS` (стр. 27) — локальный
- `WORKER_CALENDAR_DEFAULT_OPEN` (стр. 31) — локальный
- `WORKER_CALENDAR_DEFAULT_CLOSE` (стр. 32) — локальный
- `WORKER_CALENDAR_LOAD_COLORS` (стр. 34) — локальный
- `workerParseBookingMinutes` (стр. 40) — локальный
- `match` (стр. 41) — локальный
- `hours` (стр. 43) — локальный
- `minutes` (стр. 44) — локальный
- `workerScheduleTimeToMinutes` (стр. 49) — локальный
- `workerMonthTitle` (стр. 53) — локальный
- `workerBuildMonthCells` (стр. 57) — локальный
- `year` (стр. 58) — локальный
- `month` (стр. 59) — локальный
- `first` (стр. 60) — локальный
- `offset` (стр. 61) — локальный
- `daysInMonth` (стр. 62) — локальный
- `date` (стр. 68) — локальный
- `workerCalendarDayHours` (стр. 77) — локальный
- `parsedDate` (стр. 78) — локальный
- `daySchedule` (стр. 82) — локальный
- `open` (стр. 86) — локальный
- `close` (стр. 87) — локальный
- `workerCalendarLoadTone` (стр. 91) — локальный
- `ratio` (стр. 93) — локальный
- `workerGroupBookingsByHour` (стр. 103) — локальный
- `timed` (стр. 108) — локальный
- `hourLabel` (стр. 111) — локальный
- `slotEnd` (стр. 112) — локальный
- `slotBookings` (стр. 113) — локальный
- `start` (стр. 115) — локальный
- `workerCalendarStatusLabel` (стр. 127) — локальный
- `workerCalendarStatusBadge` (стр. 148) — локальный
- `WorkerCalendar` (стр. 182)
- `now` (стр. 198) — локальный
- `relevantBookings` (стр. 203) — локальный
- `bookingsByDate` (стр. 204) — локальный
- `dateLabel` (стр. 205) — локальный
- `monthCells` (стр. 213) — локальный
- `monthLabel` (стр. 214) — локальный
- `monthLoads` (стр. 215) — локальный
- `monthMaxLoad` (стр. 218) — локальный
- `dayBookings` (стр. 220) — локальный
- `dayHours` (стр. 221) — локальный
- `hourSlots` (стр. 222) — локальный
- `untimedBookings` (стр. 223) — локальный
- `dayTitle` (стр. 224) — локальный
- `activeMasters` (стр. 230) — локальный
- `timeSlots` (стр. 231) — локальный
- `workerGrid` (стр. 232) — локальный
- `isMine` (стр. 241) — локальный
- `statusLine` (стр. 243) — локальный
- `workerNames` (стр. 244) — локальный
- `today` (стр. 288) — локальный
- `dayItems` (стр. 308) — локальный
- `loadTone` (стр. 309) — локальный
- `loadWidth` (стр. 310) — локальный
- `isToday` (стр. 313) — локальный
- `today` (стр. 388) — локальный
- `workerItems` (стр. 566) — локальный

### training/frontend/src/app/constants/referralSources.ts (10 строк)

- `REFERRAL_SOURCES` (стр. 1)

### training/frontend/src/app/context/AppContext.tsx (2017 строк)

- `EMPTY_CONTENT` (стр. 907)
- `timeToMinutes` (стр. 929) — локальный
- `minutesToTime` (стр. 936) — локальный
- `hours` (стр. 937) — локальный
- `minutes` (стр. 938) — локальный
- `buildTimeSlots` (стр. 942) — локальный
- `timeRangesOverlap` (стр. 950) — локальный
- `AppContext` (стр. 954)
- `normalizeWorker` (стр. 956) — локальный
- `normalizeBootstrap` (стр. 970) — локальный
- `AppProvider` (стр. 994)
- `upcomingDates` (стр. 1018) — локальный
- `todayLabel` (стр. 1019) — локальный
- `tomorrowLabel` (стр. 1020) — локальный
- `applyBootstrap` (стр. 1022) — локальный
- `normalized` (стр. 1023) — локальный
- `refreshBootstrap` (стр. 1051) — локальный
- `bootstrap` (стр. 1052) — локальный
- `handleError` (стр. 1056) — локальный
- `message` (стр. 1057) — локальный
- `restoreSession` (стр. 1062) — локальный
- `bootstrap` (стр. 1064) — локальный
- `refreshActiveSessions` (стр. 1073) — локальный
- `applyTelegramTheme` (стр. 1077) — локальный
- `root` (стр. 1079) — локальный
- `theme` (стр. 1080) — локальный
- `cssVar` (стр. 1083) — локальный
- `tg` (стр. 1090) — локальный
- `logout` (стр. 1107) — локальный
- `loginClient` (стр. 1131) — локальный
- `bootstrap` (стр. 1135) — локальный
- `linkStaff` (стр. 1149) — локальный
- `bootstrap` (стр. 1153) — локальный
- `switchRole` (стр. 1167) — локальный
- `bootstrap` (стр. 1171) — локальный
- `updateClientProfile` (стр. 1185) — локальный
- `payload` (стр. 1186) — локальный
- `saved` (стр. 1187) — локальный
- `remindAdminAboutInactiveClients` (стр. 1191) — локальный
- `response` (стр. 1192) — локальный
- `addClient` (стр. 1196) — локальный
- `created` (стр. 1197) — локальный
- `normalized` (стр. 1198) — локальный
- `updateClientCard` (стр. 1203) — локальный
- `saved` (стр. 1204) — локальный
- `normalized` (стр. 1205) — локальный
- `deleteClient` (стр. 1209) — локальный
- `listDepositClients` (стр. 1214) — локальный
- `items` (стр. 1215) — локальный
- `getDepositOverview` (стр. 1219) — локальный
- `overview` (стр. 1220) — локальный
- `updateDepositSubscription` (стр. 1228) — локальный
- `overview` (стр. 1229) — локальный
- `depositTopUp` (стр. 1237) — локальный
- `txn` (стр. 1238) — локальный
- `depositAdjust` (стр. 1242) — локальный
- `overview` (стр. 1243) — локальный
- `depositRecordWash` (стр. 1251) — локальный
- `overview` (стр. 1252) — локальный
- `depositSettleMonth` (стр. 1260) — локальный
- `overview` (стр. 1261) — локальный
- `downloadDepositExport` (стр. 1269) — локальный
- `downloadDepositExportAll` (стр. 1273) — локальный
- `sendDepositExport` (стр. 1277) — локальный
- `sendDepositExportAll` (стр. 1281) — локальный
- `addBooking` (стр. 1285) — локальный
- `created` (стр. 1286) — локальный
- `existingClient` (стр. 1306) — локальный
- `nextClient` (стр. 1307) — локальный
- `updateBooking` (стр. 1331) — локальный
- `updated` (стр. 1332) — локальный
- `deleteBooking` (стр. 1358) — локальный
- `addBookingService` (стр. 1363) — локальный
- `updated` (стр. 1364) — локальный
- `addBookingAdditionalService` (стр. 1384) — локальный
- `updated` (стр. 1385) — локальный
- `updateBookingAdditionalService` (стр. 1405) — локальный
- `updated` (стр. 1406) — локальный
- `removeBookingAdditionalService` (стр. 1426) — локальный
- `updated` (стр. 1427) — локальный
- `addNotification` (стр. 1447) — локальный
- `created` (стр. 1448) — локальный
- `markNotificationRead` (стр. 1467) — локальный
- `markAllNotificationsRead` (стр. 1472) — локальный
- `addStockItem` (стр. 1486) — локальный
- `created` (стр. 1487) — локальный
- `updateStockItem` (стр. 1491) — локальный
- `updated` (стр. 1492) — локальный
- `writeOffStock` (стр. 1496) — локальный
- `updated` (стр. 1497) — локальный
- `getWriteOffHistory` (стр. 1501) — локальный
- `deleteStockItem` (стр. 1505) — локальный
- `addStockCategory` (стр. 1510) — локальный
- `created` (стр. 1511) — локальный
- `updateStockCategory` (стр. 1515) — локальный
- `updated` (стр. 1516) — локальный
- `deleteStockCategory` (стр. 1520) — локальный
- `addExpense` (стр. 1529) — локальный
- `created` (стр. 1530) — локальный
- `addIncome` (стр. 1534) — локальный
- `created` (стр. 1535) — локальный
- `updateExpense` (стр. 1539) — локальный
- `updated` (стр. 1540) — локальный
- `updateIncome` (стр. 1544) — локальный
- `updated` (стр. 1545) — локальный
- `addPenalty` (стр. 1549) — локальный
- `revokePenalty` (стр. 1554) — локальный
- `revokeAllPenalties` (стр. 1559) — локальный
- `createTelegramLinkCode` (стр. 1564) — локальный
- `created` (стр. 1565) — локальный
- `downloadOwnerExport` (стр. 1569) — локальный
- `fallback` (стр. 1570) — локальный
- `qs` (стр. 1573) — локальный
- `qstr` (стр. 1577) — локальный
- `sendOwnerExportToTelegram` (стр. 1583) — локальный
- `qs` (стр. 1586) — локальный
- `qstr` (стр. 1590) — локальный
- `sendOwnerSummaryReport` (стр. 1596) — локальный
- `response` (стр. 1597) — локальный
- `dispatchOwnerReminders` (стр. 1601) — локальный
- `saveServices` (стр. 1611) — локальный
- `saveBoxes` (стр. 1616) — локальный
- `saveSchedule` (стр. 1620) — локальный
- `saveAdminProfile` (стр. 1624) — локальный
- `saved` (стр. 1625) — локальный
- `saveAdminNotificationSettings` (стр. 1629) — локальный
- `saved` (стр. 1630) — локальный
- `saveWorkerProfile` (стр. 1634) — локальный
- `saved` (стр. 1635) — локальный
- `normalized` (стр. 1636) — локальный
- `saveWorkerNotificationSettings` (стр. 1643) — локальный
- `saved` (стр. 1644) — локальный
- `saveOwnerCompany` (стр. 1651) — локальный
- `saved` (стр. 1652) — локальный
- `saveOwnerNotificationSettings` (стр. 1656) — локальный
- `saved` (стр. 1657) — локальный
- `saveOwnerIntegrations` (стр. 1661) — локальный
- `saved` (стр. 1662) — локальный
- `saveOwnerSecurity` (стр. 1666) — локальный
- `saved` (стр. 1667) — локальный
- `saveWorkerSettings` (стр. 1671) — локальный
- `saved` (стр. 1672) — локальный
- `saveAdminWorkerPayroll` (стр. 1676) — локальный
- `saved` (стр. 1677) — локальный
- `normalized` (стр. 1678) — локальный
- `nextWorker` (стр. 1680) — локальный
- `saveContent` (стр. 1685) — локальный
- `saved` (стр. 1686) — локальный
- `createPayrollEntry` (стр. 1690) — локальный
- `checkConsent` (стр. 1695) — локальный
- `response` (стр. 1696) — локальный
- `submitConsent` (стр. 1700) — локальный
- `listShiftChecklists` (стр. 1704) — локальный
- `entries` (стр. 1705) — локальный
- `submitShiftChecklist` (стр. 1709) — локальный
- `entry` (стр. 1710) — локальный
- `listAdminShiftInspections` (стр. 1717) — локальный
- `entries` (стр. 1718) — локальный
- `submitAdminShiftInspection` (стр. 1726) — локальный
- `entry` (стр. 1733) — локальный
- `openShiftForMasters` (стр. 1744) — локальный
- `entry` (стр. 1745) — локальный
- `hireWorker` (стр. 1756) — локальный
- `created` (стр. 1757) — локальный
- `normalized` (стр. 1758) — локальный
- `fireWorker` (стр. 1768) — локальный
- `resetWorkerPassword` (стр. 1773) — локальный
- `changePassword` (стр. 1780) — локальный
- `requestOwnerDatabaseReset` (стр. 1787) — локальный
- `response` (стр. 1788) — локальный
- `approveOwnerDatabaseReset` (стр. 1805) — локальный
- `response` (стр. 1806) — локальный
- `executeOwnerDatabaseReset` (стр. 1822) — локальный
- `response` (стр. 1823) — локальный
- `getTimeSlotsForDate` (стр. 1831) — локальный
- `parsedDate` (стр. 1832) — локальный
- `day` (стр. 1834) — локальный
- `openMinutes` (стр. 1837) — локальный
- `closeMinutes` (стр. 1838) — локальный
- `durationMinutes` (стр. 1841) — локальный
- `scheduleSlots` (стр. 1842) — локальный
- `candidateBoxes` (стр. 1843) — локальный
- `boxNames` (стр. 1848) — локальный
- `slotStart` (стр. 1850) — локальный
- `slotEnd` (стр. 1852) — локальный
- `bookingStart` (стр. 1859) — локальный
- `getBookingAvailabilityForDate` (стр. 1866) — локальный
- `durationMinutes` (стр. 1867) — локальный
- `params` (стр. 1869) — локальный
- `response` (стр. 1879) — локальный
- `useApp` (стр. 2009)
- `ctx` (стр. 2010) — локальный
- `getWorkerNotificationSettings` (стр. 2015)

### training/frontend/src/app/hooks/useTelegramBackButton.ts (23 строк)

- `useTelegramBackButton` (стр. 4)
- `tg` (стр. 6) — локальный
- `btn` (стр. 7) — локальный

### training/frontend/src/app/hooks/useTelegramMainButton.ts (39 строк)

- `useTelegramMainButton` (стр. 4)
- `tg` (стр. 11) — локальный
- `btn` (стр. 12) — локальный

### training/frontend/src/app/mocks/trainingStubs.ts (314 строк)

- `HELP_STUB_TODAY` (стр. 23)
- `HELP_TOMORROW` (стр. 24)
- `helpWorkers` (стр. 26)
- `helpServices` (стр. 97)
- `helpBoxes` (стр. 105)
- `helpSchedule` (стр. 111)
- `helpClients` (стр. 121)
- `helpBookings` (стр. 154)
- `helpStockCategories` (стр. 257)
- `helpStockItems` (стр. 262)
- `helpExpenses` (стр. 267)
- `helpIncomes` (стр. 271)
- `helpPenalties` (стр. 275)
- `helpNotifications` (стр. 276)
- `helpSettings` (стр. 283)
- `helpContent` (стр. 295)

### training/frontend/src/app/utils/complaints.ts (44 строк)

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

### training/frontend/src/app/utils/date.ts (73 строк)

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

### training/frontend/src/app/utils/useVisualViewport.ts (46 строк)

- `useVisualViewport` (стр. 13)
- `vv` (стр. 15) — локальный
- `vv` (стр. 23) — локальный
- `handler` (стр. 26) — локальный
- `computeModalMaxHeight` (стр. 41)

### training/frontend/src/app/utils/validation.ts (162 строк)

- `NAME_PATTERN` (стр. 3) — локальный
- `REPEATED_LETTERS_PATTERN` (стр. 4) — локальный
- `VEHICLE_PATTERN` (стр. 5) — локальный
- `REPEATED_VEHICLE_PATTERN` (стр. 6) — локальный
- `PLATE_ALLOWED_LETTERS` (стр. 7) — локальный
- `PLATE_PATTERN` (стр. 36) — локальный
- `MOTORCYCLE_PLATE_PATTERN` (стр. 37) — локальный
- `normalizePersonName` (стр. 39)
- `validatePersonName` (стр. 43)
- `normalized` (стр. 44) — локальный
- `validatePhoneValue` (стр. 50)
- `digits` (стр. 51) — локальный
- `normalized` (стр. 53) — локальный
- `normalizeVehicleInput` (стр. 60)
- `validateVehicleName` (стр. 64)
- `normalized` (стр. 65) — локальный
- `lettersOnly` (стр. 66) — локальный
- `plateExpectedAtPosition` (стр. 75) — локальный
- `normalizePlateInput` (стр. 85)
- `expected` (стр. 95) — локальный
- `mapped` (стр. 97) — локальный
- `validatePlateValue` (стр. 114)
- `normalized` (стр. 116) — локальный
- `normalized` (стр. 124) — локальный
- `hasEmptyVehicles` (стр. 134) — локальный
- `isClientCardIncomplete` (стр. 139)
- `weekAgo` (стр. 149) — локальный
- `created` (стр. 150) — локальный

### training/frontend/src/main.tsx (7 строк)

## Автономная демонстрация (fa)

### fa/src/App.tsx (2479 строк)

- `today` (стр. 17) — локальный
- `services` (стр. 18) — локальный
- `masters` (стр. 48) — локальный
- `money` (стр. 123) — локальный
- `icons` (стр. 142) — локальный
- `Icon` (стр. 154) — локальный
- `Avatar` (стр. 258) — локальный
- `Status` (стр. 269) — локальный
- `Modal` (стр. 277) — локальный
- `App` (стр. 309)
- `timer` (стр. 356) — локальный
- `listener` (стр. 361) — локальный
- `notify` (стр. 370) — локальный
- `navigate` (стр. 371) — локальный
- `mobileRole` (стр. 377) — локальный
- `mine` (стр. 378) — локальный
- `filtered` (стр. 385) — локальный
- `completed` (стр. 392) — локальный
- `dayRevenue` (стр. 393) — локальный
- `historicalRevenue` (стр. 394) — локальный
- `currentService` (стр. 401) — локальный
- `clientVisitCount` (стр. 404) — локальный
- `openBooking` (стр. 405) — локальный
- `saveBooking` (стр. 411) — локальный
- `updateStatus` (стр. 444) — локальный
- `deleteClientCard` (стр. 459) — локальный
- `removedBookings` (стр. 460) — локальный
- `exportCSV` (стр. 473) — локальный
- `rows` (стр. 474) — локальный
- `url` (стр. 481) — локальный
- `a` (стр. 486) — локальный
- `bookingTable` (стр. 493) — локальный
- `metrics` (стр. 555) — локальный
- `chart` (стр. 655) — локальный
- `renderPage` (стр. 754) — локальный
- `items` (стр. 856) — локальный
- `clients` (стр. 1092) — локальный
- `sum` (стр. 1361) — локальный
- `r` (стр. 1584) — локальный
- `updated` (стр. 2174) — локальный
- `r` (стр. 2419) — локальный

### fa/src/main.tsx (10 строк)

### fa/src/vite-env.d.ts (1 строк)

## Скрипты и корневые файлы

- `audit/scripts/backup_sqlite.py`
- `audit/scripts/booking_matrix.py`
- `audit/scripts/check_api_drift.py`
- `audit/scripts/check_backend_batches.py`
- `audit/scripts/check_contact_flows.py`
- `audit/scripts/check_deployment.py`
- `audit/scripts/check_test_isolation.py`
- `audit/scripts/check_web_flows.py`
- `audit/scripts/finance_checks.py`
- `audit/scripts/measure_crm.py`
- `audit/scripts/migration_idempotency.py`
- `audit/scripts/prod_baseline.py`
- `audit/scripts/route_matrix.py`
- `scripts/generate_project_map.py`
- `scripts/repair_source_mojibake.py`
- `scripts/tests/test_project_map.py`
- `scripts/tunnel/client.mjs`
- `scripts/tunnel_watchdog.py`
- `app.py`
- `crm_queue.py`

## Недавно изменённые файлы

- `audit/scripts/check_contact_flows.py` (2026-12-29 18:17 UTC)
- `frontend/src/app/components/landing/Hero.tsx` (2026-12-29 18:17 UTC)
- `frontend/src/app/components/landing/Works.tsx` (2026-12-29 18:17 UTC)
- `backend/tests/test_desktop_storage.py` (2026-12-29 18:11 UTC)
- `desktop/build.py` (2026-12-29 18:11 UTC)
- `DEPLOY_VERCEL.md` (2026-12-29 18:02 UTC)
- `docs/BACKUP_RESTORE.md` (2026-12-29 18:02 UTC)
- `backend/app/main.py` (2026-12-29 17:59 UTC)
- `backend/tests/test_content.py` (2026-12-29 17:59 UTC)
- `backend/tests/test_migrations_runner.py` (2026-12-29 17:57 UTC)
- `backend/app/models.py` (2026-12-29 17:56 UTC)
- `backend/tests/test_outbox_delivery.py` (2026-12-29 16:12 UTC)
- `audit/scripts/check_test_isolation.py` (2026-12-29 16:02 UTC)
- `backend/tests/conftest.py` (2026-12-29 16:02 UTC)
- `backend/tests/test_broadcast_edge_cases.py` (2026-12-29 16:02 UTC)
