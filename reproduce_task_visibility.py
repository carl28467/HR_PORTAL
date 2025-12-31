
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.services import TaskService
from apps.projects.models import Project, Task
from apps.teams.models import TeamMember, TeamProject
from django.core.exceptions import ObjectDoesNotExist

User = get_user_model()

print("--- Reproducing Task Visibility Error ---")
email = 'alice.dev@company.com' # Team Lead
user = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not user or not project:
    print("Test environment invalid.")
    sys.exit(1)

print(f"User: {user.email}")
print(f"Project: {project.name}")

# Create a dummy task directly (bypassing service to just check visibility)
task = Task.objects.create(
    project=project,
    title='Visibility Test Task',
    created_by=user,
    priority='Medium'
)
print(f"Created Task: {task.id} - {task.title}")

# Check visibility via Service
visible_tasks = TaskService.get_visible_tasks(user)
print(f"Visible Tasks Count: {visible_tasks.count()}")

is_visible = visible_tasks.filter(id=task.id).exists()
if is_visible:
    print("SUCCESS: Task is visible.")
else:
    print("FAILURE: Task is NOT visible (404 would occur).")

# Clean up
task.delete()
