from django.urls import path
from . import views, views_admin

app_name = 'leaves'

urlpatterns = [
    path('request/', views.LeaveRequestCreateView.as_view(), name='request'),
    path('my-leaves/', views.MyLeaveListView.as_view(), name='my_list'),
    path('team-leaves/', views.TeamLeaveListView.as_view(), name='team_list'),
    path('action/<int:pk>/', views.LeaveActionView.as_view(), name='action'),
    
    # Admin/HR Views
    path('admin/policies/', views_admin.LeavePolicyListView.as_view(), name='admin_policies'),
    path('admin/policies/add/', views_admin.LeavePolicyCreateView.as_view(), name='admin_policy_add'),
    path('admin/policies/<int:pk>/edit/', views_admin.LeavePolicyUpdateView.as_view(), name='admin_policy_edit'),
    path('admin/allocations/', views_admin.UserLeaveAllocationListView.as_view(), name='admin_allocations'),
    path('admin/allocations/<int:pk>/edit/', views_admin.UserLeaveAllocationUpdateView.as_view(), name='admin_allocation_edit'),
    path('admin/allocations/generate/', views_admin.GenerateAllocationsView.as_view(), name='generate_allocations'),
    path('admin/overview/', views_admin.AdminLeaveOverviewView.as_view(), name='admin_overview'),
]
