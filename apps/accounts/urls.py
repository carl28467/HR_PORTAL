from django.urls import path, reverse_lazy
from .views import CustomLoginView, CustomLogoutView
from . import views_admin
from . import views
from django.contrib.auth import views as auth_views

app_name = 'accounts'

urlpatterns = [
    path('login/', CustomLoginView.as_view(), name='login'),
    path('profile/edit/', views.ProfileUpdateView.as_view(), name='profile_edit'),
    path('password/change/', views.CustomPasswordChangeView.as_view(), name='password_change'),
    path('api/users/autocomplete/', views.UserAutocompleteView.as_view(), name='user_autocomplete'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    
    # Employee Management
    path('employees/', views_admin.EmployeeListView.as_view(), name='employee_list'),
    path('employees/add/', views_admin.EmployeeCreateView.as_view(), name='employee_create'),
    path('employees/<int:pk>/edit/', views_admin.EmployeeUpdateView.as_view(), name='employee_update'),
    path('employees/<int:pk>/delete/', views_admin.EmployeeDeleteView.as_view(), name='employee_delete'),
    path('employees/<int:pk>/', views_admin.EmployeeDetailView.as_view(), name='employee_detail'),
    
    # Password Reset URLs
    path('password_reset/', auth_views.PasswordResetView.as_view(
        template_name='accounts/password_reset.html',
        success_url=reverse_lazy('accounts:password_reset_done'),
        email_template_name='accounts/password_reset_email.html'
    ), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='accounts/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='accounts/password_reset_confirm.html',
        success_url=reverse_lazy('accounts:password_reset_complete')
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='accounts/password_reset_complete.html'
    ), name='password_reset_complete'),
]
