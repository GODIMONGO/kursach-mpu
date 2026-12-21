"""Ресурс экспорта тем в Excel с кастомизацией колонок."""
from import_export import fields, resources, widgets
from forum.models import Topic


class TopicResource(resources.ModelResource):
    """Выгрузка тем: русские заголовки, категория и статус словами, дата ДД.ММ.ГГГГ."""

    id = fields.Field(attribute="id", column_name="ID", widget=widgets.IntegerWidget())
    category_name = fields.Field(column_name="Категория")
    title = fields.Field(attribute="title", column_name="Заголовок темы")
    status = fields.Field(column_name="Статус")
    created_at_formatted = fields.Field(column_name="Дата создания")

    class Meta:
        """Состав и порядок колонок экспорта."""

        model = Topic
        fields = ("id", "category_name", "title", "status", "created_at_formatted")
        export_order = ("id", "category_name", "title", "status", "created_at_formatted")

    def dehydrate_category_name(self, topic):
        """Название категории вместо числового category_id."""
        return topic.category.name

    def dehydrate_status(self, topic):
        """Читаемый статус из трёх булевых флагов темы."""
        parts = ["Закрыта" if topic.is_closed else "Открыта"]
        if topic.pinned:
            parts.append("закреплена")
        parts.append("прошла модерацию" if topic.moderated else "на модерации")
        return ", ".join(parts)

    def dehydrate_created_at_formatted(self, topic):
        """Дата создания в формате ДД.ММ.ГГГГ."""
        return topic.created_at.strftime("%d.%m.%Y")
