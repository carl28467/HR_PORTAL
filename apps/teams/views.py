from django.views.generic import ListView, DetailView, CreateView, UpdateView, FormView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Team, TeamMember, TeamProject
from .forms import TeamForm, TeamMemberForm
from .services import TeamService
from apps.projects.models import Project

class TeamListView(LoginRequiredMixin, ListView):
    model = Team
    template_name = 'teams/team_list.html'
    context_object_name = 'teams'

    def get_queryset(self):
        from apps.core.utils import USER_TYPE_ADMIN
        # Admins see all teams, Employees see only their teams
        # Use get_user_type helper or check perms
        user = self.request.user
        if user.is_superuser or user.has_perm('team.create'): # Simplification for Admin
             return Team.objects.all()
        else:
             from apps.teams.services import TeamService
             return TeamService(user).get_user_teams(user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create_team'] = self.request.user.has_perm('team.create')
        return context

class TeamDetailView(LoginRequiredMixin, DetailView):
    model = Team
    template_name = 'teams/team_detail.html'
    context_object_name = 'team'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        service = TeamService(self.request.user)
        # context['members'] = service.get_team_members(self.object.id) # removed from service api?
        context['members'] = TeamMember.objects.filter(team=self.object).select_related('user')
        
        # Update: Fetch projects where this team is assigned (FK)
        # Old method: TeamProject (M2M) - Deprecated for this feature?
        # User prompt says "Admin -> Project Detail -> Allocate Team". That sets Project.assigned_team.
        # So we must query Project.assigned_team.
        context['team_projects'] = Project.objects.filter(assigned_team=self.object).select_related('client')
        
        # Tasks:
        # Show tasks for projects linked to this team.
        # Filter by visibility (TaskService.get_visible_tasks(user))
        project_ids = context['team_projects'].values_list('id', flat=True)
        from apps.projects.services import TaskService
        visible_tasks = TaskService.get_visible_tasks(self.request.user)
        context['tasks'] = visible_tasks.filter(project_id__in=project_ids).select_related('assigned_to', 'project', 'created_by').order_by('priority', 'deadline')
        
        context['can_update'] = self.request.user.has_perm('team.manage_members')
        context['can_manage_members'] = self.request.user.has_perm('team.manage_members')
        return context

class TeamCreateView(LoginRequiredMixin, CreateView):
    model = Team
    form_class = TeamForm
    template_name = 'teams/team_form.html'
    success_url = reverse_lazy('teams:list')

    def form_valid(self, form):
        service = TeamService(self.request.user)
        try:
            team = service.create_team(
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description']
            )
            
            # Handle initial members
            lead = form.cleaned_data.get('lead')
            members = form.cleaned_data.get('members')
            
            if lead:
                try:
                    service.add_member(team.id, lead.id, role='LEAD')
                except Exception as e:
                    # If lead addition fails (e.g. visibility), warn but don't fail team creation
                    messages.warning(self.request, f"Team created, but failed to add Lead: {e}")

            if members:
                for member in members:
                    # Avoid duplicate add if lead is also in members list
                    if lead and member.id == lead.id:
                        continue
                    try:
                        service.add_member(team.id, member.id, role='MEMBER')
                    except Exception as e:
                        messages.warning(self.request, f"Failed to add member {member}: {e}")

            messages.success(self.request, "Team created successfully.")
            return redirect(reverse('teams:detail', kwargs={'pk': team.pk}))
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class TeamUpdateView(LoginRequiredMixin, UpdateView):
    model = Team
    form_class = TeamForm
    template_name = 'teams/team_form.html'
    
    def get_success_url(self):
        return reverse('teams:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        service = TeamService(self.request.user)
        try:
            service.update_team(
                team_id=self.object.pk,
                name=form.cleaned_data['name'],
                description=form.cleaned_data['description'],
                is_active=form.cleaned_data['is_active']
            )
            messages.success(self.request, "Team updated successfully.")
            return redirect(self.get_success_url())
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
            form.add_error(None, str(e))
            return self.form_invalid(form)

from django.views.generic import RedirectView

class MyTeamRedirectView(LoginRequiredMixin, RedirectView):
    def get_redirect_url(self, *args, **kwargs):
        user = self.request.user
        if user.is_superuser or user.has_perm('team.create'):
            # Admin / Manager -> List View
            return reverse('teams:list')
        else:
            # Employee -> Detail View of their team
            from apps.teams.services import TeamService
            teams = TeamService(user).get_user_teams(user)
            if teams.exists():
                return reverse('teams:detail', kwargs={'pk': teams.first().pk})
            else:
                # No team -> List View (which will show empty or "No Team")
                return reverse('teams:list')
