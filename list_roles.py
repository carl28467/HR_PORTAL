import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.core.models import Role

roles = Role.objects.all()
if roles.exists():
    print("Roles found in DB:")
    for r in roles:
        print(f"- {r.name}: {r.description}")
else:
    print("No roles found in DB.")
