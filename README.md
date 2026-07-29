# Трекер привычек

Django REST API для учёта полезных и приятных привычек с напоминаниями в Telegram.

## Стек

- Python 3.12 / Django / Django REST Framework
- JWT (SimpleJWT)
- PostgreSQL
- Celery + Redis
- Nginx
- Docker / Docker Compose
- GitHub Actions (CI/CD)
- Telegram Bot API
- drf-yasg (Swagger / ReDoc)

## Сервисы Docker Compose

| Сервис | Описание |
|--------|----------|
| `web` | Django + Gunicorn |
| `db` | PostgreSQL 16 |
| `redis` | Брокер/бэкенд Celery |
| `celery` | Celery worker |
| `celery_beat` | Celery beat (расписание) |
| `nginx` | Обратный прокси и статика |

---

## Локальный запуск через Docker (одна команда)

### 1. Подготовка

Установите [Docker Desktop](https://www.docker.com/products/docker-desktop/) (или Docker Engine + Compose).

```bash
cp .env.template .env
```

В `.env` укажите как минимум:

- `SECRET_KEY` — случайная строка
- `TELEGRAM_BOT_TOKEN` — токен бота (можно пустым для локального API)
- `POSTGRES_PASSWORD` — пароль БД

Для доступа с хоста через Nginx:

```env
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost,http://127.0.0.1
```

### 2. Запуск всех сервисов

```bash
docker compose up --build -d
```

Приложение: [http://localhost](http://localhost)  
Swagger: [http://localhost/swagger/](http://localhost/swagger/)  
ReDoc: [http://localhost/redoc/](http://localhost/redoc/)

Создание суперпользователя:

```bash
docker compose exec web python manage.py createsuperuser
```

Остановка:

```bash
docker compose down
```

---

## Локальный запуск без Docker

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
cp .env.template .env
```

В `.env` для режима без Docker:

- не задавайте `DATABASE_URL` (будет SQLite), либо укажите свой PostgreSQL;
- `CELERY_BROKER_URL=redis://localhost:6379/0`;
- заполните `SECRET_KEY` и при необходимости `TELEGRAM_BOT_TOKEN`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Celery (нужен Redis на машине):

```bash
celery -A config worker -l info
celery -A config beat -l info
```

---

## Telegram-бот

1. Создайте бота через [@BotFather](https://t.me/BotFather) (`/newbot`).
2. Сохраните токен в `.env` → `TELEGRAM_BOT_TOKEN`.
3. Пользователь пишет боту `/start`, узнаёт `chat_id` (например через [@userinfobot](https://t.me/userinfobot)) и указывает его в профиле (`telegram_chat_id`).

Задача `habits.tasks.send_habit_reminders` запускается каждую минуту.

---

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

Пагинация списка: `limit` / `offset` / `count` / `results` (по умолчанию 5 на страницу).

---

## Тесты и линтинг

```bash
flake8 .
coverage run --source='habits,users' manage.py test
coverage report -m
```

---

## CI/CD (GitHub Actions)

Файл: `.github/workflows/ci-cd.yml`

### Когда запускается

- **push** в `develop`, `main`, `feature/**`, `homework/**`
- **pull_request** в `develop`

### Этапы пайплайна

1. **Lint** — `flake8`
2. **Tests** — `manage.py test` + coverage
3. **Build** — сборка Docker-образа и проверка `docker compose config`
4. **Deploy** — только при **push в `develop`**: копирование файлов на сервер по SSH и `docker compose up -d --build`

Этапы идут последовательно: деплой выполняется только после успешного lint → test → build.

### Secrets репозитория

Settings → Secrets and variables → Actions:

| Secret | Описание |
|--------|----------|
| `SERVER_HOST` | Публичный IP / хост VM |
| `SERVER_USER` | SSH-пользователь (например `ubuntu`) |
| `SSH_PRIVATE_KEY` | Приватный SSH-ключ для деплоя |
| `SERVER_DEPLOY_PATH` | Каталог на сервере, например `/home/ubuntu/habit-tracker` |
| `SERVER_PORT` | Порт SSH (обычно `22`) |

---

## Настройка удалённого сервера (Yandex Cloud)

1. Создайте VM (Ubuntu 22.04), откройте порты **22** (SSH) и **80** (HTTP) в группе безопасности.
2. Установите Docker и Docker Compose plugin:

```bash
sudo apt update
sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo $VERSION_CODENAME) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
sudo usermod -aG docker $USER
```

Перелогиньтесь, чтобы группа `docker` применилась.

3. Создайте каталог деплоя и `.env`:

```bash
mkdir -p ~/habit-tracker
cd ~/habit-tracker
# после первого деплоя появится .env.template — скопируйте:
cp .env.template .env
nano .env
```

В `.env` на сервере укажите:

```env
DEBUG=False
ALLOWED_HOSTS=<IP_или_домен_сервера>
CSRF_TRUSTED_ORIGINS=http://<IP_или_домен_сервера>
SECRET_KEY=<длинный_секрет>
POSTGRES_PASSWORD=<пароль>
TELEGRAM_BOT_TOKEN=<токен>
```

4. Сгенерируйте SSH-ключ для GitHub Actions (на своей машине):

```bash
ssh-keygen -t ed25519 -C "github-actions-deploy" -f deploy_key -N ""
```

Публичный ключ (`deploy_key.pub`) добавьте в `~/.ssh/authorized_keys` на сервере.  
Приватный ключ (`deploy_key`) — в secret `SSH_PRIVATE_KEY`.

5. Заполните остальные secrets и сделайте push в `develop` — пайплайн задеплоит проект.

Проверка на сервере:

```bash
cd ~/habit-tracker
docker compose ps
curl http://localhost/swagger/
```

**Важно:** после проверки наставником остановите или удалите VM в Yandex Cloud, чтобы не расходовать баланс.

---

## Переменные окружения

См. `.env.template`.
