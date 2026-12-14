from django.conf import settings
from django.db import models
from django.utils import timezone
from simple_history.models import HistoricalRecords

class Category(models.Model):
    #Категории тем форума

    name = models.CharField("Название", max_length=100)

    class Meta:
        verbose_name = "Категория" #единственное число
        verbose_name_plural = "Категории" #множественное число
        ordering = ["id"]

    def __str__(self) -> str:
        return self.name


class Topic(models.Model):
    #Тема форума
    history = HistoricalRecords()
    title = models.CharField("Заголовок", max_length=200)
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="topics",
        verbose_name="Категория",
    ) #Связка с категориями
    is_closed = models.BooleanField("Тема закрыта", default=False)
    pinned = models.BooleanField("Закреплена", default=False)
    created_at = models.DateTimeField("Дата создания", default=timezone.now)
    moderated = models.BooleanField("Прошла модерацию", default=False)

    class Meta:
        verbose_name = "Тема"
        verbose_name_plural = "Темы"
        ordering = ["id"]

    def __str__(self) -> str:
        return self.title


class Post(models.Model):
    #Сообщение пользователя в теме

    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Тема",
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Автор",
    )
    body = models.TextField("Текст сообщения")

    class Meta:
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
        ordering = ["id"]

    def __str__(self) -> str:
        return f"Пост #{self.pk} от {self.owner} в «{self.topic}»"
