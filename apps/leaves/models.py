from django.db import models
from django.conf import settings
from apps.core.models_base import TimeStampedModel
from django.utils.translation import gettext_lazy as _

class LeaveType(TimeStampedModel):
    name = models.CharField(max_length=50, unique=True, help_text=_("e.g. Sick, Vacation, Unpaid"))
    requires_approval = models.BooleanField(default=True, help_text=_("Does this leave type require supervisor/admin approval?"))

    def __str__(self):
        return self.name

class LeavePolicy(TimeStampedModel):
    """
    Defines annual leave entitlement per role and leave type.
    """
    role = models.ForeignKey('core.Role', on_delete=models.CASCADE, related_name='leave_policies')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE, related_name='policies')
    annual_quota = models.PositiveIntegerField(default=0, help_text=_("Days per year"))
    carry_forward_allowed = models.BooleanField(default=False)
    max_carry_forward = models.PositiveIntegerField(null=True, blank=True, help_text=_("Max days to carry forward. None means no limit/all."))

    class Meta:
        verbose_name_plural = "Leave Policies"
        unique_together = ['role', 'leave_type']

    def __str__(self):
        return f"{self.role} - {self.leave_type}: {self.annual_quota} days"

class UserLeaveAllocation(TimeStampedModel):
    """
    Snapshot of leave entitlement for a specific user, leave type, and year.
    Created automatically by LeaveBalanceService.
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='leave_allocations')
    leave_type = models.ForeignKey(LeaveType, on_delete=models.CASCADE, related_name='allocations')
    year = models.PositiveIntegerField(help_text=_("Year (YYYY)"))
    allocated_days = models.PositiveIntegerField(default=0, help_text=_("Base annual quota allocated"))
    carried_forward_days = models.PositiveIntegerField(default=0, help_text=_("Days carried from previous year"))
    
    # We do NOT store 'remaining_days' here explicitly to enforce derivation from ledger.
    
    class Meta:
        unique_together = ['user', 'leave_type', 'year']
        ordering = ['-year', 'leave_type']

    def __str__(self):
        return f"{self.user} - {self.leave_type} ({self.year}): {self.total_days} days"

    @property
    def total_days(self):
        return self.allocated_days + self.carried_forward_days

class LeaveRequest(TimeStampedModel):
    class Status(models.TextChoices):
        PENDING = 'PENDING', _('Pending')
        APPROVED = 'APPROVED', _('Approved')
        REJECTED = 'REJECTED', _('Rejected')
        CANCELLED = 'CANCELLED', _('Cancelled')

    employee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='leave_requests',
        help_text=_("The employee requesting leave")
    )
    leave_type = models.ForeignKey(
        LeaveType,
        on_delete=models.PROTECT,
        related_name='requests'
    )
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField(help_text=_("Reason for leave"))
    
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )
    
    # Approval fields
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_leaves',
        help_text=_("Supervisor or Admin who reviewed this request")
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # Audit helper - denial reason or approval note
    review_note = models.TextField(blank=True, help_text=_("Optional note from reviewer"))

    def __str__(self):
        return f"{self.employee} - {self.leave_type} ({self.start_date} to {self.end_date})"

    @property
    def duration_days(self):
        delta = self.end_date - self.start_date
        return delta.days + 1

    class Meta:
        ordering = ['-created_at']
        permissions = [
            ("request_leave", "Can request leave"),
            ("view_own_leave", "Can view own leave requests"),
            ("view_team_leave", "Can view team leave requests"),
            ("approve_leave", "Can approve/reject leave requests"),
        ]
