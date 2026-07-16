"""Academic Master application configuration."""

from django.apps import AppConfig


class AcademicsConfig(AppConfig):
    """Configure Academic Master data such as sessions, classes, and sections."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.academics"
    verbose_name = "Academic Master"
