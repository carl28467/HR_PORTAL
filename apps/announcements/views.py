from django.views.generic import CreateView, ListView, View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.urls import reverse_lazy
from django.contrib import messages
from django.http import HttpResponseForbidden

from .models import Announcement
from .services import AnnouncementService
from .forms import AnnouncementForm
from apps.core.utils import get_user_type, USER_TYPE_CLIENT

class AnnouncementCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    model = Announcement
    form_class = AnnouncementForm
    template_name = 'announcements/create.html'
    permission_required = 'announcements.create_announcement'
    success_url = reverse_lazy('announcements:list')

    def form_valid(self, form):
        # Use service to create (though CreateView tries to save itself, we can override or just use form)
        # Service pattern enforces consistent logic.
        # But CreateView with form_valid is easier. 
        # Requirement: "Service enforces audience filtering". 
        # Requirement: "Service Layer (Mandatory): create_announcement(admin, data)"
        
        # We'll intercept save to use service.
        AnnouncementService.create_announcement(self.request.user, form.cleaned_data)
        messages.success(self.request, "Announcement created successfully.")
        return redirect(self.success_url)

class AnnouncementListView(LoginRequiredMixin, ListView):
    model = Announcement
    template_name = 'announcements/list.html'
    context_object_name = 'announcements'

    def get_queryset(self):
        # If user has manage permission, show all (Admin/Manager view)
        if self.request.user.has_perm('announcements.view_announcement'):
             return AnnouncementService.get_all_announcements_for_admin(self.request.user)
        
        # Otherwise, show only relevant published announcements (Employee/User view)
        return AnnouncementService.get_announcements_for_user(self.request.user)

class AnnouncementPublishView(LoginRequiredMixin, PermissionRequiredMixin, View):
    permission_required = 'announcements.publish_announcement'

    def post(self, request, pk):
        announcement = get_object_or_404(Announcement, pk=pk)
        try:
            AnnouncementService.publish_announcement(request.user, announcement)
            messages.success(request, "Announcement published.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('announcements:list')

# Dashboard Widgets / API
class EmployeeAnnouncementWidgetView(LoginRequiredMixin, ListView):
    template_name = 'announcements/includes/widget.html'
    context_object_name = 'announcements'

    def get_queryset(self):
        return AnnouncementService.get_announcements_for_user(self.request.user)[:5] # Show top 5

class ClientAnnouncementWidgetView(LoginRequiredMixin, ListView):
    template_name = 'announcements/includes/widget.html'
    context_object_name = 'announcements'

    def get_queryset(self):
        return AnnouncementService.get_announcements_for_user(self.request.user)[:5]

from django.views.generic import DetailView

class AnnouncementDetailView(LoginRequiredMixin, DetailView):
    model = Announcement
    template_name = 'announcements/detail.html'
    context_object_name = 'announcement'

    def get_queryset(self):
        # Enforce visibility!
        # Re-use service logic or filter manually.
        # Service returns a list/queryset. 
        # We can just call get_announcements_for_user to get the base queryset.
        return AnnouncementService.get_announcements_for_user(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user_type = get_user_type(self.request.user)
        if user_type == USER_TYPE_CLIENT:
            context['base_template'] = 'base/base_portal.html'
        else:
            context['base_template'] = 'base/base_custom.html'
        return context
