from django.urls import path
from . import views, views_admin

app_name = 'clients'

urlpatterns = [
    path('', views.ClientListView.as_view(), name='list'),
    path('register/', views.ClientRegistrationView.as_view(), name='register'),
    path('add/', views_admin.ClientCreateView.as_view(), name='create'),
    path('<int:pk>/', views.ClientDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views_admin.ClientUpdateView.as_view(), name='update'),
    path('<int:pk>/members/add/', views_admin.ClientMemberAddView.as_view(), name='member_add'),
]
