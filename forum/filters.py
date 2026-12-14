import django_filters
from forum.models import Topic


class TopicFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="category_id")
    since = django_filters.DateFilter(field_name="created_at", lookup_expr="date__gte")

    class Meta:
        model = Topic
        fields = ["category", "pinned", "moderated", "is_closed", "since"]
