from django.urls import path, include
from . import views

app_name = 'portal'

urlpatterns = [
    path('', views.ClientDashboardView.as_view(), name='dashboard'),
    path('projects/', views.PortalProjectListView.as_view(), name='project_list'),
    path('projects/<int:pk>/', views.PortalProjectDetailView.as_view(), name='project_detail'),
    path('proposals/<int:pk>/<str:action>/', views.PortalProposalActionView.as_view(), name='proposal_action'),
    path('invoices/', views.PortalInvoiceListView.as_view(), name='invoice_list'),
    path('invoices/<int:pk>/', views.PortalInvoiceDetailView.as_view(), name='invoice_detail'),
    path('estimates/', views.PortalEstimateListView.as_view(), name='estimate_list'),
    path('estimates/<int:pk>/', views.PortalEstimateDetailView.as_view(), name='estimate_detail'),
    path('requests/', include('apps.project_requests.urls', namespace='requests')),
    path('profile/', views.PortalProfileView.as_view(), name='profile'),
    path('profile/edit/', views.PortalProfileUpdateView.as_view(), name='profile_edit'),
]
