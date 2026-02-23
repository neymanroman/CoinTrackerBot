# CoinTracker

Telegram-бот для учета трат.

## Возможности

- Добавление траты через ввод суммы
- Добавление категории
- Кнопка `Отмена` во время ввода названия категории
- Кнопка `Отмена` в интерактивных списках (выбор категории, выбор месяца, удаление)
- Просмотр списка категорий
- Удаление категории с переносом трат в `Без категории`
- Отчет за текущий месяц
- Удаление конкретной траты из списка трат текущего месяца (с кнопкой `Отмена`)
- Отчет за выбранный месяц (только месяцы текущего года до текущего месяца)
- Отчет по выбранной категории за текущий год (без будущих месяцев)
- Отдельная SQLite база данных для каждого пользователя

## Конфигурация

Скопируйте шаблон:

```bash
cp .env.example .env
```

Заполните `.env`:

```env
BOT_TOKEN=replace_with_your_bot_token
DB_REGISTRY_PATH=data/registry.db
USER_DB_DIR=data/users
TZ=Europe/Moscow
```

`BOT_TOKEN` обязателен.

## Локальный запуск

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.main
```

## Docker (production)

`docker compose` автоматически подхватит переменные из `.env`.

```bash
docker compose up -d --build
```

Проверка логов:

```bash
docker compose logs -f cointracker
```

Остановка:

```bash
docker compose down
```

Данные сохраняются в Docker volume `cointracker-data`.

## Тесты

```bash
pip install -r requirements-dev.txt
pytest
```

## Публикация на GitHub

- Коммитьте `.env.example`, но не коммитьте `.env`.
- Для запуска другим людям достаточно: создать своего бота, вставить свой `BOT_TOKEN` в `.env`, выполнить `docker compose up -d --build`.
