from django.urls import path
from . import views

app_name = 'personal_todos'

urlpatterns = [
    path('', views.todo_list, name='list'),
    path('update/<int:todo_id>/', views.todo_update, name='update'),
    path('delete/<int:todo_id>/', views.todo_delete, name='delete'),
]
