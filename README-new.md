# Математический тренажёр — Рабочая документация

## Быстрый старт

### 1. Обновить PATH (если Python не найден в новом терминале)
```powershell
$env:Path = [Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [Environment]::GetEnvironmentVariable("Path","User")
```

### 2. Установить зависимости (только первый раз)
```powershell
cd "G:\_My_Programming\Boaz-Maths-Workbook"
pip install fastapi uvicorn pydantic
```

### 3. Запустить сервер
```powershell
cd "G:\_My_Programming\Boaz-Maths-Workbook\backend"
python main.py
```
Сервер запустится на `http://localhost:8000`

---

## Адреса

| Назначение | URL |
|---|---|
| Страница ученика | http://localhost:8000 |
| Панель родителя | http://localhost:8000/parent |
| API документация (Swagger) | http://localhost:8000/docs |
| API документация (ReDoc) | http://localhost:8000/redoc |

---

## Структура проекта

```
Boaz-Maths-Workbook/
├── backend/
│   ├── main.py          # FastAPI сервер, API эндпоинты
│   ├── models.py        # Pydantic модели
│   ├── database.py      # SQLite: сохранение ответов, статистика, настройки
│   ├── generator.py     # Генератор примеров умножения
│   ├── division/        # Модуль деления (заглушка — в разработке)
│   └── math_trainer.db  # База данных SQLite (создаётся автоматически)
├── frontend/
│   ├── index.html       # Страница ученика
│   ├── parent.html      # Панель родителя
│   ├── css/style.css    # Все стили
│   └── js/
│       ├── app.js       # Логика тренажёра, поощрения, звуки
│       ├── timer.js     # Таймер с полосой и цифрами
│       ├── parent.js    # Логика панели родителя
│       └── division/    # Заглушка деления
├── tests/e2e/
│   ├── conftest.py      # Pytest fixtures (запуск сервера, браузер)
│   └── test_student.py  # E2E тесты страницы ученика
├── requirements.txt
└── README-new.md        # Этот файл
```

---

## API эндпоинты

| Метод | URL | Описание |
|---|---|---|
| GET | `/api/example` | Получить новый пример (`?operation=multiply&filters=3&filters=5`) |
| POST | `/api/answer` | Отправить ответ |
| GET | `/api/stats` | Получить статистику (`?date_from=2025-01-01&date_to=2025-12-31`) |
| GET | `/api/settings/rewards` | Получить настройки поощрений |
| PUT | `/api/settings/rewards` | Сохранить настройки поощрений |

---

## Что реализовано (текущее состояние)

### Страница ученика
- [x] Выбор чисел для тренировки (3–9), фильтры-кнопки
- [x] Генерация примеров умножения
- [x] 7 вариантов ответа (правильный ±1, ±2, ±3)
- [x] Визуальная обратная связь: зелёный = правильно, красный = неправильно
- [x] Счётчик серии (streak) и счёт правильных/всего
- [x] Таймер: полоса зелёный→жёлтый→красный + цифровой отсчёт секунд
- [x] Таймер перезапускается при каждом новом примере
- [x] Система поощрений с анимацией (конфетти / фейерверк / взрыв звёзд)
- [x] Звуковые эффекты через Web Audio API (без внешних файлов)
- [x] Ссылка на панель родителя

### Панель родителя
- [x] Настройка порогов поощрений (серия 2 / 5 / 10) и типов анимации
- [x] Включение/выключение звуковых эффектов
- [x] Статистика: всего примеров, правильно/неправильно, лучшая серия
- [x] Среднее время ответа в секундах (для правильных и неправильных)
- [x] Фильтрация статистики по датам
- [x] Таблица распределения ошибок по числам (3–9)

### Бэкенд
- [x] FastAPI + SQLite
- [x] Кэш примеров в памяти для проверки правильности ответов
- [x] Реальная запись в БД: expression, факторы, is_correct, время, таймер
- [x] Streak отслеживается на сервере
- [x] Статические файлы смонтированы на `/` (CSS и JS загружаются корректно)

---

## Исправленные баги (сессия 2025-03-16)

| # | Баг | Файл | Исправление |
|---|---|---|---|
| 1 | CSS/JS не загружались (404) | `backend/main.py` | Изменён путь монтирования с `/static` на `/` |
| 2 | Ответы не сохранялись в БД | `backend/main.py` | Добавлен вызов `save_answer()` |
| 3 | Все ответы записывались как правильные | `backend/main.py` | Добавлен `example_cache` для проверки ответов |
| 4 | Время ответа захардкожено 3000 мс | `frontend/js/app.js` | Добавлен `exampleStartTime = Date.now()` |
| 5 | Таймер не перезапускался при новом примере | `frontend/js/app.js` | Добавлен вызов `resetTimer()` в `loadNewExample()` |
| 6 | Нет цифрового отсчёта таймера | `timer.js`, `index.html`, `style.css` | Добавлен элемент `#timer-seconds` |
| 7 | Полоса таймера не анимировалась плавно | `frontend/css/style.css` | Transition изменён с `1s` на `0.1s` |
| 8 | Поощрения не менялись по серии | `frontend/js/app.js` | Реализована функция `showRewardAnimation()` |
| 9 | Нет звуковых эффектов | `frontend/js/app.js` | Web Audio API: 3 уровня звука + правильно/неправильно |
| 10 | Время ответа показывалось в мс | `frontend/js/parent.js`, `parent.html` | Деление на 1000, подпись "сек" |

---

## Следующие этапы разработки

### Этап 1 — Деление (приоритет: высокий)
- [ ] Реализовать генератор примеров деления в `backend/division/`
- [ ] Убрать `disabled` с опции "Деление" в `index.html`
- [ ] Подключить деление к кэшу примеров в `main.py`
- [ ] Режим "Оба" — чередование умножения и деления

### Этап 2 — Улучшение поощрений (приоритет: средний)
- [ ] Анимации конфетти/фейерверка через canvas (сейчас — emoji-частицы)
- [ ] Сохранять настройку `sound_enabled` и применять при загрузке страницы
- [ ] Перезагружать настройки поощрений без обновления страницы

### Этап 3 — Улучшение тренажёра (приоритет: средний)
- [ ] Умный генератор: давать чаще числа, по которым больше ошибок
- [ ] Режим "На время" — решить максимум примеров за N минут
- [ ] История последних 10 примеров в текущей сессии

### Этап 4 — Панель родителя (приоритет: низкий)
- [ ] График прогресса по дням (Chart.js или SVG)
- [ ] Экспорт статистики в CSV
- [ ] Несколько профилей учеников

### Этап 5 — Технический долг
- [ ] Перенести streak из памяти в БД (сейчас сбрасывается при перезапуске сервера)
- [ ] E2E тесты для панели родителя (`tests/e2e/test_parent.py`)
- [ ] Запуск pytest тестов: `pip install pytest pytest-playwright` → `pytest tests/e2e/`

---

## Работа с Playwright (автотестирование)

### Предварительные требования
- Node.js установлен
- `npm install playwright` выполнен в папке проекта
- `npx playwright install chromium` выполнен

### Запуск скриншотов через Node.js
```javascript
// Сохранить как screenshot.js в корне проекта
const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto('http://localhost:8000');
  await page.waitForTimeout(2000);
  await page.screenshot({ path: 'screenshot.png', fullPage: true });
  await browser.close();
})();
```
```powershell
node screenshot.js
```

### Python E2E тесты (pytest-playwright)
```powershell
pip install pytest pytest-playwright
pytest tests/e2e/ -v
pytest tests/e2e/ -v --headed   # с видимым браузером
pytest tests/e2e/test_student.py -k "test_timer"  # конкретный тест
```

---

## Схема базы данных

### Таблица `answers`
| Поле | Тип | Описание |
|---|---|---|
| id | INTEGER | Автоинкремент |
| example_id | TEXT | UUID примера |
| expression | TEXT | Например: "6 × 7" |
| correct_answer | INTEGER | Правильный ответ |
| selected_answer | INTEGER | Ответ ученика |
| is_correct | BOOLEAN | Правильно? |
| time_spent_ms | INTEGER | Время ответа в мс |
| timer_enabled | BOOLEAN | Был ли включён таймер |
| timer_limit_sec | INTEGER | Лимит таймера |
| created_at | DATETIME | Дата и время |
| factor_1 | INTEGER | Первый множитель |
| factor_2 | INTEGER | Второй множитель |
| operation | TEXT | "multiply" / "divide" |

### Таблица `settings`
| key | value |
|---|---|
| reward_levels | JSON: [{streak_threshold, animation}, ...] |
| sound_enabled | "true" / "false" |

---

## Уровни поощрений (по умолчанию)

| Серия | Анимация | Звук |
|---|---|---|
| 2+ | Конфетти 🎉 | 2 восходящих тона |
| 5+ | Фейерверк 🎆 | Трезвучие |
| 10+ | Взрыв звёзд 🌟 | Восходящая гамма |
