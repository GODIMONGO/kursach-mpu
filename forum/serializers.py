from rest_framework import serializers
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
