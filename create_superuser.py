import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

email = 'admin@hrportal.com'
password = 'admin'

if not User.objects.filter(email=email).exists():
    User.objects.create_superuser(username='admin', email=email, password=password)
    print(f"Superuser '{email}' created.")
else:
    print(f"Superuser '{email}' already exists.")
