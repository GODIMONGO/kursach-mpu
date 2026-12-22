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
git clone https://github.com/GODIMONGO/kursach-mpu.git
cd kursach-mpu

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

После запуска API и админ-панель доступны по адресам:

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

## Четыре способа фильтрации (п. 17)

Все результаты ниже получены реальными запросами к демо-данным `demo_data`. В списках тем записи находятся в поле `results`.

### 1. Именованный аргумент пути

Маршрут `api/categories/<int:category_id>/topics/` в `config/urls.py` передаёт `category_id` в `CategoryTopicListView.get_queryset()` (`forum/views.py`).

- **Адрес:** `GET /api/categories/2/topics/`.
- **Результат:** 4 темы категории «Практика», включая закрытую: `#4 «Авторизация в DRF»`, `#5 «Базы данных и SQLite»`, `#6 «Деплой в Docker»`, `#7 «Запросы с Q-объектами»`.

### 2. DjangoFilterBackend с FilterSet

`TopicViewSet` подключает `DjangoFilterBackend`, а условия отбора описаны в классе `TopicFilter` (`forum/filters.py`).

| Адрес | Какие записи возвращает |
|---|---|
| `GET /api/topics/?category=2` | Темы `#4`, `#5`, `#6`, `#7` категории «Практика», включая закрытую `#6`. |
| `GET /api/topics/?pinned=true` | Закреплённые `#4 «Авторизация в DRF»`, `#2 «Вопрос по Django»`, `#7 «Запросы с Q-объектами»`. |
| `GET /api/topics/?since=2030-01-01` | Созданные не раньше указанной даты: `#4 «Авторизация в DRF»`, `#6 «Деплой в Docker»`. |
| `GET /api/topics/?moderated=true` | Прошедшие модерацию `#2`, `#4`, `#5`, `#6`, `#12 «Ошибка после миграций»`, `#13 «Сборка проекта»`. |
| `GET /api/topics/?is_closed=false` | 10 открытых тем с ID `1, 2, 4, 5, 7, 8, 9, 10, 11, 13`; закрытые `#3`, `#6`, `#12` исключены. |
| `GET /api/topics/?category=2&pinned=true` | Комбинация условий: только `#4 «Авторизация в DRF»` и `#7 «Запросы с Q-объектами»`. |
| `GET /api/topics/?category=999` | Пустой ответ: `200 OK`, `count: 0`, `results: []`. |

### 3. Параметр из request.query_params

`TopicViewSet.get_queryset()` вручную читает `category_name` из `request.query_params` и отбирает темы по названию категории.

- **Адрес:** `GET /api/topics/?category_name=Практика`.
- **Результат:** все темы `#4`, `#5`, `#6`, `#7` категории «Практика»; темы категории «Учеба» не возвращаются.

То же обращение через `curl` с автоматическим кодированием кириллицы:

```bash
curl --get --data-urlencode "category_name=Практика" \
  http://127.0.0.1:8000/api/topics/
```

### 4. Отбор по request.user

`PostViewSet.get_queryset()` оставляет только записи с `owner=self.request.user`.

- **Адрес:** `GET /api/posts/`; перед запросом нужно войти через `http://127.0.0.1:8000/api-auth/login/`.
- **Для `godimongo`:** возвращаются его посты `#1` (тема 1), `#3` (тема 2) и `#5` (тема 4).
- **Для `test123`:** возвращается только его пост `#4` (тема 2); чужие посты не попадают в выдачу.
- **Без входа:** `403 Forbidden`.

## Автотесты

```bash
python manage.py test
```

## Линтер

```bash
.venv/bin/python -m pylint forum config
```

Проверяются пакеты `forum` и `config`, конфигурация — в `.pylintrc`.
