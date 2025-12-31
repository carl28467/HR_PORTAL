from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from apps.clients.models import Client

class ProjectRequest(TimeStampedModel):
    class Status(models.TextChoices):
        SUBMITTED = 'SUBMITTED', 'Submitted'
        REVIEWING = 'REVIEWING', 'Reviewing'
        ACCEPTED = 'ACCEPTED', 'Accepted'
        REJECTED = 'REJECTED', 'Rejected'

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='project_requests')
    title = models.CharField(max_length=255)
    description = models.TextField()
    expected_start_date = models.DateField(null=True, blank=True)
    expected_end_date = models.DateField(null=True, blank=True)
    budget_range = models.CharField(max_length=100, blank=True, help_text="e.g. $5k-$10k")
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    submitted_at = models.DateTimeField(auto_now_add=True)
    
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviewed_project_requests')
    reviewed_at = models.DateTimeField(null=True, blank=True)
    rejection_reason = models.TextField(blank=True, help_text="Reason for rejection if rejected.")
    
    # Link to created project if accepted
    created_project = models.OneToOneField('projects.Project', on_delete=models.SET_NULL, null=True, blank=True, related_name='origin_request')

    def __str__(self):
        return f"{self.title} - {self.client.name} ({self.status})"
