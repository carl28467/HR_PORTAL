
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.forms import TaskForm
from apps.projects.models import Project, ProjectMember
from apps.teams.models import Team, TeamMember, TeamProject
from apps.projects.services import ProjectService

User = get_user_model()

# 1. Find a Team Lead
print("--- Finding Team Lead ---")
lead_members = TeamMember.objects.filter(role=TeamMember.Role.LEAD)
if not lead_members.exists():
    print("No Team Leads found.")
    sys.exit(1)

lead_user = lead_members.first().user
team = lead_members.first().team
print(f"User: {lead_user.email} is Lead of Team: {team.name}")

# 2. Find/Ensure Project assigned to this team
project = Project.objects.filter(name='Jet Pack').first()
if project:
    # Ensure visibility check passes (should be visible per previous run)
    pass
else:
    print("Project 'Jet Pack' not found.")
    sys.exit(1)

# Assign Team to Project
TeamProject.objects.get_or_create(team=team, project=project)
print(f"Assigned Project '{project.name}' to Team '{team.name}' for test")

# Ensure User is NOT a Project Lead directly
ProjectMember.objects.filter(user=lead_user, project=project, role=ProjectMember.Role.LEAD).delete()
print(f"Ensured user is NOT a direct Project Lead for '{project.name}'")

# 3. Simulate Form
print("\n--- Testing TaskForm ---")
form = TaskForm(user=lead_user)
qs = form.fields['project'].queryset
print(f"Projects in Form: {[p.name for p in qs]}")

if project in qs:
    print("SUCCESS: Project is visible.")
else:
    print("FAILURE: Project is missing from form.")

# Also check logic step-by-step
print("\n--- Debugging Logic ---")
project_service = ProjectService(lead_user)
visible_projects = project_service.get_visible_projects()
print(f"Visible Projects (Service): {[p.name for p in visible_projects]}")

lead_projects = ProjectMember.objects.filter(
    user=lead_user, 
    role=ProjectMember.Role.LEAD,
    project__in=visible_projects
).values_list('project_id', flat=True)
print(f"Direct Lead Projects: {list(lead_projects)}")

# New Logic Preview
lead_team_ids = TeamMember.objects.filter(user=lead_user, role=TeamMember.Role.LEAD).values_list('team_id', flat=True)
team_projects = TeamProject.objects.filter(team_id__in=lead_team_ids, project__in=visible_projects).values_list('project_id', flat=True)
print(f"Team Lead Projects (Proposed): {list(team_projects)}")
