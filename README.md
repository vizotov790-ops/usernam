
# USERNAME HUNTER PRO 2.3

Telegram-бот для генерации идей username.

## Возможности

- Генерация Telegram username.
- ELITE-режим для коротких вариантов.
- 11 стилей генерации.
- Оценка никнеймов от 0 до 100.
- Добавление в избранное.
- История генерации.
- Настройка длины username.
- SQLite для хранения данных.
- Telegram webhook.
- FastAPI health check.

## Требования

- Python 3.11+
- Telegram Bot Token
- Git
- Аккаунт Render для онлайн-размещения

## 1. Установка

Склонируй проект:

```bash
git clone YOUR_GITHUB_REPOSITORY
cd username_hunter_pro
```

Создай виртуальное окружение:

```bash
python -m venv .venv
```

Активируй его.

Windows:

```bash
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

Установи зависимости:

```bash
pip install -r requirements.txt
```

## 2. Настройка

Скопируй файл `.env.example` в `.env`.

В `.env` укажи:

```env
BOT_TOKEN=YOUR_TELEGRAM_BOT_TOKEN
WEBHOOK_SECRET=YOUR_LONG_RANDOM_SECRET
ADMIN_IDS=
DATABASE_PATH=data/usernamehunter.db
BATCH_SIZE=12
RENDER_EXTERNAL_URL=
```

Не публикуй `.env` и никому не отправляй BOT_TOKEN.

## 3. Проверка генератора

Запусти тесты:

```bash
python -m unittest discover -s tests -v
```

## 4. Запуск на Render

1. Загрузи проект в GitHub.
2. Подключи репозиторий к Render.
3. Создай Blueprint из файла render.yaml.
4. Укажи BOT_TOKEN в переменных окружения.
5. Запусти Deploy.

После запуска проверь адрес:

```text
https://YOUR-SERVICE.onrender.com/health
```

Ожидаемый ответ:

```json
{
  "status": "ok",
  "version": "2.3.0"
}
```

## 5. Команды бота

/start — главное меню

/search — генерация username

/elite — короткие username

/favorites — избранное

/history — история

/styles — выбор стиля

/help — помощь

/stats — статистика

## Важно

USERNAME HUNTER PRO генерирует идеи username.

Оценка 0–100 является внутренней эвристической оценкой генератора.

Бот не гарантирует, что username свободен или доступен для регистрации в Telegram.
