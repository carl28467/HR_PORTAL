from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from apps.projects.models import Project

class ChatRoom(TimeStampedModel):
    class Type(models.TextChoices):
        PROJECT = 'PROJECT', 'Project Room'
        CLIENT = 'CLIENT', 'Client Room'

    project = models.OneToOneField(Project, on_delete=models.CASCADE, related_name='chat_room', null=True, blank=True)
    client = models.OneToOneField('clients.Client', on_delete=models.CASCADE, related_name='chat_room', null=True, blank=True)
    room_type = models.CharField(max_length=20, choices=Type.choices, default=Type.PROJECT)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Chat for {self.project.name}"

class ChatMessage(TimeStampedModel):
    room = models.ForeignKey(ChatRoom, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='chat_messages')
    content = models.TextField()
    attachment = models.FileField(upload_to='chat_attachments/', null=True, blank=True)

    def __str__(self):
        return f"{self.sender}: {self.content[:20]}"
