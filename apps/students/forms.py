"""Forms for the Student Management module."""

from typing import Any

from django import forms

from apps.academics.models import AcademicSession, Class, Section

from .models import Student


class StudentListFilterForm(forms.Form):
    """Search and optional filters for the Student List."""

    PAGE_SIZE_CHOICES = (("25", "25"), ("50", "50"), ("100", "100"), ("200", "200"))

    q = forms.CharField(
        label="Search",
        max_length=100,
        required=False,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Search admission no., student, father, or mobile",
            }
        ),
    )
    academic_session = forms.ModelChoiceField(
        label="Academic Session", queryset=AcademicSession.objects.none(), required=False
    )
    school_class = forms.ModelChoiceField(label="Class", queryset=Class.objects.none(), required=False)
    section = forms.ModelChoiceField(label="Section", queryset=Section.objects.none(), required=False)
    gender = forms.ChoiceField(
        label="Gender", choices=(("", "All Genders"), *Student.Gender.choices), required=False
    )
    page_size = forms.ChoiceField(label="Rows per page", choices=PAGE_SIZE_CHOICES, required=False)

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["academic_session"].queryset = AcademicSession.objects.order_by("-start_date")
        self.fields["school_class"].queryset = Class.objects.order_by("display_order", "class_name")
        self.fields["section"].queryset = Section.objects.order_by("section_name")
        self.fields["academic_session"].empty_label = "All Academic Sessions"
        self.fields["school_class"].empty_label = "All Classes"
        self.fields["section"].empty_label = "All Sections"
        self.fields["page_size"].initial = "50"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control" if not isinstance(field.widget, forms.Select) else "form-select"


class StudentEntryForm(forms.ModelForm):
    """Simple form used for creating and editing student records."""

    error_css_class = "is-invalid"

    class Meta:
        model = Student
        fields = [
            "admission_number",
            "student_name",
            "father_name",
            "mother_name",
            "gender",
            "date_of_birth",
            "school_class",
            "section",
            "roll_number",
            "mobile_number",
            "address",
        ]
        widgets = {
            "admission_number": forms.TextInput(attrs={"tabindex": 1, "autofocus": True}),
            "student_name": forms.TextInput(attrs={"tabindex": 2}),
            "father_name": forms.TextInput(attrs={"tabindex": 3}),
            "mother_name": forms.TextInput(attrs={"tabindex": 4}),
            "gender": forms.Select(attrs={"tabindex": 5}),
            "date_of_birth": forms.DateInput(attrs={"tabindex": 6, "type": "date"}, format="%Y-%m-%d"),
            "school_class": forms.Select(attrs={"tabindex": 7}),
            "section": forms.Select(attrs={"tabindex": 8}),
            "roll_number": forms.NumberInput(attrs={"tabindex": 9, "min": 1}),
            "mobile_number": forms.TextInput(attrs={"tabindex": 10}),
            "address": forms.Textarea(attrs={"tabindex": 11, "rows": 3}),
        }
        labels = {"school_class": "Class"}

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.active_session = AcademicSession.objects.filter(active=True).first()
        self.fields["school_class"].queryset = Class.objects.order_by("display_order", "class_name")
        self.fields["section"].queryset = Section.objects.order_by("section_name")
        self.fields["school_class"].empty_label = "Select Class"
        self.fields["section"].empty_label = "Select Section"
        for field in self.fields.values():
            existing_classes = field.widget.attrs.get("class", "")
            control_class = "form-select form-select-lg" if isinstance(field.widget, forms.Select) else "form-control form-control-lg"
            field.widget.attrs["class"] = f"{existing_classes} {control_class}".strip()

    def clean(self) -> dict[str, Any]:
        cleaned_data = super().clean()
        if not self.instance.pk and not self.active_session:
            raise forms.ValidationError("Create an active academic session before adding students.")
        return cleaned_data

    def save(self, commit: bool = True) -> Student:
        student = super().save(commit=False)
        if not student.pk:
            student.academic_session = self.active_session
        if commit:
            student.save()
        return student


class EpunjabUploadForm(forms.Form):
    """Validate an ePunjab workbook before a non-persistent preview."""

    excel_file = forms.FileField(
        label="ePunjab Excel File",
        widget=forms.ClearableFileInput(
            attrs={
                "class": "form-control form-control-lg",
                "accept": ".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            }
        ),
    )

    def clean_excel_file(self):
        """Restrict uploads to non-empty .xlsx files up to 20 MB."""
        uploaded_file = self.cleaned_data["excel_file"]
        if not uploaded_file.name.lower().endswith(".xlsx"):
            raise forms.ValidationError("Please select an Excel file in .xlsx format.")
        if uploaded_file.size == 0:
            raise forms.ValidationError("The selected Excel file is empty.")
        if uploaded_file.size > 20 * 1024 * 1024:
            raise forms.ValidationError("The Excel file must not exceed 20 MB.")
        return uploaded_file
