from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase, APIClient
from forum.models import Category, Post, Topic

User = get_user_model()

class PostAPITestCase(APITestCase):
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
        # 1. Имитируем вход под Анной 
        self.client.force_authenticate(user=self.anna)

        # 2. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "У меня получилось"}
        response = self.client.post("/api/posts/", payload, format="json")

        # 3. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Post.objects.count(), 1)
        self.assertEqual(Post.objects.get().owner, self.anna)

    def test_closed_topic_rejects_new_post(self):
        # 1. Имитируем вход под Анной 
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
        # 1. Не имитируем вход

        # 2. Отправляем POST-запрос
        payload = {"topic": self.topic.pk, "body": "У меня получилось"}
        response = self.client.post("/api/posts/", payload, format="json")

        # 3. Проверяем ответ сервера и состояние базы
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Post.objects.count(), 0)

    def test_list_posts_returns_only_own(self):
        # 1. Создаём сообщения от Анны и Бориса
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