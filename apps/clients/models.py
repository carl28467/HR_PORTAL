from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel

class Client(TimeStampedModel):
    class Status(models.TextChoices):
        ACTIVE = 'ACTIVE', 'Active'
        ARCHIVED = 'ARCHIVED', 'Archived'

    name = models.CharField(max_length=255)
    status = models.CharField(
        max_length=20, 
        choices=Status.choices, 
        default=Status.ACTIVE
    )
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=50, blank=True)
    notes = models.TextField(blank=True, help_text="Internal notes")

    def __str__(self):
        return self.name

class ClientMember(TimeStampedModel):
    class Role(models.TextChoices):
        OWNER = 'OWNER', 'Owner'
        MANAGER = 'MANAGER', 'Manager'
        VIEWER = 'VIEWER', 'Viewer'

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='client_memberships')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.VIEWER)
    can_chat = models.BooleanField(default=False, help_text="Can chat with client users")

    class Meta:
        unique_together = ('client', 'user')

    def __str__(self):
        return f"{self.user} - {self.client} ({self.get_role_display()})"
