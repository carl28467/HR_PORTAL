import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.teams.models import Team, TeamMember

User = get_user_model()

try:
    alice = User.objects.get(email='alice.dev@company.com')
    print(f"Found Alice: {alice}")
except User.DoesNotExist:
    print("Alice not found")
    sys.exit(1)

try:
    team = Team.objects.get(name='jetpack')
    print(f"Found Team: {team}")
except Team.DoesNotExist:
    print("Team jetpack not found")
    sys.exit(1)

membership = TeamMember.objects.filter(team=team, user=alice).first()
if membership:
    print(f"Membership exists: {membership}")
    print(f"Role: {membership.get_role_display()}")
else:
    print("No membership found for Alice in jetpack team.")
    
# Check all members of the team
print("\nAll members of jetpack:")
for m in team.members.all():
    print(f"- {m.user.email} ({m.get_role_display()})")
