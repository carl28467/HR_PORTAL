from django.db import models
from apps.core.models_base import TimeStampedModel

class HelpCategory(TimeStampedModel):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = "Help Categories"

class HelpArticle(TimeStampedModel):
    STATUS_CHOICES = (
        ('DRAFT', 'Draft'),
        ('PUBLISHED', 'Published'),
    )
    AUDIENCE_CHOICES = (
        ('ALL_EMPLOYEES', 'All Employees'),
        ('ADMIN_ONLY', 'Admin Only'),
    )

    category = models.ForeignKey(HelpCategory, on_delete=models.CASCADE, related_name='articles')
    title = models.CharField(max_length=200)
    content = models.TextField()
    image = models.ImageField(upload_to='help_articles/', blank=True, null=True)
    audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default='ALL_EMPLOYEES')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')

    def __str__(self):
        return self.title
