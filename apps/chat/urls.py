from django.urls import path
from . import views

app_name = 'chat'

urlpatterns = [
    path('room/<int:project_id>/', views.ProjectChatView.as_view(), name='room'),
    path('client-room/<int:client_id>/', views.ClientChatView.as_view(), name='client_room'),
    path('api/<int:project_id>/', views.ChatAPIView.as_view(), name='api'),
]
