"""Read standard ePunjab Excel exports for direct student import."""

from __future__ import annotations

from typing import Any, BinaryIO
from xml.etree.ElementTree import ParseError
from zipfile import BadZipFile

from openpyxl import load_workbook
from openpyxl.utils.exceptions import InvalidFileException

from apps.students.importers.column_mapping import COLUMN_LABELS, COLUMN_MAPPING, MANDATORY_COLUMNS


MAX_HEADER_SCAN_ROWS = 25


class EpunjabImportError(Exception):
    """Raised when an ePunjab file cannot be read."""


def normalize_text(value: Any) -> str:
    """Return stripped text while preserving Unicode characters."""
    return "" if value is None else str(value).strip()


def _normalize_header(value: Any) -> str:
    """Normalize a worksheet header for alias matching."""
    return " ".join(normalize_text(value).casefold().replace("_", " ").split())


def _column_mapping(values: tuple[Any, ...]) -> dict[int, str]:
    """Map supported worksheet columns to Student field names."""
    return {
        index: COLUMN_MAPPING[header]
        for index, value in enumerate(values)
        if (header := _normalize_header(value)) in COLUMN_MAPPING
    }


def _find_header_row(worksheet: Any) -> tuple[int, dict[int, str]]:
    """Find a header row containing all essential import columns."""
    best_mapping: dict[int, str] | None = None
    for row_number, values in enumerate(
        worksheet.iter_rows(max_row=MAX_HEADER_SCAN_ROWS, values_only=True), start=1
    ):
        mapping = _column_mapping(values)
        if MANDATORY_COLUMNS.issubset(mapping.values()):
            return row_number, mapping
        if len(mapping) >= 2 and (best_mapping is None or len(mapping) > len(best_mapping)):
            best_mapping = mapping

    if best_mapping is None:
        raise EpunjabImportError("Could not find an ePunjab header row in the worksheet.")

    missing_columns = MANDATORY_COLUMNS - set(best_mapping.values())
    missing_labels = ", ".join(COLUMN_LABELS[column] for column in sorted(missing_columns))
    raise EpunjabImportError(f"Missing mandatory columns: {missing_labels}.")


def read_epunjab_rows(uploaded_file: BinaryIO) -> list[dict[str, Any]]:
    """Read non-blank rows from the first worksheet without database access."""
    workbook = None
    try:
        workbook = load_workbook(uploaded_file, read_only=True, data_only=True)
        if not workbook.worksheets:
            raise EpunjabImportError("The Excel file does not contain a worksheet.")

        worksheet = workbook.worksheets[0]
        header_row, mapping = _find_header_row(worksheet)
        rows: list[dict[str, Any]] = []
        for row_number, values in enumerate(
            worksheet.iter_rows(min_row=header_row + 1, values_only=True), start=header_row + 1
        ):
            row = {
                field_name: values[index] if index < len(values) else None
                for index, field_name in mapping.items()
            }
            if not any(normalize_text(value) for value in row.values()):
                continue
            row["row_number"] = row_number
            rows.append(row)
        return rows
    except EpunjabImportError:
        raise
    except (BadZipFile, InvalidFileException, OSError, ParseError, ValueError, KeyError) as error:
        raise EpunjabImportError(
            "The Excel file could not be read. Please upload a valid ePunjab .xlsx file."
        ) from error
    finally:
        if workbook is not None:
            workbook.close()
