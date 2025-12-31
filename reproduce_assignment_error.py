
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
from django.core.exceptions import ValidationError

User = get_user_model()

print("--- Reproducing Assignment Error ---")
email = 'alice.dev@company.com' # Team Lead
creator = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not creator or not project:
    print("Test environment invalid.")
    sys.exit(1)

# Find a valid Team Member who is NOT a Client Member
project_team_ids = TeamProject.objects.filter(project=project).values_list('team_id', flat=True)
if not project_team_ids:
    print("No teams assigned to project.")
    sys.exit(1)

team_members = TeamMember.objects.filter(team_id__in=project_team_ids).exclude(user=creator)
target_member = team_members.first() # Should check if they are NOT client member? 
# In previous steps we saw Intersection was 0 for client members, so any team member likely works if they aren't the creator (assuming creator might be client member? actually creator was not either).

if not target_member:
    print("No target member found.")
    sys.exit(1)

assignee = target_member.user
print(f"Creator: {creator.email}")
print(f"Assignee: {assignee.email}")

# Create a dummy task to try unique assignment logic (or just use create_task which calls assign_task)
# create_task is better as it mimics user flow.

data = {
    'title': 'Assignment Test Task',
    'description': 'Testing assignment restriction',
    'priority': 'Medium',
    'deadline': None,
    'assigned_to': assignee
}

try:
    print(f"Attempting to create and assign task...")
    task = TaskService.create_task(creator=creator, project=project, data=data)
    print("SUCCESS: Task created and assigned.")
except ValidationError as e:
    print(f"FAILURE: ValidationError caught: {e}")
except Exception as e:
    print(f"FAILURE: Unexpected exception: {e}")
