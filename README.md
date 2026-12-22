# kursach-mpu

Курсовая работа по Django & DRF, 2026 год, 3 семестр.
Вариант 18 — «Онлайн-форум»: участник находит обсуждение в категории и оставляет сообщение.
Студент: Макурин Дмитрий Андреевич, группа 251-321. Заявляемая оценка: «5» (пункты 1–17).

Ссылка на репозиторий: https://github.com/GODIMONGO/kursach-mpu

## Версии

- Python 3.13
- Django 5.2.20
- Django REST Framework 3.18.3
- Полный список зависимостей — `requirements.txt`

## Демо-аккаунты (создаются фикстурой `demo_data`)

Только для локальной проверки проекта:

| Логин | Пароль | Роль |
|---|---|---|
| `godimongo` | `test123` | Суперпользователь (админка `/admin/`, модерация, экспорт Excel) |
| `test123` | `test123` | Обычный участник (публикация и удаление своих сообщений) |

Вход в API — через форму DRF: http://127.0.0.1:8000/api-auth/login/
Вход в админ-панель — http://127.0.0.1:8000/admin/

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

# 5. Загрузить демо-данные (13 тем в 2 категориях, сообщения, пользователи)
python manage.py loaddata demo_data

# 6. Запустить сервер разработки
python manage.py runserver
```

После запуска API и админ-панель доступны по адресам:

- API каталога тем: http://127.0.0.1:8000/api/topics/
- Личные сообщения: http://127.0.0.1:8000/api/posts/
- Форма входа DRF: http://127.0.0.1:8000/api-auth/login/
- Админ-панель: http://127.0.0.1:8000/admin/

Суперпользователя можно создать командой `python manage.py createsuperuser`, а обычных участников — в админ-панели на странице http://127.0.0.1:8000/admin/auth/user/add/ под учётной записью суперпользователя. Сменить пароль существующего пользователя: `python manage.py changepassword godimongo`.

## Запуск в Docker

Требуется установленный Docker. Все команды выполняются из корня проекта.

```bash
# 1. Собрать образ
docker build -t kursach-forum .

# 2. Запустить контейнер (миграции и загрузка демо-данных выполняются автоматически)
docker run -d --name kursach-forum -p 8000:8000 kursach-forum

# 3. Подождать несколько секунд и проверить, что сервер поднялся
docker logs kursach-forum
curl http://127.0.0.1:8000/api/topics/
```

Остановка и удаление контейнера:

```bash
docker stop kursach-forum
docker rm kursach-forum
```

База данных SQLite создаётся внутри контейнера при старте (`migrate` + `loaddata demo_data` прописаны в команде запуска в `Dockerfile`), поэтому проект поднимается с нуля одной командой `docker run`. Демо-аккаунты внутри контейнера те же: `godimongo` / `test123` и `test123` / `test123`.

Если на шаге сборки `pip install` падает с ошибкой DNS (`Failed to resolve 'pypi.org'`) — это проблема сети Docker на конкретной машине; соберите образ командой `docker build --network=host -t kursach-forum .`

## Автотесты

```bash
python manage.py test
```

## Линтер

```bash
.venv/bin/python -m pylint forum config
```

Проверяются пакеты `forum` и `config`, конфигурация — в `.pylintrc` (исключены только `migrations/` и `manage.py`). Текущая оценка — **10.00/10**.

## Два примера запросов (успех и ошибка бизнес-правила)

Оба запроса выполняются **после входа** (в браузере откройте http://127.0.0.1:8000/api-auth/login/ и войдите как `test123` / `test123`, затем откройте http://127.0.0.1:8000/api/posts/ и отправьте JSON через форму «Raw data» или «Data» на странице DRF). Без входа `POST /api/posts/` вернёт `403 Forbidden`.

### 1. Успешное создание сообщения в открытую тему

- **Метод и адрес:** `POST /api/posts/`
- **Тело запроса (JSON):**

  ```json
  {"topic": 2, "body": "У меня получилось"}
  ```

  (`topic: 2` — открытая тема «Вопрос по Django» из демо-данных.)
- **Ожидаемый ответ:** `201 Created`, поле `owner` проставляется сервером равным текущему пользователю:

  ```json
  {"id": 10, "topic": 2, "owner": 2, "body": "У меня получилось"}
  ```

  (значение `id` может отличаться — это номер вновь созданной записи.)

### 2. Нарушение бизнес-правила: сообщение в закрытую тему

- **Метод и адрес:** `POST /api/posts/`
- **Тело запроса (JSON):**

  ```json
  {"topic": 3, "body": "Попытка написать в закрытую тему"}
  ```

  (`topic: 3` — закрытая тема «Вопрос по Django» с `is_closed=true` из демо-данных.)
- **Ожидаемый ответ:** `400 Bad Request`, запись в БД не создаётся, прежние сообщения остаются:

  ```json
  {"topic": ["This topic is closed for new posts."]}
  ```

Дополнительно можно проверить правила текста: `{"topic": 2, "body": "   "}` → `400 Bad Request` с ошибкой `body: ["Это поле не может быть пустым."]`; строка длиной 2001 символ → `400 Bad Request` с ошибкой `body: ["Текст сообщения не должен превышать 2000 символов."]`.

Проверка через терминал без браузера (воспроизводимый скрипт в тестовом клиенте Django):

```bash
python manage.py shell -c '
from django.test import Client
from django.contrib.auth.models import User
c = Client(SERVER_NAME="127.0.0.1")
c.force_login(User.objects.get(username="test123"))
r = c.post("/api/posts/", {"topic": 2, "body": "У меня получилось"}, content_type="application/json")
print(r.status_code, r.json())
r = c.post("/api/posts/", {"topic": 3, "body": "В закрытую тему"}, content_type="application/json")
print(r.status_code, r.json())
'
```

## Четыре способа фильтрации (п. 17)

Все результаты ниже получены реальными запросами к демо-данным `demo_data`. В списках тем записи находятся в поле `results`.

### 1. Именованный аргумент пути

Маршрут `api/categories/<int:category_id>/topics/` в `config/urls.py:28` передаёт `category_id` в `CategoryTopicListView.get_queryset()` (`forum/views.py:27`).

- **Адрес:** `GET /api/categories/2/topics/`.
- **Результат:** 4 темы категории «Практика», включая закрытую: `#4 «Авторизация в DRF»`, `#5 «Базы данных и SQLite»`, `#6 «Деплой в Docker»`, `#7 «Запросы с Q-объектами»` (`count: 4`).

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
- **Результат:** все темы `#4`, `#5`, `#6`, `#7` категории «Практика» (`count: 4`); темы категории «Учеба» не возвращаются.

То же обращение через `curl` с автоматическим кодированием кириллицы:

```bash
curl --get --data-urlencode "category_name=Практика" \
  http://127.0.0.1:8000/api/topics/
```

### 4. Отбор по request.user

`PostViewSet.get_queryset()` оставляет только записи с `owner=self.request.user`.

- **Адрес:** `GET /api/posts/`; перед запросом нужно войти через `http://127.0.0.1:8000/api-auth/login/`.
- **Для `godimongo`:** возвращаются его посты `#1` (тема 1), `#3` (тема 2) и `#5` (тема 4) — 3 записи.
- **Для `test123`:** возвращается только его пост `#4` (тема 2) — 1 запись; чужие посты не попадают в выдачу.
- **Без входа:** `403 Forbidden`.

## Быстрая проверка пунктов на «5»

Перед проверкой выполните локальный запуск с `loaddata demo_data` (или поднимите проект в Docker — адреса те же).

### Пункты 15–17

- **П. 15 — линтер:** `.venv/bin/python -m pylint forum config` → оценка `10.00/10`.
- **П. 16 — Docker:** `docker build -t kursach-forum .` и `docker run -d --name kursach-forum -p 8000:8000 kursach-forum` → `GET http://127.0.0.1:8000/api/topics/` возвращает `200 OK` (`count: 13` на чистом контейнере).
- **П. 17 — четыре способа фильтрации:** адреса и результаты приведены в разделе «Четыре способа фильтрации (п. 17)» выше:
  1. `GET /api/categories/2/topics/` → темы `4, 5, 6, 7`.
  2. `GET /api/topics/?category=2`, `?pinned=true`, `?since=2030-01-01`, `?moderated=true`, `?is_closed=false` → `DjangoFilterBackend` + `TopicFilter`.
  3. `GET /api/topics/?category_name=Практика` → чтение `request.query_params`.
  4. `GET /api/posts/` после входа как `godimongo` (3 поста) или `test123` (1 пост) → отбор по `request.user`.

### Пункты 1–14 (быстрая проверка)

- **П. 1.1–1.3 (каталог и личные сообщения):**
  - без входа: `GET /api/topics/` → `200`, `GET /api/topics/2/` → `200`, `GET /api/topics/9999/` → `404`, `GET /api/posts/` → `403`;
  - войти как `test123` на `/api-auth/login/`: `GET /api/posts/` → только посты `test123`, `DELETE /api/posts/4/` → `204` (после удаления вернуть фикстуру: `python manage.py loaddata demo_data`).
- **П. 2.1–2.2 (правило и тесты):** `python manage.py test` → 11 тестов проходят.
- **П. 3 (пагинация):** `GET /api/topics/` → 10 тем в `results` (`count: 13`, есть `next`); `GET /api/topics/?page=2` → оставшиеся 3 темы.
- **П. 4 (пять фильтров):** ссылки из таблицы в п. 17 выше (`?category=2`, `?pinned=true`, `?since=2030-01-01`, `?moderated=true`, `?is_closed=false`, комбинация и `?category=999`).
- **П. 5 (поиск):** `GET /api/topics/?search=python` → находит `#1 «Python для начинающих»` (1 тема), остальные 12 тем отсутствуют. Для латинского совпадения также `GET /api/topics/?search=django` → 2 темы (`#2`, `#3`).
- **П. 6 и 13 (`@action`):**
  - `GET /api/topics/pinned/` (без входа) → темы `#4`, `#2`, `#7`, у всех `pinned: true`;
  - для `POST /api/topics/7/create-posts/` (у действия только метод POST, поэтому GET в браузере вернёт 405 — проверяем из терминала):

    ```bash
    python manage.py shell -c '
    from django.test import Client
    from django.contrib.auth.models import User
    anon = Client(SERVER_NAME="127.0.0.1")
    print("без входа:", anon.post("/api/topics/7/create-posts/", {"body": "Тест"}, content_type="application/json").status_code)
    c = Client(SERVER_NAME="127.0.0.1")
    c.force_login(User.objects.get(username="test123"))
    ok = c.post("/api/topics/7/create-posts/", {"body": "Пост через action"}, content_type="application/json")
    bad = c.post("/api/topics/7/create-posts/", {"body": "   "}, content_type="application/json")
    print("валидный:", ok.status_code, ok.json())
    print("пустой body:", bad.status_code, bad.json())
    '
    ```

    Ожидаемый вывод: без входа `403`; валидный `201` с `topic: 7` и `owner: 2` (id `test123`); пустой `body` — `400` с ошибкой `body`, лишняя запись в БД не появляется.
- **П. 7 (история):** войти в админку как `godimongo` (`http://127.0.0.1:8000/admin/`), открыть «Темы» → `#4 «Авторизация в DRF»`, поменять заголовок или флаг «Прошла модерацию» и сохранить → кнопка «История» в правом верхнем углу показывает запись изменения со старым и новым значением (раздел «Изменение истории»).
- **П. 8 и 14 (Excel):** в админке «Темы» → кнопка «Экспорт» → выбрать `xlsx` → скачивается файл с колонками `ID, Категория, Заголовок темы, Статус, Дата создания`. Для сценария очереди модерации сначала применить справа фильтр «Прошла модерацию: Нет» и нажать «Экспорт» — в файл попадут только непроверенные темы. Образец файла лежит в корне репозитория: `topic_export_demo.xlsx`.
- **П. 9 (админка):** http://127.0.0.1:8000/admin/forum/topic/ — колонки `list_display` с числом сообщений, редактирование `list_editable` прямо в списке, `list_filter`, поиск `search_fields`, группировка полей `fieldsets`, инлайн `PostInline` внутри темы.
- **П. 11 (Q-запросы):** `python manage.py shell < demo_q_queries.py` → вывод SQL обоих запросов и таблица по каждой теме категории «Учеба» с пометкой «ДА/нет» в колонке «в выдаче».
