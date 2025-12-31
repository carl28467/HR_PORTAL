from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from django.shortcuts import render
from .forms import LoginForm
from django.http import JsonResponse
from django.views import View
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q

User = get_user_model()

class CustomLoginView(auth_views.LoginView):
    template_name = 'accounts/login.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True
    
    def get_success_url(self):
        from apps.core.utils import get_user_type, USER_TYPE_ADMIN, USER_TYPE_CLIENT
        
        user_type = get_user_type(self.request.user)
        
        if user_type == USER_TYPE_CLIENT:
            return reverse_lazy('portal:dashboard')
        elif user_type == USER_TYPE_ADMIN:
             # Admin Dashboard
             return reverse_lazy('admin_dashboard')
        else:
            # Employee Dashboard (default for internal)
            return reverse_lazy('dashboard')

class CustomLogoutView(auth_views.LogoutView):
    next_page = reverse_lazy('accounts:login')

class UserAutocompleteView(LoginRequiredMixin, View):
    def get(self, request):
        query = request.GET.get('q', '')
        users = User.objects.filter(is_active=True)
        
        if query:
            users = users.filter(
                Q(username__icontains=query) | 
                Q(first_name__icontains=query) | 
                Q(last_name__icontains=query)
            )[:10]
        else:
            users = users[:10]
            
        results = []
        for user in users:
            results.append({
                'key': user.username,
                'value': user.get_full_name() or user.username
            })
            
        return JsonResponse(results, safe=False)

from django.views.generic import UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    model = User
    fields = ['first_name', 'last_name', 'email', 'avatar'] # Adjust fields as needed
    template_name = 'accounts/profile_form.html'
    success_url = reverse_lazy('accounts:profile_edit')
    
    def get_object(self):
        return self.request.user

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.core.utils import get_user_type, USER_TYPE_CLIENT
        
        user_type = get_user_type(self.request.user)
        if user_type == USER_TYPE_CLIENT:
            context['base_template'] = 'base/base_portal.html'
        else:
            context['base_template'] = 'base/base_custom.html'
        return context

    def get_success_url(self):
        from django.contrib import messages
        from apps.core.utils import get_user_type, USER_TYPE_CLIENT
        
        messages.success(self.request, "Profile updated successfully.")
        
        user_type = get_user_type(self.request.user)
        if user_type == USER_TYPE_CLIENT:
            return reverse_lazy('portal:dashboard')
        return reverse_lazy('accounts:profile_edit')

class CustomPasswordChangeView(LoginRequiredMixin, auth_views.PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:profile_edit')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        from apps.core.utils import get_user_type, USER_TYPE_CLIENT
        
        user_type = get_user_type(self.request.user)
        if user_type == USER_TYPE_CLIENT:
            context['base_template'] = 'base/base_portal.html'
        else:
            context['base_template'] = 'base/base_custom.html'
        return context

    def form_valid(self, form):
        from django.contrib import messages
        messages.success(self.request, "Password changed successfully.")
        return super().form_valid(form)

