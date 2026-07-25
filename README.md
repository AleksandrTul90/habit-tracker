# Трекер привычек

Django REST API для учёта полезных и приятных привычек с напоминаниями в Telegram.

## Стек

- Python 3.12 / Django / Django REST Framework
- JWT (SimpleJWT)
- Celery + Redis
- Telegram Bot API
- drf-yasg (Swagger / ReDoc)
- django-cors-headers

## Быстрый старт

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp .env.template .env
# Заполните SECRET_KEY и TELEGRAM_BOT_TOKEN в .env

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Telegram-бот

1. Создайте бота через [@BotFather](https://t.me/BotFather) (`/newbot`).
2. Сохраните токен в `.env` → `TELEGRAM_BOT_TOKEN`.
3. Пользователь пишет боту `/start`, узнаёт свой `chat_id` (через [@userinfobot](https://t.me/userinfobot) или свой обработчик) и указывает его в профиле (`telegram_chat_id`).

## Celery

Нужен Redis:

```bash
celery -A config worker -l info
celery -A config beat -l info
```

Задача `habits.tasks.send_habit_reminders` запускается каждую минуту, сверяет время и периодичность привычек и отправляет уведомления.

`CELERY_TIMEZONE` синхронизирован с `TIME_ZONE` (по умолчанию `Europe/Moscow`).

## API

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/users/register/` | Регистрация |
| POST | `/users/login/` | Авторизация (JWT) |
| POST | `/users/token/refresh/` | Обновление токена |
| GET/PATCH | `/users/profile/` | Профиль |
| GET/POST | `/habits/` | Список / создание своих привычек |
| GET/PUT/PATCH/DELETE | `/habits/<id>/` | CRUD своей привычки |
| GET | `/habits/public/` | Публичные привычки |

Документация: [Swagger](http://127.0.0.1:8000/swagger/) · [ReDoc](http://127.0.0.1:8000/redoc/)

Пагинация списка: `limit` / `offset` / `count` / `results` (по умолчанию 5 на страницу).

## Тесты и покрытие

```bash
coverage run --source='habits,users' manage.py test
coverage report -m
```

## Переменные окружения

См. `.env.template`.
