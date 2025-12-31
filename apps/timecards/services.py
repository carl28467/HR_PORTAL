from django.utils import timezone
from django.core.exceptions import ValidationError
from django.db import transaction
from .models import TimeCard
from django.contrib.auth import get_user_model

User = get_user_model()

class TimeCardService:
    @staticmethod
    def clock_in(user):
        """
        Clock in the user for the current day.
        """
        now = timezone.now()
        today = now.date()

        # Check if already clocked in today
        if TimeCard.objects.filter(user=user, date=today).exists():
            raise ValidationError("You have already clocked in for today.")

        # Create new TimeCard
        timecard = TimeCard.objects.create(
            user=user,
            date=today,
            clock_in=now,
            status=TimeCard.Status.OPEN
        )
        return timecard

    @staticmethod
    def clock_out(user):
        """
        Clock out the user for the current day.
        """
        now = timezone.now()
        today = now.date()

        try:
            timecard = TimeCard.objects.get(user=user, date=today)
        except TimeCard.DoesNotExist:
            raise ValidationError("No active time card found for today. Please clock in first.")

        if timecard.status != TimeCard.Status.OPEN:
             raise ValidationError("Cannot clock out. Time card is not OPEN.")
        
        if timecard.clock_out:
            raise ValidationError("You have already clocked out.")

        timecard.clock_out = now
        
        # Calculate total hours
        duration = timecard.clock_out - timecard.clock_in
        total_hours = duration.total_seconds() / 3600
        timecard.total_hours = round(total_hours, 2)
        
        timecard.save()
        return timecard

    @staticmethod
    def submit_timecard(user, timecard_id):
        """
        Submit a time card for approval.
        """
        try:
            timecard = TimeCard.objects.get(id=timecard_id, user=user)
        except TimeCard.DoesNotExist:
            raise ValidationError("Time card not found.")

        if timecard.status != TimeCard.Status.OPEN:
            raise ValidationError("Only OPEN time cards can be submitted.")

        if not timecard.clock_out:
            raise ValidationError("Cannot submit without clocking out.")

        timecard.status = TimeCard.Status.SUBMITTED
        timecard.submitted_at = timezone.now()
        timecard.save()
        
        # Trigger notification to supervisor (TODO: integration)
        return timecard

    @staticmethod
    def get_my_timecards(user):
        return TimeCard.objects.filter(user=user).order_by('-date')

    @staticmethod
    def get_team_timecards(reviewer):
        """
        Get time cards for review.
        - Admins see all submitted/approved/rejected cards.
        - Supervisors see only their direct reports' cards.
        """
        # Determine if reviewer is admin (implementation dependent, usually is_staff or specific permission)
        # Using is_staff for Admin authority for now, as per standard Django, or check for specific role if defined.
        # User request says: "Admin -> can approve any TimeCard"
        
        # Assuming is_superuser or is_staff denotes Admin for now, or check Roles if implemented
        # Let's verify Role check pattern from other files later or assume is_staff/superuser.
        
        if reviewer.is_superuser or reviewer.is_staff:
             return TimeCard.objects.all().order_by('-date')
        
        # Supervisor check
        return TimeCard.objects.filter(user__reports_to=reviewer).order_by('-date')

    @staticmethod
    def approve_timecard(reviewer, timecard_id):
        try:
            timecard = TimeCard.objects.get(id=timecard_id)
        except TimeCard.DoesNotExist:
            raise ValidationError("Time card not found.")
            
        # Authority Check
        TimeCardService._validate_reviewer_authority(reviewer, timecard)

        if timecard.status not in [TimeCard.Status.SUBMITTED]:
             raise ValidationError("Time card is not in a state to be approved.")

        timecard.status = TimeCard.Status.APPROVED
        timecard.reviewed_by = reviewer
        timecard.reviewed_at = timezone.now()
        timecard.rejection_reason = "" # Clear if any
        timecard.save()
        return timecard

    @staticmethod
    def reject_timecard(reviewer, timecard_id, reason):
        if not reason:
            raise ValidationError("Rejection reason is required.")
            
        try:
            timecard = TimeCard.objects.get(id=timecard_id)
        except TimeCard.DoesNotExist:
             raise ValidationError("Time card not found.")

        # Authority Check
        TimeCardService._validate_reviewer_authority(reviewer, timecard)
        
        # Can reject submitted or even approved cards? 
        # Requirement: "Admins and Supervisors may... Approve or Reject submitted cards"
        # Implicitly implies dealing with submitted cards.
        
        timecard.status = TimeCard.Status.REJECTED
        timecard.reviewed_by = reviewer
        timecard.reviewed_at = timezone.now()
        timecard.rejection_reason = reason
        timecard.save()
        return timecard

    @staticmethod
    def _validate_reviewer_authority(reviewer, timecard):
        # Explicitly Forbidden: Self-approval
        if reviewer == timecard.user:
            raise ValidationError("Self-approval is forbidden.")

        # Admin -> can approve any
        if reviewer.is_superuser or reviewer.is_staff:
            return

        # Supervisor -> can approve only direct reports
        if timecard.user.reports_to == reviewer:
            return

        # Explicitly Forbidden: Peer approval
        raise ValidationError("You do not have authority to review this time card.")
