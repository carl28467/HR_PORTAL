from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from apps.teams.models import Team

class TeamMessage(TimeStampedModel):
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_team_messages')
    message = models.TextField()

    def __str__(self):
        return f"{self.sender} in {self.team}: {self.message[:20]}"
