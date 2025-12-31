from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from django.contrib import messages
from .models import ProjectRequest
from .forms import ProjectRequestForm
from .services import ProjectRequestService
from apps.clients.services import ClientService

class RequestMixin(LoginRequiredMixin):
    pass

class ProjectRequestListView(RequestMixin, ListView):
    template_name = "project_requests/request_list.html"
    context_object_name = "requests"

    def get_queryset(self):
        # Determine client
        client_service = ClientService(self.request.user)
        # Assuming user has one client or we pick the first visible
        # For simplicity in this phase, we use the first one.
        client = client_service.get_visible_clients().first()
        if not client:
            return ProjectRequest.objects.none()
        
        service = ProjectRequestService(self.request.user)
        return service.get_client_requests(client)

class ProjectRequestDetailView(RequestMixin, DetailView):
    # template_name = "project_requests/request_detail.html" # Dynamic now
    context_object_name = "req"

    def get_template_names(self):
        if self.request.user.has_app_permission('project_request.review'):
            return ["project_requests/request_detail_admin.html"]
        return ["project_requests/request_detail.html"]

    def get_object(self):
        service = ProjectRequestService(self.request.user)
        return service.get_request(self.kwargs['pk'])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_review'] = self.request.user.has_app_permission('project_request.review')
        return context

class ProjectRequestCreateView(RequestMixin, CreateView):
    template_name = "project_requests/request_form.html"
    form_class = ProjectRequestForm
    success_url = reverse_lazy('requests:list') # assuming namespace 'requests'

    def form_valid(self, form):
        client_service = ClientService(self.request.user)
        
        client_id = self.request.GET.get('client_id')
        if client_id:
            try:
                client = client_service.get_client(client_id)
            except Exception: # Handle not found or permission denied
                client = None
        else:
            client = client_service.get_visible_clients().first()
            
        if not client:
            form.add_error(None, "No valid client profile found for your account.")
            return self.form_invalid(form)

        service = ProjectRequestService(self.request.user)
        try:
            service.create_project_request(client, form.cleaned_data)
            return redirect(self.success_url)
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class ProjectRequestApproveView(RequestMixin, View):
    def post(self, request, pk):
        service = ProjectRequestService(request.user)
        try:
            service.accept_project_request(pk, request.user)
            messages.success(request, "Project request accepted and project created.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('requests:detail', pk=pk)

class ProjectRequestRejectView(RequestMixin, View):
    def post(self, request, pk):
        service = ProjectRequestService(request.user)
        reason = request.POST.get('reason', '')
        try:
            service.reject_project_request(pk, request.user, reason=reason)
            messages.success(request, "Project request rejected.")
        except Exception as e:
            messages.error(request, str(e))
        return redirect('requests:detail', pk=pk)
