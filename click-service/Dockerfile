FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# 1. Сначала копируем только файлы конфигурации зависимостей
COPY pyproject.toml uv.lock* /app/

# 2. КОПИРУЕМ ПАКЕТ CLICKSTACK (он должен быть доступен в контексте сборки Docker)
# Предполагаем, что папка ClickStack лежит в той же директории, где запускается docker build
COPY ClickStack /app/ClickStack

# 3. Устанавливаем зависимости.
# Используем uv sync (рекомендуется для uv), либо uv pip с явным указанием путей
RUN uv pip install --system .

# 4. Копируем остальной код приложения
COPY app_fastapi.py /app/

# 5. Добавляем /app в пути Python, чтобы импорты гарантированно работали
ENV PYTHONPATH=/app

CMD ["uvicorn", "app_fastapi:app", "--host", "0.0.0.0", "--port", "8081"]
