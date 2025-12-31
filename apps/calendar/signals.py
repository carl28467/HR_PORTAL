from django.db.models.signals import post_save, post_delete, m2m_changed
from django.dispatch import receiver
from apps.projects.models import Task, Project, ProjectMember
from .services import ReminderService

@receiver(post_save, sender=Task)
def task_updated(sender, instance, **kwargs):
    ReminderService.sync_task_deadline(instance)

@receiver(post_delete, sender=Task)
def task_deleted(sender, instance, **kwargs):
    # If task is deleted, reminder should be deleted.
    # sync_task_deadline might fail if instance is gone?
    # No, it's just Python object. But accessing relations might weird out.
    # Easier to just manual delete here.
    from .models import CalendarReminder
    CalendarReminder.objects.filter(
        source_type=CalendarReminder.SourceType.TASK,
        source_id=instance.pk
    ).delete()

@receiver(post_save, sender=Project)
def project_updated(sender, instance, **kwargs):
    ReminderService.sync_project_deadline(instance)

@receiver(post_delete, sender=Project)
def project_deleted(sender, instance, **kwargs):
    from .models import CalendarReminder
    CalendarReminder.objects.filter(
        source_type=CalendarReminder.SourceType.PROJECT,
        source_id=instance.pk
    ).delete()

@receiver(post_save, sender=ProjectMember)
def project_member_updated(sender, instance, **kwargs):
    # If member role changes, or member added.
    # instance is ProjectMember.
    ReminderService.sync_project_deadline(instance.project)

@receiver(post_delete, sender=ProjectMember)
def project_member_deleted(sender, instance, **kwargs):
    ReminderService.sync_project_deadline(instance.project)
