"""Django Admin registrations for Student Management."""

from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    """Admin configuration for student records."""

    list_display = (
        "admission_number",
        "roll_number",
        "student_name",
        "father_name",
        "academic_session",
        "school_class",
        "section",
        "gender",
        "mobile_number",
        "status",
    )
    list_filter = ("academic_session", "school_class", "section", "gender", "status")
    search_fields = ("admission_number", "student_name", "father_name")
    ordering = ("school_class__display_order", "section__section_name", "roll_number")
    readonly_fields = ("created_at", "updated_at")
