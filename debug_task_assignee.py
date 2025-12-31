
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.forms import TaskForm
from apps.projects.models import Project
from apps.clients.models import ClientMember
from apps.teams.models import TeamMember, TeamProject

User = get_user_model()

print("--- Debugging Task Assignee Logic ---")
# 1. Setup User and Project
email = 'alice.dev@company.com'
user = User.objects.filter(email=email).first()
if not user:
    print(f"User {email} not found.")
    sys.exit(1)

project_name = 'Jet Pack'
project = Project.objects.filter(name=project_name).first()
if not project:
    print(f"Project {project_name} not found.")
    sys.exit(1)

print(f"User: {user.email}")
print(f"Project: {project.name} (Client: {project.client.name})")

# 2. Simulate Form Logic
print("\n--- Simulating Form Logic ---")
# Manually replicating logic from forms.py

# Base Members (Client Members)
base_members = set(ClientMember.objects.filter(client=project.client).values_list('user_id', flat=True))
print(f"Client Members Count: {len(base_members)}")
print(f"User in Client Members? {user.id in base_members}")

# Team Logic
project_team_ids = list(TeamProject.objects.filter(project=project).values_list('team_id', flat=True))
print(f"Project Linked Team IDs: {project_team_ids}")

if project_team_ids:
    team_member_ids = set(TeamMember.objects.filter(team_id__in=project_team_ids).values_list('user_id', flat=True))
    print(f"Team Members Count: {len(team_member_ids)}")
    print(f"User in Team Members? {user.id in team_member_ids}")
    
    valid_ids = base_members.intersection(team_member_ids)
    print(f"Intersection (Valid Assignees) Count: {len(valid_ids)}")
    print(f"Valid IDs: {valid_ids}")
    
    # List names
    assignees = User.objects.filter(id__in=valid_ids)
    print(f"Assignees: {[u.email for u in assignees]}")
else:
    print("No teams linked to project.")

# 3. Instantiate Form directly to verify
form = TaskForm(user=user, project=project)
qs = form.fields['assigned_to'].queryset
print(f"\nForm QuerySet Count: {qs.count()}")
print(f"Form Assignees: {[u.email for u in qs]}")
