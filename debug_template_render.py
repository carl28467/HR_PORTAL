import os
import django
import sys
from django.test import RequestFactory
from django.urls import reverse

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.teams.views import TeamDetailView
from apps.teams.models import Team

User = get_user_model()
alice = User.objects.get(email='alice.dev@company.com')
team = Team.objects.get(name='jetpack')

factory = RequestFactory()
request = factory.get(reverse('teams:detail', kwargs={'pk': team.pk}))
request.user = alice

view = TeamDetailView.as_view()
response = view(request, pk=team.pk)
response.render()

content = response.content.decode()

print("--- Check Member Role Badge ---")
# Searching for the specific badge HTML
target_str = '<span class="badge'
if target_str in content:
    start = content.find(target_str)
    end = content.find('</span>', start) + 7
    print(f"Found badge:\n{content[start:end]}")
else:
    print("Badge not found in content!")

print("\n--- Check Team ID in Script ---")
target_script = 'const teamId = "'
if target_script in content:
    start = content.find(target_script)
    end = content.find('";', start) + 2
    print(f"Found script var:\n{content[start:end]}")
else:
    print("Script var not found!")
