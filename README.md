# School MIS

Version 0.0.1 is being built gradually as a localhost-only Django School Management Information System.

## Current Milestone

Student Management demo complete. Dashboard counts, Student List, Add, Edit, View, and Delete now work locally using the existing Student, Academic Session, Class, and Section models.

## Approved Technical Decisions

- Python 3
- Django
- SQLite
- Django Templates
- Bootstrap 5 stored locally in `static/vendor/bootstrap/`
- Localhost only
- No authentication for Version 0.0.1
- No cloud
- No REST API
- No React
- Django Class-Based Views for future screens
- Sidebar layout for the future base template
- Separate Class and Section models are included in the Academic Master module
- Admission Number must be unique
- Roll Number must not be globally unique
- Student List must not display internal IDN
- Class and Section should be dropdown fields

## Planned Version 0.0.1 Features

- Dashboard
- Student List
- Add Student
- Edit Student
- Delete Student
- View Student

Dashboard metrics planned for a later student/dashboard milestone:

- Total Students
- Boys
- Girls
- Classes
- Sections

## Academic Master Seed Data

The Academic Master migration seeds:

- Academic Session: `2026-27` as active
- Classes: Nursery, LKG, UKG, and 1 through 12
- Sections: A, B, C, and D

Student models and CRUD pages are intentionally not included yet.

## Student Management

Milestone 4 adds the Student model and a read-only Student List page. Add, view, edit, delete, photo upload, import, attendance, fees, examination, and reports are intentionally not implemented yet.

Student records are ordered by class display order, section, and roll number. The Student List supports search by admission number or student name and paginates 10 records per page.

## Student Entry Interface

Milestone 5 adds a professional two-column Student Entry Form interface. The form is intentionally GET-only/non-saving: Add, Edit, Delete, View, and persistence workflows are still future milestones.

The interface includes top and bottom action buttons, required-field markers, Bootstrap validation message placeholders, dropdowns for Academic Session/Class/Section, default Active status, and keyboard-friendly tab order.

## Reusable ERP UI Components

Milestone 6 introduces shared template components for page headers, toolbars, cards, form rows, search boxes, data table layout, pagination, empty states, status badges, confirmation modals, and breadcrumbs.

Student List and Student Entry now consume these components to reduce duplicated markup and prepare future ERP screens for consistent reuse. No database saving or CRUD behavior was added in this milestone.

## Working Student Management Demo

The current demo supports:

- Live dashboard counts
- Student List with search and pagination
- Add Student
- Edit Student
- View Student
- Delete Student with confirmation
- Success messages after create, update, and delete

All create and edit operations use the existing Student Entry UI. Photos, reports, attendance, and fees are intentionally not implemented.

## Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

## ePunjab Student Import

The **Administration → Data Migration → Import ePunjab** screen imports valid students directly from the first worksheet of an `.xlsx` ePunjab export. It skips blank, invalid, and duplicate admission-number rows without overwriting existing students.

The import screen displays total, imported, skipped, and error row counts after every upload.
