from django.urls import path
from . import views

app_name = 'team_chat'

urlpatterns = [
    path('api/<int:team_id>/', views.TeamChatAPI.as_view(), name='api'),
]
