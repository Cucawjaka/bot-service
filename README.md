# Project Bot Service

## Запуск проекта нативно

### 1. Установка зависимостей

```bash
poetry install
```

### 2. Настройка переменных окружения

Создайте файл `.env` в корне проекта и добавьте токен Telegram-бота:

```bash
cp .env.example .env
```

```env
bot_token=your_telegram_bot_token
```

Переменная `TEST_MODE=false` отключает поллинг апи телеграма, переменная `GRPC_SERVER_MODE=true` запускает grpc сервер

### 3. Запуск бота

```bash
cd src
poetry run python3 -m main
```

## Запуск проекта через Docker

```bash
docker compose build
docker compose up -d
```


## Запуск тестов

```bash
make test
```
