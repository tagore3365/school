"""Student Management application configuration."""

from django.apps import AppConfig


class StudentsConfig(AppConfig):
    """Configure the Student Management module."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.students"
    verbose_name = "Student Management"
