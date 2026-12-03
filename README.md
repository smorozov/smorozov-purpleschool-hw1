# 3.10. Домашнее задание - Старт проекта

# Миграция модели данных
## Создание миграции модели
uv run alembic revision --autogenerate -m "add users"
## Запуск миграции для переноса модели в БД
uv run alembic upgrade head
# Работа с хэшированием пароля и JWT
## Установка библиотеки bcrypt для работы с хэшированием пароля
uv add bcrypt
## Установка библиотеки bcrypt PyJWT для работы с JWT
uv add PyJWT

# Запуск приложения
С помощью Just: just dev
С помощью uv: uv run uvicorn app.main:app --reload --log-config log_config.yaml
