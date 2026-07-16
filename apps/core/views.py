"""Class-based views for the application shell."""

from typing import Any

from django.views.generic import TemplateView

from apps.academics.models import Class, Section
from apps.students.models import Student


class DashboardView(TemplateView):
    """Render the dashboard with live School MIS statistics."""

    template_name = "dashboard.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["dashboard_cards"] = [
            {"label": "Total Students", "value": Student.objects.count(), "style": "primary"},
            {
                "label": "Male Students",
                "value": Student.objects.filter(gender=Student.Gender.MALE).count(),
                "style": "info",
            },
            {
                "label": "Female Students",
                "value": Student.objects.filter(gender=Student.Gender.FEMALE).count(),
                "style": "danger",
            },
            {"label": "Classes", "value": Class.objects.count(), "style": "success"},
            {"label": "Sections", "value": Section.objects.count(), "style": "warning"},
        ]
        return context


class ComingSoonView(TemplateView):
    """Render a placeholder page for shell sections not yet implemented."""

    template_name = "coming_soon.html"
