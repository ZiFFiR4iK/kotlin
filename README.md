# Library Management — система управления библиотекой

Учебный проект курса «Программирование на Kotlin» (СПбГЭТУ «ЛЭТИ»,
преподаватель Кулагин М.В.). Курс допускает любой объектно-ориентированный
язык, поэтому проект выполняется на **Python**.

## Стек

- Python 3.15, FastAPI
- SQLAlchemy 2.0 (ORM), PostgreSQL
- Pydantic (DTO и валидация)
- pytest (тесты, практика 5)

## Структура проекта

Структура повторяет слоистую архитектуру из методички (Spring Boot → FastAPI):

| Пакет методички | Пакет проекта | Назначение |
|---|---|---|
| `entity/` | `app/models/` | ORM-сущности: Book, Author, Category, User, Loan |
| `repository/` | `app/repositories/` | доступ к данным (практика 2) |
| `service/` | `app/services/` | бизнес-логика |
| `controller/` | `app/api/` | REST-эндпоинты (практика 3) |
| `dto/` | `app/schemas/` | DTO-схемы Pydantic (практика 3) |
| `config/` | `app/core/` | настройки и подключение к БД |

## Запуск

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env        # настроить подключение к PostgreSQL
alembic upgrade head          # создать схему БД (миграции)
python -m app.core.data_loader  # тестовые данные (опционально)
uvicorn app.main:app --reload
```

Приложение: http://localhost:8000 (корень перенаправляет на документацию),
документация API: http://localhost:8000/docs.

## Прогресс по практикам

- [x] **Практика 1** — каркас проекта, доменные модели, интерфейсы сервисов
- [x] **Практика 2** — PostgreSQL, репозитории, тестовые данные
- [x] **Практика 3** — REST API, DTO, валидация
- [x] **Практика 4** — аутентификация (JWT) и защита эндпоинтов
- [x] **Практика 5** — unit- и интеграционные тесты (37 тестов)

## Аутентификация

Все `/api/**` эндпоинты (кроме `/api/auth/**`) требуют JWT-токен.

1. Вход: `POST /api/auth/login` с телом `{"email": "...", "password": "..."}` →
   в ответе `accessToken`.
2. Запросы с заголовком `Authorization: Bearer <accessToken>`.
3. Без токена — `401 Unauthorized`.

Тестовые пользователи (создаются `data_loader`): `admin@library.com` / `admin123`,
`librarian@library.com` / `librarian123`. Пароли хранятся как bcrypt-хеши.

## Тесты

```bash
python -m pytest
```

- `tests/unit/` — сервисы с моками репозиториев (аналог JUnit 5 + Mockito),
  без обращения к БД.
- `tests/integration/` — API через TestClient на тестовой БД `library_db_test`
  (создаётся автоматически); каждый тест откатывается, данные не накапливаются.
