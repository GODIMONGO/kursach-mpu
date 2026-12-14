from import_export.admin import ImportExportMixin
from simple_history.admin import SimpleHistoryAdmin
from django.contrib import admin
from forum.models import Category, Post, Topic
from forum.resources import TopicResource


@admin.register(Topic)
class TopicAdmin(ImportExportMixin, SimpleHistoryAdmin):
    resource_classes = [TopicResource]
    list_filter = ("category", "is_closed", "pinned", "moderated")
    history_list_display = ["title", "category", "is_closed", "pinned", "moderated"]

    def get_export_queryset(self, request):
        return (
            super()
            .get_export_queryset(request)
            .select_related("category")
            .order_by("category__name", "title", "id")
        )

admin.site.register(Category)
admin.site.register(Post)