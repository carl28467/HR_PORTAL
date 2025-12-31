from django.urls import path
from . import views

app_name = 'personal_notes'

urlpatterns = [
    path('', views.note_list, name='list'),
    path('create/', views.note_create, name='create'),
    path('update/<int:note_id>/', views.note_update, name='update'),
    path('delete/<int:note_id>/', views.note_delete, name='delete'),
]
