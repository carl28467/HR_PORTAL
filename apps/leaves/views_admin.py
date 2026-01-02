from django.views.generic import ListView, CreateView, UpdateView, TemplateView, View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import LeavePolicy, UserLeaveAllocation, LeaveType, LeaveRequest
from .services import LeaveBalanceService
from apps.accounts.models import User

class LeavePolicyListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = LeavePolicy
    template_name = 'leaves/admin/policy_list.html'
    context_object_name = 'policies'
    permission_required = 'leave.manage_types' # Or a specific 'leaves.manage_policy' if created
    
    def get_queryset(self):
        return LeavePolicy.objects.select_related('role', 'leave_type').order_by('role__name', 'leave_type__name')
        
class UserLeaveAllocationListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = UserLeaveAllocation
    template_name = 'leaves/admin/allocation_list.html'
    context_object_name = 'allocations'
    permission_required = 'leave.manage_types' # Assuming same perm for now
    paginate_by = 20
    
    def get_queryset(self):
        qs = UserLeaveAllocation.objects.select_related('user', 'leave_type').order_by('-year', 'user__first_name')
        
        # Filter by year
        year = self.request.GET.get('year')
        if year:
            qs = qs.filter(year=year)
        else:
            qs = qs.filter(year=timezone.now().year)
            
        # Search by user
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(
                Q(user__email__icontains=search) | 
                Q(user__first_name__icontains=search) | 
                Q(user__last_name__icontains=search)
            )
        return qs
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['current_year'] = timezone.now().year
        context['selected_year'] = self.request.GET.get('year', timezone.now().year)
        return context

class GenerateAllocationsView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'leave.manage_types'
    
    def post(self, request):
        year = request.POST.get('year', timezone.now().year)
        try:
            count = LeaveBalanceService.generate_yearly_allocations(int(year))
            messages.success(request, f"Generated {count} allocations for {year}.")
        except Exception as e:
            messages.error(request, f"Error generating allocations: {str(e)}")
            
        return redirect('leaves:admin_allocations')

class AdminLeaveOverviewView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = User
    template_name = 'leaves/admin/admin_overview.html'
    context_object_name = 'employees'
    permission_required = 'leave.view_team' # HR/Admins
    paginate_by = 10
    
    def get_queryset(self):
        qs = User.objects.filter(is_active=True).exclude(is_superuser=True).exclude(roles__name='Client').order_by('first_name')
        search = self.request.GET.get('search')
        if search:
            qs = qs.filter(
                Q(email__icontains=search) | 
                Q(first_name__icontains=search) | 
                Q(last_name__icontains=search)
            )
        return qs
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        year = timezone.now().year
        
        # Precompute balances for displayed employees
        # This is n+1 intensive if not careful, but LeaveBalanceService fetches per user.
        # For a list view, this might be slow. Optimization: Fetch all allocations for these users.
        
        employee_data = []
        for user in context['employees']:
            balances = LeaveBalanceService.get_user_leave_balance(user, year)
            employee_data.append({
                'user': user,
                'balances': balances
            })
            
        context['employee_data'] = employee_data
        context['year'] = year
        return context

class UserLeaveAllocationUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = UserLeaveAllocation
    fields = ['allocated_days', 'carried_forward_days']
    template_name = 'leaves/admin/allocation_form.html'
    success_url = reverse_lazy('leaves:admin_allocations')
    permission_required = 'leave.manage_types'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = f"Edit Allocation: {self.object.user} - {self.object.leave_type} ({self.object.year})"
        return context

from .forms import LeavePolicyForm

class LeavePolicyCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = LeavePolicy
    form_class = LeavePolicyForm
    template_name = 'leaves/admin/policy_form.html'
    success_url = reverse_lazy('leaves:admin_policies')
    permission_required = 'leave.manage_types'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Add Leave Policy"
        return context

class LeavePolicyUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    model = LeavePolicy
    form_class = LeavePolicyForm
    template_name = 'leaves/admin/policy_form.html'
    success_url = reverse_lazy('leaves:admin_policies')
    permission_required = 'leave.manage_types'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = "Edit Leave Policy"
        return context
