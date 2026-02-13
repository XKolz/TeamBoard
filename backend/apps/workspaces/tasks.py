from celery import shared_task
from django.core.mail import send_mail


@shared_task
def send_task_notification_email(recipient_email: str, task_title: str) -> None:
    send_mail(
        subject="Task assigned on TeamBoard",
        message=f"You were assigned a task: {task_title}",
        from_email=None,
        recipient_list=[recipient_email],
        fail_silently=True,
    )
