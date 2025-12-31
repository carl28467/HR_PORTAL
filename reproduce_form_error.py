
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.projects.forms import TaskForm
from apps.projects.models import Project
from apps.teams.models import TeamMember, TeamProject

User = get_user_model()

print("--- Reproducing Form Validation Error ---")
# Setup User, Project, and Team Member
email = 'alice.dev@company.com'
user = User.objects.filter(email=email).first()
project = Project.objects.filter(name='Jet Pack').first()

if not user or not project:
    print("Test environment invalid.")
    sys.exit(1)

# Find a valid Team Member who is NOT a Client Member
project_team_ids = TeamProject.objects.filter(project=project).values_list('team_id', flat=True)
team_members = TeamMember.objects.filter(team_id__in=project_team_ids).exclude(user=user)
target_member = team_members.first()

if not target_member:
    print("No target member found.")
    sys.exit(1)

target_user = target_member.user
print(f"Target Assignee: {target_user.email}")

# Simulate POST data
data = {
    'project': project.id,
    'title': 'Test Task',
    'priority': 'Medium',
    'assigned_to': target_user.id
}

print(f"Simulating POST with project={project.id} and assigned_to={target_user.id}")

form = TaskForm(data=data, user=user)
if form.is_valid():
    print("SUCCESS: Form is valid.")
else:
    print("FAILURE: Form is invalid.")
    print(form.errors)
    
    # Check queryset
    qs = form.fields['assigned_to'].queryset
    print(f"QuerySet Count in Form: {qs.count()}")
    print(f"Target User in QuerySet? {qs.filter(id=target_user.id).exists()}")
