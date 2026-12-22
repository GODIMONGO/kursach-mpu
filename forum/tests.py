"""Автотесты API форума: бизнес-правила, права доступа и действия ViewSet."""
from datetime import UTC, datetime

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from forum.models import Category, Post, Topic

User = get_user_model()

class PostAPITestCase(APITestCase):
    """Сценарии работы с сообщениями, темами и действиями API."""

    def setUp(self):
        self.client = APIClient()
        # Этот метод запускается перед каждым тестом на чистой тестовой БД
        self.anna = User.objects.create_user(username="anna", password="password123")
        self.boris = User.objects.create_user(username="boris", password="password123")
        self.category = Category.objects.create(name="Учёба")
        self.topic = Topic.objects.create(
            title="Вопрос по Django",
            category=self.category,
            is_closed=False,
        )

    def test_create_post_authenticated(self):
        """Валидный POST вошедшего пользователя: 201 и запись с правильным owner."""
        self.client.force_authenticate(user=self.anna)

        # 2. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "У меня получилось"}
        response = self.client.post("/api/posts/", payload, format="json")

        # 3. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().owner, self.anna)

    def test_closed_topic_rejects_new_post(self):
        """Граничный случай: пост до закрытия темы проходит, после — 400."""
        self.client.force_authenticate(user=self.anna)

        # 2. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "У меня получилось"}
        response = self.client.post("/api/posts/", payload, format="json")

        # 3. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().owner, self.anna)

        #4. Закрываем тему
        self.topic.is_closed = True
        self.topic.save()

        #5. Имитируем вход под Борисом
        self.client.force_authenticate(user=self.boris)

        #Get-запрос к теме, чтобы убедиться, что она закрыта
        topic_response = self.client.get(f"/api/topics/{self.topic.pk}/")
        self.assertTrue(topic_response.data["is_closed"])

        #6. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "Попытка написать в закрытую тему"}
        response = self.client.post("/api/posts/", payload, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("topic", response.data)
        self.assertEqual(Post.objects.count(), 1)  # Количество сообщений не увеличилось

        #7. Проверяем, что тему можно прочитать
        topic_response = self.client.get(f"/api/topics/{self.topic.pk}/")
        self.assertEqual(topic_response.status_code, 200)

    def test_create_post_anonymous_forbidden(self):
        """POST без входа: 403 и база не меняется."""

        # 2. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "У меня получилось"}
        response = self.client.post("/api/posts/", payload, format="json")

        # 3. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Post.objects.count(), 0)

    def test_empty_body_rejected(self):
        """Правило 2: body после strip() содержит хотя бы 1 символ."""
        self.client.force_authenticate(user=self.anna)

        # Валидный запрос: текст из одного символа проходит
        response = self.client.post(
            "/api/posts/", {"topic": self.topic.pk, "body": "?"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.count(), 1)

        # Невалидный запрос: пробелы считаются пустым текстом
        response = self.client.post(
            "/api/posts/", {"topic": self.topic.pk, "body": "   "}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("body", response.data)
        self.assertEqual(Post.objects.count(), 1)  # Лишняя запись не появилась

    def test_body_longer_than_2000_rejected(self):
        """Правило 3: длина body не превышает 2000 символов."""
        self.client.force_authenticate(user=self.anna)

        # Валидный запрос: ровно 2000 символов проходит
        response = self.client.post(
            "/api/posts/", {"topic": self.topic.pk, "body": "а" * 2000}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.count(), 1)

        # Невалидный запрос: 2001 символ
        response = self.client.post(
            "/api/posts/", {"topic": self.topic.pk, "body": "а" * 2001}, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("body", response.data)
        self.assertEqual(Post.objects.count(), 1)  # Лишняя запись не появилась

    def test_pinned_action_returns_only_pinned(self):
        """В выдаче GET /api/topics/pinned/ только закреплённые темы."""
        pinned_topic = Topic.objects.create(
            title="Важная закреплённая тема", category=self.category, pinned=True
        )

        response = self.client.get("/api/topics/pinned/")

        self.assertEqual(response.status_code, 200)
        ids = [t["id"] for t in response.data["results"]]
        self.assertIn(pinned_topic.pk, ids)  # Подходящая тема есть в выдаче
        self.assertNotIn(self.topic.pk, ids)  # Обычная тема отсеклась
        for t in response.data["results"]:
            self.assertTrue(t["pinned"])

    def test_create_posts_action(self):
        """Действие create-posts: права доступа, связь с темой из URL, общая валидация."""
        url = f"/api/topics/{self.topic.pk}/create-posts/"

        # Без входа доступ закрыт, запись не создаётся
        response = self.client.post(url, {"body": "Пост без входа"}, format="json")
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Post.objects.count(), 0)

        # Вошедший пользователь публикует сообщение
        self.client.force_authenticate(user=self.boris)
        response = self.client.post(url, {"body": "Пост через action"}, format="json")
        self.assertEqual(response.status_code, 201)
        post = Post.objects.get()
        self.assertEqual(post.topic, self.topic)  # Тема взята из URL
        self.assertEqual(post.owner, self.boris)  # Владелец — текущий пользователь

        # Общая валидация: пустой body отклоняется без записи в базу
        response = self.client.post(url, {"body": ""}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Post.objects.count(), 1)

        # Общая валидация: закрытая тема отклоняется
        self.topic.is_closed = True
        self.topic.save()
        response = self.client.post(url, {"body": "В закрытую тему"}, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Post.objects.count(), 1)

    def test_list_posts_returns_only_own(self):
        """GET /api/posts/ отдаёт только сообщения текущего пользователя."""
        Post.objects.create(topic=self.topic, owner=self.anna, body="Сообщение от Анны")
        Post.objects.create(topic=self.topic, owner=self.boris, body="Сообщение от Бориса")

        # 2. Имитируем вход под Анной
        self.client.force_authenticate(user=self.anna)

        # 3. Отправляем GET-запрос
        response = self.client.get("/api/posts/")

        # 4. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["owner"], self.anna.pk)

        #в базе остаются обе
        self.assertEqual(Post.objects.count(), 2)


class FilteringAPITestCase(APITestCase):
    """Проверка механизмов фильтрации из пункта 17."""

    def setUp(self):
        self.study = Category.objects.create(name="Учеба")
        self.practice = Category.objects.create(name="Практика")
        self.study_topic = Topic.objects.create(
            title="Вопрос по Django",
            category=self.study,
            pinned=True,
            moderated=True,
            created_at=datetime(2031, 1, 1, tzinfo=UTC),
        )
        self.practice_topic = Topic.objects.create(
            title="Базы данных",
            category=self.practice,
            moderated=True,
            created_at=datetime(2029, 1, 1, tzinfo=UTC),
        )
        self.closed_topic = Topic.objects.create(
            title="Закрытая тема",
            category=self.practice,
            is_closed=True,
            pinned=True,
            created_at=datetime(2031, 1, 1, tzinfo=UTC),
        )
        self.old_topic = Topic.objects.create(
            title="Старая тема",
            category=self.study,
            created_at=datetime(2020, 1, 1, tzinfo=UTC),
        )

    def assert_topics(self, response, expected_topics):
        """Сравнивает статус, количество и IDs тем без учёта порядка."""
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], len(expected_topics))
        actual_ids = {topic["id"] for topic in response.data["results"]}
        expected_ids = {topic.pk for topic in expected_topics}
        self.assertEqual(actual_ids, expected_ids)

    def test_named_path_argument_filters_category_topics(self):
        """category_id из пути оставляет темы только выбранной категории."""
        response = self.client.get(f"/api/categories/{self.practice.pk}/topics/")

        self.assert_topics(response, (self.practice_topic, self.closed_topic))

    def test_filterset_filters(self):
        """DjangoFilterBackend применяет все поля TopicFilter."""
        cases = [
            (
                f"/api/topics/?category={self.practice.pk}",
                (self.practice_topic, self.closed_topic),
            ),
            ("/api/topics/?pinned=true", (self.study_topic, self.closed_topic)),
            ("/api/topics/?since=2030-01-01", (self.study_topic, self.closed_topic)),
            ("/api/topics/?moderated=true", (self.study_topic, self.practice_topic)),
            (
                "/api/topics/?is_closed=false",
                (self.study_topic, self.practice_topic, self.old_topic),
            ),
            (
                f"/api/topics/?category={self.practice.pk}&pinned=true",
                (self.closed_topic,),
            ),
            ("/api/topics/?category=999999", ()),
        ]

        for url, expected_topics in cases:
            with self.subTest(url=url):
                self.assert_topics(self.client.get(url), expected_topics)

    def test_query_params_filter_by_category_name(self):
        """GET /api/topics/?category_name=Практика читает параметр вручную."""
        response = self.client.get("/api/topics/", {"category_name": "Практика"})

        self.assert_topics(response, (self.practice_topic, self.closed_topic))
