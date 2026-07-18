"""Django Admin registrations for Academic Master models."""

from django.contrib import admin

from .models import AcademicSession, Class, Section


@admin.register(AcademicSession)
class AcademicSessionAdmin(admin.ModelAdmin):
    """Admin configuration for academic sessions."""

    list_display = ("session_name", "start_date", "end_date", "active")
    list_filter = ("active",)
    search_fields = ("session_name",)


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    """Admin configuration for classes."""

    list_display = ("class_name", "display_order")
    list_editable = ("display_order",)
    search_fields = ("class_name",)


@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    """Admin configuration for sections."""

    list_display = ("section_name",)
    search_fields = ("section_name",)
