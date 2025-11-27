## Зависимости

Проект использует минимальный набор библиотек:

- FastAPI — HTTP API
- Uvicorn — ASGI сервер
- SQLAlchemy — ORM и работа с БД
- Pydantic — валидация данных и схемы API

## Установка:

pip install -r requirements.txt

CRM routing test task

## Запуск проекта

uvicorn main:app --reload

### Документация доступна по адресу:
http://127.0.0.1:8000/docs

По умолчанию используется SQLite-файл crm.db в корне проекта.

# Модель данных

## Основные сущности:

### Operator

id, name, is_active, load_limit

связи: contacts (1→many Contact), weights (many↔many Source через SourceOperatorWeight)

### Source

id, name, code

связи: contacts (1→many Contact), weights (many↔many Operator через SourceOperatorWeight)

### Lead

id, external_id, name, created_at

внешний идентификатор объединяет обращения в одного клиента

связь: contacts (1→many Contact)

### Contact

отдельное обращение лида

id, lead_id, source_id, operator_id, status, payload, created_at, closed_at

связь: принадлежит Lead, Source, Operator

### SourceOperatorWeight

таблица настроек распределения обращений

id, source_id, operator_id, weight

связывает Source ↔ Operator и определяет их веса

## Алгоритм распределения обращений

Определение лида
API создания обращения принимает external_lead_id.
По нему выполняется get-or-create:

если Lead с таким external_id существует - используется он,

если нет - создаётся новый.
Так обеспечивается объединение обращений одного и того же клиента.

## Учёт весов операторов
Для каждого источника задаётся список операторов и их весов.
При выборе оператора:

собираются пары (operator, weight),

рассчитывается total_weight,

выбирается оператор случайно, пропорционально его весу.

## Учёт лимитов нагрузки
У оператора есть поле load_limit.
Текущая нагрузка считается как количество активных обращений.
Оператор участвует в выборе только если:

is_active = true

current_load < load_limit

Если подходящих операторов нет
Если нет активных операторов с доступным лимитом или не настроены веса, то:

operator_id остаётся пустым, статус обращения становится "unassigned".