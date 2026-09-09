FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# 1. Копируем файлы конфигурации зависимостей из корня
COPY pyproject.toml uv.lock* /app/

# 2. Устанавливаем зависимости системы (исправленный синтаксис uv)
RUN uv pip install --system .


COPY ./kafka_service /app/kafka_service

ENV PYTHONPATH=/app


CMD ["python", "kafka_service/consumer.py"]

