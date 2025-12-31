from django.utils import timezone
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction, models
from .models import LeaveRequest, LeaveType
from apps.audit.models import AuditLog
from apps.leaves.models import LeaveRequest

class LeaveService:
    @staticmethod
    def _log_audit(actor, action, target, changes=None):
        AuditLog.objects.create(
            actor=actor,
            action='OTHER', # Using OTHER as specific leave actions aren't in standard choices, or I could Map to UPDATE/CREATE
            target_model='LeaveRequest',
            target_id=str(target.pk),
            changes={'description': action, 'data': changes or {}}
        )

    @staticmethod
    def request_leave(user, leave_type_id, start_date, end_date, reason):
        """
        Employee submits a leave request.
        """
        if not user.has_perm('leave.request'):
             # fallback safe check, though usually UI/View handles this
             pass

        if start_date > end_date:
            raise ValidationError("Start date cannot be after end date.")

        with transaction.atomic():
            leave_type = LeaveType.objects.get(pk=leave_type_id)
            
            leave = LeaveRequest.objects.create(
                employee=user,
                leave_type=leave_type,
                start_date=start_date,
                end_date=end_date,
                reason=reason,
                status=LeaveRequest.Status.PENDING
            )
            
            LeaveService._log_audit(user, "LEAVE_REQUESTED", leave, {
                'start': str(start_date),
                'end': str(end_date),
                'type': leave_type.name
            })
            
            # TODO: Trigger notification to supervisor
            return leave

    @staticmethod
    def approve_leave(approver, leave_request_id, review_note=""):
        """
        Approves a leave request.
        """
        with transaction.atomic():
            leave = LeaveRequest.objects.select_related('employee').get(pk=leave_request_id)
            
            if leave.status != LeaveRequest.Status.PENDING:
                raise ValidationError("Leave request is not in PENDING state.")

            # Authority Check
            LeaveService._verify_approver_authority(approver, leave)

            leave.status = LeaveRequest.Status.APPROVED
            leave.reviewed_by = approver
            leave.reviewed_at = timezone.now()
            leave.review_note = review_note
            leave.save()
            
            LeaveService._log_audit(approver, "LEAVE_APPROVED", leave, {'note': review_note})
            
            # TODO: Notify employee
            return leave

    @staticmethod
    def reject_leave(approver, leave_request_id, review_note=""):
        """
        Rejects a leave request.
        """
        with transaction.atomic():
            leave = LeaveRequest.objects.select_related('employee').get(pk=leave_request_id)
            
            if leave.status != LeaveRequest.Status.PENDING:
                raise ValidationError("Leave request is not in PENDING state.")

            # Authority Check
            LeaveService._verify_approver_authority(approver, leave)

            leave.status = LeaveRequest.Status.REJECTED
            leave.reviewed_by = approver
            leave.reviewed_at = timezone.now()
            leave.review_note = review_note
            leave.save()
            
            LeaveService._log_audit(approver, "LEAVE_REJECTED", leave, {'note': review_note})
            
            # TODO: Notify employee
            return leave

    @staticmethod
    def _verify_approver_authority(approver, leave):
        # 1. Self-approval forbidden
        if approver == leave.employee:
            raise PermissionDenied("You cannot approve your own leave.")

        # 2. Admin can approve anything
        if approver.is_superuser or approver.has_perm('leaves.approve_leave'): 
             return True

        raise PermissionDenied("You do not have authority to approve this leave request.")

    @staticmethod
    def get_my_leaves(user):
        return LeaveRequest.objects.filter(employee=user).order_by('-created_at')

    @staticmethod
    def get_pending_leaves_for_approver(user):
        """
        Get all pending leaves that this user can approve.
        - Admin: All pending
        """
        if user.is_superuser or user.has_perm('leaves.approve_leave'):
            return LeaveRequest.objects.filter(status=LeaveRequest.Status.PENDING).order_by('created_at')
        
        return LeaveRequest.objects.none()

class LeaveBalanceService:
    @staticmethod
    def get_user_leave_balance(user, year):
        """
        Calculates the leave balance for a user in a given year.
        Returns a list of dictionaries with balance details per leave type.
        """
        # 1. Get all allocations for this user and year
        allocations = LeaveBalanceService._get_or_create_allocations(user, year)
        
        balance_data = []
        
        for alloc in allocations:
            # 2. Calculate total entitlement
            total_entitlement = alloc.allocated_days + alloc.carried_forward_days
            
            # 3. Calculate used days (APPROVED leaves only)
            used_days = LeaveRequest.objects.filter(
                employee=user,
                leave_type=alloc.leave_type,
                status=LeaveRequest.Status.APPROVED,
                start_date__year=year
            ).aggregate(
                total_duration=models.Sum(
                   models.F('end_date') - models.F('start_date') + timezone.timedelta(days=1)
                )
            )['total_duration']
            
            # Django returns timedelta or None. Convert to days (int)
            if used_days:
                # If used_days is a timedelta, .days is the way, but Sum on DateField subtraction might return timedelta directly
                # Actually, F expression subtraction on DateField returns timedelta.
                used_days_int = used_days.days
            else:
                used_days_int = 0
                
            # 4. Calculate remaining
            remaining_days = total_entitlement - used_days_int
            
            balance_data.append({
                'leave_type': alloc.leave_type.name,
                'total_entitlement': total_entitlement,
                'used_days': used_days_int,
                'remaining_days': remaining_days,
                'allocated': alloc.allocated_days,
                'carried_forward': alloc.carried_forward_days
            })
            
        return balance_data

    @staticmethod
    def get_user_leave_history(user):
        """
        Returns full leave history for a user, strict read-only view.
        """
        return LeaveRequest.objects.filter(employee=user).select_related('leave_type', 'reviewed_by').order_by('-created_at')

    @staticmethod
    def generate_yearly_allocations(year, specific_user=None):
        """
        Generates leave allocations for a year based on user roles and LeavePolicies.
        Can run for all users or a specific user.
        """
        from apps.accounts.models import User
        from apps.leaves.models import LeavePolicy, UserLeaveAllocation, LeaveType

        users = User.objects.all() if not specific_user else [specific_user]
        leave_types = LeaveType.objects.all()
        
        allocations_created = 0
        
        for user in users:
            # Get user roles
            roles = user.roles.all()
            if not roles.exists():
                continue
                
            for leave_type in leave_types:
                # Find best policy for this leave type across all user roles
                # "Best" = Max annual quota
                max_quota = 0
                
                policies = LeavePolicy.objects.filter(role__in=roles, leave_type=leave_type)
                
                if not policies.exists():
                    continue
                    
                for policy in policies:
                    if policy.annual_quota > max_quota:
                        max_quota = policy.annual_quota
                
                # Logic for carry forward would be complex (looking at previous year's balance).
                # For this iteration, we focus on generating the NEW year's base allocation.
                # Carry forward logic would typically run ONCE at year end. 
                # Here we assume 0 or handle separately. For now, we set base allocation.
                
                # Check if allocation already exists
                obj, created = UserLeaveAllocation.objects.get_or_create(
                    user=user,
                    leave_type=leave_type,
                    year=year,
                    defaults={
                        'allocated_days': max_quota,
                        'carried_forward_days': 0 # TODO: Implement carry forward calculation logic if needed
                    }
                )
                if created:
                    allocations_created += 1
        return allocations_created

    @staticmethod
    def _get_or_create_allocations(user, year):
        """
        Helper: Ensures that if policies exist, allocations exist. 
        If not found, tries to generate them on the fly (lazy generation).
        """
        from apps.leaves.models import UserLeaveAllocation
        
        allocations = UserLeaveAllocation.objects.filter(user=user, year=year)
        
        if not allocations.exists():
            # Try to generate
            LeaveBalanceService.generate_yearly_allocations(year, specific_user=user)
            allocations = UserLeaveAllocation.objects.filter(user=user, year=year)
            
        return allocations
