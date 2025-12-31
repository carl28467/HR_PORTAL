from django.db import models
from django.core.exceptions import ValidationError
from .models_base import TimeStampedModel
from django.utils import timezone

class Permission(TimeStampedModel):
    """
    Atomic permission unit.
    Examples: 'user.create', 'project.view_budget'
    """
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    codename = models.CharField(max_length=100, unique=True, help_text="Unique identifier like 'module.action'")
    description = models.TextField(blank=True)
    module = models.CharField(max_length=50, help_text="Grouping module name, e.g. 'HR', 'Projects'")

    def __str__(self):
        return self.codename

class Role(TimeStampedModel):
    """
    Role definition (e.g. 'Admin', 'Project Manager').
    Aggregation of permissions.
    """
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    is_system_role = models.BooleanField(default=False, help_text="If True, this role cannot be deleted.")
    permissions = models.ManyToManyField(Permission, related_name='roles', blank=True)

    def __str__(self):
        return self.name

class Organization(TimeStampedModel):
    """
    Global configuration for the single tenant.
    """
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(default=timezone.now)
    name = models.CharField(max_length=100)
    domain = models.CharField(max_length=100, blank=True, null=True)
    logo = models.ImageField(upload_to='org_logo/', null=True, blank=True)
    settings = models.JSONField(default=dict, blank=True, help_text="Global system settings")

    def save(self, *args, **kwargs):
        if not self.pk and Organization.objects.exists():
            raise ValidationError("There can be only one Organization instance.")
        return super().save(*args, **kwargs)

    def __str__(self):
        return self.name
