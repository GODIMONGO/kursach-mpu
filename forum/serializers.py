from rest_framework import serializers
from tomlkit import value
from forum.models import Post, Topic


class TopicSerializer(serializers.ModelSerializer):
    #темы форума

    class Meta:
        model = Topic
        fields = [
            "id",
            "title",
            "category",
            "is_closed",
            "pinned",
            "created_at",
            "moderated",
        ]


class PostSerializer(serializers.ModelSerializer):
    #сообщения в теме

    class Meta:
        model = Post
        fields = ["id", "topic", "owner", "body"]
        read_only_fields = ["owner"]

    #Проверка не закрыта ли тема для новых сообщений
    def validate_topic(self, value):
        if value.is_closed:
            raise serializers.ValidationError("This topic is closed for new posts.")
        return value
