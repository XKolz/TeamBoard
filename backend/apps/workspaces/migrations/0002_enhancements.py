# Generated manually for TeamBoard enhancements

import django.db.models.deletion
import uuid
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("workspaces", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="ActivityLog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("verb", models.CharField(choices=[("created", "Created"), ("updated", "Updated"), ("deleted", "Deleted"), ("moved", "Moved"), ("commented", "Commented"), ("invited", "Invited"), ("accepted_invite", "Accepted Invite")], max_length=32)),
                ("object_type", models.CharField(max_length=64)),
                ("object_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("metadata", models.JSONField(blank=True, default=dict)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("actor", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="activity_logs", to=settings.AUTH_USER_MODEL)),
                ("workspace", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activity_logs", to="workspaces.workspace")),
            ],
            options={
                "ordering": ["-created_at", "-id"],
            },
        ),
        migrations.CreateModel(
            name="Label",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=64)),
                ("color", models.CharField(default="#0f766e", max_length=7)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("workspace", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="labels", to="workspaces.workspace")),
            ],
            options={
                "ordering": ["name", "id"],
                "unique_together": {("workspace", "name")},
            },
        ),
        migrations.CreateModel(
            name="WorkspaceInvite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("email", models.EmailField(max_length=254)),
                ("role", models.CharField(choices=[("owner", "Owner"), ("admin", "Admin"), ("member", "Member")], default="member", max_length=12)),
                ("token", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("status", models.CharField(choices=[("pending", "Pending"), ("accepted", "Accepted"), ("expired", "Expired"), ("revoked", "Revoked")], default="pending", max_length=12)),
                ("expires_at", models.DateTimeField()),
                ("accepted_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("invited_by", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="sent_workspace_invites", to=settings.AUTH_USER_MODEL)),
                ("workspace", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="invites", to="workspaces.workspace")),
            ],
            options={
                "ordering": ["-created_at"],
                "unique_together": {("workspace", "email", "status")},
            },
        ),
        migrations.AddField(
            model_name="task",
            name="is_completed",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="task",
            name="labels",
            field=models.ManyToManyField(blank=True, related_name="tasks", to="workspaces.label"),
        ),
        migrations.AddField(
            model_name="task",
            name="reminder_sent_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddIndex(
            model_name="activitylog",
            index=models.Index(fields=["workspace", "created_at"], name="workspaces__worksp_e0fa35_idx"),
        ),
        migrations.AddIndex(
            model_name="activitylog",
            index=models.Index(fields=["object_type", "object_id"], name="workspaces__object__0addb1_idx"),
        ),
        migrations.AddIndex(
            model_name="workspaceinvite",
            index=models.Index(fields=["workspace", "status"], name="workspaces__worksp_46953b_idx"),
        ),
        migrations.AddIndex(
            model_name="workspaceinvite",
            index=models.Index(fields=["email"], name="workspaces__email_88a0a3_idx"),
        ),
        migrations.AddIndex(
            model_name="workspaceinvite",
            index=models.Index(fields=["token"], name="workspaces__token_8f8f56_idx"),
        ),
    ]
