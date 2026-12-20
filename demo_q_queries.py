from datetime import timedelta

from django.db.models import Q
from django.utils import timezone

from forum.models import Category, Topic

CATEGORY_NAME = "Учеба"
RECENT_DAYS = 7

category = Category.objects.get(name=CATEGORY_NAME)
recent_from = timezone.now() - timedelta(days=RECENT_DAYS)

query_1 = Q(category=category) & (
    Q(pinned=True) | Q(created_at__gte=recent_from)
) & ~Q(is_closed=True)

query_2 = Q(category=category) & (
    Q(pinned=True) | Q(is_closed=False)
) & ~Q(moderated=False)


def show(title, condition):
    print(f"\n=== {title} ===")
    print("SQL:", Topic.objects.filter(condition).query)
    topics = (
        Topic.objects.filter(category=category)
        .order_by("id")
    )
    in_result = set(Topic.objects.filter(condition).values_list("id", flat=True))
    print(f"{'id':>3} | {'закреплена':^10} | {'закрыта':^8} | {'модерация':^10} | {'создана':^10} | в выдаче")
    for t in topics:
        print(
            f"{t.id:>3} | {str(t.pinned):^10} | {str(t.is_closed):^8} | "
            f"{str(t.moderated):^10} | {t.created_at:%Y-%m-%d} | {'ДА' if t.id in in_result else 'нет'}"
        )


show(
    f"Запрос 1. Закреплённые или созданные за последние "
    f"{RECENT_DAYS} дней темы категории «{CATEGORY_NAME}», кроме закрытых",
    query_1,
)
show(
    f"Запрос 2. Закреплённые или открытые темы категории «{CATEGORY_NAME}», "
    "кроме ожидающих модерации",
    query_2,
)
