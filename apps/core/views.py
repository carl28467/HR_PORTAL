from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import redirect
from django.core.exceptions import PermissionDenied
from apps.projects.services import TaskService, ProjectService
from .utils import get_user_type, USER_TYPE_ADMIN, USER_TYPE_EMPLOYEE

def root_redirect(request):
    if request.user.is_authenticated:
        # Check for Client Role directly or via utils if improved
        if request.user.roles.filter(name='Client').exists():
            return redirect('portal:dashboard')
        # Employees/Admins go to main dashboard
        return redirect('dashboard')
    # Guests go to Login
    return redirect('accounts:login')

class AdminDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'core/admin_dashboard.html'
    
    def test_func(self):
        return get_user_type(self.request.user) == USER_TYPE_ADMIN
        
    
    def handle_no_permission(self):
        # Redirect employees to their dashboard, but strict requirement says "Return HTTP 403"
        if self.request.user.is_authenticated:
            raise PermissionDenied("You do not have access to the Admin Dashboard.")
        return super().handle_no_permission()
        
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # Calendar Widgets
        from apps.calendar.services import CalendarService
        from django.utils import timezone
        
        calendar_service = CalendarService(user)
        today = timezone.now()
        next_week = today + timezone.timedelta(days=7)
        
        context['upcoming_events'] = calendar_service.get_user_calendar(user, start_date=today, end_date=next_week).order_by('start_datetime')[:5]
        context['upcoming_deadlines'] = calendar_service.get_user_reminders(user, start_date=today).order_by('remind_at')[:5]
        
        # Personal Productivity
        from apps.personal_todos.services import PersonalTodoService
        from apps.personal_notes.services import PersonalNoteService
        
        context['latest_todos'] = PersonalTodoService.get_user_todos(user).filter(is_completed=False)[:5]
        context['latest_notes'] = PersonalNoteService.get_user_notes(user)[:5]



        # Time Cards (Admin sees all pending)
        from apps.timecards.models import TimeCard
        context['pending_timecards_count'] = TimeCard.objects.filter(status=TimeCard.Status.SUBMITTED).count()

        return context

class EmployeeDashboardView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'dashboard.html' # keeping existing name for now, but content will change
    
    def test_func(self):
        # Employees and Admins CAN access this? 
        # Requirement: "Employees must NEVER land on Admin dashboard". 
        # Does Admin use this? "Admins see full navigation".
        # Usually Admins have their own dashboard.
        # But can Admin view Employee dashboard? Probably yes, but let's restrict to Employee/Admin.
        # Actually, "Employee Dashboard... Answer only: What work is assigned to me?".
        # Admin might want to see their own assigned work too?
        # Let's allow Admin and Employee.
        user_type = get_user_type(self.request.user)
        return user_type in [USER_TYPE_EMPLOYEE, USER_TYPE_ADMIN]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        
        # My Tasks
        # My Tasks
        # TaskService is now static and doesn't hold state.
        # We need to use `get_visible_tasks` equivalent logic.
        from apps.projects.services import TaskService
        visible_tasks = TaskService.get_visible_tasks(user)
        context['my_tasks'] = visible_tasks.filter(assigned_to=user)
        
        # My Projects
        project_service = ProjectService(user)
        # Projects visible via ClientMember
        context['my_projects'] = project_service.get_visible_projects()

        # My Teams
        from apps.teams.services import TeamService
        team_service = TeamService(user)
        context['my_teams'] = team_service.get_user_teams(user)

        # My Leaves
        from apps.leaves.services import LeaveService, LeaveBalanceService
        from django.utils import timezone
        
        context['my_leaves'] = LeaveService.get_my_leaves(user)
        context['leave_balance'] = LeaveBalanceService.get_user_leave_balance(user, timezone.now().year)
        
        # Calendar Widgets
        from apps.calendar.services import CalendarService
        calendar_service = CalendarService(user)
        
        today = timezone.now()
        next_week = today + timezone.timedelta(days=7)
        
        context['upcoming_events'] = calendar_service.get_user_calendar(user, start_date=today, end_date=next_week).order_by('start_datetime')[:5]
        
        # Deadlines (CalendarReminders)
        # Note: ReminderService is internal, we use CalendarService to fetch.
        # But CalendarService doesn't wrap Reminders directly in get_user_calendar (it returns events). 
        # I added get_user_reminders.
        context['upcoming_deadlines'] = calendar_service.get_user_reminders(user, start_date=today).order_by('remind_at')[:5]

        # Announcements
        from apps.announcements.services import AnnouncementService
        context['announcements'] = AnnouncementService.get_announcements_for_user(user)[:5]

        from apps.personal_todos.services import PersonalTodoService
        from apps.personal_notes.services import PersonalNoteService
        
        context['latest_todos'] = PersonalTodoService.get_user_todos(user).filter(is_completed=False)[:5]
        context['latest_notes'] = PersonalNoteService.get_user_notes(user)[:5]

        # Time Cards
        from apps.timecards.models import TimeCard
        from apps.timecards.services import TimeCardService
        
        # Today's card for Clock In/Out
        context['today_timecard'] = TimeCard.objects.filter(user=user, date=timezone.now().date()).first()
        
        # Pending Reviews (if supervisor)
        context['pending_reviews_count'] = TimeCardService.get_team_timecards(user).filter(status=TimeCard.Status.SUBMITTED).count()

        return context
