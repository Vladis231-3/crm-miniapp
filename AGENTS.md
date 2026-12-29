# AGENTS.md — Атмосфера CRM (concept1.0)

Монорепо включает FastAPI, основную CRM, две витрины, учебный интерфейс, демо и Electron-десктоп.

## Карта проекта — читать сначала
- `PROJECT_MAP.md` — ПОЛНАЯ карта: дерево, архитектура (Mermaid), все API-роуты и сигнатуры с `file:line`. **Читать её перед крупными правками.**
- Генерируется автоматически, **вручную не редактировать**. Обновление:
  - фоновый вотчер **в автозагрузке Windows** (ярлык в `shell:startup` → `scripts\start-project-map-watch.vbs`, лог: `scripts\project-map-watch.log`) — сам стартует при входе в Windows,
  - или git pre-commit хук `.git/hooks/pre-commit` пересобирает карту при каждом коммите,
  - вручную: `python scripts/generate_project_map.py`.
  - защита от дублей: lock-файл `scripts\.project-map-watch.lock` (PID живого watcher'а).

## Краткая структура
```
backend/          FastAPI + SQLAlchemy + SQLite/PostgreSQL. API в app/main.py и app/routers/
                  Текущие числа строк и маршрутов — в PROJECT_MAP.md
                  app/models.py — модели, app/schemas.py — Pydantic, bot.py — Telegram polling-бот
frontend/         CRM-минапп (React/Vite/Tailwind, shadcn/ui) для пяти ролей и публичный лендинг
carwash/          Лендинг автомойки (React)
Showcase/         Лендинг-витрина (React)
training/frontend/ Учебная CRM и публичный лендинг
fa/               Автономный демонстрационный прототип
api/              Vercel FastAPI (api/index.py -> backend.app.main)
crm_queue.py      Закрытый обработчик отложенных задач Vercel Queues
desktop/          Сборка PyInstaller и выбор каталога данных
native/electron/  Windows-десктоп (Electron + PyInstaller-бэкенд)
scripts/          Туннели, вотчеры, генератор карты
```

## Команды
- Backend: `cd backend; python run.py` (uvicorn, reload)
- Backend тесты: `cd backend; python -m pytest tests -q`
- Полный набор с покрытием из корня — `python audit/scripts/check_backend_batches.py`. Требуются зависимости CI. Для PostgreSQL указывайте только отдельную тестовую базу в `TEST_POSTGRES_URL`.
- Замер размера и времени ответов на синтетической истории — `python audit/scripts/measure_crm.py --runs 20` из корня.
- Bot: `cd backend; python bot.py`
- Frontend: `cd frontend; npm run dev` (carwash/, Showcase/ — аналогично)
- Линт: `python -m ruff check backend`

## Правила
- Меняешь код — карта обновится сама (watcher/хук). Если карта не обновилась — запусти `python scripts/generate_project_map.py`.
- Большие файлы (`backend/app/main.py`, `OwnerApp.tsx`, `AppContext.tsx` и т.п.) — читать по `file:line` из карты, не целиком.
