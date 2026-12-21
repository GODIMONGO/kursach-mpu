# kursach-mpu

Курсовая работа по Django & DRF, 2026 год, 3 семестр.
Вариант 18 — «Онлайн-форум»: участник находит обсуждение в категории и оставляет сообщение.

## Версии

- Python 3.13
- Django 5.2.20
- Django REST Framework 3.18.3
- Полный список зависимостей — `requirements.txt`

## Локальный запуск (venv)

```bash
# 1. Клонировать репозиторий и перейти в папку проекта
git clone <url-репозитория>
cd kursach

# 2. Создать виртуальное окружение и активировать его
python3 -m venv .venv
source .venv/bin/activate

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Применить миграции (создаётся база db.sqlite3)
python manage.py migrate

# 5. Загрузить демо-данные (категории, темы, посты, пользователи)
python manage.py loaddata demo_data

# 6. Запустить сервер разработки
python manage.py runserver
```

После запуска проект доступен по адресу http://127.0.0.1:8000/:

- API каталога тем: http://127.0.0.1:8000/api/topics/
- Админ-панель: http://127.0.0.1:8000/admin/ — суперпользователь создаётся командой `python manage.py createsuperuser`. В демо-данных уже есть пользователи `godimongo` (суперпользователь) и `test123`; пароль от них можно задать заново: `python manage.py changepassword godimongo`

## Запуск в Docker

Требуется установленный Docker. Все команды выполняются из корня проекта.

```bash
# 1. Собрать образ
docker build -t kursach-forum .

# 2. Запустить контейнер (миграции и загрузка демо-данных выполняются автоматически)
docker run -d --name kursach-forum -p 8000:8000 kursach-forum

# 3. Проверить, что сервер поднялся
docker logs kursach-forum
curl http://127.0.0.1:8000/api/topics/
```

Остановка и удаление контейнера:

```bash
docker stop kursach-forum
docker rm kursach-forum
```

База данных SQLite создаётся внутри контейнера при старте (`migrate` + `loaddata demo_data` прописаны в команде запуска в `Dockerfile`), поэтому проект поднимается с нуля одной командой `docker run`.

Если на шаге сборки `pip install` падает с ошибкой DNS (`Failed to resolve 'pypi.org'`) — это проблема сети Docker на конкретной машине; соберите образ командой `docker build --network=host -t kursach-forum .`

## Автотесты

```bash
python manage.py test
```

## Линтер

```bash
.venv/bin/python -m pylint forum config
```

Проверяются пакеты `forum` и `config`, конфигурация — в `.pylintrc`.
