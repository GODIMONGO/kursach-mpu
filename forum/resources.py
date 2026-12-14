from import_export import fields, resources, widgets
from forum.models import Topic


class TopicResource(resources.ModelResource):
    id = fields.Field(attribute="id", column_name="ID", widget=widgets.IntegerWidget())
    category_name = fields.Field(column_name="Категория")
    title = fields.Field(attribute="title", column_name="Заголовок темы")
    status = fields.Field(column_name="Статус")
    created_at_formatted = fields.Field(column_name="Дата создания")

    class Meta:
        model = Topic
        fields = ("id", "category_name", "title", "status", "created_at_formatted")
        export_order = ("id", "category_name", "title", "status", "created_at_formatted")

    def dehydrate_category_name(self, topic): #Выводим название категории
        return topic.category.name

    def dehydrate_status(self, topic): #Выводим статус темы
        parts = ["Закрыта" if topic.is_closed else "Открыта"]
        if topic.pinned:
            parts.append("закреплена")
        parts.append("прошла модерацию" if topic.moderated else "на модерации")
        return ", ".join(parts)

    def dehydrate_created_at_formatted(self, topic): #Выводим отформатированную дату создания
        return topic.created_at.strftime("%d.%m.%Y")