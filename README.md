# Flask Site Example

Небольшой учебный сайт веб-студии MySite на Flask: три страницы, общий шаблон, фрагменты шаблонов и статические файлы. Интерфейс построен на семантической разметке и CSS Grid и адаптирован под планшеты и смартфоны. Это демонстрационный проект: услуги, цены, проекты и контакты вымышлены, а формы входа, голосования и поиска отключены и помечены как демонстрационные.

## Стек

- Python 3.12
- Flask 3.1.3
- gunicorn 27.0.1
- pytest 9.2.0

## Локальный запуск

```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

Приложение будет доступно по адресу <http://127.0.0.1:5000>.

### Переменные окружения

| Переменная | Назначение | По умолчанию |
| --- | --- | --- |
| `FLASK_DEBUG` | Включает отладчик при значении `1` | отключён |
| `FLASK_RUN_HOST` | Адрес локального сервера | `127.0.0.1` |
| `FLASK_RUN_PORT` | Порт локального сервера | `5000` |

Включать отладчик допустимо только на локальной машине:

```bash
FLASK_DEBUG=1 python main.py
```

В production-режиме через gunicorn эти переменные не используются.

## Тесты

```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Production-запуск

```bash
gunicorn --bind 0.0.0.0:8000 --workers 2 main:app
```

## Docker

```bash
docker build -t flask-site-example .
docker run --rm -p 8000:8000 flask-site-example
```

Контейнер слушает порт `8000`, работает от непривилегированного пользователя `appuser` и содержит healthcheck для `/`.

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
├── app.py                 # экземпляр Flask
├── main.py                # маршруты и локальный запуск
├── requirements.in        # прямые runtime-зависимости
├── requirements.txt       # закреплённые runtime-зависимости
├── requirements-dev.in    # прямые dev-зависимости
├── requirements-dev.txt   # закреплённые dev-зависимости
├── tests/                 # тесты через test_client
├── templates/             # Jinja-шаблоны
├── static/                # CSS и изображения
├── Dockerfile
└── pytest.ini
```

## Ограничения

- Услуги, цены, примеры работ и контактные данные вымышлены и приведены для демонстрации.
- Формы входа, голосования и поиска не подключены к серверной логике.
