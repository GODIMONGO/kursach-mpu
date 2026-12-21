"""Админ-панель форума: настройки под задачи модератора."""
from django.contrib import admin
from django.db.models import Count
from import_export.admin import ImportExportMixin
from simple_history.admin import SimpleHistoryAdmin
from forum.models import Category, Post, Topic
from forum.resources import TopicResource


class PostInline(admin.TabularInline):
    """Просмотр и редактирование сообщений внутри карточки темы."""

    model = Post
    extra = 0
    fields = ("owner", "body")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Список категорий с количеством тем."""

    list_display = ("id", "name", "topics_count")
    search_fields = ("name",)

    def get_queryset(self, request):
        """Аннотация количества тем для сортировки колонки."""
        return super().get_queryset(request).annotate(topics_total=Count("topics"))

    @admin.display(description="Тем в категории", ordering="topics_total")
    def topics_count(self, obj):
        """Число тем в категории."""
        return obj.topics_total


@admin.register(Topic)
class TopicAdmin(ImportExportMixin, SimpleHistoryAdmin):
    """Темы: модерация, статусы, экспорт в Excel, история изменений."""

    resource_classes = [TopicResource]
    list_display = (
        "id",
        "title",
        "category",
        "posts_count",
        "moderated",
        "pinned",
        "is_closed",
        "created_at",
    )
    list_display_links = ("id", "title")
    list_editable = ("moderated", "pinned", "is_closed")
    list_filter = ("category", "moderated", "is_closed", "pinned")
    search_fields = ("title", "category__name")
    date_hierarchy = "created_at"
    list_select_related = ("category",)
    history_list_display = ["title", "category", "is_closed", "pinned", "moderated"]
    fieldsets = (
        ("Основная информация", {"fields": ("title", "category")}),
        ("Модерация и статусы", {"fields": ("moderated", "pinned", "is_closed")}),
        ("Служебная информация", {"fields": ("created_at",)}),
    )
    inlines = [PostInline]

    def get_queryset(self, request):
        """Аннотация количества сообщений для колонки «Сообщений»."""
        return super().get_queryset(request).annotate(posts_total=Count("posts"))

    @admin.display(description="Сообщений", ordering="posts_total")
    def posts_count(self, obj):
        """Число сообщений в теме."""
        return obj.posts_total

    def get_export_queryset(self, request):
        """Выгрузка отсортирована по категории и заголовку, без лишних запросов."""
        return (
            super()
            .get_export_queryset(request)
            .select_related("category")
            .order_by("category__name", "title", "id")
        )


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Сообщения: поиск по тексту, теме и автору."""

    list_display = ("id", "topic", "owner", "short_body")
    list_filter = ("topic__category", "owner")
    search_fields = ("body", "topic__title", "owner__username")
    list_select_related = ("topic", "owner")

    @admin.display(description="Текст сообщения")
    def short_body(self, obj):
        """Первые 60 символов текста сообщения."""
        return obj.body[:60] + "..." if len(obj.body) > 60 else obj.body
