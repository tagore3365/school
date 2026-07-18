# Seed initial Academic Master data for Milestone 3.

from datetime import date

from django.db import migrations


CLASS_NAMES = ["Nursery", "LKG", "UKG", *[str(number) for number in range(1, 13)]]
SECTION_NAMES = ["A", "B", "C", "D"]


def seed_academic_master(apps, schema_editor):
    AcademicSession = apps.get_model("academics", "AcademicSession")
    Class = apps.get_model("academics", "Class")
    Section = apps.get_model("academics", "Section")

    AcademicSession.objects.update_or_create(
        session_name="2026-27",
        defaults={
            "start_date": date(2026, 4, 1),
            "end_date": date(2027, 3, 31),
            "active": True,
        },
    )

    for display_order, class_name in enumerate(CLASS_NAMES, start=1):
        Class.objects.update_or_create(
            class_name=class_name,
            defaults={"display_order": display_order},
        )

    for section_name in SECTION_NAMES:
        Section.objects.update_or_create(section_name=section_name)


def remove_academic_master_seed(apps, schema_editor):
    AcademicSession = apps.get_model("academics", "AcademicSession")
    Class = apps.get_model("academics", "Class")
    Section = apps.get_model("academics", "Section")

    AcademicSession.objects.filter(session_name="2026-27").delete()
    Class.objects.filter(class_name__in=CLASS_NAMES).delete()
    Section.objects.filter(section_name__in=SECTION_NAMES).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("academics", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_academic_master, remove_academic_master_seed),
    ]
