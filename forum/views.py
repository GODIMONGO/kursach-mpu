from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, permissions, viewsets, mixins, permissions, viewsets, filters
from forum.filters import TopicFilter
from forum.models import Post, Topic
from forum.serializers import PostSerializer, TopicSerializer
from rest_framework.pagination import PageNumberPagination

class TopicPagination(PageNumberPagination):
    page_size = 10  
    page_size_query_param = 'page_size'  # Параметр для изменения количества элементов на странице
    max_page_size = 100  # Максимальное количество элементов на странице

class TopicViewSet(viewsets.ReadOnlyModelViewSet):
    pagination_class = TopicPagination
    queryset = Topic.objects.all().order_by("title", "id")
    serializer_class = TopicSerializer #выбираем то что нам нужно
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_class = TopicFilter
    search_fields = ["title"]


class PostViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    #Сообщения текущего пользователя: GET, POST и DELETE только своих записей.

    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    #получение постов пользователем
    def get_queryset(self):
        return Post.objects.filter(owner=self.request.user)
    # подстановка пользователя в поле owner при создании поста
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
