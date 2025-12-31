from django.views.generic import ListView, CreateView, View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from .models import LeaveRequest
from .forms import LeaveRequestForm, LeaveActionForm
from .services import LeaveService, LeaveBalanceService
from django.utils import timezone
from django.core.exceptions import PermissionDenied, ValidationError

class LeaveRequestCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leaves/leave_request_form.html'
    permission_required = 'leaves.request_leave'
    success_url = reverse_lazy('leaves:my_list')

    def form_valid(self, form):
        try:
            LeaveService.request_leave(
                user=self.request.user,
                leave_type_id=form.cleaned_data['leave_type'].id,
                start_date=form.cleaned_data['start_date'],
                end_date=form.cleaned_data['end_date'],
                reason=form.cleaned_data['reason']
            )
            messages.success(self.request, "Leave requested successfully.")
            return redirect(self.success_url)
        except ValidationError as e:
            form.add_error(None, e)
            return self.form_invalid(form)

class MyLeaveListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = LeaveRequest
    template_name = 'leaves/my_leave_list.html'
    context_object_name = 'leaves'
    permission_required = 'leaves.view_own_leave'
    paginate_by = 10

    def get_queryset(self):
        return LeaveService.get_my_leaves(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['leave_balance'] = LeaveBalanceService.get_user_leave_balance(self.request.user, timezone.now().year)
        return context

class TeamLeaveListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    model = LeaveRequest
    template_name = 'leaves/team_leave_list.html'
    context_object_name = 'leaves'
    permission_required = 'leaves.view_team_leave'
    paginate_by = 10

    def get_queryset(self):
        return LeaveService.get_pending_leaves_for_approver(self.request.user)
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['action_form'] = LeaveActionForm() # For modals
        return context

class LeaveActionView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'leaves.approve_leave'

    def post(self, request, pk):
        action = request.POST.get('action')
        note = request.POST.get('note', '')
        
        try:
            if action == 'approve':
                LeaveService.approve_leave(request.user, pk, note)
                messages.success(request, "Leave approved.")
            elif action == 'reject':
                LeaveService.reject_leave(request.user, pk, note)
                messages.warning(request, "Leave rejected.")
            else:
                messages.error(request, "Invalid action.")
        except (PermissionDenied, ValidationError) as e:
            messages.error(request, str(e))
        
        return redirect('leaves:team_list')
