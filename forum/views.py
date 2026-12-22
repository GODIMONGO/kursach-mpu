"""API форума: ViewSet тем и личных сообщений."""
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, generics, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from forum.filters import TopicFilter
from forum.models import Post, Topic
from forum.serializers import PostSerializer, TopicSerializer


class TopicPagination(PageNumberPagination):
    """Пагинация каталога тем: 10 объектов на страницу."""

    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class CategoryTopicListView(generics.ListAPIView):
    """Темы категории, идентификатор которой передан в URL."""

    serializer_class = TopicSerializer
    pagination_class = TopicPagination
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """Отбирает темы по именованному аргументу пути category_id."""
        return Topic.objects.filter(
            category_id=self.kwargs["category_id"]
        ).order_by("title", "id")


class TopicViewSet(viewsets.ReadOnlyModelViewSet):
    """Каталог тем: чтение для всех, действия pinned и create-posts."""

    pagination_class = TopicPagination
    queryset = Topic.objects.all().order_by("title", "id")
    serializer_class = TopicSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = TopicFilter
    search_fields = ["title"]

    def get_queryset(self):
        """Читает category_name из request.query_params и фильтрует темы."""
        queryset = super().get_queryset()
        category_name = self.request.query_params.get("category_name", "").strip()
        if category_name:
            queryset = queryset.filter(category__name__iexact=category_name)
        return queryset

    @action(methods=["get"], detail=False)
    def pinned(self, request):  # pylint: disable=unused-argument
        """Закреплённые темы (GET /api/topics/pinned/)."""
        queryset = self.filter_queryset(self.get_queryset().filter(pinned=True))
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(
        methods=["post"],
        detail=True,
        url_path="create-posts",
        permission_classes=[permissions.IsAuthenticated],
    )
    def create_posts(self, request, pk=None):  # pylint: disable=unused-argument
        """Публикация сообщения в тему из URL (POST /api/topics/{id}/create-posts/).

        Аргумент pk обязателен в сигнатуре действия DRF, но не используется:
        тема извлекается через self.get_object() с проверками доступа.
        """
        topic = self.get_object()
        serializer = PostSerializer(
            data={"topic": topic.pk, "body": request.data.get("body")}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Личные сообщения текущего пользователя: список, карточка, создание, удаление."""

    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Только сообщения текущего пользователя."""
        return Post.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        """Владельцем нового сообщения становится текущий пользователь."""
        serializer.save(owner=self.request.user)
