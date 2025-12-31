from django.urls import path
from . import views

app_name = 'teams'

urlpatterns = [
    path('', views.TeamListView.as_view(), name='list'),
    path('add/', views.TeamCreateView.as_view(), name='create'),
    path('<int:pk>/', views.TeamDetailView.as_view(), name='detail'),
    path('<int:pk>/edit/', views.TeamUpdateView.as_view(), name='update'),
    path('my-team/', views.MyTeamRedirectView.as_view(), name='my_team'),
]
