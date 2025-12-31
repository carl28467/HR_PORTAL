from django.urls import path
from django.shortcuts import redirect
from .views import EmployeeDashboardView, AdminDashboardView, root_redirect

urlpatterns = [
    path('dashboard/', EmployeeDashboardView.as_view(), name='dashboard'),
    path('admin-dashboard/', AdminDashboardView.as_view(), name='admin_dashboard'),
    # Redirect root to dashboard (which handles Employee logic safe for all)
    # Or purely redirect to login if not authenticated?
    # The views are LoginRequired, so they will redirect to login.
    # Redirect root to intelligent redirector
    path('', root_redirect, name='root'),
]
