from django.urls import path
from . import views_admin

app_name = 'requests_admin'

urlpatterns = [
    path('', views_admin.AdminRequestListView.as_view(), name='list'),
    path('<int:pk>/', views_admin.AdminRequestDetailView.as_view(), name='detail'),
    path('<int:pk>/accept/', views_admin.AdminRequestAcceptView.as_view(), name='accept'),
    path('<int:pk>/reject/', views_admin.AdminRequestRejectView.as_view(), name='reject'),
]
