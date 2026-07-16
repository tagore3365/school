"""Forms for the Student Management module."""

from typing import Any

from django import forms

from apps.academics.models import AcademicSession, Class, Section

from .models import Student


class StudentSearchForm(forms.Form):
    """Search form for filtering the student list."""

    q = forms.CharField(
        label="Search",
        max_length=100,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search admission number or student name",
            }
        ),
    )


class StudentEntryForm(forms.ModelForm):
    """Form used by the Student Entry create and edit screens."""

    error_css_class = "is-invalid"

    class Meta:
        model = Student
        fields = [
            "admission_number",
            "roll_number",
            "student_name",
            "father_name",
            "mother_name",
            "gender",
            "date_of_birth",
            "academic_session",
            "school_class",
            "section",
            "status",
            "mobile_number",
        ]
        widgets = {
            "admission_number": forms.TextInput(attrs={"tabindex": 1, "autofocus": True}),
            "roll_number": forms.NumberInput(attrs={"tabindex": 2, "min": 1}),
            "student_name": forms.TextInput(attrs={"tabindex": 3}),
            "father_name": forms.TextInput(attrs={"tabindex": 4}),
            "mother_name": forms.TextInput(attrs={"tabindex": 5}),
            "gender": forms.Select(attrs={"tabindex": 6}),
            "date_of_birth": forms.DateInput(attrs={"tabindex": 7, "type": "date"}, format="%Y-%m-%d"),
            "academic_session": forms.Select(attrs={"tabindex": 8}),
            "school_class": forms.Select(attrs={"tabindex": 9}),
            "section": forms.Select(attrs={"tabindex": 10}),
            "status": forms.Select(attrs={"tabindex": 11}),
            "mobile_number": forms.TextInput(attrs={"tabindex": 12}),
        }
        labels = {
            "school_class": "Class",
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["academic_session"].queryset = AcademicSession.objects.order_by("-start_date")
        self.fields["school_class"].queryset = Class.objects.order_by("display_order", "class_name")
        self.fields["section"].queryset = Section.objects.order_by("section_name")
        self.fields["academic_session"].empty_label = "Select Academic Session"
        self.fields["school_class"].empty_label = "Select Class"
        self.fields["section"].empty_label = "Select Section"
        active_session = AcademicSession.objects.filter(active=True).first()
        if active_session and not self.initial.get("academic_session"):
            self.initial["academic_session"] = active_session.pk
        if not self.initial.get("status"):
            self.initial["status"] = Student.Status.ACTIVE
        for field in self.fields.values():
            existing_classes = field.widget.attrs.get("class", "")
            control_class = "form-select form-select-lg" if isinstance(field.widget, forms.Select) else "form-control form-control-lg"
            field.widget.attrs["class"] = f"{existing_classes} {control_class}".strip()
