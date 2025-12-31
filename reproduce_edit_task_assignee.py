
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.projects.forms import TaskForm
from apps.projects.models import Task, Project
from django.contrib.auth import get_user_model

User = get_user_model()
import inspect
print(f"TaskForm loaded from: {inspect.getfile(TaskForm)}")

print("--- Reproducing Edit Task Assignee Issue ---")
# Setup
email = 'alice.dev@company.com' 
user = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not user or not project:
    print("Test environment invalid.")
    sys.exit(1)

# Find an existing task or create one
task = Task.objects.filter(project=project).first()
if not task:
    task = Task.objects.create(
        project=project,
        title='Edit Task Reproduction',
        created_by=user,
        priority='Medium'
    )

print(f"Testing Form for Task: {task.id} in Project: {project.name}")

# Initialize form with instance (Edit Mode)
form = TaskForm(instance=task, user=user)

# Check assigned_to queryset
queryset = form.fields['assigned_to'].queryset
count = queryset.count()
total_users = User.objects.count()

print(f"Assignee Queryset Count: {count}")
print(f"Total Users: {total_users}")
print(f"User is Staff: {user.is_staff}")
print(f"User is Superuser: {user.is_superuser}")

# Check Query
print(f"Query: {queryset.query}")

# We expect it to be filtered (small number), not total
if count == total_users and count > 0:
    print("FAILURE: Dropdown contains ALL users.")
elif count == 0:
    print("FAILURE: Dropdown is EMPTY (should have project members).")
else:
    print("SUCCESS: Dropdown is filtered.")
    # Print sample
    print([u.email for u in queryset[:5]])
