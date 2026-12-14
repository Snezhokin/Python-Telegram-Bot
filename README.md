# Telegram-бот с памятью

Бот на `aiogram 3`, который сохраняет диалог в PostgreSQL и получает ответы от YandexGPT.

## Настройка

Создайте в корне файл `.env`:

```env
BOT_TOKEN=токен_от_BotFather
DATABASE_URL=postgresql+asyncpg://telegram_bot:ваш_пароль@localhost:5432/telegram_bot
POSTGRES_DB=telegram_bot
POSTGRES_USER=telegram_bot
POSTGRES_PASSWORD=ваш_пароль
YANDEX_API_KEY=ключ_сервисного_аккаунта
YANDEX_FOLDER_ID=id_каталога
YANDEX_MODEL=yandexgpt-lite
DEBUG=false
LOG_LEVEL=INFO
```

Для запроса к YandexGPT укажите `YANDEX_API_KEY` и `YANDEX_FOLDER_ID`.

## Запуск через Docker Compose

При запуске Compose сам создаст PostgreSQL и дождётся его готовности перед запуском бота. Бот создаёт отсутствующие таблицы при старте:

```powershell
docker-compose up --build
```

Для остановки нажмите `Ctrl+C`, затем выполните `docker-compose down`. Данные PostgreSQL сохраняются в volume `postgres_data`; чтобы удалить и их, выполните `docker-compose down -v`.

## Запуск локально

Установите зависимости в виртуальное окружение и запустите PostgreSQL, затем выполните:

```powershell
python -m pip install -r requirements.txt
python -m Bot_service.main
```

В локальном режиме `DATABASE_URL` должен указывать на `localhost`. В Docker Compose он автоматически переопределяется для подключения к сервису `db`.

## Проверки

```powershell
pytest
```
