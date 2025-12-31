import os
import django
import sys
from unittest.mock import MagicMock

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.team_chat.views import TeamChatAPI
from apps.teams.models import Team

User = get_user_model()
alice = User.objects.get(email='alice.dev@company.com')
team = Team.objects.get(name='jetpack')

print(f"Testing Chat View as {alice} for team {team.id}")

request = MagicMock()
request.user = alice
request.method = 'GET'

view = TeamChatAPI()
view.setup(request)
response = view.get(request, team.id)

print(f"Response Status: {response.status_code}")
print(f"Response Content: {response.content.decode()}")

# Check if debug file exists
if os.path.exists('debug_chat_error.txt'):
    with open('debug_chat_error.txt', 'r') as f:
        print(f"Debug File Content: {f.read()}")
else:
    print("Debug file not found (meaning no exception caught in view?)")
