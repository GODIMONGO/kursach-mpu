from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from forum.filters import TopicFilter
from forum.models import Post, Topic
from forum.serializers import PostSerializer, TopicSerializer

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
    
    @action(methods=["get"], detail=False)
    def pinned(self, request):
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
    def create_posts(self, request, pk=None):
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
    #Сообщения текущего пользователя: GET, POST и DELETE только своих записей.

    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]
    #получение постов пользователем
    def get_queryset(self):
        return Post.objects.filter(owner=self.request.user)
    # подстановка пользователя в поле owner при создании поста
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
