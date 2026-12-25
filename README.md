# Flask Site Example

Сайт веб-студии MySite на Flask: страницы услуг, цен, работ и контактов, адаптивная вёрстка и форма заявки. Приложение построено на app factory и blueprint, заявки сохраняются в SQLite, а при настроенном SMTP отправляются уведомления на почту.

Контент, цены, проекты и контактные данные пока демонстрационные.

## Стек

- Python 3.12
- Flask 3.1.3, Flask-WTF 1.3.0
- gunicorn 27.0.1
- SQLite
- pytest 9.2.0

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

Полученную строку укажите в `.env` как значение `SECRET_KEY`. Без него приложение не запустится.

```bash
python wsgi.py
```

Приложение будет доступно по адресу <http://127.0.0.1:5000>.

Для отладки можно запустить:

```bash
FLASK_DEBUG=1 python wsgi.py
```

Включать отладчик допустимо только на локальной машине. В production-режиме через gunicorn `FLASK_DEBUG` не используется.

## Переменные окружения

| Переменная | Назначение | По умолчанию |
| --- | --- | --- |
| `SECRET_KEY` | Ключ для сессий и CSRF-защиты; обязателен | — |
| `SITE_URL` | Публичный адрес без завершающего слэша, используется для canonical и sitemap | `http://127.0.0.1:5000` |
| `DATABASE` | Путь к базе SQLite | `instance/leads.db` |
| `SMTP_HOST` | SMTP-сервер для уведомлений о заявках | пусто |
| `SMTP_PORT` | Порт SMTP | `587` |
| `SMTP_USERNAME` | Логин SMTP | пусто |
| `SMTP_PASSWORD` | Пароль SMTP | пусто |
| `SMTP_USE_TLS` | Использовать STARTTLS | `1` |
| `SMTP_USE_SSL` | Использовать SSL-подключение | `0` |
| `SMTP_TIMEOUT` | Таймаут SMTP в секундах | `10` |
| `LEAD_EMAIL_FROM` | Адрес отправителя уведомлений | `no-reply@example.com` |
| `LEAD_EMAIL_TO` | Получатель уведомлений | пусто |
| `FLASK_DEBUG` | Включает отладчик при значении `1` | отключён |
| `FLASK_RUN_HOST` | Адрес локального сервера | `127.0.0.1` |
| `FLASK_RUN_PORT` | Порт локального сервера | `5000` |

Если `SMTP_HOST` или `LEAD_EMAIL_TO` не заданы, заявка всё равно сохраняется в базе, но email-уведомление не отправляется.

## Заявки

Форма находится на странице `/contact`. Она защищена CSRF-токеном и проверяет поля на сервере. Заявки сохраняются в SQLite, файл по умолчанию — `instance/leads.db`.

Посмотреть последние заявки:

```bash
flask --app app leads --limit 20
```

Файл базы и каталог `instance/` не попадают в Git и Docker-образ.

## Тесты

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Production-запуск

Задайте `SECRET_KEY`, публичный `SITE_URL` и, при необходимости, параметры SMTP. Запуск:

```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 wsgi:app
```

## Docker

```bash
docker build -t flask-site-example .
docker run --rm \
  --env-file .env \
  -e SITE_URL=http://localhost:8000 \
  -p 8000:8000 \
  -v mysite-data:/app/instance \
  flask-site-example
```

`.env` должен существовать локально: контейнер получает из него `SECRET_KEY`. Каталог `/app/instance` вынесен в volume, чтобы заявки сохранялись между перезапусками контейнера.

Контейнер работает от непривилегированного пользователя `appuser`, слушает порт `8000` и содержит healthcheck для `/`.

## SEO

- У каждой страницы свой `<title>`, meta description, canonical URL, Open Graph и Twitter Card.
- `/robots.txt` указывает на `/sitemap.xml`, в sitemap входят все публичные страницы.
- Для корректных абсолютных ссылок в production задайте `SITE_URL`, например `https://example.com`.
- Добавлены favicon и изображение для социальных превью.

## CI

Workflow `.github/workflows/ci.yml` запускается при push в `master`/`main` и при pull request:

- устанавливает зависимости и запускает `pytest`;
- собирает Docker-образ;
- запускает контейнер и проверяет доступность приложения.

## Зависимости

Прямые runtime-зависимости указаны в `requirements.in`, прямые dev-зависимости — в `requirements-dev.in`. Полные списки с точными версиями и хешами находятся в `requirements.txt` и `requirements-dev.txt`.

После изменения `.in`-файлов lock-файлы пересобираются с помощью `pip-tools`:

```bash
python -m pip install pip-tools
pip-compile --generate-hashes --output-file=requirements.txt requirements.in
pip-compile --generate-hashes --output-file=requirements-dev.txt requirements-dev.in
```

## Структура

```text
.
├── app.py                     # app factory, ошибки, заголовки, контекст
├── config.py                  # настройки из окружения
├── routes.py                  # blueprint: страницы, форма, robots, sitemap
├── forms.py                   # Flask-WTF формы
├── leads.py                   # SQLite и CLI-команда leads
├── notifications.py           # необязательные SMTP-уведомления
├── schema.sql                 # схема базы заявок
├── wsgi.py                    # WSGI-точка входа и локальный запуск
├── .env.example               # пример переменных окружения
├── requirements.in            # прямые runtime-зависимости
├── requirements.txt           # закреплённые runtime-зависимости
├── requirements-dev.in        # прямые dev-зависимости
├── requirements-dev.txt       # закреплённые dev-зависимости
├── tests/                     # тесты через test_client
├── templates/                 # Jinja-шаблоны
│   └── errors/                # 400, 404 и 500
├── static/                    # CSS, изображения и favicon
├── .github/workflows/ci.yml   # pytest и Docker в GitHub Actions
├── Dockerfile
└── pytest.ini
```

## Ограничения

- Услуги, цены, примеры работ и контактные данные вымышлены и приведены для демонстрации.
- Для реальной отправки уведомлений нужно настроить SMTP; без него заявки доступны только в базе.
- SQLite подходит для одного экземпляра приложения. Для нескольких реплик и высокой нагрузки потребуется внешняя база.
- Перед публичным запуском нужны полноценная политика конфиденциальности и защита формы от спама.
