FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY Bot_service ./Bot_service
COPY core ./core
COPY services ./services

CMD ["python", "-m", "Bot_service.main"]
