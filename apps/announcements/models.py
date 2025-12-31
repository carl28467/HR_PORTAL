from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _
class Announcement(models.Model):
    class Audience(models.TextChoices):
        EMPLOYEES = 'EMPLOYEES', _('Employees')
        CLIENTS = 'CLIENTS', _('Clients')
        BOTH = 'BOTH', _('Both')

    class Status(models.TextChoices):
        DRAFT = 'DRAFT', _('Draft')
        PUBLISHED = 'PUBLISHED', _('Published')

    created = models.DateTimeField(auto_now_add=True)
    modified = models.DateTimeField(auto_now=True)

    title = models.CharField(max_length=255)
    message = models.TextField(help_text="Content of the announcement. Supports Markdown/Rich Text.")
    audience = models.CharField(
        max_length=10,
        choices=Audience.choices,
        default=Audience.EMPLOYEES
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.DRAFT
    )
    published_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_announcements'
    )

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-published_at', '-created']
        permissions = [
            ("create_announcement", "Can create announcements"),
            ("publish_announcement", "Can publish announcements"),
        ]
