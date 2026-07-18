"""URL routes for Student Management."""

from django.urls import path

from apps.core.views import ComingSoonView

from .views import (
    EpunjabImportView,
    StudentCreateView,
    StudentDeleteView,
    StudentDetailView,
    StudentListView,
    StudentUpdateView,
)

app_name = "students"

urlpatterns = [
    path("", StudentListView.as_view(), name="student_list"),
    path("add/", StudentCreateView.as_view(), name="student_add"),
    path("entry/", StudentCreateView.as_view(), name="student_entry"),
    path("import/epunjab/", EpunjabImportView.as_view(), name="epunjab_import"),
    path("<int:idn>/", StudentDetailView.as_view(), name="student_detail"),
    path("<int:idn>/edit/", StudentUpdateView.as_view(), name="student_edit"),
    path("<int:idn>/delete/", StudentDeleteView.as_view(), name="student_delete"),
    path("bulk-import/", ComingSoonView.as_view(extra_context={"page_title": "Bulk Import"}), name="bulk_import"),
    path("promotion/", ComingSoonView.as_view(extra_context={"page_title": "Student Promotion"}), name="student_promotion"),
    path("photos/", ComingSoonView.as_view(extra_context={"page_title": "Student Photos"}), name="student_photos"),
]
