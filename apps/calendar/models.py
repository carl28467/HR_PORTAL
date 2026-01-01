from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from apps.core.models_base import TimeStampedModel
from apps.clients.models import Client
from apps.projects.models import Project

class CalendarEvent(TimeStampedModel):
    class Visibility(models.TextChoices):
        PRIVATE = 'private', _('Private')
        TEAM = 'team', _('Team')
        CLIENT = 'client', _('Client')

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    is_all_day = models.BooleanField(default=False)
    
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='created_events'
    )
    
    visibility = models.CharField(
        max_length=20, 
        choices=Visibility.choices, 
        default=Visibility.PRIVATE
    )
    
    related_client = models.ForeignKey(
        Client, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='calendar_events'
    )
    
    related_project = models.ForeignKey(
        Project, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='calendar_events'
    )

    related_team = models.ForeignKey(
        'teams.Team',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='calendar_events'
    )

    # Added to support Task Sync
    related_task = models.ForeignKey(
        'projects.Task',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='calendar_events'
    )

    def __str__(self):
        return f"{self.title} ({self.start_datetime})"

class CalendarReminder(TimeStampedModel):
    class SourceType(models.TextChoices):
        TASK = 'task', _('Task')
        PROJECT = 'project', _('Project')

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='calendar_reminders'
    )
    
    source_type = models.CharField(max_length=20, choices=SourceType.choices)
    source_id = models.PositiveIntegerField() # Storing ID directly to allow flexibility or GenericForeignKey
    
    # Ideally use GenericForeignKey, but user prompt said source_id. 
    # Let's stick to explicit source_id and source_type. 
    # If we need real relations, we might need GenericForeignKey. 
    # User prompt: "source_id"
    
    remind_at = models.DateTimeField()

    class Meta:
        # Prevent duplicate reminders for same source for same user?
        # A user needs one reminder per source?
        unique_together = ('user', 'source_type', 'source_id')

    def __str__(self):
        return f"Reminder for {self.user} - {self.source_type} {self.source_id}"
