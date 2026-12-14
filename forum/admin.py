from django.contrib import admin
from forum.models import Category, Post, Topic
from import_export.admin import ImportExportModelAdmin
from forum.resources import TopicResource

admin.site.register(Category)
admin.site.register(Post)

@admin.register(Topic)
class TopicAdmin(ImportExportModelAdmin):
    resource_classes = [TopicResource]
    list_filter = ("category", "is_closed", "pinned", "moderated")

    def get_export_queryset(self, request):
        return (
            super()
            .get_export_queryset(request)
            .select_related("category")
            .order_by("category__name", "title", "id")
        )