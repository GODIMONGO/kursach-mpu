"""Фильтры каталога тем."""
import django_filters
from forum.models import Topic


class TopicFilter(django_filters.FilterSet):
    """Фильтры списка тем: категория, закрепление, дата создания, модерация, статус."""

    category = django_filters.NumberFilter(field_name="category_id")
    since = django_filters.DateFilter(field_name="created_at", lookup_expr="date__gte")

    class Meta:
        """Модель и набор доступных фильтров."""

        model = Topic
        fields = ["category", "pinned", "moderated", "is_closed", "since"]
