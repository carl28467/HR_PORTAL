from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel

class Notification(TimeStampedModel):
    STATUS_CHOICES = (
        ('UNREAD', 'Unread'),
        ('READ', 'Read'),
    )
    TYPE_CHOICES = (
        ('INFO', 'Info'),
        ('ALERT', 'Alert'),
        ('WARNING', 'Warning'),
    )

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='UNREAD')
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='INFO')
    link = models.URLField(max_length=500, blank=True, null=True)

    read_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.recipient} - {self.title}"
