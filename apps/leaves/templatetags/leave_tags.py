from django import template
from django.utils import timezone
from apps.leaves.services import LeaveBalanceService

register = template.Library()

@register.simple_tag
def get_remaining_leave(user, leave_type):
    """
    Returns the remaining leave days for a specific leave type and user for the current year.
    Returns '-' if no allocation found.
    """
    if not user or not leave_type:
        return '-'
        
    year = timezone.now().year
    
    # This might be slightly inefficient for a large list (N+1 queries likely if not careful in service), 
    # but for "Team Leave" page (paginated), it's acceptable.
    balances = LeaveBalanceService.get_user_leave_balance(user, year)
    
    for b in balances:
        if b['leave_type'] == leave_type.name:
            return b['remaining_days']
            
    return '-'
