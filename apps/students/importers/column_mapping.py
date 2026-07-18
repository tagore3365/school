"""Standard ePunjab worksheet header aliases and column metadata."""

from __future__ import annotations


COLUMN_MAPPING = {
    "admission no": "admission_number",
    "admission no.": "admission_number",
    "admission number": "admission_number",
    "adm no": "admission_number",
    "student name": "student_name",
    "name of student": "student_name",
    "father name": "father_name",
    "father's name": "father_name",
    "father s name": "father_name",
    "mother name": "mother_name",
    "mother's name": "mother_name",
    "mother s name": "mother_name",
    "gender": "gender",
    "sex": "gender",
    "dob": "date_of_birth",
    "date of birth": "date_of_birth",
    "dateofbirth": "date_of_birth",
    "class": "school_class",
    "class name": "school_class",
    "section": "section",
    "roll no": "roll_number",
    "roll no.": "roll_number",
    "roll number": "roll_number",
    "mobile": "mobile_number",
    "mobile number": "mobile_number",
    "mobile no": "mobile_number",
    "phone": "mobile_number",
    "pen": "pen",
    "pen number": "pen",
    "aadhaar": "aadhaar",
    "aadhar": "aadhaar",
    "aadhaar number": "aadhaar",
    "aadhar number": "aadhaar",
}

MANDATORY_COLUMNS = frozenset({"admission_number", "student_name", "father_name"})
COLUMN_LABELS = {
    "admission_number": "Admission No",
    "student_name": "Student Name",
    "father_name": "Father Name",
}
