"""Core application configuration for the School MIS shell."""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Application shell and dashboard configuration."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
