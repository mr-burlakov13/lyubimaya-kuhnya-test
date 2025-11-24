# Multi-stage build для оптимизации размера образа
FROM python:3.11-slim as builder

WORKDIR /app

# Установка Poetry
RUN pip install --no-cache-dir poetry==1.7.1

# Копирование файлов зависимостей
COPY pyproject.toml ./

# Экспорт зависимостей в requirements.txt (включая dev зависимости для работы)
RUN poetry export -f requirements.txt --output requirements.txt --without-hashes

# Финальный образ
FROM python:3.11-slim

WORKDIR /app

# Установка зависимостей системы для PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Копирование requirements и установка
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY src/ ./src/
COPY alembic/ ./alembic/
COPY alembic.ini .

# Создание непривилегированного пользователя
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Expose порт
EXPOSE 8000

# Команда запуска
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]

