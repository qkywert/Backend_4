FROM python:3.11-slim

WORKDIR /app

# Копируем зависимости
COPY requirements.txt .

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    python3-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Устанавливаем Python-зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Копируем только то, что нужно для auth_service
COPY auth_service/ ./src/auth_service/
COPY proto/ ./src/proto/

# PYTHONPATH для корректных импортов (src.proto, src.auth_service)
ENV PYTHONPATH=/app

# Открываем порт для gRPC
EXPOSE 50051

# Запускаем gRPC сервер
CMD ["python", "-m", "src.auth_service.main"]