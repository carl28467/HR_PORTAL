from django.urls import path
from . import views

app_name = 'projects'

urlpatterns = [
    path('', views.ProjectListView.as_view(), name='list'),
    path('create/', views.ProjectCreateView.as_view(), name='create'),
    path('my-tasks/', views.MyTaskListView.as_view(), name='my_tasks'),
    path('<int:pk>/', views.ProjectDetailView.as_view(), name='detail'),
    path('tasks/create/', views.TaskCreateView.as_view(), name='task_create'),
    path('tasks/create/<int:project_id>/', views.TaskCreateView.as_view(), name='task_create_project'),
    path('tasks/<int:pk>/', views.TaskDetailView.as_view(), name='task_detail'),
    path('tasks/<int:pk>/edit/', views.TaskUpdateView.as_view(), name='task_update'),
    # Task views might go here or in a separate tasks app urls
    path('tasks/<int:pk>/status/<str:action>/', views.TaskStatusChangeView.as_view(), name='task_change_status'),
    # Task views might go here or in a separate tasks app urls
    # For now, sticking to project-centric views
    path('<int:pk>/allocate-team/', views.ProjectAllocateTeamView.as_view(), name='allocate_team'),
    path('<int:pk>/status/<str:action>/', views.ProjectStatusChangeView.as_view(), name='change_status'),
    path('<int:project_id>/proposals/create/', views.ProposalCreateView.as_view(), name='proposal_create'),
    path('proposals/<int:pk>/<str:action>/', views.ProposalActionView.as_view(), name='proposal_action'),
]
