from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.exceptions import ValidationError
from .models import TimeCard
from .services import TimeCardService

class ClockInView(LoginRequiredMixin, View):
    def post(self, request):
        try:
            TimeCardService.clock_in(request.user)
            messages.success(request, "Clocked in successfully.")
        except ValidationError as e:
            messages.error(request, str(e))
        return redirect('dashboard')

class ClockOutView(LoginRequiredMixin, View):
    def post(self, request):
        try:
            TimeCardService.clock_out(request.user)
            messages.success(request, "Clocked out successfully.")
        except ValidationError as e:
            messages.error(request, str(e))
        return redirect('dashboard')

class SubmitTimeCardView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            TimeCardService.submit_timecard(request.user, pk)
            messages.success(request, "Time card submitted for approval.")
        except ValidationError as e:
            messages.error(request, str(e))
        return redirect('timecards:my_list')

class MyTimeCardsListView(LoginRequiredMixin, ListView):
    model = TimeCard
    template_name = 'timecards/my_timecards.html'
    context_object_name = 'timecards'

    def get_queryset(self):
        return TimeCardService.get_my_timecards(self.request.user)

class TeamTimeCardsListView(LoginRequiredMixin, ListView):
    model = TimeCard
    template_name = 'timecards/team_timecards.html'
    context_object_name = 'timecards'

    def get_queryset(self):
        qs = TimeCardService.get_team_timecards(self.request.user)
        
        # Filter by Status
        status = self.request.GET.get('status')
        if status and status != 'all':
            if ',' in status:
                statuses = [s.upper() for s in status.split(',')]
                qs = qs.filter(status__in=statuses)
            else:
                qs = qs.filter(status=status.upper())
        
        # Filter by Employee (Admin/Supervisor only)
        employee_id = self.request.GET.get('employee')
        if employee_id:
            qs = qs.filter(user_id=employee_id)
            
        # Filter by Date (Month/Year)
        month = self.request.GET.get('month')
        year = self.request.GET.get('year')
        if month and year:
            qs = qs.filter(date__month=month, date__year=year)
        elif year:
            qs = qs.filter(date__year=year)
            
        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Cast query params to correct type for template comparison
        emp_id = self.request.GET.get('employee', '')
        context['current_employee'] = int(emp_id) if emp_id.isdigit() else None
        
        m_str = self.request.GET.get('month', '')
        context['current_month'] = int(m_str) if m_str.isdigit() else None
        
        y_str = self.request.GET.get('year', '')
        context['current_year'] = int(y_str) if y_str.isdigit() else None

        context['current_status'] = self.request.GET.get('status', 'all')
        
        # Status Buttons Configuration for Template Loop
        context['status_buttons'] = [
            ('open', 'Active (Open)', 'primary'),
            ('submitted', 'Pending', 'warning'),
            ('approved', 'Approved', 'success'),
            ('rejected', 'Rejected', 'danger'),
            ('all', 'All', 'secondary'),
        ]

        # Dropdown data
        from django.contrib.auth import get_user_model
        User = get_user_model()
        # Admin gets all users, Supervisor gets reports
        if self.request.user.is_superuser or self.request.user.is_staff:
             context['employees'] = User.objects.filter(is_active=True).order_by('first_name')
        else:
             context['employees'] = User.objects.filter(reports_to=self.request.user, is_active=True).order_by('first_name')
        
        # Date filter options
        import datetime
        today = datetime.date.today()
        context['years'] = range(today.year - 1, today.year + 2)
        context['months'] = [
            (1, 'Jan'), (2, 'Feb'), (3, 'Mar'), (4, 'Apr'), (5, 'May'), (6, 'Jun'),
            (7, 'Jul'), (8, 'Aug'), (9, 'Sep'), (10, 'Oct'), (11, 'Nov'), (12, 'Dec')
        ]
             
        return context

class ApproveTimeCardView(LoginRequiredMixin, View):
    def post(self, request, pk):
        try:
            TimeCardService.approve_timecard(request.user, pk)
            messages.success(request, "Time card approved.")
        except ValidationError as e:
            messages.error(request, str(e))
        return redirect('timecards:team_list')

class RejectTimeCardView(LoginRequiredMixin, View):
    def post(self, request, pk):
        reason = request.POST.get('reason')
        if not reason:
             messages.error(request, "Rejection reason is required.")
             return redirect('timecards:team_list')

        try:
            TimeCardService.reject_timecard(request.user, pk, reason)
            messages.warning(request, "Time card rejected.")
        except ValidationError as e:
            messages.error(request, str(e))
        return redirect('timecards:team_list')
