"""URL configuration for the School MIS project."""

from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("students/", include("apps.students.urls")),
    path("", include("apps.core.urls")),
]
