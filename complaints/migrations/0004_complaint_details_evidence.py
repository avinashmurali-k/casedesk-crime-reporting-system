# Generated for the Crime Reporting System mini-project.
from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    dependencies = [
        ("complaints", "0003_complaintstatushistory"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name="complaint",
            name="victim_details",
            field=models.TextField(blank=True, help_text="Optional victim details. Avoid unnecessary sensitive information."),
        ),
        migrations.AddField(
            model_name="complaint",
            name="suspect_details",
            field=models.TextField(blank=True, help_text="Optional suspect details, if known."),
        ),
        migrations.CreateModel(
            name="Evidence",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("file", models.FileField(upload_to="evidence/%Y/%m/")),
                ("description", models.CharField(blank=True, max_length=250)),
                ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("complaint", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="evidence_items", to="complaints.complaint")),
                ("uploaded_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="uploaded_evidence", to=settings.AUTH_USER_MODEL)),
            ],
        ),
    ]
