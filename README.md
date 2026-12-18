# Учебный чат-бот поддержки

Веб-приложение на базе **FastAPI**, **SQLAlchemy (async)**, **Alembic** и **Vanilla JS (ES Modules)**, отвечающее на учебные вопросы по языкам программирования **Python**, **Java**, **C++** и **Rust**.

## Установка и запуск

1. Создайте и активируйте виртуальное окружение:
   ```bash
   python -m venv venv
   source venv/bin/activate  # для Windows: venv\Scripts\activate
   ```
2. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
3. Примените миграции базы данных:
   ```bash
   alembic upgrade head
   ```
4. Запустите сервер:
   ```bash
   uvicorn app.main:app --reload
   ```
5. Откройте в браузере:
   - Веб-интерфейс чата: `http://127.0.0.1:8000/`
   - Документация Swagger UI: `http://127.0.0.1:8000/docs#/`

## Запуск тестов

```bash
pytest -v
```

## Примеры запросов к API

- **Регистрация:** `POST /auth/register` -> `{"username": "student", "password": "secret"}`
- **Авторизация:** `POST /auth/login` (form-data: `username`, `password`) -> возвращает `access_token`
- **Создание сессии:** `POST /chat/session` (с заголовком `Authorization: Bearer <token>`)
- **Отправка сообщения:** `POST /chat/message` -> `{"session_id": 1, "text": "Что такое Rust?"}`
- **История диалога:** `GET /chat/history/1`
