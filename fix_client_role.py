
import sys
import os
import django

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.clients.models import ClientMember
from django.contrib.auth import get_user_model

User = get_user_model()

# target user
email = 'company@gmail.com'
user = User.objects.filter(email=email).first()

if user:
    memberships = ClientMember.objects.filter(user=user)
    for m in memberships:
        print(f"Updating {user.email} in {m.client.name} from {m.role} to OWNER")
        m.role = ClientMember.Role.OWNER
        m.save()
else:
    print(f"User {email} not found.")

# Also check for 'infosys' client specifically if user is different
from apps.clients.models import Client
client = Client.objects.filter(name='infosys').first()
if client:
    print(f"Members of {client.name}:")
    for m in client.members.all():
         print(f" - {m.user.email}: {m.role}")
