from rest_framework import mixins, permissions, viewsets
from forum.models import Post, Topic
from forum.serializers import PostSerializer, TopicSerializer


class TopicViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = Topic.objects.all() #заготовка
    serializer_class = TopicSerializer #выбираем то что нам нужно
    permission_classes = [permissions.AllowAny]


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
