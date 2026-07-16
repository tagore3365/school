"""Class-based views for Student Management."""

from typing import Any

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q, QuerySet
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from .forms import StudentEntryForm, StudentSearchForm
from .models import Student


STUDENT_LIST_URL = reverse_lazy("students:student_list")
STUDENT_FORM_ID = "student-entry-form"


def student_breadcrumbs(current_label: str) -> list[dict[str, str]]:
    """Return the standard Student Management breadcrumb trail."""
    return [
        {"label": "Dashboard", "href": "/"},
        {"label": "Student Management", "href": str(STUDENT_LIST_URL)},
        {"label": current_label},
    ]


def student_entry_toolbar(close_url: str) -> list[dict[str, str]]:
    """Return configurable toolbar buttons for create and edit forms."""
    return [
        {"label": "New", "icon": "＋", "style": "btn-light", "href": "/students/add/"},
        {"label": "Save", "icon": "✓", "style": "btn-success", "type": "submit", "form": STUDENT_FORM_ID},
        {"label": "Save & New", "icon": "✓", "style": "btn-outline-primary", "type": "submit", "form": STUDENT_FORM_ID},
        {"label": "Save & Close", "icon": "↵", "style": "btn-outline-primary", "type": "submit", "form": STUDENT_FORM_ID},
        {"label": "Refresh", "icon": "↻", "style": "btn-outline-secondary", "href": close_url},
        {"label": "Close", "icon": "×", "style": "btn-outline-secondary", "href": str(STUDENT_LIST_URL)},
    ]


def student_bottom_toolbar() -> list[dict[str, str]]:
    """Return bottom form buttons for Student Entry forms."""
    return [
        {"label": "Save", "style": "btn-success btn-lg", "type": "submit"},
        {"label": "Save & New", "style": "btn-outline-primary btn-lg", "type": "submit"},
        {"label": "Cancel", "style": "btn-outline-secondary btn-lg", "href": str(STUDENT_LIST_URL)},
    ]


class StudentListView(ListView):
    """Display a searchable, paginated list of students."""

    model = Student
    context_object_name = "students"
    template_name = "students/student_list.html"
    paginate_by = 10

    def get_queryset(self) -> QuerySet[Student]:
        queryset = (
            Student.objects.select_related("academic_session", "school_class", "section")
            .all()
            .order_by("school_class__display_order", "section__section_name", "roll_number")
        )
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(admission_number__icontains=query) | Q(student_name__icontains=query)
            )
        return queryset

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["search_form"] = StudentSearchForm(self.request.GET or None)
        context["search_query"] = self.request.GET.get("q", "").strip()
        context["clear_url"] = str(STUDENT_LIST_URL)
        context["page_title"] = "Student Master"
        context["page_subtitle"] = "Search, review, and manage student records."
        context["breadcrumbs"] = student_breadcrumbs("Student Master")
        context["data_table_toolbar_buttons"] = [
            {"label": "New", "icon": "＋", "style": "btn-primary", "href": "/students/add/"},
            {"label": "Print", "icon": "⎙", "style": "btn-outline-secondary", "disabled": True},
            {"label": "Refresh", "icon": "↻", "style": "btn-outline-secondary", "href": str(STUDENT_LIST_URL)},
        ]
        context["table_head_template"] = "students/partials/student_table_head.html"
        context["table_body_template"] = "students/partials/student_table_body.html"
        return context


class StudentCreateView(SuccessMessageMixin, CreateView):
    """Create a student using the existing Student Entry UI."""

    model = Student
    form_class = StudentEntryForm
    template_name = "students/student_entry.html"
    success_url = STUDENT_LIST_URL
    success_message = "Student created successfully."

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Add Student"
        context["page_subtitle"] = "Enter student details and save the record."
        context["breadcrumbs"] = student_breadcrumbs("Add Student")
        context["toolbar_buttons"] = student_entry_toolbar("/students/add/")
        context["bottom_toolbar_buttons"] = student_bottom_toolbar()
        return context


class StudentUpdateView(SuccessMessageMixin, UpdateView):
    """Edit an existing student using the Student Entry UI."""

    model = Student
    form_class = StudentEntryForm
    pk_url_kwarg = "idn"
    template_name = "students/student_entry.html"
    success_url = STUDENT_LIST_URL
    success_message = "Student updated successfully."

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Edit Student"
        context["page_subtitle"] = "Update student details and save changes."
        context["breadcrumbs"] = student_breadcrumbs("Edit Student")
        context["toolbar_buttons"] = student_entry_toolbar(self.request.path)
        context["bottom_toolbar_buttons"] = student_bottom_toolbar()
        return context


class StudentDetailView(DetailView):
    """Display a read-only student record."""

    model = Student
    context_object_name = "student"
    pk_url_kwarg = "idn"
    template_name = "students/student_detail.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page_title"] = "View Student"
        context["page_subtitle"] = "Review the selected student record."
        context["breadcrumbs"] = student_breadcrumbs("View Student")
        context["toolbar_buttons"] = [
            {"label": "Edit", "icon": "✎", "style": "btn-primary", "href": f"/students/{self.object.idn}/edit/"},
            {"label": "Delete", "icon": "×", "style": "btn-outline-danger", "href": f"/students/{self.object.idn}/delete/"},
            {"label": "Close", "icon": "×", "style": "btn-outline-secondary", "href": str(STUDENT_LIST_URL)},
        ]
        return context


class StudentDeleteView(DeleteView):
    """Delete a student after confirmation."""

    model = Student
    context_object_name = "student"
    pk_url_kwarg = "idn"
    template_name = "students/student_confirm_delete.html"
    success_url = STUDENT_LIST_URL

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Delete Student"
        context["page_subtitle"] = "Confirm deletion of this student record."
        context["breadcrumbs"] = student_breadcrumbs("Delete Student")
        return context

    def form_valid(self, form):
        messages.success(self.request, "Student deleted successfully.")
        return super().form_valid(form)
