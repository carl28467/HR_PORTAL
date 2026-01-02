from django.views.generic import ListView, DetailView, CreateView, UpdateView, FormView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy, reverse
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from .models import Client, ClientMember
from .forms import ClientForm, ClientMemberForm
from .services import ClientService

class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    success_url = reverse_lazy('clients:list')

    def form_valid(self, form):
        service = ClientService(self.request.user)
        try:
            # We use service to ensure audit logging / permission checking
            # Passing full cleaned_data so service can handle user creation if passwords provided
            self.object = service.create_client(form.cleaned_data)
            messages.success(self.request, "Client created successfully.")
            return redirect(self.get_success_url())
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class ClientUpdateView(LoginRequiredMixin, UpdateView):
    model = Client
    form_class = ClientForm
    template_name = 'clients/client_form.html'
    
    def get_success_url(self):
        return reverse('clients:detail', kwargs={'pk': self.object.pk})

    def form_valid(self, form):
        service = ClientService(self.request.user)
        try:
            service.update_client(self.object.pk, form.cleaned_data)
            messages.success(self.request, "Client updated successfully.")
            return redirect(self.get_success_url())
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class ClientMemberAddView(LoginRequiredMixin, FormView):
    template_name = 'clients/client_member_form.html'
    form_class = ClientMemberForm
    
    def get_success_url(self):
        return reverse('clients:detail', kwargs={'pk': self.kwargs['pk']})

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['client'] = get_object_or_404(Client, pk=self.kwargs['pk'])
        return context

    def form_valid(self, form):
        service = ClientService(self.request.user)
        try:
            service.assign_user(
                client_id=self.kwargs['pk'],
                user_id=form.cleaned_data['user'].id,
                role=form.cleaned_data['role']
            )
            messages.success(self.request, "User assigned to client successfully.")
            return redirect(self.get_success_url())
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)
