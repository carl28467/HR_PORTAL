from django.contrib import admin
from .models import LeaveType, LeaveRequest, LeavePolicy, UserLeaveAllocation

@admin.register(LeaveType)
class LeaveTypeAdmin(admin.ModelAdmin):
    list_display = ('name', 'requires_approval', 'updated_at')

@admin.register(LeavePolicy)
class LeavePolicyAdmin(admin.ModelAdmin):
    list_display = ('role', 'leave_type', 'annual_quota', 'carry_forward_allowed')
    list_filter = ('role', 'leave_type')

@admin.register(UserLeaveAllocation)
class UserLeaveAllocationAdmin(admin.ModelAdmin):
    list_display = ('user', 'leave_type', 'year', 'allocated_days', 'carried_forward_days', 'total_days')
    list_filter = ('year', 'leave_type', 'user__roles')
    search_fields = ('user__email', 'user__first_name', 'user__last_name')
    readonly_fields = ('created_at', 'updated_at')
    
    actions = ['generate_allocations_for_current_year']
    
    @admin.action(description="Generate allocations for current year based on policies")
    def generate_allocations_for_current_year(self, request, queryset):
        from django.utils import timezone
        from apps.leaves.services import LeaveBalanceService
        
        current_year = timezone.now().year
        count = LeaveBalanceService.generate_yearly_allocations(current_year)
        self.message_user(request, f"Generated {count} new allocations for {current_year}.")

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    list_display = ('employee', 'leave_type', 'start_date', 'end_date', 'status', 'reviewed_by')
    list_filter = ('status', 'leave_type', 'start_date')
    search_fields = ('employee__email', 'employee__first_name', 'employee__last_name', 'reason')
    readonly_fields = ('created_at', 'updated_at', 'reviewed_at', 'reviewed_by')

