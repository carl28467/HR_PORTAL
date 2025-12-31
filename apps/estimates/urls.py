from django.urls import path
from . import views

app_name = 'estimates'

urlpatterns = [
    path('', views.EstimateListView.as_view(), name='list'),
    path('<int:pk>/', views.EstimateDetailView.as_view(), name='detail'),
    path('create/', views.EstimateCreateView.as_view(), name='create'),
    path('<int:pk>/approve/', views.EstimateApproveView.as_view(), name='approve'),
    path('<int:pk>/convert/', views.EstimateConvertView.as_view(), name='convert'),
    path('<int:pk>/pdf/', views.EstimatePDFView.as_view(), name='pdf'),
]
