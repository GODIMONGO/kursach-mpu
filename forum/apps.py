"""Конфигурация приложения forum."""
from django.apps import AppConfig


class ForumConfig(AppConfig):
    """Настройки приложения форума."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'forum'
