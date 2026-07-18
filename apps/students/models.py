"""Student Management models for School MIS."""

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

from apps.academics.models import AcademicSession, Class, Section


mobile_number_validator = RegexValidator(
    regex=r"^[0-9]{10,15}$",
    message="Enter a valid mobile number using 10 to 15 digits.",
)


class Student(models.Model):
    """Core student record used by the Student Management module."""

    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"

    class Status(models.TextChoices):
        ACTIVE = "Active", "Active"
        INACTIVE = "Inactive", "Inactive"
        LEFT_SCHOOL = "Left School", "Left School"
        TRANSFERRED = "Transferred", "Transferred"
        PASSED_OUT = "Passed Out", "Passed Out"

    idn = models.BigAutoField(primary_key=True)
    admission_number = models.CharField(max_length=50, unique=True, db_index=True)
    roll_number = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    student_name = models.CharField(max_length=150)
    father_name = models.CharField(max_length=150)
    mother_name = models.CharField(max_length=150, blank=True)
    gender = models.CharField(max_length=10, choices=Gender.choices, default=Gender.OTHER)
    date_of_birth = models.DateField(blank=True, null=True)
    academic_session = models.ForeignKey(
        AcademicSession,
        on_delete=models.PROTECT,
        related_name="students",
    )
    school_class = models.ForeignKey(
        Class,
        on_delete=models.PROTECT,
        related_name="students",
        verbose_name="Class",
    )
    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="students",
    )
    mobile_number = models.CharField(blank=True, max_length=15, validators=[mobile_number_validator])
    address = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["school_class__display_order", "section__section_name", "roll_number"]
        verbose_name = "Student"
        verbose_name_plural = "Students"

    def __str__(self) -> str:
        return f"{self.admission_number} - {self.student_name}"

    def clean(self) -> None:
        super().clean()
        if self.date_of_birth and self.date_of_birth > timezone.localdate():
            raise ValidationError({"date_of_birth": "Date of birth cannot be in the future."})
