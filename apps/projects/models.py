from django.db import models
from django.db import models
from django.conf import settings
from django.utils import timezone
from apps.core.models_base import TimeStampedModel
from apps.clients.models import Client
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError

class Project(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = 'draft', _('Draft')
        ACTIVE = 'active', _('Active')
        ON_HOLD = 'on_hold', _('On Hold')
        COMPLETED = 'completed', _('Completed')
        ARCHIVED = 'archived', _('Archived')

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_projects')
    assigned_team = models.ForeignKey('teams.Team', on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_projects')

    def __str__(self):
        return self.name

    def clean(self):
        # Hard rules: Archived Clients block new Project creation
        # However, validation usually happens on forms/serializers, or pre-save if we strictly override save.
        # But 'clean' is good practice for model-level validation.
        # We need to check if this is a new project.
        if not self.pk and self.client.status == Client.Status.ARCHIVED:
             raise ValidationError(_("Cannot create project for an archived client."))

    @property
    def progress(self):
        total = self.tasks.exclude(status=Task.Status.DONE).count() + self.tasks.filter(status=Task.Status.DONE).count() 
        # Wait, requirement: "completed tasks / total non-archived tasks"
        # Task doesn't have archived status. Just "todo | in_progress | blocked | review | done".
        # So total tasks.
        total_tasks = self.tasks.count()
        if total_tasks == 0:
            return 0
        completed = self.tasks.filter(status=Task.Status.DONE).count()
        return round((completed / total_tasks) * 100)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

class ProjectMember(models.Model):
    class Role(models.TextChoices):
        LEAD = 'Lead', _('Lead')
        CONTRIBUTOR = 'Contributor', _('Contributor')
        OBSERVER = 'Observer', _('Observer')

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='members')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='project_memberships')
    role = models.CharField(max_length=20, choices=Role.choices)
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('project', 'user')

    def __str__(self):
        return f"{self.user} - {self.project} ({self.role})"

class Label(TimeStampedModel):
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default="#FFFFFF", help_text="Hex color code")

    def __str__(self):
        return self.name

class Task(TimeStampedModel):
    class Status(models.TextChoices):
        TODO = 'todo', _('To Do')
        IN_PROGRESS = 'in_progress', _('In Progress')
        BLOCKED = 'blocked', _('Blocked')
        DONE = 'done', _('Done')

    class Priority(models.TextChoices):
        LOW = 'low', _('Low')
        MEDIUM = 'medium', _('Medium')
        HIGH = 'high', _('High')

    class TaskSource(models.TextChoices):
        ADMIN = 'ADMIN', _('Admin')
        TEAM_LEAD = 'TEAM_LEAD', _('Team Lead')

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.TODO)
    priority = models.CharField(max_length=20, choices=Priority.choices, default=Priority.MEDIUM)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_tasks')
    
    # New fields
    task_source = models.CharField(max_length=20, choices=TaskSource.choices, default=TaskSource.ADMIN)
    deadline = models.DateTimeField(null=True, blank=True)
    labels = models.ManyToManyField(Label, blank=True, related_name='tasks')
    
    # Legacy field - keeping for now but deadline is the truth for calendar
    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

class TaskComment(TimeStampedModel):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='comments')
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='task_comments')
    body = models.TextField(blank=True)

    def __str__(self):
        return f"Comment by {self.author} on {self.task}"

class TaskAttachment(TimeStampedModel):
    comment = models.ForeignKey(TaskComment, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='task_attachments/')
    
    def __str__(self):
        return f"Attachment for comment {self.comment.id}"

class ProjectProposal(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        ACCEPTED = 'ACCEPTED', _('Accepted')
        REJECTED = 'REJECTED', _('Rejected')

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='proposals')
    title = models.CharField(max_length=255)
    description = models.TextField()
    document = models.FileField(upload_to='proposals/', help_text="Upload proposal document (PDF, Docx etc)")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='submitted_proposals')

    def __str__(self):
        return f"Proposal: {self.title} for {self.project.name}"

class RecurringTaskTemplate(TimeStampedModel):
    class Frequency(models.TextChoices):
        DAILY = 'daily', _('Daily')
        WEEKLY = 'weekly', _('Weekly')
        MONTHLY = 'monthly', _('Monthly')
        YEARLY = 'yearly', _('Yearly')

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='recurring_templates')
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_recurring_templates')
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='created_recurring_templates')
    
    frequency = models.CharField(max_length=20, choices=Frequency.choices)
    start_date = models.DateField(default=timezone.now)
    last_generated = models.DateField(null=True, blank=True)
    
    priority = models.CharField(max_length=20, choices=Task.Priority.choices, default=Task.Priority.MEDIUM)
    
    def __str__(self):
        return f"Recurring: {self.title} ({self.get_frequency_display()})"
