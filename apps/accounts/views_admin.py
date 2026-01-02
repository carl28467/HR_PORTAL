from django.views.generic import ListView, FormView, UpdateView, DetailView, DeleteView
from django.views.generic import ListView, FormView, UpdateView, DetailView, DeleteView
from django.db.models.deletion import ProtectedError
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.contrib.auth import get_user_model
from .forms import EmployeeCreationForm, EmployeeUpdateForm
from apps.accounts.services import UserService
from apps.teams.models import TeamMember

User = get_user_model()

class EmployeeListView(LoginRequiredMixin, ListView):
    template_name = "accounts/employee_list.html"
    context_object_name = "employees"
    
    def get_queryset(self):
        # List all active users (employees + admins) - Exclude Clients
        return User.objects.filter(is_active=True).exclude(roles__name='Client').order_by('email')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['can_create_user'] = self.request.user.has_perm('user.create')
        return context

class EmployeeCreateView(LoginRequiredMixin, FormView):
    template_name = "accounts/employee_form.html"
    form_class = EmployeeCreationForm
    success_url = reverse_lazy('accounts:employee_list')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_perm('user.create'):
            messages.error(request, "You do not have permission to create users.")
            return redirect('accounts:employee_list')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        service = UserService(self.request.user)
        try:
            service.create_user(
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                employee_id=form.cleaned_data.get('employee_id'),
                phone_number=form.cleaned_data.get('phone_number'),
                address=form.cleaned_data.get('address'),
                avatar=form.cleaned_data.get('avatar'),
                role_name=form.cleaned_data['role'].name if form.cleaned_data['role'] else None,
                team_id=None,
                reports_to_id=form.cleaned_data['reports_to'].id if form.cleaned_data['reports_to'] else None
            )
            messages.success(self.request, "Employee created successfully.")
            return super().form_valid(form)
        except Exception as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class EmployeeUpdateView(LoginRequiredMixin, FormView):
    template_name = "accounts/employee_form.html"
    form_class = EmployeeUpdateForm
    success_url = reverse_lazy('accounts:employee_list')

    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_perm('user.update'):
            messages.error(request, "You do not have permission to update users.")
            return redirect('accounts:employee_list')
        return super().dispatch(request, *args, **kwargs)

    def get_initial(self):
        user = get_object_or_404(User, pk=self.kwargs['pk'])
        initial = {
            'first_name': user.first_name,
            'last_name': user.last_name,
            'email': user.email, # Ensure email is shown if form has it, though not editable usually in this form
            'is_active': user.is_active,
            'employee_id': user.employee_id,
            'phone_number': user.phone_number,
            'address': user.address,
            'address': user.address,
            'avatar': user.avatar,
            'reports_to': user.reports_to,
        }
        # Get first role for now (simplification)
        if user.roles.exists():
            initial['role'] = user.roles.first()
        

            
        return initial

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['is_update'] = True
        context['target_user'] = get_object_or_404(User, pk=self.kwargs['pk'])
        return context

    def form_valid(self, form):
        user = get_object_or_404(User, pk=self.kwargs['pk'])
        service = UserService(self.request.user)
        
        data = {
            'first_name': form.cleaned_data['first_name'],
            'last_name': form.cleaned_data['last_name'],
            'is_active': form.cleaned_data['is_active'],
            'employee_id': form.cleaned_data.get('employee_id'),
            'phone_number': form.cleaned_data.get('phone_number'),
            'address': form.cleaned_data.get('address'),
            'reports_to': form.cleaned_data.get('reports_to'),
        }
        
        files = {}
        if form.cleaned_data.get('avatar'):
             files['avatar'] = form.cleaned_data['avatar']

        if form.cleaned_data['role']:
            data['roles'] = [form.cleaned_data['role'].name]
        else:
             data['roles'] = [] # Or handle removal?
             

            
        try:
            service.update_user(user, data, files=files)
            messages.success(self.request, "Employee updated successfully.")
            return super().form_valid(form)
        except Exception as e:
             form.add_error(None, str(e))
             return self.form_invalid(form)

class EmployeeDetailView(LoginRequiredMixin, DetailView):
    model = User
    template_name = "accounts/employee_detail.html"
    context_object_name = "employee"
    
    def get_queryset(self):
        return User.objects.all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Add role history
        context['role_history'] = self.object.role_history.all()
        # Add team info
        # Add team info (List of memberships)
        context['team_memberships'] = TeamMember.objects.filter(user=self.object).select_related('team')
        return context

class EmployeeDeleteView(LoginRequiredMixin, DeleteView):
    model = User
    template_name = "accounts/employee_confirm_delete.html"
    success_url = reverse_lazy('accounts:employee_list')
    context_object_name = "employee"

    def dispatch(self, request, *args, **kwargs):
        if not request.user.has_perm('user.delete'):
            messages.error(request, "You do not have permission to delete users.")
            return redirect('accounts:employee_list')
        return super().dispatch(request, *args, **kwargs)

    def delete(self, request, *args, **kwargs):
        user = self.get_object()
        if user == request.user:
             messages.error(request, "You cannot delete yourself.")
             return redirect('accounts:employee_list')
             
        try:
            # Manually delete to ensure we catch the ProtectedError
            user.delete()
            messages.success(request, f"Employee {user.email} deleted successfully.")
            return redirect(self.success_url)
        except ProtectedError as e:
             # Handle protected foreign keys
             protected_objects = list(e.protected_objects)
             msg = f"Cannot delete employee because they are referenced by {len(protected_objects)} objects (e.g., {protected_objects[0]._meta.verbose_name}). Please reassign these items first."
             messages.error(request, msg)
             return redirect('accounts:employee_list')
        except Exception as e:
             # Fallback to catch everything and show type for debugging if needed
             if "ProtectedError" in type(e).__name__:
                 # Should have been caught above, but just in case
                 messages.error(request, f"Cannot delete: Referenced by protected objects. ({e})")
             else:
                 messages.error(request, f"Could not delete user: {type(e).__name__} - {e}")
             return redirect('accounts:employee_list')
