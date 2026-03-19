from celery import shared_task
from datetime import timedelta
from django.core.mail import send_mail
from django.utils import timezone

from .models import Task


@shared_task
def send_task_notification_email(recipient_email: str, task_title: str) -> None:
    send_mail(
        subject="Task assigned on TeamBoard",
        message=f"You were assigned a task: {task_title}",
        from_email=None,
        recipient_list=[recipient_email],
        fail_silently=True,
    )


@shared_task
def send_workspace_invite_email(recipient_email: str, workspace_name: str, token: str) -> None:
    send_mail(
        subject=f"Invitation to join {workspace_name} on TeamBoard",
        message=f"You were invited to {workspace_name}. Use invite token: {token}",
        from_email=None,
        recipient_list=[recipient_email],
        fail_silently=True,
    )


@shared_task
def send_due_soon_task_reminders() -> int:
    tomorrow = timezone.now().date() + timedelta(days=1)
    due_tasks = Task.objects.filter(due_date=tomorrow, is_completed=False, reminder_sent_at__isnull=True).exclude(assignee=None)
    sent_count = 0
    for task in due_tasks.select_related("assignee"):
        if task.assignee and task.assignee.email:
            send_mail(
                subject="Task due soon on TeamBoard",
                message=f"Reminder: '{task.title}' is due on {task.due_date}",
                from_email=None,
                recipient_list=[task.assignee.email],
                fail_silently=True,
            )
            task.reminder_sent_at = timezone.now()
            task.save(update_fields=["reminder_sent_at"])
            sent_count += 1
    return sent_count
