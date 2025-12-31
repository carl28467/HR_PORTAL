from django.views.generic import ListView, DetailView, FormView, View
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.contrib import messages
from .models import ProjectRequest
from .services import ProjectRequestService

class AdminRequestMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_app_permission('project_request.review'):
             from django.core.exceptions import PermissionDenied
             raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)

class AdminRequestListView(AdminRequestMixin, ListView):
    template_name = "project_requests/admin_request_list.html"
    context_object_name = "requests"

    def get_queryset(self):
        return ProjectRequest.objects.all().order_by('-created_at')

class AdminRequestDetailView(AdminRequestMixin, DetailView):
    template_name = "project_requests/admin_request_detail.html"
    context_object_name = "req"
    model = ProjectRequest

    def post(self, request, *args, **kwargs):
        # Handle Quick Actions (Accept/Reject) if they are simple buttons
        # Or redirect to specific action views.
        # Let's use separate views for clarity or handle here.
        # If separate views, we just use this for display.
        return self.get(request, *args, **kwargs)

class AdminRequestAcceptView(AdminRequestMixin, View):
    def post(self, request, pk):
        service = ProjectRequestService(request.user)
        try:
            service.accept_project_request(pk, request.user)
            messages.success(request, "Request accepted and project created.")
        except Exception as e:
            messages.error(request, f"Error accepting request: {e}")
        
        return redirect('requests:admin_detail', pk=pk)

class AdminRequestRejectView(AdminRequestMixin, View):
    def post(self, request, pk):
        reason = request.POST.get('reason', '')
        service = ProjectRequestService(request.user)
        try:
            service.reject_project_request(pk, request.user, reason=reason)
            messages.success(request, "Request rejected.")
        except Exception as e:
            messages.error(request, f"Error rejecting request: {e}")
        
        return redirect('requests:admin_detail', pk=pk)
