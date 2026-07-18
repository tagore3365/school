"""Direct ePunjab student import service."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, BinaryIO

from apps.academics.models import AcademicSession, Class, Section
from apps.students.importers.epunjab_importer import (
    EpunjabImportError,
    normalize_text,
    read_epunjab_rows,
)
from apps.students.models import Student


@dataclass(frozen=True)
class SkippedImportRow:
    """A source row that could not be imported and its reason."""

    row_number: int
    admission_number: str
    student_name: str
    reason: str


@dataclass(frozen=True)
class ImportSummary:
    """Counts and skipped-row details returned after an ePunjab import."""

    total_rows: int
    imported_rows: int
    skipped_rows: int
    error_rows: int
    skipped_details: list[SkippedImportRow]


def _parse_date(value: Any) -> date | None:
    """Parse an optional ePunjab date value without blocking an import."""
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    value_text = normalize_text(value)
    for format_string in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%d.%m.%Y"):
        try:
            return datetime.strptime(value_text, format_string).date()
        except ValueError:
            continue
    return None


def _positive_number(value: Any, default: int = 1) -> int:
    """Return a positive integer or the supplied default."""
    try:
        number = int(normalize_text(value))
    except (TypeError, ValueError):
        return default
    return number if number > 0 else default


def _skip_row(
    skipped_details: list[SkippedImportRow], row: dict[str, Any], reason: str
) -> None:
    """Add a row to the import result without interrupting later rows."""
    skipped_details.append(
        SkippedImportRow(
            row_number=row["row_number"],
            admission_number=normalize_text(row.get("admission_number")),
            student_name=normalize_text(row.get("student_name")),
            reason=reason,
        )
    )


def _section_for_row(
    section_name: str, default_section: Section | None, sections: dict[str, Section]
) -> Section | None:
    """Find, default, or create the Section needed for an imported student."""
    if not section_name:
        return default_section
    section_key = section_name.casefold()
    if section_key not in sections:
        section, _ = Section.objects.get_or_create(section_name=section_name)
        sections[section_key] = section
    return sections[section_key]


def import_epunjab_students(uploaded_file: BinaryIO) -> ImportSummary:
    """Create valid students and skip invalid or duplicate rows without overwriting data."""
    active_session = AcademicSession.objects.filter(active=True).first()
    if not active_session:
        raise EpunjabImportError(
            "No active Academic Session exists. Please create or activate an Academic Session "
            "before importing students."
        )

    rows = read_epunjab_rows(uploaded_file)
    default_section = Section.objects.order_by("section_name").first()
    classes = {
        school_class.class_name.casefold(): school_class
        for school_class in Class.objects.all()
    }
    sections = {section.section_name.casefold(): section for section in Section.objects.all()}
    imported_rows = 0
    skipped_details: list[SkippedImportRow] = []

    for row in rows:
        admission_number = normalize_text(row.get("admission_number"))
        student_name = normalize_text(row.get("student_name"))
        father_name = normalize_text(row.get("father_name"))
        school_class = classes.get(normalize_text(row.get("school_class")).casefold())
        if not admission_number:
            _skip_row(skipped_details, row, "Admission Number missing")
            continue
        if not student_name:
            _skip_row(skipped_details, row, "Student Name missing")
            continue
        if not father_name:
            _skip_row(skipped_details, row, "Father Name missing")
            continue
        if not school_class:
            _skip_row(skipped_details, row, "Class not found")
            continue
        if Student.objects.filter(admission_number=admission_number).exists():
            _skip_row(skipped_details, row, "Duplicate Admission Number")
            continue

        section = _section_for_row(
            normalize_text(row.get("section")), default_section, sections
        )
        if not section:
            _skip_row(skipped_details, row, "Invalid Excel data")
            continue

        gender = normalize_text(row.get("gender")).casefold()
        mobile_number = normalize_text(row.get("mobile_number"))
        Student.objects.create(
            admission_number=admission_number,
            student_name=student_name,
            father_name=father_name,
            mother_name=normalize_text(row.get("mother_name")),
            gender={
                "male": Student.Gender.MALE,
                "m": Student.Gender.MALE,
                "female": Student.Gender.FEMALE,
                "f": Student.Gender.FEMALE,
            }.get(gender, Student.Gender.OTHER),
            date_of_birth=_parse_date(row.get("date_of_birth")),
            academic_session=active_session,
            school_class=school_class,
            section=section,
            roll_number=_positive_number(row.get("roll_number")),
            mobile_number=mobile_number if mobile_number.isdigit() else "",
        )
        imported_rows += 1

    skipped_rows = len(skipped_details)
    return ImportSummary(
        total_rows=len(rows),
        imported_rows=imported_rows,
        skipped_rows=skipped_rows,
        error_rows=skipped_rows,
        skipped_details=skipped_details,
    )
