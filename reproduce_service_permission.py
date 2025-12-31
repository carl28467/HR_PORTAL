
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.services import TaskService
from apps.projects.models import Project
from apps.teams.models import TeamMember, TeamProject
from django.core.exceptions import PermissionDenied, ValidationError

User = get_user_model()

print("--- Reproducing Service Permission Error ---")
email = 'alice.dev@company.com'
user = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not user or not project:
    print("Test environment invalid.")
    sys.exit(1)

# Ensure user is Team Lead but NOT Project Lead
print(f"User: {user.email}")
# We know from previous steps she is Lead of 'jetpack' team assigned to 'Jet Pack' project.

data = {
    'title': 'Service Test Task',
    'description': 'Testing service permissions',
    'priority': 'Medium',
    'deadline': None
}

try:
    print(f"Attempting to create task for project '{project.name}'...")
    task = TaskService.create_task(creator=user, project=project, data=data)
    print("SUCCESS: Task created.")
except PermissionDenied as e:
    print(f"FAILURE: PermissionDenied caught: {e}")
except ValidationError as e:
    print(f"FAILURE: ValidationError caught: {e}")
except Exception as e:
    print(f"FAILURE: Unexpected exception: {e}")
