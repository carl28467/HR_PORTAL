from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from apps.projects.models import Project
from django.utils.translation import gettext_lazy as _

class Team(TimeStampedModel):
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='created_teams'
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class TeamMember(TimeStampedModel):
    class Role(models.TextChoices):
        LEAD = 'LEAD', _('Lead')
        MEMBER = 'MEMBER', _('Member')

    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='team_memberships')
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.MEMBER)
    joined_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('team', 'user')

    def __str__(self):
        return f"{self.user} - {self.team} ({self.get_role_display()})"

class TeamProject(TimeStampedModel):
    """
    Links a Project to a Team for execution grouping.
    Does NOT grant visibility. Project must already be visible to team members via Client.
    """
    team = models.ForeignKey(Team, on_delete=models.CASCADE, related_name='team_projects')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='assigned_teams')

    class Meta:
        unique_together = ('team', 'project')

    def __str__(self):
        return f"{self.project} -> {self.team}"
