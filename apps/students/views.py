"""Class-based views for Student Management."""

from typing import Any
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Q, QuerySet
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, FormView, ListView, UpdateView

from .forms import EpunjabUploadForm, StudentEntryForm, StudentListFilterForm
from .importers.epunjab_importer import EpunjabImportError
from .models import Student
from .services.import_service import import_epunjab_students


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
    """Display a searchable, filterable, and paginated list of students."""

    model = Student
    context_object_name = "students"
    template_name = "students/student_list.html"
    default_page_size = 50
    page_size_options = {25, 50, 100, 200}
    sort_fields = {
        "admission_number": "admission_number",
        "student_name": "student_name",
        "school_class": "school_class__display_order",
        "section": "section__section_name",
    }

    def get_filter_form(self) -> StudentListFilterForm:
        """Return one bound filter form for the request lifecycle."""
        if not hasattr(self, "_filter_form"):
            self._filter_form = StudentListFilterForm(self.request.GET or None)
            self._filter_form.is_valid()
        return self._filter_form

    def get_paginate_by(self, queryset: QuerySet[Student]) -> int:
        """Use only supported page sizes for predictable list performance."""
        page_size = self.get_filter_form().cleaned_data.get("page_size")
        return int(page_size) if page_size and int(page_size) in self.page_size_options else self.default_page_size

    def get_queryset(self) -> QuerySet[Student]:
        """Apply search, filters, sorting, and required related-object joins."""
        filter_form = self.get_filter_form()
        filters = filter_form.cleaned_data
        queryset = Student.objects.select_related("academic_session", "school_class", "section")
        query = filters.get("q", "").strip()
        if query:
            queryset = queryset.filter(
                Q(admission_number__icontains=query)
                | Q(student_name__icontains=query)
                | Q(father_name__icontains=query)
                | Q(mobile_number__icontains=query)
            )
        for field_name in ("academic_session", "school_class", "section", "gender"):
            if filters.get(field_name):
                queryset = queryset.filter(**{field_name: filters[field_name]})

        sort_key = self.request.GET.get("sort", "school_class")
        order_field = self.sort_fields.get(sort_key, self.sort_fields["school_class"])
        if self.request.GET.get("direction") == "desc":
            order_field = f"-{order_field}"
        return queryset.order_by(order_field, "section__section_name", "roll_number")

    def _query_string(self, **updates: str) -> str:
        """Build a query string while retaining active search and filter values."""
        query = self.request.GET.copy()
        query.pop("page", None)
        for key, value in updates.items():
            query[key] = value
        return urlencode(query, doseq=True)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        sort_key = self.request.GET.get("sort", "school_class")
        direction = self.request.GET.get("direction", "asc")
        context["filter_form"] = self.get_filter_form()
        context["search_query"] = self.get_filter_form().cleaned_data.get("q", "")
        context["clear_url"] = str(STUDENT_LIST_URL)
        context["pagination_query"] = self._query_string()
        context["sort_urls"] = {
            key: self._query_string(
                sort=key,
                direction="desc" if sort_key == key and direction == "asc" else "asc",
            )
            for key in self.sort_fields
        }
        context["filtered_count"] = context["paginator"].count
        context["total_count"] = Student.objects.count()
        context["page_title"] = "Student Master"
        context["page_subtitle"] = "Search, filter, and manage student records."
        context["breadcrumbs"] = student_breadcrumbs("Student Master")
        context["data_table_toolbar_buttons"] = [
            {"label": "New", "icon": "＋", "style": "btn-primary", "href": "/students/add/"},
            {"label": "Refresh", "icon": "↻", "style": "btn-outline-secondary", "href": str(STUDENT_LIST_URL)},
        ]
        context["table_class"] = "erp-student-table"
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


class EpunjabImportView(FormView):
    """Import an ePunjab workbook and display its import summary."""

    form_class = EpunjabUploadForm
    template_name = "students/epunjab_import.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context["page_title"] = "Import ePunjab"
        context["page_subtitle"] = "Upload an ePunjab Excel export to import valid student records."
        context["breadcrumbs"] = [
            {"label": "Dashboard", "href": "/"},
            {"label": "Administration"},
            {"label": "Data Migration"},
            {"label": "Import ePunjab"},
        ]
        return context

    def form_valid(self, form: EpunjabUploadForm):
        try:
            import_summary = import_epunjab_students(form.cleaned_data["excel_file"])
        except EpunjabImportError as error:
            form.add_error("excel_file", str(error))
            return self.form_invalid(form)

        messages.success(
            self.request,
            f"ePunjab import completed: {import_summary.imported_rows} student(s) imported.",
        )
        context = self.get_context_data(form=form)
        context["import_summary"] = import_summary
        return self.render_to_response(context)
