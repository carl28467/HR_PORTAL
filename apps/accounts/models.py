from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    """
    Custom User model for HR Portal.
    Extends Django's AbstractUser to add domain-specific fields.
    """
    updated_at = models.DateTimeField(auto_now=True)
    email = models.EmailField(unique=True, verbose_name="Email Address")
    is_verified = models.BooleanField(default=False, help_text="Designates whether this user has verified their email.")
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    
    employee_id = models.CharField(max_length=20, unique=True, null=True, blank=True, help_text="Unique Employee ID")
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    last_online = models.DateTimeField(null=True, blank=True, help_text="Last time user was active")
    
    # Reports To (replaces old TeamProfile.supervisor)
    reports_to = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='direct_reports', help_text="Direct Supervisor/Manager")

    # Roles are linked via ManyToMany to core.Role using string reference to avoid circular imports
    roles = models.ManyToManyField('core.Role', related_name='users', blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return self.email

    def has_app_permission(self, perm_codename):
        """
        Check if user has a specific permission through their roles.
        Result is cached for the request lifecycle usually, but here we query.
        For production, cache this!
        """
        if self.is_superuser:
            return True
        return self.roles.filter(permissions__codename=perm_codename).exists()

    def has_perm(self, perm, obj=None):
        """
        Override Django's default permission check to include our custom RBAC.
        We check both standard Django perms (via super) AND our custom app perms.
        """
        # First check standard Django permissions (and superuser status)
        if super().has_perm(perm, obj):
            return True
        
        # Then check our custom RBAC
        # `perm` typically comes as "app_label.codename"
        # Our custom system stores codenames, often matching.
        # If the perm string matches a custom Permission.codename, we allow it.
        return self.has_app_permission(perm)

    def has_module_perms(self, app_label):
        """
        Override module permissions check.
        """
        if super().has_module_perms(app_label):
            return True
        if self.is_superuser:
            return True
        return self.roles.filter(permissions__module__iexact=app_label).exists()

class RoleHistory(models.Model):
    """
    Tracks the history of role assignments for a user.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='role_history')
    role = models.ForeignKey('core.Role', on_delete=models.SET_NULL, null=True)
    start_date = models.DateField(auto_now_add=True)
    end_date = models.DateField(null=True, blank=True)
    reason = models.TextField(blank=True, help_text="Reason for role change (e.g., Promotion, Initial Hire)")

    class Meta:
        ordering = ['-start_date']

    def __str__(self):
        return f"{self.user} - {self.role} ({self.start_date})"

