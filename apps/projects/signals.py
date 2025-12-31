from django.db.models.signals import post_save, m2m_changed
from django.dispatch import receiver
from .models import Task, TaskComment
from apps.calendar.services import CalendarSyncService
from apps.notifications.models import Notification
from django.db import transaction
import re

@receiver(post_save, sender=Task)
def task_post_save(sender, instance, created, **kwargs):
    # 1. Sync Calendar (Always run sync to handle deadline/assignee changes)
    CalendarSyncService.sync_task_event(instance)

    # 2. Notifications
    if created:
        # Notify Assignee if exists
        if instance.assigned_to:
            Notification.objects.create(
                recipient=instance.assigned_to,
                title=f"New Task Assigned: {instance.title}",
                message=f"You have been assigned a new task in {instance.project.name} by {instance.get_task_source_display()}.",
                notification_type='INFO'
            )
    else:
        # Check if assigned_to changed using pre-save data
        if hasattr(instance, '_old_assigned_to_id') and instance.assigned_to_id != instance._old_assigned_to_id:
             if instance.assigned_to:
                Notification.objects.create(
                    recipient=instance.assigned_to,
                    title=f"Task Assigned: {instance.title}",
                    message=f"You have been assigned to task {instance.title} in {instance.project.name}.",
                    notification_type='INFO'
                )

# We need a new pre_save handler
from django.db.models.signals import pre_save

@receiver(pre_save, sender=Task)
def task_pre_save(sender, instance, **kwargs):
    if instance.pk:
        try:
            old = Task.objects.get(pk=instance.pk)
            instance._old_assigned_to_id = old.assigned_to_id
        except Task.DoesNotExist:
            instance._old_assigned_to_id = None
    else:
        instance._old_assigned_to_id = None


@receiver(post_save, sender=TaskComment)
def task_comment_post_save(sender, instance, created, **kwargs):
    if created:
        # Check for mentions
        pattern = r"@(\w+)"
        usernames = re.findall(pattern, instance.body)
        if usernames:
            from django.contrib.auth import get_user_model
            User = get_user_model()
            users = User.objects.filter(username__in=usernames)
            for user in users:
                # Don't notify self
                if user == instance.author:
                    continue
                    
                Notification.objects.create(
                    recipient=user,
                    title=f"You were mentioned in a task",
                    message=f"{instance.author} mentioned you in task: {instance.task.title}",
                    notification_type='INFO'
                )

