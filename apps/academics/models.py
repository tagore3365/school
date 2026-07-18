"""Academic Master models for School MIS."""

from django.db import models


class AcademicSession(models.Model):
    """Represents an academic year/session for the school."""

    session_name = models.CharField(max_length=20, unique=True)
    start_date = models.DateField()
    end_date = models.DateField()
    active = models.BooleanField(default=False)

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "Academic Session"
        verbose_name_plural = "Academic Sessions"

    def __str__(self):
        return self.session_name


class Class(models.Model):
    """Represents a school class/grade used by student records."""

    class_name = models.CharField(max_length=30, unique=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "class_name"]
        verbose_name = "Class"
        verbose_name_plural = "Classes"

    def __str__(self):
        return self.class_name


class Section(models.Model):
    """Represents a section within a class."""

    section_name = models.CharField(max_length=10, unique=True)

    class Meta:
        ordering = ["section_name"]
        verbose_name = "Section"
        verbose_name_plural = "Sections"

    def __str__(self):
        return self.section_name
