"""Сериализаторы моделей форума."""
from rest_framework import serializers
from forum.models import Post, Topic


class TopicSerializer(serializers.ModelSerializer):
    """Сериализатор тем форума."""

    class Meta:
        """Поля тем, отдаваемые API."""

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
    """Сериализатор сообщений с общей валидацией бизнес-правил."""

    class Meta:
        """Поля сообщения; владелец задаётся сервером и только для чтения."""

        model = Post
        fields = ["id", "topic", "owner", "body"]
        read_only_fields = ["owner"]

    def validate_topic(self, value):
        """Правило 1: писать можно только в открытую тему."""
        if value.is_closed:
            raise serializers.ValidationError("This topic is closed for new posts.")
        return value

    def validate_body(self, value):
        """Правила 2 и 3: текст не пуст после strip() и не длиннее 2000 символов."""
        if not value.strip():
            raise serializers.ValidationError("Текст сообщения не может быть пустым.")
        if len(value) > 2000:
            raise serializers.ValidationError(
                "Текст сообщения не должен превышать 2000 символов."
            )
        return value
