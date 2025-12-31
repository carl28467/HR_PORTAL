from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from .services import ClientService
from apps.projects.models import Project
from . import forms

class ClientListView(LoginRequiredMixin, ListView):
    template_name = "clients/client_list.html"
    context_object_name = "clients"

    def get_queryset(self):
        service = ClientService(self.request.user)
        return service.get_visible_clients()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create_client'] = self.request.user.has_perm('client.create')
        return context

class ClientDetailView(LoginRequiredMixin, DetailView):
    template_name = "clients/client_detail.html"
    context_object_name = "client"

    def get_object(self):
        service = ClientService(self.request.user)
        return service.get_client(self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Explicit Permission Flags
        context['can_update'] = self.request.user.has_perm('client.update')
        context['can_archive'] = self.request.user.has_perm('client.archive')
        context['can_assign_user'] = self.request.user.has_perm('client.assign_user')
        
        # Related data permissions (for buttons/links)
        context['can_create_project'] = self.request.user.has_perm('project.create')
        context['can_view_chat'] = self.request.user.has_perm('chat.view') 
        
        # Calculate 'can_chat' for the specific client
        can_chat = False
        if self.request.user.is_superuser:
            can_chat = True
        else:
            # Check ClientMember permission
            membership = self.object.members.filter(user=self.request.user).first()
            if membership and membership.can_chat:
                can_chat = True
            
            # Check Team Assignment (New Requirement)
            elif self.object.projects.filter(
                Q(assigned_team__members__user=self.request.user) |
                Q(assigned_teams__team__members__user=self.request.user)
            ).exclude(status='archived').exists():
                can_chat = True
                
        context['can_chat'] = can_chat
        
        # Filter Project Requests (Admins only)
        if self.request.user.is_superuser or self.request.user.is_staff:
            context['project_requests'] = self.object.project_requests.all()
        else:
            context['project_requests'] = []

        # Filter Projects (Visible to user)
        if self.request.user.is_superuser or self.request.user.is_staff:
            context['projects'] = self.object.projects.all()
        else:
            # Show projects the user is a member of OR linked via Team assignment
            # Similar logic to TaskService.get_visible_tasks or manual filter
            user = self.request.user
            context['projects'] = self.object.projects.filter(
                Q(members__user=user) |
                Q(assigned_team__members__user=user) |
                Q(assigned_teams__team__members__user=user)
            ).distinct()

        return context

class ClientRegistrationView(CreateView):
    template_name = "clients/register.html"
    form_class = forms.ClientRegistrationForm
    success_url = "/auth/login/?registered=true" # Redirect to login after registration

    def form_valid(self, form):
        # The form.save() handles user creation, client creation, and linkage
        self.object = form.save()
        return super().form_valid(form)

