from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel

class PersonalNote(TimeStampedModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='personal_notes')
    title = models.CharField(max_length=255)
    content = models.TextField(help_text="Markdown content allowed")

    def __str__(self):
        return f"{self.user} - {self.title}"
