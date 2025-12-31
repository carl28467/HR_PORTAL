from django.urls import path
from . import views

app_name = 'invoices'

urlpatterns = [
    path('', views.InvoiceListView.as_view(), name='list'),
    path('<int:pk>/', views.InvoiceDetailView.as_view(), name='detail'),
    path('<int:pk>/issue/', views.InvoiceIssueView.as_view(), name='issue'),
    path('<int:pk>/void/', views.InvoiceVoidView.as_view(), name='void'),
    path('<int:pk>/pdf/', views.InvoicePDFView.as_view(), name='pdf'),
]
