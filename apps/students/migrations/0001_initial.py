# Generated manually for Milestone 4: Student Management module.

import django.core.validators
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):

    initial = True

    dependencies = [
        ("academics", "0002_seed_initial_academic_master"),
    ]

    operations = [
        migrations.CreateModel(
            name="Student",
            fields=[
                ("idn", models.BigAutoField(primary_key=True, serialize=False)),
                ("admission_number", models.CharField(db_index=True, max_length=50, unique=True)),
                ("roll_number", models.PositiveIntegerField(validators=[django.core.validators.MinValueValidator(1)])),
                ("student_name", models.CharField(max_length=150)),
                ("father_name", models.CharField(max_length=150)),
                ("mother_name", models.CharField(blank=True, max_length=150)),
                ("gender", models.CharField(choices=[("Male", "Male"), ("Female", "Female"), ("Other", "Other")], max_length=10)),
                ("date_of_birth", models.DateField()),
                ("mobile_number", models.CharField(max_length=15, validators=[django.core.validators.RegexValidator(message="Enter a valid mobile number using 10 to 15 digits.", regex="^[0-9]{10,15}$")])),
                ("status", models.CharField(choices=[("Active", "Active"), ("Inactive", "Inactive"), ("Left School", "Left School"), ("Transferred", "Transferred"), ("Passed Out", "Passed Out")], default="Active", max_length=20)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("academic_session", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="students", to="academics.academicsession")),
                ("school_class", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="students", to="academics.class", verbose_name="Class")),
                ("section", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="students", to="academics.section")),
            ],
            options={
                "verbose_name": "Student",
                "verbose_name_plural": "Students",
                "ordering": ["school_class__display_order", "section__section_name", "roll_number"],
            },
        ),
    ]
