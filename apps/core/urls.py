"""URL routes for the application shell."""

from django.urls import path

from .views import ComingSoonView, DashboardView

app_name = "core"

urlpatterns = [
    path("", DashboardView.as_view(), name="dashboard"),
    path("reports/", ComingSoonView.as_view(extra_context={"page_title": "Reports"}), name="reports"),
    path("settings/", ComingSoonView.as_view(extra_context={"page_title": "Settings"}), name="settings"),
]
