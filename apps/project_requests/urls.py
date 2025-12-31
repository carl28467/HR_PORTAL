from django.urls import path
from . import views

app_name = 'requests'

urlpatterns = [
    path('', views.ProjectRequestListView.as_view(), name='list'),
    path('new/', views.ProjectRequestCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ProjectRequestDetailView.as_view(), name='detail'),
    path('<int:pk>/approve/', views.ProjectRequestApproveView.as_view(), name='approve'),
    path('<int:pk>/reject/', views.ProjectRequestRejectView.as_view(), name='reject'),
]
